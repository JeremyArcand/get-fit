from enemies import *
from sprites import P
import math, random

BASE = dict(P)
def swap(m):
    for k, v in m.items(): P[k] = v
def reset():
    P.clear(); P.update(BASE)

def kit(gold):
    return ('gold', 'goldS', 'goldH') if gold else ('bronze', 'bronzeS', 'bronzeH')

def helmet(s, cx, top, w, gold, crest='red'):
    m, ms, mh = kit(gold)
    s.d.pieslice([cx - w, top + s.oy if hasattr(s, 'oy') else top, cx + w, top + 2 * w + (s.oy if hasattr(s, 'oy') else 0)], 180, 360, fill=s.c(m))
    s.rect(cx - w, top + w - 1, cx + w, top + w, ms); s.px(cx - w + 2, top + 2, mh); s.px(cx - w + 3, top + 2, mh)
    for i in range(9):
        a = math.pi * (1 - i / 8); x = cx + int((w - 1) * math.cos(a)); y = top - 1 - int(3 * math.sin(a))
        s.rect(x - 1, y - 1, x + 1, y, crest)

def plate(s, x0, y0, x1, y1, gold):
    m, ms, mh = kit(gold)
    s.rect(x0, y0, x1, y1, m); s.rect(x0, y0, x1, y0, mh); s.rect(x0, y1, x1, y1, ms)
    for x in range(x0 + 2, x1, 5): s.px(x, y0 + 2, mh)

def shield(s, cx, cy, r, gold):
    m, ms, mh = kit(gold)
    shade_round(s, cx, cy, r, m, ms, mh)
    s.poly([(cx - 2, cy + 2), (cx, cy - 3), (cx + 2, cy + 2)], 'out')

def spikes(s, pts, k='spike'):
    for x, y in pts: s.poly([(x - 2, y), (x, y - 5), (x + 2, y)], k)

def glow_eyes(s, pts, k='glowY'):
    for x, y in pts: s.rect(x, y, x + 1, y, k)

def aura(s, seed, k):
    R = random.Random(seed); a = s.im.load(); w, h = s.im.size
    for _ in range(26):
        x, y = R.randrange(w), R.randrange(h)
        if a[x, y][3] == 0: s.px(x, y - (s.oy if hasattr(s, 'oy') else 0), k)

# ---- équipement par ennemi (vétéran = bronze, corrompu = or)
def bands(s, xs, y0, y1, w, g):
    m, ms, mh = kit(g)
    for x in xs: s.rect(x, y0, x + w, y1, m); s.rect(x, y0, x + w, y0, mh); s.rect(x, y1, x + w, y1, ms)

def eq_satyre(s, g):
    m, ms, mh = kit(g)
    s.line([(9, 42), (15, 0)], 'wood', 2); s.poly([(14, 2), (15, -6), (18, 2)], 'steel'); s.px(15, -2, 'steelH')
    helmet(s, 28, 1, 7, g, 'blue')
    plate(s, 20, 21, 38, 33, g); s.line([(29, 22), (29, 32)], ms)
    s.ell(15, 19, 23, 26, m); s.ell(35, 19, 43, 26, m); s.px(17, 20, mh); s.px(37, 20, mh)
    shield(s, 44, 32, 7, g)
def eq_sanglier(s, g):
    m, ms, mh = kit(g)
    s.poly([(30, 17), (20, 21), (13, 27), (20, 30), (31, 26)], m); s.line([(20, 21), (30, 17)], mh)
    for (x, y) in ((16, 27), (22, 24), (27, 22)): s.px(x, y, mh)
    s.rect(16, 26, 19, 29, 'out'); s.rect(17, 27, 18, 27, 'eyeR')
    for x in range(34, 74, 6): s.poly([(x, 12 - max(0, 5 - abs(x - 48) // 4)), (x + 2, 1 + abs(x - 48) // 6), (x + 4, 12 - max(0, 5 - abs(x - 48) // 4))], 'spike'); s.px(x + 2, 3 + abs(x - 48) // 6, 'steelH')
    s.rect(9, 30, 11, 32, 'steel'); s.rect(15, 36, 17, 38, 'steel')
    bands(s, (36, 44, 70, 78), 50, 53, 4, g)
def eq_lion(s, g):
    m, ms, mh = kit(g)
    s.rect(12, 21, 32, 24, m); s.rect(12, 21, 32, 21, mh); s.ell(19, 18, 25, 24, 'red' if not g else 'blue'); s.px(21, 19, 'white')
    s.poly([(14, 21), (10, 14), (17, 19)], m); s.poly([(30, 21), (34, 14), (27, 19)], m)
    for (x, y) in ((9, 40), (7, 28), (12, 16), (26, 9), (40, 16), (43, 40)): s.ell(x - 2, y - 2, x + 2, y + 2, m); s.px(x - 1, y - 1, mh)
    bands(s, (38, 50, 72, 82), 52, 55, 6, g)
    for x in (38, 50, 72, 82): s.rect(x - 1, 60, x + 7, 63, 'steel'); s.px(x, 63, 'steelH'); s.px(x + 3, 63, 'steelH'); s.px(x + 6, 63, 'steelH')
def eq_cyclope(s, g):
    m, ms, mh = kit(g)
    s.d.pieslice([21, 2, 43, 24], 180, 360, fill=s.c(m)); s.rect(21, 12, 43, 13, ms)
    s.poly([(21, 8), (14, 0), (19, 6)], 'horn'); s.poly([(43, 8), (50, 0), (45, 6)], 'horn')
    plate(s, 16, 30, 46, 46, g); s.line([(31, 31), (31, 45)], ms)
    s.ell(46, 22, 60, 32, m); s.ell(47, 23, 55, 27, mh); s.ell(4, 22, 16, 30, m)
    bands(s, (4, 51), 40, 44, 8, g)
    shade_round(s, 7, 8, 7, 'steel', 'steelS', 'steelH'); spikes(s, [(2, 4), (12, 4), (7, 1), (3, 12), (11, 12)], 'steelH')
def eq_talos(s, g):
    m, ms, mh = kit(True)
    s.poly([(22, 4), (24, -2), (28, 3), (32, -4), (36, 3), (40, -2), (42, 4)], m)
    for x in (2, 50):
        s.rect(x, 18, x + 12, 26, m); s.rect(x, 18, x + 12, 18, mh)
        spikes(s, [(x + 3, 18), (x + 9, 18)], 'goldH')
    for (x, y) in ((18, 30), (44, 30), (18, 44), (44, 44)): s.rect(x, y, x + 2, y + 2, 'glowO')
    shield(s, 8, 44, 10, True)
def eq_minotaure(s, g):
    m, ms, mh = kit(g)
    s.d.pieslice([30, -4 + s.oy, 50, 16 + s.oy], 180, 360, fill=s.c(m)); s.rect(30, 5, 50, 6, ms); s.px(33, 1, mh)
    plate(s, 36, 38, 64, 44, g); s.line([(38, 44), (46, 54)], m, 2); s.line([(62, 44), (54, 54)], m, 2)
    s.ell(64, 26, 78, 36, m); s.ell(66, 27, 72, 31, mh); s.ell(6, 26, 20, 36, m)
    bands(s, (8, 65), 46, 50, 11, g)
    s.poly([(6, 14), (-4, 4), (-4, 28)], m); s.poly([(6, 14), (18, 2), (18, 28)], m); s.rect(3, 12, 8, 17, ms)
def eq_meduse(s, g):
    m, ms, mh = kit(True)
    s.poly([(24, 10), (26, 6), (29, 9), (32, 4), (35, 9), (38, 6), (40, 10)], m)
    plate(s, 23, 27, 45, 33, g); s.ell(40, 25, 50, 31, kit(g)[0])
    bands(s, (8, 44), 26, 28, 6, g)
    shield(s, 54, 36, 9, g); s.ell(50, 32, 58, 40, 'med'); s.ell(52, 34, 56, 38, 'snakeS')
def eq_cerbere(s, g):
    m, ms, mh = kit(g)
    for (hx, hy) in CERB_HEADS:
        s.rect(hx - 14, hy - 3, hx - 2, hy - 1, 'steel'); s.rect(hx - 14, hy - 3, hx - 2, hy - 3, 'steelH')
    for i in range(3):
        cx, cy = collar(i)
        s.rect(cx - 5, cy - 3, cx + 5, cy + 3, m); s.rect(cx - 5, cy - 3, cx + 5, cy - 3, mh)
        for sx in (cx - 5, cx - 1, cx + 3): s.poly([(sx, cy + 3), (sx + 1, cy + 7), (sx + 2, cy + 3)], 'spike')
    s.poly([(58, 29), (74, 26), (90, 30), (74, 31)], m)
    bands(s, (48, 60, 88, 98), 66, 69, 6, g)

EQ = {'satyre': eq_satyre, 'sanglier': eq_sanglier, 'lion': eq_lion, 'cyclope': eq_cyclope, 'talos': eq_talos, 'minotaure': eq_minotaure, 'meduse': eq_meduse, 'cerbere': eq_cerbere}

# ---- couleurs « Corrompu » (une teinte propre à chaque ennemi)
def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
DARK = {
 'satyre': ({'fur': '#4a2f5c', 'furS': '#2e1c3c', 'furH': '#6e4a86', 'skin': '#8c94b0', 'skinS': '#646a86', 'skinH': '#b4bad0', 'horn': '#e0452f', 'hornS': '#8a1f1f'}, [(24, 12), (25, 12)], '#c79bff'),
 'sanglier': ({'boar': '#6e1c1c', 'boarS': '#3e0c0c', 'boarH': '#a83030', 'tusk': '#ffcf3a', 'eyeR': '#ffe14d'}, [(16, 26)], '#ff8c2a'),
 'lion': ({'lion': '#3a3550', 'lionS': '#24203a', 'lionH': '#5a5478', 'mane': '#2f6bd8', 'maneS': '#1b3f8a', 'maneH': '#7fd4ff', 'glowY': '#bff4ff', 'glowO': '#7fd4ff'}, [], '#7fd4ff'),
 'cyclope': ({'cyc': '#b8503a', 'cycS': '#80301f', 'cycH': '#e07a5a', 'eyeB': '#ffcf3a'}, [], '#ff8c2a'),
 'talos': ({'bronze': '#2a2630', 'bronzeS': '#16131a', 'bronzeH': '#4a4456', 'glowO': '#4fb3ff', 'glowY': '#bff4ff'}, [], '#4fb3ff'),
 'minotaure': ({'mino': '#2a1e22', 'minoS': '#140e10', 'minoH': '#4a3238', 'cloth2': '#3e1c5c', 'cloth2S': '#24103a', 'eyeR': '#ff3b1f', 'horn': '#c9c2d6'}, [], '#ff5a1f'),
 'meduse': ({'med': '#9c7cc8', 'medS': '#6a4c96', 'medH': '#c8b0e8', 'snake': '#7a2c9e', 'snakeS': '#4a1466', 'snakeH': '#c77dff', 'glowY': '#ff5d8f'}, [], '#ff5d8f'),
 'cerbere': ({'dog': '#d8d2e0', 'dogS': '#a49cb0', 'dogH': '#f4f0f8', 'lava': '#4fb3ff', 'eyeR': '#4fb3ff', 'red': '#1d5fa8'}, [], '#7fd4ff'),
}

def glow_outline(s, k):
    a = s.im.load(); w, h = s.im.size; add = []
    for y in range(h):
        for x in range(w):
            if a[x, y][3] == 0:
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and a[nx, ny][3]: add.append((x, y)); break
    for p in add: a[p] = P[k] + (255,)

def make(key, tier):
    fn = dict((k, f) for k, f, *_ in ENN)[key]
    reset()
    if tier == 3:
        cols, eyes, au = DARK[key]
        swap({k: hexc(v) for k, v in cols.items()}); P['aura'] = hexc(au)
    s = fn()
    if tier >= 2:
        EQ[key](s, tier == 3); s.outline()
    if tier == 3:
        glow_outline(s, 'aura'); aura(s, sum(map(ord, key)), 'aura')
    reset(); return s

if __name__ == '__main__':
    import os; os.makedirs('out/variantes', exist_ok=True)
    from PIL import Image
    rows = []
    for key, *_ in ENN:
        ims = []
        for t in (1, 2, 3):
            sp = make(key, t); sp.big(4).save(f'out/variantes/{key}_{t}.png'); ims.append(sp.big(2))
        W = sum(i.width for i in ims) + 40; H = max(i.height for i in ims)
        row = Image.new('RGBA', (W, H + 8), (241, 226, 200, 255)); x = 0
        for i in ims: row.alpha_composite(i, (x, H - i.height)); x += i.width + 20
        rows.append(row)
    for n in range(0, 8, 2):
        a, b = rows[n], rows[n + 1]
        im = Image.new('RGBA', (max(a.width, b.width), a.height + b.height + 10), (241, 226, 200, 255))
        im.alpha_composite(a, (0, 0)); im.alpha_composite(b, (0, a.height + 10)); im.save(f'out/variantes/_p{n // 2}.png')
    print('ok')
