#!/bin/bash
set -eu
umask 077
export OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=6
trap 'rc=$?; printf "%s\n" "$rc" > proofs.exit' EXIT
python3 -B render.py proof --threads 6
python3 -B render.py detail --threads 6
python3 -B - <<'BOUNDARIES'
import render,sys
render.settings['proof']=(1080,1920,12)
render.proof['05']=[137,211,244,277,288]
render.proof['06']=[1,78,109,110,258,327,576,577]
for study in ('05','06'):
    sys.argv=['render.py','proof','--study',study,'--out','out-boundaries','--threads','6']
    render.main()
BOUNDARIES
