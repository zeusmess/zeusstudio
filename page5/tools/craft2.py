"""Optional lighting for layered stills. Run directly for the ep05 style proof."""
from pathlib import Path
from random import Random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont


def wash(im, color, opacity):
    alpha = Image.fromarray(np.clip(opacity * 255, 0, 255).astype('uint8'))
    light = Image.new('RGBA', im.size, color)
    light.putalpha(alpha)
    im.alpha_composite(light)


def paint(im, draw, blur=0):
    ink = Image.new('RGBA', im.size)
    draw(ImageDraw.Draw(ink))
    im.alpha_composite(ink.filter(ImageFilter.GaussianBlur(blur)) if blur else ink)


def lit_sprite(scene, sprite, width=6):
    """Keep the exact alpha and registration. Backlight comes from upper right."""
    box = sprite.getbbox()
    part = sprite.crop(box)
    a = part.getchannel('A')
    y, x = np.mgrid[:part.height, :part.width].astype('f')
    x /= part.width
    y /= part.height
    inset = Image.new('L', part.size)
    inset.paste(a, (-width, width))
    rim = np.asarray(ImageChops.subtract(a, inset).filter(ImageFilter.GaussianBlur(1))) / 255
    wash(part, (29, 20, 54), .19 * np.clip(1 - 2*x + .45*y, 0, 1))
    wash(part, (255, 189, 98), .32 * x**4 * (1-y))
    wash(part, (255, 221, 137), rim * (.15 + .65*x) * (1-.65*y))
    part.putalpha(a)
    scene.alpha_composite(part, box[:2])


def morning(ep, at):
    fr = ep.flat_bg().copy()
    y, x = np.mgrid[:ep.H, :ep.W].astype('f')
    # Soft plaster and a narrow baseboard. Keep the original doorway silhouette.
    wash(fr, (39, 23, 60), .28*((x-900)**2/1200000 + (y-900)**2/2200000))
    rng = Random(5)
    def boards(d):
        d.rectangle((700,1158,779,1179), (68,41,50,90))
        d.line((700,1158,779,1158), (255,228,168,130), 3)
        for h in (1215,1270,1340,1430,1545,1690,1870):
            edge = 702 if h < 1420 else 0
            d.line((edge,h,1080,h), (48,24,47,66), 3)
            d.line((edge,h+3,1080,h+3), (253,201,124,42), 2)
            for _ in range(12):
                u, v = rng.randrange(edge,1080), h+rng.randrange(7,36)
                d.rounded_rectangle((u,v,u+rng.randrange(18,145),v+2), 1, (255,204,148,22))
        d.rounded_rectangle((62,1121,697,1258), 38, outline=(255,227,171,56), width=4)
        d.line((75,1261,681,1261), (50,30,52,98), 5)
        d.rounded_rectangle((70,760,329,1079), 10, outline=(255,222,159,95), width=3)
    paint(fr, boards)
    paint(fr, lambda d: d.ellipse((27,1395,720,1465), (32,15,36,119)), 17)
    paint(fr, lambda d: d.polygon([(780,1180),(1080,1180),(830,1920),(20,1920)], (255,189,97,68)), 10)
    for cx, cy, r in ep.CLOCKS:
        def circle(radius, dx=0, dy=0):
            return (cx+dx-radius,cy+dy-radius,cx+dx+radius,cy+dy+radius)
        paint(fr, lambda d: d.ellipse(circle(r+10,-11,16), (48,25,53,95)), 9)
        ep.clock(fr,cx,cy,r,7*60+47,sec=at%60)
        def glass(d):
            d.arc(circle(r+6), 235, 373, (255,218,135,189), 4)
            d.arc(circle(r-6), 145, 295, (74,39,29,43), 7)
            d.arc(circle(r-18), 295, 340, (255,255,255,216), 6)
            d.ellipse(circle(3), (255,203,115,255))
        paint(fr, glass)
    ep.mom_shadow(fr)
    wash(fr,(255,211,119), .41*np.exp(-((x-927)**2/80000+(y-875)**2/160000)))
    def dust(d):
        for _ in range(66):
            u,v = rng.randrange(550,1080),rng.randrange(420,1370)
            r = rng.choice((1,2,3))
            d.ellipse((u-r,v-r,u+r,v+r),(255,241,190,rng.randrange(48,170)))
    paint(fr,dust,1)
    grain = np.random.default_rng(7).normal(0,1.4,x.shape)
    rgb = np.array(fr)
    rgb[:,:,:3] = np.clip(rgb[:,:,:3]+grain[:,:,None],0,255)
    fr = Image.fromarray(rgb)
    paint(fr, lambda d: d.ellipse((270,1832,597,1885), (29,15,43,144)), 12)
    for cx in (437,521):
        paint(fr,lambda d: d.ellipse((cx-52,1846,cx+52,1874),(29,15,43,170)),5)
    actor = Image.new('RGBA',fr.size)
    ep.put(actor,'y',480,1000,'neutral',at,look=.5)
    lit_sprite(fr,actor,8)
    cat = Image.new('RGBA',fr.size)
    ep.paste(cat,ep.layer(240,240,lambda c:(c.at(120,230,.8),ep.kahraman(c))),620,1150)
    paint(fr,lambda d:d.ellipse((566,1243,670,1271),(28,13,45,140)),6)
    lit_sprite(fr,cat,4)
    ep.K.captions(fr,at,y=1540)
    ep.paste(fr,ep.handle_img(),140,70,.45)
    return fr


def comparison(panels, filename):
    """Headers sit outside the source frames. Each panel is (image, title)."""
    target = Path(__file__).resolve().parents[2] / 'deliver'
    target.mkdir(exist_ok=True)
    font = ImageFont.truetype(str(Path(__file__).resolve().parents[1]/'assets/fonts/Cairo-Black.ttf'), 62)
    board = Image.new('RGB',(sum(im.width for im,_ in panels)+20,2050),'#101125')
    x = 0
    for i,(im,label) in enumerate(panels):
        assert im.height == 1920
        board.paste(im,(x,130))
        ImageDraw.Draw(board).text((x+im.width//2,62),label,font=font,anchor='mm',
                                   fill='#ffd666' if i else '#fff6dc', direction='rtl')
        x += im.width+20
    board.save(target/filename,quality=95,subsampling=0,optimize=True)


if __name__ == '__main__':
    import ep5
    at = 412 / ep5.FPS
    assert ep5.T['L03'] < at < ep5.T['E03']
    comparison([(ep5.frame_at(at),'الأصل'),(morning(ep5,at),'بعد التحسين')], 'hara-ep05.jpg')
