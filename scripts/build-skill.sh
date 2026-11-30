#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
#
# Regenerate and package the bdi-llm Claude skill from the canonical protocol.
#
#   scripts/build-skill.sh           copy the protocol into the skill, check, package dist/bdi-llm.skill
#   scripts/build-skill.sh --check   check only (no copy, no package); exits non-zero on any mismatch
#
# Checks:
#   1. SKILL.md states the same version as bdi_llm_protocol.md (metadata.version and the body line).
#   2. The skill's references/bdi_llm_protocol.md is byte-identical to the canonical protocol.
#
# Needs bash and python3 (used for hashing and zipping, so it runs the same on Linux, WSL and macOS).

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROTOCOL="$ROOT/bdi_llm_protocol.md"
SKILL_DIR="$ROOT/claude/skills/bdi-llm"
SKILL_MD="$SKILL_DIR/SKILL.md"
COPY="$SKILL_DIR/references/bdi_llm_protocol.md"
DIST="$ROOT/dist"

check_only=false
case "${1:-}" in
  --check) check_only=true ;;
  "") ;;
  *) echo "usage: $0 [--check]" >&2; exit 2 ;;
esac

fail() { echo "✗ $*" >&2; exit 1; }

[ -f "$PROTOCOL" ] || fail "missing $PROTOCOL"
[ -f "$SKILL_MD" ] || fail "missing $SKILL_MD"

# The protocol states its version on its second line of metadata: "`bdi_llm_protocol.md` · Version X.Y.Z · …"
proto_ver="$(sed -n 's/^`bdi_llm_protocol\.md` · Version \([0-9][0-9.]*\) .*/\1/p' "$PROTOCOL" | head -n 1)"
[ -n "$proto_ver" ] || fail "could not read the version line in bdi_llm_protocol.md"

meta_ver="$(sed -n 's/^  version: *"\{0,1\}\([0-9][0-9.]*\)"\{0,1\} *$/\1/p' "$SKILL_MD" | head -n 1)"
body_ver="$(sed -n 's/^\*\*Protocol version: \([0-9][0-9.]*\)\.\*\*.*/\1/p' "$SKILL_MD" | head -n 1)"

[ "$meta_ver" = "$proto_ver" ] || fail "SKILL.md metadata.version is '${meta_ver:-none}', protocol is $proto_ver"
[ "$body_ver" = "$proto_ver" ] || fail "SKILL.md 'Protocol version' line is '${body_ver:-none}', protocol is $proto_ver"
echo "✓ versions agree: $proto_ver"

if ! $check_only; then
  mkdir -p "$(dirname "$COPY")"
  cp "$PROTOCOL" "$COPY"
fi

[ -f "$COPY" ] || fail "missing $COPY (run without --check to generate it)"
cmp -s "$PROTOCOL" "$COPY" || fail "references/bdi_llm_protocol.md differs from bdi_llm_protocol.md (run scripts/build-skill.sh)"

python3 - "$PROTOCOL" "$COPY" <<'PY'
import hashlib, sys
for p in sys.argv[1:]:
    print(f"  {hashlib.md5(open(p, 'rb').read()).hexdigest()}  {p}")
PY
echo "✓ skill copy matches the protocol"

$check_only && exit 0

mkdir -p "$DIST"
python3 - "$SKILL_DIR" "$DIST/bdi-llm.skill" <<'PY'
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
skip = {".DS_Store", "Thumbs.db"}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames[:] = sorted(d for d in dirnames if d not in {"__pycache__", "evals"})
        for name in sorted(filenames):
            if name in skip or name.endswith(".pyc"):
                continue
            full = os.path.join(dirpath, name)
            arc = os.path.join("bdi-llm", os.path.relpath(full, src))
            z.write(full, arc)
            print(f"  + {arc}")
PY
echo "✓ packaged $DIST/bdi-llm.skill"
