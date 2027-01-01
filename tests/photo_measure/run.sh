#!/usr/bin/env bash
# All photo-measure tests, in parallel. Uses the skill's own Python environment (built on first use of its run.sh).
set -uo pipefail
cd "$(dirname "$0")"
export PYBIN="${PYTHON:-${MAKER_MEASURE_ENV:-$HOME/.cache/maker-photo-measure/venv}/bin/python}"
[ -x "$PYBIN" ] || { bash ../../plugins/maker/skills/photo-measure/scripts/run.sh --help >/dev/null || exit 2; }
grep -o 'def test_[a-z_0-9]*' test_measure.py | sed 's/def //' | xargs -P 4 -n 1 bash -c '
  if out="$("$PYBIN" -m unittest "test_measure.T.$0" 2>&1)"; then echo "ok   $0"; else echo "FAIL $0"; echo "$out" | tail -15; exit 1; fi'
