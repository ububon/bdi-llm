#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail
unset PYTHONOPTIMIZE
export PYTHONUTF8=1
cd "$(dirname "$0")/.."
# Verify tracked files first. Never hide drift by rebuilding before checking.
bash scripts/build-skill.sh --check
bash scripts/build-ba-kit.sh --check
bash scripts/build-skill.sh
bash scripts/build-ba-kit.sh
bash scripts/build-skill.sh --check-package
bash scripts/build-ba-kit.sh --check
python3 -B -m unittest discover -s tests -v
