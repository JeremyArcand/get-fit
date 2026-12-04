"""Décors de combat du Volcan : forge, coulée de lave, pluie de cendres, temple de bronze."""
import sys, json, math, random
import combat_decors as K
from combat_decors import c, couche, contour, ombre_portee, halo, bruit, fissure, ambiance, W, H
from PIL import Image, ImageDraw
OUT, VEG = sys.argv[1], sys.argv[2]
ROC = (c('#6e6472'), c('#544c5a'), c('#3c3644'), c('#2a2430'), c('#1a161e'))
BRZ = (c('#ffd9a0'), c('#e0a050'), c('#b87a2e'), c('#8a5420'), c('#5a3414'))
LAV = (c('#fff2a8'), c('#ffc040'), c('#ff7a20'), c('#d84a18'), c('#8a2010'))
def poser(bg, nom, x, y, assomb=0):
    im = Image.open(f'{VEG}/{nom}.png').convert('RGBA'); a = im.split()[3]
    if assomb: im = Image.blend(im, Image.new('RGBA', im.size, (60, 30, 30, 255)), assomb); im.putalpha(a)
    bg.alpha_composite(im, (int(x - im.width / 2), int(y - im.height + 4)))
def ciel(bg, R, cendre=False):
    d = ImageDraw.Draw(bg)
    for y in range(150):
        t = y / 150; d.line([(0, y), (W, y)], fill=(int(70 + 120 * t), int(46 + 50 * t), int(60 + 20 * t), 255))
    # volcans lointains
    for (base, pics, col) in ((118, ((40, 58), (150, 66)), (88, 64, 72)), (128, ((-10, 84), (90, 72), (200, 86)), (64, 48, 56))):
        pts = [(0, 150)]
        for (x, h) in pics: pts += [(x - 40, base), (x - 6, h), (x + 6, h), (x + 40, base)]
        pts += [(W, 150)]; d.polygon(pts, fill=col + (255,))
        for (x, h) in pics: d.ellipse([x - 5, h - 2, x + 5, h + 2], fill=LAV[2]); d.line([(x, h), (x - 3, h + 14)], fill=LAV[3])
    fu = Image.new('RGBA', (W, H)); fd = ImageDraw.Draw(fu)
    for (x, y, r) in ((40, 40, 18), (60, 28, 22), (150, 50, 20), (170, 36, 24), (100, 20, 26)): fd.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(60, 50, 56, 160))
    bg.alpha_composite(fu)
    lu = Image.new('RGBA', (W, H)); ld = ImageDraw.Draw(lu)
    for y in range(90, 150): ld.line([(0, y), (W, y)], fill=(255, 110, 40, int(70 * (y - 90) / 60)))
    bg.alpha_composite(lu)
def sol(bg, R):
    d = ImageDraw.Draw(bg); d.rectangle([0, 128, W, 170], fill=c('#4e4446'))
    for y in range(128, 170):
        for x in range(W):
            r = R.random()
            if r < .05: d.point((x, y), fill=c('#3a3234'))
            elif r < .075: d.point((x, y), fill=c('#6e6264'))
            elif r < .082: d.point((x, y), fill=LAV[2])
def lisiere(bg, R, xs=(0, W)):
    for i in range(14):
        x = xs[0] - 6 + i * 15
        if x > xs[1] + 6: break
        poser(bg, R.choice(('volcan_v_mort_10', 'volcan_v_mort_11', 'volcan_v_obsidienne_10', 'volcan_v_mort_9')), x + R.randint(-3, 3), 130 + R.randint(-3, 3), .35)
    for i in range(8):
        x = xs[0] - 10 + i * 26
        if x > xs[1] + 6: break
        poser(bg, R.choice(('volcan_v_obsidienne_11', 'volcan_v_mort_11', 'volcan_v_fumerolle_10', 'volcan_v_rocher_10')), x + R.randint(-4, 4), 146 + R.randint(-2, 3))
def pave_basalte(bg, R):
    d = ImageDraw.Draw(bg); d.rectangle([0, 166, W, H], fill=c('#2a1e1c')); y = 168; h = 3.4
    PAL = [c('#786058'), c('#8a6e64'), c('#6c5650'), c('#7e6a62'), c('#84685c'), c('#705a54')]; HI, SH = c('#a88a7c'), c('#4e3c38')
    while y < H:
        hh = max(3, int(round(h))); x = -R.random() * hh * 2
        while x < W:
            ww = hh * R.uniform(1.3, 2.3); x0, x1 = int(x) + 1, int(x + ww) - 1; j = R.randint(-1, 1) if hh > 5 else 0; y0, y1 = y + 1 + j, y + hh - 1 + j
            col = R.choice(PAL); rad = max(1, hh // 3); d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=col)
            d.line([(x0 + rad, y0), (x1 - rad, y0)], fill=HI); d.line([(x0 + rad, y1), (x1 - rad, y1)], fill=SH); d.line([(x1, y0 + rad), (x1, y1 - rad)], fill=SH)
            if hh > 6 and R.random() < .2: fissure(d, R, R.randint(x0 + 2, max(x0 + 2, x1 - 2)), y0 + 1, hh - 3, LAV[3])
            x += ww + 1
        y += hh + 1; h *= 1.13
    for _ in range(70):                                                     # braises dans les joints
        x, yy = R.randint(0, W), R.randint(170, H - 2); d.point((x, yy), fill=R.choice((LAV[1], LAV[2], LAV[3])))
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for (cx, cy, rx) in ((52, 233, 30), (144, 233, 34)): sd.ellipse([cx - rx, cy - 5, cx + rx, cy + 5], fill=(20, 10, 10, 100))
    bg.alpha_composite(sh)
def massif(L, R, pts):
    tmp = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(tmp); d.polygon(pts, fill=ROC[2]); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for k in range(12): y = min(ys) + 5 + k * 6; d.line([(min(xs), y + 3), (max(xs), y - 2)], fill=ROC[3] if k % 2 else ROC[1])
    bruit(d, R, (int(min(xs)) + 2, int(min(ys)) + 2, int(max(xs)) - 2, int(max(ys)) - 2), [ROC[3], ROC[1], ROC[4]], 260)
    for _ in range(6): fissure(d, R, R.randint(int(min(xs)) + 4, int(max(xs)) - 4), R.randint(int(min(ys)) + 4, int(max(ys)) - 10), R.randint(4, 12), LAV[2])
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255); L.paste(tmp, (0, 0), m)
def brasero(d, x, fl, y=146):
    d.rectangle([x - 1, y, x, 168], fill=BRZ[3]); d.rectangle([x - 3, y - 3, x + 2, y], fill=BRZ[2]); fl.append((x * 2 - 1, (y - 4) * 2))
def decor(kind, seed):
    R = random.Random(seed); bg = Image.new('RGBA', (W, H)); fl = []; ciel(bg, R); sol(bg, R)
    if kind == 'forge':
        lisiere(bg, R, xs=(0, 60)); L, d = couche()
        massif(L, R, [(60, 168), (72, 112), (96, 88), (130, 80), (166, 88), (195, 104), (195, 168)])
        d.ellipse([104, 110, 160, 176], fill=c('#3a1810')); d.ellipse([110, 116, 154, 176], fill=c('#6a2410')); d.ellipse([118, 124, 146, 176], fill=LAV[3]); d.ellipse([124, 132, 140, 176], fill=LAV[1])
        d.rectangle([78, 150, 100, 156], fill=ROC[1]); d.rectangle([84, 156, 94, 166], fill=ROC[2]); d.polygon([(72, 150), (78, 150), (78, 153)], fill=ROC[1]); d.line([(78, 150), (100, 150)], fill=ROC[0])   # enclume
        d.line([(92, 140), (100, 148)], fill=BRZ[3], width=2); d.rectangle([88, 136, 94, 141], fill=ROC[1])                                              # marteau
        for x in (170, 182): d.rectangle([x, 120, x + 3, 168], fill=BRZ[2]); d.line([(x, 120), (x, 168)], fill=BRZ[0])
        contour(L); ombre_portee(bg, L, 5, 2, 70, ymin=150); bg.alpha_composite(L)
        halo(bg, 132, 150, 40, (255, 120, 40), 130); halo(bg, 132, 150, 18, (255, 230, 160), 120)
        d = ImageDraw.Draw(bg); brasero(d, 40, fl); brasero(d, 196 - 6, fl); lum = (255, 170, 110)
    if kind == 'coulee':
        lisiere(bg, R); d = ImageDraw.Draw(bg)
        for y in range(132, 168):                                            # rivière de lave qui traverse à l'arrière
            t = (y - 132) / 36; x0 = 20 + 60 * math.sin(t * 2.2); w = 18 + t * 26
            d.line([(x0, y), (x0 + w, y)], fill=LAV[3]); d.line([(x0 + 2, y), (x0 + w - 2, y)], fill=LAV[2])
            if y % 3 == 0: d.line([(x0 + w * .3, y), (x0 + w * .6, y)], fill=LAV[1])
            if y % 7 == 0: d.point((x0 + w * .5 + R.randint(-4, 4), y), fill=LAV[0])
        L, d = couche()
        for (x, y, r) in ((150, 164, 12), (172, 160, 9), (128, 166, 7)):
            d.ellipse([x - r, y - r * .9, x + r, y + 2], fill=ROC[2]); d.ellipse([x - r + 1, y - r * .9, x + r * .3, y - r * .2], fill=ROC[0]); fissure(d, R, x, y - r // 2, 5, LAV[2])
        contour(L); ombre_portee(bg, L, 4, 1, 60); bg.alpha_composite(L)
        halo(bg, 60, 150, 50, (255, 120, 40), 90); lum = (255, 160, 100)
    if kind == 'cendres':
        lisiere(bg, R); L, d = couche()
        for (x, h) in ((30, 30), (60, 18), (150, 36), (176, 22)):
            d.polygon([(x - 6, 160), (x - 2, 160 - h), (x + 3, 160 - h * .8), (x + 7, 160)], fill=ROC[3]); d.polygon([(x - 6, 160), (x - 2, 160 - h), (x - 1, 160)], fill=ROC[1])
        contour(L); ombre_portee(bg, L, 4, 1, 60); bg.alpha_composite(L)
        pl = Image.new('RGBA', (W, H)); pd = ImageDraw.Draw(pl)
        for _ in range(180): x, y = R.randint(0, W), R.randint(0, H); pd.point((x, y), fill=(180, 170, 170, R.randint(90, 200)) if R.random() < .85 else LAV[1][:3] + (220,))
        bg.alpha_composite(pl); lum = (220, 170, 150)
    if kind == 'temple':
        lisiere(bg, R, xs=(0, 40)); L, d = couche()
        d.rectangle([40, 150, 170, 158], fill=ROC[1]); d.line([(40, 150), (170, 150)], fill=ROC[0])
        for x in (52, 82, 128, 158):                                         # colonnes de basalte cerclées de bronze
            d.rectangle([x - 4, 104, x + 4, 150], fill=ROC[2]); d.rectangle([x - 4, 104, x - 2, 150], fill=ROC[1])
            for yy in (112, 130, 146): d.rectangle([x - 5, yy, x + 5, yy + 2], fill=BRZ[2]); d.line([(x - 5, yy), (x + 5, yy)], fill=BRZ[0])
        d.rectangle([44, 98, 166, 104], fill=ROC[1]); d.line([(44, 98), (166, 98)], fill=ROC[0])
        d.rectangle([98, 118, 112, 150], fill=BRZ[2]); d.rectangle([98, 118, 101, 150], fill=BRZ[1]); d.ellipse([99, 106, 111, 118], fill=BRZ[2]); d.ellipse([101, 109, 105, 113], fill=LAV[1])   # statue de bronze
        contour(L); ombre_portee(bg, L, 5, 2, 70); bg.alpha_composite(L)
        d = ImageDraw.Draw(bg); brasero(d, 66, fl); brasero(d, 144, fl); lum = (255, 190, 130)
    pave_basalte(bg, R)
    for (fx, fy) in fl: halo(bg, fx // 2, fy // 2 + 2, 16, (255, 150, 60), 120); halo(bg, fx // 2, 178, 22, (255, 150, 60), 55)
    ambiance(bg, lum, 20)
    return bg, fl
meta = {}
for kind in ('forge', 'coulee', 'cendres', 'temple'):
    bg, fl = decor(kind, 9); bg.save(f'{OUT}/combat_volcan_{kind}.png'); meta[kind] = {'flammes': fl}
json.dump(meta, open(f'{OUT}/combat_volcan.json', 'w'))
pv = Image.new('RGBA', (W * 4 + 30, H), (255, 255, 255, 255))
for i, kind in enumerate(meta): pv.alpha_composite(Image.open(f'{OUT}/combat_volcan_{kind}.png'), (i * (W + 10), 0))
pv.resize(((W * 4 + 30) * 2, H * 2), Image.NEAREST).save('/tmp/decors_v.png'); print('ok')
