#!/usr/bin/env bash
# Eval scaffold: runs unsandboxed in the case dir's staged working directory.
# Puts the fixture model in the cwd and mirrors the system slicer profiles into
# the sandbox HOME (cwd/../Library/...) so slice_check.sh finds them at its
# default path. The copy lives only in the temp run dir, never in the repo.
set -eu
cp "$(dirname "$0")/slot25.stl" ./slot25.stl
SRC="$(dscl . -read "/Users/$(id -un)" NFSHomeDirectory 2>/dev/null | awk '{print $2}')"
SRC="${SRC:-/Users/$(id -un)}/Library/Application Support/BambuStudio/system/BBL"
DST="$(cd .. && pwd)/Library/Application Support/BambuStudio/system"
mkdir -p "$DST"
if [ -d "$SRC" ]; then
  cp -R "$SRC" "$DST/"
fi
