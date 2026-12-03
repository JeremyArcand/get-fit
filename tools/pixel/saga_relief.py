"""Carte d'aventure vue de dessus AVEC relief : carte des hauteurs + ombrage (lumière en haut à gauche), tons pixel.
`python3 saga2.py [dossier]` → saga_base.png (×2) + saga_nodes.json. Même chemin et mêmes étapes que l'ancienne carte."""
import sys, os, math, random, json
import numpy as np
from PIL import Image, ImageDraw

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/saga2'
os.makedirs(OUT, exist_ok=True)
W, H = 195, 1000
R = random.Random(4); rng = np.random.default_rng(7)
ZONES = [('village', 860, 1000), ('arcadie', 700, 860), ('parnasse', 550, 700), ('volcan', 400, 550), ('crete', 260, 400), ('olympe', 120, 260), ('enfers', 0, 120)]
pathx = lambda y: 97 + 55 * math.sin(y / 58)

# ---------- bruit ----------
def vnoise(scale, seed):
    g = np.random.default_rng(seed).random((H // scale + 3, W // scale + 3))
    ys, xs = np.mgrid[0:H, 0:W] / scale
    x0, y0 = xs.astype(int), ys.astype(int); fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = g[y0, x0], g[y0, x0 + 1], g[y0 + 1, x0], g[y0 + 1, x0 + 1]
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy
def fbm(seed, oct=4, base=40):
    return sum(vnoise(max(2, base >> k), seed + k) * .5 ** k for k in range(oct)) / sum(.5 ** k for k in range(oct))

Y, X = np.mgrid[0:H, 0:W].astype(float)
n1, n2, n3 = fbm(1), fbm(2, 5, 24), fbm(3, 3, 60)
ridge = 1 - np.abs(fbm(4, 4, 30) * 2 - 1)

Yw = Y + 9 * np.sin(X / 17 + 1) + 14 * (n2 - .5)   # frontières ondulées
def band(y0, y1, soft=10):  # poids d'une région, fondu doux aux bords
    return np.clip(np.minimum((Yw - y0 + soft) / (2 * soft), (y1 + soft - Yw) / (2 * soft)), 0, 1)
w = {z: band(a, b) for z, a, b in ZONES}
w['enfers'] = w['enfers'] + (Yw < 5) * 1.0; w['village'] = w['village'] + (Yw > 995) * 1.0
tot = np.maximum(sum(w.values()), 1e-6); w = {k: v / tot for k, v in w.items()}

# ---------- hauteurs par région ----------
Hm = {}
Hm['village'] = 10 + 6 * n2 - 7 * np.exp(-((Y - 932) / 5) ** 2)                       # prairie + vallée de la rivière
Hm['arcadie'] = 14 + 16 * n1 + 4 * n2                                                  # collines boisées
Hm['parnasse'] = 22 + 46 * ridge ** 2 * (.6 + .6 * n3) + 6 * n2                        # montagnes rocheuses
dv = np.hypot(X - 98, (Y - 470) * 1.05)
av = np.arctan2(Y - 470, X - 98)
Hm['volcan'] = 14 + 6 * n2 + 70 * np.clip(1 - dv / 90, 0, 1) ** 1.4 * (1 + .12 * np.sin(av * 9) + .08 * np.sin(av * 17)) + 10 * n1 * np.clip(1 - dv / 90, 0, 1) - 40 * np.clip(1 - dv / 13, 0, 1)   # cône raviné + cratère
di = np.hypot((X - 97) / 78, (Y - 335) / 50)
Hm['crete'] = np.where(di < 1, 18 + 5 * n2 + 6 * np.clip((1 - di) * 4, 0, 1), -6 + 8 * n3 * (1 - np.clip(di - 1, 0, 1)))  # île à falaises dans la mer
Hm['olympe'] = 30 + 80 * ridge ** 1.5 * (.5 + .7 * n3) + 40 * np.exp(-((X - 115) / 30) ** 2 - ((Y - 150) / 30) ** 2) + 6 * n2
Hm['enfers'] = 6 + 10 * n2 + 8 * ridge - 9 * np.exp(-((Y - (78 + 6 * np.sin(X / 20))) / 4) ** 2)   # cavernes + Styx
Hh = sum(w[k] * Hm[k] for k in Hm)
# le chemin aplatit légèrement le terrain
px_ = np.array([pathx(y) for y in range(H)])[:, None]
Hh = Hh - 3 * np.exp(-((X - px_) / 6) ** 2) * (Hh > 4)

# ---------- ombrage ----------
gy, gx = np.gradient(Hh)
L = np.array([-1, -1, 1.6]); L = L / np.linalg.norm(L)
nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
shade = (-gx * nz * L[0] - gy * nz * L[1] + nz * L[2])          # ~[0,1]
shade = (shade - shade.mean()) * 2.2 + .5
dither = (np.indices((H, W)).sum(0) % 2) * .06 - .03
q = np.clip(((shade + dither) * 4).astype(int), 0, 3)          # 4 tons

hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
PAL = {
 'herbe': ['#3f7d2c', '#5a9e3a', '#79bd4b', '#9fd866'], 'foret': ['#24562a', '#2f7334', '#3f8f3c', '#5fae4a'],
 'roche': ['#5a5560', '#77707a', '#988e94', '#b8aeae'], 'neige': ['#a8b8d0', '#cfdbea', '#eaf1f8', '#ffffff'],
 'basalte': ['#2e1718', '#46231f', '#62332a', '#82473a'], 'cendre': ['#4a3b3c', '#5e4b4b', '#76605e', '#8e7672'],
 'sable': ['#c9a466', '#dcbc7e', '#ecd49a', '#f8e8bc'], 'mer': ['#145a8c', '#1f78b0', '#2f98cc', '#56b8e0'],
 'eaupeu': ['#2f98cc', '#46b2dc', '#6ccbe8', '#9ee2f4'], 'sombre': ['#1b0f2c', '#26163c', '#33204e', '#43305f'],
}
def biome(z, h, y, x):
    if z == 'village': return 'herbe'
    if z == 'arcadie': return 'foret' if h > 15 else 'herbe'
    if z == 'parnasse': return 'neige' if h > 60 else ('roche' if h > 27 else 'herbe')
    if z == 'volcan': return 'basalte' if h > 30 else 'cendre'
    if z == 'crete': return 'mer' if h < -2 else ('eaupeu' if h < 2 else ('sable' if h < 19 else 'herbe'))
    if z == 'olympe': return 'neige' if h > 100 else ('roche' if h > 52 else 'herbe')
    return 'sombre'
img = np.zeros((H, W, 3), np.uint8)
zmap = np.empty((H, W), object)
for z, a, b in ZONES:
    for y in range(max(0, a - 14), min(H, b + 14)):
        for x in range(W):
            if w[z][y, x] >= max(w[k][y, x] for k in w) - 1e-9 or (abs(w[z][y, x] - .5) < .5 and (x + y) % 2 == 0 and w[z][y, x] > .35):
                zmap[y, x] = z
for y in range(H):
    for x in range(W):
        z = zmap[y, x] or 'village'; h = Hh[y, x]; b = biome(z, h, y, x)
        k = q[y, x]
        if b in ('mer', 'eaupeu'): k = int(np.clip((h + 6) / 3.2, 0, 3)) if b == 'mer' else int(np.clip(q[y, x], 1, 3))
        img[y, x] = hx(PAL[b][k])
im = Image.fromarray(img, 'RGB').convert('RGBA'); d = ImageDraw.Draw(im)
def C(h): return hx(h) + (255,)
def px(x, y, c):
    if 0 <= x < W and 0 <= y < H: im.putpixel((int(x), int(y)), C(c))
def ell(x0, y0, x1, y1, c): d.ellipse([x0, y0, x1, y1], fill=C(c))
def rect(x0, y0, x1, y1, c): d.rectangle([x0, y0, x1, y1], fill=C(c))
def poly(p, c): d.polygon(p, fill=C(c))
def line(p, c, w=1): d.line(p, fill=C(c), width=w)
def ombre(x0, y0, x1, y1):  # ombre portée douce (assombrit)
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse([x0, y0, x1, y1], fill=90)
    dark = Image.new('RGBA', (W, H), (10, 20, 10, 255)); im.paste(dark, (0, 0), sh)

# ---------- eau : rivière du village, écume de la Crète, Styx ----------
for x in range(W):
    yc = 932 + 2 * math.sin(x / 14)
    line([(x, yc - 3), (x, yc + 3)], '#2f98cc'); px(x, yc - 3, '#9ee2f4'); px(x, yc + 3, '#1f78b0')
    if x % 5 == 0: px(x, yc, '#bfeaff')
for y in range(262, 400):
    for x in range(W):
        if abs(Hh[y, x] - 0) < .9 and (x + y) % 2 == 0: px(x, y, '#e8f8ff')
for x in range(W):
    yc = 78 + 6 * math.sin(x / 20)
    line([(x, yc - 2), (x, yc + 2)], '#2bd49a'); px(x, yc, '#b8ffe6')
    if x % 3 == 0: px(x, yc - 3, '#1a8a66')
# cascade du Parnasse
for y in range(565, 640):
    for x in range(118, 124): px(x, y, '#7fd4ff' if (x + y // 2) % 4 else '#ffffff')
ell(110, 634, 132, 646, '#9ee2f4'); ell(114, 637, 128, 643, '#e8f8ff')

# ---------- objets ----------
def outline_region(x0, y0, x1, y1):
    a = im.load()
    pts = []
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            pass
def arbre(x, y, s=1.0, pal=('#2f7334', '#4f9a3c', '#7cc05a', '#18401c')):
    ombre(x - 3 * s + 2, y + 1, x + 7 * s + 2, y + 5 * s)
    rect(x - .5, y - 1, x + .5, y + 3 * s, '#5a3a22')
    r = 5 * s
    ell(x - r - 1, y - 2 * r - 1, x + r + 1, y + 1, pal[3]); ell(x - r, y - 2 * r, x + r, y, pal[0])
    ell(x - r, y - 2 * r, x + r - 2, y - 2, pal[1]); ell(x - r + 2, y - 2 * r + 1, x + 1, y - r, pal[2])
def sapin(x, y, s=1.0):
    ombre(x, y - 1, x + 8 * s, y + 3)
    for i, w_ in enumerate((5, 4, 2.5)):
        w2 = w_ * s; yy = y - i * 4 * s
        poly([(x - w2 - 1, yy + 1), (x + w2 + 1, yy + 1), (x, yy - 7 * s - 1)], '#102a18')
        poly([(x - w2, yy), (x + w2, yy), (x, yy - 7 * s)], '#2b7a44'); poly([(x - w2, yy), (x, yy - 7 * s), (x, yy)], '#3f9a56')
def rocher(x, y, s=1.0, c=('#6b7795', '#8e9ab6', '#4f5872')):
    ombre(x - 2, y - 1, x + 6 * s + 2, y + 3)
    poly([(x - 4 * s, y), (x - 2 * s, y - 4 * s), (x + 2 * s, y - 5 * s), (x + 5 * s, y - 1), (x + 3 * s, y + 1)], '#2a2430')
    poly([(x - 3 * s, y), (x - 2 * s, y - 3 * s), (x + 2 * s, y - 4 * s), (x + 4 * s, y - 1), (x + 2 * s, y)], c[0])
    poly([(x - 2 * s, y - 3 * s), (x + 2 * s, y - 4 * s), (x, y - 2 * s)], c[1])
def maison(x, y, toit='#d8553a'):
    ombre(x - 1, y + 4, x + 14, y + 10)
    rect(x - 1, y - 1, x + 11, y + 8, '#2a1a10'); rect(x, y + 3, x + 10, y + 7, '#f4e6cc'); rect(x + 4, y + 4, x + 6, y + 7, '#7a4a2a')
    poly([(x - 1, y + 3), (x + 5, y - 4), (x + 11, y + 3)], '#2a1a10'); poly([(x, y + 3), (x + 5, y - 3), (x + 10, y + 3)], toit)
    poly([(x + 5, y - 3), (x + 10, y + 3), (x + 5, y + 3)], '#a83c28' if toit == '#d8553a' else '#245aa8')
def temple(x, y, toit='#e9b33c'):
    ombre(x, y - 2, x + 28, y + 6)
    rect(x - 1, y - 16, x + 23, y + 3, '#2a1a10'); rect(x, y, x + 22, y + 2, '#d9c7a4')
    for cx in range(x + 2, x + 21, 5): rect(cx, y - 10, cx + 2, y, '#fff6e0'); px(cx + 2, y - 5, '#d9c7a4')
    rect(x, y - 13, x + 22, y - 10, toit); poly([(x - 1, y - 13), (x + 11, y - 20), (x + 23, y - 13)], '#2a1a10'); poly([(x, y - 13), (x + 11, y - 19), (x + 22, y - 13)], toit)
def fleur(x, y, c): px(x, y, c); px(x + 1, y + 1, '#ffe14d')
def libre(x, y, marge=12): return abs(x - pathx(y)) > marge

# village
for (x, y, t) in ((18, 898, '#d8553a'), (34, 908, '#3a78d8'), (148, 962, '#d8553a'), (164, 952, '#d8553a'), (24, 976, '#3a78d8'), (170, 900, '#3a78d8')): maison(x, y, t)
for _ in range(90):
    x, y = R.randrange(W - 2), R.randrange(866, 998)
    if libre(x, y, 8) and abs(y - 932) > 5: fleur(x, y, R.choice(['#ff5d8f', '#ffffff', '#b07dff', '#ff9a3d']))
for (x, y) in ((176, 882), (8, 948), (184, 990), (62, 872), (120, 990), (90, 880)):
    if libre(x, y): arbre(x, y)
# Arcadie : forêt dense
pts = []
for _ in range(400):
    x, y = R.randrange(4, W - 4), R.randrange(706, 866)
    if libre(x, y, 14) and all(math.hypot(x - a, (y - b) * 1.3) > 9 for a, b in pts) and not (140 < x < 180 and 780 < y < 806): pts.append((x, y))
for (x, y) in sorted(pts, key=lambda p: p[1]):
    arbre(x, y, R.choice((.8, 1, 1.1)), R.choice([('#2f7334', '#4f9a3c', '#7cc05a', '#18401c'), ('#3a8a3a', '#5aae48', '#8ad464', '#1c4a20'), ('#4a7a2a', '#6e9e36', '#a4cc5a', '#26401a')]))
temple(150, 800, '#56c05a')
for (x, y) in ((40, 780), (150, 742), (120, 832)): ell(x, y, x + 4, y + 3, '#e03b3b'); px(x + 1, y + 1, '#ffffff'); rect(x + 1, y + 3, x + 2, y + 5, '#fff3dc')
# Parnasse : sapins, grottes, cristaux
for _ in range(60):
    x, y = R.randrange(6, W - 6), R.randrange(560, 700)
    if libre(x, y, 14) and 22 < Hh[y, x] < 48 and R.random() < .6: sapin(x, y, R.choice((.8, 1)))
for (x, y) in ((30, 655), (150, 690), (96, 588)):
    ell(x - 1, y - 1, x + 15, y + 13, '#2a2430'); ell(x, y, x + 14, y + 12, '#1b1430'); ell(x + 3, y + 4, x + 11, y + 12, '#000000')
for (x, y) in ((22, 690), (60, 622), (172, 632), (108, 694)):
    poly([(x, y), (x + 2, y - 7), (x + 4, y)], '#c77dff'); poly([(x + 3, y), (x + 5, y - 5), (x + 7, y)], '#9d4edd'); px(x + 2, y - 5, '#ffffff')
# Volcan : cratère, coulées de lave, fumée
ell(85, 457, 111, 481, '#1a0a0a'); ell(87, 459, 109, 479, '#ff5a1f'); ell(91, 462, 105, 476, '#ffb02e'); ell(95, 466, 101, 472, '#ffe14d')
for start, dx in (((92, 478), -1), ((104, 478), 1), ((98, 481), 0)):
    x, y = start; pts2 = [(x, y)]
    for k in range(40):
        y += 2; x += dx * .9 + math.sin(k / 3 + dx) * .9
        if y > 548: break
        pts2.append((x, y))
    line(pts2, '#8a1a0a', 4); line(pts2, '#ff5a1f', 3); line(pts2, '#ffb02e', 1)
for (x, y, r) in ((92, 446, 6), (104, 436, 8), (96, 422, 6), (88, 410, 5)): ell(x - r, y - r, x + r, y + r, '#6e6266'); ell(x - r + 1, y - r, x + r - 3, y + r - 3, '#9a8d92')
for _ in range(50):
    x, y = R.randrange(W), R.randrange(405, 548)
    if R.random() < .5 and Hh[y, x] < 30: px(x, y, '#ff8c2a')
for (x, y) in ((24, 470), (164, 456), (22, 522), (178, 520)): rocher(x, y, 1, ('#3e1d1e', '#56292a', '#2a1416'))
# Crète : labyrinthe en haies (haut clair + face sud sombre), palmiers, rochers en mer
mx, my = 58, 302
for i in range(6):
    x0, y0, x1, y1 = mx + i * 7, my + i * 5, mx + 80 - i * 7, my + 62 - i * 5
    d.rectangle([x0, y0 + 2, x1, y1 + 2], outline=C('#1c5e2a'), width=2)
    d.rectangle([x0, y0, x1, y1], outline=C('#3fae4a'), width=2)
    gap = (x0 + x1) // 2 + (6 if i % 2 else -6)
    rect(gap, y0, gap + 3, y0 + 3 if i % 2 else y0 + 1, '#ecd49a') if i % 2 else rect(gap, y1 - 1, gap + 3, y1 + 2, '#ecd49a')
for (x, y) in ((32, 330), (166, 300), (162, 364)):
    ombre(x, y + 8, x + 10, y + 12); line([(x, y + 10), (x + 1, y)], '#8a5a2a', 2)
    for a in (-70, -25, 20, 65, 170): line([(x + 1, y), (x + 1 + 8 * math.cos(math.radians(a - 90)), y + 6 * math.sin(math.radians(a - 90)))], '#2fb04a', 2)
for (x, y) in ((12, 280), (184, 392), (176, 270), (8, 388)): rocher(x, y, .9)
# Olympe : temple au sommet, nuages
temple(104, 140, '#ffcf3a'); ell(98, 118, 136, 126, '#fff7c2')
for (x, y, w_) in ((8, 156, 40), (142, 176, 46), (58, 206, 36), (18, 236, 30), (150, 226, 34)):
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).ellipse([x + 6, y + 10, x + w_ + 6, y + 20], fill=70); im.paste(Image.new('RGBA', (W, H), (20, 30, 60, 255)), (0, 0), sh)
    ell(x, y, x + w_, y + 10, '#ffffff'); ell(x + 6, y - 5, x + w_ - 8, y + 6, '#ffffff'); line([(x + 4, y + 9), (x + w_ - 4, y + 9)], '#d6ecff')
for i, c in enumerate(('#ff5d5d', '#ffb02e', '#ffe14d', '#56c05a', '#4fb3ff', '#9d4edd')):
    d.arc([150 + i, 178 + i, 230 - i, 258 - i], 180, 270, fill=C(c), width=1)
# Enfers : porte, braseros, stalagmites
rect(76, 14, 120, 62, '#0a0614'); ell(76, 2, 120, 30, '#0a0614')
rect(78, 16, 118, 60, '#120a20'); ell(78, 4, 118, 30, '#120a20'); ell(84, 12, 112, 30, '#7a2cff'); rect(84, 22, 112, 60, '#7a2cff'); ell(90, 18, 106, 30, '#c79bff')
for x in (68, 120):
    rect(x, 20, x + 7, 60, '#2a1840'); rect(x + 5, 20, x + 7, 60, '#1a0e2a'); ell(x - 1, 12, x + 8, 22, '#ff5a1f'); ell(x + 1, 13, x + 6, 19, '#ffb02e'); px(x + 3, 14, '#ffe14d')
for (x, y) in ((20, 40), (40, 104), (160, 30), (176, 100), (140, 108), (10, 96)):
    poly([(x - 4, y), (x, y - 12), (x + 4, y)], '#43305f'); poly([(x, y - 12), (x + 4, y), (x + 1, y)], '#26163c')
for _ in range(40): px(R.randrange(W), R.randrange(0, 118), '#c79bff')

# ---------- chemin (avec ombre et pont) ----------
sh = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(sh)
for y in range(8, 992):
    x = pathx(y); sd.ellipse([x - 5, y + 1, x + 8, y + 4], fill=80)
im.paste(Image.new('RGBA', (W, H), (20, 14, 10, 255)), (0, 0), sh)
for y in range(8, 992):
    x = pathx(y); ell(x - 6, y - 1, x + 6, y + 1, '#6b4426')
for y in range(8, 992):
    x = pathx(y); wet = Hh[y, int(min(W - 1, max(0, x)))] < 2 and 262 < y < 400
    ell(x - 5, y - 1, x + 5, y + 1, '#a87a4a' if wet else '#f0d08a')
for y in range(10, 990, 3):
    x = pathx(y); wet = Hh[y, int(min(W - 1, max(0, x)))] < 2 and 262 < y < 400
    if wet: line([(x - 5, y), (x + 5, y)], '#7a5230')
    elif y % 6 == 0: px(x - 2, y, '#d8b066'); px(x + 2, y + 3, '#d8b066')
for y in range(930, 936):  # pont sur la rivière
    x = pathx(y); line([(x - 6, y), (x + 6, y)], '#8a5a2a'); px(x - 6, y, '#5a3a1a'); px(x + 6, y, '#5a3a1a')

im.resize((W * 2, H * 2), Image.NEAREST).save(f'{OUT}/saga_base.png')
ys = list(range(975, 20, -48))
json.dump({"width": W, "height": H, "scale": 2, "nodes": [{"n": i + 1, "x": round(pathx(y), 1), "y": y, "boss": (i + 1) % 5 == 0} for i, y in enumerate(ys)],
           "regions": [{"id": z[0], "y0": z[1], "y1": z[2]} for z in ZONES]}, open(f'{OUT}/saga_nodes.json', 'w'), indent=1)
print('ok')
