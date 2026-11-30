#!/usr/bin/env bash
# Tests for plugins/maker/skills/bambu-studio-x2d/scripts/slice_check.sh.
# Real slices need Bambu Studio installed; the run is kept to ~6 slicer launches
# (each slice launches the GUI binary headless; do not add launches casually).
# Never talks to a printer.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SC="$ROOT/plugins/maker/skills/bambu-studio-x2d/scripts/slice_check.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() { echo "FAIL: $1"; exit 1; }
ok() { echo "ok: $1"; }

python3 "$ROOT/tests/fixtures/make_fixtures.py" "$TMP/fx" >/dev/null || fail "fixture generation"

# field LINE KEY -> value (quoted values lose their quotes)
field() { printf '%s\n' "$1" | sed -E -n "s/.*[ ]$2=(\"[^\"]*\"|[^ ]*).*/\1/p" | tr -d '"'; }
pass_line() { printf '%s\n' "$1" | grep "^PASS=$2 "; }
bbox_w() { printf '%s' "$1" | sed -E -n 's/^([0-9.]*)x.*/\1/p'; }
zmax() { printf '%s' "$1" | sed -E -n 's/^[0-9.]*-([0-9.]*)$/\1/p'; }
le() { awk -v a="$1" -v b="$2" 'BEGIN{exit !(a+0<=b+0)}'; }
ge() { awk -v a="$1" -v b="$2" 'BEGIN{exit !(a+0>=b+0)}'; }

# --- no slicer launched below this line (stub binary / early exits) ---

# Dual material: exit 5, NOT_CHECKED, and the binary is never started.
STUB="$TMP/stub_bambu.sh"; MARK="$TMP/stub_was_run"
printf '#!/bin/sh\necho started > "%s"\nexit 99\n' "$MARK" > "$STUB"; chmod +x "$STUB"
out="$(BAMBU="$STUB" bash "$SC" "$TMP/fx/slot25.stl" --filaments petg,pla-interface 2>&1)"; rc=$?
[ "$rc" -eq 5 ] || fail "dual: expected exit 5, got $rc: $out"
printf '%s' "$out" | grep -q '^PASS=dual status=NOT_CHECKED reason="' || fail "dual: missing NOT_CHECKED line: $out"
[ ! -e "$MARK" ] || fail "dual: the slicer binary was launched"
ok "dual filaments exit 5, slicer not launched"

# Review Focus 1: missing slicer -> exit 2
out="$(BAMBU=/nonexistent bash "$SC" "$TMP/fx/slot25.stl" 2>&1)"; rc=$?
[ "$rc" -eq 2 ] || fail "missing slicer: expected exit 2, got $rc: $out"
ok "missing slicer exit 2"

# Review Focus 5: unknown nozzle lists the nozzles; PETG has no 0.6 profile
out="$(BAMBU="$STUB" bash "$SC" "$TMP/fx/slot25.stl" --nozzle 0.3 2>&1)"; rc=$?
[ "$rc" -eq 2 ] || fail "nozzle 0.3: expected exit 2, got $rc: $out"
for n in 0.2 0.4 0.6 0.8; do printf '%s' "$out" | grep -q "$n" || fail "nozzle 0.3 message must list $n: $out"; done
ok "nozzle 0.3 exit 2 lists nozzles"
out="$(BAMBU="$STUB" bash "$SC" "$TMP/fx/slot25.stl" --material petg --nozzle 0.6 2>&1)"; rc=$?
[ "$rc" -eq 2 ] || fail "petg 0.6: expected exit 2, got $rc: $out"
ok "petg 0.6 exit 2"
[ ! -e "$MARK" ] || fail "an early-exit case launched the slicer"

# --- real slices ---

# 1+2. slot25 PLA, via a path with spaces and Cyrillic (Review Focus 2): both passes
mkdir -p "$TMP/тест з пробілом"
cp "$TMP/fx/slot25.stl" "$TMP/тест з пробілом/деталь 1.stl"
out="$(bash "$SC" "$TMP/тест з пробілом/деталь 1.stl" --material pla 2>&1)"; rc=$?
echo "$out"
[ "$rc" -eq 0 ] || fail "slot25 pla (cyrillic/space path) exit $rc: $out"
ns="$(pass_line "$out" nosupport)"; su="$(pass_line "$out" support)"
[ -n "$ns" ] && [ -n "$su" ] || fail "slot25: missing PASS lines"
[ -z "$(field "$ns" warn)" ] || fail "slot25 nosupport warn not empty: $ns"
ze="$(zmax "$(field "$su" support_z)")"; w="$(bbox_w "$(field "$su" support_xy)")"
[ -n "$ze" ] && le "$ze" 5.2 || fail "slot25 support z max '$ze' > 5.2: $su"
# Observed 32.5 mm: slot ~25 mm + first-layer support brim; the part is 60 mm wide.
[ -n "$w" ] && le "$w" 35 || fail "slot25 support width '$w' > 35: $su"
g="$(field "$ns" grams)"; ge "${g:-0}" 1 || fail "slot25 grams not real (got '$g'): $ns"
ok "slot25 pla + cyrillic/space path"

# 3. slot101 PLA: wide support (support pass only)
out="$(bash "$SC" "$TMP/fx/slot101.stl" --material pla --pass support 2>&1)"; rc=$?
echo "$out"
[ "$rc" -eq 0 ] || fail "slot101 exit $rc: $out"
w="$(bbox_w "$(field "$(pass_line "$out" support)" support_xy)")"
[ -n "$w" ] && ge "$w" 90 || fail "slot101 support width '$w' < 90: $out"
ok "slot101 pla"

# 4. bump_rail. PINNED (observed on Bambu Studio 02.09.01.70): the no-support pass
#    warns "floating cantilever"; the support pass puts 2 support layers at Z 0.2-0.4
#    (<1) under the rail. Only the nosupport pass is re-run here.
out="$(bash "$SC" "$TMP/fx/bump_rail.stl" --material pla --pass nosupport 2>&1)"; rc=$?
echo "$out"
[ "$rc" -eq 0 ] || fail "bump_rail exit $rc: $out"
printf '%s' "$(field "$(pass_line "$out" nosupport)" warn)" | grep -qi "floating cantilever" || fail "bump_rail: expected 'floating cantilever' warning: $out"
ok "bump_rail nosupport warns (floating cantilever)"

# 5. PETG slot25 succeeds (support pass only)
out="$(bash "$SC" "$TMP/fx/slot25.stl" --material petg --pass support 2>&1)"; rc=$?
echo "$out"
[ "$rc" -eq 0 ] || fail "slot25 petg exit $rc: $out"
g="$(field "$(pass_line "$out" support)" grams)"; ge "${g:-0}" 1 || fail "petg grams not real (got '$g')"
ok "slot25 petg"

# 6. Review Focus 5: nozzle 0.6. KNOWN LIMITATION (observed on Bambu Studio 02.09.01.70):
#    the 0.6 machine + "0.30mm Standard @BBL X2D 0.6 nozzle" + PLA Basic 0.6 profiles
#    load, but the slice fails with return_code -102 ("Found G-code in unprintable area
#    of multi-extruder printers"), so slice_check exits 4. Pinned as observed; when a
#    cause is found (placement/arrange for the 0.6 dual-nozzle config) flip this to
#    expect exit 0.
out="$(bash "$SC" "$TMP/fx/slot25.stl" --nozzle 0.6 --pass nosupport 2>&1)"; rc=$?
echo "$out"
[ "$rc" -eq 4 ] || fail "nozzle 0.6: expected the pinned exit 4 (known limitation), got $rc: $out"
printf '%s' "$out" | grep -q "unprintable area" || fail "nozzle 0.6: expected the pinned 'unprintable area' error: $out"
ok "nozzle 0.6 (pinned known limitation: exit 4, unprintable area)"

echo "ALL PASS"
