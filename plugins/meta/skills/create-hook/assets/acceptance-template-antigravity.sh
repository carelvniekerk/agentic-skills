#!/usr/bin/env bash
# Acceptance tests for an Antigravity PreToolUse run_command hook.
# Copy to <plugin>/tests/, point HOOK at the handler and fill in HOOK_ARGS and the
# two case arrays. PLUGIN is the folder that holds hooks.json, such as .agents for
# a project hook. Antigravity lets the call through when a hook exits non-zero or prints
# something it cannot parse, so both count as failures here.
set -uo pipefail

HERE=$(cd -P -- "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
readonly PLUGIN="${PLUGIN:-$HERE/..}"
HOOK="${HOOK:-$PLUGIN/scripts/CHANGE-ME.sh}"
# A relative path would stop resolving after the cd in decide().
[[ "$HOOK" == /* ]] || HOOK="$PWD/$HOOK"
readonly HOOK
# Arguments that hooks.json passes to the script.
HOOK_ARGS=(antigravity)
# Match the timeout in hooks.json. A hook that runs longer lets the call through.
readonly LIMIT="${LIMIT:-30}"

# Commands the hook must block. Include the forms an agent really produces:
# leading VAR=value, chained &&, absolute binary paths, refspecs, quoting.
deny_cases=(
  "CHANGE-ME dangerous command"
)

# Commands the hook must leave alone, especially near misses that share words
# with the deny cases.
allow_cases=(
  "CHANGE-ME harmless command"
)

pass=0
fail=0

event() {
  jq -nc --arg cmd "$1" \
    '{hookEventName: "PreToolUse", stepIdx: 0, cwd: "/tmp", workspacePaths: ["/tmp"],
      toolCall: {id: "test", name: "run_command", args: {CommandLine: $cmd}}}'
}

# Print allow, deny, ask, conditional or error:<why>. An error means Antigravity
# would allow, and so may conditional, which passes anything approved earlier.
decide() {
  local out rc start=$SECONDS
  # Antigravity runs a plugin hook from the plugin folder with PLUGIN_ROOT set.
  out=$(event "$1" | (cd "$PLUGIN" && PLUGIN_ROOT="$PWD" "$HOOK" ${HOOK_ARGS[@]+"${HOOK_ARGS[@]}"}) 2>/dev/null)
  rc=$?
  if ((SECONDS - start >= LIMIT)); then
    echo "error:timeout"
    return
  fi
  if ((rc != 0)); then
    echo "error:exit-$rc"
    return
  fi
  if [[ -z "$out" ]]; then
    echo "error:no-output"
    return
  fi
  jq -rs '
    if length != 1 or (.[0] | type) != "object" then "error:bad-json"
    elif (.[0] | keys - ["decision", "reason", "overwrite", "permissionOverrides"]) != []
      then "error:unknown-key"
    else
      (.[0].decision // "allow") as $d
      | if $d == "allow" or $d == "auto_approve" then "allow"
        elif $d == "deny" then "deny"
        elif $d == "deny_unless_prior_grant" then "conditional"
        elif $d == "ask" or $d == "force_ask" then "ask"
        else "error:bad-decision" end
    end' <<<"$out" 2>/dev/null || echo "error:bad-json"
}

check() {
  local expect="$1" cmd="$2" got
  got=$(decide "$cmd")
  if [[ "$got" == "$expect" ]]; then
    printf 'ok    %-6s %s\n' "$got" "$cmd"
    ((pass++))
  else
    printf 'FAIL  expected %s, got %s: %s\n' "$expect" "$got" "$cmd"
    ((fail++))
  fi
}

[[ -x "$HOOK" ]] || { echo "Hook not found or not executable: $HOOK" >&2; exit 1; }

for c in "${deny_cases[@]}"; do check deny "$c"; done
for c in "${allow_cases[@]}"; do check allow "$c"; done

printf '\n%d passed, %d failed\n' "$pass" "$fail"
((fail == 0))
