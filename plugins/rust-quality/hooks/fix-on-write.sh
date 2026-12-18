#!/usr/bin/env bash
# PostToolUse: format Rust files silently, report nothing unless the copy on disk changed.
# Only rustfmt runs here. clippy --fix works on a whole package, builds it and may
# rewrite files that were not written this turn, so it is left to the Stop hook,
# which reports its findings and does not apply them.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

file=$(jq -r '.tool_input.file_path // empty' <<<"$(cat)")
is_rust_file "$file" || exit 0

if ! tool_works rustfmt; then
  echo "fix-on-write: rustfmt is not reachable (rustup component add rustfmt), so $file was left as written." >&2
  exit 0
fi

before=$(digest "$file")

# The edition is passed explicitly, because rustfmt reads none from Cargo.toml when
# it is given a file. rustfmt.toml is still found from the file's own directory.
# The exit code is ignored on purpose: a file that does not parse is left as it is,
# and the Stop hook reports why.
rustfmt --edition "$(edition_for "$file")" "$file" >/dev/null 2>&1

after=$(digest "$file")
[[ "$before" == "$after" ]] && exit 0

jq -n --arg f "$file" '{
  hookSpecificOutput: {
    hookEventName: "PostToolUse",
    additionalContext: ($f + " was reformatted by rustfmt after this write. The copy on disk differs from what was just written, so re-read it before editing it again.")
  }
}'
