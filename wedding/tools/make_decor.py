"""Draws assets/roses.svg and assets/kosha.svg.  python3 make_decor.py assets"""
import math, random, sys
R=random.Random(5); out=sys.argv[1]
REDS=['#5c0f24','#7a1730','#96233f','#b03a54','#c65a70']
PINKS=['#c57f86','#d6979a','#e5b1b0','#f0c9c5','#f9dfda']
IVORY=['#dcb9a4','#e8ccb9','#f2ddcd','#f9ebe0','#fff7f0']
pol=lambda x,y,a,r:(x+math.cos(a)*r,y+math.sin(a)*r)
def rose(x,y,r,C):
    o=[]; a0=R.random()*6
    for ring,(n,d,w,c) in enumerate([(6,.60,.50,0),(6,.47,.45,1),(5,.35,.39,2),(4,.23,.32,3),(3,.12,.25,2)]):
        for i in range(n):
            a=a0+ring*.55+i*2*math.pi/n+R.uniform(-.08,.08); px,py=pol(x,y,a,d*r); q=w*r; g=math.degrees(a)
            # a petal: dark body, lighter curled lip on its outer edge
            o.append(f'<g transform="translate({px:.1f} {py:.1f}) rotate({g+90:.0f}) scale({q:.2f})">'
             f'<path d="M-.95 .5C-1.25 -.35 -.6 -.98 0 -.86C.6 -1 1.25 -.35 .95 .5C.5 1 -.5 1 -.95 .5Z" fill="{C[c]}"/>'
             f'<path d="M-1.02 .05C-1 -.55 -.55 -.98 0 -.86C.55 -1 1 -.55 1.02 .05C.75 -.42 .4 -.64 0 -.6C-.4 -.64 -.75 -.42 -1.02 .05Z" fill="{C[min(4,c+1)]}"/></g>')
    s=r*.17; o.append(f'<circle cx="{x}" cy="{y}" r="{s:.1f}" fill="{C[1]}"/><path d="M{x-s*.6:.1f} {y}a{s*.6:.1f} {s*.6:.1f} 0 1 1 {s*.7:.1f} {s*.55:.1f}a{s*.35:.1f} {s*.35:.1f} 0 1 1 {s*.1:.1f} {-s*.6:.1f}" fill="none" stroke="{C[4]}" stroke-width="{r*.035:.1f}" stroke-linecap="round"/>')
    return ''.join(o)
def leaf(x,y,a,l,c='#b98d4f'):
    ex,ey=pol(x,y,a,l); p,q=pol(x,y,a-.42,l*.58),pol(x,y,a+.42,l*.58)
    return f'<path d="M{x:.0f} {y:.0f}Q{p[0]:.0f} {p[1]:.0f} {ex:.0f} {ey:.0f}Q{q[0]:.0f} {q[1]:.0f} {x:.0f} {y:.0f}Z" fill="{c}"/><path d="M{x:.0f} {y:.0f}L{ex:.0f} {ey:.0f}" stroke="#8d6632" stroke-width="1"/>'
def sprig(x,y,a,l):
    ex,ey=pol(x,y,a,l); o=f'<path d="M{x} {y}L{ex:.0f} {ey:.0f}" stroke="#d9b172" stroke-width="2"/>'
    for t in(.45,.62,.8,1):
        for s in(-1,1):
            bx,by=pol(x,y,a,l*t); cx,cy=pol(bx,by,a+s*.7,l*.16); o+=f'<path d="M{bx:.0f} {by:.0f}L{cx:.0f} {cy:.0f}" stroke="#d9b172" stroke-width="1.5"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{l*.032:.1f}" fill="#f6deb4"/>'
    return o
svg=lambda w,h,b,d='':f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{d}{"".join(b)}</svg>'
# corner bouquet, for the bottom right
b=[]
for x,y,a,l in[(210,170,-2.0,150),(150,250,-2.6,140),(290,150,-1.45,140),(110,320,-2.95,105)]: b.append(sprig(x,y,a,l))
for x,y,a,l in[(230,190,-2.35,130),(180,230,-2.85,120),(260,170,-1.75,130),(330,150,-1.15,90),(120,310,-2.6,95),(130,350,3.05,100)]: b.append(leaf(x,y,a,l))
for x,y,r,c in[(330,185,58,PINKS),(150,318,52,PINKS),(235,215,66,REDS),(355,290,72,REDS),(180,385,50,REDS),(262,325,72,IVORY),(330,390,62,PINKS),(125,392,36,IVORY)]: b.append(rose(x,y,r,c))
open(out+'/roses.svg','w').write(svg(400,420,b))
# kosha: draped arch, roses, chandelier, candles, sofa
b=['<ellipse cx="300" cy="566" rx="286" ry="26" fill="#efcac3"/>',
 '<path d="M110 560V270A190 190 0 0 1 490 270V560Z" fill="#6b1a30"/>']
for i in range(9):
    x=126+i*43.5; top=270-math.sqrt(max(0,176**2-(x-300)**2)); b.append(f'<path d="M{x:.0f} {top:.0f}V558" stroke="#7f2741" stroke-width="13"/>')
b.append('<path d="M112 250Q210 300 196 558H112ZM488 250Q390 300 404 558H488Z" fill="#fbe9e3"/><path d="M118 300Q180 340 168 558M130 290Q196 340 184 558M482 300Q420 340 432 558M470 290Q404 340 416 558" stroke="#eac6bf" stroke-width="3" fill="none"/>')
b.append('<path d="M110 560V270A190 190 0 0 1 490 270V560" fill="none" stroke="#b98d4f" stroke-width="9"/>')
def lamp(x,y,r): return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r*3.4:.0f}" fill="url(#k)"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff3d6"/>'
for i,x in enumerate(range(200,401,25)):
    l=34+[10,42,20,60,30,60,20,42,10][i]; t=270-math.sqrt(186**2-(x-300)**2); b.append(f'<path d="M{x} {t:.0f}V{t+l:.0f}" stroke="#d9b172" stroke-width="1.4"/>'+lamp(x,t+l+5,5))
b.append('<g fill="#e9c58b"><path d="M196 560V470q0-46 44-46q30-34 60-34t60 34q44 0 44 46V560h-16V536H212V560Z"/></g><path d="M222 474q0-26 26-26q24-32 52-32t52 32q26 0 26 26V500H222Z" fill="#f7e0da"/><path d="M212 498q0-10 10-10H378q10 0 10 10V532H212Z" fill="#fdf5f1"/><path d="M300 488V532" stroke="#eac6bf" stroke-width="2"/>')
b.append(''.join(f'<circle cx="{x}" cy="{y}" r="3" fill="#b98d4f"/>' for x,y in[(262,462),(300,446),(338,462),(281,474),(319,474)]))
for a in range(186,356,9):
    q=math.radians(a); x,y=pol(300,270,q,190)
    if abs(a-270)>22: b.append(leaf(x,y,q+R.uniform(-.9,.9),R.uniform(34,48)))
for a in list(range(180,250,11))+list(range(292,362,11)):
    q=math.radians(a); x,y=pol(300,270,q,190+R.uniform(-7,7)); b.append(rose(round(x),round(y),R.uniform(21,31),R.choice([REDS,PINKS,IVORY,REDS])))
for x,s in((110,1),(490,-1)):
    for y,r,d in[(300,25,0),(340,29,8),(384,24,-6),(422,20,4)]: b.append(leaf(x,y,R.uniform(0,6),38)+rose(x+d*s,y,r,R.choice([REDS,PINKS,IVORY])))
    for y,r,d,c in[(522,26,-34,PINKS),(518,30,26,IVORY),(552,32,-4,REDS),(556,24,46,PINKS),(558,22,-52,REDS)]: b.append(rose(x+d*s,y,r,c))
for x,h in[(20,60),(44,38),(556,38),(580,60)]: b.append(f'<path d="M{x-8} 572V{572-h}h16V572Z" fill="#fdf5f1"/><path d="M{x} {572-h}v-7" stroke="#6b1a30" stroke-width="1.5"/>'+lamp(x,572-h-12,4.5))
open(out+'/kosha.svg','w').write(svg(600,600,b,'<defs><radialGradient id="k"><stop stop-color="#ffce7a" stop-opacity=".75"/><stop offset="1" stop-color="#ffce7a" stop-opacity="0"/></radialGradient></defs>'))
