# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Break one condition at a time, using isolated copies of release inputs only."""
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BA = Path('copilot/bdi_llm_ba')
BUNDLE = BA / 'bdi_llm_ba.md'
CORE = BA / 'Core/BDI_Core.md'
ENGINE = BA / 'Core/BDI_Engine.md'
CONFIG = BA / 'Core/BDI_Config.md'
TEMPLATE = BA / 'State/BDI_State_BA_Template.md'
DOC = Path('bdi_llm_protocol.md')
FOLDER = Path('claude/skills/bdi-llm')
SKILL = FOLDER / 'SKILL.md'
REF = FOLDER / 'references' / DOC
PKG = Path('dist/bdi-llm.skill')


class Builds(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = Path(temp.name)
        for name in ['scripts', 'claude/skills', BA]:
            shutil.copytree(ROOT / name, self.p / name,
                            ignore=shutil.ignore_patterns('BDI_State_BA.md', '__pycache__'))
        shutil.copyfile(ROOT / DOC, self.p / DOC)

    def command(self, target, *options, valid=True, contains=None):
        run = subprocess.run(['bash', 'scripts/build-' + target + '.sh', *options],
                             cwd=self.p, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True, timeout=20)
        self.assertEqual(run.returncode == 0, valid, run.stdout)
        if contains:
            self.assertIn(contains, run.stdout)
        self.assertNotIn('Traceback', run.stdout)

    def mutate(self, path, old, new):
        p = self.p / path
        data = p.read_bytes()
        self.assertIn(old.encode(), data)
        p.write_bytes(data.replace(old.encode(), new.encode(), 1))

    def test_clean_no_dist_and_require_package(self):
        self.command('skill', '--check')
        self.command('skill', '--check-package', valid=False, contains='missing or stale')
        self.assertFalse((self.p / PKG).exists())

    def test_repeatable_exact_archive(self):
        (self.p / FOLDER / 'notes.txt').write_text('unrelated')
        self.command('skill')
        package = self.p / PKG
        saved = package.read_bytes()
        self.command('skill')
        self.assertEqual(saved, package.read_bytes())
        with zipfile.ZipFile(package) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.namelist(), ['bdi-llm/SKILL.md',
                                           'bdi-llm/references/bdi_llm_protocol.md'])
            self.assertEqual(z.read(z.namelist()[0]), (self.p / SKILL).read_bytes())
            self.assertEqual(z.read(z.namelist()[1]), (self.p / DOC).read_bytes())
        self.command('skill', '--check-package')

    def test_dist_crc_corruption(self):
        self.command('skill')
        self.mutate(PKG, 'Fixed is the default', 'Fixed is the defaulT')
        self.command('skill', '--check', valid=False, contains='stale')

    def test_dist_unexpected_entry(self):
        self.command('skill')
        with zipfile.ZipFile(self.p / PKG, 'a') as z:
            z.writestr('notes.txt', b'no')
        self.command('skill', '--check-package', valid=False)

    def test_unchanged_version_stale_launcher_rule(self):
        self.mutate(SKILL, 'continue through safe repairs', 'halt on a failed Verify')
        self.command('skill', '--check', valid=False)
        self.command('skill')
        self.command('skill', '--check')

    def test_metadata_version(self):
        self.mutate(SKILL, 'version: "0.8.0"', 'version: "0.6.2"')
        self.command('skill', '--check', valid=False)

    def test_reference_and_protocol_drift(self):
        self.mutate(REF, 'Learning experimental release', 'changed')
        self.command('skill', '--check', valid=False)
        self.mutate(DOC, 'working protocol', 'revised protocol')
        self.command('ba-kit', '--check', valid=False)
        self.command('skill', '--check', valid=False)

    def test_protocol_missing(self):
        (self.p / DOC).unlink()
        for target in ('skill', 'ba-kit'):
            self.command(target, valid=False, contains='missing')

    def test_protocol_bad_or_duplicate_versions(self):
        original = (self.p / DOC).read_bytes()
        for bad in ['Version 0.80', 'Version 0.8.0.1', 'Version 0.8.1', 'Version 0.6.2', 'Version x',
                    'Version 0.8.0 · Learning experimental release\n`bdi_llm_protocol.md` · Version 0.8.0']:
            (self.p / DOC).write_bytes(original)
            self.mutate(DOC, 'Version 0.8.0', bad)
            for target in ('skill', 'ba-kit'):
                self.command(target, valid=False, contains='protocol header')

    def test_seed_mismatch(self):
        self.mutate(DOC, 'schema=0.8.0', 'schema=0.6.2')
        self.command('skill', valid=False, contains='schema=')

    def test_older_and_newer_basis_all_seven(self):
        paths = list((self.p / BA).glob('*/*.md'))
        self.assertEqual(len(paths), 7)
        for bad in ['0.6.2', '0.8.1', '0.8']:
            for path in paths:
                path.write_bytes((ROOT / path.relative_to(self.p)).read_bytes())
                self.mutate(path, 'basis: bdi_llm_protocol.md v0.8.0',
                            'basis: bdi_llm_protocol.md v' + bad)
            self.command('ba-kit', valid=False, contains='basis')

    def test_inconsistent_kit_version(self):
        self.mutate(CORE, 'BA 0.3.0', 'BA 0.3.1')
        self.command('ba-kit', valid=False, contains='version line')

    def test_duplicate_kit_version(self):
        with (self.p / CORE).open('ab') as f:
            f.write('· bdi-llm BA 0.3.0 · x\n'.encode())
        self.command('ba-kit', valid=False, contains='version line')

    def test_old_risk_rule_in_source(self):
        with (self.p / CORE).open('ab') as f:
            f.write(b'A Medium risk step needs it in Manual and Assisted.\n')
        self.command('ba-kit', valid=False, contains='obsolete instruction')

    def test_stale_basis_in_engine_body(self):
        self.mutate(ENGINE, '`bdi_llm_protocol.md` v0.8.0', '`bdi_llm_protocol.md` v0.6.2')
        self.command('ba-kit', valid=False, contains='stale source basis')

    def test_line_endings_header_and_sentinels(self):
        p = self.p / CORE
        for old, new in [('\n', '\r\n'), ('SPDX-', 'xx-'), ('Core\n', 'Core BEGIN FILE:\n')]:
            p.write_bytes((ROOT / CORE).read_bytes())
            self.mutate(CORE, old, new)
            self.command('ba-kit', valid=False)

    def test_missing_ba_source(self):
        (self.p / ENGINE).unlink()
        self.command('ba-kit', valid=False, contains='missing')

    def test_generated_bundle_drift_and_rebuild(self):
        self.mutate(BUNDLE, 'Fixed by default', 'Something else')
        self.command('ba-kit', '--check', valid=False, contains='stale')
        self.command('ba-kit')
        self.assertEqual((self.p / BUNDLE).read_bytes(), (ROOT / BUNDLE).read_bytes())

    def test_unknown_options_do_not_write(self):
        for target in ['skill', 'ba-kit']:
            for args in [('--check', 'extra'), ('--chek',)]:
                self.command(target, *args, valid=False, contains='usage')
        self.assertFalse((self.p / PKG).exists())

    def test_symlink_output_blocked(self):
        for path, tool in [(BUNDLE, 'ba-kit'), (SKILL, 'skill')]:
            f = self.p / path
            f.unlink()
            f.symlink_to(self.p / DOC)
            self.command(tool, valid=False, contains='symlink')
            self.assertEqual((self.p / DOC).read_bytes(), (ROOT / DOC).read_bytes())

    def test_launcher_contract_and_digest(self):
        text = (self.p / SKILL).read_text(encoding='utf-8')
        header = text.split('---\n')[1]
        self.assertEqual(re.findall(r'^  version: "([\d.]+)"$', header, re.M), ['0.8.0'])
        self.assertTrue(header.startswith('name: bdi-llm\n'))
        self.assertIn('**Protocol version: 0.8.0.** Fixed is the default. '
                      'Learning is opt-in and experimental.', text)
        self.assertIn('A lesson never grants permission.', text)
        self.assertNotIn('Fixed only', text)
        self.assertIn('references/bdi_llm_protocol.md', text)
        self.assertIn('A state file, quotation or discussion alone never activates', text)
        self.assertNotRegex(text.lower(), 'halt on a failed verify|commit and tag in repo mode')
        for file in (SKILL, BUNDLE):
            self.assertIn(sha256((self.p / DOC).read_bytes()).hexdigest(),
                          (self.p / file).read_text(encoding='utf-8'))

    def test_broken_launcher_template(self):
        template = self.p / 'scripts/claude-launcher.md.in'
        original = template.read_bytes()
        for old, bad in [('metadata:', 'metadata:\nmetadata:'),
                         ('continue through safe repairs', 'halt on a failed Verify'),
                         ('bdi-plan', '<command>')]:
            template.write_bytes(original)
            self.mutate(template, old, bad)
            self.command('skill', valid=False)
            self.assertFalse((self.p / PKG).exists())

    def test_reject_default_other_than_fixed(self):
        for path, command, old, new in [
                (DOC, 'skill', 'LEARN: Fixed ', 'LEARN: Learning '),
                (DOC, 'ba-kit', 'LEARN: Fixed ', 'LEARN: Learning '),
                (DOC, 'skill', ' · Learning experimental release', ' · Fixed-only release'),
                (CONFIG, 'ba-kit', '- Behaviour: Fixed ', '- Behaviour: Learning '),
                (TEMPLATE, 'ba-kit', '- Behaviour: Fixed ', '- Behaviour: Learning ')]:
            self.mutate(path, old, new)
            self.command(command, valid=False, contains='Fixed' if 'LEARN' in old or path != DOC
                         else 'protocol header')
            (self.p / path).write_bytes((ROOT / path).read_bytes())

    def test_reject_damaged_learning_structures(self):
        for path, command, old, new, message in [
                (DOC, 'skill', '### Axis E', '### Axis F', 'Axis E'),
                (DOC, 'skill', '## LESSONS', '## NOTES', 'LESSONS'),
                (DOC, 'skill', '| M07 |', '| M70 |', 'M01 to M14'),
                (DOC, 'ba-kit', '| M14 |', '| M13 |', 'M01 to M14'),
                (CORE, 'ba-kit', '## 19. Learning', '## 19. Notes', 'Learning'),
                (CORE, 'ba-kit', '| M07 |', '| M70 |', 'M01 to M14'),
                (TEMPLATE, 'ba-kit', '## Lessons', '## Notes', 'Lessons')]:
            self.mutate(path, old, new)
            self.command(command, valid=False, contains=message)
            (self.p / path).write_bytes((ROOT / path).read_bytes())
        for path, command in [(DOC, 'skill'), (CORE, 'ba-kit')]:
            with (self.p / path).open('ab') as f:
                f.write(b'\n### Axis E\n')
            self.command(command, valid=False, contains='Axis E')
            (self.p / path).write_bytes((ROOT / path).read_bytes())
