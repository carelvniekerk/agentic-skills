#!/usr/bin/env bash
# Acceptance tests for atuin-guard.sh.
# Feeds the hook real PreToolUse events on stdin and checks each decision.
set -uo pipefail

HERE=$(cd -P -- "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
readonly HOOK="$HERE/../hooks/atuin-guard.sh"
readonly P="mcp__plugin_atuin_atuin__"

pass=0
fail=0

# Print the hook's decision as "<decision>" or "exit:<rc>".
run_hook() {
  local out rc
  out=$(printf '%s' "$1" | "$HOOK" 2>/dev/null)
  rc=$?
  ((rc != 0)) && {
    printf 'exit:%s' "$rc"
    return
  }
  jq -r '.hookSpecificOutput.permissionDecision // "malformed"' <<<"$out"
}

# check <label> <expected> <actual>
check() {
  if [[ "$3" == "$2" ]]; then
    printf 'ok    %s\n' "$1"
    ((pass++))
  else
    printf 'FAIL  %-52s expected %s, got %s\n' "$1" "$2" "$3"
    ((fail++))
  fi
}

event() { # event <tool> [agent_id]
  jq -n --arg tool "$1" --arg agent "${2:-}" '
    {hook_event_name: "PreToolUse", tool_name: $tool, tool_input: {}}
    + (if $agent == "" then {} else {agent_id: $agent, agent_type: "atuin:shell-history"} end)'
}

check "history, main session" allow "$(run_hook "$(event "${P}atuin_history")")"
check "history, subagent" allow "$(run_hook "$(event "${P}atuin_history" a1)")"
check "output, main session" deny "$(run_hook "$(event "${P}atuin_output")")"
check "output, subagent" ask "$(run_hook "$(event "${P}atuin_output" a1)")"
check "output search, main session" deny "$(run_hook "$(event "${P}atuin_output_search")")"
check "output search, subagent" ask "$(run_hook "$(event "${P}atuin_output_search" a1)")"
check "threads search, subagent" deny "$(run_hook "$(event "${P}atuin_threads_search" a1)")"
check "threads list, main session" deny "$(run_hook "$(event "${P}atuin_threads_list")")"
check "threads read, main session" deny "$(run_hook "$(event "${P}atuin_threads_read")")"
check "submit feedback, subagent" deny "$(run_hook "$(event "${P}atuin_submit_feedback" a1)")"
check "unknown future tool" deny "$(run_hook "$(event "${P}atuin_something_new")")"
check "tool without the plugin prefix" deny "$(run_hook "$(event "atuin_history")")"
check "empty agent_id counts as main session" deny "$(run_hook '{"tool_name":"'"${P}"'atuin_output","agent_id":""}')"
check "invalid JSON blocks with exit 2" exit:2 "$(run_hook 'not json')"
check "empty input blocks with exit 2" exit:2 "$(run_hook '')"

# Without jq the hook must block, not wave the call through.
no_jq=$(mktemp -d)
ln -s "$(command -v bash)" "$no_jq/bash"
out=$(printf '%s' "$(event "${P}atuin_history")" | PATH="$no_jq" "$no_jq/bash" "$HOOK" 2>/dev/null)
check "missing jq blocks with exit 2" 2 "$?"
rm -rf "$no_jq"

printf '\n%d passed, %d failed\n' "$pass" "$fail"
((fail == 0))
