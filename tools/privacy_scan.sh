#!/usr/bin/env bash
# Scan tracked files for personal or internal strings before publishing.
# Prints file:line:match for each hit. Exit 0 if clean, 1 if any hit.
set -u

cd "$(git rev-parse --show-toplevel)" || exit 2

PATTERNS='gmail|/Users/[A-Za-z0-9_-][A-Za-z0-9._-]*|autodesk360\.com'
SELF='tools/privacy_scan.sh'
EXTRA_FILE_NAME='.privacy-patterns'

# Extra private patterns (one ERE per line; blank lines and # comments ignored)
# come from ./.privacy-patterns (untracked) and $PRIVACY_PATTERNS_FILE.
add_patterns_from() {
  [ -f "$1" ] || return 0
  local line
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in ''|'#'*) continue ;; esac
    PATTERNS="$PATTERNS|$line"
  done < "$1"
}
add_patterns_from ".privacy-patterns"
[ -n "${PRIVACY_PATTERNS_FILE:-}" ] && add_patterns_from "$PRIVACY_PATTERNS_FILE"

files=()
while IFS= read -r f; do
  [ "$f" = "$SELF" ] && continue
  [ "$f" = "$EXTRA_FILE_NAME" ] && continue
  files+=("$f")
done < <(git ls-files)

[ "${#files[@]}" -eq 0 ] && exit 0

hits="$(grep -H -n -I -o -i -E -- "$PATTERNS" "${files[@]}")"
rc=$?
if [ "$rc" -gt 1 ]; then
  echo "privacy_scan: grep failed ($rc)" >&2
  exit 2
fi
if [ -n "$hits" ]; then
  printf '%s\n' "$hits"
  exit 1
fi
exit 0
