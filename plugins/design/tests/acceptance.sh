#!/usr/bin/env bash
# Acceptance tests for find_design.py.
# Runs the script against a file:// copy of the collection and a local folder.
set -uo pipefail

HERE=$(cd -P -- "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
readonly SCRIPT="$HERE/../skills/find-design/scripts/find_design.py"
UV=$(command -v uv)
readonly UV
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

pass=0
fail=0

check() { # label expected actual
  if [[ "$2" == "$3" ]]; then
    printf 'ok    %-62s\n' "$1"
    ((pass++))
  else
    printf 'FAIL  %-62s expected [%s], got [%s]\n' "$1" "$2" "$3"
    ((fail++))
  fi
}

# Fixture: a remote collection with the real README entry format, and a local folder
mkdir -p "$WORK/remote/design-md/stripe" "$WORK/remote/design-md/linear" "$WORK/local/stripe" "$WORK/local/mine"
cat >"$WORK/remote/README.md" <<'MD'
# Awesome DESIGN.md

## Fintech

- [**Stripe**](https://getdesign.md/stripe/design-md) - Payments infrastructure. Deep navy ink, electric indigo, gradient mesh
- [**Linear**](https://getdesign.md/linear/design-md) - Project management. Ultra-minimal, precise, purple accent
- [**Bad Slug**](https://getdesign.md/../etc/design-md) - Must be ignored
MD
printf '# Stripe remote\n' >"$WORK/remote/design-md/stripe/DESIGN.md"
printf '# Linear remote\n' >"$WORK/remote/design-md/linear/DESIGN.md"
printf -- '---\nname: Stripe local\ndescription: My own stripe variant, warm and editorial\n---\n# Stripe local\n' >"$WORK/local/stripe/DESIGN.md"
printf -- '---\nname: Mine\ndescription: House style, dark mode\n---\n# Mine\n' >"$WORK/local/mine/DESIGN.md"

export FIND_DESIGN_REPO_BASE="file://$WORK/remote"
export FIND_DESIGN_LOCAL="$WORK/local"
run() { "$UV" run --script "$SCRIPT" "$@"; }

OUT=$(run search)
check "search: lists every entry with no terms" 4 "$(jq -r '.results | length' <<<"$OUT")"
check "search: counts local entries" 2 "$(jq -r '.local_count' <<<"$OUT")"
check "search: counts remote entries and drops the bad slug" 2 "$(jq -r '.remote_count' <<<"$OUT")"
check "search: no remote error" null "$(jq -r '.remote_error' <<<"$OUT")"

OUT=$(run search stripe)
check "search: a slug match lists both sources" 2 "$(jq -r '.results | length' <<<"$OUT")"
check "search: local comes first on a tie" local "$(jq -r '.results[0].source' <<<"$OUT")"
check "search: local entry carries its frontmatter name" "Stripe local" "$(jq -r '.results[0].name' <<<"$OUT")"

OUT=$(run search gradient)
check "search: matches words in the remote description" 1 "$(jq -r '.results | length' <<<"$OUT")"
check "search: a description-only match ranks one entry" stripe "$(jq -r '.results[0].slug' <<<"$OUT")"

OUT=$(run search "dark mode")
check "search: any word matches, local description" mine "$(jq -r '.results[0].slug' <<<"$OUT")"

OUT=$(run search zzzznothing)
check "search: no match gives an empty list" 0 "$(jq -r '.results | length' <<<"$OUT")"

OUT=$(FIND_DESIGN_REPO_BASE="file://$WORK/does-not-exist" run search stripe)
check "search: an unreachable remote is reported, not fatal" true "$(jq -r '.remote_error != null' <<<"$OUT")"
check "search: local results survive a remote error" 1 "$(jq -r '.results | length' <<<"$OUT")"

# Install
P="$WORK/project"
mkdir -p "$P"
run install --source remote --slug linear --dest "$P/DESIGN.md" >"$WORK/out.json"
check "install: remote copies the file" "# Linear remote" "$(<"$P/DESIGN.md")"
check "install: reports bytes" 16 "$(jq -r '.bytes' "$WORK/out.json")"
check "install: leaves no temp file" 0 "$(find "$P" -name '*.tmp' | wc -l | tr -d ' ')"

run install --source remote --slug stripe --dest "$P/DESIGN.md" >/dev/null 2>&1
check "install: refuses to overwrite, exit 3" 3 "$?"
check "install: the refused file is unchanged" "# Linear remote" "$(<"$P/DESIGN.md")"

run install --source local --slug mine --dest "$P/DESIGN.md" --force >/dev/null 2>&1
check "install: --force overwrites, exit 0" 0 "$?"
check "install: local copy is byte-identical" "$(cksum <"$WORK/local/mine/DESIGN.md")" "$(cksum <"$P/DESIGN.md")"

run install --source remote --slug nonexistent --dest "$P/other.md" >/dev/null 2>&1
check "install: a missing design is exit 2" 2 "$?"
check "install: a failed install creates nothing" 0 "$(find "$P" -name 'other.md' | wc -l | tr -d ' ')"

run install --source local --slug ../remote --dest "$P/x.md" >/dev/null 2>&1
check "install: a path as slug is exit 2" 2 "$?"
run install --source remote --slug 'a/b' --dest "$P/x.md" >/dev/null 2>&1
check "install: a slash in the slug is exit 2" 2 "$?"
check "install: rejected slugs create nothing" 0 "$(find "$P" -name 'x.md' | wc -l | tr -d ' ')"

printf '' >"$WORK/remote/design-md/linear/DESIGN.md"
run install --source remote --slug linear --dest "$P/empty.md" >/dev/null 2>&1
check "install: an empty file is exit 2" 2 "$?"

run install --source remote --slug linear --dest "$P/sub/dir/DESIGN.md" >/dev/null 2>&1
check "install: an empty remote file does not create the destination" 0 "$(find "$P/sub" -name DESIGN.md 2>/dev/null | wc -l | tr -d ' ')"

# Plugin files
check "plugin: manifest name" design "$(jq -r '.name' "$HERE/../.claude-plugin/plugin.json")"
check "plugin: no version field" null "$(jq -r '.version' "$HERE/../.claude-plugin/plugin.json")"
check "plugin: skill name matches its directory" find-design "$(sed -n 's/^name: //p' "$HERE/../skills/find-design/SKILL.md" | head -1)"

printf '\n%d passed, %d failed\n' "$pass" "$fail"
((fail == 0))
