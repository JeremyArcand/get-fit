"""Décors de combat composés et détaillés (pixel ×1, affichés ×2) : forêt, ruines, sanctuaire, grotte.
   Couches : ciel → collines dans la brume → lisière → structures (contour, ombrage, fissures, mousse) → ombres portées → pavé → ambiance."""
import random, sys, json, math
from PIL import Image, ImageDraw, ImageFilter
APP = sys.argv[1] if len(sys.argv) > 1 else ''; OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp'; W, H = 195, 300
def c(h, a=255): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)
O = c('#1b1410')
def couche(): im = Image.new('RGBA', (W, H)); return im, ImageDraw.Draw(im)
def contour(im, col=c('#2a2018')):
    p = im.load(); add = [(x, y) for y in range(H) for x in range(W) if p[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and p[x + a, y + b][3] > 200 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for q in add: p[q] = col
    return im
def ombre_portee(bg, lay, dx=4, dy=2, a=70, ymin=0):
    m = lay.split()[3].point(lambda v: a if v > 0 else 0); sh = Image.new('RGBA', (W, H), (20, 30, 18, 255)); sh.putalpha(m)
    s2 = Image.new('RGBA', (W, H)); s2.alpha_composite(sh, (dx, dy)); s2 = s2.crop((0, 0, W, H)); p = s2.load()
    for y in range(min(ymin, H)):
        for x in range(W): p[x, y] = (0, 0, 0, 0)
    bg.alpha_composite(s2)
def halo(bg, x, y, r, col, a=110):
    h = Image.new('RGBA', (W, H)); p = h.load()
    for yy in range(max(0, y - r), min(H, y + r)):
        for xx in range(max(0, x - r), min(W, x + r)):
            d = math.hypot(xx - x, (yy - y) * 1.2) / r
            if d < 1: p[xx, yy] = col[:3] + (int(a * (1 - d) ** 1.8),)
    bg.alpha_composite(h)
def bruit(d, R, box, cols, n):
    x0, y0, x1, y1 = box
    for _ in range(n): d.point((R.randint(x0, x1), R.randint(y0, y1)), fill=R.choice(cols))
def fissure(d, R, x, y, n, col=c('#6a6050')):
    for _ in range(n):
        d.point((x, y), fill=col); x += R.choice((-1, 0, 1)); y += R.choice((0, 1, 1))
def ciel(bg, R):
    d = ImageDraw.Draw(bg)
    for y in range(150):
        t = y / 150; d.line([(0, y), (W, y)], fill=(int(96 + 110 * t ** 1.4), int(168 + 60 * t), int(232 + 14 * t), 255))
    for (x, y, r) in ((28, 30, 10), (42, 25, 13), (57, 31, 9), (138, 50, 11), (155, 45, 14), (171, 52, 9)):
        d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(255, 255, 255, 235)); d.ellipse([x - r + 2, y, x + r - 2, y + r * .55], fill=(226, 234, 246, 235))
    # collines lointaines dans la brume
    for (base, amp, col, ph) in ((112, 14, (150, 186, 196), 0), (120, 10, (126, 168, 150), 2)):
        pts = [(x, base - amp * (.5 + .5 * math.sin(x / 23 + ph)) - 4 * math.sin(x / 9 + ph)) for x in range(0, W + 1, 3)]
        d.polygon([(0, 150)] + pts + [(W, 150)], fill=col + (255,))
    # rayons de soleil
    ray = Image.new('RGBA', (W, H)); rd = ImageDraw.Draw(ray)
    for k in range(4): x = 10 + k * 26; rd.polygon([(x, 0), (x + 8, 0), (x + 40, 150), (x + 26, 150)], fill=(255, 248, 210, 22))
    bg.alpha_composite(ray)
def arbre(bg, nom, x, y, assomb):
    im = Image.open(f'{APP}/assets/regions/{nom}.png').convert('RGBA'); a = im.split()[3]
    if assomb: im = Image.blend(im, Image.new('RGBA', im.size, (60, 100, 96, 255)), assomb); im.putalpha(a)
    bg.alpha_composite(im, (int(x - im.width / 2), int(y - im.height + 4)))
def lisiere(bg, R, xs=(0, W), dens=1.0):
    for i in range(int(16 * dens)):
        x = xs[0] - 6 + i * 13 / dens
        if x > xs[1] + 6: break
        arbre(bg, R.choice(('v_pin_9', 'v_pin_10', 'v_cypres_10', 'v_olivier_9')), x + R.randint(-3, 3), 126 + R.randint(-3, 3), .5)
    for i in range(int(9 * dens)):
        x = xs[0] - 10 + i * 24 / dens
        if x > xs[1] + 6: break
        arbre(bg, R.choice(('v_pin_11', 'v_olivier_11', 'v_cypres_11', 'v_buisson_10', 'v_olivier_10')), x + R.randint(-4, 4), 142 + R.randint(-2, 3), .12)
def sol_herbe(bg, R):
    d = ImageDraw.Draw(bg); d.rectangle([0, 128, W, 170], fill=c('#6c9c44'))
    for y in range(128, 170):
        for x in range(W):
            r = R.random()
            if r < .05: d.point((x, y), fill=c('#5a8a38'))
            elif r < .08: d.point((x, y), fill=c('#86b852'))
    for _ in range(70):                       # touffes
        x, y = R.randint(0, W), R.randint(140, 168); d.line([(x, y), (x - 1, y - 2)], fill=c('#4e7e30')); d.line([(x + 1, y), (x + 2, y - 3)], fill=c('#7aac48'))
def pave(bg, R):
    d = ImageDraw.Draw(bg); d.rectangle([0, 166, W, H], fill=c('#6a4e34')); y = 168; h = 3.4
    PAL = [c('#a48056'), c('#b28e62'), c('#96744c'), c('#9c7a52'), c('#aa8c68'), c('#92785a'), c('#a08868')]; HI, SH = c('#c8a878'), c('#7a5a3a')
    while y < H:
        hh = max(3, int(round(h))); x = -R.random() * hh * 2
        while x < W:
            ww = hh * R.uniform(1.3, 2.3); x0, x1 = int(x) + 1, int(x + ww) - 1; j = R.randint(-1, 1) if hh > 5 else 0; y0, y1 = y + 1 + j, y + hh - 1 + j
            col = R.choice(PAL); rad = max(1, hh // 3); d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=col)
            d.line([(x0 + rad, y0), (x1 - rad, y0)], fill=HI); d.line([(x0 + rad, y1), (x1 - rad, y1)], fill=SH); d.line([(x1, y0 + rad), (x1, y1 - rad)], fill=SH)
            for _ in range(int(ww * hh / 12)):
                px, py = R.randint(x0, max(x0, x1)), R.randint(y0, max(y0, y1))
                if 0 <= px < W and py < H and bg.getpixel((px, py)) == col: d.point((px, py), fill=R.choice((SH, HI, c('#8a6a48'))))
            if hh > 6 and R.random() < .15: fissure(d, R, R.randint(x0 + 2, max(x0 + 2, x1 - 2)), y0 + 1, hh - 3, c('#6a4e34'))
            if R.random() < .16: d.point((x1 + 1, y1), fill=c('#6e963e')); d.point((x1 + 1, y1 - 1), fill=c('#8ab856'))
            x += ww + 1
        y += hh + 1; h *= 1.13
    for x in range(0, W, 2):
        for k in range(R.randint(1, 4)): d.point((x + R.randint(0, 1), 167 + k - R.randint(0, 2)), fill=c('#5a8a38') if k % 2 else c('#7aaa4a'))
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for (cx, cy, rx) in ((52, 233, 30), (144, 233, 34)): sd.ellipse([cx - rx, cy - 5, cx + rx, cy + 5], fill=(30, 20, 12, 90))
    bg.alpha_composite(sh)
def ambiance(bg, teinte=(255, 214, 150), a=26):
    v = Image.new('RGBA', (W, H)); p = v.load()
    for y in range(H):
        for x in range(W):
            dx, dy = (x - W / 2) / (W / 2), (y - 150) / 150
            k = max(0, min(1, (dx * dx * .5 + max(0, dy) * 1.1) - .35))
            p[x, y] = (10, 8, 14, int(110 * k ** 1.5))
    bg.alpha_composite(v); t = Image.new('RGBA', (W, H), teinte + (a,)); bg.alpha_composite(t)
# ---- matériaux
MAR = (c('#f4eee2'), c('#e0d8c6'), c('#c4baa4'), c('#9a907c'))
def colonne(d, R, x, ybas, h, larg=7, cassee=True):
    x0 = x - larg // 2
    d.rectangle([x0 - 1, ybas - 3, x0 + larg, ybas], fill=MAR[2]); d.line([(x0 - 1, ybas - 3), (x0 + larg, ybas - 3)], fill=MAR[0])
    for i in range(larg):
        t = i / (larg - 1); col = MAR[0] if t < .25 else MAR[1] if t < .6 else MAR[2] if t < .85 else MAR[3]
        d.line([(x0 + i, ybas - h), (x0 + i, ybas - 4)], fill=col)
    for i in (1, 3, 5):
        if i < larg - 1: d.line([(x0 + i, ybas - h + 2), (x0 + i, ybas - 5)], fill=MAR[2] if i > 2 else MAR[1])
    if cassee:
        top = [(x0, ybas - h)] + [(x0 + i, ybas - h - R.randint(0, 3)) for i in range(1, larg)] + [(x0 + larg - 1, ybas - h)]
        d.polygon(top + [(x0 + larg - 1, ybas - h + 1), (x0, ybas - h + 1)], fill=MAR[1])
    else: d.rectangle([x0 - 1, ybas - h - 3, x0 + larg, ybas - h], fill=MAR[1]); d.line([(x0 - 1, ybas - h - 3), (x0 + larg, ybas - h - 3)], fill=MAR[0])
    for _ in range(R.randint(1, 3)): fissure(d, R, x0 + R.randint(1, larg - 2), ybas - h + R.randint(2, max(3, h - 8)), R.randint(3, 7), MAR[3])
    for _ in range(R.randint(3, 8)):       # lierre qui monte
        yy = ybas - R.randint(4, max(5, int(h * .7))); xx = x0 + R.choice((0, 1, larg - 2))
        d.point((xx, yy), fill=c('#3e7a2c')); d.point((xx + 1, yy - 1), fill=c('#6aaa40')); d.point((xx, yy + 1), fill=c('#4e8a34'))
def decor(kind, seed):
    R = random.Random(seed); bg = Image.new('RGBA', (W, H)); ciel(bg, R); flammes = []
    sol_herbe(bg, R)
    if kind == 'foret':
        lisiere(bg, R, dens=1.15); L, d = couche()
        d.rounded_rectangle([92, 151, 126, 159], radius=3, fill=c('#7a5232')); d.line([(94, 153), (122, 153)], fill=c('#9a6a40')); d.line([(94, 157), (122, 157)], fill=c('#5a3a22'))
        d.ellipse([121, 151, 129, 159], fill=c('#c89a62')); d.ellipse([123, 153, 127, 157], outline=c('#a07440'))
        for (x, y, col) in ((100, 150, '#d8402e'), (106, 149, '#e0b040'), (112, 150, '#d8402e')):
            d.rectangle([x, y, x, y + 2], fill=c('#f2e8d0')); d.pieslice([x - 2, y - 2, x + 2, y + 2], 180, 360, fill=c(col))
        d.polygon([(150, 160), (154, 152), (163, 150), (168, 160)], fill=c('#8a8478')); d.polygon([(154, 152), (163, 150), (161, 155)], fill=c('#b4ae9e'))
        bruit(d, R, (152, 154, 166, 159), [c('#6e685c'), c('#78a048')], 8)
        contour(L); ombre_portee(bg, L, 4, 1, 60); bg.alpha_composite(L); d = ImageDraw.Draw(bg)
        for x in range(4, W, 9):
            for k in range(3): d.point((x + R.randint(-4, 4), 152 + R.randint(0, 12)), fill=R.choice((c('#ff6a6a'), c('#ffffff'), c('#ffd84a'), c('#b48aff'))))
        lum = (255, 230, 160)
    if kind == 'ruines':
        lisiere(bg, R, dens=.6); L, d = couche()
        d.rectangle([36, 150, 164, 157], fill=MAR[1]); d.line([(36, 150), (164, 150)], fill=MAR[0]); d.rectangle([40, 157, 160, 162], fill=MAR[2]); d.line([(40, 162), (160, 162)], fill=MAR[3])
        for x in range(40, 164, 11): d.line([(x, 151), (x, 157)], fill=MAR[2])
        for _ in range(5): fissure(d, R, R.randint(40, 160), 151, R.randint(3, 8), MAR[3])
        for i, (x, h) in enumerate(((48, 42), (70, 28), (92, 46), (114, 16), (136, 36), (155, 24))): colonne(d, R, x, 150, h, 8, cassee=i != 2)
        d.rectangle([42, 98, 98, 105], fill=MAR[1]); d.line([(42, 98), (98, 98)], fill=MAR[0]); d.rectangle([42, 104, 98, 105], fill=MAR[2])
        for k in range(9): d.rectangle([45 + k * 6, 100, 46 + k * 6, 103], fill=MAR[2])
        d.polygon([(98, 98), (104, 100), (101, 103), (98, 105)], fill=MAR[2]); fissure(d, R, 70, 99, 6, MAR[3])
        d.ellipse([166, 153, 180, 165], fill=MAR[1]); d.ellipse([169, 156, 177, 162], fill=MAR[2]); d.rectangle([173, 153, 191, 165], fill=MAR[1]); d.line([(173, 153), (191, 153)], fill=MAR[0]); d.line([(173, 165), (191, 165)], fill=MAR[3])
        for x in range(176, 191, 3): d.line([(x, 155), (x, 163)], fill=MAR[2])
        d.polygon([(14, 162), (20, 152), (30, 154), (34, 162)], fill=MAR[2]); d.polygon([(20, 152), (30, 154), (26, 158)], fill=MAR[1])
        for _ in range(60):
            x, y = R.randint(38, 162), R.randint(147, 152); d.point((x, y), fill=c('#4e8a34') if R.random() < .5 else c('#7ab84a'))
        contour(L); ombre_portee(bg, L, 5, 2, 75); bg.alpha_composite(L); lum = (255, 220, 170)
    if kind == 'sanctuaire':
        lisiere(bg, R); L, d = couche(); PIER = (c('#d0c8b6'), c('#b4ac98'), c('#968e7c'), c('#766e5e'))
        d.rectangle([0, 152, W, 165], fill=PIER[1]); d.line([(0, 152), (W, 152)], fill=PIER[0])
        for row, y in enumerate((153, 158)):
            off = (row % 2) * 5
            for x in range(-off, W, 10):
                col = R.choice(PIER[:3]); d.rectangle([x + 1, y + 1, x + 9, y + 4], fill=col); d.line([(x + 1, y + 1), (x + 9, y + 1)], fill=PIER[0]); d.line([(x + 9, y + 1), (x + 9, y + 4)], fill=PIER[3])
                if R.random() < .25: fissure(d, R, x + R.randint(2, 7), y + 1, 3, PIER[3])
                if R.random() < .2: d.point((x + R.randint(1, 8), y + 4), fill=c('#5a8a38'))
        for x in (14, 60, 136, 182):
            d.rectangle([x - 4, 140, x + 4, 165], fill=PIER[1]); d.rectangle([x - 4, 140, x - 3, 165], fill=PIER[0]); d.rectangle([x + 2, 140, x + 4, 165], fill=PIER[2])
            d.rectangle([x - 5, 137, x + 5, 140], fill=PIER[0]); d.line([(x - 5, 140), (x + 5, 140)], fill=PIER[3])
            d.pieslice([x - 5, 130, x + 5, 140], 0, 180, fill=c('#5a4a3c')); d.line([(x - 5, 135), (x + 5, 135)], fill=c('#8a7a62'))
            fissure(d, R, x - 1, 145, 6, PIER[3]); flammes.append((x * 2, 130 * 2))
        d.rectangle([88, 134, 108, 165], fill=PIER[1]); d.rectangle([88, 134, 90, 165], fill=PIER[0]); d.rectangle([105, 134, 108, 165], fill=PIER[2]); d.rectangle([86, 131, 110, 134], fill=PIER[0])
        d.polygon([(92, 131), (94, 104), (102, 104), (104, 131)], fill=MAR[1]); d.polygon([(99, 104), (102, 104), (104, 131), (100, 131)], fill=MAR[2])
        d.line([(96, 108), (95, 130)], fill=MAR[2]); d.line([(99, 108), (99, 130)], fill=MAR[2])
        d.ellipse([94, 95, 102, 104], fill=MAR[0]); d.ellipse([98, 97, 102, 103], fill=MAR[2]); d.polygon([(93, 99), (98, 89), (103, 99)], fill=c('#e0b040')); d.polygon([(98, 89), (103, 99), (99, 98)], fill=c('#b48420'))
        d.line([(106, 90), (106, 131)], fill=c('#b48420')); d.polygon([(105, 91), (107, 91), (106, 84)], fill=c('#ffe066'))
        d.ellipse([86, 110, 95, 121], fill=c('#e0b040')); d.ellipse([88, 112, 93, 119], fill=c('#ffd84a')); d.point((90, 115), fill=c('#b48420'))
        for x in (30, 160):
            d.rectangle([x, 118, x + 1, 152], fill=c('#6a4428')); d.rectangle([x - 1, 117, x + 2, 118], fill=c('#e0b040'))
            d.polygon([(x + 2, 120), (x + 11, 121), (x + 11, 139), (x + 7, 136), (x + 2, 139)], fill=c('#c0392b')); d.polygon([(x + 8, 121), (x + 11, 121), (x + 11, 139), (x + 8, 137)], fill=c('#8e2418'))
            d.ellipse([x + 4, 125, x + 9, 130], fill=c('#e0b040')); d.line([(x + 2, 121), (x + 11, 122)], fill=c('#e05a48'))
        contour(L); ombre_portee(bg, L, 5, 2, 70); bg.alpha_composite(L); lum = (255, 200, 140)
        for (fx, fy) in flammes: halo(bg, fx // 2, fy // 2 + 2, 16, (255, 150, 60), 120)
    if kind == 'grotte':
        lisiere(bg, R, xs=(0, 76)); L, d = couche(); ROC = (c('#b0a896'), c('#948c7a'), c('#7a7262'), c('#5e574a'), c('#48423a'))
        roc = [(66, 168), (74, 124), (86, 100), (104, 86), (128, 78), (152, 80), (176, 90), (195, 98), (195, 168)]
        d.polygon(roc, fill=ROC[2])
        for k in range(9):                                                         # strates
            y = 92 + k * 8; d.line([(70 + k * 1.5, y + 6), (195, y - 3)], fill=ROC[3])
            d.line([(72 + k * 1.5, y + 5), (195, y - 4)], fill=ROC[1] if k % 2 else ROC[2])
        d.polygon([(74, 124), (86, 100), (104, 86), (128, 78), (122, 94), (100, 106), (84, 128)], fill=ROC[1]); d.polygon([(86, 100), (104, 86), (128, 78), (116, 86), (96, 98)], fill=ROC[0])
        d.polygon([(152, 80), (176, 90), (195, 98), (195, 150), (172, 124), (160, 96)], fill=ROC[3])
        bruit(d, R, (76, 90, 194, 166), [ROC[3], ROC[1], ROC[4]], 160)
        for _ in range(9): fissure(d, R, R.randint(80, 190), R.randint(90, 140), R.randint(4, 10), ROC[4])
        d.ellipse([110, 108, 154, 172], fill=c('#3a302a')); d.rectangle([110, 140, 154, 168], fill=c('#3a302a'))
        d.ellipse([114, 112, 150, 172], fill=c('#241c16')); d.ellipse([119, 118, 145, 172], fill=c('#120c08'))
        for x in range(111, 154, 2): d.point((x, 110 + int(abs(x - 132) ** 1.6 / 14)), fill=ROC[0])
        for k in range(8): x = 118 + k * 4; d.line([(x, 116), (x, 120 + (k % 3) * 2)], fill=ROC[3]); d.point((x, 121 + (k % 3) * 2), fill=ROC[1])
        for k in range(14):                                                        # lierre qui pend
            x = 78 + R.randint(0, 110); y0 = R.randint(86, 104); ln = R.randint(5, 16)
            if 112 < x < 152: continue
            for j in range(ln): d.point((x + (j // 4) % 2, y0 + j), fill=c('#3e7a2c') if j % 3 else c('#6aaa40'))
        d.polygon([(56, 168), (62, 156), (74, 153), (80, 168)], fill=ROC[2]); d.polygon([(62, 156), (74, 153), (70, 160)], fill=ROC[0])
        d.polygon([(178, 168), (184, 158), (194, 162), (195, 168)], fill=ROC[2])
        for x in (104, 160):
            d.rectangle([x - 1, 146, x, 168], fill=c('#6a4428')); d.rectangle([x, 146, x, 168], fill=c('#4a2e18')); d.rectangle([x - 2, 143, x + 1, 146], fill=c('#4a4a52')); flammes.append((x * 2 - 1, 142 * 2))
        contour(L); ombre_portee(bg, L, 5, 2, 70, ymin=150); bg.alpha_composite(L); lum = (255, 190, 130)
        for (fx, fy) in flammes: halo(bg, fx // 2, fy // 2 + 2, 18, (255, 140, 50), 130)
        halo(bg, 132, 160, 26, (255, 120, 40), 50)
    pave(bg, R)
    for (fx, fy) in flammes: halo(bg, fx // 2, 178, 22, (255, 150, 60), 55)
    ambiance(bg, lum, 18)
    return bg, flammes
if __name__ == '__main__':
    meta = {}
    for kind in ('foret', 'ruines', 'sanctuaire', 'grotte'):
        bg, fl = decor(kind, 7); bg.save(f'{OUT}/combat_arcadie_{kind}.png'); meta[kind] = {'flammes': fl}
    json.dump(meta, open(f'{OUT}/combat_decors.json', 'w'))
    pv = Image.new('RGBA', (W * 4 + 30, H), (255, 255, 255, 255))
    for i, kind in enumerate(meta): pv.alpha_composite(Image.open(f'{OUT}/combat_arcadie_{kind}.png'), (i * (W + 10), 0))
    pv.crop((0, 40, pv.width, 250)).resize(((W * 4 + 30) * 2, 420), Image.NEAREST).save('/tmp/decors.png'); print('ok')
