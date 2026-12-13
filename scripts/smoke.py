# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Fast offline checks, runnable from a source ZIP or a Git checkout with Python 3.12."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / 'tests'
ARCHIVE = Path('dist/bdi-llm.skill')
LEVELS = ('protocol', 'claude', 'ba', 'recovery', 'repo')
CASES = {
    'protocol': [
        'test_protocol.Cases.test_T10_weaker_check',
        'test_protocol.Cases.test_T12_progress_and_resumption',
        'test_protocol.Cases.test_T16_verified',
        'test_protocol.Cases.test_T18_chat_contract',
        'test_protocol.Cases.test_T19_gate_priority',
        'test_protocol.Cases.test_coverage_and_defaults',
    ],
    'ba': [
        'test_ba.Auto.test_A02_third_distinct_method',
        'test_ba.Auto.test_A11_independent_step_in_same_intention',
        'test_ba.Auto.test_A12_review_with_findings_vs_signoff',
        'test_ba.Risk.test_R02_manual_one',
        'test_ba.Risk.test_R03_assisted_chain',
        'test_ba.Risk.test_R05_medium_every_mode',
        'test_ba.Grounding.test_G01_reviewed_g4',
        'test_ba.Traceability.test_T02_whole_row_absent',
        'test_ba.Continuity.test_S07_prior_approval_no_replay',
        'test_ba.Compatibility.test_K10_smoke_canary',
    ],
    'recovery': [
        'test_recovery.Interruptions',
        'test_protocol.Cases.test_final_queue_repair_then_recheck',
        'test_protocol.Cases.test_unclassified_and_exhausted_lookup',
    ],
}


def python(cwd, *args):
    subprocess.run([sys.executable, '-B', '-X', 'utf8', *args], cwd=cwd, check=True)


def check(level, require_package):
    if level in CASES:
        python(TESTS, '-m', 'unittest', *CASES[level])
    if level == 'claude':
        if require_package or (ROOT / ARCHIVE).exists():
            python(ROOT, 'scripts/build_skill.py', '--check-package')
        else:
            # The archive is a release asset. A clean Git checkout omits it.
            python(ROOT, 'scripts/build_skill.py', '--check')
            print('No local archive. Building and checking a temporary copy.', flush=True)
            with TemporaryDirectory() as tmp:
                folder = Path(tmp)
                for name in ('bdi_llm_protocol.md', 'scripts/release.py',
                             'scripts/claude-launcher.md.in', 'scripts/build_skill.py'):
                    dst = folder / name
                    dst.parent.mkdir(exist_ok=True)
                    shutil.copyfile(ROOT / name, dst)
                python(folder, 'scripts/build_skill.py')
                python(folder, 'scripts/build_skill.py', '--check-package')
    elif level == 'ba':
        python(ROOT, 'scripts/build_ba.py', '--check')
    elif level == 'repo':
        for name in ('README.md', 'LICENSE', 'NOTICE', 'CHANGELOG.md',
                     '.github/workflows/ci.yml', 'scripts/check-release.sh',
                     'docs/smoke-tests.md', 'claude/SmokeTest.md',
                     'copilot/bdi_llm_ba/SmokeTest.md', 'copilot/bdi_llm_ba/SmokeModes.md',
                     'tests/auto/batch.md', 'tests/auto/adapter.py'):
            f = ROOT / name
            if not f.is_file() or not f.stat().st_size:
                raise ValueError(f'missing or empty file {name}')
        python(ROOT, 'scripts/auto_trial.py', 'self-test')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('level', choices=('all', *LEVELS), nargs='?', default='all')
    parser.add_argument('--require-package', action='store_true',
                        help='fail if dist/bdi-llm.skill is missing (all or claude)')
    args = parser.parse_args()
    if args.require_package and args.level not in ('all', 'claude'):
        parser.error('--require-package needs all or claude')
    if sys.flags.optimize:
        parser.error('disable Python optimisation so all test assertions run')
    for level in LEVELS if args.level == 'all' else (args.level,):
        print(f'Checking {level}', flush=True)
        try:
            check(level, args.require_package)
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            print(f'FAIL {level} — {error}', file=sys.stderr)
            return 1
        print(f'PASS {level}', flush=True)
    print('Offline checks complete. See docs/smoke-tests.md for live host trials.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
