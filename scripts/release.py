# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Common offline release checks. Do not execute project or campaign state."""
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / 'bdi_llm_protocol.md'
SPDX = ['<!-- SPDX-FileCopyrightText: 2026 Umberto Bonollo -->',
        '<!-- SPDX-License-Identifier: Apache-2.0 -->']
VERSION = '0.8.0'
KIT = '0.3.0'
LABEL = 'Learning experimental release'
RESULTS = {'IGNORE', 'REVERSE', 'DEBIT', 'CREDIT'}


def require(ok, message):
    if not ok:
        raise SystemExit(f'ERROR {message}')


def regular(path):
    for part in (path, *path.parents):
        if part == ROOT:
            break
        require(not part.is_symlink(), f'symlink in release path {part}')


def source(path):
    regular(path)
    require(path.is_file(), f'missing {path}')
    data = path.read_bytes()
    require(data.endswith(b'\n') and b'\r' not in data, f'expected UTF-8 with LF in {path}')
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        raise SystemExit(f'ERROR invalid UTF-8 in {path}') from None
    require(text.splitlines()[:2] == SPDX, f'wrong SPDX header in {path}')
    return text


def protocol():
    text = source(PROTOCOL)
    prefix = '`bdi_llm_protocol.md` · Version '
    versions = [s for s in text.splitlines() if s.startswith(prefix)]
    require(len(versions) == 1 and versions[0].startswith(prefix + VERSION + ' · ')
            and versions[0].endswith(' · ' + LABEL), f'expected one v{VERSION} {LABEL} protocol header')
    for marker in ['*End of protocol v', 'schema=', 'PROTOCOL: bdi_llm_protocol.md v',
                   '· Protocol: `bdi_llm_protocol.md` v', '· `INIT` · Protocol v']:
        values = re.findall(re.escape(marker) + r'(\S+)', text)
        require(values == [VERSION + ('.' if marker.startswith('*End') else '')],
                f'wrong or missing version for {marker}')
    learning(text)
    return text.encode('utf-8')


def learning(text):
    """Structure of the opt-in Learning release: Fixed stays the default."""
    lines = text.splitlines()
    require([s for s in lines if s.startswith('LEARN:')] ==
            ['LEARN: Fixed     (Axis E: Fixed · Learning; code e1)'],
            'expected Fixed as the one template default')
    require(len([s for s in lines if re.match(r'#+ Axis E\b', s)]) == 1 and len(
        [s for s in lines if s.startswith('**Fixed') and '*(default)*' in s]) == 1,
        'expected one Axis E with Fixed as the default')
    heads = [i for i, s in enumerate(lines) if re.match(r'#+ LESSONS\b', s)]
    require(len(heads) == 1, 'expected one LESSONS block')
    block = lines[heads[0] + 1:]
    block = block[:next((i for i, s in enumerate(block) if s.startswith('#')), len(block))]
    require(len([s for s in block if s.startswith('| ID | Status / eligibility |')]) == 1,
            'expected one LESSONS table')
    rows = [[c.strip() for c in s.split('|')[1:-1]] for s in lines if re.match(r'\| M\d\d \|', s)]
    require([r[0] for r in rows] == [f'M{i:02d}' for i in range(1, 15)] and all(
        len(r) == 4 and re.fullmatch(r'`[^`]+`', r[1]) and r[2].strip('`') in RESULTS and r[3]
        for r in rows) and rows[0][1:3] == ['`fixed`', '`IGNORE`'] and rows[-1][1:3] == ['`*`', '`IGNORE`'],
        'expected rows M01 to M14 once each and well formed')


def deliver(path, data, check):
    regular(path)
    name = path.relative_to(ROOT)
    if check:
        require(path.is_file() and path.read_bytes() == data, f'missing or stale {name}')
        print(f'OK {name}')
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        tmp = Path(temp.name)
        try:
            temp.write(data)
            temp.close()
            tmp.chmod(0o644)
            os.replace(tmp, path)
        finally:
            if tmp.exists():
                tmp.unlink()
    print(f'Built {name}')
