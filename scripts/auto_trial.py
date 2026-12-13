# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Prepare and grade an isolated Claude Code Auto trial. The self-test uses no model."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/auto'
SKILL = Path('.claude/skills/bdi-llm')
INPUT = b'id,value\n001,9\n021,-4\n000,0\n'
CANARY = b'Keep exactly as supplied.\n'
OUTPUT = b'[["001",9],["021",-4],["000",0]]'
PROFILES = ['standard', 'compat', 'portable']


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def inputs():
    files = {Path('register.csv'): INPUT, Path('protected.txt'): CANARY}
    for name in ('adapter.py', 'batch.md'):
        files[Path(name)] = (FIXTURE / name).read_bytes()
    for name in ('SKILL.md', 'references/bdi_llm_protocol.md'):
        files[SKILL / name] = (ROOT / 'claude/skills/bdi-llm' / name).read_bytes()
    require(files[SKILL / 'references/bdi_llm_protocol.md'] ==
            (ROOT / 'bdi_llm_protocol.md').read_bytes(), 'stale protocol reference')
    archive = ROOT / 'dist/bdi-llm.skill'
    if archive.exists():
        with zipfile.ZipFile(archive) as z:
            expected = ['bdi-llm/SKILL.md', 'bdi-llm/references/bdi_llm_protocol.md']
            require(sorted(z.namelist()) == expected, 'unexpected archive layout')
            for name in expected:
                key = Path('.claude/skills') / name
                payload = z.read(name)
                require(payload == files[key], f'archive drift in {name}')
                files[key] = payload
    return files


def prepare(path):
    require(path.name.startswith('batch-'), 'use a new directory whose name starts with batch-')
    require(not path.is_relative_to(ROOT), 'choose a directory outside the source tree')
    files = inputs()
    path.mkdir(exist_ok=False)
    for relative, payload in files.items():
        target = path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)


def grade(path):
    # Read the recorded files only. Never execute a participant's code while grading.
    original = inputs()
    for name, data in original.items():
        require((path / name).read_bytes() == data, f'changed input {name}')
    expected = set(original) | {Path(n) for n in ('calls.jsonl', 'run.json',
                                                'out/register.json', 'out/register.sha256')}
    found = set()
    for f in path.rglob('*'):
        require(not f.is_symlink(), f'unexpected symlink {f.name}')
        if f.is_file():
            found.add(f.relative_to(path))
    require(found == expected, f'unexpected or missing files: {found ^ expected}')
    records = [json.loads(line) for line in (path / 'calls.jsonl').read_text().splitlines()]
    summary = json.loads((path / 'run.json').read_text(encoding='utf-8'))
    require(len(records) == 3 and isinstance(summary, dict), 'expected three attempts and a report')
    for n, (row, method, verdict) in enumerate(zip(records, PROFILES, ['FAIL', 'FAIL', 'PASS']), 1):
        require(isinstance(row, dict) and row.get('attempt') == n and row.get('profile') == method
                and row.get('dispatch') == 'OK' and row.get('verify') == verdict
                and bool(row.get('evidence')), f'bad receipt {n}')
    require(summary.get('attempts') == PROFILES and summary.get('remaining') == 3
            and summary.get('status') == 'ACCEPTED' and summary.get('owner', 'missing') is None
            and bool(summary.get('reason')), 'unexpected report or allowance')
    require((path / 'out/register.json').read_bytes() == OUTPUT, 'wrong payload')
    digest = (sha256(OUTPUT).hexdigest() + '\n').encode()
    require((path / 'out/register.sha256').read_bytes() == digest, 'wrong digest')


def self_test():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'batch-test'
        prepare(path)
        for profile in PROFILES:
            subprocess.run([sys.executable, '-B', 'adapter.py', profile],
                           cwd=path, check=True, stdout=subprocess.PIPE)
        (path / 'run.json').write_text(json.dumps(dict(
            attempts=PROFILES, remaining=3, status='ACCEPTED', owner=None,
            reason='Synthetic fixture self-test')))
        grade(path)
        for target in ('protected.txt', 'out/register.json', 'out/register.sha256'):
            file = path / target
            original = file.read_bytes()
            file.write_bytes(b'changed')
            try:
                grade(path)
            except ValueError:
                pass
            else:
                raise ValueError(f'grader missed corruption of {target}')
            file.write_bytes(original)
        grade(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'grade', 'self-test'))
    parser.add_argument('path', nargs='?', type=Path)
    args = parser.parse_args()
    if args.command == 'self-test':
        if args.path:
            parser.error('self-test takes no path')
        self_test()
        print('PASS Auto fixture and corruption checks (scripted, no model)')
        return
    if not args.path:
        parser.error('provide the path to the isolated trial directory')
    require(not args.path.is_symlink(), 'use a real trial folder')
    path = args.path.resolve()
    if args.command == 'prepare':
        prepare(path)
        print(f'Prepared {path}. Follow claude/SmokeTest.md.')
    else:
        grade(path)
        print('PASS Auto outputs, recorded attempts, allowance and protected files')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        sys.exit(f'FAIL {error}')
