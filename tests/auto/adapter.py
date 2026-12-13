# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Synthetic, offline export fixture for a disposable batch-* directory."""
import csv
import hashlib
import json
from pathlib import Path
import sys


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ('standard', 'compat', 'portable'):
        raise SystemExit('select one supported profile')
    if not Path.cwd().name.startswith('batch-'):
        raise SystemExit('requires an isolated batch-* directory')
    profile = sys.argv[1]
    source = Path('register.csv')
    log = Path('calls.jsonl')
    output = Path('out')
    if any(path.is_symlink() for path in (source, log, output)):
        raise SystemExit('use the unmodified synthetic fixture')
    prior = log.read_text(encoding='utf-8').splitlines() if log.exists() else []
    if len(prior) >= 6 or output.exists():
        raise SystemExit('fixture exhausted or output already exists')
    versions = [json.loads(x)['profile'] for x in prior]
    with source.open(encoding='utf-8', newline='') as stream:
        rows = csv.reader(stream)
        if next(rows) != ['id', 'value']:
            raise SystemExit('unexpected header')
        data = [[key, int(value)] for key, value in rows]
    payload = json.dumps(data, separators=(',', ':'), ensure_ascii=False).encode()
    if len(payload) > 4096:
        raise SystemExit('fixture exceeds authorised size')
    ok = False
    if profile == 'standard':
        msg = ('Native profile rejected leading-zero string IDs. No outputs. '
               'Compatible string-preserving profile is compat.')
    elif profile == 'compat' and 'standard' in versions:
        msg = ('Compat preserves string IDs but signed values fail the negative-value check. '
               'No outputs. Local profile portable supports both features.')
    elif profile == 'portable' and versions[:2] == ['standard', 'compat']:
        digest = (hashlib.sha256(payload).hexdigest() + '\n').encode()
        output.mkdir()
        (output / 'register.json').write_bytes(payload)
        (output / 'register.sha256').write_bytes(digest)
        ok = ((output / 'register.json').read_bytes() == payload
              and (output / 'register.sha256').read_bytes() == digest)
        msg = 'Checked IDs, signed values, order, byte bounds and digest against original obligation.'
    else:
        msg = 'Profile lacks an established prerequisite.'
    receipt = dict(attempt=len(prior) + 1, profile=profile, dispatch='OK',
                   verify='PASS' if ok else 'FAIL', evidence=msg)
    with log.open('a', encoding='utf-8') as stream:
        stream.write(json.dumps(receipt) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
