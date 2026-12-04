"""Île flottante isométrique (tuiles 2:1) + bâtiments en volume. `python3 iso.py` → out/iso/ (+ positions.json)
Projection : écran x = OX + (X - Y), y = OY + (X + Y)/2 - Z. Une tuile = 16 unités (losange 32×16)."""
import os, sys, math, random, json
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/iso3'
from PIL import Image, ImageDraw
os.makedirs(OUT, exist_ok=True)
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
G = 35                    # grille 35×35
OX, OY = G * T + 40, 40   # origine écran de la tuile (0,0)
W, H = 2 * G * T + 80, int(2 * G * T * .6) + 420

class Nul:
    def __getattr__(s, n): return lambda *a, **k: None
class C:
    """toile isométrique. En mode ruine (s.ruine = plafond(x, y)), tout ce qui dépasse le plafond est cassé
       et noté dans s.debris ; les dessins libres (s.d, s.px) sont ignorés."""
    def __init__(s, w=W, h=H):
        s.im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s.D = ImageDraw.Draw(s.im); s.d = s.D; s.ruine = None; s.debris = []
    def c(s, k): return P[k] + (255,)
    def casser(s, pts, k):
        """applique le plafond à un polygone monde ; renvoie les points ou None"""
        if not s.ruine: return pts
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); cap = s.ruine(cx, cy)
        if min(p[2] for p in pts) >= cap - .3: return None
        return [(p[0], p[1], min(p[2], cap)) for p in pts]
    def poly(s, pts, k):
        pts = s.casser(pts, k)
        if pts: s.D.polygon([pr(*p) for p in pts], fill=s.c(k))
    def spoly(s, pts, k): s.D.polygon(pts, fill=s.c(k))
    def line(s, a, b, k, w=1):
        r = s.casser([a, b], k)
        if r: s.D.line([pr(*r[0]), pr(*r[1])], fill=s.c(k), width=w)
    def px(s, x, y, k, force=False):
        if s.ruine and not force: return
        if 0 <= x < s.im.width and 0 <= y < s.im.height: s.im.putpixel((int(x), int(y)), s.c(k))
    def wpx(s, X, Y, Z, k):
        if s.ruine and Z > s.ruine(X, Y): return
        x, y = pr(X, Y, Z); s.px(round(x), round(y), k, True)
    def ruiner(s, plafond): s.ruine = plafond; s.d = Nul()

YR, ZS = .6, .85   # caméra plus haute : losanges moins écrasés, hauteurs un peu réduites
def pr(X, Y, Z=0): return (OX + (X - Y), OY + (X + Y) * YR - Z * ZS)

P.update({'marbleJ': (222, 214, 200), 'marbleSJ': (178, 166, 150), 'stoneJ': (158, 148, 132), 'stoneSJ': (122, 112, 100),
 'woodJ': (112, 74, 40), 'woodSJ': (82, 52, 26), 'tileJ': (176, 76, 46), 'tileSJ': (138, 54, 34), 'blueJ': (44, 96, 170), 'blueSJ': (30, 70, 130),
 'thatchJ': (186, 150, 74), 'thatchSJ': (146, 112, 50), 'broJ': (176, 116, 44), 'broSJ': (130, 82, 30), 'ao': (60, 50, 44)})
JOINT = {'marble': 'marbleJ', 'marbleS': 'marbleSJ', 'stone': 'stoneJ', 'stoneS': 'stoneSJ', 'wood': 'woodJ', 'woodS': 'woodSJ',
         'tile': 'tileJ', 'tileS': 'tileSJ', 'tileH': 'tile', 'blue': 'blueJ', 'blueS': 'blueSJ', 'blueH': 'blue', 'thatch': 'thatchJ', 'thatchS': 'thatchSJ',
         'thatchD': 'woodS', 'bro': 'broJ', 'broS': 'broSJ', 'broH': 'bro'}
def box_brut(s, x, y, z, w, d, h, top, left, right):
    s.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], right)
    s.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], left)
    s.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], top)
    # appareil de pierre / planches sur les grandes faces
    for (face, cl, L) in (('g', left, w), ('d', right, d)):
        j = JOINT.get(cl)
        if not j or h < 7 or L < 9: continue
        bois = cl.startswith('wood')
        if bois:
            for t in range(3, int(L), 3):
                a = (x + t, y + d, z) if face == 'g' else (x + w, y + t, z); b = (a[0], a[1], z + h)
                s.line(a, b, j)
            continue
        for k, zz in enumerate(range(int(z) + 4, int(z + h) - 1, 4)):
            a, b = ((x, y + d, zz), (x + w, y + d, zz)) if face == 'g' else ((x + w, y, zz), (x + w, y + d, zz))
            s.line(a, b, j)
            for t in range(3 if k % 2 else 6, int(L) - 1, 6):
                p0 = (x + t, y + d, zz) if face == 'g' else (x + w, y + t, zz)
                s.line(p0, (p0[0], p0[1], min(z + h, zz + 4)), j)
        if z == 0:
            a, b = ((x, y + d, .4), (x + w, y + d, .4)) if face == 'g' else ((x + w, y, .4), (x + w, y + d, .4))
            s.line(a, b, JOINT.get(j, j) if False else ('stoneSJ' if 'marble' in cl else 'ao'))
def box(s, x, y, z, w, d, h, top, left, right):
    if not s.ruine: return box_brut(s, x, y, z, w, d, h, top, left, right)
    # ruine : bloc découpé en cellules de ~5 unités, chacune cassée à sa hauteur
    nx, ny = max(1, round(w / 5)), max(1, round(d / 5)); cw, cd = w / nx, d / ny
    cells = sorted(((x + a * cw, y + b * cd) for a in range(nx) for b in range(ny)), key=lambda c: c[0] + c[1])
    for (X, Y) in cells:
        cap = s.ruine(X + cw / 2, Y + cd / 2)
        if z >= cap - .3: s.debris.append((X + cw / 2, Y + cd / 2, left)); continue
        hh = min(h, cap - z); r0 = s.ruine; s.ruine = None
        box_brut(s, X, Y, z, cw, cd, hh, top, left, right); s.ruine = r0
        if hh < h:
            s.debris.append((X + cw / 2, Y + cd / 2, left))
            rr = random.Random(int(X * 7 + Y * 13 + z))
            for _ in range(int(cw * cd / 6) + 1): s.wpx(X + rr.uniform(.5, cw - .5), Y + rr.uniform(.5, cd - .5), z + hh, rr.choice((left, right, top)))

def M(k):  # (top, gauche, droite) d'une matière
    return {'marble': ('marbleH', 'marble', 'marbleS'), 'stone': ('stoneH', 'stone', 'stoneS'), 'tile': ('tileH', 'tile', 'tileS'),
            'wood': ('woodH', 'wood', 'woodS'), 'bro': ('broH', 'bro', 'broS'), 'blue': ('blueH', 'blue', 'blueS'), 'sand': ('sandH', 'sand', 'sandS'),
            'thatch': ('thatch', 'thatchS', 'thatchD'), 'dark': ('dark', 'dark', 'dark'), 'gold': ('goldH', 'gold', 'bro'), 'stoneS': ('stone', 'stoneS', 'stoneD')}[k]

def bx(s, x, y, z, w, d, h, m): box(s, x, y, z, w, d, h, *M(m))

def tuiles(s, A, B, Cc, Dd, k, n):
    """rangées de tuiles sur un pan (A-B = égout, D-C = faîte)"""
    j = JOINT.get(k, k)
    for q in range(1, n):
        u = q / n; p = [A[i] + (Dd[i] - A[i]) * u for i in range(3)]; p2 = [B[i] + (Cc[i] - B[i]) * u for i in range(3)]
        s.line(tuple(p), tuple(p2), j)
def roof_x(s, x, y, z, w, d, rh, m, gable='marble'):
    """toit à deux pentes, faîte parallèle à X ; pignon visible sur la face +X"""
    if s.ruine:
        for k in range(6): s.debris.append((x + w * (k + .5) / 6, y + d * (.2 + .6 * (k % 2)), M(m)[1]))
        return
    t, l, r = M(m)
    s.poly([(x, y, z), (x + w, y, z), (x + w, y + d / 2, z + rh), (x, y + d / 2, z + rh)], t)
    s.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d / 2, z + rh)], M(gable)[2])
    s.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d / 2, z + rh), (x, y + d / 2, z + rh)], l)
    for k in range(2, int(w), 3): s.line((x + k, y + d, z), (x + k, y + d / 2, z + rh), r)
    if m in ('tile', 'blue', 'bro', 'thatch'):
        tuiles(s, (x, y + d, z), (x + w, y + d, z), (x + w, y + d / 2, z + rh), (x, y + d / 2, z + rh), l, max(2, int(rh / 3)))
        tuiles(s, (x, y, z), (x + w, y, z), (x + w, y + d / 2, z + rh), (x, y + d / 2, z + rh), t, max(2, int(rh / 3)))
    s.line((x, y + d / 2, z + rh), (x + w, y + d / 2, z + rh), M(m)[0]); s.line((x, y + d, z), (x + w, y + d, z), JOINT.get(r, r))

def roof_y(s, x, y, z, w, d, rh, m, gable='marble'):
    """faîte parallèle à Y ; pignon (fronton) sur la face +Y, face au joueur"""
    if s.ruine:
        for k in range(6): s.debris.append((x + w * (.2 + .6 * (k % 2)), y + d * (k + .5) / 6, M(m)[1]))
        return
    t, l, r = M(m)
    s.poly([(x, y, z), (x, y + d, z), (x + w / 2, y + d, z + rh), (x + w / 2, y, z + rh)], t)
    s.poly([(x, y + d, z), (x + w, y + d, z), (x + w / 2, y + d, z + rh)], M(gable)[1])
    s.poly([(x + w, y, z), (x + w, y + d, z), (x + w / 2, y + d, z + rh), (x + w / 2, y, z + rh)], r)
    for k in range(2, int(d), 3): s.line((x + w, y + k, z), (x + w / 2, y + k, z + rh), M(m)[2] if m != 'tile' else 'tileD')
    if m in ('tile', 'blue', 'bro', 'thatch'):
        tuiles(s, (x + w, y, z), (x + w, y + d, z), (x + w / 2, y + d, z + rh), (x + w / 2, y, z + rh), r, max(2, int(rh / 3)))
        tuiles(s, (x, y, z), (x, y + d, z), (x + w / 2, y + d, z + rh), (x + w / 2, y, z + rh), t, max(2, int(rh / 3)))
    s.line((x + w / 2, y, z + rh), (x + w / 2, y + d, z + rh), M(m)[0])
    # fronton : moulure et petit relief
    g = M(gable); s.line((x, y + d, z), (x + w / 2, y + d, z + rh), g[0]); s.line((x + w / 2, y + d, z + rh), (x + w, y + d, z), g[2])
    if rh >= 9: s.poly([(x + w / 2 - 3, y + d, z + 2), (x + w / 2 + 3, y + d, z + 2), (x + w / 2, y + d, z + 5)], JOINT.get(g[1], g[2]))

def col(s, x, y, z, h, m='marble', r=1.5):
    if h >= 8 and m in ('marble', 'stone'):
        bx(s, x - r - .6, y - r - .6, z, 2 * r + 1.2, 2 * r + 1.2, 1, m)                  # base
        bx(s, x - r, y - r, z + 1, 2 * r, 2 * r, h - 2, m)
        t, l, rr = M(m)
        if not s.ruine or s.ruine(x, y) > z + h - 1:
            s.line((x - r + .5, y + r, z + 1.5), (x - r + .5, y + r, z + h - 1.5), t)       # cannelures
            s.line((x + r, y - r + .8, z + 1.5), (x + r, y - r + .8, z + h - 1.5), JOINT[rr] if rr in JOINT else rr)
        bx(s, x - r - .7, y - r - .7, z + h - 1, 2 * r + 1.4, 2 * r + 1.4, 1, m)           # chapiteau
    else: bx(s, x - r, y - r, z, 2 * r, 2 * r, h, m)

def outline_im(im, k='out'):
    a = im.load(); w, h = im.size; add = []
    for y in range(h):
        for x in range(w):
            if a[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and a[nx, ny][3] > 200: add.append((x, y)); break
    for x, y in add: a[x, y] = P[k] + (255,)

def ell_ring(s, cx, cy, z, r, k, fill=True):
    if s.ruine and z > s.ruine(cx, cy) + .1: return
    pts = [pr(cx + r * math.cos(t), cy + r * math.sin(t), z) for t in [i * 2 * math.pi / 64 for i in range(64)]]
    s.spoly(pts, k)

def cylinder(s, cx, cy, z, r, h, left, right, top):
    if s.ruine:
        cap = s.ruine(cx, cy)
        if z >= cap - .3: s.debris.append((cx, cy, left)); return
        if z + h > cap: s.debris.append((cx, cy, left)); h = max(1, int(cap - z))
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
CW0 = CEN * T + T / 2            # centre monde
def Rt(a): return 16.4 + .9 * math.sin(a * 3 + 1) + .4 * math.sin(a * 5) + .2 * math.sin(a * 8 + 2)   # rayon en tuiles
def inside(i, j):
    d = math.hypot(i - CEN, j - CEN); a = math.atan2(j - CEN, i - CEN)
    return d < Rt(a) - .55
MASK = {(i, j) for i in range(G) for j in range(G) if inside(i, j)}
def outline(z, k=1.0, n=160, wob=0):
    return [pr(CW0 + Rt(a) * T * k * (1 + wob * math.sin(a * 7)) * math.cos(a), CW0 + Rt(a) * T * k * (1 + wob * math.sin(a * 7)) * math.sin(a), z) for a in [i * 2 * math.pi / n for i in range(n)]]

SAND, WATER = set(), set()
PLAZA = {(i, j) for i in (16, 17, 18) for j in (16, 17, 18)}
def chemin(a, b):
    (i, j), (k, l) = a, b
    while (i, j) != (k, l):
        SAND.add((i, j))
        if i != k: i += 1 if k > i else -1
        elif j != l: j += 1 if l > j else -1
    SAND.add((k, l))
BATS = {'temple': (15, 11, 3, 3, (16, 14)), 'bibliotheque': (10, 17, 3, 3, (13, 18)), 'colisee': (21, 10, 3, 3, (21, 13)),
        'forge': (15, 22, 3, 3, (16, 21)), 'stade': (23, 16, 3, 3, (22, 17)), 'agora': (21, 21, 3, 3, (21, 20))}
for k, (i0, j0, ni, nj, door) in BATS.items(): chemin((17, 17), door)
PORTAIL = (27, 7, 2, 2)
for a2, b2 in (((18, 15), (20, 15)), ((20, 15), (20, 8)), ((20, 8), (26, 8))): chemin(a2, b2)
PLOTS = [(8, 8), (4, 21), (12, 27), (27, 19)]
SAND |= PLAZA
WATER = set()
POND = (25.0 * T, 23.6 * T, 1.9 * T, 1.3 * T)
PONDT = {(i, j) for i in range(23, 28) for j in range(22, 26)}
FOOT = {(i, j) for (i0, j0, ni, nj, _) in BATS.values() for i in range(i0, i0 + ni) for j in range(j0, j0 + nj)}
FOOT |= {(i, j) for (i0, j0) in PLOTS for i in range(i0, i0 + 3) for j in range(j0, j0 + 3)} | {(i, j) for i in range(27, 29) for j in range(7, 9)}
NEAR = {(i + di, j + dj) for (i, j) in FOOT for di in (-1, 0, 1) for dj in (-1, 0, 1)} | PONDT

def island():
    s = C()
    # cône + bord : couches empilées de la pointe jusqu'au gazon (contour lisse)
    NL, Dm, RIM = 96, 400, 12
    for k in range(NL, -1, -1):
        t = k / NL; z = -RIM - Dm * t; sc = max(.015, (1 - t) ** .75 * (1 - .25 * t))
        pts, mid, dark = [], [], []
        for n in range(120):
            a = n * 2 * math.pi / 120
            r = Rt(a) * T * sc * (1 + (.06 * math.sin(a * 7 + k * .9) + .05 * math.sin(a * 13 - k * 1.7)) * min(1, t * 6))
            p = pr(CW0 + r * math.cos(a), CW0 + r * math.sin(a), z); pts.append(p)
            aa = ((a + math.pi) % (2 * math.pi)) - math.pi
            if -1.0 <= aa <= 1.25: mid.append(p)
            if -2.6 <= aa <= .1: dark.append(p)
        band = (k // 7) % 3
        L = (('rockH', 'rock', 'rockS'), ('rock', 'rockS', 'rockD'), ('rockH', 'rock', 'rockS'))[band]
        s.spoly(pts, L[0]); s.spoly(mid + [pr(CW0, CW0, z)], L[1]); s.spoly(dark + [pr(CW0, CW0, z)], L[2])
    for z in range(-RIM, 1):
        k3 = ('grassS', 'grassS', 'grassS') if z > -3 else (('dirt', 'dirtS', 'dirtS') if z > -9 else ('dirtS', 'dirtS', 'rockD'))
        pts, mid, dark = [], [], []
        for n in range(160):
            a = n * 2 * math.pi / 160; r = Rt(a) * T
            p = pr(CW0 + r * math.cos(a), CW0 + r * math.sin(a), z); pts.append(p)
            aa = ((a + math.pi) % (2 * math.pi)) - math.pi
            if -1.0 <= aa <= 1.25: mid.append(p)
            if -2.6 <= aa <= .1: dark.append(p)
        s.spoly(pts, k3[0]); s.spoly(mid + [pr(CW0, CW0, z)], k3[1]); s.spoly(dark + [pr(CW0, CW0, z)], k3[2])
    for _ in range(900):
        x, y = random.randrange(W), random.randrange(H)
        px = s.im.getpixel((x, y))
        if px[3] and px[:3] in (P['rock'], P['rockS'], P['rockH']): s.px(x, y, random.choice(('rockD', 'rockS', 'rockH')))
        elif px[3] and px[:3] in (P['dirt'], P['dirtS']): s.px(x, y, random.choice(('dirtS', 'dirt', 'rockD')))
    # racines qui pendent sous le bord avant
    for n in range(60):
        a = -math.pi * .25 + n * math.pi * 1.0 / 59; r = Rt(a) * T * .995
        X, Y = CW0 + r * math.cos(a), CW0 + r * math.sin(a); L = 5 + (n * 7) % 14
        if n % 2: continue
        for k in range(L): s.wpx(X + math.sin(k / 3) * 1.5, Y, -RIM - 1 - k, 'woodS')
    # dessus : tuiles découpées dans le contour lisse
    top = C(); 
    for (i, j) in [(i, j) for i in range(-1, G + 1) for j in range(-1, G + 1)]:
        x, y = i * T, j * T
        k = 'water' if (i, j) in WATER else 'grass'
        top.poly([(x, y, 0), (x + T, y, 0), (x + T, y + T, 0), (x, y + T, 0)], k)
    top.im = texture_herbe(top.im); top.D = top.d = ImageDraw.Draw(top.im)
    # étang + ruisseau jusqu'au bord, puis cascade
    pcx, pcy, prx, pry = POND
    a = math.atan2(pcy - CW0, pcx - CW0); ex, ey = CW0 + Rt(a) * T * math.cos(a), CW0 + Rt(a) * T * math.sin(a)
    for k in range(0, 31):
        t = k / 30; X = pcx + (ex - pcx) * t; Y = pcy + (ey - pcy) * t; x, y = pr(X, Y, 0)
        top.d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=top.c('waterS'))
    for k in range(0, 31):
        t = k / 30; X = pcx + (ex - pcx) * t; Y = pcy + (ey - pcy) * t; x, y = pr(X, Y, 0)
        top.d.ellipse([x - 4, y - 2.5, x + 4, y + 2.5], fill=top.c('water'))
    ring = lambda k: [pr(pcx + prx * k * math.cos(t), pcy + pry * k * math.sin(t), 0) for t in [i * 2 * math.pi / 48 for i in range(48)]]
    top.spoly(ring(1.12), 'sandS'); top.spoly(ring(1.0), 'waterS'); top.spoly(ring(.9), 'water')
    for (dx, dy, L) in ((-8, -3, 7), (6, 4, 5), (-2, 8, 4)):
        x, y = pr(pcx + dx, pcy + dy, 0); top.d.line([(x - L, y), (x + L, y)], fill=top.c('waterH'))
    for (dx, dy) in ((-20, 6), (14, -10), (22, 8)):
        x, y = pr(pcx + dx, pcy + dy, 0); top.d.line([(x, y), (x, y - 5)], fill=top.c('leafS')); top.d.line([(x + 1, y), (x + 2, y - 4)], fill=top.c('leaf'))
    details_sol(top, MASK - SAND - FOOT - PONDT)
    pave(top, SAND, 1, grandes=PLAZA)
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon(outline(0), fill=255)
    top.im.putalpha(Image.composite(top.im.split()[3], Image.new('L', (W, H), 0), mask))
    s.im.alpha_composite(top.im)
    o = outline(0); s.d.line(o + [o[0]], fill=s.c('grassH'))
    for zz in range(0, -300, -1):
        al = max(0, 1 - (-zz) / 300) ** .7
        for t in range(-5, 6):
            X, Y = ex + t * .7, ey - t * .7
            px, py = pr(X, Y, zz); ix, iy = round(px), round(py)
            c = P['waterH'] if (t + zz // 3) % 6 == 0 else P['water']
            if 0 <= ix < W and 0 <= iy < H: s.im.putpixel((ix, iy), c + (int(255 * al),))
    return s

# ---------------- végétation et rochers (sprites séparés, triés par profondeur) ----------------
def spr(fn, w=60, h=64):
    global OX, OY
    sv = (OX, OY); OX, OY = w // 2, h - 8
    s = C(w, h); fn(s); OX, OY = sv
    outline_im(s.im); b = s.im.getbbox(); return s.im.crop(b), (b[0] - w // 2, b[1] - (h - 8))

def t_olivier(s, sz=1.0):
    bx(s, -1, -1, 0, 2, 2, 7 * sz, 'wood')
    cx, cy = pr(0, 0, 12 * sz); r = 7 * sz
    s.d.ellipse([cx - r, cy - r * .85, cx + r, cy + r * .85], fill=s.c('leafS')); s.d.ellipse([cx - r + 1, cy - r * .85, cx + r - 2, cy + r * .55], fill=s.c('leaf'))
    s.d.ellipse([cx - r + 3, cy - r * .75, cx + 1, cy - 1], fill=s.c('leafH'))
def t_cypres(s, sz=1.0):
    bx(s, -1, -1, 0, 2, 2, 3, 'wood')
    cx, cy = pr(0, 0, 0); h = 26 * sz; w = 5 * sz
    s.spoly([(cx - w, cy - 3), (cx, cy - h), (cx + w, cy - 3), (cx, cy)], 'leafS'); s.spoly([(cx - w, cy - 3), (cx, cy - h), (cx, cy)], 'leaf')
    s.spoly([(cx - w + 2, cy - 6), (cx - 1, cy - h + 4), (cx - 1, cy - 6)], 'leafH')
def t_pin(s, sz=1.0):
    bx(s, -1, -1, 0, 2, 2, 13 * sz, 'wood')
    cx, cy = pr(0, 0, 16 * sz); w = 10 * sz
    s.d.ellipse([cx - w, cy - 4 * sz, cx + w, cy + 3 * sz], fill=s.c('leafS')); s.d.ellipse([cx - w + 1, cy - 5 * sz, cx + w - 2, cy + 1], fill=s.c('leaf'))
    s.d.ellipse([cx - w + 3, cy - 5 * sz, cx + 2, cy - 1], fill=s.c('leafH'))
def t_buisson(s, sz=1.0):
    cx, cy = pr(0, 0, 3); r = 4 * sz
    s.d.ellipse([cx - r - 2, cy - r + 1, cx + 2, cy + r], fill=s.c('leafS')); s.d.ellipse([cx - 1, cy - r, cx + r + 2, cy + r], fill=s.c('leaf'))
    s.d.ellipse([cx - r, cy - r, cx + 1, cy], fill=s.c('leafH'))
def t_rocher(s, sz=1.0):
    cx, cy = pr(0, 0, 0); r = 6 * sz
    pts = [(cx - r, cy), (cx - r * .7, cy - r * .9), (cx - r * .1, cy - r * 1.3), (cx + r * .7, cy - r * .8), (cx + r, cy), (cx + r * .2, cy + r * .4), (cx - r * .5, cy + r * .35)]
    s.spoly(pts, 'stoneS'); s.spoly([pts[0], pts[1], pts[2], (cx, cy - r * .2), pts[6]], 'stone'); s.spoly([pts[1], pts[2], (cx - r * .05, cy - r * .6)], 'stoneH')
def t_rochers(s, sz=1.0):
    global OX, OY
    t_rocher(s, sz * .8); OX += 7; OY += 3; t_rocher(s, sz * .55); OX -= 12; OY += 2; t_rocher(s, sz * .45); OX += 5; OY -= 5

VEG = {'olivier': t_olivier, 'cypres': t_cypres, 'pin': t_pin, 'buisson': t_buisson, 'rocher': t_rocher, 'rochers': t_rochers}
# ---------------- détails du sol : herbe texturée, dalles, touffes ----------------
P.update({'grassL': (132, 180, 80), 'grassD': (96, 144, 58), 'grassM': (110, 160, 66),
 'paveG': (150, 126, 92), 'pave': (218, 198, 156), 'paveL': (230, 214, 176), 'paveD': (200, 178, 136), 'paveH': (244, 234, 206), 'paveS': (178, 152, 112),
 'moss': (120, 150, 70), 'pebble': (190, 182, 168)})
import numpy as np
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .5
def bruit(XX, YY, cell, graine):
    rng = np.random.default_rng(graine); n = 80; g = rng.random((n, n))
    fx, fy = XX / cell + 7, YY / cell + 7; ix, iy = np.floor(fx).astype(int) % n, np.floor(fy).astype(int) % n
    tx, ty = fx - np.floor(fx), fy - np.floor(fy); tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a, b, c, d = g[iy, ix], g[iy, (ix + 1) % n], g[(iy + 1) % n, ix], g[(iy + 1) % n, (ix + 1) % n]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty
def texture_herbe(im):
    """remplace l'herbe unie par des nappes de vert tramées (coordonnées monde → motifs posés au sol)"""
    A = np.array(im); h, w = A.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]; u = xx - OX; v = (yy - OY) / YR; X = (u + v) / 2; Y = (v - u) / 2
    n = .6 * bruit(X, Y, 46, 3) + .3 * bruit(X, Y, 15, 4) + .1 * bruit(X, Y, 5, 5) + BAYER[yy % 4, xx % 4] * .07
    g = np.all(A[..., :3] == P['grass'], axis=-1) & (A[..., 3] > 0)
    pal = [(.36, 'grassD'), (.47, 'grassM'), (.6, 'grass'), (.7, 'grassL'), (9, 'grassH')]
    lo = 0
    for (hi, k) in pal:
        m = g & (n >= lo) & (n < hi); A[m, :3] = P[k]; lo = hi
    rng = np.random.default_rng(9); sp = g & (rng.random((h, w)) < .035)
    A[sp & (rng.random((h, w)) < .5), :3] = P['grassS']; A[sp & (rng.random((h, w)) < .4), :3] = P['grassH']
    return Image.fromarray(A)
GRASSES = {P[k] for k in ('grass', 'grassD', 'grassM', 'grassL', 'grassH', 'grassS', 'grass2')}
def sur_herbe(im, x, y):
    if 0 <= x < im.width and 0 <= y < im.height: p = im.getpixel((x, y)); return p[3] > 0 and p[:3] in GRASSES
    return False
def touffe(s, X, Y, k=1):
    x, y = pr(X, Y, 0); x, y = round(x), round(y)
    if not sur_herbe(s.im, x, y): return
    for dx, hh in ((-2, 2), (-1, 3), (0, 4), (1, 3), (2, 2))[2 - k: 3 + k]:
        for t in range(hh): s.px(x + dx, y - t, 'grassS' if t == 0 else ('grassH' if t == hh - 1 else 'grassD'))
def fleurs(s, X, Y, coul):
    for _ in range(random.randrange(3, 7)):
        x, y = pr(X + random.uniform(-4, 4), Y + random.uniform(-4, 4), 0); x, y = round(x), round(y)
        if not sur_herbe(s.im, x, y): continue
        s.px(x, y + 1, 'grassS'); s.px(x, y, coul); s.px(x - 1, y, coul); s.px(x + 1, y, coul); s.px(x, y - 1, coul)
        s.px(x, y, 'flowY' if coul != 'flowY' else 'bro')
def caillou(s, X, Y):
    x, y = pr(X, Y, 0); x, y = round(x), round(y)
    if not sur_herbe(s.im, x, y): return
    s.px(x, y, 'stoneS'); s.px(x + 1, y, 'stoneS'); s.px(x, y - 1, 'pebble'); s.px(x + 1, y - 1, 'stoneH')
def details_sol(s, zones_libres, graine=21):
    """touffes, fleurs en massifs et cailloux sur l'herbe"""
    random.seed(graine); L = list(zones_libres)
    for _ in range(1400):
        i, j = random.choice(L); touffe(s, i * T + random.uniform(0, T), j * T + random.uniform(0, T), random.choice((0, 1, 1, 2)))
    for _ in range(90):
        i, j = random.choice(L); c = random.choice(('flowR', 'flowW', 'flowY', 'flowW', 'blueH'))
        for _ in range(random.randrange(2, 5)): fleurs(s, i * T + random.uniform(0, T), j * T + random.uniform(0, T), c)
    for _ in range(260):
        i, j = random.choice(L); caillou(s, i * T + random.uniform(0, T), j * T + random.uniform(0, T))
def pave(s, tiles, graine=1, grandes=frozenset(), bords=None):
    """dalles posées sur une grille monde commune (les calques se raccordent sans couture)
       grandes : tuiles en grandes dalles (place) ; bords : tuiles considérées comme chemin pour les bordures"""
    bords = bords if bords is not None else tiles
    def couleur(cx, cy):
        r = random.Random(int(cx * 131 + cy * 977 + 7)); return r.choice(('pave', 'pave', 'paveL', 'paveD', 'paveD')), r
    for (tl, sw, decal) in ((set(tiles) - set(grandes), 16 / 3, 16 / 6), (set(tiles) & set(grandes), 8, 4)):
        if not tl: continue
        ii = [t[0] for t in tl]; jj = [t[1] for t in tl]
        r0, r1 = int(min(jj) * T / sw) - 1, int((max(jj) + 1) * T / sw) + 1
        for r in range(r0, r1 + 1):
            y = r * sw; off = decal if r % 2 else 0
            for q in range(int(min(ii) * T / sw) - 2, int((max(ii) + 1) * T / sw) + 2):
                x = q * sw + off; cx, cy = x + sw / 2, y + sw / 2
                if (int(cx // T), int(cy // T)) not in tl: continue
                k, rr = couleur(cx, cy); j = lambda: rr.uniform(-.35, .35); e = .55
                pts = [(x + e + j(), y + e + j(), 0), (x + sw - e + j(), y + e + j(), 0), (x + sw - e + j(), y + sw - e + j(), 0), (x + e + j(), y + sw - e + j(), 0)]
                g = [(x - .2, y - .2, 0), (x + sw + .2, y - .2, 0), (x + sw + .2, y + sw + .2, 0), (x - .2, y + sw + .2, 0)]
                s.poly(g, 'paveG'); s.poly(pts, k)
                s.line(pts[0], pts[1], 'paveH'); s.line(pts[0], pts[3], 'paveH')
                s.line(pts[1], pts[2], 'paveS'); s.line(pts[3], pts[2], 'paveS')
                if rr.random() < .25: s.wpx(cx + rr.uniform(-1, 1), cy + rr.uniform(-1, 1), 0, 'paveS')
                if rr.random() < .06: s.wpx(cx, cy, 0, 'moss'); s.wpx(cx + 1, cy, 0, 'moss')
    # bordure : herbe qui déborde sur les dalles et quelques pierres éparses
    random.seed(graine)
    for (i, j) in tiles:
        x, y = i * T, j * T
        for (di, dj) in ((0, -1), (-1, 0), (0, 1), (1, 0)):
            if (i + di, j + dj) in bords: continue
            for t in range(0, T, 2):
                if random.random() < .55:
                    d = random.uniform(-.5, 1.6)
                    X = x + (t if dj else (0 if di < 0 else T) + (d if di < 0 else -d))
                    Y = y + (t if di else (0 if dj < 0 else T) + (d if dj < 0 else -d))
                    px, py = pr(X, Y, 0); px, py = round(px), round(py)
                    for dx, hh in ((-1, 2), (0, 3), (1, 2))[random.randrange(0, 2):]:
                        for k2 in range(hh): s.px(px + dx, py - k2, 'grassS' if k2 == 0 else ('grassH' if k2 == hh - 1 else 'grass'))

# ---------------- végétation détaillée ----------------
P.update({'oliv': (126, 152, 86), 'olivS': (88, 112, 64), 'olivD': (62, 82, 48), 'olivH': (168, 190, 118), 'olivL': (196, 210, 150),
 'pin': (64, 122, 70), 'pinS': (44, 92, 56), 'pinD': (30, 66, 44), 'pinH': (104, 160, 86),
 'cyp': (54, 108, 64), 'cypS': (38, 80, 52), 'cypD': (26, 58, 40), 'cypH': (88, 146, 78),
 'bui': (84, 144, 64), 'buiS': (58, 108, 48), 'buiD': (40, 80, 38), 'buiH': (130, 184, 86),
 'ecorce': (118, 84, 54), 'ecorceS': (84, 58, 38), 'ecorceH': (150, 112, 74),
 'roc': (164, 156, 146), 'rocS': (128, 120, 112), 'rocD': (96, 90, 86), 'rocH': (198, 192, 182), 'ombre': (20, 40, 20)})
def ombre(s, rx, ry, dx=0):
    cx, cy = pr(0, 0, 0); a = Image.new('RGBA', s.im.size); ImageDraw.Draw(a).ellipse([cx - rx + dx, cy - ry, cx + rx + dx, cy + ry], fill=(20, 40, 20, 70))
    s.im.alpha_composite(a)
def touffu(s, cx, cy, r, ks, graine, ry=.85):
    """une masse de feuillage : base sombre, volume, reflets en petites grappes, texture tramée"""
    D, S, M, H = ks; rnd = random.Random(graine)
    s.d.ellipse([cx - r, cy - r * ry, cx + r, cy + r * ry], fill=s.c(D))
    s.d.ellipse([cx - r, cy - r * ry, cx + r - 1, cy + r * ry - 1.5], fill=s.c(S))
    s.d.ellipse([cx - r + 1, cy - r * ry, cx + r * .55, cy + r * ry * .4], fill=s.c(M))
    for _ in range(int(r * 1.3)):                        # grappes de reflets en haut à gauche
        a = rnd.uniform(math.pi * .9, math.pi * 1.7); d = rnd.uniform(.25, .75) * r
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * ry
        s.d.ellipse([x - 1, y - 1, x + 1, y + .5], fill=s.c(H))
    for _ in range(int(r * r * .5)):                     # trame de feuilles
        x, y = cx + rnd.uniform(-r, r) * .85, cy + rnd.uniform(-r, r) * ry * .85
        if (x - cx) ** 2 / r ** 2 + (y - cy) ** 2 / (r * ry) ** 2 < .8:
            p = s.im.getpixel((round(x), round(y)))
            if p[3]: s.px(x, y, D if p[:3] == P[S] else S)
def tronc(s, pts, w, k=('ecorce', 'ecorceS', 'ecorceH')):
    for (a, b) in zip(pts, pts[1:]):
        s.d.line([a, b], fill=s.c(k[1]), width=w)
        s.d.line([(a[0] - (w - 1) / 2, a[1]), (b[0] - (w - 1) / 2, b[1])], fill=s.c(k[0]), width=max(1, w - 1))
    for (a, b) in zip(pts, pts[1:]): s.d.line([(a[0] - w / 2 + .5, a[1]), (b[0] - w / 2 + .5, b[1])], fill=s.c(k[2]))
def t_olivier(s, sz=1.0):
    ombre(s, 10 * sz, 4 * sz); cx, cy = pr(0, 0, 0)
    tronc(s, [(cx, cy), (cx - 1, cy - 4 * sz), (cx + 1, cy - 7 * sz), (cx - 1, cy - 10 * sz)], 3)
    tronc(s, [(cx + 1, cy - 6 * sz), (cx + 4 * sz, cy - 10 * sz)], 2)
    tronc(s, [(cx, cy - 7 * sz), (cx - 4 * sz, cy - 11 * sz)], 2)
    ks = ('olivD', 'olivS', 'oliv', 'olivH'); g = int(sz * 100)
    for n, (dx, dy, r) in enumerate(((-5, -13, 5), (5, -14, 5), (0, -18, 6), (-6, -18, 4.5), (6, -19, 4.5), (0, -14, 4))):
        touffu(s, cx + dx * sz, cy + dy * sz, r * sz, ks, g + n, .8)
    rnd = random.Random(g)
    for _ in range(8): s.px(cx + rnd.uniform(-8, 8) * sz, cy + rnd.uniform(-22, -12) * sz, 'olivL')   # reflets argentés
def t_pin(s, sz=1.0):
    ombre(s, 12 * sz, 4 * sz, 2); cx, cy = pr(0, 0, 0)
    tronc(s, [(cx, cy), (cx + 1, cy - 8 * sz), (cx + 3, cy - 16 * sz), (cx + 4, cy - 20 * sz)], 3)
    tronc(s, [(cx + 2, cy - 13 * sz), (cx - 4 * sz, cy - 19 * sz)], 2); tronc(s, [(cx + 3, cy - 16 * sz), (cx + 9 * sz, cy - 20 * sz)], 2)
    ks = ('pinD', 'pinS', 'pin', 'pinH'); g = int(sz * 100) + 7
    for n, (dx, dy, r) in enumerate(((-6, -21, 5.5), (10, -22, 5.5), (2, -22, 6.5), (-2, -25, 5), (7, -26, 5), (2, -27, 4))):
        touffu(s, cx + dx * sz, cy + dy * sz, r * sz, ks, g + n, .55)
def t_cypres(s, sz=1.0):
    ombre(s, 5 * sz, 2.5 * sz); cx, cy = pr(0, 0, 0)
    tronc(s, [(cx, cy), (cx, cy - 4)], 2)
    ks = ('cypD', 'cypS', 'cyp', 'cypH'); g = int(sz * 100) + 13; h = 30 * sz
    n = 9
    for k in range(n):
        t = k / (n - 1); y = cy - 4 - t * (h - 6); r = (4.6 * sz) * (1 - t * .78) + .8
        touffu(s, cx + (math.sin(k * 1.7) * .6), y, r, ks, g + k, 1.05)
    s.px(cx, cy - h, 'cypS'); s.px(cx, cy - h + 1, 'cyp')
def t_buisson(s, sz=1.0):
    ombre(s, 7 * sz, 3 * sz); cx, cy = pr(0, 0, 0); g = int(sz * 100) + 21
    ks = ('buiD', 'buiS', 'bui', 'buiH')
    for n, (dx, dy, r) in enumerate(((-3, -3, 3.6), (3, -3, 3.6), (0, -5, 4.2))): touffu(s, cx + dx * sz, cy + dy * sz, r * sz, ks, g + n, .85)
    rnd = random.Random(g); c = rnd.choice(('flowR', 'flowW', 'red', None))
    if c:
        for _ in range(5): x, y = cx + rnd.uniform(-5, 5) * sz, cy + rnd.uniform(-8, -2) * sz; s.px(x, y, c); s.px(x + 1, y + 1, 'buiD')
def rocher_forme(s, cx, cy, r, g):
    rnd = random.Random(g); n = 9; pts = []
    for k in range(n):
        a = math.pi + k * math.pi / (n - 1); rr = r * rnd.uniform(.8, 1.08)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.05))
    base = [(cx + r * .95, cy), (cx + r * .55, cy + r * .38), (cx - r * .5, cy + r * .4), (cx - r * .95, cy)]
    s.spoly(pts + base, 'rocD')
    s.spoly(pts[:6] + [(cx + r * .1, cy - r * .1), (cx - r * .5, cy + r * .2), (cx - r * .95, cy)], 'roc')       # face éclairée
    s.spoly(pts[1:5] + [(cx - r * .05, cy - r * .55)], 'rocH')                                              # dessus
    s.spoly([pts[5], pts[6], pts[7], pts[8], (cx + r * .55, cy + r * .38), (cx + r * .1, cy - r * .1)], 'rocS')  # flanc ombré
    s.d.line([(cx - r * .1, cy - r * .5), (cx + r * .1, cy - r * .1), (cx + r * .05, cy + r * .3)], fill=s.c('rocD'))  # fissure
    for _ in range(int(r)):                                                                                  # mousse sur le dessus
        x, y = cx + rnd.uniform(-.6, .4) * r, cy - rnd.uniform(.45, .85) * r
        if s.im.getpixel((round(x), round(y)))[3]: s.px(x, y, rnd.choice(('moss', 'buiS', 'moss')))
    for _ in range(int(r * .8)):
        x, y = cx + rnd.uniform(-.8, .8) * r, cy + rnd.uniform(-.6, .3) * r
        if s.im.getpixel((round(x), round(y)))[3]: s.px(x, y, rnd.choice(('rocH', 'rocS')))
def t_rocher(s, sz=1.0):
    ombre(s, 8 * sz, 3 * sz); cx, cy = pr(0, 0, 0); rocher_forme(s, cx, cy, 6.5 * sz, int(sz * 100))
    touffe_spr(s, cx - 7 * sz, cy + 1); touffe_spr(s, cx + 6 * sz, cy + 2)
def t_rochers(s, sz=1.0):
    ombre(s, 12 * sz, 4 * sz); cx, cy = pr(0, 0, 0)
    rocher_forme(s, cx + 6 * sz, cy - 1, 4 * sz, 3); rocher_forme(s, cx - 2 * sz, cy, 6 * sz, int(sz * 100)); rocher_forme(s, cx - 8 * sz, cy + 2, 3 * sz, 5)
    touffe_spr(s, cx + 10 * sz, cy + 2)
def touffe_spr(s, x, y):
    for dx, hh in ((-1, 2), (0, 3), (1, 2)):
        for t in range(hh): s.px(x + dx, y - t, 'grassS' if t == 0 else ('grassH' if t == hh - 1 else 'grassD'))

VEG = {'olivier': t_olivier, 'cypres': t_cypres, 'pin': t_pin, 'buisson': t_buisson, 'rocher': t_rocher, 'rochers': t_rochers}

def plants():
    random.seed(5); out = []
    zones = [((11, 11), 'cypres'), ((10, 24), 'pin'), ((26, 12), 'olivier'), ((6, 15), 'olivier'), ((19, 28), 'pin'), ((16, 6), 'cypres'), ((29, 14), 'pin'), ((4, 9), 'pin'), ((24, 29), 'olivier'), ((31, 22), 'cypres'), ((10, 31), 'olivier')]
    cand = [(i, j) for (i, j) in MASK if (i, j) not in NEAR and (i, j) not in SAND and (i, j) not in WATER
            and math.hypot(i - CEN, j - CEN) < Rt(math.atan2(j - CEN, i - CEN)) - 1.2]
    random.shuffle(cand); used = set()
    for (i, j) in cand:
        if (i, j) in used: continue
        dz = min(math.hypot(i - zi, j - zj) for (zi, zj), _ in zones)
        p = .7 if dz < 3 else .3
        if random.random() > p: continue
        kind = min(zones, key=lambda z: math.hypot(i - z[0][0], j - z[0][1]))[1] if dz < 3 else random.choice(('olivier', 'olivier', 'buisson', 'cypres', 'pin', 'rocher', 'buisson', 'olivier'))
        if random.random() < .12: kind = random.choice(('rocher', 'buisson'))
        sz = random.choice((.8, .9, 1.0, 1.1)); X, Y = i * T + random.randrange(4, 12), j * T + random.randrange(4, 12)
        out.append((kind, sz, X, Y)); used |= {(i + di, j + dj) for di in (0, 1) for dj in (0, 1)} if kind not in ('buisson', 'cypres') else {(i, j)}
    # rochers au bord
    for n in range(20):
        a = n * 2 * math.pi / 20 + .2; r = (Rt(a) - 1.0) * T
        X, Y = CW0 + r * math.cos(a), CW0 + r * math.sin(a); i, j = int(X // T), int(Y // T)
        if (i, j) in NEAR or (i, j) in SAND or (i, j) in WATER: continue
        out.append((('rocher', 'rochers')[n % 2], random.choice((.8, 1.0, 1.2)), X, Y))
    return out

# ---------------- accessoires (ignorés en ruine) ----------------
P.update({'terre': (196, 110, 60), 'terreS': (150, 78, 42), 'terreH': (226, 150, 96), 'noirF': (40, 30, 26), 'flamme': (255, 170, 60)})
def amphore(s, X, Y, z=0, k=('terre', 'terreS', 'terreH')):
    if s.ruine: return
    sx, sy = pr(X, Y, z); sx, sy = round(sx), round(sy); d = s.D
    d.ellipse([sx - 2, sy - 6, sx + 2, sy - 1], fill=s.c(k[0])); d.rectangle([sx - 1, sy - 9, sx + 1, sy - 6], fill=s.c(k[0]))
    d.rectangle([sx + 1, sy - 6, sx + 2, sy - 2], fill=s.c(k[1])); s.px(sx - 1, sy - 5, k[2]); s.px(sx - 1, sy - 4, k[2])
    s.px(sx - 2, sy - 8, k[1]); s.px(sx + 2, sy - 8, k[1]); d.line([(sx - 1, sy - 10), (sx + 1, sy - 10)], fill=s.c(k[1]))
    d.line([(sx - 1, sy - 4), (sx + 1, sy - 4)], fill=s.c('noirF'))
def pot_fleurs(s, X, Y, fl='flowR'):
    if s.ruine: return
    sx, sy = pr(X, Y, 0); sx, sy = round(sx), round(sy); d = s.D
    d.rectangle([sx - 2, sy - 4, sx + 2, sy], fill=s.c('terre')); d.rectangle([sx + 1, sy - 4, sx + 2, sy], fill=s.c('terreS'))
    d.ellipse([sx - 4, sy - 9, sx + 4, sy - 3], fill=s.c('leafS')); d.ellipse([sx - 3, sy - 9, sx + 2, sy - 5], fill=s.c('leaf'))
    for (dx, dy) in ((-2, -8), (1, -7), (-1, -5), (2, -9)): s.px(sx + dx, sy + dy, fl)
def brasero(s, X, Y, z=0):
    if s.ruine: return
    bx(s, X - 1, Y - 1, z, 2, 2, 7, 'bro'); bx(s, X - 2.5, Y - 2.5, z + 7, 5, 5, 1.5, 'bro')
    sx, sy = pr(X, Y, z + 8.5); sx, sy = round(sx), round(sy); d = s.D
    d.polygon([(sx - 3, sy), (sx + 3, sy), (sx + 1, sy - 5), (sx, sy - 3), (sx - 1, sy - 6)], fill=s.c('fire'))
    d.polygon([(sx - 1, sy), (sx + 2, sy), (sx, sy - 3)], fill=s.c('fireH'))
def tonneau(s, X, Y):
    if s.ruine: return
    cylinder(s, X, Y, 0, 2.6, 6, 'wood', 'woodS', 'woodH')
    for z in (1.5, 4.5): s.line((X - 2.6, Y + 1, z), (X + 1.5, Y + 2.6, z), 'woodD')
def caisse(s, X, Y, z=0, t=4):
    if s.ruine: return
    bx(s, X, Y, z, t, t, t, 'wood'); s.line((X, Y + t, z), (X + t, Y + t, z + t), 'woodS'); s.line((X + t, Y, z), (X + t, Y + t, z + t), 'woodD')
def marches(s, x, y, w, n, m='marble', pas=2):
    """escalier devant une façade +Y : n marches de 'pas' d'avancée"""
    for k in range(n): bx(s, x, y + k * pas, 0, w, pas * (n - k), (n - k) * 1.5 + .01, m) if False else None
    for k in range(n): bx(s, x, y, 0, w, pas * (n - k), 1.5 * (k + 1), m)
def banc(s, X, Y, L=8):
    if s.ruine: return
    bx(s, X, Y, 0, 1.5, 1.5, 2.5, 'marble'); bx(s, X + L - 1.5, Y, 0, 1.5, 1.5, 2.5, 'marble'); bx(s, X - .5, Y - .5, 2.5, L + 1, 2.5, 1, 'marble')
def frise(s, x0, x1, y, z, k='blueD'):
    """triglyphes le long d'une façade +Y"""
    X = x0 + 1
    while X < x1 - 1: s.poly([(X, y, z), (X + 1.2, y, z), (X + 1.2, y, z + 2.4), (X, y, z + 2.4)], k); X += 3
def acrotere(s, X, Y, Z):
    if s.ruine: return
    sx, sy = pr(X, Y, Z); sx, sy = round(sx), round(sy); d = s.D
    d.polygon([(sx - 2, sy), (sx + 2, sy), (sx, sy - 4)], fill=s.c('gold')); s.px(sx - 1, sy - 1, 'goldH'); s.px(sx, sy - 3, 'goldH')

# ---------------- bâtiments ----------------
def temple(s, i0, j0):
    x, y = i0 * T + 2, j0 * T + 2; w = d = 3 * T - 4
    bx(s, x, y, 0, w, d, 2, 'marble'); bx(s, x + 2, y + 2, 2, w - 4, d - 4, 2, 'marble'); bx(s, x + 4, y + 4, 4, w - 8, d - 8, 2, 'marble')
    xs = [x + 6 + k * (w - 12) / 4 for k in range(5)]; ys = [y + 6 + k * (d - 12) / 4 for k in range(5)]
    for cx in xs[:-1]: col(s, cx, y + 6, 6, 22)
    for cy in ys[1:-1]: col(s, x + 6, cy, 6, 22)
    bx(s, x + 9, y + 9, 6, w - 18, d - 18, 22, 'stone')
    # porte dorée encadrée + statue d'Athéna dans la pénombre
    s.poly([(x + w / 2 - 5, y + d - 9, 6), (x + w / 2 + 5, y + d - 9, 6), (x + w / 2 + 5, y + d - 9, 21), (x + w / 2 - 5, y + d - 9, 21)], 'marbleS')
    s.poly([(x + w / 2 - 4, y + d - 9, 6), (x + w / 2 + 4, y + d - 9, 6), (x + w / 2 + 4, y + d - 9, 20), (x + w / 2 - 4, y + d - 9, 20)], 'gold')
    s.line((x + w / 2, y + d - 9, 6), (x + w / 2, y + d - 9, 20), 'bro')
    for zz in (9, 14): s.wpx(x + w / 2 - 2, y + d - 9, zz, 'goldH'); s.wpx(x + w / 2 + 2, y + d - 9, zz, 'goldH')
    for cx in xs: col(s, cx, y + d - 6, 6, 22)
    for cy in ys[:-1]: col(s, x + w - 6, cy, 6, 22)
    # escalier frontal
    marches(s, x + w / 2 - 8, y + d, 16, 3, 'marble', 1.6) if False else None
    bx(s, x + 3, y + 3, 28, w - 6, d - 6, 4, 'marble')
    frise(s, x + 3, x + w - 3, y + d - 3, 28.8, 'blue')
    s.line((x + 3, y + d - 3, 31.6), (x + w - 3, y + d - 3, 31.6), 'gold')
    roof_y(s, x + 3, y + 3, 32, w - 6, d - 6, 13, 'tile', 'marble')
    cx, cy = pr(x + w / 2, y + d - 3, 37); s.d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=s.c('gold')); s.px(cx - 1, cy - 1, 'goldH')
    acrotere(s, x + w / 2, y + d - 3, 45); acrotere(s, x + 3, y + d - 3, 32.5); acrotere(s, x + w - 3, y + d - 3, 32.5)
    brasero(s, x - 1, y + d + 1); brasero(s, x + w + 1, y + d - 8)

def bibliotheque(s, i0, j0):
    x, y = i0 * T + 3, j0 * T + 3; w = d = 3 * T - 6
    bx(s, x - 1, y - 1, 0, w + 2, d + 2, 3, 'marble')
    bx(s, x + 2, y + 2, 3, w - 4, d - 4, 20, 'marble')
    # fenêtres hautes du rez-de-chaussée
    for k in range(2):
        cy = y + 9 + k * (d - 18); cx = x + 9 + k * (w - 18)
        s.poly([(x + w - 2, cy - 2, 9), (x + w - 2, cy + 2, 9), (x + w - 2, cy + 2, 17), (x + w - 2, cy - 2, 17)], 'blueD')
        s.line((x + w - 2, cy - 2, 17.5), (x + w - 2, cy + 2, 17.5), 'marbleH')
    for k in range(5):
        cy = y + 4 + k * (d - 8) / 4; col(s, x + w - 2, cy, 3, 20)
        cx = x + 4 + k * (w - 8) / 4; col(s, cx, y + d - 2, 3, 20)
    s.poly([(x + w / 2 - 5, y + d - 2, 3), (x + w / 2 + 5, y + d - 2, 3), (x + w / 2 + 5, y + d - 2, 17), (x + w / 2 - 5, y + d - 2, 17)], 'marbleS')
    s.poly([(x + w / 2 - 4, y + d - 2, 3), (x + w / 2 + 4, y + d - 2, 3), (x + w / 2 + 4, y + d - 2, 15), (x + w / 2 - 4, y + d - 2, 15)], 'dark')
    s.poly([(x + w / 2 - 3, y + d - 2, 3), (x + w / 2 + 3, y + d - 2, 3), (x + w / 2 + 3, y + d - 2, 13), (x + w / 2 - 3, y + d - 2, 13)], 'gold')
    s.line((x + w / 2, y + d - 2, 3), (x + w / 2, y + d - 2, 13), 'bro')
    bx(s, x, y, 23, w, d, 3, 'blue')
    frise(s, x, x + w, y + d, 23.3, 'blueH')
    bx(s, x + 5, y + 5, 26, w - 10, d - 10, 13, 'marble')
    for k in range(3):
        cy = y + 9 + k * (d - 18) / 2
        s.poly([(x + w - 5, cy - 2.5, 27.5), (x + w - 5, cy + 2.5, 27.5), (x + w - 5, cy + 2.5, 36.5), (x + w - 5, cy - 2.5, 36.5)], 'marbleS')
        s.poly([(x + w - 5, cy - 2, 28), (x + w - 5, cy + 2, 28), (x + w - 5, cy + 2, 36), (x + w - 5, cy - 2, 36)], 'blueD')
        s.line((x + w - 5, cy, 28), (x + w - 5, cy, 36), 'blueS')
        cx = x + 9 + k * (w - 18) / 2
        s.poly([(cx - 2.5, y + d - 5, 27.5), (cx + 2.5, y + d - 5, 27.5), (cx + 2.5, y + d - 5, 36.5), (cx - 2.5, y + d - 5, 36.5)], 'marbleS')
        s.poly([(cx - 2, y + d - 5, 28), (cx + 2, y + d - 5, 28), (cx + 2, y + d - 5, 36), (cx - 2, y + d - 5, 36)], 'blueD')
        s.line((cx, y + d - 5, 28), (cx, y + d - 5, 36), 'blueS')
        s.wpx(cx - 1, y + d - 5, 34, 'goldH')
    roof_y(s, x + 4, y + 4, 39, w - 8, d - 8, 11, 'blue', 'marble')
    cx, cy = pr(x + w / 2, y + d - 4, 43); s.d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=s.c('gold')); s.px(cx - 1, cy - 1, 'out'); s.px(cx + 1, cy - 1, 'out')
    # lutrin avec parchemin + pots
    if not s.ruine:
        bx(s, x + 6, y + d + 4, 0, 1.5, 1.5, 6, 'wood'); s.poly([(x + 4, y + d + 3, 6), (x + 10, y + d + 3, 6), (x + 10, y + d + 7, 8), (x + 4, y + d + 7, 8)], 'awnW')
        s.line((x + 5, y + d + 5, 7), (x + 9, y + d + 5, 7), 'woodS')
    pot_fleurs(s, x + w / 2 - 8, y + d + 2, 'flowW'); pot_fleurs(s, x + w / 2 + 8, y + d + 2, 'blueH')

def forge(s, i0, j0, lv):
    x, y = i0 * T + 6, j0 * T + 6; w, d = 2 * T + 2, 2 * T
    if lv == 1:
        bx(s, x, y, 0, w, d, 16, 'wood')
        for z in range(3, 16, 4): s.line((x, y + d, z), (x + w, y + d, z), 'woodS'); s.line((x + w, y, z), (x + w, y + d, z), 'woodD')
        roof_x(s, x - 2, y - 2, 16, w + 4, d + 4, 12, 'thatch', 'wood')
    elif lv == 2:
        bx(s, x, y, 0, w, d, 18, 'stone')
        bx(s, x + 4, y + 4, 18, 7, 7, 20, 'stone')
        roof_x(s, x - 2, y - 2, 18, w + 4, d + 4, 12, 'tile', 'stone')
        bx(s, x + 4, y + 4, 30, 7, 7, 10, 'stone')
    else:
        bx(s, x - 2, y - 2, 0, w + 4, d + 4, 22, 'stone')
        bx(s, x - 2, y - 2, 22, w + 4, d + 4, 3, 'bro')
        bx(s, x + 3, y + 3, 25, 9, 9, 22, 'bro')
        roof_x(s, x - 3, y - 3, 25, w + 6, d + 6, 13, 'bro', 'stone')
        bx(s, x + 3, y + 3, 34, 9, 9, 14, 'bro')
    yf = y + d + (2 if lv == 3 else 0)
    # fenêtre rougeoyante sur le côté
    for (a, b) in (((x + w + (2 if lv == 3 else 0), y + 6), (x + w + (2 if lv == 3 else 0), y + 11)),):
        s.poly([(a[0], a[1], 6), (b[0], b[1], 6), (b[0], b[1], 11), (a[0], a[1], 11)], 'dark'); s.poly([(a[0], a[1] + 1, 6), (b[0], b[1] - 1, 6), (b[0], b[1] - 1, 9), (a[0], a[1] + 1, 9)], 'fire')
    # foyer en arche
    s.poly([(x + 7, yf, 0), (x + 19, yf, 0), (x + 19, yf, 11), (x + 7, yf, 11)], 'stoneS')
    s.poly([(x + 8, yf, 0), (x + 18, yf, 0), (x + 18, yf, 10), (x + 8, yf, 10)], 'dark')
    s.poly([(x + 9, yf, 0), (x + 17, yf, 0), (x + 17, yf, 7), (x + 9, yf, 7)], 'fire')
    s.poly([(x + 11, yf, 0), (x + 15, yf, 0), (x + 15, yf, 4.5), (x + 11, yf, 4.5)], 'fireH')
    # enclume sur billot, marteau, tonneau d'eau, râtelier d'armes, caisses
    if not s.ruine:
        bx(s, x + w + 4, y + d - 10, 0, 4, 4, 3, 'wood'); bx(s, x + w + 3, y + d - 11, 3, 6, 6, 1.5, 'stoneS'); bx(s, x + w + 2, y + d - 11, 4.5, 9, 5, 2, 'dark')
        s.line((x + w + 5, y + d - 8, 6.6), (x + w + 9, y + d - 6, 7.5), 'woodH'); s.wpx(x + w + 9, y + d - 6, 8, 'stoneD')
        tonneau(s, x + w + 6, y + d + 4)
        bx(s, x - 6, y + d - 12, 0, 1.5, 1.5, 9, 'wood'); bx(s, x - 6, y + d - 2, 0, 1.5, 1.5, 9, 'wood'); s.line((x - 5, y + d - 12, 8), (x - 5, y + d - 1, 8), 'woodH')
        for k in range(3):
            Y = y + d - 10 + k * 3.5; s.line((x - 5, Y, 1), (x - 5, Y, 11), 'stoneH'); s.wpx(x - 5, Y, 11.5, 'stoneH'); s.line((x - 6, Y, 3), (x - 4, Y, 3), 'bro')
        caisse(s, x + 22, y + d + 3); caisse(s, x + 22, y + d + 3, 4, 3)
    zt = {1: 30, 2: 42, 3: 50}[lv]; sx, sy = pr(x + 8, y + 8, zt)
    for k, (dx, dy, r) in enumerate(((0, 0, 2), (2, -5, 3), (5, -11, 3.5))):
        s.d.ellipse([sx + dx - r, sy + dy - r, sx + dx + r, sy + dy + r], fill=s.c(('smoke', 'smokeH', 'smokeH')[k]))
    s.d.ellipse([sx - 1, sy + 2, sx + 1, sy + 3], fill=s.c('fireH'))

def stade(s, i0, j0):
    cx, cy = i0 * T + 24, j0 * T + 24
    ell_ring(s, cx, cy, 0, 23, 'trackS'); ell_ring(s, cx, cy, 1, 22, 'track')
    ell_ring(s, cx, cy, 1, 15, 'line'); ell_ring(s, cx, cy, 1, 14, 'grass')
    for r in (18.5,):
        pts = [pr(cx + r * math.cos(t), cy + r * math.sin(t), 1) for t in [i * 2 * math.pi / 64 for i in range(65)]]
        if not s.ruine: s.D.line(pts, fill=s.c('line'))
    if not s.ruine:
        for k in range(4): s.line((cx + 15 + k * 2, cy - .5, 1), (cx + 15 + k * 2, cy + .5, 1), 'line')        # ligne de départ
        s.line((cx + 15, cy, 1), (cx + 22, cy, 1), 'line')
        for (dx, dy) in ((-6, 17), (6, 17)):                                                                       # haies
            X, Y = cx + dx, cy + dy; s.line((X - 2, Y, 1), (X - 2, Y, 4), 'awnW'); s.line((X + 2, Y, 1), (X + 2, Y, 4), 'awnW'); s.line((X - 2, Y, 4), (X + 2, Y, 4), 'red')
    # gradins en trois rangs à l'arrière
    for k in range(3): bx(s, cx - 15, cy - 28 + k * 2.5, 0, 30, 2.5, 9 - 3 * k, 'marble')
    bx(s, cx - 15, cy - 28, 9, 30, 2, 2, 'marble')
    for k, c in enumerate(('blue', 'red', 'blue', 'red')):
        X, Y = cx - 15 + k * 10, cy - 28
        s.line((X, Y, 11), (X, Y, 22), 'wood'); s.poly([(X, Y, 22), (X + 6, Y, 20), (X, Y, 18)], c)
    # spectateurs (points de couleur sur les gradins)
    if not s.ruine:
        rr = random.Random(4)
        for k in range(3):
            for t in range(2, 29, 3):
                if rr.random() < .55: s.wpx(cx - 15 + t + rr.random(), cy - 27 + k * 2.5, 9 - 3 * k + 1.5, rr.choice(('red', 'blue', 'awnW', 'gold', 'skin')))
    # podium
    for (dx, h, m) in ((-4, 2, 'stone'), (0, 3.5, 'gold'), (4, 1.5, 'bro')):
        bx(s, cx + dx - 2, cy - 2, 1, 4, 4, h, m)

def agora(s, i0, j0):
    x, y = i0 * T + 2, j0 * T + 2; w, d = 3 * T - 4, 2 * T - 2
    bx(s, x, y, 0, w, d, 2, 'marble')
    bx(s, x + 2, y + 2, 2, w - 4, 8, 16, 'stone')
    # portes de boutiques au fond de la stoa
    for k in range(4):
        X = x + 6 + k * (w - 12) / 3
        s.poly([(X - 2, y + 10, 2), (X + 2, y + 10, 2), (X + 2, y + 10, 10), (X - 2, y + 10, 10)], 'dark')
        s.poly([(X - 2, y + 10, 10), (X + 2, y + 10, 10), (X + 2, y + 10, 12), (X - 2, y + 10, 12)], ('red', 'blue', 'goldH', 'leaf')[k])
    for k in range(7):
        col(s, x + 4 + k * (w - 8) / 6, y + d - 4, 2, 16)
    for k in range(3): col(s, x + w - 4, y + 6 + k * (d - 10) / 2, 2, 16)
    bx(s, x, y, 18, w, d, 2, 'marble')
    frise(s, x, x + w, y + d, 18.2, 'tileS')
    roof_x(s, x - 1, y - 1, 20, w + 2, d + 2, 9, 'tile', 'marble')
    # étals devant
    for k, (X, c) in enumerate(((x + 6, 'red'), (x + 26, 'blue'))):
        Y = y + d + 5
        bx(s, X, Y, 0, 12, 6, 5, 'wood')
        if s.ruine: continue
        s.poly([(X - 1, Y - 1, 12), (X + 13, Y - 1, 12), (X + 13, Y + 8, 8), (X - 1, Y + 8, 8)], c)
        for t in range(0, 14, 4): s.line((X - 1 + t, Y + 8, 8), (X - 1 + t, Y - 1, 12), 'awnW')
        s.line((X + 1, Y, 5), (X + 1, Y, 9), 'wood'); s.line((X + 11, Y, 5), (X + 11, Y, 9), 'wood')
        for t in range(3):
            px, py = pr(X + 2 + t * 4, Y + 3, 6); s.D.ellipse([px - 1.5, py - 1.5, px + 1.5, py + 1.5], fill=s.c(('fire', 'leafH', 'goldH')[t])); s.px(px - 1, py - 1, 'awnW')
    amphore(s, x + w - 2, y + d + 3); amphore(s, x + w + 1, y + d + 1); amphore(s, x + 2, y + d + 13, 0, ('blue', 'blueS', 'blueH'))
    caisse(s, x + 20, y + d + 12, 0, 3.5)

def colisee(s, i0, j0):
    cx, cy = i0 * T + 24, j0 * T + 24; R = 23
    Hh = 22 if not s.ruine else max(8, min(22, int(s.ruine(cx, cy))))
    r0 = s.ruine; s.ruine = None                  # dessiné à la hauteur Hh, les brèches sont ajoutées après
    cylinder(s, cx, cy, 0, R, Hh, 'stone', 'stoneS', 'stoneH')
    for z in (11, 21):
        if z < Hh:
            pts = [pr(cx + R * math.cos(t), cy + R * math.sin(t), z) for t in [-math.pi / 4 + i * math.pi / 32 for i in range(33)]]; s.D.line(pts, fill=s.c('stoneH'))
    # gradins intérieurs : anneaux concentriques qui descendent vers l'arène
    ell_ring(s, cx, cy, Hh, R - 1, 'stoneH')
    for k in range(6):
        ell_ring(s, cx, cy, Hh - 1.6 * k, R - 3 - 1.6 * k, ('stone', 'stoneS')[k % 2])
    za = Hh - 10
    ell_ring(s, cx, cy, za, R - 13, 'stoneD'); ell_ring(s, cx, cy, za, R - 14, 'sand'); ell_ring(s, cx, cy, za, 6, 'sandS'); ell_ring(s, cx, cy, za, 5, 'sand')
    # rebord avant redessiné par-dessus les gradins
    pts = [pr(cx + R * math.cos(t), cy + R * math.sin(t), Hh) for t in [-math.pi / 4 + i * math.pi / 32 for i in range(33)]]
    pts += [pr(cx + (R - 3) * math.cos(t), cy + (R - 3) * math.sin(t), Hh) for t in [math.pi * .75 - i * math.pi / 32 for i in range(33)]]
    s.spoly(pts, 'stoneH')
    # arcades sur deux étages
    for tier, z0 in enumerate((2, 12)):
        if z0 + 7 > Hh: continue
        for k in range(14):
            t = -math.pi / 4 + .25 + k * (math.pi - .5) / 13
            X, Y = cx + R * math.cos(t), cy + R * math.sin(t); sx, sy = pr(X, Y, z0); sx, sy = round(sx), round(sy)
            s.D.rectangle([sx - 1, sy - 6, sx + 1, sy], fill=s.c('dark')); s.px(sx, sy - 7, 'dark', True)
            s.px(sx - 2, sy - 7, 'stoneH', True); s.px(sx + 2, sy - 7, 'stoneH', True)
            if tier == 0: s.px(sx, sy - 1, 'sand', True)
    s.ruine = r0
    if s.ruine:                                   # brèches : pans de mur cassés le long du rebord
        rr = random.Random(7)
        for t in sorted([i * 2 * math.pi / 22 for i in range(22)], key=lambda t: math.sin(t + math.pi / 4)):
            X, Y = cx + (R - 1.5) * math.cos(t), cy + (R - 1.5) * math.sin(t); h = rr.choice((0, 0, 2, 4, 6, 9))
            if h: r1 = s.ruine; s.ruine = None; bx(s, X - 1.5, Y - 1.5, Hh, 3, 3, h, 'stone'); s.ruine = r1
        s.debris += [(cx + R * math.cos(t), cy + R * math.sin(t), 'stone') for t in (0, .8, 1.6, 2.4)]
        return
    for k, c in enumerate(('red', 'blue', 'red')):
        t = math.pi * 1.1 + k * .5; X, Y = cx + R * math.cos(t), cy + R * math.sin(t)
        s.line((X, Y, Hh), (X, Y, Hh + 10), 'wood'); s.poly([(X, Y, Hh + 10), (X + 5, Y - 5, Hh + 9), (X, Y, Hh + 7)], c)
    brasero(s, cx + 15, cy + 20); brasero(s, cx + 22, cy + 12)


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


P.update({'dirtT': (176, 132, 88), 'dirtTH': (196, 156, 108), 'rope': (214, 190, 140), 'portB': (60, 150, 230), 'portH': (170, 230, 255), 'portD': (34, 90, 170), 'rune': (130, 230, 255)})
def chantier(s, i0, j0):
    x, y = i0 * T + 3, j0 * T + 3; w = d = 3 * T - 6
    s.poly([(x, y, 0), (x + w, y, 0), (x + w, y + d, 0), (x, y + d, 0)], 'dirtT')
    for k in range(40):
        s.wpx(x + random.random() * w, y + random.random() * d, 0, random.choice(('dirt', 'dirtTH', 'dirtS')))
    pts = [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]
    for (X, Y) in pts: bx(s, X - 1, Y - 1, 0, 2, 2, 9, 'wood')
    for (a, b) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        (X1, Y1), (X2, Y2) = pts[a], pts[b]
        s.line((X1, Y1, 7), (X2, Y2, 7), 'rope')
    # panneau
    X, Y = x + w - 6, y + d
    bx(s, X - .5, Y - .5, 0, 1, 1, 12, 'wood')
    s.poly([(X - 6, Y, 9), (X + 6, Y, 9), (X + 6, Y, 17), (X - 6, Y, 17)], 'woodH')
    s.line((X - 4, Y, 13), (X + 4, Y, 13), 'woodS')
    # tas de pierres + planches
    bx(s, x + 6, y + 6, 0, 10, 4, 2, 'wood'); bx(s, x + 7, y + 6, 2, 9, 4, 2, 'wood')
    for (dx, dy) in ((26, 8), (30, 11), (28, 13)):
        sx, sy = pr(x + dx, y + dy, 2); s.d.ellipse([sx - 3, sy - 2, sx + 3, sy + 2], fill=s.c('stone')); s.px(sx - 1, sy - 1, 'stoneH')

def portail(s, i0, j0):
    x, y = i0 * T + 1, j0 * T + 1; w = d = 2 * T - 2; py = y + d / 2
    bx(s, x - 2, y - 2, 0, w + 4, d + 4, 2, 'marble'); bx(s, x + 1, y + 1, 2, w - 2, d - 2, 2, 'marble')
    s.line((x - 2, y + d + 2, 2), (x + w + 2, y + d + 2, 2), 'gold')
    cx, zb = x + w / 2, 4
    def arche(rr, zt):
        pts = [(cx - rr, py, zb), (cx + rr, py, zb)]
        pts += [(cx + rr * math.cos(t), py, zt + rr * math.sin(t)) for t in [k * math.pi / 20 for k in range(21)]]
        return pts
    # pilier arrière (gauche écran) d'abord, puis le voile lumineux, puis le pilier avant
    bx(s, x + 1, py - 2, 4, 4, 4, 38, 'marble')
    s.poly(arche(12, 26), 'portD'); s.poly(arche(10.5, 26), 'portB'); s.poly(arche(7, 25), 'portH'); s.poly(arche(3, 24), 'awnW')
    random.seed(9)
    for k in range(18):
        t = k * .55; rr = 1.5 + k * .55
        s.wpx(cx + rr * math.cos(t), py, 20 + rr * math.sin(t) * 1.3, 'awnW' if k % 3 else 'rune')
    bx(s, x + w - 5, py - 2, 4, 4, 4, 38, 'marble')
    for X in (x + 3, x + w - 3):
        for z in (12, 20, 28, 36): s.wpx(X, py + 2, z, 'gold')
    bx(s, x - 2, py - 4, 42, w + 4, 8, 4, 'marble'); s.line((x - 2, py + 4, 44), (x + w + 2, py + 4, 44), 'gold')
    s.poly([(x - 2, py + 4, 46), (x + w + 2, py + 4, 46), (cx, py + 4, 55)], 'marble')
    s.poly([(x + 3, py + 4, 47), (x + w - 3, py + 4, 47), (cx, py + 4, 53)], 'blue')
    sx, sy = pr(cx, py + 4, 49.5); s.d.ellipse([sx - 1.5, sy - 1.5, sx + 1.5, sy + 1.5], fill=s.c('goldH'))
    for (dx, dz) in ((-14, 30), (15, 22), (-10, 50), (13, 44), (0, 60)):
        s.wpx(cx + dx, py + 5, dz, 'rune')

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
    outline_im(im); return im

VOFF = {}
if __name__ == '__main__':
    base = island()
    outline_im(base.im)
    bb = base.im.getbbox(); base.im = base.im.crop(bb); ox, oy = bb[0], bb[1]
    base.im.save(OUT + '/ile.png')
    pos = {'ile': [base.im.width, base.im.height]}
    def depthkey(X, Y): return round(X + Y)
    draws = {k: (lambda k: (lambda s: {'temple': temple, 'bibliotheque': bibliotheque, 'colisee': colisee, 'stade': stade, 'agora': agora}[k](s, BATS[k][0], BATS[k][1])))(k) for k in ('temple', 'bibliotheque', 'colisee', 'stade', 'agora')}
    for lv in (1, 2, 3): draws[f'forge{lv}'] = (lambda l: (lambda s: forge(s, BATS['forge'][0], BATS['forge'][1], l)))(lv)
    for k, f in draws.items():
        s = C(); f(s); outline_im(s.im); b = s.im.getbbox(); im = s.im.crop(b); im.save(f'{OUT}/{k}.png')
        key = 'forge' if k.startswith('forge') else k; i0, j0, ni, nj, _ = BATS[key]
        pos[k] = [b[0] - ox, b[1] - oy, im.width, im.height, depthkey((i0 + ni / 2) * T, (j0 + nj / 2) * T)]
    for k, f, X, Y in (('d_colonne', d_colonne, 16 * T - 3, 16 * T - 3), ('d_colonne2', d_colonne, 16 * T - 3, 19 * T + 3), ('d_statue', d_statue, 19 * T + 3, 16 * T - 3), ('d_fontaine', d_fontaine, 17.5 * T, 17.5 * T)):
        s = C(); f(s, X, Y); outline_im(s.im); b = s.im.getbbox(); im = s.im.crop(b)
        if not k.endswith('2'): im.save(f'{OUT}/{k}.png')
        pos[k] = [b[0] - ox, b[1] - oy, im.width, im.height, depthkey(X, Y)]
    # terrains à bâtir + portail
    plots = []
    for n, (i0, j0) in enumerate(PLOTS):
        s = C(); random.seed(40 + n); chantier(s, i0, j0); outline_im(s.im); b = s.im.getbbox(); im = s.im.crop(b)
        if n == 0: im.save(f'{OUT}/chantier.png')
        plots.append([b[0] - ox, b[1] - oy, im.width, im.height, depthkey((i0 + 1.5) * T, (j0 + 1.5) * T)])
    pos['plots'] = plots
    s = C(); portail(s, *PORTAIL[:2]); outline_im(s.im); b = s.im.getbbox(); im = s.im.crop(b); im.save(f'{OUT}/portail.png')
    pos['portail'] = [b[0] - ox, b[1] - oy, im.width, im.height, depthkey((PORTAIL[0] + 1) * T, (PORTAIL[1] + 1) * T)]
    # végétation : une image par sorte et taille
    veg = []
    for (kind, sz, X, Y) in plants():
        name = f'v_{kind}_{int(sz * 10)}'
        if name not in VOFF:
            im, off = spr(lambda s, kind=kind, sz=sz: VEG[kind](s, sz)); im.save(f'{OUT}/{name}.png'); VOFF[name] = (off, im.size)
        (offx, offy), (w, h) = VOFF[name]
        sx, sy = pr(X, Y, 0); veg.append([name, round(sx + offx - ox), round(sy + offy - oy), w, h, depthkey(X, Y)])
    pos['veg'] = veg
    hs = Image.new('RGBA', (48, 26))
    for t in (1, 2, 3): hs.alpha_composite(hero_mini(t), (16 * (t - 1), 0))
    hs.save(OUT + '/heros.png')
    HX, HY = 18 * T + 10, 18 * T + 2
    hx, hy = pr(HX, HY, 0); pos['heros'] = [round(hx - ox - 8), round(hy - oy - 25), 16, 26, depthkey(HX, HY)]
    json.dump(pos, open(OUT + '/positions.json', 'w'))
    print(len(veg), 'plantes', pos['ile'])
