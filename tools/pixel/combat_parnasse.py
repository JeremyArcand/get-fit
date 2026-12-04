"""Décors de combat du Parnasse : cristaux, falaise, source, col enneigé (même pipeline que combat_decors)."""
import sys, json, math, random
sys.argv = sys.argv[:1] + sys.argv[1:]
import combat_decors as K
from combat_decors import c, couche, contour, ombre_portee, halo, bruit, fissure, ambiance, W, H, MAR
from PIL import Image, ImageDraw
APP, OUT, VEG = sys.argv[1], sys.argv[2], sys.argv[3]   # VEG : dossier des sprites parnasse_v_*
def spr(nom, x, y, assomb=0, teinte=(70, 90, 110)):
    im = Image.open(f'{VEG}/{nom}.png').convert('RGBA'); a = im.split()[3]
    if assomb: im = Image.blend(im, Image.new('RGBA', im.size, teinte + (255,)), assomb); im.putalpha(a)
    return im, (int(x - im.width / 2), int(y - im.height + 4))
def poser(bg, *a, **k): im, p = spr(*a, **k); bg.alpha_composite(im, p)
def ciel(bg, R, neige=False):
    d = ImageDraw.Draw(bg)
    for y in range(150):
        t = y / 150; d.line([(0, y), (W, y)], fill=(int(120 + 90 * t ** 1.3), int(160 + 70 * t), int(214 + 30 * t), 255))
    for (x, y, r) in ((34, 28, 11), (48, 24, 13), (62, 30, 9), (146, 44, 12), (162, 40, 14)):
        d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(248, 250, 255, 235)); d.ellipse([x - r + 2, y, x + r - 2, y + r * .55], fill=(222, 230, 244, 235))
    # sommets lointains enneigés, puis plus proches
    for (base, pics, col, neigec) in ((118, ((20, 62), (70, 48), (118, 66), (170, 52)), (158, 176, 200), (236, 242, 250)),
                                       (126, ((-10, 88), (44, 80), (96, 94), (150, 78), (204, 90)), (122, 140, 162), (214, 224, 238))):
        pts = [(0, 150)]
        for (x, h) in pics: pts += [(x - 30, base), (x, h), (x + 30, base)]
        pts += [(W, 150)]; d.polygon(pts, fill=col + (255,))
        for (x, h) in pics:
            d.polygon([(x - 9, h + 14), (x, h), (x + 9, h + 14), (x + 4, h + 11), (x, h + 15), (x - 4, h + 11)], fill=neigec + (255,))
    brume = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(brume)
    for y in range(100, 150): bd.line([(0, y), (W, y)], fill=(230, 238, 246, int(90 * (y - 100) / 50)))
    bg.alpha_composite(brume)
def sol(bg, R, neige=False):
    d = ImageDraw.Draw(bg); d.rectangle([0, 128, W, 170], fill=c('#7c9670'))
    for y in range(128, 170):
        for x in range(W):
            r = R.random()
            if r < .05: d.point((x, y), fill=c('#647e5c'))
            elif r < .08: d.point((x, y), fill=c('#a2b890'))
    for _ in range(60):
        x, y = R.randint(0, W), R.randint(140, 168); d.line([(x, y), (x - 1, y - 2)], fill=c('#566e50')); d.line([(x + 1, y), (x + 2, y - 3)], fill=c('#8ea47e'))
    if neige:
        for _ in range(16):
            x, y, rx = R.randint(-10, W), R.randint(134, 166), R.randint(8, 22)
            d.ellipse([x - rx, y - 3, x + rx, y + 3], fill=c('#e8eef6')); d.line([(x - rx + 3, y + 3), (x + rx - 3, y + 3)], fill=c('#c4d0e0'))
def lisiere(bg0, R, xs=(0, W), dens=1.0, neige=False):
    bg = Image.new('RGBA', (W, H))
    for i in range(int(16 * dens)):
        x = xs[0] - 6 + i * 13 / dens
        if x > xs[1] + 6: break
        poser(bg, R.choice(('parnasse_v_pin_9', 'parnasse_v_pin_10', 'parnasse_v_stalag_10', 'parnasse_v_pin_11')), x + R.randint(-3, 3), 126 + R.randint(-3, 3), .45)
    for i in range(int(9 * dens)):
        x = xs[0] - 10 + i * 24 / dens
        if x > xs[1] + 6: break
        poser(bg, R.choice(('parnasse_v_pin_11', 'parnasse_v_rocher_10', 'parnasse_v_pin_10', 'parnasse_v_buisson_10', 'parnasse_v_stalag_9')), x + R.randint(-4, 4), 142 + R.randint(-2, 3), .1)
    if neige:
        p = bg.load(); q = bg.copy().load()
        for y in range(1, H):
            for x in range(W):
                if q[x, y][3] and not q[x, y - 1][3]:
                    p[x, y] = (238, 244, 252, 255)
                    if y + 1 < H and q[x, y + 1][3] and R.random() < .6: p[x, y + 1] = (210, 222, 238, 255)
    bg0.alpha_composite(bg)

def pave_gris(bg, R):
    d = ImageDraw.Draw(bg); d.rectangle([0, 166, W, H], fill=c('#4e5058')); y = 168; h = 3.4
    PAL = [c('#9a9ca4'), c('#a8aab0'), c('#8c8e98'), c('#9496a0'), c('#a2a29e'), c('#888a90'), c('#9a9890')]; HI, SH = c('#c4c6cc'), c('#6a6c76')
    while y < H:
        hh = max(3, int(round(h))); x = -R.random() * hh * 2
        while x < W:
            ww = hh * R.uniform(1.3, 2.3); x0, x1 = int(x) + 1, int(x + ww) - 1; j = R.randint(-1, 1) if hh > 5 else 0; y0, y1 = y + 1 + j, y + hh - 1 + j
            col = R.choice(PAL); rad = max(1, hh // 3); d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=col)
            d.line([(x0 + rad, y0), (x1 - rad, y0)], fill=HI); d.line([(x0 + rad, y1), (x1 - rad, y1)], fill=SH); d.line([(x1, y0 + rad), (x1, y1 - rad)], fill=SH)
            for _ in range(int(ww * hh / 12)):
                px, py = R.randint(x0, max(x0, x1)), R.randint(y0, max(y0, y1))
                if 0 <= px < W and py < H and bg.getpixel((px, py)) == col: d.point((px, py), fill=R.choice((SH, HI, c('#7a7c84'))))
            if hh > 6 and R.random() < .15: fissure(d, R, R.randint(x0 + 2, max(x0 + 2, x1 - 2)), y0 + 1, hh - 3, c('#4e5058'))
            if R.random() < .18: d.point((x1 + 1, y1), fill=c('#6e8a5e')); d.point((x1 + 1, y1 - 1), fill=c('#8ea47e'))
            x += ww + 1
        y += hh + 1; h *= 1.13
    for x in range(0, W, 2):
        for k in range(R.randint(1, 4)): d.point((x + R.randint(0, 1), 167 + k - R.randint(0, 2)), fill=c('#647e5c') if k % 2 else c('#8ea47e'))
    sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
    for (cx, cy, rx) in ((52, 233, 30), (144, 233, 34)): sd.ellipse([cx - rx, cy - 5, cx + rx, cy + 5], fill=(20, 20, 30, 90))
    bg.alpha_composite(sh)
ROC = (c('#c4c4ca'), c('#a4a4ae'), c('#868694'), c('#6a6a7a'), c('#50505e'))
CRI = (c('#e0f8ff'), c('#88d0f4'), c('#4c9ce0'), c('#2c64b4'))
def cristal(d, x, y, h, w, pen=0):
    tx = x + pen * h
    d.polygon([(x - w, y), (tx - w * .4, y - h + 3), (tx, y - h), (tx + w * .4, y - h + 3), (x + w, y)], fill=CRI[2])
    d.polygon([(x - w, y), (tx - w * .4, y - h + 3), (tx, y - h), (x, y)], fill=CRI[1]); d.line([(x - w * .5, y - 2), (tx - w * .2, y - h + 3)], fill=CRI[0])
def massif(d0, R, pts, strates=True):
    tmp = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(tmp)
    d.polygon(pts, fill=ROC[2]); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if strates:
        for k in range(10):
            y = min(ys) + 6 + k * 7; d.line([(min(xs) + 4, y + 4), (max(xs) - 2, y - 3)], fill=ROC[3] if k % 2 else ROC[1])
    bruit(d, R, (min(xs) + 3, min(ys) + 3, max(xs) - 3, max(ys) - 2), [ROC[3], ROC[1], ROC[4]], int((max(xs) - min(xs)) * (max(ys) - min(ys)) / 30))
    for _ in range(6): fissure(d, R, R.randint(int(min(xs)) + 4, int(max(xs)) - 4), R.randint(int(min(ys)) + 4, int(max(ys)) - 10), R.randint(4, 10), ROC[4])
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    d0.paste(tmp, (0, 0), m)
def mousse(d, R, box, n):
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = R.randint(x0, x1), R.randint(y0, y1); d.point((x, y), fill=c('#5a7e4e')); d.point((x + 1, y), fill=c('#86a874'))
def brasero(d, x, flammes, y=146):
    d.rectangle([x - 1, y, x, 168], fill=c('#5a5a64')); d.rectangle([x, y, x, 168], fill=c('#3a3a44')); d.rectangle([x - 3, y - 3, x + 2, y], fill=c('#4a4a52')); flammes.append((x * 2 - 1, (y - 4) * 2))
def decor(kind, seed):
    R = random.Random(seed); bg = Image.new('RGBA', (W, H)); fl = []; neige = kind == 'neige'
    ciel(bg, R); sol(bg, R, neige)
    if kind == 'cristaux':
        lisiere(bg, R, xs=(0, 60)); L, d = couche()
        massif(L, R, [(50, 168), (60, 118), (80, 94), (108, 80), (136, 74), (166, 82), (195, 94), (195, 168)])
        d.polygon([(60, 118), (80, 94), (108, 80), (136, 74), (126, 90), (100, 100), (76, 124)], fill=ROC[1]); d.polygon([(80, 94), (108, 80), (136, 74), (118, 84), (94, 96)], fill=ROC[0])
        d.ellipse([100, 104, 160, 176], fill=c('#2a2a3a')); d.ellipse([105, 108, 155, 176], fill=c('#1a1a2a')); d.ellipse([111, 114, 149, 176], fill=c('#0e0e1a'))
        for k in range(10): x = 106 + k * 5; d.line([(x, 108), (x, 112 + (k % 3) * 3)], fill=ROC[3]); d.point((x, 113 + (k % 3) * 3), fill=ROC[1])
        for (x, h, w, p) in ((118, 16, 3, -.2), (126, 24, 4, 0), (134, 19, 3.4, .15), (142, 12, 2.6, .3), (113, 9, 2.2, -.35)): cristal(d, x, 168, h, w, p)
        for (x, y, h, w, p) in ((72, 168, 18, 4, -.2), (80, 168, 12, 3, .2), (176, 168, 20, 4, .1), (186, 168, 13, 3, -.25), (92, 132, 9, 2.4, .2), (170, 116, 10, 2.6, -.2)): cristal(d, x, y, h, w, p)
        mousse(d, R, (64, 84, 194, 110), 60)
        contour(L); ombre_portee(bg, L, 5, 2, 70, ymin=150); bg.alpha_composite(L)
        for (x, y, r) in ((130, 150, 34), (76, 160, 18), (180, 158, 18)): halo(bg, x, y, r, (120, 210, 255), 110)
        lum = (190, 220, 255)
    if kind == 'falaise':
        lisiere(bg, R, xs=(90, W), dens=1.1); L, d = couche()
        massif(L, R, [(0, 168), (0, 40), (18, 34), (40, 42), (58, 58), (70, 84), (78, 120), (84, 168)])
        d.polygon([(0, 40), (18, 34), (40, 42), (58, 58), (46, 60), (26, 50), (0, 52)], fill=ROC[0]); d.polygon([(58, 58), (70, 84), (78, 120), (84, 168), (70, 168), (66, 110), (56, 74)], fill=ROC[3])
        mousse(d, R, (2, 44, 60, 64), 70)
        contour(L); ombre_portee(bg, L, 5, 2, 70, ymin=150); bg.alpha_composite(L)
        for (n, x, y) in (('parnasse_v_pin_11', 12, 44), ('parnasse_v_pin_10', 34, 46), ('parnasse_v_pin_9', 52, 58)): poser(bg, n, x, y, .05)
        L, d = couche()
        for (x, y, r) in ((150, 162, 12), (168, 166, 8), (100, 164, 7)):
            d.ellipse([x - r, y - r * .9, x + r, y + 2], fill=ROC[2]); d.ellipse([x - r + 1, y - r * .9, x + r * .3, y - r * .2], fill=ROC[0]); mousse(d, R, (x - r + 2, int(y - r * .9), x, int(y - r * .5)), 6)
        contour(L); ombre_portee(bg, L, 4, 1, 60); bg.alpha_composite(L)
        brasero(ImageDraw.Draw(bg), 120, fl); lum = (255, 230, 190)
    if kind == 'source':
        lisiere(bg, R, dens=.8); L, d = couche()
        massif(L, R, [(96, 168), (102, 120), (120, 98), (146, 90), (172, 96), (192, 112), (195, 168)])
        d.polygon([(102, 120), (120, 98), (146, 90), (138, 104), (116, 116)], fill=ROC[0])
        mousse(d, R, (104, 96, 190, 130), 80)
        contour(L); ombre_portee(bg, L, 5, 2, 70, ymin=150); bg.alpha_composite(L); d = ImageDraw.Draw(bg)
        for k in range(46):                                                         # cascade
            y = 104 + k; w = 5 + k * .12
            d.line([(140 - w, y), (140 + w, y)], fill=c('#58a4d8')); d.point((140 - w + (k * 3) % int(2 * w), y), fill=c('#d8f0ff')); d.point((140 + (k * 5) % 4 - 2, y), fill=c('#b8e2fa'))
        d.ellipse([92, 148, 192, 170], fill=c('#7a7a88')); d.ellipse([95, 150, 189, 168], fill=c('#3e86c4')); d.ellipse([100, 152, 184, 166], fill=c('#58a4d8'))
        for (x, y, L2) in ((120, 158, 10), (150, 162, 8), (164, 156, 6)): d.line([(x - L2, y), (x + L2, y)], fill=c('#c8ecff'))
        for k in range(10): d.point((134 + R.randint(0, 12), 150 + R.randint(0, 4)), fill=c('#ffffff'))
        for x in (98, 186):
            for j in range(6): d.line([(x, 152), (x + (j - 3) * 2, 140 + abs(j - 3) * 2)], fill=c('#5a8a4a') if j % 2 else c('#86b070'))
        L, d = couche(); x = 40
        d.rectangle([x - 6, 122, x + 6, 160], fill=MAR[1]); d.rectangle([x - 6, 122, x - 4, 160], fill=MAR[0]); d.rectangle([x + 4, 122, x + 6, 160], fill=MAR[2]); d.rectangle([x - 8, 118, x + 8, 122], fill=MAR[0])
        d.polygon([(x - 8, 118), (x, 110), (x + 8, 118)], fill=MAR[1]); fissure(d, R, x - 1, 126, 8, MAR[3]); mousse(d, R, (x - 6, 140, x + 6, 160), 12)
        d.ellipse([x - 3, 128, x + 3, 134], fill=c('#e0b040')); d.point((x, 131), fill=c('#9a7020'))
        contour(L); ombre_portee(bg, L, 4, 1, 60); bg.alpha_composite(L); lum = (220, 240, 255)
        halo(bg, 140, 150, 40, (170, 220, 255), 50)
    if kind == 'neige':
        lisiere(bg, R, dens=1.1, neige=True); L, d = couche()
        for i, (x, h) in enumerate(((34, 34), (58, 22), (138, 40), (162, 18))): K.colonne(d, R, x, 156, h, 8, cassee=True)
        d.rectangle([24, 156, 174, 162], fill=MAR[2]); d.line([(24, 156), (174, 156)], fill=MAR[1])
        for (x, h) in ((34, 34), (58, 22), (138, 40), (162, 18)):
            d.ellipse([x - 5, 156 - h - 2, x + 5, 156 - h + 2], fill=c('#eef4fb'))
        d.rectangle([20, 156, 176, 158], fill=c('#eef4fb'))
        contour(L); ombre_portee(bg, L, 5, 2, 70); bg.alpha_composite(L); d = ImageDraw.Draw(bg)
        brasero(d, 86, fl); brasero(d, 112, fl); lum = (200, 220, 255)
        for (fx, fy) in fl: halo(bg, fx // 2, fy // 2 + 2, 16, (255, 150, 60), 120)
        flocons = Image.new('RGBA', (W, H)); fd = ImageDraw.Draw(flocons)
        for _ in range(120): x, y = R.randint(0, W), R.randint(0, 165); fd.point((x, y), fill=(255, 255, 255, R.randint(120, 230)))
        bg.alpha_composite(flocons)
    pave_gris(bg, R)
    if neige:
        d = ImageDraw.Draw(bg)
        for _ in range(26):
            x, y = R.randint(0, W), R.randint(172, H - 4); rx = int(4 + (y - 170) * .1)
            d.ellipse([x - rx, y - 1, x + rx, y + 2], fill=c('#e8eef6'))
    for (fx, fy) in fl: halo(bg, fx // 2, 178, 22, (255, 150, 60), 55)
    ambiance(bg, lum, 18)
    return bg, fl
meta = {}
for kind in ('cristaux', 'falaise', 'source', 'neige'):
    bg, fl = decor(kind, 5); bg.save(f'{OUT}/combat_parnasse_{kind}.png'); meta[kind] = {'flammes': fl}
json.dump(meta, open(f'{OUT}/combat_parnasse.json', 'w'))
pv = Image.new('RGBA', (W * 4 + 30, H), (255, 255, 255, 255))
for i, kind in enumerate(meta): pv.alpha_composite(Image.open(f'{OUT}/combat_parnasse_{kind}.png'), (i * (W + 10), 0))
pv.crop((0, 0, pv.width, 300)).resize(((W * 4 + 30) * 2, 600), Image.NEAREST).save('/tmp/decors_p.png'); print('ok')
