"""قص أغراض أبيض وأسود عن ماجنتا صافية: python scripts/key.py [رقم الورقة …]
يقرا sheets.json و img/s<رقم>.png ← pieces/*.png + pieces/pieces.json + check/cut_*.jpg (على أخضر) + check/cut_all.jpg
الغرض رمادي (r=g=b) فكمية الماجنتا بكل بكسل = (min(r,b)-g) مقسومة على كميتها بالخلفية. هيك الحافة والشعر بيطلعوا بشفافية حقيقية وبلا لون زهري
sheets.json: "3": {"names": [بالترتيب], "order": "top" من فوق لتحت | "rows" صفوف ومن الشمال لليمين, "mergeBelow": 0.74 (كل شي تحت هالارتفاع قطعة وحدة، لصف أشجار مثلاً)}"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
import cvio
SH = {k: v for k, v in json.load(open('sheets.json', encoding='utf-8')).items() if k.isdigit()}


def key(n):
    names = SH[n]['names']; a = np.asarray(Image.open(f'img/s{n}.png').convert('RGB')).astype(np.float32); H, W = a.shape[:2]
    m = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]
    if (m > 200).mean() < .1: raise SystemExit(f's{n}: الخلفية مو ماجنتا صافية #FF00FF، أعد توليدها')
    bg = np.median(m[m > 200]); BG = np.median(a[m > 200], 0); al = np.clip((1 - np.clip(m / bg, 0, 1) - .06) / .88, 0, 1)
    c = (a - (1 - al[..., None]) * BG) / np.maximum(al[..., None], .05); g = np.clip(np.where(al > .97, a.mean(2), c[..., 1]), 0, 255)
    col = np.ptp(a, 2)[al > .97]; warn = 'ألوان بالغرض راحت: هالقص للأبيض والأسود بس' if col.size and np.percentile(col, 90) > 40 else ''
    solid = al > .5; lab, k = nd.label(nd.binary_dilation(solid, iterations=5)); sizes = nd.sum(solid, lab, range(1, k + 1)); big = [int(i) + 1 for i in np.argsort(-sizes)[:40] if sizes[i] > 6000]
    mb = SH[n].get('mergeBelow')
    if mb and len(big) > len(names):
        low = [i for i in big if nd.center_of_mass(lab == i)[0] > H * mb]
        for i in low[1:]: lab[lab == i] = low[0]
        big = [i for i in big if i not in low[1:]]
    box = {i: nd.find_objects((lab == i).astype(int))[0] for i in big}
    rows = sorted(big, key=lambda i: box[i][0].start) if SH[n].get('order', 'top') == 'top' else sorted(big, key=lambda i: (round((box[i][0].start + box[i][0].stop) / 2 / (H * .17)), box[i][1].start))
    info = {}
    for i, name in zip(rows, names):
        A = al * (lab == i); ys, xs = np.where(A > .02); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        Image.fromarray(np.dstack([g, g, g, A * 255])[y0:y1, x0:x1].astype(np.uint8), 'RGBA').save(f'pieces/{name}.png')
        info[name] = dict(sheet=int(n), box=[int(x0), int(y0), int(x1), int(y1)], size=[int(x1 - x0), int(y1 - y0)])
    tot = (np.isin(lab, rows) * al)[..., None]; im = Image.fromarray((np.array([0, 255, 132]) * (1 - tot) + g[..., None] * tot).astype(np.uint8)); d = ImageDraw.Draw(im)
    if len(big) != len(names):
        for q, i in enumerate(rows): d.text((box[i][1].start + 8, box[i][0].start + 8), str(q + 1), fill=(255, 0, 0), font_size=64)
    im.save(f'check/cut_{n}.jpg', quality=92); return n, len(big), len(names), info, warn


if __name__ == '__main__':
    os.makedirs('pieces', exist_ok=True); os.makedirs('check', exist_ok=True); todo = [n for n in SH if (n in sys.argv[1:] if len(sys.argv) > 1 else os.path.exists(f'img/s{n}.png'))]; f = 'pieces/pieces.json'
    if not todo: raise SystemExit('ما في ولا img/s<رقم>.png مذكورة بـsheets.json')
    P = json.load(open(f)) if os.path.exists(f) else {}; bad = 0
    with ThreadPoolExecutor(6) as ex:
        for n, k, want, info, warn in ex.map(key, todo):
            ok = k == want; bad += not ok; P.update(info); print(f"s{n}: {k} قطع {'' if ok else f'والمتوقع {want}: شوف الأرقام بـcheck/cut_{n}.jpg'} {warn}", {a: b['size'] for a, b in info.items()})
    json.dump(P, open(f, 'w'), indent=1); T = [Image.open(f'check/cut_{n}.jpg') for n in todo]
    Image.fromarray(np.hstack([np.asarray(t.resize((round(t.width * 768 / t.height), 768))) for t in T])).save('check/cut_all.jpg', quality=90); sys.exit(bool(bad))
