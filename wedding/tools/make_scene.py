"""Draws the Nile at Helwan (nile.svg) and the boat on its own (boat.svg), so that it can sail.  python3 make_scene.py assets
Both share one frame. A night print: wine, rose and champagne gold."""
import math, random, sys
R=random.Random(11); o=[]; W,H,Y=2400,620,330
O='#26060f'; G='#e9c58b'; B='#4d1226'
o.append(f'<path d="M1099.6 {Y}A118 118 0 1 1 1300.4 {Y}Z" fill="{G}"/>')  # the moon, down to the horizon
# far bank and its palms
d=f'M0 {Y}'; x=0
while x<W: x+=R.randint(30,70); d+=f' Q{x-20} {Y-R.randint(8,24)} {x} {Y-R.randint(3,9)}'
o.append(f'<path d="{d} L{W} {Y+2} L0 {Y+2}Z" fill="{B}"/>')
for px,h in [(330,64),(362,88),(420,58),(690,70),(722,52),(1590,60),(1628,84),(1800,56),(1960,90),(2004,66)]:
    t=Y-h; l=R.randint(-6,6)
    o.append(f'<path d="M{px} {Y}Q{px+l} {Y-h/2} {px+l/2} {t}" stroke="{B}" stroke-width="3" fill="none"/>')
    for a in range(-160,-10,19)[:]:
        r=math.radians(a); e=h*.36; cx=px+l/2
        o.append(f'<path d="M{cx} {t}Q{cx+math.cos(r)*e*.7:.0f} {t+math.sin(r)*e*.75:.0f} {cx+math.cos(r)*e:.0f} {t+math.sin(r)*e*.35+e*.35:.0f}" stroke="{B}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
# water: engraved strokes that close up into solid olive
y=Y+6; k=0
while y<H:
    p=(y-Y)/(H-Y); sw=1.2+p*9; x=-R.randint(0,80)
    while x<W:
        ln=R.randint(50,150)*(1+p*2.5); gap=R.randint(10,34)*(1-p)**1.3
        gold=abs(x+ln/2-1200)<130*(1-p*.35) and p<.62
        o.append(f'<path d="M{x:.0f} {y:.0f}h{ln:.0f}" stroke="{G if gold else O}" stroke-width="{sw:.1f}"/>'); x+=ln+gap
    y+=7+p*2.2
o.append(f'<path d="M0 {H-70}H{W}V{H}H0Z" fill="{O}"/>')
# felucca, in its own file
scene=o; o=[]
o.append('<g transform="translate(400)">')
o.append(f'<g fill="{O}"><path d="M640 {Y+44}q100 22 214-6q-14 34-44 38h-122q-34-6-48-32Z"/><path d="M742 {Y+48}L746 {Y-96}h4L752 {Y+48}Z"/></g>'
 f'<path d="M664 {Y+22}Q742 {Y-70} 838 {Y-236}Q872 {Y-90} 846 {Y+18}Q760 {Y+4} 664 {Y+22}Z" fill="#fbf7ec" stroke="{O}" stroke-width="3"/>'
 f'<path d="M700 {Y+14}Q772 {Y-60} 842 {Y-190}M752 {Y+9}Q806 {Y-46} 855 {Y-120}M804 {Y+12}Q838 {Y-20} 858 {Y-56}" stroke="{O}" stroke-width="1.2" fill="none" opacity=".55"/>'
 f'<path d="M656 {Y+27}L842 {Y-244}" stroke="{O}" stroke-width="4.5" stroke-linecap="round"/>')
for x,y,l in [(858,46,46),(872,56,70),(850,66,40),(916,49,34),(906,67,56),(960,58,30)]:
    o.append(f'<path d="M{x} {Y+y}h{l}" stroke="#f7e0da" stroke-width="2.6" stroke-linecap="round" opacity="{.75-(x-850)/220:.2f}"/>')
o.append('</g>')
boat=o; o=scene
# papyrus on both banks
def papyrus(x,top,lean,r):
    tx=x+lean; o.append(f'<path d="M{x} {H}Q{x+lean*.2:.0f} {(H+top)/2:.0f} {tx} {top}" stroke="{O}" stroke-width="{4+r/40:.1f}" fill="none"/>')
    for i in range(30):
        a=math.radians(-172+i*(164/29)+R.uniform(-2,2)); l=r*R.uniform(.82,1.05)
        ex,ey=tx+math.cos(a)*l, top+math.sin(a)*l+abs(math.cos(a))**3*r*.45
        o.append(f'<path d="M{tx} {top}Q{tx+math.cos(a)*l*.6:.0f} {top+math.sin(a)*l*.8:.0f} {ex:.0f} {ey:.0f}" stroke="{O}" stroke-width="1.7" fill="none" stroke-linecap="round"/>')
for x,t,l,r in [(150,250,-24,82),(230,330,14,70),(308,215,30,92),(386,400,26,58),(452,455,34,46),(70,330,-10,74)]:
    papyrus(x,t,l,r)
for x,t,l,r in [(2190,235,20,90),(2110,320,-18,74),(2042,410,-26,56),(2260,370,8,66),(1972,462,-30,44),(2330,290,-14,80)]:
    papyrus(x,t,l,r)
for name,b in (('nile',o),('boat',boat)):
    open(f'{sys.argv[1]}/{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'+''.join(b)+'</svg>')
