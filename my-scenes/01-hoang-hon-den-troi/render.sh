#!/usr/bin/env bash
# Hoàng hôn trên hồ, đèn trời bay lên. 8 giây, 1280x720. Cần: ffmpeg, pip install numpy pillow
set -euo pipefail
cd "$(dirname "$0")" && mkdir -p out
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
pids=(); for k in 0 1 2 3; do python3 render.py $k 4 > out/$k.rgb & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
cat out/{0..3}.rgb | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 30 -i - \
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -movflags +faststart out/final.mp4
rm out/*.rgb
