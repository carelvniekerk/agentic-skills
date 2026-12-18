#!/usr/bin/env bash
# Shared helpers. Sourced by every hook in this directory.
# Written for bash 3.2, which is what macOS ships: no mapfile, no associative arrays.

# The marker that makes a write a secret. Matches the PEM armour line of an RSA,
# EC, DSA, OpenSSH, PGP or PKCS#8 private key.
readonly PRIVATE_KEY_PATTERN='-----BEGIN [A-Z0-9 ]*PRIVATE KEY( BLOCK)?-----'

is_rust_file() {
  case "$1" in
    target/* | */target/*) return 1 ;;
    *.rs) [[ -f "$1" ]] ;;
    *) return 1 ;;
  esac
}

# Whether a rustup-provided tool can run. rustup puts a proxy on PATH for every
# tool, installed or not, and a proxy whose component is missing exits non-zero
# with "Unknown binary". `command -v` would therefore always succeed, so the tool
# is asked for its version instead. Callers treat a failure as a missing tool and
# say so on stderr, which is different from a clean file.
tool_works() {
  "$@" --version >/dev/null 2>&1
}

# Print the first file with one of the given names, walking up from the working
# directory. Returns 1 when none exists.
find_up() {
  local dir="$PWD" name
  while :; do
    for name in "$@"; do
      if [[ -e "$dir/$name" ]]; then
        printf '%s' "$dir/$name"
        return 0
      fi
    done
    [[ "$dir" == "/" ]] && return 1
    dir=$(dirname "$dir")
  done
}

# Print a path relative to the working directory when it lies below it, whether
# the directory is spelt logically or physically, and the path unchanged otherwise.
# The tool event carries an absolute file_path, and /var is a link to /private/var
# on macOS, so a plain prefix test on one spelling can miss the other.
relative_to_project() {
  local f="${1//\/\//\/}" base
  for base in "${PWD//\/\//\/}" "$(pwd -P)"; do
    if [[ "$f" == "$base/"* ]]; then
      printf '%s' "${f#"$base"/}"
      return 0
    fi
  done
  printf '%s' "$f"
}

# Print the directory of the nearest Cargo.toml at or above a file, relative to
# the working directory, or "." when it is the project root. Returns 1 when no
# manifest lies at or below the project root, which is a loose script that cargo
# knows nothing about. A workspace has one Cargo.toml per member and one at the
# root, and clippy and rust-analyzer are run from the member that owns the file.
crate_dir_of() {
  local rel dir
  rel=$(relative_to_project "$1")
  [[ "$rel" == /* ]] && return 1
  dir=$(dirname "$rel")
  while :; do
    if [[ -f "$dir/Cargo.toml" ]]; then
      printf '%s' "$dir"
      return 0
    fi
    [[ "$dir" == "." || "$dir" == "/" ]] && return 1
    dir=$(dirname "$dir")
  done
}

# Print what one manifest says about the edition: a year, "inherit" when the
# package takes it from the workspace, or nothing when the file is not a manifest
# that decides it. A [package] without an edition key is edition 2015, which is
# what cargo assumes. Reads only [package] and [workspace.package].
manifest_edition() {
  awk '
    /^[[:space:]]*\[/ {
      sec = $0
      gsub(/[[:space:]]/, "", sec)
      sub(/#.*/, "", sec)
      if (sec == "[package]") seen_pkg = 1
      next
    }
    sec == "[package]" && /^[[:space:]]*edition[[:space:]]*=/ {
      if ($0 ~ /workspace[[:space:]]*=[[:space:]]*true/) {
        inherit = 1
      } else if (match($0, /[0-9][0-9][0-9][0-9]/)) {
        pkg_edition = substr($0, RSTART, RLENGTH)
      }
    }
    sec == "[package]" && /^[[:space:]]*edition\.workspace[[:space:]]*=[[:space:]]*true/ { inherit = 1 }
    sec == "[workspace.package]" && /^[[:space:]]*edition[[:space:]]*=/ {
      if (match($0, /[0-9][0-9][0-9][0-9]/)) ws_edition = substr($0, RSTART, RLENGTH)
    }
    END {
      if (pkg_edition != "") print pkg_edition
      else if (inherit) print "inherit"
      else if (ws_edition != "") print ws_edition
      else if (seen_pkg) print "2015"
    }
  ' "$1"
}

# Print the edition rustfmt must be told for a file: the one its crate declares,
# resolved through the workspace when the crate inherits it, and 2024 for a file
# that no manifest owns. rustfmt defaults to edition 2015 when it is given none,
# which misparses `async` and `gen` in newer code, so it is always passed one.
edition_for() {
  local dir ed
  dir=$(cd "$(dirname "$1")" 2>/dev/null && pwd -P) || { printf '2024'; return 0; }
  while :; do
    if [[ -f "$dir/Cargo.toml" ]]; then
      ed=$(manifest_edition "$dir/Cargo.toml")
      case "$ed" in
        [0-9]*) printf '%s' "$ed"; return 0 ;;
      esac
    fi
    [[ "$dir" == "/" ]] && break
    dir=$(dirname "$dir")
  done
  printf '2024'
}

digest() {
  if command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | cut -d' ' -f1
  else
    sha256sum "$1" | cut -d' ' -f1
  fi
}
