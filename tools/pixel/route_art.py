"""Décor de la route d'aventure : sprites pixel art (lumière en haut à gauche, contour sombre), avec images d'animation.
`python3 route_art.py` → out/route.png + out/route.json  ({nom: {f:[[x,y,w,h],...], h: hauteur monde}})"""
import math, random, json, os
from PIL import Image, ImageDraw
os.makedirs('out', exist_ok=True)

def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
C = {k: hx(v) for k, v in {
 'out': '#221a16',
 'leafD': '#24502c', 'leaf': '#3a7a3c', 'leafM': '#4f9446', 'leafH': '#7cb85a', 'leafL': '#a8d878',
 'oliveD': '#4a5e34', 'olive': '#6b8048', 'oliveH': '#93a866', 'oliveL': '#b6c886',
 'pineD': '#1a3c2a', 'pine': '#2a5a3a', 'pineH': '#3f7a4a',
 'trunk': '#6b4a2c', 'trunkD': '#4a321e', 'trunkH': '#8a6438',
 'stone': '#a89c8a', 'stoneD': '#7a6e60', 'stoneH': '#ccc2b0', 'stoneL': '#e6ddcc',
 'moss': '#6e9a48',
 'marble': '#ece6d8', 'marbleD': '#bdb3a0', 'marbleS': '#d6cdbb', 'marbleH': '#fbf8f0',
 'tile': '#c65c38', 'tileD': '#9a4028', 'tileH': '#e2845a',
 'wall': '#f2e4c6', 'wallD': '#d4c098', 'wood': '#8a5a30', 'woodD': '#5e3c1e', 'woodH': '#b07a44',
 'hay': '#e2c06a', 'hayD': '#b8923e', 'hayH': '#f4dc94',
 'wool': '#f4f0e6', 'woolD': '#cfc8b8', 'skinD': '#3a2a22',
 'gold': '#e8b838', 'goldD': '#b0802a', 'goldH': '#fbe08a',
 'red': '#c44a32', 'blue': '#3a72c0', 'blueD': '#26508a', 'blueH': '#7aacE0',
 'water': '#3e9ad0', 'waterD': '#2a74a8', 'waterH': '#9ad8f4', 'foam': '#e8f8ff',
 'crysV': '#9a5ad8', 'crysVD': '#6a34a8', 'crysVH': '#d2a8ff', 'crysC': '#4ac8e0', 'crysCD': '#2a8aa8', 'crysCH': '#b8f4ff',
 'cave': '#4a4258', 'caveD': '#332c40', 'caveH': '#6a6080',
 'lava': '#ff6a1e', 'lavaH': '#ffc83a', 'lavaL': '#fff2a0', 'lavaD': '#c0300e',
 'basalt': '#3a2422', 'basaltD': '#24161a', 'basaltH': '#5a3a32', 'obs': '#2a1e30', 'obsH': '#5a4870',
 'ash': '#8a7a74', 'ashD': '#6a5a56',
 'cloud': '#ffffff', 'cloudD': '#dfe8f4', 'cloudS': '#c4d2e6',
 'purp': '#4a3266', 'purpD': '#2e1e44', 'purpH': '#6e4e94', 'styx': '#3dffb0', 'styxD': '#1aa878', 'ghost': '#c8fff0',
 'bone': '#e8e0cc', 'boneD': '#b4aa94', 'fire': '#ff7a2a', 'fireH': '#ffd24a', 'fireL': '#fff6c0', 'fireD': '#d0401a',
 'flowR': '#e8606a', 'flowY': '#f4d84a', 'flowW': '#fbf6ec', 'flowP': '#b07ae0',
 'sail': '#f4ecd8', 'sailD': '#d6c8a8',
}.items()}

class Spr:
    def __init__(s, w, h):
        s.w, s.h = w, h; s.im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def px(s, x, y, k):
        if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((int(x), int(y)), C[k])
    def rect(s, x0, y0, x1, y1, k): s.d.rectangle([x0, y0, x1, y1], fill=C[k])
    def ell(s, x0, y0, x1, y1, k): s.d.ellipse([x0, y0, x1, y1], fill=C[k])
    def poly(s, pts, k): s.d.polygon(pts, fill=C[k])
    def line(s, pts, k, w=1): s.d.line(pts, fill=C[k], width=w)
    def blob(s, cx, cy, rx, ry, ks):
        """ellipse ombrée (sombre, base, clair, éclat) éclairée en haut à gauche"""
        d, b, h, l = ks
        s.ell(cx - rx, cy - ry, cx + rx, cy + ry, d)
        s.ell(cx - rx, cy - ry, cx + rx - max(1, rx * .25), cy + ry - max(1, ry * .3), b)
        s.ell(cx - rx * .75, cy - ry * .85, cx + rx * .25, cy + ry * .1, h)
        if l: s.ell(cx - rx * .55, cy - ry * .7, cx - rx * .15, cy - ry * .3, l)
    def outline(s, k='out'):
        a = s.im.load(); add = []
        for y in range(s.h):
            for x in range(s.w):
                if a[x, y][3] < 128:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < s.w and 0 <= ny < s.h and a[nx, ny][3] >= 128 and a[nx, ny] != C[k]: add.append((x, y)); break
        for x, y in add: a[x, y] = C[k]
        return s

R = random.Random(3)
def canopee(s, cx, cy, r, ks, n=7, seed=0):
    rr = random.Random(seed)
    pts = [(cx + rr.uniform(-r * .6, r * .6), cy + rr.uniform(-r * .45, r * .45), rr.uniform(r * .45, r * .7)) for _ in range(n)]
    pts.sort(key=lambda p: p[1])
    for (x, y, q) in pts: s.ell(x - q, y - q * .9, x + q, y + q * .9, ks[0])
    for (x, y, q) in pts: s.ell(x - q + .5, y - q * .9, x + q - 1.5, y + q * .9 - 1.5, ks[1])
    for (x, y, q) in pts:
        if x < cx + r * .2 and y < cy + r * .2: s.ell(x - q * .7, y - q * .75, x + q * .2, y + q * .1, ks[2])
    for (x, y, q) in pts[:3]:
        if x < cx: s.ell(x - q * .5, y - q * .6, x - q * .1, y - q * .25, ks[3])

# ---------------- végétation ----------------
def olivier(sz=1.0, seed=1):
    W, H = int(34 * sz), int(34 * sz); s = Spr(W, H); cx = W / 2
    s.poly([(cx - 2, H - 1), (cx - 1, H - 12 * sz), (cx - 4, H - 18 * sz), (cx + 1, H - 14 * sz), (cx + 3, H - 20 * sz), (cx + 2, H - 10 * sz), (cx + 2, H - 1)], 'trunk')
    s.line([(cx + 1, H - 2), (cx + 1, H - 11 * sz)], 'trunkD')
    canopee(s, cx, H * .42, W * .42, ('oliveD', 'olive', 'oliveH', 'oliveL'), 8, seed)
    return s.outline()
def chene(sz=1.0, seed=2):
    W, H = int(36 * sz), int(40 * sz); s = Spr(W, H); cx = W / 2
    s.rect(cx - 2, H - 14 * sz, cx + 2, H - 1, 'trunk'); s.rect(cx + 1, H - 14 * sz, cx + 2, H - 1, 'trunkD'); s.px(cx - 2, H - 1, 'trunkD'); s.px(cx + 3, H - 1, 'trunk')
    canopee(s, cx, H * .4, W * .44, ('leafD', 'leaf', 'leafH', 'leafL'), 9, seed)
    return s.outline()
def cypres(sz=1.0, seed=3):
    W, H = int(14 * sz), int(44 * sz); s = Spr(W, H); cx = W / 2
    s.rect(cx - 1, H - 4, cx, H - 1, 'trunk')
    pts = [(cx, 0), (cx + W * .45, H * .35), (cx + W * .48, H * .7), (cx + 2, H - 3), (cx - 2, H - 3), (cx - W * .48, H * .7), (cx - W * .45, H * .35)]
    s.poly(pts, 'pineD'); s.poly([(cx, 0), (cx - W * .45, H * .35), (cx - W * .48, H * .7), (cx - 2, H - 3), (cx + 1, H - 3), (cx + 1, 2)], 'pine')
    rr = random.Random(seed)
    for k in range(int(10 * sz)):
        y = rr.uniform(H * .1, H * .85); w = W * .4 * math.sin(math.pi * min(1, y / H * 1.25)); x = cx - rr.uniform(0, w)
        s.line([(x, y), (x + 2, y - 2)], 'pineH')
    return s.outline()
def pin(sz=1.0, seed=4):
    W, H = int(40 * sz), int(36 * sz); s = Spr(W, H); cx = W / 2
    s.poly([(cx - 1, H - 1), (cx - 1, H * .45), (cx + 2, H * .4), (cx + 2, H - 1)], 'trunk'); s.line([(cx + 1, H - 2), (cx + 1, H * .45)], 'trunkD')
    s.line([(cx, H * .5), (cx - 7 * sz, H * .38)], 'trunk'); s.line([(cx + 1, H * .5), (cx + 8 * sz, H * .36)], 'trunk')
    rr = random.Random(seed)
    for k in range(9):
        x = cx + rr.uniform(-W * .38, W * .38); y = H * .3 + rr.uniform(-H * .08, H * .06); r = rr.uniform(5, 8) * sz
        s.ell(x - r, y - r * .55, x + r, y + r * .55, 'pineD')
    for k in range(9):
        x = cx + rr.uniform(-W * .36, W * .3); y = H * .28 + rr.uniform(-H * .08, H * .04); r = rr.uniform(4, 7) * sz
        s.ell(x - r, y - r * .5, x + r - 1, y + r * .4, 'pine')
    for k in range(6):
        x = cx + rr.uniform(-W * .36, 0); y = H * .24 + rr.uniform(-H * .06, H * .02); r = rr.uniform(3, 5) * sz
        s.ell(x - r, y - r * .45, x + r * .4, y, 'pineH')
    return s.outline()
def sapin(sz=1.0, seed=5):
    W, H = int(26 * sz), int(40 * sz); s = Spr(W, H); cx = W / 2
    s.rect(cx - 1, H - 5, cx + 1, H - 1, 'trunk')
    for i in range(4):
        y0 = H - 5 - i * H * .2; w = W * (.5 - i * .1); y1 = y0 - H * .32
        s.poly([(cx - w, y0), (cx + w, y0), (cx, y1)], 'pineD'); s.poly([(cx - w, y0), (cx, y1), (cx + 1, y0)], 'pine')
        s.line([(cx - w + 2, y0 - 1), (cx - 2, y1 + 4)], 'pineH')
    return s.outline()
def palmier(sz=1.0, seed=6):
    W, H = int(36 * sz), int(46 * sz); s = Spr(W, H); cx = W / 2 + 2
    tr = [(cx + math.sin(t / 7) * 3 * sz, H - 1 - t) for t in range(0, int(H * .7))]
    for k, (x, y) in enumerate(tr): s.rect(x - 1.5, y, x + 1.5, y, 'trunk' if k % 4 else 'trunkD'); s.px(x + 1, y, 'trunkD')
    tx, ty = tr[-1]
    for a, L in ((-165, 15), (-130, 14), (-90, 9), (-50, 14), (-15, 15), (160, 12), (20, 12)):
        pts = []
        for k in range(int(L * sz)):
            t = k / (L * sz); x = tx + math.cos(math.radians(a)) * k; y = ty + math.sin(math.radians(a)) * k * .6 + t * t * 8 * sz
            pts.append((x, y))
        s.line(pts, 'leafD', 3); s.line(pts, 'leafM', 2); s.line([(x, y - 1) for x, y in pts[:len(pts) // 2]], 'leafH')
    s.ell(tx - 3, ty - 1, tx + 2, ty + 3, 'trunkD'); s.px(tx - 1, ty, 'woodH')
    return s.outline()
def buisson(sz=1.0, seed=7):
    W, H = int(22 * sz), int(14 * sz); s = Spr(W, H)
    canopee(s, W / 2, H * .55, W * .4, ('leafD', 'leaf', 'leafH', 'leafL'), 5, seed)
    return s.outline()
def fleurs(seed=8):
    s = Spr(16, 8); rr = random.Random(seed)
    for k in range(6):
        x, y = rr.randrange(2, 14), rr.randrange(3, 7); s.line([(x, y), (x, 7)], 'leaf'); s.px(x, y - 1, rr.choice(['flowR', 'flowY', 'flowW', 'flowP'])); s.px(x + 1, y - 1, 'flowY')
    return s
def touffe(seed=9):
    s = Spr(10, 7)
    for x, h in ((2, 4), (4, 6), (5, 5), (7, 4), (3, 3)): s.line([(x, 6), (x + (1 if x > 4 else -1), 6 - h)], 'leafM')
    s.px(4, 0, 'leafL'); return s

# ---------------- rochers ----------------
def rocher(sz=1.0, seed=10, ks=('stoneD', 'stone', 'stoneH', 'stoneL'), mousse=False):
    W, H = int(24 * sz), int(18 * sz); s = Spr(W, H); rr = random.Random(seed)
    pts = [(1, H - 1), (2, H * .45), (W * .3, 2), (W * .62, 1), (W * .9, H * .35), (W - 1, H - 1)]
    pts = [(x + rr.uniform(-1, 1), y + rr.uniform(-1, 1)) for x, y in pts]
    s.poly(pts, ks[0]); s.poly([(2, H - 2), (3, H * .45), (W * .3, 3), (W * .6, 2), (W * .62, H * .55), (W * .4, H - 2)], ks[1])
    s.poly([(4, H * .5), (W * .3, 4), (W * .55, 3), (W * .4, H * .4)], ks[2]); s.line([(W * .32, 5), (W * .5, 4)], ks[3])
    s.line([(W * .62, H * .55), (W * .75, H - 2)], ks[0])
    if mousse:
        for k in range(10): s.px(rr.uniform(W * .2, W * .7), rr.uniform(2, H * .35), 'moss')
    return s.outline()

# ---------------- village ----------------
def maison(var=0):
    W, H = 34, 30; s = Spr(W, H)
    s.rect(3, 13, 27, H - 1, 'wall'); s.rect(21, 13, 27, H - 1, 'wallD')
    s.poly([(0, 14), (15, 3), (30, 14)], 'tile'); s.poly([(15, 3), (30, 14), (22, 14)], 'tileD'); s.line([(1, 13), (15, 3)], 'tileH')
    for k in range(4, 14, 3): s.line([(15 - k * 1.1, 3 + k * .8), (15 + k * 1.1, 3 + k * .8)], 'tileD')
    if var: s.rect(22, 2, 25, 9, 'stone'); s.rect(24, 2, 25, 9, 'stoneD')
    s.rect(7, 20, 11, H - 1, 'wood'); s.rect(10, 20, 11, H - 1, 'woodD'); s.px(10, 25, 'gold')
    s.rect(15, 18, 19, 22, 'blueD'); s.rect(15, 18, 16, 19, 'blueH'); s.line([(17, 18), (17, 22)], 'wood')
    if var == 0: s.rect(28, 22, 32, H - 1, 'woodD'); s.ell(28, 20, 32, 24, 'red')
    return s.outline()
def moulin(f):
    W, H = 40, 46; s = Spr(W, H); cx = 20
    s.poly([(12, H - 1), (14, 18), (26, 18), (28, H - 1)], 'wall'); s.poly([(22, 18), (26, 18), (28, H - 1), (23, H - 1)], 'wallD')
    s.poly([(12, 19), (20, 10), (28, 19)], 'tile'); s.poly([(20, 10), (28, 19), (23, 19)], 'tileD')
    s.rect(18, 34, 21, H - 1, 'wood'); s.rect(16, 25, 18, 28, 'blueD')
    hx_, hy = 20, 19; a0 = f * math.pi / 8
    for k in range(4):
        a = a0 + k * math.pi / 2; x2, y2 = hx_ + math.cos(a) * 17, hy + math.sin(a) * 17
        s.line([(hx_, hy), (x2, y2)], 'woodD', 2)
        nx, ny = -math.sin(a), math.cos(a); p1 = (hx_ + math.cos(a) * 6, hy + math.sin(a) * 6)
        s.poly([p1, (x2, y2), (x2 + nx * 4, y2 + ny * 4), (p1[0] + nx * 3, p1[1] + ny * 3)], 'sail')
    s.ell(18, 17, 22, 21, 'woodD')
    return s.outline()
def puits():
    s = Spr(20, 22)
    s.ell(1, 12, 18, 21, 'stoneD'); s.rect(1, 12, 18, 17, 'stone'); s.ell(1, 9, 18, 15, 'stoneH'); s.ell(4, 10, 15, 14, 'waterD')
    s.rect(2, 1, 3, 13, 'wood'); s.rect(16, 1, 17, 13, 'wood'); s.poly([(0, 2), (10, -3), (19, 2), (19, 4), (0, 4)], 'tile'); s.line([(9, 3), (9, 9)], 'woodD'); s.rect(8, 8, 10, 10, 'woodH')
    return s.outline()
def foin():
    s = Spr(22, 16); s.ell(1, 2, 20, 15, 'hayD'); s.ell(1, 2, 18, 13, 'hay'); s.ell(3, 3, 11, 8, 'hayH')
    for x in range(3, 19, 3): s.line([(x, 4), (x + 1, 13)], 'hayD')
    return s.outline()
def cloture():
    s = Spr(30, 12)
    for x in (2, 14, 26): s.rect(x, 1, x + 2, 11, 'wood'); s.px(x + 2, 2, 'woodD'); s.rect(x, 1, x + 2, 1, 'woodH')
    s.rect(1, 4, 28, 5, 'woodH'); s.rect(1, 8, 28, 9, 'wood')
    return s.outline()
def amphores():
    s = Spr(18, 14)
    for (x, h, k) in ((3, 12, 'tile'), (10, 10, 'tileD')):
        s.ell(x - 3, 13 - h * .8, x + 3, 13, k); s.rect(x - 1, 13 - h, x + 1, 13 - h * .7, k); s.px(x - 2, 13 - h * .6, 'tileH')
    return s.outline()
def mouton(f):
    s = Spr(18, 13); b = f % 2
    for x in (4, 7, 11, 14): s.rect(x, 9, x, 12 - (b if x in (4, 11) else 0), 'skinD')
    s.ell(2, 2 + b * 0, 15, 10, 'woolD'); s.ell(2, 2, 14, 8, 'wool'); s.ell(4, 2, 9, 5, 'flowW')
    s.ell(13, 3 + (1 if f == 2 else 0), 17, 7 + (1 if f == 2 else 0), 'skinD'); s.px(16, 4 + (1 if f == 2 else 0), 'wool')
    return s.outline()
def etal():
    s = Spr(30, 24)
    s.rect(3, 12, 26, 22, 'wood'); s.rect(3, 12, 26, 13, 'woodH'); s.rect(2, 4, 3, 22, 'woodD'); s.rect(26, 4, 27, 22, 'woodD')
    for x in range(0, 30, 6): s.poly([(x, 3), (x + 6, 3), (x + 6, 8), (x, 8)], 'red' if (x // 6) % 2 == 0 else 'flowW')
    for x, k in ((7, 'flowR'), (12, 'flowY'), (17, 'leafH'), (22, 'fire')): s.ell(x - 2, 9, x + 2, 12, k)
    return s.outline()

# ---------------- Arcadie ----------------
def souche():
    s = Spr(26, 10); s.ell(1, 2, 24, 9, 'trunkD'); s.rect(3, 2, 22, 6, 'trunk'); s.ell(20, 1, 25, 8, 'trunkH'); s.ell(21, 3, 24, 6, 'trunk')
    for x in (6, 11, 16): s.line([(x, 3), (x + 3, 3)], 'trunkD')
    s.px(8, 1, 'moss'); s.px(9, 1, 'moss'); return s.outline()
def champignons():
    s = Spr(14, 10)
    for (x, h, r) in ((4, 7, 3), (10, 5, 2)):
        s.rect(x - 1, 9 - h + r, x, 9, 'wool'); s.ell(x - r - 1, 9 - h, x + r, 9 - h + r + 1, 'red'); s.px(x - 1, 9 - h + 1, 'flowW'); s.px(x + 1, 9 - h + 2, 'flowW')
    return s.outline()
def sanctuaire():
    s = Spr(30, 30)
    s.rect(2, 26, 27, 29, 'marbleD'); s.rect(4, 24, 25, 26, 'marbleS')
    for x in (5, 22): s.rect(x, 10, x + 3, 24, 'marble'); s.rect(x + 2, 10, x + 3, 24, 'marbleD')
    s.rect(3, 7, 26, 10, 'marble'); s.poly([(2, 7), (14, 1), (27, 7)], 'leafM'); s.poly([(14, 1), (27, 7), (19, 7)], 'leaf')
    s.ell(11, 15, 18, 24, 'stone'); s.ell(12, 13, 17, 18, 'stoneH'); s.px(14, 15, 'goldH')
    return s.outline()

# ---------------- Parnasse ----------------
def torche(f):
    s = Spr(10, 20)
    s.rect(4, 8, 5, 19, 'woodD'); s.rect(2, 7, 7, 9, 'stoneD')
    fl = [(5, 0), (8, 5), (6, 8), (3, 8), (1, 5)]; o = [(0, 0), (1, 1), (-1, 1)][f]
    s.poly([(x + o[0] * (1 if i in (1, 4) else 0), y + o[1] * (1 if i == 0 else 0)) for i, (x, y) in enumerate(fl)], 'fire')
    s.poly([(4 + o[0], 3), (6, 6), (3, 6)], 'fireH'); s.px(4, 5, 'fireL')
    return s.outline()
def cristal(var=0, sz=1.0):
    k = ('crysVD', 'crysV', 'crysVH') if var == 0 else ('crysCD', 'crysC', 'crysCH')
    W, H = int(20 * sz), int(26 * sz); s = Spr(W, H)
    for (x, w, h) in ((W * .3, 3 * sz, H * .65), (W * .6, 4 * sz, H - 2), (W * .82, 2.5 * sz, H * .45)):
        s.poly([(x - w, H - 1), (x - w, H - h + w), (x, H - h), (x + w, H - h + w), (x + w, H - 1)], k[0])
        s.poly([(x - w, H - 1), (x - w, H - h + w), (x, H - h), (x, H - 1)], k[1]); s.line([(x - w + 1, H - 3), (x - 1, H - h + 3)], k[2])
    return s.outline()
def stalagmite(var=0, sz=1.0):
    k = ('caveD', 'cave', 'caveH') if var == 0 else ('purpD', 'purp', 'purpH')
    W, H = int(16 * sz), int(30 * sz); s = Spr(W, H)
    s.poly([(1, H - 1), (W / 2 - 1, 0), (W / 2 + 1, 0), (W - 1, H - 1)], k[0]); s.poly([(1, H - 1), (W / 2 - 1, 0), (W / 2, H - 1)], k[1])
    for y in range(int(H * .3), H - 2, 5): s.line([(W * .25 + (H - y) * .0, y), (W * .45, y - 1)], k[2])
    return s.outline()

# ---------------- Volcan ----------------
def roche_lave(f, sz=1.0):
    W, H = int(26 * sz), int(18 * sz); s = Spr(W, H)
    s.poly([(1, H - 1), (3, H * .4), (W * .35, 2), (W * .7, 3), (W - 2, H * .45), (W - 1, H - 1)], 'basaltD')
    s.poly([(2, H - 2), (4, H * .42), (W * .35, 3), (W * .6, 4), (W * .5, H - 2)], 'basalt'); s.poly([(5, H * .45), (W * .35, 4), (W * .5, 5), (W * .3, H * .45)], 'basaltH')
    glow = ('lavaD', 'lava', 'lavaH')[f]
    s.line([(W * .2, H - 2), (W * .32, H * .6), (W * .5, H * .55), (W * .6, H * .3)], glow); s.line([(W * .7, H - 2), (W * .76, H * .6)], glow)
    return s.outline()
def obsidienne():
    s = Spr(16, 34)
    for (x, h, w) in ((5, 30, 4), (11, 22, 3), (2, 16, 2)):
        s.poly([(x - w, 33), (x, 33 - h), (x + w, 33)], 'obs'); s.poly([(x - w, 33), (x, 33 - h), (x, 33)], 'obsH'); s.px(x - 1, 33 - h + 4, 'crysVH')
    return s.outline()
def cheminee(f):
    s = Spr(20, 12); s.ell(1, 4, 18, 11, 'basaltD'); s.ell(3, 4, 16, 9, 'basalt'); s.ell(6, 5, 13, 8, ('lavaD', 'lava', 'lavaH')[f]); s.px(9, 6, 'lavaL')
    return s.outline()

# ---------------- Crète ----------------
def colonne_brisee():
    s = Spr(14, 28)
    s.rect(1, 24, 12, 27, 'marbleD'); s.rect(2, 22, 11, 24, 'marbleS')
    s.poly([(3, 22), (3, 7), (6, 3), (8, 6), (10, 4), (10, 22)], 'marble'); s.rect(9, 6, 10, 22, 'marbleD'); s.line([(5, 8), (5, 21)], 'marbleS'); s.line([(7, 8), (7, 21)], 'marbleS')
    return s.outline()
def rocher_mer(f):
    s = Spr(30, 16); rr = random.Random(12)
    s.poly([(4, 13), (6, 5), (12, 1), (19, 2), (25, 7), (26, 13)], 'stoneD'); s.poly([(5, 12), (7, 5), (12, 2), (17, 3), (15, 12)], 'stone'); s.poly([(8, 6), (12, 3), (15, 4), (11, 7)], 'stoneH')
    for k in range(9):
        x = 2 + k * 3 + (f * 2) % 3; s.px(x, 13 + (k + f) % 2, 'foam'); s.px(x + 1, 14, 'foam')
    s.line([(1, 14), (28, 14)], 'foam')
    return s.outline()
def barque(f):
    s = Spr(30, 26); b = (0, 1)[f]
    s.line([(15, 2 + b), (15, 19 + b)], 'woodD'); s.poly([(16, 3 + b), (27, 16 + b), (16, 16 + b)], 'sail'); s.poly([(16, 9 + b), (27, 16 + b), (16, 16 + b)], 'sailD')
    s.poly([(2, 18 + b), (28, 18 + b), (24, 24 + b), (6, 24 + b)], 'wood'); s.line([(4, 19 + b), (26, 19 + b)], 'woodH'); s.line([(6, 23 + b), (24, 23 + b)], 'woodD')
    return s.outline()
def poteau():
    s = Spr(6, 16); s.rect(1, 2, 4, 15, 'wood'); s.rect(3, 2, 4, 15, 'woodD'); s.rect(1, 2, 4, 2, 'woodH'); return s.outline()
def mouette(f):
    s = Spr(12, 6)
    if f == 0: s.line([(0, 1), (3, 3), (6, 3), (9, 3), (11, 1)], 'flowW'); s.px(6, 4, 'stoneD')
    else: s.line([(1, 4), (3, 2), (6, 3), (9, 2), (11, 4)], 'flowW'); s.px(6, 4, 'stoneD')
    return s

# ---------------- Olympe ----------------
def colonne():
    s = Spr(14, 44)
    s.rect(1, 40, 12, 43, 'marbleD'); s.rect(2, 38, 11, 40, 'marble')
    s.rect(3, 6, 10, 38, 'marble'); s.rect(9, 6, 10, 38, 'marbleD'); s.rect(3, 6, 3, 38, 'marbleH')
    for x in (5, 7): s.line([(x, 7), (x, 37)], 'marbleS')
    s.rect(1, 3, 12, 6, 'marble'); s.rect(0, 1, 13, 3, 'marbleH'); s.line([(1, 5), (12, 5)], 'gold')
    return s.outline()
def statue():
    s = Spr(18, 40)
    s.rect(2, 30, 15, 39, 'marbleD'); s.rect(3, 28, 14, 31, 'marble'); s.line([(3, 33), (14, 33)], 'gold')
    s.poly([(6, 12), (11, 12), (13, 28), (4, 28)], 'gold'); s.poly([(9, 12), (11, 12), (13, 28), (9, 28)], 'goldD'); s.line([(7, 14), (5, 27)], 'goldH')
    s.ell(6, 5, 11, 11, 'gold'); s.ell(6, 5, 9, 8, 'goldH'); s.rect(5, 3, 12, 6, 'goldD'); s.line([(14, 2), (14, 28)], 'goldD'); s.ell(1, 14, 6, 21, 'goldD')
    return s.outline()
def temple_ciel():
    W, H = 60, 40; s = Spr(W, H)
    s.ell(2, 28, W - 3, H - 1, 'cloudS'); s.ell(4, 26, W - 5, H - 4, 'cloud')
    s.rect(8, 26, W - 9, 29, 'marbleD'); s.rect(10, 24, W - 11, 26, 'marble')
    for x in range(12, W - 12, 7): s.rect(x, 12, x + 3, 24, 'marble'); s.rect(x + 2, 12, x + 3, 24, 'marbleD')
    s.rect(9, 9, W - 10, 12, 'marble'); s.poly([(8, 9), (W / 2, 1), (W - 9, 9)], 'gold'); s.poly([(W / 2, 1), (W - 9, 9), (W / 2 + 6, 9)], 'goldD')
    return s.outline()
def nuage_sol(var=0):
    W, H = (40, 16) if var == 0 else (28, 12); s = Spr(W, H)
    for (x, y, r) in ((W * .25, H * .6, H * .4), (W * .5, H * .45, H * .55), (W * .75, H * .62, H * .38)): s.ell(x - r * 1.3, y - r, x + r * 1.3, y + r, 'cloudS')
    for (x, y, r) in ((W * .25, H * .55, H * .36), (W * .5, H * .4, H * .5), (W * .75, H * .58, H * .33)): s.ell(x - r * 1.25, y - r, x + r * 1.2, y + r * .8, 'cloud')
    return s
def colombe(f):
    s = Spr(10, 7)
    if f == 0: s.poly([(0, 0), (5, 4), (9, 0), (6, 5), (3, 5)], 'cloud')
    else: s.poly([(0, 5), (5, 3), (9, 5), (6, 6), (3, 6)], 'cloud')
    s.px(5, 3, 'cloudS'); return s.outline('cloudS')

# ---------------- Enfers ----------------
def brasero(f):
    s = Spr(14, 30)
    s.rect(6, 12, 7, 29, 'purpD'); s.rect(3, 27, 10, 29, 'purpD'); s.ell(1, 9, 12, 14, 'purp'); s.ell(2, 9, 11, 12, 'purpH')
    o = (0, 1, -1)[f]
    s.poly([(2, 10), (5 + o, 2), (7, 0 + abs(o)), (9 - o, 3), (11, 10)], 'fireD'); s.poly([(3, 10), (6 + o, 3), (9, 5), (10, 10)], 'fire'); s.poly([(5, 10), (7 + o, 5), (8, 10)], 'fireH'); s.px(7, 8, 'fireL')
    return s.outline()
def cranes():
    s = Spr(18, 10)
    for (x, y) in ((4, 4), (11, 5), (7, 1)):
        s.ell(x - 3, y - 3, x + 3, y + 2, 'bone'); s.rect(x - 2, y + 1, x + 2, y + 3, 'boneD'); s.px(x - 1, y - 1, 'out'); s.px(x + 1, y - 1, 'out')
    return s.outline()
def feu_follet(f):
    s = Spr(10, 12); r = (3, 4, 3)[f]
    s.ell(5 - r - 1, 5 - r - 1, 5 + r + 1, 5 + r + 1, 'styxD'); s.ell(5 - r, 5 - r, 5 + r, 5 + r, 'styx'); s.ell(4, 3, 6, 5, 'ghost')
    s.poly([(3, 8), (5, 11), (7, 8)], 'styx'); return s
def charon(f):
    s = Spr(36, 28); b = f
    s.poly([(1, 20 + b), (35, 20 + b), (30, 26 + b), (5, 26 + b)], 'purpD'); s.line([(3, 21 + b), (33, 21 + b)], 'purpH')
    s.poly([(14, 20 + b), (16, 6 + b), (20, 6 + b), (22, 20 + b)], 'out'); s.ell(15, 3 + b, 21, 9 + b, 'out'); s.px(17, 6 + b, 'styx'); s.px(19, 6 + b, 'styx')
    s.line([(25, 2 + b), (29, 26 + b)], 'woodD'); s.ell(4, 16 + b, 8, 20 + b, 'styx')
    return s.outline()

# ---------------- registre ----------------
# nom : (liste d'images, hauteur dans le monde)
REG = {}
def add(nom, frames, h): REG[nom] = (frames if isinstance(frames, list) else [frames], h)
for i in range(3): add(f'olivier{i}', olivier(1 + i * .12, i + 1), 22 + i * 3)
for i in range(3): add(f'chene{i}', chene(1 + i * .1, i + 20), 26 + i * 3)
for i in range(2): add(f'cypres{i}', cypres(1 + i * .15, i + 30), 30 + i * 5)
for i in range(2): add(f'pin{i}', pin(1 + i * .12, i + 40), 25 + i * 3)
for i in range(2): add(f'sapin{i}', sapin(1 + i * .15, i + 50), 27 + i * 4)
for i in range(2): add(f'palmier{i}', palmier(1 + i * .1, i + 60), 32 + i * 3)
for i in range(2): add(f'buisson{i}', buisson(1 + i * .2, i + 70), 9 + i * 2)
add('fleurs', fleurs(), 5); add('touffe', touffe(), 4)
add('rocher', rocher(1, 10), 12); add('rocher2', rocher(1.3, 11), 15); add('rocher_mousse', rocher(1.2, 13, mousse=True), 14)
add('rocher_gris', rocher(1.2, 14, ('caveD', 'cave', 'caveH', 'caveH')), 14)
add('maison0', maison(0), 21); add('maison1', maison(1), 21); add('moulin', [moulin(f) for f in range(4)], 32)
add('puits', puits(), 14); add('foin', foin(), 10); add('cloture', cloture(), 8); add('amphores', amphores(), 9); add('mouton', [mouton(f) for f in range(3)], 9); add('etal', etal(), 16)
add('souche', souche(), 6); add('champignons', champignons(), 6); add('sanctuaire', sanctuaire(), 21)
add('torche', [torche(f) for f in range(3)], 12); add('cristal', cristal(0), 16); add('cristal2', cristal(1, 1.2), 20); add('stalagmite', stalagmite(0), 20); add('stalagmite2', stalagmite(0, 1.4), 28)
add('roche_lave', [roche_lave(f) for f in range(3)], 12); add('roche_lave2', [roche_lave(f, 1.4) for f in range(3)], 16); add('obsidienne', obsidienne(), 22); add('cheminee', [cheminee(f) for f in range(3)], 7)
add('colonne_brisee', colonne_brisee(), 20); add('rocher_mer', [rocher_mer(f) for f in range(3)], 10); add('barque', [barque(f) for f in range(2)], 17); add('poteau', poteau(), 11); add('mouette', [mouette(f) for f in range(2)], 4)
add('colonne', colonne(), 32); add('statue', statue(), 28); add('temple_ciel', temple_ciel(), 30); add('nuage_sol', nuage_sol(0), 10); add('nuage_sol2', nuage_sol(1), 8); add('colombe', [colombe(f) for f in range(2)], 4)
add('brasero', [brasero(f) for f in range(3)], 19); add('cranes', cranes(), 6); add('feu_follet', [feu_follet(f) for f in range(3)], 7); add('charon', [charon(f) for f in range(2)], 20)
add('stalagmite_v', stalagmite(1), 21); add('stalagmite_v2', stalagmite(1, 1.4), 29)

# empaquetage (rangées de 512 px)
items = [(n, i, im.im if hasattr(im, 'im') else im) for n, (fr, h) in REG.items() for i, im in enumerate(fr)]
x = y = rh = 0; Wsh = 512; pos = {}
for n, i, im in items:
    if x + im.width > Wsh: x = 0; y += rh + 1; rh = 0
    pos[(n, i)] = (x, y, im.width, im.height); x += im.width + 1; rh = max(rh, im.height)
sheet = Image.new('RGBA', (Wsh, y + rh + 1))
for n, i, im in items: sheet.alpha_composite(im, pos[(n, i)][:2])
sheet.save('out/route.png')
json.dump({n: {'f': [list(pos[(n, i)]) for i in range(len(fr))], 'h': h} for n, (fr, h) in REG.items()}, open('out/route.json', 'w'), separators=(',', ':'))
prev = Image.new('RGBA', sheet.size, (150, 200, 120, 255)); prev.alpha_composite(sheet); prev.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('/tmp/sheet2.png')
print(len(REG), 'sprites', sheet.size)
