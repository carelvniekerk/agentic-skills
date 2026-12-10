#!/usr/bin/env bash
# SessionStart (startup): remind the user once a week when the project backup or
# the retrospectives are older than a week.
#
# Fails open and prints nothing unless something is due. SessionStart cannot
# block, and a broken reminder must not cost the user a session.
set -uo pipefail

readonly WEEK_MINUTES=10080

root=${CODE_PROJECTS_ROOT:-$HOME/.claude/projects}
cache=${CODE_PROJECTS_CACHE:-$HOME/.cache/code-projects}
stamp="$cache/reminded"

# A file is fresh when it exists and changed within the week.
fresh() {
  [[ -n "$(find "$1" -prune -mmin "-$WEEK_MINUTES" 2>/dev/null)" ]]
}

# Someone who never set up the backup or ran a retro gets no reminder.
[[ -e "$root/.git" || -f "$root/retro-state.json" ]] || exit 0
fresh "$stamp" && exit 0

due=()
# vault.py rewrites state.json on every push and retro_state.py rewrites
# retro-state.json on every record, so their ages are the last run of each.
if [[ -e "$root/.git" ]] && ! fresh "$cache/state.json"; then
  due+=("no backup has been pushed (/code-projects:backup)")
fi
fresh "$root/retro-state.json" || due+=("no retrospective has run (/code-projects:retro)")
((${#due[@]})) || exit 0

# Stamped before printing, so parallel sessions do not repeat the reminder.
mkdir -p "$cache" && touch "$stamp" || exit 0

message="code-projects: in the last week ${due[0]}"
((${#due[@]} > 1)) && message+=" and ${due[1]}"
printf '{"systemMessage": "%s."}\n' "$message"
