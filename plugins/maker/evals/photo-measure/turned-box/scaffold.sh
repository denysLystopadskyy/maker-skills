#!/usr/bin/env bash
# Puts the synthetic photo (true size 91 x 43 x 27 mm) in the staged working directory and copies the skill's
# Python environment into the sandbox HOME: the run has no network and may not read the real one.
set -eu
cp "$(dirname "$0")/IMG_3177.jpg" ./IMG_3177.jpg
HOME_REAL="$(dscl . -read "/Users/$(id -un)" NFSHomeDirectory 2>/dev/null | awk '{print $2}')"
ENV_REAL="${HOME_REAL:-/Users/$(id -un)}/.cache/maker-photo-measure"
DST="$(cd .. && pwd)/.cache"
mkdir -p "$DST"
if [ -d "$ENV_REAL" ] && [ ! -e "$DST/maker-photo-measure" ]; then
  cp -cR "$ENV_REAL" "$DST/maker-photo-measure" 2>/dev/null || cp -R "$ENV_REAL" "$DST/maker-photo-measure"
fi
