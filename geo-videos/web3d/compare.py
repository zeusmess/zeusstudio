"""Build the Geo style comparison with one browser capture, no episode output."""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'page5/tools'))
from craft2 import comparison


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        frame = Path(work) / 'proof.png'
        subprocess.run(['node', HERE / 'proof.cjs', frame], check=True)
        with Image.open(frame) as im:
            assert im.size == (2160, 3840)
            proof = im.convert('RGB').resize((1080,1920), Image.Resampling.LANCZOS)
        with Image.open(HERE / 'compare_blender_left_web_right.jpg') as im:
            ref = im.resize((2208,1920), Image.Resampling.LANCZOS)
        comparison([(ref,'المرجع الأصلي'), (proof,'تجربة الكواكب')], 'geo-planets.jpg')
