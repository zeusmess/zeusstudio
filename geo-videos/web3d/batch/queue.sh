#!/usr/bin/env bash
set -euo pipefail
here=geo-videos/web3d/batch
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
for slug in "$@"; do
  dir="$WORK/$slug"
  if [[ ! -s "$dir/parts.txt" ]]; then
    if [[ $slug == ep* ]]; then node page5/tools/film.cjs "$slug"
    else node "$here/render.cjs" "$slug"; fi
  fi
  bash "$here/finish.sh" "$slug"
  page5/.venv/bin/python "$here/package.py" "$slug"
done
