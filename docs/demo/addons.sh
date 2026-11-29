#!/usr/bin/env bash
# The add-ons recording. Every line is real keelyard output in a throwaway project.
#   asciinema rec --cols 132 --rows 30 -c "bash docs/demo/addons.sh" addons.cast && agg addons.cast docs/img/addons.gif
set -euo pipefail
export HOME=$(mktemp -d)
D=$HOME/app && mkdir -p "$D" && cd "$D" && git init -q
type() { printf '\033[38;5;245m$\033[0m '; for ((i = 0; i < ${#1}; i++)); do printf '%s' "${1:i:1}"; sleep 0.03; done; sleep 0.35; echo; }
say() { printf '\033[38;5;242m# %s\033[0m\n' "$1"; sleep 1.1; }
run() { type "$1"; eval "$1"; sleep "${2:-1.6}"; echo; }

clear
printf '\033[1mkeelyard add\033[0m\033[38;5;245m  well-known agent skills and MCP servers, one command, nothing by default\033[0m\n\n'
sleep 1.5
run "keelyard add --list" 3.5
clear
say "Add a skill pack for Claude Code and Codex. Only names + descriptions load until a skill is used."
run "keelyard add superpowers --agent claude --agent codex" 2.0
run "keelyard add context7 --agent claude" 2.0
say "No license in the upstream repo? keelyard links to it instead of copying."
run "keelyard add genkit" 2.2
run "keelyard remove superpowers" 2.5
