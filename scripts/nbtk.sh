#!/usr/bin/env sh
# Run the toolkit from a source checkout. Set NBTK_NO_COPY=1 to keep the clipboard untouched.
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd) || exit 1
PYTHONPATH="$root/python:$root${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONPATH
if [ -z "${NBTK_NO_COPY:-}" ]; then set -- --copy "$@"; fi
exec "${PYTHON:-python3}" -m nbtk "$@"
