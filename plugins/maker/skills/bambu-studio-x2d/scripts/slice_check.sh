#!/usr/bin/env bash
# slice_check.sh - headless Bambu Studio slice of a model on the Bambu Lab X2D,
# once without and once with support, to check "prints without supports".
#
# Usage:
#   bash slice_check.sh MODEL [--material pla|petg] [--nozzle 0.4]
#                       [--filaments NAME_OR_JSON[,NAME_OR_JSON]] [--pass nosupport|support|both]
#
# MODEL           .stl / .3mf / .obj; path may contain spaces or non-ASCII (it is
#                 copied into a temp dir under the plain name in.<ext>, because the
#                 Bambu Studio CLI fails on paths with spaces).
# --material      pla (default, "Bambu PLA Basic") or petg ("Bambu PETG HF").
# --nozzle        0.2 | 0.4 (default) | 0.6 | 0.8 (whatever machine profiles exist).
# --filaments     one entry replaces --material: a short name (pla, pla-interface ->
#                 Bambu PLA Basic; petg -> Bambu PETG HF) or a path to a filament .json.
#                 TWO entries (dual material, e.g. petg,pla-interface) are NOT sliced:
#                 see exit code 5.
# --pass          which passes to run (default both). Saves slicer runs when only one
#                 is needed.
#
# Output, one line per pass (stdout):
#   PASS=<nosupport|support> warn="<warning_message>" support_layers=<n>
#        support_z=<min>-<max> support_xy=<WxD@x0,y0> time_min=<n> grams=<g>
#   - warn: slicer warning_message of the plate ("" when none), double quotes -> '.
#   - support_layers / support_z / support_xy: from support_map.py. support_xy is
#     "<W>x<D>@<x0>,<y0>": width (X) and depth (Y) in mm of the XY bounding box of
#     all support extrusion, and its min corner in plate coordinates. "none" for
#     support_z / support_xy when there is no support.
#   - time_min: estimated print time, whole minutes.
#   - grams: filament weight in grams from the G-code header.
#
# Exit codes: 0 ok | 2 missing slicer/profile/model, unsupported nozzle or bad usage |
#   4 slicer error (non-zero return_code, no result, crash) |
#   5 NOT CHECKED: dual-filament request. The Bambu Studio CLI 02.09 segfaults on
#   support_interface_filament with two filaments, so nothing is sliced (the binary is
#   not even started); prints
#   PASS=dual status=NOT_CHECKED reason="..." - verify in the GUI.
#
# Environment: BAMBU = slicer binary (default /Applications/BambuStudio.app/Contents/MacOS/BambuStudio);
#   BAMBU_PROFILES = system profile dir (default
#   $HOME/Library/Application Support/BambuStudio/system/BBL, read at runtime, never copied
#   into the repo).
#
# Profile mapping (X2D, nozzle N): machine "Bambu Lab X2D N nozzle"; process Standard =
#   0.2 -> "0.10mm Standard @BBL X2D 0.2 nozzle", 0.4 -> "0.20mm Standard @BBL X2D",
#   0.6 -> "0.30mm Standard @BBL X2D 0.6 nozzle", 0.8 -> "0.40mm Standard @BBL X2D 0.8 nozzle";
#   filament "Bambu <PLA Basic|PETG HF> @BBL X2D N nozzle" (PETG HF has no 0.6 -> exit 2).
# Support pass: process override enable_support=1, support_type=normal(auto).
# The process file is copied with only those keys changed (CLI resolves its inherits).
# Filament profiles are flattened (inherits resolved) because the CLI leaves density 0 otherwise.
# PETG HF has cool_plate_temp 0 and the CLI slices on the Cool Plate, so for the check only
# textured_plate_temp is copied into cool_plate_temp (geometry check, G-code is never printed).
# Never sends anything to a printer.
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
BAMBU="${BAMBU:-/Applications/BambuStudio.app/Contents/MacOS/BambuStudio}"
PROFILES="${BAMBU_PROFILES:-$HOME/Library/Application Support/BambuStudio/system/BBL}"

die() { code="$1"; shift; echo "slice_check: $*" >&2; exit "$code"; }

MODEL=""; MATERIAL=pla; NOZZLE=0.4; FILAMENTS=""; PASSES=both
while [ $# -gt 0 ]; do
  case "$1" in
    --material) [ $# -ge 2 ] || die 2 "--material needs a value"; MATERIAL="$2"; shift 2 ;;
    --nozzle) [ $# -ge 2 ] || die 2 "--nozzle needs a value"; NOZZLE="$2"; shift 2 ;;
    --filaments) [ $# -ge 2 ] || die 2 "--filaments needs a value"; FILAMENTS="$2"; shift 2 ;;
    --pass) [ $# -ge 2 ] || die 2 "--pass needs a value"; PASSES="$2"; shift 2 ;;
    -h|--help) sed -n '2,53p' "$0"; exit 0 ;;
    -*) die 2 "unknown option $1" ;;
    *) [ -z "$MODEL" ] || die 2 "only one MODEL allowed"; MODEL="$1"; shift ;;
  esac
done
[ -n "$MODEL" ] || die 2 "usage: slice_check.sh MODEL [--material pla|petg] [--nozzle 0.4] [--filaments f1,f2] [--pass nosupport|support|both]"
case "$PASSES" in nosupport|support|both) ;; *) die 2 "--pass must be nosupport, support or both" ;; esac
case "$MATERIAL" in pla|petg) ;; *) die 2 "--material must be pla or petg" ;; esac

# Dual material: not checkable headlessly. Decided before anything else runs.
IFS=',' read -r -a FIL <<< "$FILAMENTS"
if [ "${#FIL[@]}" -ge 2 ]; then
  echo 'PASS=dual status=NOT_CHECKED reason="Bambu Studio CLI 02.09 segfaults on support_interface_filament with two filaments; verify in the GUI"'
  exit 5
fi

case "$BAMBU" in /*) ;; */*) BAMBU="$PWD/$BAMBU" ;; esac
[ -f "$MODEL" ] || die 2 "model not found: $MODEL"
[ -x "$BAMBU" ] || die 2 "Bambu Studio binary not found or not executable: $BAMBU (set BAMBU=...)"
[ -d "$PROFILES/machine" ] || die 2 "Bambu Studio system profiles not found: $PROFILES"

# nozzles with a machine profile
NOZZLES=""
for f in "$PROFILES"/machine/"Bambu Lab X2D "*" nozzle.json"; do
  b="$(basename "$f" .json)"; n="${b#Bambu Lab X2D }"; n="${n% nozzle}"
  case "$n" in *[!0-9.]*|"") continue ;; esac
  NOZZLES="$NOZZLES $n"
done
case " $NOZZLES " in
  *" $NOZZLE "*) ;;
  *) die 2 "no X2D machine profile for nozzle $NOZZLE; available nozzles:${NOZZLES:- none}" ;;
esac

case "$NOZZLE" in
  0.2) PROCESS_NAME="0.10mm Standard @BBL X2D 0.2 nozzle" ;;
  0.4) PROCESS_NAME="0.20mm Standard @BBL X2D" ;;
  0.6) PROCESS_NAME="0.30mm Standard @BBL X2D 0.6 nozzle" ;;
  0.8) PROCESS_NAME="0.40mm Standard @BBL X2D 0.8 nozzle" ;;
  *) die 2 "no Standard process mapping for nozzle $NOZZLE" ;;
esac
MACHINE_FILE="$PROFILES/machine/Bambu Lab X2D $NOZZLE nozzle.json"
PROCESS_FILE="$PROFILES/process/$PROCESS_NAME.json"
[ -f "$MACHINE_FILE" ] || die 2 "missing machine profile: $MACHINE_FILE"
[ -f "$PROCESS_FILE" ] || die 2 "missing process profile: $PROCESS_FILE"

# filament: one short name / json path, or --material
FNAME="${FIL[0]:-}"
if [ -z "$FNAME" ]; then FNAME="$MATERIAL"; fi
case "$FNAME" in
  pla|pla-interface) FILAMENT_FILE="$PROFILES/filament/Bambu PLA Basic @BBL X2D $NOZZLE nozzle.json"; BEDFIX="" ;;
  petg) FILAMENT_FILE="$PROFILES/filament/Bambu PETG HF @BBL X2D $NOZZLE nozzle.json"; BEDFIX="--cool-plate-from-textured" ;;
  *.json) FILAMENT_FILE="$FNAME"; BEDFIX="--cool-plate-from-textured" ;;
  *) die 2 "unknown filament '$FNAME' (use pla, pla-interface, petg or a .json path)" ;;
esac
[ -f "$FILAMENT_FILE" ] || die 2 "missing filament profile for $FNAME with a $NOZZLE nozzle: $FILAMENT_FILE"
command -v python3 >/dev/null || die 2 "python3 not found"

# Sandboxed shells may forbid the default temp dir: fall back to the working directory, then $HOME.
TMP="$(mktemp -d 2>/dev/null || mktemp -d "${PWD:-.}/.slice_check.XXXXXX" 2>/dev/null || mktemp -d "${HOME:-.}/.slice_check.XXXXXX" 2>/dev/null)" || die 4 "cannot create temp dir"
trap 'rm -rf "$TMP"' EXIT

ext="${MODEL##*.}"; ext="$(printf '%s' "$ext" | tr '[:upper:]' '[:lower:]')"
cp "$MODEL" "$TMP/in.$ext" || die 2 "cannot copy model"
cp "$MACHINE_FILE" "$TMP/m.json"
cp "$PROCESS_FILE" "$TMP/p.json"
python3 "$HERE/flatten_profile.py" "$PROFILES" filament "$FILAMENT_FILE" "$TMP/f.json" $BEDFIX || die 2 "cannot flatten filament profile"
python3 "$HERE/flatten_profile.py" "$PROFILES" process "$PROCESS_FILE" "$TMP/ps.json" --keep-inherits --set=enable_support=1 --set="support_type=normal(auto)" || die 2 "cannot build support process profile"

run_pass() { # name process.json
  local name="$1" proc="$2" out="out_$1" rc
  mkdir -p "$TMP/$out"
  (cd "$TMP" && "$BAMBU" --orient 0 --arrange 1 --load-settings "m.json;$proc" \
      --load-filaments "f.json" --slice 0 --outputdir "$out" "in.$ext") >"$TMP/$name.log" 2>&1
  rc=$?
  # The CLI exits with 256+return_code for validation errors (e.g. 195, 154), so a high
  # exit code alone is not a crash; a signal exit (134/139) without result.json is.
  if [ ! -f "$TMP/$out/result.json" ]; then
    case "$rc" in
      134|138|139) die 4 "Bambu Studio crashed (exit $rc, no result.json) during the $name pass; not retrying" ;;
      *) die 4 "no result.json in the $name pass (exit $rc): $(tail -n 3 "$TMP/$name.log" | tr '\n' ' ')" ;;
    esac
  fi
  RESULT="$(python3 - "$TMP/$out/result.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
rc = d.get("return_code", -1)
if rc != 0:
    print("ERR|%s (return_code %s)" % (d.get("error_string", "unknown error"), rc)); sys.exit(0)
p = (d.get("sliced_plates") or [{}])[0]
warn = " ".join((p.get("warning_message") or "").split()).replace('"', "'").replace("|", "/")
mins = int(round(float(p.get("total_predication", 0)) / 60.0))
g = sum(float(f.get("total_used_g", 0) or 0) for f in p.get("filaments", []))
print("OK|%s|%d|%.2f" % (warn, mins, g))
PY
)"
  case "$RESULT" in ERR*) die 4 "slicer error in the $name pass: ${RESULT#ERR|}" ;; esac
  [ -f "$TMP/$out/plate_1.gcode" ] || die 4 "no plate_1.gcode in the $name pass"
  IFS='|' read -r _ WARN MINS RGRAMS <<< "$RESULT"
  GRAMS="$(sed -n 's/^; total filament weight \[g\] : *//p' "$TMP/$out/plate_1.gcode" | head -n 1)"
  [ -n "$GRAMS" ] || GRAMS="$RGRAMS"
  SUP="$(python3 "$HERE/support_map.py" "$TMP/$out/plate_1.gcode")" || die 4 "support_map.py failed"
  FIELDS="$(printf '%s' "$SUP" | python3 -c '
import json, sys
s = json.load(sys.stdin)
if s["layers"] == 0:
    print("0 none none")
else:
    x0, y0, x1, y1 = s["bbox"]
    print("%d %g-%g %.1fx%.1f@%.1f,%.1f" % (s["layers"], s["z_min"], s["z_max"], x1 - x0, y1 - y0, x0, y0))
')"
  read -r SL SZ SXY <<< "$FIELDS"
  printf 'PASS=%s warn="%s" support_layers=%s support_z=%s support_xy=%s time_min=%s grams=%.2f\n' \
    "$name" "$WARN" "$SL" "$SZ" "$SXY" "$MINS" "$GRAMS"
}

if [ "$PASSES" != support ]; then run_pass nosupport p.json; fi
if [ "$PASSES" != nosupport ]; then run_pass support ps.json; fi
exit 0
