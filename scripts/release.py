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
VERSION = '0.6.2'
KIT = '0.2.0'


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
            and 'Fixed-only' in versions[0], f'expected one Fixed-only v{VERSION} protocol header')
    for marker in ['*End of protocol v', 'schema=', 'PROTOCOL: bdi_llm_protocol.md v',
                   '· Protocol: `bdi_llm_protocol.md` v', '· `INIT` · Protocol v']:
        values = re.findall(re.escape(marker) + r'(\S+)', text)
        require(values == [VERSION + ('.' if marker.startswith('*End') else '')],
                f'wrong or missing version for {marker}')
    require('Fixed is the sole behaviour.' in text and not re.search(
        r'(?im)^(?:#+ (?:axis E|lessons)|LEARN:|\| M\d\d \|)', text), 'expected Fixed only')
    return text.encode('utf-8')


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
