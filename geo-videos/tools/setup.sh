#!/usr/bin/env bash
# One-time setup (macOS / Linux / Windows WSL). Needs: node 18+, python 3.11, ffmpeg.
set -euo pipefail; cd "$(dirname "$0")/.."
npm install
npm install --no-save playwright && npx playwright install chromium
python3.11 -m venv .blender-venv
.blender-venv/bin/pip install bpy==4.2.0 numpy
python3 -m pip install --user numpy
ffmpeg -version | head -1
echo "setup ok"
