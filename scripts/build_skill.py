# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
"""Generate a deterministic Claude skill from the launcher template and protocol."""
import hashlib
import io
import re
import sys
import zipfile
from release import ROOT, VERSION, deliver, protocol, regular, require

args = sys.argv[1:]
require(args in ([], ['--check'], ['--check-package']),
        'usage: build-skill.sh [--check|--check-package]')
reference = protocol()
template = ROOT / 'scripts/claude-launcher.md.in'
regular(template)
raw = template.read_bytes()
require(b'\r' not in raw and raw.count(b'@VERSION@') == 2 and raw.count(b'@DIGEST@') == 1,
        'bad launcher template')
launcher = raw.replace(b'@VERSION@', VERSION.encode()).replace(
    b'@DIGEST@', hashlib.sha256(reference).hexdigest().encode())
header = launcher.decode('utf-8').split('---\n')
require(len(header) == 3 and not header[0], 'bad front matter delimiters')
fields = header[1].splitlines()
require(len(fields) == 5 and fields[0] == 'name: bdi-llm' and
        re.fullmatch(r'description: "[^"<>]{1,1024}"', fields[1]) and
        fields[2:] == ['license: Apache-2.0', 'metadata:', f'  version: "{VERSION}"'],
        'unexpected or duplicate launcher metadata')
require(f'**Protocol version: {VERSION}.**' in header[2] and
        '(references/bdi_llm_protocol.md)' in header[2] and
        all(x not in header[2].lower() for x in ('halt on a failed verify',
            'commit and tag in repo mode', 'run every stored probe')),
        'launcher binding or obsolete rule')
expected = {'SKILL.md': launcher, 'references/bdi_llm_protocol.md': reference}
folder = ROOT / 'claude/skills/bdi-llm'
package = ROOT / 'dist/bdi-llm.skill'
regular(package)
for name, payload in expected.items():
    regular(folder / name)
    deliver(folder / name, payload, bool(args))

# Stored entries make bytes identical across zlib versions. Only these two files ship.
buffer = io.BytesIO()
with zipfile.ZipFile(buffer, 'w') as archive:
    for name, payload in expected.items():
        entry = zipfile.ZipInfo('bdi-llm/' + name, (1980, 1, 1, 0, 0, 0))
        entry.create_system = 3
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, payload)
if args != ['--check'] or package.exists():
    deliver(package, buffer.getvalue(), bool(args))
    with zipfile.ZipFile(package) as archive:
        require(archive.testzip() is None and archive.namelist() ==
                ['bdi-llm/' + key for key in expected], 'bad archive members or CRC')
    print('SHA-256', hashlib.sha256(buffer.getvalue()).hexdigest())
