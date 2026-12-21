import sys, os
out = sys.argv[1]
G=["X......X","XX....XX","XXXXXXXX","XEEXXERX","XXXXXXXX","XXXXXXXX",".XXXXXX.","..XXXX.."]
Y,INK,AMB,RED,NIGHT,BRICK="#FFD666","#0a0812","#FFAA00","#EB283C","#141028","#B05434"
def mark(cell, body=INK, eye=AMB, red=RED):
    r=[]
    for y,row in enumerate(G):
        for x,c in enumerate(row):
            if c=='.': continue
            col={'X':body,'E':eye,'R':red}[c]
            r.append(f'<rect x="{x*cell}" y="{y*cell}" width="{cell}" height="{cell}" fill="{col}"/>')
    s=8*cell
    return f'<svg width="{s}" height="{s}" viewBox="0 0 {s} {s}" shape-rendering="crispEdges">{"".join(r)}</svg>'
css=f"""@font-face{{font-family:L;src:url(fonts/Lalezar.ttf)}}@font-face{{font-family:C;src:url(fonts/Cairo-Black.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{background:#555}}.f{{display:flex;align-items:center;justify-content:center}}
.t{{font-family:L;line-height:1;direction:rtl}}.s{{font-family:C;direction:rtl}}"""
pieces={
 'profile-instagram': (1080,1080,f'<div class="f" style="width:1080px;height:1080px;background:{Y}">{mark(80)}</div>'),
 'mark-transparent': (1080,1080,f'<div class="f" style="width:1080px;height:1080px">{mark(120)}</div>'),
 'lockup-night': (1600,640,f'<div class="f" style="width:1600px;height:640px;background:{NIGHT};gap:70px;direction:rtl"><div class="f" style="width:400px;height:400px;background:{Y}">{mark(40)}</div><div class="t" style="color:{Y};font-size:230px">حارة ٨ بِت</div></div>'),
 'lockup-yellow': (1600,640,f'<div class="f" style="width:1600px;height:640px;background:{Y};gap:70px;direction:rtl">{mark(50)}<div class="t" style="color:{INK};font-size:230px">حارة ٨ بِت</div></div>'),
 'mono-black': (1080,1080,f'<div class="f" style="width:1080px;height:1080px;background:#fff">{mark(100,INK,"#fff","#fff")}</div>'),
 'mono-white': (1080,1080,f'<div class="f" style="width:1080px;height:1080px;background:{INK}">{mark(100,"#fff",INK,INK)}</div>'),
 'endcard-reel': (1080,1920,f'<div class="f" style="width:1080px;height:1920px;background:{NIGHT};flex-direction:column;gap:60px"><div class="f" style="width:520px;height:520px;background:{Y}">{mark(50)}</div><div class="t" style="color:{Y};font-size:190px">حارة ٨ بِت</div><div class="s" style="color:#fff;font-size:58px">حكاية جديدة كل يومين</div><div style="font-family:C;color:{AMB};font-size:64px">@hara.8bit</div></div>'),
 'colors': (1600,500,'<div style="display:flex;width:1600px;height:500px">'+''.join(f'<div style="flex:1;background:{c};display:flex;align-items:flex-end;justify-content:center;padding-bottom:40px;font-family:C;font-size:40px;color:{"#fff" if c in (INK,NIGHT,BRICK,RED) else INK}">{c}<br>{n}</div>' for c,n in [(Y,"كهرمان"),(AMB,"العين"),(RED,"التفصيلة الحمرا"),(INK,"الحبر"),(NIGHT,"ليل الحارة"),(BRICK,"الطوب")])+'</div>'),
}
html='<html><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+''.join(f'<div id="{k}" style="width:{w}px;height:{h}px;margin-bottom:20px">{b}</div>' for k,(w,h,b) in pieces.items())+'</body></html>'
open(os.path.join(out,'kit.html'),'w').write(html)
for k,(w,h,b) in pieces.items():
    if k.startswith(('profile','mark','mono')):
        open(os.path.join(out,k+'.svg'),'w').write(b.split('>',1)[1].rsplit('</div>',1)[0] if False else '')
print(" ".join(pieces))
