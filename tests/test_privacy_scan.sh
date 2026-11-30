#!/usr/bin/env bash
# Tests for tools/privacy_scan.sh.
# Forbidden patterns are built by concatenation so this tracked file does not
# trip the scanner it tests.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCANNER="$ROOT/tools/privacy_scan.sh"
HIT_TEXT="x@gm""ail.com"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() { echo "FAIL: $1"; exit 1; }

cd "$TMP" || exit 1
git init -q -b main
git config user.email "test@example.invalid"
git config user.name "test"
mkdir -p tools && cp "$SCANNER" tools/privacy_scan.sh
echo "clean" > README.txt
git add -A && git commit -q -m init

# RED/GREEN case 1: a hit must make the scanner exit 1.
echo "$HIT_TEXT" > leak.txt
git add -A && git commit -q -m leak
out="$(bash tools/privacy_scan.sh 2>&1)"; rc=$?
[ "$rc" -eq 1 ] || fail "expected exit 1 with a hit, got $rc (output: $out)"
echo "$out" | grep -q "leak.txt:1:" || fail "expected file:line:match output, got: $out"

# Case 2: after removing the hit the scanner must exit 0.
git rm -q leak.txt && git commit -q -m remove
out="$(bash tools/privacy_scan.sh 2>&1)"; rc=$?
[ "$rc" -eq 0 ] || fail "expected exit 0 when clean, got $rc (output: $out)"

# Case 3: a real username path must be flagged.
USER_PATH="/Us""ers/alice/notes.txt"
echo "$USER_PATH" > user_path.txt
git add -A && git commit -q -m user_path
out="$(bash tools/privacy_scan.sh 2>&1)"; rc=$?
[ "$rc" -eq 1 ] || fail "expected exit 1 for real username path, got $rc (output: $out)"
echo "$out" | grep -q "user_path.txt:1:" || fail "expected user_path.txt hit, got: $out"
git rm -q user_path.txt && git commit -q -m remove_user_path

# Case 4: generic placeholders must not be flagged.
printf '%s\n' "/Us""ers/\$(id -un)/x" "/Us""ers/.../y" > placeholders.txt
git add -A && git commit -q -m placeholders
out="$(bash tools/privacy_scan.sh 2>&1)"; rc=$?
[ "$rc" -eq 0 ] || fail "expected exit 0 for generic placeholders, got $rc (output: $out)"

# Case 5: extra patterns from PRIVACY_PATTERNS_FILE (fake token).
printf '%s\n' "# comment" "" "zz-secret-token" > "$TMP/extra.txt"
echo "has zz-secret-token inside" > extra_hit.txt
git add -A && git commit -q -m extra
out="$(PRIVACY_PATTERNS_FILE="$TMP/extra.txt" bash tools/privacy_scan.sh 2>&1)"; rc=$?
[ "$rc" -eq 1 ] || fail "expected exit 1 for extra pattern, got $rc (output: $out)"
echo "$out" | grep -q "extra_hit.txt:1:" || fail "expected extra_hit.txt hit, got: $out"
out="$(bash tools/privacy_scan.sh 2>&1)"; rc=$?
[ "$rc" -eq 0 ] || fail "expected exit 0 without extra patterns file, got $rc (output: $out)"

# Case 5b: repo-root .privacy-patterns is read, and is not scanned itself.
echo "zz-secret-token" > .privacy-patterns
out="$(bash tools/privacy_scan.sh 2>&1)"; rc=$?
[ "$rc" -eq 1 ] || fail "expected exit 1 via .privacy-patterns, got $rc (output: $out)"
echo "$out" | grep -q "^.privacy-patterns:" && fail "scanner must not scan .privacy-patterns"
rm .privacy-patterns
git rm -q extra_hit.txt && git commit -q -m remove_extra

# Case 6: a grep failure must fail closed (exit 2), not report clean.
mkdir -p fakebin
printf '#!/bin/sh\nexit 2\n' > fakebin/grep
chmod +x fakebin/grep
out="$(PATH="$TMP/fakebin:$PATH" bash tools/privacy_scan.sh 2>&1)"; rc=$?
[ "$rc" -eq 2 ] || fail "expected exit 2 when grep fails, got $rc (output: $out)"

echo "PASS: privacy_scan.sh tests"
