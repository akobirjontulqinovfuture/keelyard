#!/bin/sh
# Runs keelyard for the Claude Code plugin: the installed CLI first, then uvx or pipx.
# A missing keelyard never breaks the session: hooks exit 0 and print how to install it.
KEELYARD_PLUGIN=1
export KEELYARD_PLUGIN
if command -v keelyard >/dev/null 2>&1; then
  exec keelyard "$@"
fi
if command -v uvx >/dev/null 2>&1; then
  exec uvx --quiet keelyard "$@"
fi
if command -v pipx >/dev/null 2>&1; then
  exec pipx run --quiet keelyard "$@"
fi
echo "keelyard is not installed. Install it with: pipx install keelyard (or: pip install keelyard)" >&2
exit 0
