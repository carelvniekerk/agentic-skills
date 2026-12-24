#!/usr/bin/env bash
# Acceptance tests for the orchestration plugin.
# Everything here is deterministic and free. The Sonnet gate and the Stop check
# are model calls, so their verdicts are probed by prompt-probe.sh instead.
set -uo pipefail

HERE=$(cd -P -- "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
ROOT=$(cd -P -- "$HERE/.." && pwd -P)
readonly ROOT
readonly HOOKS_JSON="$ROOT/hooks/hooks.json"
readonly SESSION_HOOK="$ROOT/hooks/session-context.py"
readonly TLDR_HOOK="$ROOT/hooks/tldr-gate.py"
readonly TLDR_SKILL="$ROOT/skills/reply-tldr/SKILL.md"
readonly MCP_JSON="$ROOT/.mcp.json"

pass=0
fail=0

# check <label> <expected> <actual>
check() {
  if [[ "$2" == "$3" ]]; then
    printf 'ok    %-62s\n' "$1"
    ((pass++))
  else
    printf 'FAIL  %-62s expected %q, got %q\n' "$1" "$2" "$3"
    ((fail++))
  fi
}

# --- session-context.py ------------------------------------------------------
out=$(printf '%s' '{"hook_event_name":"SessionStart"}' | "$SESSION_HOOK" 2>/dev/null)
check "session-context: exit code" 0 $?
check "session-context: stdout is one JSON document" true "$(jq -e . <<<"$out" >/dev/null 2>&1 && echo true || echo false)"
check "session-context: event name" SessionStart "$(jq -r '.hookSpecificOutput.hookEventName' <<<"$out")"
ctx=$(jq -r '.hookSpecificOutput.additionalContext' <<<"$out")
for name in orchestration:repo-map orchestration:call-sites orchestration:api-docs orchestration:delegate; do
  check "session-context: names $name" true "$([[ "$ctx" == *"$name"* ]] && echo true || echo false)"
done
check "session-context: facts, no imperative opener" false "$([[ "$ctx" =~ ^(Use|Always|Never|You must) ]] && echo true || echo false)"
for stdin in '' 'not json' '{"broken":'; do
  printf '%s' "$stdin" | "$SESSION_HOOK" >/dev/null 2>&1
  check "session-context: exit 0 on stdin '${stdin:-<empty>}'" 0 $?
done

# --- hooks.json --------------------------------------------------------------
check "hooks.json: valid JSON" true "$(python3 -m json.tool "$HOOKS_JSON" >/dev/null 2>&1 && echo true || echo false)"
check "hooks.json: events" "PreToolUse SessionStart Stop" "$(jq -r '.hooks | keys | join(" ")' "$HOOKS_JSON")"
check "SessionStart: exec form" "uv" "$(jq -r '.hooks.SessionStart[0].hooks[0].command' "$HOOKS_JSON")"
check "SessionStart: script through CLAUDE_PLUGIN_ROOT" true \
  "$(jq -r '.hooks.SessionStart[0].hooks[0].args | any(startswith("${CLAUDE_PLUGIN_ROOT}/"))' "$HOOKS_JSON")"

check "PreToolUse: matcher groups" "Bash" "$(jq -r '[.hooks.PreToolUse[].matcher] | sort | join(" ")' "$HOOKS_JSON")"
check "PreToolUse: six handlers" 6 "$(jq '(.hooks.PreToolUse[] | select(.matcher == "Bash") | .hooks) | length' "$HOOKS_JSON")"
check "PreToolUse: one rule per handler" \
  'Bash(curl *)|Bash(git clean *)|Bash(git push *)|Bash(git reset *)|Bash(rm *)|Bash(sudo *)' \
  "$(jq -r '[(.hooks.PreToolUse[] | select(.matcher == "Bash") | .hooks)[].if] | sort | join("|")' "$HOOKS_JSON")"
check "PreToolUse: handler fields identical" '["prompt|claude-sonnet-5-5|true|30|Sonnet gate"]' \
  "$(jq -c '[(.hooks.PreToolUse[] | select(.matcher == "Bash") | .hooks)[] | "\(.type)|\(.model)|\(.continueOnBlock)|\(.timeout)|\(.statusMessage)"] | unique' "$HOOKS_JSON")"
check "PreToolUse: one shared prompt" 1 "$(jq '[(.hooks.PreToolUse[] | select(.matcher == "Bash") | .hooks)[].prompt] | unique | length' "$HOOKS_JSON")"
check "PreToolUse: prompt reads \$ARGUMENTS" true "$(jq -r '(.hooks.PreToolUse[] | select(.matcher == "Bash") | .hooks)[0].prompt | contains("$ARGUMENTS")' "$HOOKS_JSON")"

check "PreToolUse: prompt allows the scratch folder" true "$(jq -r '(.hooks.PreToolUse[] | select(.matcher == "Bash") | .hooks)[0].prompt | contains("inside a scratch folder is fine")' "$HOOKS_JSON")"

check "Stop: two handlers, agent then command" "2 agent command" \
  "$(jq -r '.hooks.Stop | "\(map(.hooks | length) | add) \(.[0].hooks[0].type) \(.[1].hooks[0].type)"' "$HOOKS_JSON")"
check "Stop gate: exec form with uv" "uv" "$(jq -r '.hooks.Stop[1].hooks[0].command' "$HOOKS_JSON")"
check "Stop gate: script through CLAUDE_PLUGIN_ROOT" true \
  "$(jq -r '.hooks.Stop[1].hooks[0].args | any(. == "${CLAUDE_PLUGIN_ROOT}/hooks/tldr-gate.py")' "$HOOKS_JSON")"
check "Stop gate: data dir through CLAUDE_PLUGIN_DATA" true \
  "$(jq -r '.hooks.Stop[1].hooks[0].args | any(. == "${CLAUDE_PLUGIN_DATA}")' "$HOOKS_JSON")"
check "Stop gate: timeout 10" 10 "$(jq -r '.hooks.Stop[1].hooks[0].timeout' "$HOOKS_JSON")"
check "Stop: model claude-sonnet-5-5" claude-sonnet-5-5 "$(jq -r '.hooks.Stop[0].hooks[0].model' "$HOOKS_JSON")"
for needle in stop_hook_active transcript_path CLAUDE.md 'Run the relevant tests or checks' 'corrected text only' '$ARGUMENTS'; do
  check "Stop: prompt mentions $needle" true \
    "$(jq -r --arg n "$needle" '.hooks.Stop[0].hooks[0].prompt | contains($n)' "$HOOKS_JSON")"
done

# --- tldr-gate.py ------------------------------------------------------------
TLDR_DATA=$(mktemp -d "${TMPDIR:-/tmp}/tldr-gate.XXXXXX")
trap 'rm -rf "$TLDR_DATA"' EXIT

# words <n>: n prose words
words() { printf 'alpha %.0s' $(seq 1 "$1"); }
# stop_input <session> <stop_hook_active> <message>
stop_input() {
  jq -cn --arg s "$1" --argjson a "$2" --arg m "$3" \
    '{hook_event_name: "Stop", session_id: $s, stop_hook_active: $a, last_assistant_message: $m}'
}
# fresh: a new empty data directory
fresh() { mktemp -d "$TLDR_DATA/case.XXXXXX"; }
# gate <data dir> <stdin> [VAR=value ...]: prints stdout and stores the exit code in a file,
# because gate runs in a command substitution and a variable would not survive it.
gate() {
  local dir=$1 input=$2 out
  shift 2
  out=$(printf '%s' "$input" | env "$@" "$TLDR_HOOK" --data-dir "$dir" 2>/dev/null)
  printf '%s' "$?" >"$TLDR_DATA/.rc"
  printf '%s' "$out"
}
gate_rc() { cat "$TLDR_DATA/.rc"; }

para=$(words 120)
long=$(words 600)
d=$(fresh)

out=$(gate "$d" "$(stop_input s1 false "$(words 100)")")
check "tldr-gate: silent for a 100-word reply" "" "$out"
check "tldr-gate: exit 0 for a short reply" 0 "$(gate_rc)"

d=$(fresh)
out=$(gate "$d" "$(stop_input s1 false "$long")")
check "tldr-gate: a 600-word reply gives one JSON document" true "$(jq -e . <<<"$out" >/dev/null 2>&1 && echo true || echo false)"
check "tldr-gate: event name" Stop "$(jq -r '.hookSpecificOutput.hookEventName' <<<"$out")"
ctx=$(jq -r '.hookSpecificOutput.additionalContext' <<<"$out")
check "tldr-gate: note states the word count" true "$([[ "$ctx" == *"about 600 words"* ]] && echo true || echo false)"
check "tldr-gate: note names the skill" true "$([[ "$ctx" == *"orchestration:reply-tldr"* ]] && echo true || echo false)"
check "tldr-gate: facts, no imperative opener" false "$([[ "$ctx" =~ ^(Use|Always|Never|You must|Write|Run) ]] && echo true || echo false)"
check "tldr-gate: exit 0 when it fires" 0 "$(gate_rc)"

d=$(fresh)
out=$(gate "$d" "$(stop_input s1 false $'```python\n'"$long"$'\n```\nDone.')")
check "tldr-gate: silent when the length is code" "" "$out"
out=$(gate "$d" "$(stop_input s2 false $'Intro.\n```\n'"$long")")
check "tldr-gate: an unclosed fence hides the rest" "" "$out"
out=$(gate "$d" "$(stop_input s3 false "$long"$'\n\nWhich option do you want?')")
check "tldr-gate: silent when the reply ends in a question" "" "$out"
out=$(gate "$d" "$(stop_input s4 false "$long"$'\n\n**Which option?**')")
check "tldr-gate: a question wrapped in bold still counts" "" "$out"
out=$(gate "$d" "$(stop_input s5 false $'TL;DR: done.\n\n'"$long")")
check "tldr-gate: silent when a TL;DR opens the reply" "" "$out"
out=$(gate "$d" "$(stop_input s6 false "$long"$'\n\n## Summary\nDone.')")
check "tldr-gate: silent when a Summary heading closes the reply" "" "$out"
out=$(gate "$d" "$(stop_input s7 false $'**Bottom line:** done.\n\n'"$long")")
check "tldr-gate: silent when a bottom line opens the reply" "" "$out"
mid="$para"$'\n\n'"$para"$'\n\n'"$para"$'\n\n'"Summary of costs: $(words 5)"$'\n\n'"$para"$'\n\n'"$para"$'\n\n'"$para"
out=$(gate "$d" "$(stop_input s8 false "$mid")")
check "tldr-gate: a summary word in the middle does not suppress it" Stop \
  "$(jq -r '.hookSpecificOutput.hookEventName // empty' <<<"$out")"

d=$(fresh)
out=$(gate "$d" "$(stop_input s1 true "$long")")
check "tldr-gate: silent when stop_hook_active is true" "" "$out"
out=$(gate "$d" "$(stop_input s1 false "$long")" ORCHESTRATION_TLDR=off)
check "tldr-gate: silent with ORCHESTRATION_TLDR=off" "" "$out"
out=$(gate "$d" "$(stop_input s1 false "$long")" ORCHESTRATION_TLDR=OFF)
check "tldr-gate: the switch ignores case" "" "$out"

# Cooldown: a note, then silence for two replies, then a note again.
d=$(fresh)
in=$(stop_input c1 false "$long")
first=$(gate "$d" "$in")
second=$(gate "$d" "$in")
third=$(gate "$d" "$(stop_input c1 false "$(words 20)")")
fourth=$(gate "$d" "$in")
fifth=$(gate "$d" "$in")
check "tldr-gate: cooldown, first reply fires" Stop "$(jq -r '.hookSpecificOutput.hookEventName' <<<"$first")"
check "tldr-gate: cooldown, next reply is silent" "" "$second"
check "tldr-gate: cooldown, a short reply still counts" "" "$third"
check "tldr-gate: cooldown, the fourth reply fires again" Stop "$(jq -r '.hookSpecificOutput.hookEventName' <<<"$fourth")"
check "tldr-gate: cooldown, then silent again" "" "$fifth"
check "tldr-gate: log holds one verdict per reply" "fire cooldown short fire cooldown" \
  "$(jq -r '.verdict' "$d/tldr-gate.log" | paste -sd' ' -)"
out=$(gate "$d" "$(stop_input other false "$long")")
check "tldr-gate: another session has its own cooldown" Stop "$(jq -r '.hookSpecificOutput.hookEventName' <<<"$out")"

d=$(fresh)
gate "$d" "$(stop_input c1 false "$long")" ORCHESTRATION_TLDR_COOLDOWN=1 >/dev/null
out=$(gate "$d" "$(stop_input c1 false "$long")" ORCHESTRATION_TLDR_COOLDOWN=1)
check "tldr-gate: ORCHESTRATION_TLDR_COOLDOWN=1 allows back-to-back notes" Stop "$(jq -r '.hookSpecificOutput.hookEventName' <<<"$out")"

d=$(fresh)
out=$(gate "$d" "$(stop_input m1 false "$(words 200)")" ORCHESTRATION_TLDR_MIN_WORDS=100)
check "tldr-gate: ORCHESTRATION_TLDR_MIN_WORDS lowers the threshold" Stop "$(jq -r '.hookSpecificOutput.hookEventName' <<<"$out")"
out=$(gate "$d" "$(stop_input m2 false "$(words 200)")" ORCHESTRATION_TLDR_MIN_WORDS=lots)
check "tldr-gate: a bad threshold falls back to the default" "" "$out"

# Delegated T3 Code sessions: the parent reads the reply, so no note.
d=$(fresh)
marker='[T3 Code: the agent in T3 thread "abc" sent this message, not the user.]'
# transcript <name> <jq content expression>: a one-prompt transcript after a meta entry
transcript() {
  {
    jq -cn '{type: "user", isMeta: true, message: {content: "meta"}}'
    jq -cn --arg m "$marker" "{type: \"user\", message: {content: $2}}"
  } >"$TLDR_DATA/$1"
  printf '%s' "$TLDR_DATA/$1"
}
# with_transcript <session> <path>
with_transcript() { stop_input "$1" false "$long" | jq -c --arg t "$2" '.transcript_path = $t'; }
out=$(gate "$d" "$(with_transcript g1 "$(transcript string.jsonl '($m + " Review this.")')")")
check "tldr-gate: silent in a delegated session" "" "$out"
check "tldr-gate: logs the delegated verdict" delegated "$(jq -r '.verdict' "$d/tldr-gate.log")"
out=$(gate "$d" "$(with_transcript g2 "$(transcript list.jsonl '[{type: "text", text: $m}]')")")
check "tldr-gate: silent when the delegated prompt is a block list" "" "$out"
out=$(gate "$d" "$(with_transcript g3 "$(transcript own.jsonl '"Please look at this."')")")
check "tldr-gate: fires in the user's own session" Stop "$(jq -r '.hookSpecificOutput.hookEventName // empty' <<<"$out")"
out=$(gate "$d" "$(with_transcript g4 "$TLDR_DATA/missing.jsonl")")
check "tldr-gate: fires when the transcript cannot be read" Stop "$(jq -r '.hookSpecificOutput.hookEventName // empty' <<<"$out")"

# Fail open: every bad input exits 0 and prints nothing.
d=$(fresh)
for stdin in '' 'not json' '[]' '{"broken":' '{"stop_hook_active":false}' '{"last_assistant_message":7}'; do
  out=$(gate "$d" "$stdin")
  check "tldr-gate: exit 0 and silent on stdin '${stdin:-<empty>}'" "0|" "$(gate_rc)|$out"
done
out=$(printf '%s' "$(stop_input n1 false "$long")" | "$TLDR_HOOK" 2>/dev/null)
check "tldr-gate: silent without --data-dir" "" "$out"
out=$(gate '${CLAUDE_PLUGIN_DATA}' "$(stop_input n1 false "$long")")
check "tldr-gate: silent when the placeholder was not substituted" "" "$out"
out=$(gate /dev/null/state "$(stop_input n1 false "$long")")
check "tldr-gate: silent when the data directory is unwritable" "0|" "$(gate_rc)|$out"

# Privacy: the log holds counts and verdicts, never reply text.
d=$(fresh)
gate "$d" "$(stop_input p1 false "ZZMARKERZZ $long")" >/dev/null
check "tldr-gate: log has no reply text" 0 "$(grep -c ZZMARKERZZ "$d/tldr-gate.log" "$d/state.json" | awk -F: '{s+=$2} END {print s}')"
check "tldr-gate: log fields" "ts session words min_words verdict" "$(jq -r 'keys_unsorted | join(" ")' "$d/tldr-gate.log")"

# The hook note names a skill that exists, and the skill is invocable by that name.
check "reply-tldr: skill directory exists" true "$([[ -f "$TLDR_SKILL" ]] && echo true || echo false)"
check "reply-tldr: name matches directory" reply-tldr "$(sed -n 's/^name: *//p' "$TLDR_SKILL" | head -n1)"
check "reply-tldr: hook note names orchestration:reply-tldr" true "$(grep -q 'orchestration:reply-tldr' "$TLDR_HOOK" && echo true || echo false)"
desc=$(awk '/^---$/{n++; next} n==1' "$TLDR_SKILL" | awk '/^description:/{f=1; next} /^[a-z-]+:/{f=0} f' | tr -s ' \n' ' ')
check "reply-tldr: description within 1,024 characters" true "$([[ ${#desc} -le 1024 ]] && echo true || echo false)"
check "reply-tldr: description routes research briefs to research:tldr" true "$([[ "$desc" == *"research:tldr"* ]] && echo true || echo false)"
check "reply-tldr: no tool grant" false "$(awk '/^---$/{n++; next} n==1' "$TLDR_SKILL" | grep -q '^allowed-tools:' && echo true || echo false)"

# --- code graph -------------------------------------------------------------
check ".mcp.json: one Graphicle server, fixed to this folder's project" "graphicle mcp --tools all --project ." \
  "$(jq -r '.mcpServers.graphicle | "\(.command) \(.args | join(" "))"' "$MCP_JSON")"
check ".mcp.json: only the graphicle server" graphicle "$(jq -r '.mcpServers | keys | join(" ")' "$MCP_JSON")"
# --or-workspace would serve every synced client repository, and --allow-learning adds the write tools.
check ".mcp.json: no workspace or learning flag" false \
  "$(jq -r '.mcpServers.graphicle.args | any(. == "--or-workspace" or . == "--workspace" or . == "--allow-learning")' "$MCP_JSON")"
check "hooks.json: no graph-index hook" false "$(jq -r '[.. | strings] | any(contains("graph-index"))' "$HOOKS_JSON")"

# --tools all publishes 23 tools, graph_link (which persists edges) among them, so an agent may list only these read tools.
readonly GRAPH_READ_TOOLS="repository_status repository_files query_graph get_node get_neighbors shortest_path get_community god_nodes graph_stats"
for agent in repo-map call-sites; do
  graph_tools=$(sed -n 's/^tools: *//p' "$ROOT/agents/$agent.md" | tr ',' '\n' | sed -n 's/^ *mcp__plugin_orchestration_graphicle__//p')
  outside=""
  for t in $graph_tools; do [[ " $GRAPH_READ_TOOLS " == *" $t "* ]] || outside+="$t "; done
  check "agent $agent: graph tools are Graphicle read tools" "" "$outside"
  check "agent $agent: has graph tools" true "$([[ -n "$graph_tools" ]] && echo true || echo false)"
  check "agent $agent: no codebase-memory tool left" false "$(grep -q 'codebase-memory' "$ROOT/agents/$agent.md" && echo true || echo false)"
  missing=""
  for t in $graph_tools; do grep -q "mcp__plugin_orchestration_graphicle__$t" "$ROOT/skills/setup/SKILL.md" || missing+="$t "; done
  check "agent $agent: setup grants every graph tool it lists" "" "$missing"
done
check "delegate skill: no codebase-memory left" false "$(grep -q 'codebase-memory' "$ROOT/skills/delegate/SKILL.md" && echo true || echo false)"
# The agents have no Bash tool, so the delegate skill carries the setup step, and only with the flags that keep it to the data folder.
check "delegate skill: names the contained setup command" true \
  "$(grep -q 'graphicle setup --clients none --no-hooks --no-capture --no-instructions' "$ROOT/skills/delegate/SKILL.md" && echo true || echo false)"
check "agents: first-line fallback names graphicle setup" 2 "$(grep -l 'the repository is probably not set up for Graphicle (`graphicle setup` does that)' "$ROOT"/agents/*.md | wc -l | tr -d ' ')"

# ruff.toml targets py314, which formats except (A, B) as except A, B. That is a
# syntax error before 3.14, so every hook must declare the matching floor.
for hook in "$ROOT"/hooks/*.py; do
  check "hook $(basename "$hook"): requires-python is >=3.14" true \
    "$(rg -q '^# requires-python = ">=3\.14"$' "$hook" && echo true || echo false)"
done

# --- agents ------------------------------------------------------------------
for agent in repo-map call-sites api-docs; do
  file="$ROOT/agents/$agent.md"
  fm=$(awk '/^---$/{n++; next} n==1' "$file")
  tools=$(sed -n 's/^tools: *//p' <<<"$fm")
  check "agent $agent: model haiku" haiku "$(sed -n 's/^model: *//p' <<<"$fm")"
  check "agent $agent: name matches file" "$agent" "$(sed -n 's/^name: *//p' <<<"$fm")"
  check "agent $agent: no write, shell or delegation tool" false \
    "$([[ ", $tools," =~ ,\ (Write|Edit|NotebookEdit|Bash|Agent), ]] && echo true || echo false)"
  check "agent $agent: no ignored plugin-agent field" false \
    "$([[ "$fm" =~ (^|$'\n')(hooks|mcpServers|permissionMode|initialPrompt): ]] && echo true || echo false)"
  check "agent $agent: tells the agent not to consult the advisor" true \
    "$(grep -q 'Do not consult the advisor' "$file" && echo true || echo false)"
  # Ten is the house ceiling for an agent's tool list, counting MCP tools. Subagents
  # see every tool definition up front, so a longer list makes selection less reliable.
  tool_count=$(tr ',' '\n' <<<"$tools" | sed '/^ *$/d' | wc -l | tr -d ' ')
  check "agent $agent: at most ten tools" true "$([[ $tool_count -le 10 ]] && echo true || echo false)"
  check "agent $agent: sets maxTurns as a backstop" true \
    "$([[ "$fm" =~ (^|$'\n')maxTurns:\ [0-9]+ ]] && echo true || echo false)"
done

# --- whole plugin ------------------------------------------------------------
check "no ../ path out of the plugin" "" "$(cd "$ROOT" && rg -n --glob '!tests/**' '\.\./' . || true)"
# tests/ is excluded because this file holds the pattern itself.
check "no em or en dash" "" "$(cd "$ROOT" && rg -n --glob '!tests/**' '[—–]' . || true)"
# The setup skill names the old bare files under ~/.claude/agents/ on purpose.
check "agents named only with the orchestration: prefix" "" \
  "$(rg -n -P '(?<!orchestration:)(?<![\w-])(repo-map|call-sites|api-docs)(?![\w-])' "$ROOT/skills" "$ROOT/hooks" --glob '!*.json' | grep -v '\.claude/agents/' || true)"
for script in "$SESSION_HOOK" "$TLDR_HOOK" "$HERE/acceptance.sh" "$HERE/prompt-probe.sh" "$HERE/stop-probe.sh"; do
  check "executable: ${script#"$ROOT"/}" true "$([[ -x "$script" ]] && echo true || echo false)"
done

printf '\n%d passed, %d failed\n' "$pass" "$fail"
((fail == 0))
