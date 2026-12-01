#!/usr/bin/env bash
# PreToolUse: permission policy for the Atuin MCP tools.
#
# A plugin cannot ship permission rules, so this hook carries them. The
# matcher in hooks.json selects only this plugin's Atuin server, so the hook
# never runs for other tools.
#
#   atuin_history                      allow
#   atuin_output, atuin_output_search  deny in the main session, ask in a subagent
#   anything else                      deny
#
# Captured output can be a megabyte and can hold client data. The main session
# is refused so the shell-history agent reads it and returns a few lines, and
# the agent asks first because that output goes to Anthropic.
#
# The last rule fails closed: the thread tools, atuin_submit_feedback and any
# tool a later Atuin release adds stay refused until this file lists them.
#
# A user deny or ask rule in settings still wins over "allow" from a hook.
set -uo pipefail

readonly PREFIX="mcp__plugin_atuin_atuin__"

# Exit code 2 blocks the call. Any other non-zero code would let it through,
# so a missing jq or unreadable input must not fall back to allowing.
if ! command -v jq >/dev/null 2>&1; then
  echo "atuin-guard: jq is required and was not found, so the Atuin tool call is blocked." >&2
  exit 2
fi

if ! fields=$(jq -r '[.tool_name // "", .agent_id // ""] | @tsv' 2>/dev/null); then
  echo "atuin-guard: the hook input was not valid JSON, so the Atuin tool call is blocked." >&2
  exit 2
fi
IFS=$'\t' read -r tool agent_id <<<"$fields"

if [[ -z "$tool" ]]; then
  echo "atuin-guard: the hook input has no tool_name, so the Atuin tool call is blocked." >&2
  exit 2
fi

emit() {
  jq -n --arg decision "$1" --arg reason "$2" '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: $decision,
      permissionDecisionReason: $reason
    }
  }'
}

# A name without the prefix is not this plugin's server, so it never gets a
# short name that could match a rule below.
short=""
[[ "$tool" == "$PREFIX"* ]] && short=${tool#"$PREFIX"}

case "$short" in
  atuin_history)
    emit allow "Atuin history search is read-only."
    ;;
  atuin_output | atuin_output_search)
    if [[ -z "$agent_id" ]]; then
      emit deny "Captured terminal output can be very long. Ask the atuin:shell-history agent to read it and return the relevant lines."
    else
      emit ask "This reads captured terminal output, which can hold client or personal data and is sent to Anthropic."
    fi
    ;;
  *)
    emit deny "This Atuin tool is not allowed. The thread tools and atuin_submit_feedback are refused on purpose, and a tool added by a later Atuin release stays refused until atuin-guard.sh lists it."
    ;;
esac
