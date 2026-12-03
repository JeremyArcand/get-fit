"""Île flottante isométrique (tuiles 2:1) + bâtiments en volume. `python3 iso.py` → out/iso/ (+ positions.json)
Projection : écran x = OX + (X - Y), y = OY + (X + Y)/2 - Z. Une tuile = 16 unités (losange 32×16)."""
import os, math, random, json
from PIL import Image, ImageDraw
os.makedirs('out/iso', exist_ok=True)
from sprites import P

P.update({
 'grass': (118, 168, 72), 'grass2': (104, 154, 64), 'grassH': (156, 196, 96), 'grassS': (78, 116, 50),
 'dirt': (150, 104, 66), 'dirtS': (112, 74, 44), 'rock': (150, 124, 104), 'rockS': (112, 90, 76), 'rockD': (84, 66, 58), 'rockH': (180, 154, 128),
 'sand': (232, 210, 160), 'sandS': (206, 180, 128), 'sandH': (246, 232, 196),
 'water': (88, 164, 214), 'waterS': (62, 128, 184), 'waterH': (196, 232, 250),
 'marble': (238, 232, 220), 'marbleS': (196, 186, 170), 'marbleD': (160, 148, 132), 'marbleH': (252, 250, 244),
 'stone': (176, 166, 150), 'stoneS': (138, 128, 114), 'stoneD': (106, 98, 88), 'stoneH': (208, 200, 186),
 'tile': (198, 92, 56), 'tileS': (156, 64, 40), 'tileD': (120, 46, 30), 'tileH': (230, 136, 90),
 'thatch': (206, 172, 92), 'thatchS': (164, 130, 60), 'thatchD': (126, 98, 44),
 'bro': (200, 136, 56), 'broS': (150, 96, 36), 'broD': (110, 68, 26), 'broH': (240, 190, 100),
 'blue': (52, 112, 190), 'blueS': (36, 82, 150), 'blueD': (26, 58, 110), 'blueH': (110, 168, 230),
 'wood': (132, 88, 48), 'woodS': (98, 62, 32), 'woodD': (70, 44, 22), 'woodH': (170, 120, 66),
 'leaf': (86, 140, 62), 'leafS': (60, 108, 46), 'leafH': (128, 178, 84), 'trunk': (110, 76, 46),
 'out': (34, 26, 22), 'dark': (46, 36, 30), 'fire': (250, 140, 50), 'fireH': (255, 220, 110), 'gold': (232, 180, 56), 'goldH': (255, 230, 130),
 'red': (190, 56, 40), 'redS': (140, 36, 26), 'awnW': (244, 236, 218), 'track': (196, 92, 60), 'trackS': (160, 70, 44), 'line': (250, 246, 236),
 'flowR': (236, 96, 96), 'flowY': (252, 216, 92), 'flowW': (252, 248, 240), 'smoke': (170, 162, 154), 'smokeH': (210, 204, 198),
 'skin': (230, 176, 126), 'cloth': (196, 52, 40), 'crest': (60, 120, 220), 'helm': (220, 160, 60), 'shield': (210, 150, 50),
})

T = 16
G = 15                    # grille 15×15
OX, OY = G * T + 24, 40   # origine écran de la tuile (0,0)
W, H = 2 * G * T + 48, int(2 * G * T * .6) + 360

class C:
    def __init__(s, w=W, h=H):
        s.im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def c(s, k): return P[k] + (255,)
    def poly(s, pts, k): s.d.polygon([pr(*p) for p in pts], fill=s.c(k))
    def spoly(s, pts, k): s.d.polygon(pts, fill=s.c(k))
    def line(s, a, b, k, w=1): s.d.line([pr(*a), pr(*b)], fill=s.c(k), width=w)
    def px(s, x, y, k):
        if 0 <= x < s.im.width and 0 <= y < s.im.height: s.im.putpixel((int(x), int(y)), s.c(k))
    def wpx(s, X, Y, Z, k): x, y = pr(X, Y, Z); s.px(round(x), round(y), k)

YR, ZS = .6, .85   # caméra plus haute : losanges moins écrasés, hauteurs un peu réduites
def pr(X, Y, Z=0): return (OX + (X - Y), OY + (X + Y) * YR - Z * ZS)

def box(s, x, y, z, w, d, h, top, left, right):
    s.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], right)
    s.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], left)
    s.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], top)

def M(k):  # (top, gauche, droite) d'une matière
    return {'marble': ('marbleH', 'marble', 'marbleS'), 'stone': ('stoneH', 'stone', 'stoneS'), 'tile': ('tileH', 'tile', 'tileS'),
            'wood': ('woodH', 'wood', 'woodS'), 'bro': ('broH', 'bro', 'broS'), 'blue': ('blueH', 'blue', 'blueS'), 'sand': ('sandH', 'sand', 'sandS'),
            'thatch': ('thatch', 'thatchS', 'thatchD'), 'dark': ('dark', 'dark', 'dark'), 'gold': ('goldH', 'gold', 'bro')}[k]

def bx(s, x, y, z, w, d, h, m): box(s, x, y, z, w, d, h, *M(m))

def roof_x(s, x, y, z, w, d, rh, m, gable='marble'):
    """toit à deux pentes, faîte parallèle à X ; pignon visible sur la face +X"""
    t, l, r = M(m)
    s.poly([(x, y, z), (x + w, y, z), (x + w, y + d / 2, z + rh), (x, y + d / 2, z + rh)], t)
    s.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d / 2, z + rh)], M(gable)[2])
    s.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d / 2, z + rh), (x, y + d / 2, z + rh)], l)
    for k in range(2, int(w), 3): s.line((x + k, y + d, z), (x + k, y + d / 2, z + rh), r)

def roof_y(s, x, y, z, w, d, rh, m, gable='marble'):
    """faîte parallèle à Y ; pignon (fronton) sur la face +Y, face au joueur"""
    t, l, r = M(m)
    s.poly([(x, y, z), (x, y + d, z), (x + w / 2, y + d, z + rh), (x + w / 2, y, z + rh)], t)
    s.poly([(x, y + d, z), (x + w, y + d, z), (x + w / 2, y + d, z + rh)], M(gable)[1])
    s.poly([(x + w, y, z), (x + w, y + d, z), (x + w / 2, y + d, z + rh), (x + w / 2, y, z + rh)], r)
    for k in range(2, int(d), 3): s.line((x + w, y + k, z), (x + w / 2, y + k, z + rh), M(m)[2] if m != 'tile' else 'tileD')

def col(s, x, y, z, h, m='marble', r=1.5):
    bx(s, x - r, y - r, z, 2 * r, 2 * r, h, m)

def outline(im, k='out'):
    a = im.load(); w, h = im.size; add = []
    for y in range(h):
        for x in range(w):
            if a[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and a[nx, ny][3] > 200: add.append((x, y)); break
    for x, y in add: a[x, y] = P[k] + (255,)

def ell_ring(s, cx, cy, z, r, k, fill=True):
    pts = [pr(cx + r * math.cos(t), cy + r * math.sin(t), z) for t in [i * 2 * math.pi / 64 for i in range(64)]]
    s.spoly(pts, k)

def cylinder(s, cx, cy, z, r, h, left, right, top):
    for zz in range(int(z), int(z + h)):
        pts = [pr(cx + r * math.cos(t), cy + r * math.sin(t), zz) for t in [i * 2 * math.pi / 64 for i in range(64)]]
        s.spoly(pts, left)
    # assombrir la moitié droite
    for zz in range(int(z), int(z + h)):
        pts = [pr(cx + r * math.cos(t), cy + r * math.sin(t), zz) for t in [-math.pi / 4 + i * math.pi / 2 / 16 for i in range(17)]]
        pts += [pr(cx, cy, zz)]
        s.spoly(pts, right)
    ell_ring(s, cx, cy, z + h, r, top)

# ---------------- île ----------------
random.seed(11)
CEN = (G - 1) / 2
def inside(i, j):
    d = math.hypot(i - CEN, j - CEN)
    a = math.atan2(j - CEN, i - CEN)
    return d < 7.0 + .5 * math.sin(a * 3 + 1) + .35 * math.sin(a * 5)
MASK = {(i, j) for i in range(G) for j in range(G) if inside(i, j)}

SAND, WATER = set(), set()
PLAZA = {(i, j) for i in (6, 7, 8) for j in (6, 7, 8)}
def chemin(a, b):
    (i, j), (k, l) = a, b
    while (i, j) != (k, l):
        SAND.add((i, j))
        if i != k: i += 1 if k > i else -1
        elif j != l: j += 1 if l > j else -1
    SAND.add((k, l))

# bâtiments : (id, i0, j0, ni, nj, porte)
BATS = {'temple': (4, 3, 3, 3, (5, 6)), 'bibliotheque': (2, 8, 3, 3, (5, 9)), 'colisee': (9, 3, 3, 3, (10, 6)),
        'forge': (5, 11, 3, 3, (6, 10)), 'stade': (11, 7, 3, 3, (10, 8)), 'agora': (8, 10, 3, 3, (9, 9))}
for k, (i0, j0, ni, nj, door) in BATS.items(): chemin((7, 7), door)
SAND |= PLAZA
WATER = {(12, 11), (13, 11), (12, 12)} & MASK
FOOT = {(i, j) for (i0, j0, ni, nj, _) in BATS.values() for i in range(i0, i0 + ni) for j in range(j0, j0 + nj)}

def depth(i, j):
    u = abs(i - j) / 10.5
    return 14 + 112 * max(0, 1 - u) ** 1.6 + 9 * math.sin(i * 1.9 + j * 1.3) + 7 * math.sin(i * 3.7 - j * 2.1) + 6 * math.sin(i * 5.3 + j * 4.1)

def face_band(s, pts_fn, z0, z1, k):
    s.poly(pts_fn(z0, z1), k)

def island():
    s = C()
    # cône rocheux : couches empilées, de la pointe vers le haut
    ccx = ccy = CEN * T + T / 2; NL = 64; Dm = 250
    def Rr(a): return (7.0 + .5 * math.sin(a * 3 + 1) + .35 * math.sin(a * 5)) * T * .97
    for k in range(NL, -1, -1):
        t = k / NL; z = -9 - Dm * t; sc = max(.015, (1 - t) ** .75 * (1 - .25 * t))
        pts = []; mid = []; dark = []
        for n in range(96):
            a = n * 2 * math.pi / 96
            r = Rr(a) * sc * (1 + .07 * math.sin(a * 7 + k * .9) + .05 * math.sin(a * 13 - k * 1.7))
            p = pr(ccx + r * math.cos(a), ccy + r * math.sin(a), z); pts.append(p)
            aa = ((a + math.pi) % (2 * math.pi)) - math.pi
            if -1.0 <= aa <= 1.25: mid.append(p)
            if -2.6 <= aa <= .1: dark.append(p)
        band = (k // 7) % 3
        L = (('rockH', 'rock', 'rockS'), ('rock', 'rockS', 'rockD'), ('rockH', 'rock', 'rockS'))[band]
        s.spoly(pts, L[0])
        if len(mid) > 2: s.spoly(mid + [pr(ccx, ccy, z)], L[1])
        if len(dark) > 2: s.spoly(dark + [pr(ccx, ccy, z)], L[2])
    for _ in range(300):
        x, y = random.randrange(W), random.randrange(H)
        if s.im.getpixel((x, y))[3] and s.im.getpixel((x, y))[:3] in (P['rock'], P['rockS'], P['rockH']): s.px(x, y, random.choice(('rockD', 'rockS', 'rockH')))
    order = sorted(MASK, key=lambda t: (t[0] + t[1], t[0]))
    for (i, j) in order:
        x, y = i * T, j * T
        for (za, zb, kl, kr) in ((0, -3, 'grassS', 'grassS'), (-3, -9, 'dirt', 'dirtS'), (-9, -12, 'dirtS', 'rockD')):
            s.poly([(x + T, y, zb), (x + T, y + T, zb), (x + T, y + T, za), (x + T, y, za)], kr)
            s.poly([(x, y + T, zb), (x + T, y + T, zb), (x + T, y + T, za), (x, y + T, za)], kl)
        # dessus
        if (i, j) in WATER: k = 'water'
        elif (i, j) in SAND: k = 'sand'
        else: k = 'grass' if (i * 7 + j * 3) % 5 else 'grass2'
        s.poly([(x, y, 0), (x + T, y, 0), (x + T, y + T, 0), (x, y + T, 0)], k)
        if k in ('grass', 'grass2'):
            for _ in range(5):
                s.wpx(x + random.randrange(1, T), y + random.randrange(1, T), 0, random.choice(('grassH', 'grassS', 'grassH')))
            if random.random() < .35 and (i, j) not in FOOT:
                s.wpx(x + random.randrange(3, T - 2), y + random.randrange(3, T - 2), 0, random.choice(('flowR', 'flowY', 'flowW')))
        elif k == 'sand':
            for _ in range(4): s.wpx(x + random.randrange(1, T), y + random.randrange(1, T), 0, random.choice(('sandS', 'sandH')))
        else:
            s.line((x + 4, y + 6, 0), (x + 9, y + 6, 0), 'waterH')
    # bordures de sable (liseré)
    for (i, j) in SAND:
        x, y = i * T, j * T
        for (di, dj, a, b) in ((0, -1, (x, y), (x + T, y)), (-1, 0, (x, y), (x, y + T))):
            if (i + di, j + dj) not in SAND and (i + di, j + dj) in MASK: s.line(a + (0,), b + (0,), 'sandS')
    for n in range(30):
        a = -math.pi * .2 + n * math.pi * .9 / 29; r = (7.0 + .5 * math.sin(a * 3 + 1) + .35 * math.sin(a * 5)) * T * .96
        X, Y = CEN * T + T / 2 + r * math.cos(a), CEN * T + T / 2 + r * math.sin(a)
        L = 6 + (n * 7) % 13
        for k in range(L): s.wpx(X + math.sin(k / 3) * 1.5, Y, -14 - k, 'woodS')
    for (a, z) in ((.5, -70), (1.3, -120), (.1, -60), (.9, -190), (1.6, -60)):
        t = (-z - 9) / 250; r = (1 - t) ** .75 * (1 - .25 * t) * 7 * T * .95
        X, Y = CEN * T + T / 2 + r * math.cos(a), CEN * T + T / 2 + r * math.sin(a)
        sx, sy = pr(X, Y, z); sx, sy = round(sx), round(sy)
        s.spoly([(sx - 3, sy), (sx, sy - 8), (sx + 3, sy)], 'water'); s.px(sx, sy - 6, 'waterH'); s.spoly([(sx + 2, sy), (sx + 4, sy - 5), (sx + 6, sy)], 'water')
    # cascade depuis l'étang
    x, y = 13 * T + T, 11 * T
    for zz in range(-2, -240, -1):
        a = max(0, 1 - (-zz) / 240) ** .7
        for t in range(0, T - 4):
            X, Y = x, y + 2 + t
            px, py = pr(X, Y, zz)
            c = P['waterH'] if (t + zz // 3) % 6 == 0 else P['water']
            ix, iy = round(px), round(py)
            if 0 <= ix < W and 0 <= iy < H: s.im.putpixel((ix, iy), c + (int(255 * a),))
    # rochers flottants
    for (X, Y, r) in ():
        cx, cy = pr(X, Y, -60)
        s.spoly([(cx - r, cy), (cx + r, cy), (cx + 1, cy + r * 2.4)], 'rockS'); s.spoly([(cx - r, cy), (cx, cy - r / 2), (cx + r, cy), (cx, cy + r / 2)], 'grass')
    return s

def tree(s, i, j, big=1.0):
    X, Y = i * T + 8, j * T + 8
    bx(s, X - 1, Y - 1, 0, 2, 2, 7 * big, 'wood')
    cx, cy = pr(X, Y, 11 * big); r = 7 * big
    s.d.ellipse([cx - r, cy - r * .9, cx + r, cy + r * .9], fill=s.c('leafS'))
    s.d.ellipse([cx - r + 1, cy - r * .9, cx + r - 2, cy + r * .6], fill=s.c('leaf'))
    s.d.ellipse([cx - r + 3, cy - r * .8, cx + 1, cy - 1], fill=s.c('leafH'))

TREES = [(1, 6, 1), (1, 7, .8), (3, 2, 1), (7, 1, .9), (8, 2, .8), (13, 4, 1), (14, 6, .8), (2, 12, .9), (4, 14, 1), (13, 9, .8), (11, 13, 1), (8, 14, .9), (1, 9, .8), (2, 4, .7), (3, 6, .8), (12, 14, .8), (14, 8, .9)]

# ---------------- bâtiments ----------------
def temple(s, i0, j0):
    x, y = i0 * T + 2, j0 * T + 2; w = d = 3 * T - 4
    bx(s, x, y, 0, w, d, 2, 'marble'); bx(s, x + 2, y + 2, 2, w - 4, d - 4, 2, 'marble'); bx(s, x + 4, y + 4, 4, w - 8, d - 8, 2, 'marble')
    xs = [x + 6 + k * (w - 12) / 4 for k in range(5)]; ys = [y + 6 + k * (d - 12) / 4 for k in range(5)]
    for cx in xs[:-1]: col(s, cx, y + 6, 6, 22)
    for cy in ys[1:-1]: col(s, x + 6, cy, 6, 22)
    bx(s, x + 9, y + 9, 6, w - 18, d - 18, 22, 'stone')
    for cx in xs: col(s, cx, y + d - 6, 6, 22)
    for cy in ys[:-1]: col(s, x + w - 6, cy, 6, 22)
    # porte dorée sur la face avant
    s.poly([(x + w / 2 - 4, y + d - 9, 6), (x + w / 2 + 4, y + d - 9, 6), (x + w / 2 + 4, y + d - 9, 20), (x + w / 2 - 4, y + d - 9, 20)], 'gold')
    bx(s, x + 3, y + 3, 28, w - 6, d - 6, 4, 'marble')
    s.line((x + 3, y + d - 3, 30), (x + w - 3, y + d - 3, 30), 'blue')
    roof_y(s, x + 3, y + 3, 32, w - 6, d - 6, 13, 'tile', 'marble')
    cx, cy = pr(x + w / 2, y + d - 3, 37); s.d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=s.c('gold'))

def bibliotheque(s, i0, j0):
    x, y = i0 * T + 3, j0 * T + 3; w = d = 3 * T - 6
    bx(s, x - 1, y - 1, 0, w + 2, d + 2, 3, 'marble')
    bx(s, x + 2, y + 2, 3, w - 4, d - 4, 20, 'marble')
    for k in range(5):
        cy = y + 4 + k * (d - 8) / 4; col(s, x + w - 2, cy, 3, 20)
        cx = x + 4 + k * (w - 8) / 4; col(s, cx, y + d - 2, 3, 20)
    s.poly([(x + w / 2 - 4, y + d - 2, 3), (x + w / 2 + 4, y + d - 2, 3), (x + w / 2 + 4, y + d - 2, 15), (x + w / 2 - 4, y + d - 2, 15)], 'dark')
    s.poly([(x + w / 2 - 3, y + d - 2, 3), (x + w / 2 + 3, y + d - 2, 3), (x + w / 2 + 3, y + d - 2, 13), (x + w / 2 - 3, y + d - 2, 13)], 'gold')
    bx(s, x, y, 23, w, d, 3, 'blue')
    bx(s, x + 5, y + 5, 26, w - 10, d - 10, 13, 'marble')
    for k in range(3):
        cy = y + 9 + k * (d - 18) / 2
        s.poly([(x + w - 5, cy - 2, 28), (x + w - 5, cy + 2, 28), (x + w - 5, cy + 2, 36), (x + w - 5, cy - 2, 36)], 'blueD')
        cx = x + 9 + k * (w - 18) / 2
        s.poly([(cx - 2, y + d - 5, 28), (cx + 2, y + d - 5, 28), (cx + 2, y + d - 5, 36), (cx - 2, y + d - 5, 36)], 'blueD')
    roof_y(s, x + 4, y + 4, 39, w - 8, d - 8, 11, 'blue', 'marble')
    cx, cy = pr(x + w / 2, y + d - 4, 43); s.d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=s.c('gold')); s.px(cx - 1, cy - 1, 'out'); s.px(cx + 1, cy - 1, 'out')

def forge(s, i0, j0, lv):
    x, y = i0 * T + 6, j0 * T + 6; w, d = 2 * T + 2, 2 * T
    if lv == 1:
        bx(s, x, y, 0, w, d, 16, 'wood')
        for z in range(3, 16, 4): s.line((x, y + d, z), (x + w, y + d, z), 'woodS'); s.line((x + w, y, z), (x + w, y + d, z), 'woodD')
        roof_x(s, x - 2, y - 2, 16, w + 4, d + 4, 12, 'thatch', 'wood')
        chim = None
    elif lv == 2:
        bx(s, x, y, 0, w, d, 18, 'stone')
        for z in range(4, 18, 5): s.line((x, y + d, z), (x + w, y + d, z), 'stoneS'); s.line((x + w, y, z), (x + w, y + d, z), 'stoneD')
        bx(s, x + 4, y + 4, 18, 7, 7, 20, 'stone')
        roof_x(s, x - 2, y - 2, 18, w + 4, d + 4, 12, 'tile', 'stone')
        bx(s, x + 4, y + 4, 30, 7, 7, 10, 'stone')
    else:
        bx(s, x - 2, y - 2, 0, w + 4, d + 4, 22, 'stone')
        bx(s, x - 2, y - 2, 22, w + 4, d + 4, 3, 'bro')
        bx(s, x + 3, y + 3, 25, 9, 9, 22, 'bro')
        roof_x(s, x - 3, y - 3, 25, w + 6, d + 6, 13, 'bro', 'stone')
        bx(s, x + 3, y + 3, 34, 9, 9, 14, 'bro')
    # foyer
    s.poly([(x + 8, y + d, 0), (x + 18, y + d, 0), (x + 18, y + d, 10), (x + 8, y + d, 10)], 'dark')
    s.poly([(x + 9, y + d, 0), (x + 17, y + d, 0), (x + 17, y + d, 8), (x + 9, y + d, 8)], 'fire')
    s.poly([(x + 11, y + d, 0), (x + 15, y + d, 0), (x + 15, y + d, 5), (x + 11, y + d, 5)], 'fireH')
    # enclume
    bx(s, x + w + 4, y + d - 10, 0, 4, 4, 4, 'stone'); bx(s, x + w + 2, y + d - 11, 4, 8, 6, 3, 'stone')
    zt = {1: 30, 2: 42, 3: 50}[lv]; sx, sy = pr(x + 8, y + 8, zt)
    for k, (dx, dy, r) in enumerate(((0, 0, 2), (2, -5, 3))):
        s.d.ellipse([sx + dx - r, sy + dy - r, sx + dx + r, sy + dy + r], fill=s.c('smoke' if k == 0 else 'smokeH'))

def stade(s, i0, j0):
    cx, cy = i0 * T + 24, j0 * T + 24
    ell_ring(s, cx, cy, 0, 23, 'trackS'); ell_ring(s, cx, cy, 1, 22, 'track')
    ell_ring(s, cx, cy, 1, 15, 'line'); ell_ring(s, cx, cy, 1, 14, 'grass'); ell_ring(s, cx, cy, 1, 9, 'grassH') if False else None
    for r in (18.5,):
        pts = [pr(cx + r * math.cos(t), cy + r * math.sin(t), 1) for t in [i * 2 * math.pi / 64 for i in range(65)]]
        s.d.line(pts, fill=s.c('line'))
    # gradins à l'arrière
    for k in range(3):
        bx(s, cx - 24 + k * 3, cy - 26 + k * 3, 0, 6, 46 - 6 * k, 6 + 4 * (2 - k), 'stone') if False else None
    bx(s, cx - 14, cy - 27, 0, 28, 5, 7, 'marble'); bx(s, cx - 14, cy - 22, 0, 28, 3, 3, 'marble')
    for k, c in enumerate(('blue', 'red', 'blue')):
        X, Y = cx - 14 + k * 14, cy - 27
        s.line((X, Y, 8), (X, Y, 20), 'wood'); s.poly([(X, Y, 20), (X + 6, Y, 18), (X, Y, 16)], c)

def agora(s, i0, j0):
    x, y = i0 * T + 2, j0 * T + 2; w, d = 3 * T - 4, 2 * T - 2
    bx(s, x, y, 0, w, d, 2, 'marble')
    bx(s, x + 2, y + 2, 2, w - 4, 8, 16, 'stone')
    for k in range(7):
        col(s, x + 4 + k * (w - 8) / 6, y + d - 4, 2, 16)
    for k in range(3): col(s, x + w - 4, y + 6 + k * (d - 10) / 2, 2, 16)
    bx(s, x, y, 18, w, d, 2, 'marble')
    roof_x(s, x - 1, y - 1, 20, w + 2, d + 2, 9, 'tile', 'marble')
    # étals devant
    for k, (X, c) in enumerate(((x + 6, 'red'), (x + 26, 'blue'))):
        Y = y + d + 5
        bx(s, X, Y, 0, 12, 6, 5, 'wood')
        s.poly([(X - 1, Y - 1, 12), (X + 13, Y - 1, 12), (X + 13, Y + 8, 8), (X - 1, Y + 8, 8)], c)
        for t in range(0, 14, 4): s.line((X - 1 + t, Y + 8, 8), (X - 1 + t, Y - 1, 12), 'awnW')
        for t in range(3):
            px, py = pr(X + 2 + t * 4, Y + 3, 6); s.d.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=s.c(('fire', 'leafH', 'goldH')[t]))

def colisee(s, i0, j0):
    cx, cy = i0 * T + 24, j0 * T + 24; R, Hh = 23, 22
    cylinder(s, cx, cy, 0, R, Hh, 'stone', 'stoneS', 'stoneH')
    ell_ring(s, cx, cy, Hh, R - 4, 'stoneS'); ell_ring(s, cx, cy, Hh - 12, R - 6, 'sand')
    # mur intérieur (arrière) visible
    pts = [pr(cx + (R - 4) * math.cos(t), cy + (R - 4) * math.sin(t), Hh) for t in [math.pi * .75 + i * math.pi / 32 for i in range(33)]]
    pts += [pr(cx + (R - 6) * math.cos(t), cy + (R - 6) * math.sin(t), Hh - 12) for t in [math.pi * 1.75 - i * math.pi / 32 for i in range(33)]]
    s.spoly(pts, 'stoneS')
    ell_ring(s, cx, cy, Hh - 12, R - 7, 'sand'); ell_ring(s, cx, cy, Hh - 12, 9, 'sandS'); ell_ring(s, cx, cy, Hh - 12, 8, 'sand')
    # arcades sur la façade avant (deux étages)
    for tier, z0 in enumerate((3, 12)):
        for k in range(14):
            t = -math.pi / 4 + .25 + k * (math.pi - .5) / 13
            X, Y = cx + R * math.cos(t), cy + R * math.sin(t)
            sx, sy = pr(X, Y, z0)
            s.d.rectangle([sx - 1, sy - 6, sx + 1, sy], fill=s.c('dark'))
            s.px(sx, sy - 7, 'dark')
    # brèche en ruine à droite
    for (dx, dz) in ((0, 0), (2, -3), (4, -6)):
        t = -math.pi / 4 - .1 + dx * .08
    for k, c in enumerate(('red', 'blue', 'red')):
        t = math.pi * 1.1 + k * .5; X, Y = cx + R * math.cos(t), cy + R * math.sin(t)
        s.line((X, Y, Hh), (X, Y, Hh + 10), 'wood'); s.poly([(X, Y, Hh + 10), (X + 5, Y - 5, Hh + 9), (X, Y, Hh + 7)], c)


def d_colonne(s, X, Y):
    bx(s, X - 3, Y - 3, 0, 6, 6, 2, 'marble'); col(s, X, Y, 2, 20, 'marble', 1.5); bx(s, X - 3, Y - 3, 22, 6, 6, 2, 'marble')

def d_statue(s, X, Y):
    bx(s, X - 4, Y - 4, 0, 8, 8, 7, 'marble')
    cx, cy = pr(X, Y, 7); cx, cy = round(cx), round(cy)
    s.d.rectangle([cx - 2, cy - 12, cx + 2, cy - 1], fill=s.c('marbleH')); s.d.rectangle([cx + 1, cy - 12, cx + 2, cy - 1], fill=s.c('marbleS'))
    s.d.rectangle([cx - 2, cy - 16, cx + 1, cy - 13], fill=s.c('marbleH')); s.d.rectangle([cx - 2, cy - 18, cx + 1, cy - 16], fill=s.c('gold'))
    s.d.line([(cx + 4, cy - 20), (cx + 4, cy - 1)], fill=s.c('marbleS')); s.d.ellipse([cx - 6, cy - 11, cx - 1, cy - 5], fill=s.c('gold'))

def d_fontaine(s, X, Y):
    cylinder(s, X, Y, 0, 10, 4, 'marble', 'marbleS', 'marbleH'); ell_ring(s, X, Y, 4, 8, 'water')
    s.line((X - 4, Y - 1, 4), (X - 1, Y - 1, 4), 'waterH')
    cylinder(s, X, Y, 4, 1.5, 9, 'marble', 'marbleS', 'marbleH'); cylinder(s, X, Y, 13, 4, 2, 'marble', 'marbleS', 'marbleH'); ell_ring(s, X, Y, 15, 3, 'water')
    for (dx, dz) in ((-5, 12), (5, 12), (-7, 8), (7, 8)): s.wpx(X + dx, Y, dz, 'waterH')

def hero_mini(tier):
    im = Image.new('RGBA', (16, 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = lambda k: P[k] + (255,)
    tun = {1: 'awnW', 2: 'cloth', 3: 'cloth'}[tier]
    d.line([(13, 1), (13, 24)], fill=c('wood'))
    d.polygon([(12, 2), (13, 0), (14, 2)], fill=c('marbleH'))
    d.rectangle([5, 19, 6, 24], fill=c('skin')); d.rectangle([9, 19, 10, 24], fill=c('skin'))
    d.rectangle([4, 11, 11, 19], fill=c(tun)); d.rectangle([4, 11, 11, 14], fill=c('helm' if tier > 1 else tun))
    d.rectangle([5, 5, 10, 10], fill=c('skin')); d.rectangle([4, 3, 11, 7], fill=c('helm')); d.rectangle([5, 7, 6, 10], fill=c('helm'))
    d.rectangle([6, 0, 9, 3], fill=c('crest')); d.point((8, 8), fill=c('out'))
    d.ellipse([0, 11, 7, 19], fill=c('shield')); d.ellipse([2, 13, 5, 17], fill=c('goldH' if tier == 3 else 'broS'))
    if tier == 3: d.polygon([(11, 11), (14, 12), (13, 21), (11, 20)], fill=c('blueD'))
    outline(im); return im

if __name__ == '__main__':
    base = island()
    for (i, j, b) in TREES:
        if (i, j) in MASK and (i, j) not in FOOT and (i, j) not in SAND:
            tree(base, i, j, b)
    outline(base.im)
    bb = base.im.getbbox(); base.im = base.im.crop(bb); ox, oy = bb[0], bb[1]
    base.im.resize((base.im.width * 2, base.im.height * 2), Image.NEAREST).save('out/iso/ile.png')
    pos = {'ile': [base.im.width * 2, base.im.height * 2]}
    draws = {k: (lambda k: (lambda s: {'temple': temple, 'bibliotheque': bibliotheque, 'colisee': colisee, 'stade': stade, 'agora': agora}[k](s, BATS[k][0], BATS[k][1])))(k) for k in ('temple', 'bibliotheque', 'colisee', 'stade', 'agora')}
    for lv in (1, 2, 3): draws[f'forge{lv}'] = (lambda l: (lambda s: forge(s, BATS['forge'][0], BATS['forge'][1], l)))(lv)
    for k, f in draws.items():
        s = C(); f(s); outline(s.im); b = s.im.getbbox(); im = s.im.crop(b)
        im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(f'out/iso/{k}.png')
        key = 'forge' if k.startswith('forge') else k
        i0, j0 = BATS[key][0], BATS[key][1]
        pos[k] = [(b[0] - ox) * 2, (b[1] - oy) * 2, im.width * 2, im.height * 2, i0 + j0 + BATS[key][2]]
    def depthkey(X, Y): return round(X + Y)
    for k, f, X, Y in (('colonne', d_colonne, 5 * T - 3, 6 * T + 5), ('colonne2', d_colonne, 6 * T + 3, 6 * T + 5), ('statue', d_statue, 6 * T + 2, 8 * T + 12), ('fontaine', d_fontaine, 7.5 * T, 7.5 * T)):
        s = C(); f(s, X, Y); outline(s.im); b = s.im.getbbox(); im = s.im.crop(b)
        im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(f'out/iso/d_{k.rstrip("2")}.png')
        pos['d_' + k] = [(b[0] - ox) * 2, (b[1] - oy) * 2, im.width * 2, im.height * 2, depthkey(X, Y)]
    for k in [k for k in pos if k in BATS or k.startswith('forge')]:
        key = 'forge' if k.startswith('forge') else k; i0, j0, ni, nj, _ = BATS[key]
        pos[k][4] = depthkey((i0 + ni / 2) * T, (j0 + nj / 2) * T)
    hs = Image.new('RGBA', (48, 26))
    for t in (1, 2, 3): hs.alpha_composite(hero_mini(t), (16 * (t - 1), 0))
    hs.resize((96, 52), Image.NEAREST).save('out/iso/heros.png')
    HX, HY = 8 * T + 10, 8 * T + 2
    hx, hy = pr(HX, HY, 0); pos['heros'] = [round((hx - ox - 8) * 2), round((hy - oy - 25) * 2), 32, 52, depthkey(HX, HY)]
    json.dump(pos, open('out/iso/positions.json', 'w'), indent=1)
    print(json.dumps(pos))
