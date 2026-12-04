"""Îles de région (prototype : Arcadie). Même moteur que le village (iso.py) :
   chemin sinueux qui relie le portail d'arrivée, une clairière par niveau (arène pour le boss) et le portail de sortie.
   Sorties : ile_<id>.png, sprites, <id>.json (grille de marche, végétation, clairières, portails)."""
import sys, math, random, json, os
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/regions'
REG = sys.argv[2] if len(sys.argv) > 2 else 'arcadie'
sys.argv = [sys.argv[0], '/tmp/_iso_inutile']
import iso
from iso import T, G, C, pr, outline_im, P, pave
from PIL import Image, ImageDraw
os.makedirs(OUT, exist_ok=True)

CONF = {'arcadie': dict(
    niveaux=list(range(1, 11)), boss={10},
    # entrée (portail 2×2, porte), clairières dans l'ordre, sortie
    entree=(25, 26), porte_e=(24, 27),
    spots=[(20, 28), (14, 28), (9, 25), (6, 20), (6, 14), (10, 9), (15, 6), (20, 6), (25, 8), (23, 13)],
    sortie=(28, 14), porte_s=(27, 16),
    etang=(17.6, 18.4, 2.3, 1.6),
    rt=lambda a: 15.9 + 1.0 * math.sin(a * 2 + .6) + .5 * math.sin(a * 5 + 1) + .25 * math.sin(a * 9 + 3),
    veg=(('pin', 4), ('olivier', 3), ('cypres', 3), ('buisson', 2), ('rocher', 1)), densite=.62),
 'parnasse': dict(
    niveaux=list(range(11, 21)), boss={20},
    entree=(25, 26), porte_e=(24, 27),
    spots=[(20, 28), (14, 28), (9, 25), (5, 20), (6, 14), (9, 8), (14, 5), (19, 5), (24, 7), (23, 12)],
    sortie=(28, 14), porte_s=(27, 16),
    etang=(21.5, 21.0, 1.9, 1.3),
    rt=lambda a: 15.7 + 1.2 * math.sin(a * 3 + 2.1) + .5 * math.sin(a * 7 + .4) + .3 * math.sin(a * 11 + 1),
    veg=(('pin', 5), ('rocher', 3), ('rochers', 2), ('stalag', 3), ('cristal', 1), ('buisson', 1)), densite=.55,
    repere=('grotte', (16, 15))),
 'volcan': dict(
    niveaux=list(range(21, 31)), boss={30},
    entree=(25, 26), porte_e=(24, 27),
    spots=[(20, 28), (14, 28), (9, 25), (5, 20), (6, 14), (9, 8), (14, 5), (19, 5), (24, 7), (23, 12)],
    sortie=(28, 14), porte_s=(27, 16),
    etang=(21.5, 21.0, 2.2, 1.5),
    rt=lambda a: 15.6 + 1.4 * math.sin(a * 2 + 1.1) + .7 * math.sin(a * 6 + .3) + .35 * math.sin(a * 13 + 2),
    veg=(('mort', 4), ('obsidienne', 3), ('rocher', 2), ('fumerolle', 2), ('cristal', 1)), densite=.5,
    repere=('volcan', (16, 15)))}[REG]
THEMES = {'parnasse': {
    # alpage gris-vert, calcaire, chemin de dalles grises, falaise de pierre bleutée
    'grass': (124, 150, 112), 'grass2': (112, 138, 102), 'grassH': (162, 184, 146), 'grassS': (86, 108, 84),
    'grassL': (140, 164, 124), 'grassD': (100, 124, 92), 'grassM': (114, 140, 104),
    'paveG': (96, 98, 104), 'pave': (168, 170, 172), 'paveL': (186, 188, 190), 'paveD': (148, 150, 154), 'paveH': (210, 212, 212), 'paveS': (122, 124, 130),
    'dirt': (120, 116, 118), 'dirtS': (92, 88, 94), 'rock': (140, 140, 150), 'rockS': (108, 108, 120), 'rockD': (78, 78, 92), 'rockH': (172, 172, 180),
    'pin': (58, 104, 82), 'pinS': (40, 78, 66), 'pinD': (26, 54, 50), 'pinH': (96, 140, 108),
    'bui': (96, 128, 96), 'buiS': (70, 100, 76), 'buiD': (50, 76, 60), 'buiH': (136, 164, 124), 'moss': (110, 140, 96),
    'roc': (176, 176, 180), 'rocS': (138, 138, 146), 'rocD': (100, 100, 112), 'rocH': (212, 212, 214),
    'cri': (120, 200, 240), 'criS': (70, 140, 210), 'criD': (44, 90, 170), 'criH': (220, 248, 255),
    'nuit': (22, 20, 30), 'nuitS': (40, 38, 52), 'sand': (196, 194, 186), 'sandS': (156, 156, 152), 'sandH': (222, 220, 214)}}
THEMES['volcan'] = {
    # cendre grise, dalles de basalte, falaise noire veinée de braise, lave à la place de l'eau
    'grass': (78, 70, 68), 'grass2': (70, 62, 60), 'grassH': (110, 100, 94), 'grassS': (50, 44, 44), 'grassL': (92, 84, 80), 'grassD': (62, 56, 54), 'grassM': (74, 66, 64),
    'paveG': (40, 26, 22), 'pave': (120, 92, 80), 'paveL': (140, 110, 96), 'paveD': (102, 78, 68), 'paveH': (170, 138, 118), 'paveS': (78, 58, 50),
    'dirt': (56, 46, 46), 'dirtS': (38, 30, 32), 'rock': (66, 58, 62), 'rockS': (46, 40, 46), 'rockD': (30, 26, 32), 'rockH': (98, 88, 90),
    'pin': (60, 46, 40), 'pinS': (44, 34, 30), 'pinD': (30, 22, 20), 'pinH': (90, 70, 60),
    'bui': (70, 60, 50), 'buiS': (54, 46, 40), 'buiD': (38, 32, 28), 'buiH': (96, 84, 70), 'moss': (110, 60, 40),
    'roc': (72, 66, 76), 'rocS': (50, 46, 56), 'rocD': (30, 28, 36), 'rocH': (120, 114, 130),
    'cri': (255, 120, 60), 'criS': (210, 60, 30), 'criD': (140, 30, 20), 'criH': (255, 230, 150),
    'nuit': (40, 10, 6), 'nuitS': (90, 24, 10), 'sand': (40, 34, 36), 'sandS': (26, 22, 26), 'sandH': (70, 60, 62),
    'water': (255, 128, 40), 'waterS': (214, 64, 22), 'waterH': (255, 226, 130),
    'flowR': (255, 110, 40), 'flowW': (170, 160, 156), 'flowY': (255, 200, 80), 'blueH': (255, 80, 40)}
if REG in THEMES:
    P.update(THEMES[REG]); iso.GRASSES = {P[k] for k in ('grass', 'grassD', 'grassM', 'grassL', 'grassH', 'grassS', 'grass2')}

def t_stalag(s, sz=1.0):
    iso.ombre(s, 6 * sz, 2.5 * sz); cx, cy = pr(0, 0, 0); rnd = random.Random(int(sz * 100) + 3)
    for (dx, h, w) in ((-4, 9, 2.6), (3, 15, 3.4), (0, 22, 4.2), (6, 7, 2.2)):
        h *= sz; w *= sz; x = cx + dx * sz
        s.spoly([(x - w, cy), (x - .5, cy - h), (x + w, cy)], 'rocS'); s.spoly([(x - w, cy), (x - .5, cy - h), (x - .3, cy)], 'roc')
        s.d.line([(x - w * .45, cy - 1), (x - .7, cy - h + 2)], fill=s.c('rocH'))
        for k in range(int(h // 5)): s.px(x + rnd.uniform(-w * .5, w * .5), cy - rnd.uniform(1, h * .7), 'rocD')
def t_cristal(s, sz=1.0):
    cx, cy = pr(0, 0, 0)
    a = Image.new('RGBA', s.im.size); ImageDraw.Draw(a).ellipse([cx - 9 * sz, cy - 4 * sz, cx + 9 * sz, cy + 4 * sz], fill=(120, 200, 240, 60)); s.im.alpha_composite(a)
    iso.rocher_forme(s, cx + 1, cy + 1, 4 * sz, 9)
    for (dx, h, w, t) in ((-3, 11, 2.2, -.25), (1, 16, 2.8, .05), (5, 9, 2, .3)):
        h *= sz; w *= sz; x = cx + dx * sz; tx = x + t * h
        s.spoly([(x - w, cy), (tx - w * .4, cy - h + 3), (tx, cy - h), (tx + w * .4, cy - h + 3), (x + w, cy)], 'criS')
        s.spoly([(x - w, cy), (tx - w * .4, cy - h + 3), (tx, cy - h), (x, cy)], 'cri')
        s.d.line([(x - w * .5, cy - 2), (tx - w * .2, cy - h + 3)], fill=s.c('criH'))
iso.VEG['stalag'] = t_stalag; iso.VEG['cristal'] = t_cristal
def t_mort(s, sz=1.0):
    """arbre calciné : tronc noir, branches nues, braises"""
    iso.ombre(s, 8 * sz, 3 * sz); cx, cy = pr(0, 0, 0)
    iso.tronc(s, [(cx, cy), (cx - 1, cy - 6 * sz), (cx + 1, cy - 12 * sz), (cx, cy - 17 * sz)], 3)
    iso.tronc(s, [(cx, cy - 9 * sz), (cx - 6 * sz, cy - 14 * sz), (cx - 8 * sz, cy - 19 * sz)], 2)
    iso.tronc(s, [(cx + 1, cy - 12 * sz), (cx + 6 * sz, cy - 16 * sz), (cx + 7 * sz, cy - 21 * sz)], 2)
    iso.tronc(s, [(cx, cy - 15 * sz), (cx + 2, cy - 22 * sz)], 1)
    rnd = random.Random(int(sz * 100))
    for _ in range(4): s.px(cx + rnd.uniform(-2, 2), cy - rnd.uniform(2, 14) * sz, rnd.choice(('cri', 'criH')))
def t_obsidienne(s, sz=1.0):
    iso.ombre(s, 7 * sz, 2.5 * sz); cx, cy = pr(0, 0, 0)
    for (dx, h, w) in ((-3, 9, 3), (2, 14, 3.6), (5, 7, 2.4)):
        h *= sz; w *= sz; x = cx + dx * sz
        s.spoly([(x - w, cy), (x - w * .3, cy - h), (x + w * .5, cy - h * .8), (x + w, cy)], 'rocD')
        s.spoly([(x - w, cy), (x - w * .3, cy - h), (x - w * .1, cy)], 'rocS'); s.d.line([(x - w * .6, cy - 1), (x - w * .3, cy - h + 1)], fill=s.c('rocH'))
def t_fumerolle(s, sz=1.0):
    """évent : petit cône de roche, bouche rougeoyante, panache de fumée"""
    cx, cy = pr(0, 0, 0); iso.ombre(s, 7 * sz, 2.5 * sz)
    s.spoly([(cx - 7 * sz, cy), (cx - 2 * sz, cy - 6 * sz), (cx + 2 * sz, cy - 6 * sz), (cx + 7 * sz, cy)], 'rocS'); s.spoly([(cx - 7 * sz, cy), (cx - 2 * sz, cy - 6 * sz), (cx, cy - 6 * sz), (cx - 2 * sz, cy)], 'roc')
    s.d.ellipse([cx - 2.5 * sz, cy - 7 * sz, cx + 2.5 * sz, cy - 5 * sz], fill=s.c('criS')); s.d.ellipse([cx - 1.5 * sz, cy - 6.6 * sz, cx + 1.5 * sz, cy - 5.4 * sz], fill=s.c('criH'))
    a = Image.new('RGBA', s.im.size); d = ImageDraw.Draw(a)
    for k, (dx, dy, r) in enumerate(((0, -10, 3), (1.5, -14, 3.6), (-1, -18, 4.2), (1, -23, 4.6))):
        d.ellipse([cx + dx * sz - r * sz, cy + dy * sz - r * sz * .8, cx + dx * sz + r * sz, cy + dy * sz + r * sz * .8], fill=(150, 140, 140, 150 - k * 30))
    s.im.alpha_composite(a)
iso.VEG['mort'] = t_mort; iso.VEG['obsidienne'] = t_obsidienne; iso.VEG['fumerolle'] = t_fumerolle
from PIL import ImageDraw

iso.Rt = CONF['rt']
iso.MASK = {(i, j) for i in range(G) for j in range(G) if iso.inside(i, j)}
MASK = iso.MASK
random.seed(31)
SAND, CLAIR = set(), set()
def pas(a, b):
    """relie deux tuiles par des pas de 1 (escalier → diagonale à l'écran)"""
    (i, j), (k, l) = a, b; out = [(i, j)]
    while (i, j) != (k, l):
        di, dj = k - i, l - j
        if abs(di) >= abs(dj) and di: i += 1 if di > 0 else -1
        elif dj: j += 1 if dj > 0 else -1
        out.append((i, j))
    return out
def relier(a, b, amp):
    """chemin sinueux : points le long du segment décalés en sinus, reliés pas à pas"""
    (i0, j0), (i1, j1) = a, b; L = math.hypot(i1 - i0, j1 - j0); n = max(2, int(L / 2))
    nx, ny = -(j1 - j0) / (L or 1), (i1 - i0) / (L or 1); pts = []
    for k in range(n + 1):
        t = k / n; o = amp * math.sin(math.pi * t) * (1 if random.random() < .5 else 1)
        pts.append((round(i0 + (i1 - i0) * t + nx * o), round(j0 + (j1 - j0) * t + ny * o)))
    for p, q in zip(pts, pts[1:]): SAND.update(pas(p, q))
spots = CONF['spots']; boss = {spots[k] for k, n in enumerate(CONF['niveaux']) if n in CONF['boss']}
etapes = [CONF['porte_e']] + spots + [CONF['porte_s']]
for k, (a, b) in enumerate(zip(etapes, etapes[1:])): relier(a, b, (2.2, -1.8, 2.0, -2.4, 1.6, -2.0, 1.8)[k % 7])
for (i, j) in spots:
    r = 2 if (i, j) in boss else 1
    CLAIR.update((i + di, j + dj) for di in range(-r, r + 1) for dj in range(-r, r + 1) if (abs(di) + abs(dj) <= r + 1))
SAND |= CLAIR; SAND &= MASK
PORT = [CONF['entree'], CONF['sortie']]
FOOT = {(i0 + a, j0 + b) for (i0, j0) in PORT for a in (0, 1) for b in (0, 1)}
SAND -= FOOT
ex, ey, erx, ery = CONF['etang']
iso.POND = (ex * T, ey * T, erx * T, ery * T)
iso.PONDT = {(i, j) for i in range(G) for j in range(G) if ((i + .5 - ex) / (erx + .6)) ** 2 + ((j + .5 - ey) / (ery + .6)) ** 2 < 1}
iso.SAND, iso.PLAZA, iso.FOOT, iso.WATER = SAND, CLAIR, FOOT, set()
iso.NEAR = {(i + di, j + dj) for (i, j) in FOOT | CLAIR for di in (-1, 0, 1) for dj in (-1, 0, 1)} | iso.PONDT

# chemin de terre battue (forêt) au lieu des dalles du village
if REG not in THEMES: P.update({'paveG': (112, 84, 54), 'pave': (164, 128, 86), 'paveL': (178, 142, 98), 'paveD': (150, 116, 76), 'paveH': (190, 158, 110), 'paveS': (130, 98, 64)})
else: P.update({k: v for k, v in THEMES[REG].items() if k.startswith('pave')})
random.seed(11)
ile = iso.island(); b = ile.im.getbbox(); ox, oy = b[0], b[1]
img = ile.im.crop(b); img.save(f'{OUT}/ile_{REG}.png')

# portails
spr = {}
def sprite(nom, fn, depth):
    s = C(); fn(s); outline_im(s.im); bb = s.im.getbbox(); im = s.im.crop(bb); im.save(f'{OUT}/{nom}.png')
    return [bb[0] - ox, bb[1] - oy, im.width, im.height, round(depth)]
def portail_parnasse(s, i0, j0):
    """portail de pierre brute (dolmen) : piliers de blocs empilés, linteau, voile de cristal"""
    x, y = i0 * T + 1, j0 * T + 1; w = d = 2 * T - 2; py = y + d / 2; cx, zb = x + w / 2, 3; rnd = random.Random(i0 * 7 + j0)
    iso.box(s, x - 1, y - 1, 0, w + 2, d + 2, 3, 'roc', 'rocS', 'rocD')
    def pilier(X):
        z = zb
        for (dw, h) in ((7, 12), (5.5, 11), (6.5, 12), (5, 7)):
            o = rnd.uniform(-1.2, 1.2); iso.box(s, X - dw / 2 + o, py - dw / 2 + rnd.uniform(-1, 1), z, dw, dw, h, 'rocH', 'roc', 'rocS')
            for _ in range(5):                                                      # fissures
                Z = z + rnd.uniform(2, h - 2); a, b = pr(X - dw / 2 + o, py + dw / 2, Z), pr(X - dw / 2 + o + rnd.uniform(1, 3), py + dw / 2, Z + rnd.uniform(-2, 2))
                s.d.line([a, b], fill=s.c('rocD'))
            z += h
    def arche(rr, zt):
        return [(cx - rr, py, zb), (cx + rr, py, zb)] + [(cx + rr * math.cos(t), py, zt + rr * math.sin(t)) for t in [k * math.pi / 20 for k in range(21)]]
    pilier(x + 3)
    s.poly(arche(12, 26), 'criD'); s.poly(arche(10.5, 26), 'criS'); s.poly(arche(7, 25), 'cri'); s.poly(arche(3, 24), 'criH')
    for k in range(18):
        t = k * .55; rr = 1.5 + k * .55; s.wpx(cx + rr * math.cos(t), py, 20 + rr * math.sin(t) * 1.3, 'criH' if k % 3 else 'awnW')
    pilier(x + w - 3)
    iso.box(s, x - 4, py - 4, 42, w + 8, 8, 5, 'rocH', 'roc', 'rocS'); iso.box(s, x + 2, py - 3, 47, w - 10, 6, 3, 'rocH', 'roc', 'rocS')
    for (dx, dz, h) in ((-9, 50, 6), (0, 50, 9), (8, 50, 5)):                     # cristaux sur le linteau
        sx, sy = pr(cx + dx, py, dz); s.spoly([(sx - 2, sy), (sx, sy - h), (sx + 2, sy)], 'criS'); s.spoly([(sx - 2, sy), (sx, sy - h), (sx, sy)], 'cri')
    for (dx, dy) in ((-15, 6), (15, 5), (-12, -8), (13, -9)):                    # cristaux au pied
        sx, sy = pr(cx + dx, py + dy, 3); h = rnd.randint(4, 7); s.spoly([(sx - 2, sy), (sx, sy - h), (sx + 2, sy)], 'criS'); s.spoly([(sx - 2, sy), (sx, sy - h), (sx, sy)], 'cri'); s.px(sx, sy - h + 1, 'criH')
    for _ in range(220):                                                        # mousse
        X = rnd.choice((x + 3, x + w - 3, cx + rnd.uniform(-14, 14))); Z = rnd.uniform(3, 50)
        sx, sy = pr(X + rnd.uniform(-3, 3), py + rnd.uniform(-3, 3), Z)
        p = s.im.getpixel((round(sx), round(sy)))
        if p[3] and p[:3] in (P['roc'], P['rocH']): s.px(sx, sy, rnd.choice(('moss', 'buiS')))
def portail_volcan(s, i0, j0):
    """portail de la forge : piliers de bronze rivetés, linteau avec enclume, voile de feu, braseros"""
    x, y = i0 * T + 1, j0 * T + 1; w = d = 2 * T - 2; py = y + d / 2; cx, zb = x + w / 2, 3; rnd = random.Random(i0 * 5 + j0)
    iso.box(s, x - 1, y - 1, 0, w + 2, d + 2, 3, 'rocS', 'rocD', 'rocD')
    def pilier(X):
        iso.box(s, X - 3.5, py - 3.5, zb, 7, 7, 3, 'broH', 'bro', 'broS'); iso.box(s, X - 2.8, py - 2.8, zb + 3, 5.6, 5.6, 36, 'broH', 'bro', 'broS')
        for Z in (10, 20, 30):
            iso.box(s, X - 3.2, py - 3.2, zb + Z, 6.4, 6.4, 1.6, 'broH', 'broD', 'broD')
            for dx in (-1.5, 1.5): sx, sy = pr(X + dx, py + 3.2, zb + Z + .8); s.px(sx, sy, 'broH')
    def arche(rr, zt):
        return [(cx - rr, py, zb), (cx + rr, py, zb)] + [(cx + rr * math.cos(t), py, zt + rr * math.sin(t)) for t in [k * math.pi / 20 for k in range(21)]]
    pilier(x + 3)
    s.poly(arche(12, 26), 'criD'); s.poly(arche(10.5, 26), 'criS'); s.poly(arche(7.5, 25), 'cri'); s.poly(arche(3.5, 24), 'criH')
    for k in range(26):                                                       # flammèches dans le voile
        X = cx + rnd.uniform(-9, 9); Z = zb + rnd.uniform(2, 30); sx, sy = pr(X, py, Z); s.px(sx, sy, rnd.choice(('criH', 'water', 'waterH')))
    pilier(x + w - 3)
    iso.box(s, x - 4, py - 4.5, 42, w + 8, 9, 5, 'broH', 'bro', 'broS'); iso.box(s, x + 2, py - 3.5, 47, w - 4, 7, 2, 'broH', 'broD', 'broS')
    iso.box(s, cx - 4, py - 2, 49, 8, 4, 2, 'rocH', 'roc', 'rocS'); iso.box(s, cx - 2, py - 1.5, 47.5, 4, 3, 1.6, 'rocS', 'rocD', 'rocD')   # enclume
    for X in (x - 4, x + w + 4):                                              # braseros
        iso.box(s, X - 2, py + 5, 0, 4, 4, 7, 'broH', 'bro', 'broS'); sx, sy = pr(X, py + 7, 8)
        s.d.ellipse([sx - 4, sy - 6, sx + 4, sy + 1], fill=s.c('criS')); s.d.ellipse([sx - 2.5, sy - 8, sx + 2.5, sy - 1], fill=s.c('cri')); s.d.ellipse([sx - 1.2, sy - 7, sx + 1.2, sy - 3], fill=s.c('criH'))
PORTAILS = {'parnasse': portail_parnasse, 'volcan': portail_volcan}
NOM_P = f'portail_{REG}' if REG in PORTAILS else 'portail'
fp = PORTAILS.get(REG, iso.portail)
spr['entree'] = sprite(NOM_P, lambda s: fp(s, *CONF['entree']), (CONF['entree'][0] + 1) * T + (CONF['entree'][1] + 1) * T)
spr['sortie'] = sprite(NOM_P, lambda s: fp(s, *CONF['sortie']), (CONF['sortie'][0] + 1) * T + (CONF['sortie'][1] + 1) * T)

# colonnes brisées autour de l'arène du boss
cols = []
for (i, j) in boss:
    for k, (di, dj) in enumerate(((-2.2, -2.2), (2.2, -2.2), (-2.2, 2.2), (2.2, 2.2))):
        X, Y = (i + .5 + di) * T, (j + .5 + dj) * T; h = (18, 13, 9, 15)[k]
        def f(s, X=X, Y=Y, h=h):
            s.ruiner(lambda x, y, h=h: h); iso.col(s, X, Y, 0, 24); s.ruine = None
        nc = (f'{REG}_' if REG in THEMES else '') + f'col_{k}'; cols.append([nc, *sprite(nc, f, X + Y), (int(X // T), int(Y // T))])

# végétation : forêt dense hors chemins, clairières, étang, portails
random.seed(7); veg = []
libre = [(i, j) for (i, j) in MASK if (i, j) not in iso.NEAR and (i, j) not in SAND
         and all((i + a, j + b) not in SAND for a in (-1, 0, 1) for b in (-1, 0, 1) if abs(a) + abs(b) == 1)
         and math.hypot(i - iso.CEN, j - iso.CEN) < iso.Rt(math.atan2(j - iso.CEN, i - iso.CEN)) - 1.3]
REP = CONF.get('repere'); REPT = set()
if REP:
    (ri, rj) = REP[1]; REPT = {(i, j) for i in range(ri - 3, ri + 4) for j in range(rj - 3, rj + 4) if math.hypot(i - ri, j - rj) <= 4.3}
    libre = [t for t in libre if math.hypot(t[0] - ri, t[1] - rj) > 5.2]
random.shuffle(libre); pris = set(); sac = [k for k, w in CONF['veg'] for _ in range(w)]
TAILLES = {'rocher': (.8, .9, 1.0, 1.1, 1.2), 'rochers': (.8, 1.0, 1.2)}
for (i, j) in libre:
    if (i, j) in pris or random.random() > CONF['densite']: continue
    k = random.choice(sac); sz = random.choice(TAILLES.get(k, (.8, .9, 1.0, 1.1)))
    X, Y = i * T + random.randrange(4, 12), j * T + random.randrange(4, 12); veg.append((k, sz, X, Y))
    pris |= {(i + a, j + b) for a in (0, 1) for b in (0, 1)} if k in ('pin', 'olivier') else {(i, j)}
for n in range(26):
    a = n * 2 * math.pi / 26 + .3; r = (iso.Rt(a) - 1.0) * T; X, Y = iso.CW0 + r * math.cos(a), iso.CW0 + r * math.sin(a)
    if (int(X // T), int(Y // T)) in SAND | iso.NEAR: continue
    veg.append((('rocher', 'rochers')[n % 2], random.choice((.8, 1.0, 1.2)), X, Y))
VOFF = {}; vl = []
for (k, sz, X, Y) in veg:
    nom = (f'{REG}_' if REG in THEMES else '') + f'v_{k}_{int(sz * 10)}'
    if nom not in VOFF:
        im, off = iso.spr(lambda s, k=k, sz=sz: iso.VEG[k](s, sz)); VOFF[nom] = (off, im.size); im.save(f'{OUT}/{nom}.png')
    (dx, dy), (w, h) = VOFF[nom]; sx, sy = pr(X, Y, 0); vl.append([nom, round(sx + dx - ox), round(sy + dy - oy), w, h, round(X + Y)])
for c in cols: vl.append(c[:6])

def grotte(s):
    ri, rj = REP[1]; X0, Y0 = (ri + .5) * T, (rj + .5) * T; cx, cy = pr(X0, Y0, 0); rnd = random.Random(5); K = 1.55
    a = Image.new('RGBA', s.im.size); ImageDraw.Draw(a).ellipse([cx - 62 * K, cy - 22 * K, cx + 62 * K, cy + 26 * K], fill=(20, 30, 30, 70)); s.im.alpha_composite(a)
    # masse de rochers empilés (de l'arrière vers l'avant)
    blocs = [(-30, -26, 18), (22, -30, 17), (-4, -44, 22), (-40, -8, 15), (38, -10, 15), (-22, -20, 19), (20, -18, 20), (0, -26, 24)]
    for (dx, dy, r) in blocs: dx, dy, r = dx * K, dy * K, r * K; iso.rocher_forme(s, cx + dx, cy + dy + r * .4, r, rnd.randrange(999))
    # bouche de la grotte (face à la caméra)
    m = [(cx + a * K, cy + b * K) for a, b in ((-15, 2), (-14, -12), (-9, -22), (0, -26), (9, -22), (14, -12), (15, 2))]
    s.spoly([(x + (1 if x > cx else -1) * 3, y - 2) for x, y in m], 'rocD'); s.spoly(m, 'nuitS'); s.spoly([(x * .82 + cx * .18, y * .9 + (cy) * .1) for x, y in m], 'nuit')
    for x in range(int(cx - 10 * K), int(cx + 11 * K), 4):                                         # stalactites
        h = 3 + (x * 7) % 5; top = cy - 25 * K + abs(x - cx) * .55
        s.spoly([(x - 1.5, top), (x + 1.5, top), (x, top + h)], 'rocS')
    a = Image.new('RGBA', s.im.size); ImageDraw.Draw(a).ellipse([cx - 22 * K, cy - 16 * K, cx + 22 * K, cy + 10 * K], fill=(120, 200, 240, 55)); s.im.alpha_composite(a)
    for (dx, h, w, t) in ((-11, 9, 2.2, -.3), (-7, 13, 2.6, -.1), (8, 11, 2.4, .2), (12, 7, 2, .35)):   # cristaux à l'entrée
        x = cx + dx * K; h *= K; w *= K; tx = x + t * h; y = cy + 3
        s.spoly([(x - w, y), (tx - w * .4, y - h + 3), (tx, y - h), (tx + w * .4, y - h + 3), (x + w, y)], 'criS')
        s.spoly([(x - w, y), (tx - w * .4, y - h + 3), (tx, y - h), (x, y)], 'cri'); s.px(tx, y - h + 2, 'criH')
    # mousse et lierre sur le dessus
    for _ in range(320):
        x, y = cx + rnd.uniform(-48, 48) * K, cy + rnd.uniform(-70, -20) * K
        p = s.im.getpixel((round(x), round(y)))
        if p[3] and p[:3] in (P['rocH'], P['roc']): s.px(x, y, rnd.choice(('moss', 'buiS', 'bui')))
def volcan(s):
    """volcan au centre : cône de basalte, cratère de lave, coulées, forge d'Héphaïstos à son pied"""
    ri, rj = REP[1]; X0, Y0 = (ri + .5) * T, (rj + .5) * T; cx, cy = pr(X0, Y0, 0); rnd = random.Random(7); H = 104; R0 = 62
    a = Image.new('RGBA', s.im.size); ImageDraw.Draw(a).ellipse([cx - 72, cy - 24, cx + 72, cy + 30], fill=(20, 10, 10, 80)); s.im.alpha_composite(a)
    for k in range(H):                                                     # cône par tranches, ombré selon l'angle (lumière à gauche)
        t = k / H; r = R0 * (1 - t) ** 1.1 + 11 * t; y = cy - k * .95; ang = [i * math.pi / 30 for i in range(61)]
        P2 = [(cx + math.cos(a2) * r * (1 + .05 * math.sin(a2 * 5 + k * .15)), y + math.sin(a2) * r * .42) for a2 in ang]
        for i in range(60):
            a2 = ang[i]
            if math.sin(a2) < -.05: continue                              # seule la moitié avant est visible
            c = 'rocH' if math.cos(a2) < -.6 else 'roc' if math.cos(a2) < -.1 else 'rocS' if math.cos(a2) < .55 else 'rocD'
            if (k + int(a2 * 9)) % 23 == 0: c = 'rocD'
            s.spoly([(cx, y), P2[i], P2[i + 1]], c)
    yc = cy - H * .95                                                      # cratère
    s.d.ellipse([cx - 12, yc - 5, cx + 12, yc + 5], fill=s.c('rocD')); s.d.ellipse([cx - 9, yc - 3.5, cx + 9, yc + 3.5], fill=s.c('waterS')); s.d.ellipse([cx - 6, yc - 2.3, cx + 6, yc + 2.3], fill=s.c('water')); s.d.ellipse([cx - 3, yc - 1, cx + 3, yc + 1], fill=s.c('waterH'))
    for (dx, L, w) in ((-4, 60, 2.6), (5, 46, 2.2), (-9, 34, 1.8)):           # coulées de lave
        x, y = cx + dx, yc + 2; pts = []
        for k in range(int(L)):
            x += rnd.uniform(-.8, .8) + (dx / abs(dx)) * .18; y += 1; pts.append((x, y))
        for i, (x, y) in enumerate(pts):
            ww = w * (1 - i / len(pts) * .4); s.d.ellipse([x - ww, y - ww * .6, x + ww, y + ww * .6], fill=s.c('waterS' if i % 5 == 0 else 'water'))
            if i % 3 == 0: s.px(x, y, 'waterH')
    a = Image.new('RGBA', s.im.size); ImageDraw.Draw(a).ellipse([cx - 30, yc - 22, cx + 30, yc + 14], fill=(255, 120, 40, 60)); s.im.alpha_composite(a)
    a = Image.new('RGBA', s.im.size); d = ImageDraw.Draw(a)                  # panache de fumée
    for k, (dx, dy, r) in enumerate(((0, -10, 8), (5, -20, 10), (-3, -32, 12), (6, -44, 13))):
        d.ellipse([cx + dx - r, yc + dy - r * .7, cx + dx + r, yc + dy + r * .7], fill=(110, 100, 100, 170 - k * 32))
    s.im.alpha_composite(a)
    fx, fy = cx + 14, cy + 6                                                 # forge au pied : bouche de feu et enclume
    s.d.ellipse([fx - 14, fy - 18, fx + 6, fy + 2], fill=s.c('rocD')); s.d.ellipse([fx - 10, fy - 14, fx + 2, fy - 2], fill=s.c('nuitS')); s.d.ellipse([fx - 7, fy - 11, fx - 1, fy - 4], fill=s.c('cri'))
    s.d.rectangle([fx + 6, fy - 5, fx + 16, fy - 2], fill=s.c('rocH')); s.d.rectangle([fx + 9, fy - 2, fx + 13, fy + 3], fill=s.c('rocS')); s.d.line([(fx + 6, fy - 5), (fx + 16, fy - 5)], fill=s.c('rocH'))
REPERES = {'grotte': grotte, 'volcan': volcan}
if REP:
    def fg(s):
        global OXs
        grotte(s)
    sp = sprite(f'{REG}_{REP[0]}', REPERES[REP[0]], (REP[1][0] + 2) * T + (REP[1][1] + 2) * T); vl.append([f'{REG}_{REP[0]}', *sp])

# grille de marche
bloq = set(FOOT) | iso.PONDT | {tuple(c[6]) for c in cols} | REPT
for (k, sz, X, Y) in veg:
    t = (int(X // T), int(Y // T))
    if t not in SAND: bloq.add(t)
grille = [''.join('.' if (i, j) not in MASK or (i, j) in bloq else ('p' if (i, j) in SAND else 'g') for i in range(G)) for j in range(G)]
cx, cy = pr(iso.CW0, iso.CW0, 0)
data = {'id': REG, 'ile': [img.width, img.height], 'org': [round(iso.OX - ox), round(iso.OY - oy)], 'centre': [round(cx - ox), round(cy - oy)],
        'grille': grille, 'veg': vl, 'etang': [ex * T, ey * T, erx * T, ery * T],
        'spots': [{'n': n, 'c': list(s), 'h': [s[0] - 1, s[1] + 1], 'boss': n in CONF['boss']} for n, s in zip(CONF['niveaux'], spots)],
        'portail': NOM_P, 'entree': {'porte': list(CONF['porte_e']), 'img': spr['entree']}, 'sortie': {'porte': list(CONF['porte_s']), 'img': spr['sortie']}}
for s in data['spots']: assert grille[s['h'][1]][s['h'][0]] != '.', s
json.dump(data, open(f'{OUT}/{REG}.json', 'w'), separators=(',', ':'))
prev = Image.new('RGBA', img.size, (126, 182, 220, 255)); prev.alpha_composite(img)
for (n, x, y, w, h, d) in sorted(vl, key=lambda v: v[5]): prev.alpha_composite(Image.open(f'{OUT}/{n}.png'), (x, y))
for k in ('entree', 'sortie'): x, y, w, h, d = spr[k]; prev.alpha_composite(Image.open(f'{OUT}/{NOM_P}.png'), (x, y))
prev.save(f'/tmp/region_{REG}.png'); print('ok', img.size, len(vl))
