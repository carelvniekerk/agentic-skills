#!/usr/bin/env bash
# Acceptance tests for the rust-quality hooks.
# Each case feeds a hook the event it receives in a session and checks the
# decision. The routing and exit-code cases put stub cargo, rustfmt and
# rust-analyzer executables first on PATH, so they pin how the hooks read each
# tool's output and need neither network nor an installed toolchain. The sections
# at the end run the real rustfmt and clippy when rustup provides them. The real
# rust-analyzer is never run here, so the stubs follow the output format of its
# `diagnostics` command as read from its source, and that one format is the
# unverified assumption of this suite.
set -uo pipefail

HERE=$(cd -P -- "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
readonly HOOKS="$HERE/../hooks"
readonly GUARD="$HOOKS/secrets-guard.sh"
readonly FIXER="$HOOKS/fix-on-write.sh"
readonly GATE="$HOOKS/turn-gate.sh"

pass=0
fail=0
WORK=$(mktemp -d "${TMPDIR:-/tmp}/rust-quality-acc.XXXXXX")
trap 'rm -rf "$WORK"' EXIT
# Keeps the attempt counters of the gate inside the fixture.
export TMPDIR="$WORK/tmp"
mkdir -p "$TMPDIR"

ok() { printf 'ok    %s\n' "$1"; ((pass++)); }
bad() { printf 'FAIL  %s\n' "$1"; [[ -n "${2:-}" ]] && printf '        %s\n' "$2"; ((fail++)); }
skip() { printf 'skip  %s\n' "$1"; }

# check <label> <expected> <actual>
check() {
  if [[ "$2" == "$3" ]]; then ok "$1"; else bad "$1" "expected '$2', got '$3'"; fi
}

# check_has <label> <haystack> <needle>
check_has() {
  if [[ "$2" == *"$3"* ]]; then ok "$1"; else bad "$1" "output lacks '$3': $2"; fi
}

# check_lacks <label> <haystack> <needle>
check_lacks() {
  if [[ "$2" != *"$3"* ]]; then ok "$1"; else bad "$1" "output contains '$3'"; fi
}

# Build the PEM line at run time so that this file holds no complete marker.
PEM=$(printf -- '-----BEGIN %s PRIVATE KEY-----' RSA)
OPENSSH_PEM=$(printf -- '-----BEGIN %s PRIVATE KEY-----' OPENSSH)

# ---------------------------------------------------------------- secrets-guard

guard_event() {
  jq -nc --arg tool "$1" --arg file "$2" --arg key "$3" --arg text "$4" \
    '{hook_event_name:"PreToolUse", tool_name:$tool, tool_input:({file_path:$file} + {($key):$text})}'
}

guard() {
  local out rc
  out=$(printf '%s' "$1" | "$GUARD" 2>/dev/null); rc=$?
  ((rc != 0)) && { printf 'error:%s' "$rc"; return; }
  [[ -z "$out" ]] && { printf 'allow'; return; }
  jq -r '.hookSpecificOutput.permissionDecision // "malformed"' <<<"$out"
}

echo "== secrets-guard"
check "Write of a key into a .rs file is denied" deny "$(guard "$(guard_event Write /p/src/main.rs content "const K: &str = \"$PEM\";")")"
check "Edit of a key into a .rs file is denied" deny "$(guard "$(guard_event Edit /p/src/lib.rs new_string "$PEM")")"
check "OpenSSH key header is denied" deny "$(guard "$(guard_event Write /p/src/main.rs content "$OPENSSH_PEM")")"
check "Write without a key is allowed" allow "$(guard "$(guard_event Write /p/src/main.rs content 'fn main() {}')")"
check "A public key block is allowed" allow "$(guard "$(guard_event Write /p/src/main.rs content '-----BEGIN PUBLIC KEY-----')")"
check "A key in a .py file is left to python-quality" allow "$(guard "$(guard_event Write /p/a.py content "$PEM")")"
check "A key in a .ts file is left to nodejs-quality" allow "$(guard "$(guard_event Write /p/a.ts content "$PEM")")"
check "A key in a .toml file is out of scope" allow "$(guard "$(guard_event Write /p/Cargo.toml content "$PEM")")"
check "Empty content is allowed" allow "$(guard "$(guard_event Write /p/src/main.rs content '')")"
check "Event without a file path is allowed" allow "$(guard '{"hook_event_name":"PreToolUse","tool_name":"Write","tool_input":{}}')"
reason=$(printf '%s' "$(guard_event Write /p/src/main.rs content "$PEM")" | "$GUARD" 2>/dev/null | jq -r '.hookSpecificOutput.permissionDecisionReason')
check_has "Denial reason names the file" "$reason" "/p/src/main.rs"

# --------------------------------------------------------------- manifest helpers

echo "== manifest helpers"
# shellcheck source=../hooks/_lib.sh
source "$HOOKS/_lib.sh"

mkdir -p "$WORK/mf"
mf="$WORK/mf/Cargo.toml"
printf '[package]\nname = "a"\nedition = "2021"\n' >"$mf"
check "manifest_edition reads a package edition" 2021 "$(manifest_edition "$mf")"
printf '[package]\nname = "a"\nedition="2024" # newest\n' >"$mf"
check "manifest_edition reads an edition with a trailing comment" 2024 "$(manifest_edition "$mf")"
printf '[package]\nname = "a"\n' >"$mf"
check "manifest_edition gives 2015 when a package names none" 2015 "$(manifest_edition "$mf")"
printf '[package]\nname = "a"\nedition.workspace = true\n' >"$mf"
check "manifest_edition reports dotted inheritance" inherit "$(manifest_edition "$mf")"
printf '[package]\nname = "a"\nedition = { workspace = true }\n' >"$mf"
check "manifest_edition reports table inheritance" inherit "$(manifest_edition "$mf")"
printf '[workspace]\nmembers = []\n[workspace.package]\nedition = "2024"\n' >"$mf"
check "manifest_edition reads a virtual workspace edition" 2024 "$(manifest_edition "$mf")"
printf '[workspace]\nmembers = []\n' >"$mf"
check "manifest_edition prints nothing for a manifest that decides none" "" "$(manifest_edition "$mf")"
printf '[package]\nname = "a"\n[dependencies]\nedition = "2018"\n' >"$mf"
check "manifest_edition ignores an edition key in another table" 2015 "$(manifest_edition "$mf")"

mkdir -p "$WORK/ws/crates/m/src" "$WORK/ws/crates/old/src" "$WORK/loose"
printf '[workspace]\nmembers = ["crates/m"]\n[workspace.package]\nedition = "2024"\n' >"$WORK/ws/Cargo.toml"
printf '[package]\nname = "m"\nedition.workspace = true\n' >"$WORK/ws/crates/m/Cargo.toml"
printf '[package]\nname = "old"\nedition = "2018"\n' >"$WORK/ws/crates/old/Cargo.toml"
: >"$WORK/ws/crates/m/src/lib.rs"
: >"$WORK/ws/crates/old/src/lib.rs"
: >"$WORK/loose/x.rs"
check "edition_for resolves an inherited edition through the workspace" 2024 "$(edition_for "$WORK/ws/crates/m/src/lib.rs")"
check "edition_for reads the crate's own edition" 2018 "$(edition_for "$WORK/ws/crates/old/src/lib.rs")"
check "edition_for defaults to 2024 for a file no manifest owns" 2024 "$(edition_for "$WORK/loose/x.rs")"

pushd "$WORK/ws" >/dev/null || exit 1
  check "crate_dir_of finds the member directory" crates/m "$(crate_dir_of "$WORK/ws/crates/m/src/lib.rs")"
  check "crate_dir_of accepts a relative path" crates/old "$(crate_dir_of crates/old/src/lib.rs)"
  printf '[package]\nname = "root"\n' >Cargo.toml
  : >top.rs
  check "crate_dir_of gives . for a root crate" . "$(crate_dir_of top.rs)"
  crate_dir_of /elsewhere/x.rs >/dev/null
  check "crate_dir_of fails for a path outside the project" 1 "$?"
popd >/dev/null || exit 1
pushd "$WORK/loose" >/dev/null || exit 1
  crate_dir_of x.rs >/dev/null
  check "crate_dir_of fails for a file no manifest owns" 1 "$?"
popd >/dev/null || exit 1

# -------------------------------------------------------------------- stubs

STUBS="$WORK/stubs"
mkdir -p "$STUBS"
cat >"$STUBS/cargo" <<'EOF'
#!/usr/bin/env bash
# Stub: `cargo clippy --version` and `cargo clippy ...`, steered by STUB_* variables.
if [[ "${1:-}" == clippy && "${2:-}" == --version ]]; then
  [[ -n "${STUB_NO_CLIPPY:-}" ]] && exit 1
  echo "clippy 0.0.0"
  exit 0
fi
if [[ "${1:-}" == clippy ]]; then
  printf '%s' "${STUB_CLIPPY_OUT:-}"
  exit "${STUB_CLIPPY_RC:-0}"
fi
exit 0
EOF
cat >"$STUBS/rustfmt" <<'EOF'
#!/usr/bin/env bash
# Stub: version probe and check mode, steered by STUB_* variables.
if [[ "${1:-}" == --version ]]; then
  [[ -n "${STUB_NO_FMT:-}" ]] && exit 1
  echo "rustfmt 0.0.0"
  exit 0
fi
printf '%s' "${STUB_FMT_OUT:-}"
exit "${STUB_FMT_RC:-0}"
EOF
cat >"$STUBS/rust-analyzer" <<'EOF'
#!/usr/bin/env bash
# Stub: version probe and `diagnostics`, steered by STUB_* variables. The default
# output is a clean scan, which ends with the line that the real command prints.
if [[ "${1:-}" == --version ]]; then
  [[ -n "${STUB_NO_RA:-}" ]] && exit 1
  echo "rust-analyzer 0.0.0"
  exit 0
fi
printf '%s' "${STUB_RA_OUT-$'\ndiagnostic scan complete\n'}"
[[ -n "${STUB_RA_ERR:-}" ]] && printf '%s' "$STUB_RA_ERR" >&2
exit "${STUB_RA_RC:-0}"
EOF
chmod +x "$STUBS"/*

# A git repository with one commit holding a one-crate project. Prints its path.
new_project() {
  local dir
  dir=$(mktemp -d "$WORK/proj.XXXXXX")
  (
    cd "$dir" || exit 1
    git init -q
    git config user.email t@t
    git config user.name t
    mkdir -p src
    printf '[package]\nname = "p"\nversion = "0.1.0"\nedition = "2024"\n' >Cargo.toml
    printf 'pub fn f() {}\n' >src/lib.rs
    git add -A
    git commit -qm init
  )
  printf '%s' "$dir"
}

change() { printf '// changed\npub fn f() {}\n' >"$1/src/lib.rs"; }

# gate <project> <session> [VAR=value ...]; stderr goes to $WORK/err
gate() {
  local proj="$1" sess="$2"
  shift 2
  printf '{"session_id":"%s"}' "$sess" \
    | env "$@" CLAUDE_PROJECT_DIR="$proj" PATH="$STUBS:$PATH" "$GATE" 2>"$WORK/err"
}

verdict() {
  [[ -z "$1" ]] && { printf 'allow'; return; }
  jq -r 'if .decision then .decision else "allow" end' <<<"$1" 2>/dev/null || printf 'malformed'
}

reason_of() { jq -r '.reason // empty' <<<"$1" 2>/dev/null; }

# ------------------------------------------------------------------ turn-gate

echo "== turn-gate routing"
# A session id must differ per call, and $(sid) runs in a subshell, so a counter would repeat.
sid() { printf 'sess-%s' "$RANDOM$RANDOM$RANDOM"; }

proj=$(mktemp -d "$WORK/plain.XXXXXX")
printf 'hello\n' >"$proj/README.md"
out=$(gate "$proj" "$(sid)")
check "A project with no Rust files is allowed silently" allow "$(verdict "$out")"
check "A project with no Rust files prints nothing on stderr" "" "$(cat "$WORK/err")"

proj=$(new_project)
out=$(gate "$proj" "$(sid)")
check "A Rust project with no changed files is allowed" allow "$(verdict "$out")"

change "$proj"
out=$(gate "$proj" "$(sid)")
check "Clean stubs allow a changed file" allow "$(verdict "$out")"

out=$(gate "$proj" "$(sid)" STUB_FMT_RC=1 "STUB_FMT_OUT=Diff in $proj/src/lib.rs:1:
-pub fn f(){}
+pub fn f() {}")
check "A rustfmt diff blocks" block "$(verdict "$out")"
check_has "The rustfmt report names the file" "$(reason_of "$out")" "rustfmt (src/lib.rs)"
check_has "The rustfmt report carries the diff" "$(reason_of "$out")" "+pub fn f() {}"

out=$(gate "$proj" "$(sid)" STUB_FMT_RC=2 STUB_FMT_OUT="error: internal")
check "A rustfmt failure other than a diff does not block" allow "$(verdict "$out")"
check_has "A rustfmt failure is reported on stderr" "$(cat "$WORK/err")" "rustfmt could not run"

out=$(gate "$proj" "$(sid)" STUB_NO_FMT=1)
check "A missing rustfmt does not block" allow "$(verdict "$out")"
check_has "A missing rustfmt is reported on stderr" "$(cat "$WORK/err")" "rustfmt is not reachable"

out=$(gate "$proj" "$(sid)" STUB_CLIPPY_RC=101 "STUB_CLIPPY_OUT=    Checking p v0.1.0 ($proj)
src/lib.rs:2:9: error: unused variable: \`x\`
error: could not compile \`p\` (lib) due to 1 previous error")
check "A clippy finding in a changed file blocks" block "$(verdict "$out")"
check_has "The clippy report names the finding" "$(reason_of "$out")" "unused variable"
check_lacks "The clippy report leaves out cargo's own summary lines" "$(reason_of "$out")" "could not compile"

out=$(gate "$proj" "$(sid)" STUB_CLIPPY_RC=101 "STUB_CLIPPY_OUT=src/other.rs:2:9: error: unused variable: \`x\`")
check "A clippy finding in another file does not block" allow "$(verdict "$out")"
check_has "A finding in another file is reported on stderr" "$(cat "$WORK/err")" "none in the files changed this turn"

out=$(gate "$proj" "$(sid)" STUB_CLIPPY_RC=101 "STUB_CLIPPY_OUT=error: no matching package named \`serde\` found")
check "A cargo failure with no diagnostics does not block" allow "$(verdict "$out")"
check_has "A cargo failure is reported on stderr" "$(cat "$WORK/err")" "clippy could not run"

out=$(gate "$proj" "$(sid)" STUB_NO_CLIPPY=1)
check "A missing clippy does not block" allow "$(verdict "$out")"
check_has "A missing clippy is reported on stderr" "$(cat "$WORK/err")" "clippy is not reachable"

# A workspace member run from its own directory: cargo prints paths relative to the
# workspace root, which lies above the project root.
wsproj=$(mktemp -d "$WORK/wsproj.XXXXXX")
(
  cd "$wsproj" || exit 1
  git init -q
  git config user.email t@t
  git config user.name t
  mkdir -p crates/m/src
  printf '[workspace]\nmembers = ["crates/m"]\n[workspace.package]\nedition = "2024"\n' >Cargo.toml
  printf '[package]\nname = "m"\nversion = "0.1.0"\nedition.workspace = true\n' >crates/m/Cargo.toml
  printf 'pub fn f() {}\n' >crates/m/src/lib.rs
  git add -A
  git commit -qm init
  printf '// changed\npub fn f() {}\n' >crates/m/src/lib.rs
)
out=$(gate "$wsproj/crates/m" "$(sid)" STUB_CLIPPY_RC=101 "STUB_CLIPPY_OUT=crates/m/src/lib.rs:1:1: error: boom")
check "A path relative to a workspace root above the project still matches" block "$(verdict "$out")"
out=$(gate "$wsproj/crates/m" "$(sid)" STUB_CLIPPY_RC=101 "STUB_CLIPPY_OUT=crates/n/src/lib.rs:1:1: error: boom")
check "A path of a sibling member does not match" allow "$(verdict "$out")"

echo "== turn-gate rust-analyzer"
ra_line() { printf 'at crate p, file %s: Error RustcHardError("E0425") from LineCol { line: 1, col: 4 } to LineCol { line: 1, col: 9 }: cannot find value `x` in this scope' "$1"; }

out=$(gate "$proj" "$(sid)" STUB_RA_RC=1 "STUB_RA_OUT=$(ra_line "$proj/src/lib.rs")

diagnostic scan complete")
check "A rust-analyzer error in a changed file blocks" block "$(verdict "$out")"
check_has "The rust-analyzer report carries the message" "$(reason_of "$out")" "cannot find value"

out=$(gate "$proj" "$(sid)" STUB_RA_RC=1 "STUB_RA_OUT=$(ra_line "$proj/src/other.rs")

diagnostic scan complete")
check "A rust-analyzer error in another file does not block" allow "$(verdict "$out")"
check_has "An error in another file is reported on stderr" "$(cat "$WORK/err")" "none in the files changed this turn"

out=$(gate "$proj" "$(sid)" STUB_RA_RC=1 "STUB_RA_OUT=$(ra_line "$proj/src/lib.rs.bak")

diagnostic scan complete")
check "A file whose name merely starts like a changed file does not match" allow "$(verdict "$out")"

out=$(gate "$proj" "$(sid)" STUB_RA_RC=1 STUB_RA_OUT="" "STUB_RA_ERR=Error: failed to load workspace")
check "A scan that could not load the project does not block" allow "$(verdict "$out")"
check_has "A failed load is reported on stderr" "$(cat "$WORK/err")" "scan could not run"
check_has "A failed load shows the tool's own message" "$(cat "$WORK/err")" "failed to load workspace"

out=$(gate "$proj" "$(sid)" STUB_NO_RA=1)
check "A missing rust-analyzer does not block" allow "$(verdict "$out")"
check_has "A missing rust-analyzer is reported on stderr" "$(cat "$WORK/err")" "rust-analyzer is not reachable"

echo "== turn-gate files and counters"
sess=$(sid)
out=$(gate "$proj" "$sess" STUB_FMT_RC=1 STUB_FMT_OUT="diff")
check "First failing turn blocks" block "$(verdict "$out")"
out=$(gate "$proj" "$sess" STUB_FMT_RC=1 STUB_FMT_OUT="diff")
check "Second failing turn blocks" block "$(verdict "$out")"
out=$(gate "$proj" "$sess" STUB_FMT_RC=1 STUB_FMT_OUT="diff")
check "Third failing turn is let through" allow "$(verdict "$out")"
check_has "The let-through is reported on stderr" "$(cat "$WORK/err")" "still failing after 2 attempts"
out=$(gate "$proj" "$sess" STUB_FMT_RC=1 STUB_FMT_OUT="diff")
check "The counter restarts after the let-through" block "$(verdict "$out")"

printf 'pub const K: &str = "%s";\n' "$PEM" >"$proj/src/lib.rs"
out=$(gate "$proj" "$(sid)")
check "A private key in a changed file blocks" block "$(verdict "$out")"
check_has "The key report names the file" "$(reason_of "$out")" "src/lib.rs"

proj=$(new_project)
printf 'pub fn g() {}\n' >"$proj/src/new.rs"
out=$(gate "$proj" "$(sid)" STUB_FMT_RC=1 STUB_FMT_OUT="diff")
check "An untracked new file is checked" block "$(verdict "$out")"
check_has "The untracked file is named" "$(reason_of "$out")" "src/new.rs"

proj=$(new_project)
mkdir -p "$proj/target/debug"
printf 'fn x() {}\n' >"$proj/target/debug/build.rs"
out=$(gate "$proj" "$(sid)" STUB_FMT_RC=1 STUB_FMT_OUT="diff")
check "A file below target/ is ignored" allow "$(verdict "$out")"

proj=$(new_project)
printf 'fn main() {}\n' >"$proj/script.rs"
(cd "$proj" && git rm -q --cached Cargo.toml src/lib.rs && rm Cargo.toml && rm -r src && git add script.rs && git commit -qm loose)
printf 'fn  main() {}\n' >"$proj/script.rs"
out=$(gate "$proj" "$(sid)" STUB_FMT_RC=1 STUB_FMT_OUT="diff")
check "A loose script is still checked for formatting" block "$(verdict "$out")"
check_has "A loose script says clippy and rust-analyzer were skipped" "$(cat "$WORK/err")" "no Cargo.toml owns these files"

nogit=$(mktemp -d "$WORK/nogit.XXXXXX")
printf '[package]\nname = "p"\nedition = "2024"\n' >"$nogit/Cargo.toml"
mkdir -p "$nogit/src"
printf 'pub fn f() {}\n' >"$nogit/src/lib.rs"
out=$(printf '{"session_id":"ng"}' | CLAUDE_PROJECT_DIR="$nogit" PATH="$STUBS:$PATH" "$GATE" 2>"$WORK/err")
check "Outside git with an unknown session start nothing is blocked" allow "$(verdict "$out")"
check_has "Outside git the gap is reported on stderr" "$(cat "$WORK/err")" "not a git repository"

# ------------------------------------------------------------ real rustfmt

echo "== fix-on-write with the real rustfmt"
if rustfmt --version >/dev/null 2>&1; then
  fixer() {
    jq -nc --arg f "$1" '{hook_event_name:"PostToolUse", tool_name:"Write", tool_input:{file_path:$f}}' \
      | CLAUDE_PROJECT_DIR="$2" "$FIXER" 2>"$WORK/err"
  }
  proj=$(new_project)
  printf 'pub fn add(a:i32,b:i32)->i32{\n    a+b\n}\n' >"$proj/src/lib.rs"
  out=$(fixer "$proj/src/lib.rs" "$proj")
  check_has "A badly formatted file is rewritten" "$(cat "$proj/src/lib.rs")" "pub fn add(a: i32, b: i32) -> i32 {"
  check_has "The rewrite is reported to the model" "$out" "reformatted by rustfmt"
  check "The hook output is valid JSON" PostToolUse "$(jq -r '.hookSpecificOutput.hookEventName' <<<"$out")"

  out=$(fixer "$proj/src/lib.rs" "$proj")
  check "A formatted file produces no output" "" "$out"

  printf 'pub fn broken( {\n' >"$proj/src/lib.rs"
  out=$(fixer "$proj/src/lib.rs" "$proj")
  check "A file that does not parse is left alone and silent" "" "$out"
  check "A file that does not parse keeps its content" 'pub fn broken( {' "$(cat "$proj/src/lib.rs")"

  printf 'a:1\n' >"$proj/notes.txt"
  out=$(fixer "$proj/notes.txt" "$proj")
  check "A non-Rust file is ignored" "" "$out"

  out=$(fixer "$proj/src/missing.rs" "$proj")
  check "A path that does not exist is ignored" "" "$out"

  printf 'pub async fn f() {}\n' >"$proj/src/lib.rs"
  printf 'pub   async fn f() {}\n' >"$proj/src/lib.rs"
  out=$(fixer "$proj/src/lib.rs" "$proj")
  check_has "The crate's edition lets rustfmt parse async fn" "$(cat "$proj/src/lib.rs")" "pub async fn f() {}"

  proj=$(new_project)
  printf 'pub fn add(a:i32)->i32{a}\n' >"$proj/src/lib.rs"
  out=$(jq -nc --arg f "$proj/src/lib.rs" '{tool_input:{file_path:$f}}' \
    | CLAUDE_PROJECT_DIR="$proj" PATH="$STUBS:$PATH" STUB_NO_FMT=1 "$FIXER" 2>"$WORK/err")
  check "A missing rustfmt leaves the file and prints nothing" "" "$out"
  check_has "A missing rustfmt is reported on stderr" "$(cat "$WORK/err")" "rustfmt is not reachable"
else
  skip "real rustfmt is not available"
fi

# ------------------------------------------------------------ real clippy

echo "== turn-gate with the real rustfmt and clippy"
if rustfmt --version >/dev/null 2>&1 && cargo clippy --version >/dev/null 2>&1; then
  real_gate() {
    printf '{"session_id":"%s"}' "$2" | CLAUDE_PROJECT_DIR="$1" "$GATE" 2>"$WORK/err"
  }
  proj=$(mktemp -d "$WORK/real.XXXXXX")
  (
    cd "$proj" || exit 1
    git init -q
    git config user.email t@t
    git config user.name t
    cargo new --lib crate_a -q 2>/dev/null
    git add -A
    git commit -qm init
  )
  printf 'pub fn add(a: i32, b: i32) -> i32 {\n    let unused = 5;\n    a + b\n}\n' >"$proj/crate_a/src/lib.rs"
  out=$(real_gate "$proj" real-1)
  check "Real clippy blocks an unused variable" block "$(verdict "$out")"
  check_has "The real clippy report names the file and the lint" "$(reason_of "$out")" "src/lib.rs:2:9"

  printf 'pub fn add(a:i32,b:i32)->i32{\n    a+b\n}\n' >"$proj/crate_a/src/lib.rs"
  out=$(real_gate "$proj" real-2)
  check "Real rustfmt blocks unformatted code" block "$(verdict "$out")"
  check_has "The real rustfmt report shows the diff" "$(reason_of "$out")" "+pub fn add(a: i32, b: i32) -> i32 {"
  check_lacks "The real rustfmt report carries no colour codes" "$(reason_of "$out")" $'\033'

  printf 'pub fn add(a: i32, b: i32) -> i32 {\n    a + b\n}\n' >"$proj/crate_a/src/lib.rs"
  out=$(real_gate "$proj" real-3)
  check "Clean code passes the real gate" allow "$(verdict "$out")"

  # Another file already fails clippy, so the backlog must not hold up this turn.
  printf 'pub fn old() {\n    let x = 1;\n}\n' >"$proj/crate_a/src/old.rs"
  (cd "$proj" && printf 'pub mod old;\npub fn add(a: i32, b: i32) -> i32 {\n    a + b\n}\n' >crate_a/src/lib.rs && git add -A && git commit -qm backlog)
  printf '\npub fn sub(a: i32, b: i32) -> i32 {\n    a - b\n}\n' >>"$proj/crate_a/src/lib.rs"
  out=$(real_gate "$proj" real-4)
  check "A clippy backlog in an unchanged file does not block" allow "$(verdict "$out")"
  check_has "The backlog is reported on stderr" "$(cat "$WORK/err")" "none in the files changed this turn"
else
  skip "real rustfmt and clippy are not available"
fi

echo
echo "passed: $pass, failed: $fail"
((fail == 0))
