"""Village qui se reconstruit : île sans chemins (sauf place, temple et portail), un calque de chemin par bâtiment,
   itinéraires des villageois (place → porte) et ruines générées à partir des sprites des bâtiments.
   python3 village.py <dossier des sprites de l'île (app/assets/ile)>  →  out/village/"""
import sys, os, json, random, math
SRC = sys.argv[1] if len(sys.argv) > 1 else '../gtest/app/assets/ile'
sys.argv = sys.argv[:1] + ['/tmp/_iso_inutile']
import iso
from iso import C, T, P, pr, outline_im, pave
from PIL import Image
OUT = 'out/village'; os.makedirs(OUT, exist_ok=True)

PLAZA = set(iso.PLAZA)
def chemin_set(a, b):
    S = set(); (i, j), (k, l) = a, b
    while (i, j) != (k, l):
        S.add((i, j))
        if i != k: i += 1 if k > i else -1
        elif j != l: j += 1 if l > j else -1
    S.add((k, l)); return S

paths = {k: chemin_set((17, 17), door) - PLAZA for k, (i0, j0, ni, nj, door) in iso.BATS.items()}
portail = set()
for a2, b2 in (((18, 15), (20, 15)), ((20, 15), (20, 8)), ((20, 8), (26, 8))): portail |= chemin_set(a2, b2)
ALL0 = set(iso.SAND)                          # chemins d'origine (tous)

# végétation existante (même graine que iso.py) : les nouveaux chemins l'évitent
veg = iso.plants(); plante = set()
for (kind, sz, X, Y) in veg:
    i, j = int(X // T), int(Y // T); plante |= {(i, j)} if kind in ('buisson', 'cypres') else {(i + di, j + dj) for di in (0, 1) for dj in (0, 1)}
FOOT = iso.FOOT; OK = iso.MASK - FOOT - iso.PONDT - plante
# terrains à bâtir : fontaine (0), animalerie (1), trophées (2), libre (3)
PORTES = {'fontaine': (9, 11), 'animalerie': (7, 22), 'trophees': (13, 26), 'terrain3': (26, 20)}
from collections import deque
def bfs01(dep, cibles, permis, cout):
    from collections import deque
    dist = {dep: 0}; prev = {dep: None}; q = deque([dep])
    while q:
        c = q.popleft()
        if c in cibles and c != dep:
            out = []
            while c: out.append(c); c = prev[c]
            return out, dist[out[0]]
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if not (n in permis or n in cibles): continue
            w = cout(n); nd = dist[c] + w
            if n not in dist or nd < dist[n]:
                dist[n] = nd; prev[n] = c
                (q.appendleft if w == 0 else q.append)(n)
    return None, None
def bfs(dep, cibles, permis):
    prev = {dep: None}; q = deque([dep])
    while q:
        c = q.popleft()
        if c in cibles and c != dep:
            out = []
            while c: out.append(c); c = prev[c]
            return out
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n not in prev and (n in permis or n in cibles): prev[n] = c; q.append(n)
    return None
PL = dict(zip(('fontaine', 'animalerie', 'trophees', 'terrain3'), iso.PLOTS))
for k in list(PORTES):
    i0, j0 = PL[k]; cand = [(i0 + d, j0 + 3) for d in range(3)] + [(i0 + 3, j0 + d) for d in range(3)] + [(i0 + d, j0 - 1) for d in range(3)] + [(i0 - 1, j0 + d) for d in range(3)]
    best = None
    for door in cand:
        if door in FOOT: continue
        p, cst = bfs01(door, ALL0, (iso.MASK - FOOT - iso.PONDT) | {door}, lambda n: 1 if n in plante else 0)
        if p and (best is None or (cst, len(p)) < best[2]): best = (door, p, (cst, len(p)))
    assert best, k
    PORTES[k] = best[0]; paths[k] = set(best[1]) - ALL0 | {best[0]}
base = PLAZA | portail | paths['temple']
# plantes à retirer parce qu'un nouveau chemin passe dessus
nouv = set().union(*(paths[k] for k in PORTES))
retirer = []
for (kind, sz, X, Y) in veg:
    i, j = int(X // T), int(Y // T); tl = {(i, j)} if kind in ('buisson', 'cypres') else {(i + di, j + dj) for di in (0, 1) for dj in (0, 1)}
    if tl & nouv: retirer.append((kind, sz, X, Y))

# ---- île sans chemins (place + temple + portail seulement)
random.seed(11); iso.SAND = set(base); iso.SAND |= PLAZA
ile = iso.island(); outline_im(ile.im); bb = ile.im.getbbox(); ox, oy = bb[0], bb[1]
im = ile.im.crop(bb); im.save(f'{OUT}/ile.png')
ref = Image.open(f'{SRC}/ile.png'); assert im.size == ref.size, (im.size, ref.size)

# ---- calques de chemin
pos = {}
for k, tiles in paths.items():
    if k == 'temple': continue
    s = C(); random.seed(sum(map(ord, k)))
    allp = tiles | base | ALL0
    pave(s, tiles, sum(map(ord, k)), bords=allp)
    b = s.im.getbbox(); c = s.im.crop(b); c.save(f'{OUT}/chemin_{k}.png'); pos[k] = [b[0] - ox, b[1] - oy, c.width, c.height]

# ---- itinéraires des villageois : place → porte, en suivant les dalles
tout = base | ALL0 | set().union(*paths.values())
def ecran(i, j): x, y = pr(i * T + 8, j * T + 8, 0); return [round(x - ox), round(y - oy), round((i + j) * T + 16)]
routes = {}
doors = {k: v[4] for k, v in iso.BATS.items()}; doors.update(PORTES); doors['portail'] = (26, 8)
for k, door in doors.items():
    p = bfs(door, {(17, 17)}, tout); assert p, k
    routes[k] = [ecran(*t) for t in reversed(p)]
VOFF = {}
rv = []
for (kind, sz, X, Y) in retirer:
    name = f'v_{kind}_{int(sz * 10)}'
    if name not in VOFF: im2, off = iso.spr(lambda s, kind=kind, sz=sz: iso.VEG[kind](s, sz)); VOFF[name] = (off, im2.size)
    (offx, offy), _ = VOFF[name]; sx, sy = pr(X, Y, 0); rv.append([name, round(sx + offx - ox), round(sy + offy - oy)])
veg_l = []
for (kind, sz, X, Y) in veg:
    name = f'v_{kind}_{int(sz * 10)}'
    if name not in VOFF: im2, off = iso.spr(lambda s, kind=kind, sz=sz: iso.VEG[kind](s, sz)); VOFF[name] = (off, im2.size)
    if not os.path.exists(f'{OUT}/{name}.png'): iso.spr(lambda s, kind=kind, sz=sz: iso.VEG[kind](s, sz))[0].save(f'{OUT}/{name}.png')
    (offx, offy), (w2, h2) = VOFF[name]; sx, sy = pr(X, Y, 0); veg_l.append([name, round(sx + offx - ox), round(sy + offy - oy), w2, h2, round(X + Y)])
# grille de marche : . bloqué · g herbe · p dalles ; tuiles des troncs bloquées (sauf si un chemin passe)
pav = base | ALL0 | set().union(*paths.values())
bloq = set(FOOT) | set(iso.PONDT)
for (kind, sz, X, Y) in veg:
    t = (int(X // T), int(Y // T))
    if t not in pav: bloq.add(t)
grille = [''.join('.' if (i, j) not in iso.MASK or (i, j) in bloq else ('p' if (i, j) in pav else 'g') for i in range(iso.G)) for j in range(iso.G)]
portes = {k: list(v) for k, v in doors.items()}
import iso as _i
json.dump({'chemins': pos, 'routes': routes, 'retirer': rv, 'veg': veg_l, 'grille': grille, 'portes': portes, 'org': [round(_i.OX - ox), round(_i.OY - oy)]}, open(f'{OUT}/village.json', 'w'), separators=(',', ':'))
print('chemins', {k: len(v) for k, v in paths.items()}, 'routes ok')

# ---- ruines dessinées en volume : socle fissuré, colonnes brisées, tambours couchés, pans de mur, gravats
from iso import bx, col, cylinder
def ruine3d(s, x, y, w, d, graine, mat='marble'):
    random.seed(graine)
    bx(s, x, y, 0, w, d, 2, 'stone'); bx(s, x + 2, y + 2, 2, w - 4, d - 4, 1, 'stone')
    for _ in range(6):
        X, Y = x + 4 + random.random() * (w - 8), y + 4 + random.random() * (d - 8); s.poly([(X, Y, 3), (X + 5, Y, 3), (X + 5, Y + 4, 3), (X, Y + 4, 3)], 'dirt')
    for _ in range(18):                                                       # fissures et dalles manquantes
        X, Y = x + random.random() * w, y + random.random() * d; s.wpx(X, Y, 3, 'stoneD'); s.wpx(X + 1, Y, 3, 'stoneD')
    # pan de mur du fond, cassé en escalier
    hs = [random.choice((6, 9, 12, 14)) for _ in range(5)]
    for k, hh in enumerate(hs): bx(s, x + 3 + k * (w - 6) / 5, y + 3, 3, (w - 6) / 5, 3, hh, 'stone')
    for k, hh in enumerate(hs[:3]): bx(s, x + 3, y + 6 + k * (d - 10) / 3, 3, 3, (d - 10) / 3, max(4, hh - 3), 'stone')
    # colonnes brisées sur l'avant et le côté droit
    for k in range(4):
        h = random.choice((6, 10, 14, 18)); col(s, x + 6 + k * (w - 12) / 3, y + d - 5, 3, h, mat, 2)
    for k in range(2):
        h = random.choice((8, 12, 16)); col(s, x + w - 5, y + 8 + k * (d - 16), 3, h, mat, 2)
    # tambours de colonne couchés
    for _ in range(2):
        X, Y = x + 8 + random.random() * (w - 16), y + d / 2 + random.random() * (d / 3)
        for t in range(3): cylinder(s, X + t * 3.2, Y, 3, 1.8, 1, mat, mat + 'S', mat + 'H')
    # tas de gravats
    for _ in range(14):
        X, Y = x + random.random() * w, y + d * .4 + random.random() * d * .7
        sx, sy = pr(X, Y, 3); r = random.choice((1.5, 2, 2.5)); c = random.choice(('stone', 'stoneS', 'stoneH', 'marbleS'))
        s.d.ellipse([sx - r, sy - r * .7, sx + r, sy + r * .7], fill=s.c(c)); s.px(sx - 1, sy - 1, 'stoneH')
    # herbes folles
    for _ in range(10):
        X, Y = x + random.random() * w, y + random.random() * d; sx, sy = pr(X, Y, 3); s.d.line([(sx, sy), (sx, sy - 3)], fill=s.c('leaf'))
ruines = {}
cibles = {k: (v[0], v[1], v[2], v[3]) for k, v in iso.BATS.items()}
for k, (i0, j0) in zip(('fontaine', 'animalerie', 'trophees'), iso.PLOTS): cibles[k] = (i0, j0, 3, 3)
for n, (k, (i0, j0, ni, nj)) in enumerate(cibles.items()):
    s = C(); ruine3d(s, i0 * T + 3, j0 * T + 3, ni * T - 6, nj * T - 6, 30 + n * 7, 'marble')
    outline_im(s.im); b = s.im.getbbox(); im = s.im.crop(b); im.save(f'{OUT}/ruine_{k}.png')
    ruines[k] = [b[0] - ox, b[1] - oy, im.width, im.height, round((i0 + ni / 2) * T + (j0 + nj / 2) * T)]
j = json.load(open(f'{OUT}/village.json')); j['ruines'] = ruines; json.dump(j, open(f'{OUT}/village.json', 'w'), separators=(',', ':'))
print('ruines ok', ox, oy)
