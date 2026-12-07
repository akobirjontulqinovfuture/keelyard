---
description: Undo recent edits with keelyard rewind
argument-hint: [step]
allowed-tools: Bash(sh:*)
---
!`sh "${CLAUDE_PLUGIN_ROOT}/scripts/keelyard.sh" rewind list -n 15`

If a step was given ($ARGUMENTS), run `sh "${CLAUDE_PLUGIN_ROOT}/scripts/keelyard.sh" rewind to $ARGUMENTS --dry-run`,
show the user which files would change, and after they agree run it again without `--dry-run`.
Otherwise show the steps above and ask which one to go back to.
After rewinding, tell the user that `/keelyard:undo` again, or `keelyard rewind undo`, takes the rewind back.
