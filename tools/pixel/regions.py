"""Îles de région (prototype : Arcadie). Même moteur que le village (iso.py) :
   chemin sinueux qui relie le portail d'arrivée, une clairière par niveau (arène pour le boss) et le portail de sortie.
   Sorties : ile_<id>.png, sprites, <id>.json (grille de marche, végétation, clairières, portails)."""
import sys, math, random, json, os
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/regions'
REG = sys.argv[2] if len(sys.argv) > 2 else 'arcadie'
sys.argv = [sys.argv[0], '/tmp/_iso_inutile']
import iso
from iso import T, G, C, pr, outline_im, P, pave
from PIL import Image
os.makedirs(OUT, exist_ok=True)

CONF = {'arcadie': dict(
    niveaux=[1, 2, 3, 4, 5, 6], boss={5},
    # entrée (portail 2×2, porte), clairières dans l'ordre, sortie
    entree=(25, 26), porte_e=(24, 27),
    spots=[(20, 28), (12, 27), (7, 21), (8, 13), (15, 7), (24, 9)],
    sortie=(28, 14), porte_s=(27, 16),
    etang=(17.6, 18.4, 2.3, 1.6),
    rt=lambda a: 15.9 + 1.0 * math.sin(a * 2 + .6) + .5 * math.sin(a * 5 + 1) + .25 * math.sin(a * 9 + 3),
    veg=(('pin', 4), ('olivier', 3), ('cypres', 3), ('buisson', 2), ('rocher', 1)), densite=.62)}[REG]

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
P.update({'paveG': (112, 84, 54), 'pave': (164, 128, 86), 'paveL': (178, 142, 98), 'paveD': (150, 116, 76), 'paveH': (190, 158, 110), 'paveS': (130, 98, 64)})
random.seed(11)
ile = iso.island(); b = ile.im.getbbox(); ox, oy = b[0], b[1]
img = ile.im.crop(b); img.save(f'{OUT}/ile_{REG}.png')

# portails
spr = {}
def sprite(nom, fn, depth):
    s = C(); fn(s); outline_im(s.im); bb = s.im.getbbox(); im = s.im.crop(bb); im.save(f'{OUT}/{nom}.png')
    return [bb[0] - ox, bb[1] - oy, im.width, im.height, round(depth)]
spr['entree'] = sprite('portail', lambda s: iso.portail(s, *CONF['entree']), (CONF['entree'][0] + 1) * T + (CONF['entree'][1] + 1) * T)
spr['sortie'] = sprite('portail', lambda s: iso.portail(s, *CONF['sortie']), (CONF['sortie'][0] + 1) * T + (CONF['sortie'][1] + 1) * T)

# colonnes brisées autour de l'arène du boss
cols = []
for (i, j) in boss:
    for k, (di, dj) in enumerate(((-2.2, -2.2), (2.2, -2.2), (-2.2, 2.2), (2.2, 2.2))):
        X, Y = (i + .5 + di) * T, (j + .5 + dj) * T; h = (18, 13, 9, 15)[k]
        def f(s, X=X, Y=Y, h=h):
            s.ruiner(lambda x, y, h=h: h); iso.col(s, X, Y, 0, 24); s.ruine = None
        cols.append([f'col_{k}', *sprite(f'col_{k}', f, X + Y), (int(X // T), int(Y // T))])

# végétation : forêt dense hors chemins, clairières, étang, portails
random.seed(7); veg = []
libre = [(i, j) for (i, j) in MASK if (i, j) not in iso.NEAR and (i, j) not in SAND
         and all((i + a, j + b) not in SAND for a in (-1, 0, 1) for b in (-1, 0, 1) if abs(a) + abs(b) == 1)
         and math.hypot(i - iso.CEN, j - iso.CEN) < iso.Rt(math.atan2(j - iso.CEN, i - iso.CEN)) - 1.3]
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
    nom = f'v_{k}_{int(sz * 10)}'
    if nom not in VOFF:
        im, off = iso.spr(lambda s, k=k, sz=sz: iso.VEG[k](s, sz)); VOFF[nom] = (off, im.size); im.save(f'{OUT}/{nom}.png')
    (dx, dy), (w, h) = VOFF[nom]; sx, sy = pr(X, Y, 0); vl.append([nom, round(sx + dx - ox), round(sy + dy - oy), w, h, round(X + Y)])
for c in cols: vl.append(c[:6])

# grille de marche
bloq = set(FOOT) | iso.PONDT | {tuple(c[6]) for c in cols}
for (k, sz, X, Y) in veg:
    t = (int(X // T), int(Y // T))
    if t not in SAND: bloq.add(t)
grille = [''.join('.' if (i, j) not in MASK or (i, j) in bloq else ('p' if (i, j) in SAND else 'g') for i in range(G)) for j in range(G)]
cx, cy = pr(iso.CW0, iso.CW0, 0)
data = {'id': REG, 'ile': [img.width, img.height], 'org': [round(iso.OX - ox), round(iso.OY - oy)], 'centre': [round(cx - ox), round(cy - oy)],
        'grille': grille, 'veg': vl, 'etang': [ex * T, ey * T, erx * T, ery * T],
        'spots': [{'n': n, 'c': list(s), 'h': [s[0] - 1, s[1] + 1], 'boss': n in CONF['boss']} for n, s in zip(CONF['niveaux'], spots)],
        'entree': {'porte': list(CONF['porte_e']), 'img': spr['entree']}, 'sortie': {'porte': list(CONF['porte_s']), 'img': spr['sortie']}}
for s in data['spots']: assert grille[s['h'][1]][s['h'][0]] != '.', s
json.dump(data, open(f'{OUT}/{REG}.json', 'w'), separators=(',', ':'))
prev = Image.new('RGBA', img.size, (126, 182, 220, 255)); prev.alpha_composite(img)
for (n, x, y, w, h, d) in sorted(vl, key=lambda v: v[5]): prev.alpha_composite(Image.open(f'{OUT}/{n}.png'), (x, y))
for k in ('entree', 'sortie'): x, y, w, h, d = spr[k]; prev.alpha_composite(Image.open(f'{OUT}/portail.png'), (x, y))
prev.save(f'/tmp/region_{REG}.png'); print('ok', img.size, len(vl))
