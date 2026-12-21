#!/bin/bash
# Renders all 3D episode backgrounds in order; already-rendered frames are skipped, so it can be re-run after an interruption.
cd "$(dirname "$0")"
for n in "${@:-core water towers ice}"; do
  for m in $n; do ../.blender-venv/bin/python $m.py -- ../out/3d/$m-1 --samples 6 >> ../out/3d/$m-1.log 2>&1; done
done
