#!/usr/bin/env bash
# Setup for a cloud machine (Codex Cloud, Linux). Run from the repo root: bash cloud_setup.sh
set -euo pipefail; cd "$(dirname "$0")"
SUDO=""; [ "$(id -u)" = 0 ] || SUDO="sudo"
command -v ffmpeg >/dev/null || { $SUDO apt-get update -qq; $SUDO apt-get install -y -qq ffmpeg; }
command -v uv >/dev/null || python3 -m pip install -q uv --break-system-packages 2>/dev/null || python3 -m pip install -q uv
UV="uv"; command -v uv >/dev/null || UV="python3 -m uv"
# حارة 8 بت
[ -d page5/.venv ] || $UV venv -q page5/.venv
$UV pip install -q --python page5/.venv/bin/python -r page5/requirements.txt
page5/.venv/bin/python -c "from PIL import features; assert features.check('raqm'), 'Pillow has no raqm: Arabic text would break'"
# Geo عربي (these scenes need Python 3.11 and bpy 4.2.0 exactly)
[ -d geo-videos/.blender-venv ] || $UV venv -q --python 3.11 geo-videos/.blender-venv
$UV pip install -q --python geo-videos/.blender-venv/bin/python bpy==4.2.0 numpy
python3 -c "import numpy" 2>/dev/null || python3 -m pip install -q numpy --break-system-packages 2>/dev/null || python3 -m pip install -q numpy
(cd geo-videos && npm install --silent && { node -e "require('playwright')" 2>/dev/null || npm install --silent --no-save playwright; })
(cd geo-videos && npx playwright install --with-deps chromium) || echo "WARN: no Chromium, the Geo overlay step will not run"
echo "setup ok"
