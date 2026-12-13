#!/bin/bash
set -eu
umask 077
export OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=6
trap 'rc=$?; printf "%s\n" "$rc" > master.exit' EXIT
test "$(cat motion.exit)" = 0
if pgrep -u "$(id -u)" -x blender >/dev/null; then
  echo 'Another Blender process is active; refusing to overlap.' >&2
  exit 1
fi
date -u +%Y-%m-%dT%H:%M:%SZ > master.started
python3 -B render.py master --threads 6
date -u +%Y-%m-%dT%H:%M:%SZ > master.finished
