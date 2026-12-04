"""Ruines construites à partir du vrai modèle de chaque bâtiment : même plan, murs et colonnes cassés à des
   hauteurs irrégulières (plus hauts au fond), toit effondré en débris de sa couleur, mousse, lierre, fissures, herbes."""
import math, random
import numpy as np
from PIL import Image
import iso
from iso import C, T, P, pr, bx, cylinder, outline_im, BATS, PLOTS, touffe_spr, touffu

# empreinte (x0, y0, w, d en unités monde), hauteur max des restes, hauteur minimale (sol du bâtiment)
def _emp(i0, j0, ni=3, nj=3): return (i0 * T, j0 * T, ni * T, nj * T)
PARAM = {'temple': (30, 6.5), 'bibliotheque': (25, 3.5), 'colisee': (17, 8), 'forge': (17, 3), 'stade': (10, 1.5),
         'agora': (17, 2.5), 'fontaine': (13, 5.5), 'animalerie': (13, 2), 'trophees': (21, 4.5)}
def dessin(k):
    import batiments2 as b2
    if k in BATS:
        i0, j0 = BATS[k][:2]
        if k == 'forge': return (lambda s: iso.forge(s, i0, j0, 2)), _emp(i0, j0)
        return (lambda s, f=getattr(iso, k): f(s, i0, j0)), _emp(i0, j0, 3, 2 if k == 'agora' else 3)
    n = ('fontaine', 'animalerie', 'trophees').index(k); i0, j0 = PLOTS[n]
    return (lambda s, f=getattr(b2, k): f(s, i0, j0)), _emp(i0, j0)
MAT = (('marble', 'marble'), ('stone', 'stone'), ('tile', 'tile'), ('blue', 'blue'), ('thatch', 'thatch'), ('wood', 'wood'), ('bro', 'bro'), ('gold', 'gold'))
def mat(c):
    for p, m in MAT:
        if c.startswith(p): return m
    return 'stone'
P.update({'lierre': (70, 120, 52), 'lierreH': (110, 160, 70), 'mousse': (118, 146, 66), 'fente': (70, 62, 56)})

def ruine(k, graine=None):
    f, (x0, y0, w, d) = dessin(k); Hmax, mn = PARAM[k]; g = graine if graine is not None else sum(map(ord, k))
    def plafond(x, y):
        def n(a, b): return random.Random(a * 7919 + b * 104729 + g).random()
        u, v = x / 6, y / 6; a, b = math.floor(u), math.floor(v); fu, fv = u - a, v - b
        r = (n(a, b) * (1 - fu) + n(a + 1, b) * fu) * (1 - fv) + (n(a, b + 1) * (1 - fu) + n(a + 1, b + 1) * fu) * fv
        r = min(1, max(0, (r - .5) * 1.6 + .5))
        t = min(1, max(0, ((x - x0) + (y - y0)) / (w + d)))
        return max(mn, Hmax * (1.1 - .55 * t) * (.42 + .72 * r))
    s = C(); s.ruiner(plafond); random.seed(g); f(s)
    rr = random.Random(g)
    # débris : morceaux de ce qui est tombé (tuiles du toit, blocs, tambours de colonne), au sol et sur le dallage
    deb = s.debris[:]; rr.shuffle(deb); s.ruine = None
    pieces = []
    for (X, Y, c) in deb[:16]:
        m = mat(c); X += rr.uniform(-5, 5); Y += rr.uniform(-5, 5)
        dedans = x0 + 4 < X < x0 + w - 4 and y0 + 4 < Y < y0 + d - 4
        z = mn - .5 if dedans else 0
        if not dedans and not (X > x0 + w - 6 or Y > y0 + d - 6): continue        # rien derrière les murs du fond
        pieces.append((X + Y, X, Y, z, m))
    for _ in range(7):                                                           # éboulis devant et sur le côté
        if rr.random() < .5: X, Y = x0 + rr.uniform(0, w), y0 + d + rr.uniform(-2, 4)
        else: X, Y = x0 + w + rr.uniform(-2, 4), y0 + rr.uniform(0, d)
        pieces.append((X + Y, X, Y, 0, rr.choice(('stone', 'stone', 'marble'))))
    for (_, X, Y, z, m) in sorted(pieces):
        if m in ('tile', 'blue', 'thatch', 'bro', 'gold'):
            a = rr.uniform(1.5, 3); bx(s, X, Y, z, a, rr.uniform(1.5, 3), .8, m)
        elif m == 'marble' and rr.random() < .35:
            for t in range(rr.randint(1, 3)): cylinder(s, X + t * 3.3, Y, z, 1.6, 1.4, 'marble', 'marbleS', 'marbleH')
        else:
            a = rr.uniform(1.5, 3.2); bx(s, X, Y, z, a, rr.uniform(1.5, 3), rr.uniform(.8, 2.2), m)
    im = s.im
    # usure : couleurs passées
    A = np.array(im).astype(float); op = A[..., 3] > 0
    L = A[..., :3] @ [.3, .55, .15]
    for i, t in enumerate((.98, .94, .86)): A[..., i] = np.where(op, (A[..., i] * .62 + L[..., None][..., 0] * .38) * t, A[..., i])
    im = Image.fromarray(A.clip(0, 255).astype('uint8')).copy()
    px = im.load(); W2, H2 = im.size
    def c(k): return P[k] + (255,)
    opaque = [(x, y) for y in range(1, H2 - 1) for x in range(1, W2 - 1) if px[x, y][3] > 200]
    bords = [(x, y) for (x, y) in opaque if px[x, y - 1][3] == 0]
    for (x, y) in bords:                                                         # mousse sur les arêtes cassées
        if rr.random() < .25: px[x, y] = c(rr.choice(('mousse', 'lierreH', 'mousse')))
    for (x, y) in rr.sample(opaque, min(len(opaque), len(opaque) // 110)): px[x, y] = c(rr.choice(('mousse', 'fente', 'mousse')))
    for _ in range(8):                                                           # fissures
        x, y = rr.choice(opaque)
        for k2 in range(rr.randint(3, 6)):
            if px[x, y][3] > 200: px[x, y] = c('fente')
            x += rr.choice((-1, 0, 1)); y += 1
    for _ in range(8):                                                           # lierre qui retombe des arêtes
        x, y = rr.choice(bords)
        for k2 in range(rr.randint(4, 11)):
            if not (0 <= x < W2 and 0 <= y < H2) or px[x, y][3] < 200: break
            px[x, y] = c('lierre' if k2 % 3 else 'lierreH')
            if k2 % 3 == 1 and x + 1 < W2 and px[x + 1, y][3] > 200: px[x + 1, y] = c('lierreH')
            y += 1; x += rr.choice((0, 0, -1, 1))
    s.im = im; s.D = s.d = __import__('PIL.ImageDraw', fromlist=['x']).Draw(im)
    # herbes folles et buissons au pied
    for _ in range(26):
        if rr.random() < .5: X, Y = x0 + rr.uniform(0, w), y0 + d + rr.uniform(-1, 2)
        else: X, Y = x0 + w + rr.uniform(-1, 2), y0 + rr.uniform(0, d)
        sx, sy = pr(X, Y, 0); touffe_spr(s, round(sx), round(sy))
    for _ in range(2):
        X, Y = (x0 + rr.uniform(.1, .9) * w, y0 + d + 1) if rr.random() < .5 else (x0 + w + 1, y0 + rr.uniform(.1, .9) * d)
        sx, sy = pr(X, Y, 0); touffu(s, sx, sy - 3, 3.5, ('buiD', 'buiS', 'bui', 'buiH'), rr.randint(0, 99), .8)
    outline_im(s.im); return s.im
