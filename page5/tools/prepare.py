"""Build caption and asset references. Run after cast_assets.py."""
import json,os
from pathlib import Path
base=Path(__file__).resolve().parents[1]
root=Path(os.getenv('WORK','/tmp/studio'))
for ep in range(6,11):
    name=f'ep{ep:02d}'
    cfg=json.loads((base/'episodes'/f'{name}.json').read_text())
    path=root/name/'assets'
    path.mkdir(exist_ok=True,parents=True)
    used={'handle','eye','wink','end','night','cat0','cat1'}
    for shot in cfg['shots']:
        used.add(shot['bg'])
        for a in shot['cast']:
            if a=='cat':continue
            for kind in ('rest','talk','blink'):
                used.add(a.replace(':','_')+'_'+kind)
    for key in ['table','chair','iron']:used.add(key)
    for im in (root/'cast').glob('*.png'):
        if im.stem in used and not (path/im.name).exists():(path/im.name).symlink_to(im.resolve())
    assert not {a for a in used if not a.endswith('_talk') and not (path/(a+'.png')).exists()}
