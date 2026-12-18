#!/usr/bin/env bash
# Stop: block the turn until the Rust files changed in it are clean.
# Repeats the formatting check rather than trusting the write hook, because
# PostToolUse only matches Edit, Write and NotebookEdit and shell-written files
# bypass it. clippy and the rust-analyzer diagnostics scan run only here.
set -uo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
root=$PWD

# Stop takes no matcher, so this hook fires at the end of every turn in every
# project. Globs are expanded in-process, so a project that is not a Rust project
# exits before a single fork, and before `git ls-files --others` can walk a large
# working tree. A workspace keeps its members one or two levels down.
is_rust_project() {
  local entry
  [[ -f Cargo.toml ]] && return 0
  for entry in */Cargo.toml */*/Cargo.toml; do
    [[ -e "$entry" ]] && return 0
  done
  for entry in *.rs */*.rs; do
    [[ -e "$entry" ]] && return 0
  done
  return 1
}
is_rust_project || exit 0

input=$(cat)
session=$(jq -r '.session_id // "nosession"' <<<"$input" 2>/dev/null || echo nosession)

# Collected with a read loop rather than mapfile, which needs bash 4.
candidates=()
collect() { while IFS= read -r line; do [[ -n "$line" ]] && candidates+=("$line"); done; }

if git rev-parse --git-dir >/dev/null 2>&1; then
  collect < <(
    {
      # A repository with no commits yet has no HEAD to diff against.
      if git rev-parse --verify -q HEAD >/dev/null; then
        # --relative limits the list to the project directory and prints paths
        # relative to it, which differ from repository paths in a subdirectory.
        git diff --name-only --relative --diff-filter=ACM HEAD -- '*.rs'
      fi
      git ls-files --others --exclude-standard -- '*.rs'
    } | sort -u
  )
else
  # Outside git there is no diff, and every file below a folder of repositories
  # is not a change. Only files written since the session began count.
  transcript=$(jq -r '.transcript_path // empty' <<<"$input" 2>/dev/null)
  started=$(jq -r 'select(.timestamp) | .timestamp' "$transcript" 2>/dev/null | head -n 1)
  marker=$(mktemp "${TMPDIR:-/tmp}/rust-turn-gate.start.XXXXXX") || exit 0
  trap 'rm -f "$marker"' EXIT
  if [[ -z "$started" ]] || ! touch -d "${started:0:19}Z" "$marker" 2>/dev/null; then
    echo "quality gate: not a git repository and the session start is unknown, so changed files were not checked." >&2
    exit 0
  fi
  collect < <(
    find . \( -path ./.git -o -path '*/target' \) -prune -o -type f -newer "$marker" -name '*.rs' -print \
      | sed 's|^\./||' | sort -u
  )
fi

files=()
for f in ${candidates[@]+"${candidates[@]}"}; do
  is_rust_file "$f" && files+=("$f")
done
(( ${#files[@]} )) || exit 0

# Bound the block and retry loop so a violation Claude cannot satisfy does not
# ping-pong forever. Kept outside the project tree so the counter never shows up
# in git status.
attempts_file="${TMPDIR:-/tmp}/claude-rust-turn-gate.${session}.attempts"
attempts=$(cat "$attempts_file" 2>/dev/null || echo 0)
[[ "$attempts" =~ ^[0-9]+$ ]] || attempts=0
if (( attempts >= 2 )); then
  rm -f "$attempts_file"
  echo "quality gate: still failing after $attempts attempts, letting the turn end." >&2
  exit 0
fi

report=""
add() { [[ -n "$2" ]] && report="${report}${1}:"$'\n'"${2}"$'\n\n'; }

# Output is capped so one noisy check cannot flood the block message.
cap() { head -n 60; }

tmp_dir=$(mktemp -d "${TMPDIR:-/tmp}/rust-turn-gate.XXXXXX")
trap 'rm -rf "$tmp_dir" "${marker:-}"' EXIT

# Print the lines of a cargo short-format output that belong to the changed files.
# cargo prints paths relative to the workspace root, which may lie above the
# project root, so a path counts when it is a whole-segment suffix of the absolute
# path of a changed file. Arguments: the output file, the file of absolute paths.
clippy_own_lines() {
  awk '
    NR == FNR { abs[$0] = 1; n++; list[n] = $0; next }
    match($0, /:[0-9]+:[0-9]+: /) {
      p = substr($0, 1, RSTART - 1)
      if (p in abs) { print; next }
      for (i = 1; i <= n; i++) {
        a = list[i]
        if (length(a) > length(p) && substr(a, length(a) - length(p)) == "/" p) { print; break }
      }
    }
  ' "$2" "$1"
}

# Print the error lines of a rust-analyzer diagnostics scan that belong to the
# changed files. A line reads "at crate NAME, file ABSOLUTE_PATH: Error CODE ...".
ra_own_lines() {
  awk '
    NR == FNR { abs[$0] = 1; next }
    {
      i = index($0, ", file ")
      if (i == 0) next
      rest = substr($0, i + 7)
      j = index(rest, ": Error ")
      if (j == 0) next
      if (substr(rest, 1, j - 1) in abs) print
    }
  ' "$2" "$1"
}

# Any diagnostic line at all, in cargo short format.
clippy_any_lines() {
  grep -c -E '^[^ ].*:[0-9]+:[0-9]+: (error|warning)' "$1" 2>/dev/null || true
}

# Check the files of one crate from inside its directory, so that its own
# rustfmt.toml, clippy.toml and [lints] table apply. Arguments: the crate
# directory relative to the project root, then the files relative to the project
# root. A crate of "(none)" is a loose file that no Cargo.toml owns.
check_crate() {
  local crate="$1" suffix="" f out rc own total n
  local abs_file="$tmp_dir/abs" cargo_out="$tmp_dir/cargo" ra_out="$tmp_dir/ra"
  shift
  [[ "$crate" != "." && "$crate" != "(none)" ]] && suffix=" ($crate)"
  if [[ "$crate" == "(none)" ]]; then cd "$root" || return 0; else cd "$root/$crate" || return 0; fi

  : >"$abs_file"
  for f in "$@"; do
    printf '%s\n' "$root/$f" "$(cd "$root" && pwd -P)/$f" >>"$abs_file"
  done

  # Formatting. --check writes nothing, and --color never keeps escape codes out of
  # the report. Exit 1 means a diff or a file that does not parse, and both are
  # findings. Any other code means rustfmt could not run.
  if tool_works rustfmt; then
    for f in "$@"; do
      out=$(rustfmt --check --color never --edition "$(edition_for "$root/$f")" "$root/$f" 2>"$tmp_dir/stderr"); rc=$?
      out="$out$(cat "$tmp_dir/stderr")"
      case $rc in
        0) ;;
        1) add "rustfmt ($f)" "$(cap <<<"$out")" ;;
        *) printf 'quality gate: rustfmt could not run on %s (exit %s):\n%s\n' "$f" "$rc" "$(cap <<<"$out")" >&2 ;;
      esac
    done
  else
    echo "quality gate: rustfmt is not reachable (rustup component add rustfmt), so formatting was not checked." >&2
  fi

  if [[ "$crate" == "(none)" ]]; then
    echo "quality gate: no Cargo.toml owns these files, so clippy and rust-analyzer were not run." >&2
    cd "$root" || return 0
    return 0
  fi

  # clippy. Warnings are denied so that a finding fails the command, the way
  # `cargo clippy -- -D warnings` does in CI. An #[allow] in the source or an
  # allow in the [lints] table still wins over the command line. --offline keeps
  # a hook from reaching the network when a dependency is missing. cargo exits 101
  # for findings and for a build that could not start, so the output decides.
  if tool_works cargo clippy; then
    cargo clippy --offline --all-targets --message-format short -- -D warnings >"$cargo_out" 2>&1; rc=$?
    if (( rc != 0 )); then
      own=$(clippy_own_lines "$cargo_out" "$abs_file")
      if [[ -n "$own" ]]; then
        add "clippy$suffix" "$(cap <<<"$own")"
      else
        total=$(clippy_any_lines "$cargo_out")
        if (( total > 0 )); then
          echo "quality gate: clippy reports $total finding(s) in $crate, none in the files changed this turn, so the turn is not blocked." >&2
        else
          printf 'quality gate: clippy could not run in %s (exit %s):\n%s\n' "$crate" "$rc" "$(cap <"$cargo_out")" >&2
        fi
      fi
    fi
  else
    echo "quality gate: clippy is not reachable (rustup component add clippy), so it was not run." >&2
  fi

  # rust-analyzer. The scan covers the whole workspace and prints one line per
  # diagnostic, so the lines are filtered to the changed files. It exits non-zero
  # when it finds an error and also when it cannot load the project, and only the
  # "diagnostic scan complete" line on stdout tells the two apart. It runs
  # cargo check for build scripts, kept offline for the same reason as above.
  if tool_works rust-analyzer; then
    CARGO_NET_OFFLINE=true rust-analyzer diagnostics --severity error . >"$ra_out" 2>"$tmp_dir/ra_err"; rc=$?
    if ! grep -q 'diagnostic scan complete' "$ra_out"; then
      printf 'quality gate: the rust-analyzer scan could not run in %s (exit %s):\n%s\n' "$crate" "$rc" "$(cap <"$tmp_dir/ra_err")" >&2
    elif (( rc != 0 )); then
      own=$(ra_own_lines "$ra_out" "$abs_file")
      if [[ -n "$own" ]]; then
        add "rust-analyzer$suffix" "$(cap <<<"$own")"
      else
        n=$(grep -c ': Error ' "$ra_out" 2>/dev/null || true)
        echo "quality gate: rust-analyzer reports ${n:-some} error(s) in $crate, none in the files changed this turn, so the turn is not blocked." >&2
      fi
    fi
  else
    echo "quality gate: rust-analyzer is not reachable (rustup component add rust-analyzer), so its scan was not run." >&2
  fi

  cd "$root" || return 0
}

# Group the changed files by the crate that owns them. Sorting the pairs puts each
# crate's files together without an associative array, which bash 3.2 lacks.
pairs=()
for f in "${files[@]}"; do
  crate=$(crate_dir_of "$f") || crate="(none)"
  pairs+=("$crate"$'\t'"$f")
done
current=""
group=()
while IFS=$'\t' read -r crate file; do
  if [[ -n "$current" && "$crate" != "$current" ]]; then
    check_crate "$current" "${group[@]}"
    group=()
  fi
  current="$crate"
  group+=("$file")
done < <(printf '%s\n' "${pairs[@]}" | sort)
[[ -n "$current" ]] && check_crate "$current" "${group[@]}"

# A second line of defence behind secrets-guard, for files written by a shell command.
keys=$(grep -l -E -e "$PRIVATE_KEY_PATTERN" "${files[@]}" 2>/dev/null)
add "private keys" "$keys"

if [[ -z "$report" ]]; then
  rm -f "$attempts_file"
  exit 0
fi

echo $(( attempts + 1 )) > "$attempts_file"

jq -n --arg r "The quality gate failed on Rust files changed this turn. rustfmt already ran at write time, so anything below either needs a real decision or came from a file written by a shell command, which bypasses the write hook:

$report" '{decision: "block", reason: $r}'
