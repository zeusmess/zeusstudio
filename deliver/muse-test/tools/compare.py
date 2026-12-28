"""Stage 1 (muse-test): side-by-side comparison + pixel-difference stats.

Usage: compare.py <finished.png> <rerender.png> <out.jpg> "<left label>" "<right label>"
Each panel is scaled to 540x960 (half size, same scale both sides) under a label bar.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

fin_path, re_path, out_path, left_label, right_label = sys.argv[1:6]
fin = Image.open(fin_path).convert('RGB')
rer = Image.open(re_path).convert('RGB')
assert fin.size == rer.size == (1080, 1920), (fin.size, rer.size)

a = np.asarray(fin).astype(np.int16)
b = np.asarray(rer).astype(np.int16)
diff = np.abs(a - b)
mae = diff.mean()
pct_close = (diff.max(axis=2) <= 12).mean() * 100
psnr = 20 * np.log10(255 / np.sqrt(((a - b) ** 2).mean()))
print(f'{out_path}: MAE={mae:.2f}/255  pixels within 12/255: {pct_close:.1f}%  PSNR={psnr:.1f} dB')

W, H, BAR = 540, 960, 64
sheet = Image.new('RGB', (W * 2, H + BAR), (18, 14, 32))
sheet.paste(fin.resize((W, H), Image.LANCZOS), (0, BAR))
sheet.paste(rer.resize((W, H), Image.LANCZOS), (W, BAR))
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
except OSError:
    font = ImageFont.load_default()
for i, label in enumerate([left_label, right_label]):
    d.text((i * W + W // 2, BAR // 2), label, font=font, fill=(255, 214, 102), anchor='mm')
d.line([(W, 0), (W, H + BAR)], fill=(255, 214, 102), width=3)
sheet.save(out_path, quality=92)
print('wrote', out_path, sheet.size)
