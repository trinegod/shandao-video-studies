#!/bin/bash
set -eu
umask 077
export OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=6
trap 'rc=$?; printf "%s\n" "$rc" > motion.exit' EXIT
blender --background --factory-startup --disable-autoexec --threads 6 --python-exit-code 9 --python inspect_loop.py > loop-alignment.log 2>&1
for study in 03 05 06; do
  python3 -B render.py motion --study "$study" --out test12 --threads 6
  python3 -B render.py motion --study "$study" --out test24 --samples 24 --threads 6
done
