#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Umberto Bonollo
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail
exec python3 -B "$(dirname "$0")/build_skill.py" "$@"
