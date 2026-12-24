#!/usr/bin/env bash
# Point Git at the version-controlled hook directory. Run once per clone:
#     bash scripts/install-hooks.sh
# Equivalent direct command:
#     git config core.hooksPath .githooks
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git config core.hooksPath .githooks
chmod +x .githooks/* 2>/dev/null || true
echo "core.hooksPath = $(git config core.hooksPath)"
echo "hooks: $(ls .githooks)"
