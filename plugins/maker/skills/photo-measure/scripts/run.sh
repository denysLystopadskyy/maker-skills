#!/usr/bin/env bash
# Runs measure.py in its own Python environment; builds that environment on first use (about 100 MB, needs network).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
env="${MAKER_MEASURE_ENV:-$HOME/.cache/maker-photo-measure/venv}"
if [ ! -f "$env/.ready" ]; then
  echo "first run: installing opencv-python-headless, numpy and pillow into $env" >&2
  python3 -m venv "$env"
  "$env/bin/python" -m pip install -q --disable-pip-version-check \
    'opencv-python-headless>=4.8,<6' 'numpy>=1.26,<3' 'pillow>=10.1,<14' >&2
  touch "$env/.ready"
fi
exec "$env/bin/python" "$here/measure.py" "$@"
