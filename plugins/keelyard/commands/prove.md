---
description: Show what is proven in this session and what is still missing
allowed-tools: Bash(sh:*)
---
!`sh "${CLAUDE_PLUGIN_ROOT}/scripts/keelyard.sh" proof status`

Report what is proven and what is missing, from the output above. If tests are missing, run the project's
test command now and report the result; do not say the task is done until a passing run is recorded.
