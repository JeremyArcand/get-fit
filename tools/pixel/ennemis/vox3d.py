"""Créatures en vraie vue iso (caméra basse), modelées en ellipsoïdes 3D et rendues en pixel art.
   Tournées vers le bas-gauche (vers le joueur). 2 images de respiration. Variantes."""
import math, random, json, sys, colorsys
from PIL import Image
YR, ZS, K = .32, 1.0, 2.0
LUM = (-.5, -.2, .84)
def ramp(*h): return tuple(tuple(int(x[i:i + 2], 16) for i in (1, 3, 5)) for x in h)
def rendu(parts, W, H, ox, oy, psi=0.0, k=None):
    zb, col = {}, {}; K = k or globals()['K']; cs, sn = math.cos(psi), math.sin(psi); Lr = LUM
    for (cx, cy, cz, rx, ry, rz, pal, tex) in parts:
        st = .5 / K
        for i in range(-int(rx / st) - 1, int(rx / st) + 2):
            for j in range(-int(ry / st) - 1, int(ry / st) + 2):
                for k in range(-int(rz / st) - 1, int(rz / st) + 2):
                    x, y, z = i * st, j * st, k * st; e = (x / rx) ** 2 + (y / ry) ** 2 + (z / rz) ** 2
                    if not (.66 < e <= 1): continue
                    X0, Y0, Z = cx + x, cy + y, cz + z; X, Y = X0 * cs - Y0 * sn, X0 * sn + Y0 * cs
                    sx = round(ox + (X - Y) * K); sy = round(oy + ((X + Y) * YR - Z * ZS) * K); d = (X + Y) + Z * .25
                    if d <= zb.get((sx, sy), -1e9): continue
                    n0 = (x / rx ** 2, y / ry ** 2, z / rz ** 2); n = (n0[0] * cs - n0[1] * sn, n0[0] * sn + n0[1] * cs, n0[2]); ln = math.sqrt(sum(v * v for v in n)) or 1
                    v = sum(a * b for a, b in zip(n, Lr)) / ln
                    if tex: v += (((int(X0 * 3) * 7 + int(Y0 * 3) * 13 + int(Z * 3) * 5) % 9) - 4) * .045
                    t = 0 if v > .62 else 1 if v > .28 else 2 if v > -.1 else 3 if v > -.5 else 4
                    zb[(sx, sy)] = d; col[(sx, sy)] = pal[t]
    im = Image.new('RGBA', (W, H)); p = im.load()
    for (x, y), c in col.items():
        if 0 <= x < W and 0 <= y < H: p[x, y] = c + (255,)
    contour(im, (27, 20, 16)); return im
def contour(im, c):
    p = im.load(); W, H = im.size
    add = [(x, y) for y in range(H) for x in range(W) if p[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and p[x + a, y + b][3] > 200 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for q in add: p[q] = c + (255,)
def seg(a, b, r, pal, tex=False, n=None):
    """chaîne de sphères de a à b (membres, cornes, plumes)"""
    r0, r1 = (r if isinstance(r, tuple) else (r, r)); L = math.dist(a, b); n = n or max(2, int(L / (min(r0, r1) * .7)) + 1)
    return [tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) + ((r0 + (r1 - r0) * t),) * 3 + (pal, tex) for t in [k / (n - 1) for k in range(n)]]
SOMBRE = ramp('#6a5046', '#4f3a32', '#3a2a24', '#2a1d18', '#1d1310'); CRETE = ramp('#5a4038', '#3e2c26', '#2e201b', '#221712', '#160e0b')
GROIN = ramp('#f2c3b6', '#e0a698', '#c98a7e', '#a8706a', '#86564f'); IVOIRE = ramp('#fffdf3', '#f4ecd6', '#ddd0b0', '#bfae8a', '#9a8a68')
SABOT = ramp('#4a3a34', '#3a2c27', '#2a1f1b', '#1e1512', '#140d0b'); OEIL = ramp('#ff9070', '#ff5a3c', '#e0402a', '#b02a1c', '#801a10')
BRONZE = ramp('#ffd9a0', '#e0a050', '#b87a2e', '#8a5420', '#5a3414'); OR = ramp('#fff6c0', '#ffd84a', '#e0a820', '#a87414', '#6e4a0c')
CUIR = ramp('#b07a4a', '#8e5c34', '#6e4426', '#50301a', '#341e10'); ROUGE = ramp('#ff8a6a', '#e04a34', '#b42e22', '#841c16', '#56100c')
OS = ramp('#fffbe8', '#ece2c4', '#cfc09a', '#a89874', '#7c6e52'); FER = ramp('#eef2f6', '#bcc4ce', '#8a94a2', '#5e6674', '#3c424c')
BOIS2 = ramp('#c8925a', '#a2703e', '#7e542c', '#5c3c1e', '#3e2812')
def lueurP(c): return ramp(c, c, c, c, c)
PEAU = ramp('#f6d2ae', '#e6b48a', '#cc9468', '#a8744e', '#7e5236'); NOIR = ramp('#3a2e2a', '#2a201c', '#1e1614', '#140e0c', '#0c0807')
def sanglier(b, v='normal'):
    POIL = {'veteran': ramp('#9a8a80', '#7c6c62', '#605248', '#463a32', '#2e2420'), 'corrompu': ramp('#5a3448', '#44243a', '#321a2c', '#22101e', '#160a14'),
            'champion': ramp('#7a4a3a', '#62382c', '#4c2a20', '#381e16', '#24120c')}.get(v, ramp('#8e6a58', '#735445', '#5a4036', '#432e26', '#2e1f19')); P = []
    for (x, y, r) in ((-5.5, 10, 2.5), (5.5, 10, 2.5), (-5, -11, 2.2), (5, -11, 2.2)):
        P += [(x, y, 5.5, r, r, 5.8, SOMBRE, True), (x, y, .9, r + .2, r + .3, 1.1, SABOT, False)]
    P += [(0, 6, 15.5 + b, 10.5, 12, 10.5 + b, POIL, True), (0, -9, 13.5 + b * .6, 9, 10, 8.8, POIL, True), (0, -16, 12.5, 6.5, 4.5, 6.5, POIL, True)]
    P += [(0, 19, 13, 7.5, 7, 7, POIL, True), (0, 25, 10.5, 5.2, 5, 4.8, POIL, True), (0, 29.5, 9.2, 3.9, 1.6, 3.4, GROIN, False)]
    P += [(s * 1.3, 31, 9.5, .8, .4, .9, SABOT, False) for s in (-1, 1)]
    P += [(s * 4.6, 23.5, 15, 1.3, 1.1, 1.2, OEIL, False) for s in (-1, 1)] + [(s * 4.4, 23.8, 16.8, 1.8, .9, .5, CRETE, False) for s in (-1, 1)]
    P += [(s * 4.4, 17, 20.5, 1.8, 1.2, 3.2, SOMBRE, True) for s in (-1, 1)]
    for s in (-1, 1):
        for k in range(9): a = k / 8; P.append((s * (3.8 + a * 2.2), 28 + a * 2.2, 6 + a * 5.5 + a * a * 2.5, 1.05 - a * .55, .95 - a * .4, .95, IVOIRE, False))
    for y in range(-17, 18):
        h = 2.6 + (2.4 if -4 < y < 12 else 0) + (y % 3 == 0) * 1.2
        P.append(((y % 2) * .9 - .45, y, 24.5 + b - abs(y - 4) * .16 + h * .5, .55, .6, h, CRETE, False))
    P.append((0, -21, 15, .8, 2.2, .8, CRETE, False))
    if v in ('veteran', 'champion'):
        M = BRONZE if v == 'veteran' else OR
        P += [(0, 23.5, 15.6, 5.3, 4.6, 3.2, M, False), (0, 27, 13.2, 3.2, 2.2, 2, M, False)]                      # chanfrein
        for k in range(14): a = k * 2 * math.pi / 14; P.append((math.cos(a) * 8.2, 13.5, 13.5 + math.sin(a) * 8.2, 1.3, 1.3, 1.3, CUIR if v == 'veteran' else ROUGE, False))  # collier
        for k in range(0, 14, 2): a = k * 2 * math.pi / 14; P.append((math.cos(a) * 9.8, 13.5, 13.5 + math.sin(a) * 9.8, .7, .7, .7, FER if v == 'veteran' else OR, False))
        if v == 'champion':
            P += [(0, 2, 24.3, 9, 9, 2.5, ROUGE, False), (0, 2, 26.5, 6.5, 6.5, 1.6, OR, False)]                       # caparaçon + plaque
            P += [(s * 9.2, 2, 19, 1.2, 8, 4.5, ROUGE, False) for s in (-1, 1)] + [(s * 9.6, 2, 15, .6, 8.2, .8, OR, False) for s in (-1, 1)]
    if v == 'corrompu':
        for y in range(-14, 16, 4): P.append((0, y, 27 - abs(y - 4) * .16, .9, .9, 4.2, OS, False))                     # os en pointes
        P += [(s * 5.5, 13, 11 + k, .5, .5, .5, lueurP('#ff6a2a'), False) for s in (-1, 1) for k in (0, 2, 4)]     # veines de braise
    return P
def satyre(b, v='normal'):
    FUR = {'veteran': ramp('#8a8070', '#6e6458', '#544c42', '#3c3630', '#28241e'), 'corrompu': ramp('#4a3058', '#382446', '#2a1a36', '#1c1026', '#120a18'),
           'champion': ramp('#6a3a28', '#56301e', '#422416', '#30180e', '#200e08')}.get(v, ramp('#a87a52', '#8a6040', '#6e4a30', '#523622', '#3a2516')); CHEV = ramp('#7a5638', '#5e402a', '#46301e', '#322114', '#22160d')
    CORNE = ramp('#fbf3dc', '#e8dbb8', '#cdbb92', '#a89670', '#82724f'); BOIS = ramp('#d8a060', '#b07c44', '#8c6032', '#6a4624', '#4a3018')
    P = []
    for s in (-1, 1):   # pattes de bouc : cuisse vers l'avant, jarret vers l'arrière, sabot
        x = s * 3.2; P += seg((x, 0, 17), (x, 2.5, 11), (3, 2.4), FUR, True) + seg((x, 2.5, 11), (x, -1, 4.5), (2.2, 1.6), FUR, True) + seg((x, -1, 4.5), (x, .6, 1.2), (1.5, 1.3), FUR, True)
        P.append((x, 1, .8, 1.8, 2.3, .9, SABOT, False))
    P += [(0, 0, 17 + b * .3, 5.6, 4.2, 3.8, FUR, True)]                                   # bassin poilu
    P += [(0, .3, 23.5 + b * .5, 5.6, 3.8, 6.2 + b * .3, PEAU, False), (0, 1.6, 26 + b * .5, 4.8, 3, 3.6, PEAU, False)]   # torse
    P += seg((5.8, 0, 27.5 + b * .5), (6.8, 1.4, 21), (1.8, 1.5), PEAU) + [(6.9, 1.6, 19.8, 1.6, 1.6, 1.4, PEAU, False)]  # bras droit
    P += seg((-5.8, .5, 27.5 + b * .5), (-6.5, 5.5, 23.5), (1.8, 1.5), PEAU) + [(-6, 7, 23.5, 1.6, 1.6, 1.5, PEAU, False)]  # bras gauche tendu
    for k in range(6): P.append((-8.5 + k * 1.15, 8, 24.5 - k * .35, .55, .55, 2.8 - k * .32, BOIS, False))           # flûte de Pan
    z = b * .6; BLANC = ramp('#ffffff', '#f2eee4', '#d8d2c4', '#b8b0a0', '#948c7c')
    P += [(s * 2.4, 3.2, 26.5 + z, 2.3, 1.2, 2.2, PEAU, False) for s in (-1, 1)]                               # pectoraux
    P += [(0, 1, 34 + z, 4, 3.8, 4.4, PEAU, False), (0, 4, 33.5 + z, 1, 1.6, 1.2, PEAU, False)]                # tête + nez
    P += seg((0, 3.6, 31.5 + z), (0, 5, 26.5 + z), (2.2, .6), CHEV, True)                                      # barbe en pointe
    P += [(0, .3, 37.6 + z, 4.3, 4.2, 2, CHEV, True), (0, -2.4, 35.5 + z, 3.8, 2, 3.5, CHEV, True)]
    P += [(s * 1.7, 3.7, 35 + z, .8, .4, .6, BLANC, False) for s in (-1, 1)] + [(s * 1.7, 4.1, 35 + z, .4, .3, .4, NOIR, False) for s in (-1, 1)]
    P += [(s * 1.7, 3.9, 36.2 + z, 1, .4, .3, CHEV, False) for s in (-1, 1)]                                     # sourcils
    P += [(s * 4.7, 0, 35 + z, .8, 2.2, .8, PEAU, False) for s in (-1, 1)]
    for s in (-1, 1): P += seg((s * 2.4, 0, 38.5 + b * .6), (s * 4.8, -2.5, 41.5), (1.2, .9), CORNE) + seg((s * 4.8, -2.5, 41.5), (s * 5.6, -1, 43.5), (.9, .6), CORNE)
    if v in ('veteran', 'champion'):
        M = BRONZE if v == 'veteran' else OR
        P += [(0, .3, 37.2 + z, 4.6, 4.5, 2.6, M, False), (0, 3.8, 36.2 + z, 3.6, .8, 1.2, M, False)]                    # casque
        P += [(s * 6, .2, 28.2 + z, 2.6, 2.4, 1.6, M, False) for s in (-1, 1)]                                       # épaulières
        P += seg((-5, 3.4, 30 + z), (5, 3.6, 20 + z), (.8, .8), CUIR)                                                 # baudrier
        P += [(0, 2.2, 18.5, 5.8, 3.8, 1.6, CUIR if v == 'veteran' else ROUGE, False)]                                # ceinture / pagne
        P += seg((7, 1.8, 8), (7.4, 2.6, 40), (.6, .6), BOIS2) + seg((7.4, 2.6, 40), (7.5, 2.8, 44), (1.1, .3), FER if v == 'veteran' else OR)   # lance
    if v == 'champion':
        P += [(0, -.5, 41 + z, 1, 3.8, 2.4, ROUGE, False)]                                                             # cimier rouge
        P += [(-8, 6.5, 24, 4.2, 1.2, 4.2, OR, False), (-8, 7.4, 24, 2.6, .8, 2.6, ROUGE, False), (-8, 7.9, 24, 1, .5, 1, OR, False)]   # bouclier rond
    if v == 'corrompu':
        for s in (-1, 1): P += seg((s * 5.6, -1, 43.5), (s * 7.5, -3, 47), (.7, .3), OS)
        P += [(s * 1.7, 4.2, 35 + z, .6, .4, .6, lueurP('#ffe14d'), False) for s in (-1, 1)] + [(0, 3.4, 26 + z - k * 2, .5, .4, .5, lueurP('#c79bff'), False) for k in range(3)]
    return P
    return P
def lion(b, v='normal'):
    POIL = {'veteran': ramp('#d8c4a0', '#bca682', '#9c8664', '#7a6648', '#56462e'), 'corrompu': ramp('#3e3a58', '#2e2a46', '#221e36', '#161226', '#0e0a18'),
            'champion': ramp('#ffd88a', '#f0b862', '#d09440', '#a06c2a', '#74481a')}.get(v, ramp('#f0c070', '#d8a252', '#ba843a', '#94642a', '#6c461c'))
    CRIN = {'veteran': ramp('#7a6a5a', '#5e5044', '#463c32', '#322a22', '#201a14'), 'corrompu': ramp('#9fe8ff', '#4fb3ff', '#2f7ad8', '#1b4a8a', '#0e2a52'),
            'champion': ramp('#e04a34', '#b42e22', '#8a1c16', '#64120e', '#420a08')}.get(v, ramp('#c87a32', '#a85e22', '#864618', '#663210', '#46200a'))
    TRUF = ramp('#6a3e36', '#54302a', '#40241f', '#2e1915', '#1e100d'); BLANC = ramp('#ffffff', '#f2eee4', '#d8d2c4', '#b8b0a0', '#948c7c'); P = []
    for (x, y, r) in ((-4.6, 11, 2.4), (4.6, 11, 2.4), (-4.4, -12, 2.3), (4.4, -12, 2.3)):
        P += seg((x, y, 11), (x, y + .5, 2), (r, r * .9), POIL, True) + [(x, y + 1.2, 1.1, r + .4, r + .8, 1.2, POIL, False)]
    P += [(0, 4, 14 + b, 6.8, 13.5, 6.4 + b * .5, POIL, True), (0, -9, 13.6 + b * .4, 6.2, 6.5, 6, POIL, True), (0, 8, 10.5, 5.4, 6, 3.5, POIL, True)]
    P += seg((0, -15, 14), (0, -20, 18), (1, .8), POIL) + seg((0, -20, 18), (0, -23, 21), (.8, .7), POIL) + [(0, -23.5, 22, 1.7, 1.7, 2, CRIN, True)]
    R = random.Random(5)
    for k in range(40):                                                                                     # crinière hirsute
        a = k * 2 * math.pi / 40; rr = 7.5 + R.uniform(-.8, 1.6); dy = R.uniform(-2.5, 1.5)
        P.append((math.cos(a) * rr, 14.5 + dy + math.sin(a) * .8, 18.5 + b + math.sin(a) * rr * .95, 3, 3.4, 3, CRIN, True))
    P += [(0, 12, 16 + b, 6, 6, 6, CRIN, True)]
    P += [(0, 17.5, 18.5 + b, 4.8, 4, 4.6, POIL, True), (0, 21.5, 16.8 + b, 3, 3.2, 2.6, POIL, True), (0, 23.6, 17.6 + b, 1.5, .8, 1.1, TRUF, False)]
    P += [(0, 22.6, 14.6 + b, 2.2, 1.8, .9, TRUF, False)] + [(s * 1.1, 23.3, 14.7 + b, .35, .4, 1, BLANC, False) for s in (-1, 1)]      # gueule + crocs
    P += [(s * 2.1, 20.6, 20.2 + b, .8, .5, .7, OEIL, False) for s in (-1, 1)] + [(s * 2.1, 20.6, 21.3 + b, 1.4, .6, .4, TRUF, False) for s in (-1, 1)]
    P += [(s * 4, 15.5, 23.5 + b, 1.3, .9, 1.4, POIL, False) for s in (-1, 1)]
    if v in ('veteran', 'champion'):
        M = BRONZE if v == 'veteran' else OR
        P += [(0, 19.5, 22 + b, 3.6, 3, 1.8, M, False), (0, 22, 18.6 + b, 2.4, 1.8, 1.4, M, False)]                    # masque
        P += [(s * 6.6, 6, 16 + b, 1.6, 6, 4, M, False) for s in (-1, 1)]                                            # plaques d'épaules
        P += [(0, -2, 21.4 + b, 6.4, 9, 1.6, CUIR if v == 'veteran' else ROUGE, False)]                               # tapis de dos
    if v == 'champion':
        P += [(0, -2, 23 + b, 4, 6, 1.2, OR, False)] + [(s * 2.6, 15, 27 + b, .6, .6, 2.2, OR, False) for s in (-1, 0, 1)]   # couronne
    if v == 'corrompu':
        P += [(s * 2.1, 20.8, 20.2 + b, .9, .5, .8, lueurP('#bff4ff'), False) for s in (-1, 1)]
        for k in range(5): P.append((0, -10 + k * 4, 21 + b, .9, .9, 2.6, OS, False))
    return P
def harpie(b, v='normal'):
    AILE = {'veteran': ramp('#c8bca8', '#a89a84', '#887a64', '#6a5c48', '#4c4032'), 'corrompu': ramp('#5ae0b0', '#2ea888', '#1e7464', '#124a42', '#0a2c28'),
            'champion': ramp('#ff9a7a', '#e86a4a', '#c04a32', '#8e3022', '#5e1a12')}.get(v, ramp('#c4b4e2', '#a492ca', '#8472ae', '#645490', '#463870'))
    PLUME = {'veteran': ramp('#8a7c6a', '#6e6252', '#54483c', '#3c322a', '#28201a'), 'corrompu': ramp('#2a3a3a', '#1e2c2c', '#142020', '#0c1616', '#060c0c'),
             'champion': ramp('#ffd84a', '#e0a820', '#b47e14', '#84580c', '#583806')}.get(v, ramp('#9a88c2', '#7e6ca8', '#62528c', '#4a3c70', '#342852'))
    CHEV = ramp('#4e3a5e', '#3c2c4c', '#2c203a', '#20162a', '#150e1c'); SERRE = ramp('#f2d070', '#d8b04c', '#b48c34', '#8c6a22', '#664c16')
    up = b == 0; P = []; Z0 = 16
    for s in (-1, 1):
        for k in range(11):
            t = k / 10; ang = (1.05 if up else .05) - t * (.75 if up else .55); ln = 6 + t * 9 + (k % 2) * 1.5
            x0 = s * (4.5 + t * 2.5); z0 = Z0 + 21 - t * 4
            P += seg((x0, -1.5, z0), (x0 + s * ln * math.cos(ang) * 1.5, -2 - t * 2, z0 + ln * math.sin(ang) * 1.25), (2.1 - t * .6, .7), PLUME if k % 3 == 0 else AILE, n=9)
    P += [(0, 0, Z0 + 13, 4.6, 3.6, 6.2, PLUME, True), (0, .6, Z0 + 8.5, 3.2, 2.6, 3, PLUME, True)]                    # corps d'oiseau
    P += [(0, 1.2, Z0 + 19.5, 3.8, 2.8, 3.2, PEAU, False)]                                                          # torse
    for s in (-1, 1):
        P += seg((s * 1.8, .5, Z0 + 6), (s * 2.1, 1.5, Z0 + 1.5), (.9, .7), SERRE) + [(s * 2.1 + d * .9, 2.8, Z0 + .8, .45, 1.4, .45, SERRE, False) for d in (-1, 0, 1)]
    P += seg((0, -2.5, Z0 + 27), (0, -4, Z0 + 15), (4, 2.2), CHEV, True)                                             # longue chevelure dans le dos
    P += [(0, .6, Z0 + 25.5, 3.4, 3.2, 3.6, PEAU, False), (0, -.6, Z0 + 27.6, 3.9, 3.6, 2.3, CHEV, True)]
    P += [(s * 3.3, .4, Z0 + 23.5, 1.2, 1.8, 3.5, CHEV, True) for s in (-1, 1)]
    P += [(s * 1.35, 3.6, Z0 + 26, .65, .4, .6, OEIL, False) for s in (-1, 1)] + [(0, 3.7, Z0 + 23.9, .9, .3, .3, ramp('#8a2a2a', '#7a2020', '#601818', '#481010', '#300808'), False)]
    if v in ('veteran', 'champion'):
        M = BRONZE if v == 'veteran' else OR
        P += [(0, .3, Z0 + 28.6, 3.9, 3.7, .9, M, False), (0, 1.5, Z0 + 19.8, 4, 2.4, 2.8, M, False)]                  # diadème + plastron
        P += [(s * 2.1 + d * .9, 3.4, Z0 + .6, .35, 1.6, .35, FER if v == 'veteran' else OR, False) for s in (-1, 1) for d in (-1, 0, 1)]   # lames aux serres
    if v == 'champion':
        P += [(s * 1.6, .3, Z0 + 30, .5, .5, 1.6, OR, False) for s in (-1, 0, 1)] + [(0, 3.1, Z0 + 20, 1, .5, 1, ROUGE, False)]
    if v == 'corrompu':
        P += [(s * 1.35, 3.7, Z0 + 26, .7, .4, .65, lueurP('#7fffd0'), False) for s in (-1, 1)]
        for s in (-1, 1): P += seg((s * 2.4, -.5, Z0 + 28.5), (s * 4.5, -2.5, Z0 + 33), (.7, .3), OS)
    return P
def cyclope(b, v='normal'):
    """géant à un œil, massue, pagne de peau de bête"""
    PE = {'veteran': ramp('#c8b8a0', '#a89880', '#887862', '#6a5a48', '#4c3e30'), 'corrompu': ramp('#7a6a8a', '#5e506e', '#463c54', '#30283c', '#201a28'),
          'champion': ramp('#e8b08a', '#cc906a', '#aa704e', '#845238', '#5c3624')}.get(v, ramp('#d8a880', '#bc8a62', '#9a6c4a', '#7a5238', '#563826'))
    FOUR = ramp('#8a6a4a', '#6e5238', '#543e2a', '#3c2c1e', '#281c12'); CH = ramp('#5a4030', '#463224', '#34241a', '#241810', '#160e08')
    BLANC = ramp('#ffffff', '#f2eee4', '#d8d2c4', '#b8b0a0', '#948c7c'); P = []
    for s in (-1, 1):   # jambes massives
        x = s * 4.2; P += seg((x, 0, 20), (x, 1.5, 10), (4, 3.2), PE, True) + seg((x, 1.5, 10), (x, 0, 2.5), (3.2, 2.6), PE, True) + [(x, 1.6, 1.2, 3, 4, 1.4, PE, True)]
    P += [(0, 0, 21 + b * .3, 8, 6, 5, FOUR, True), (0, 2, 18, 7, 4.5, 3, FOUR, True)]                                    # pagne de fourrure
    P += [(0, -.5, 29 + b * .5, 8.6, 6.2, 8.4 + b * .3, PE, True), (0, 2.4, 33 + b * .5, 7.6, 4.4, 4.6, PE, True), (0, 2.6, 25.5 + b * .5, 6.6, 4.6, 4.4, PE, True)]  # torse + ventre
    P += [(s * 3.4, 5.2, 34 + b * .5, 3.4, 1.6, 2.6, PE, False) for s in (-1, 1)]
    P += [(s * 9.5, -.5, 36 + b * .5, 3.8, 3.6, 3.4, PE, True) for s in (-1, 1)]                                            # épaules
    P += seg((-9.8, 0, 36 + b * .5), (-11, 2, 27), (3.2, 2.6), PE, True) + seg((-11, 2, 27), (-10.5, 5, 19), (2.6, 2.2), PE, True) + [(-10.5, 5.6, 18, 2.6, 2.6, 2.4, PE, True)]  # bras gauche
    P += seg((9.8, 0, 36 + b * .5), (11.5, 3, 28), (3.2, 2.6), PE, True) + seg((11.5, 3, 28), (11, 7, 21), (2.6, 2.2), PE, True) + [(11, 7.8, 20.5, 2.6, 2.6, 2.4, PE, True)]
    P += seg((11, 8.5, 22), (12.5, 13, 3), (1.6, 3.6), BOIS2, True)                                                       # massue posée au sol
    for k in range(5): P.append((12 + (k % 2) * 1.6 - .8, 11 + k * .5, 11 - k * 1.7, .9, .9, .9, FER if v != 'normal' else OS, False))   # clous
    z = b * .6
    P += [(0, 1.5, 43 + z, 5.4, 5, 5.6, PE, True), (0, 6.8, 41.2 + z, 1.8, 1.4, 1.6, PE, False)]                                # tête + nez
    P += [(0, 6.2, 44.4 + z, 2.6, .9, 2, BLANC, False), (0, 6.9, 44.4 + z, 1.3, .5, 1.3, OEIL if v != 'corrompu' else lueurP('#c79bff'), False), (0, 7.3, 44.4 + z, .6, .3, .6, NOIR, False)]  # L'ŒIL
    P += [(0, 6.2, 46.8 + z, 3.2, .8, .7, CH, False), (0, 6.1, 38.9 + z, 2.6, .6, .6, NOIR, False)]                             # sourcil + bouche
    P += [(s * 1.3, 6.3, 38.4 + z, .5, .4, .9, BLANC, False) for s in (-1, 1)]                                              # crocs
    P += [(0, 0, 48 + z, 4.6, 4.4, 2, CH, True)] + [(s * 5.2, 1, 43 + z, 1, 1.6, 1.8, PE, False) for s in (-1, 1)]
    if v in ('veteran', 'champion'):
        M = BRONZE if v == 'veteran' else OR
        P += [(s * 9.6, -.3, 39 + z, 4, 4, 2, M, False) for s in (-1, 1)] + seg((-8, 4, 39), (7, 4.6, 24), (1, 1), CUIR)    # épaulières + baudrier
        P += [(0, .5, 47.5 + z, 5.8, 5.4, 3, M, False)]                                                                    # casque
    if v == 'champion': P += [(0, -1, 51 + z, 1.4, 4.6, 2.6, ROUGE, False)] + [(s * 2, 3.8, 49 + z, .6, .6, 2, OR, False) for s in (-1, 1)]
    if v == 'corrompu':
        for s in (-1, 1): P += seg((s * 3, 0, 49 + z), (s * 6, -2, 55), (1, .4), OS)
        P += [(0, 3 + k * .2, 30 - k * 3, .5, .5, .5, lueurP('#c79bff'), False) for k in range(4)]
    return P
def talos(b, v='normal'):
    """géant de bronze : plaques rivetées, veine d'ichor lumineuse, yeux de braise"""
    BZ = {'veteran': ramp('#e8e4d8', '#c4bcaa', '#9a907c', '#706654', '#4c4434'), 'corrompu': ramp('#5a7a6a', '#3e5a4c', '#2c4236', '#1c2c24', '#101a14'),
          'champion': ramp('#fff4c0', '#ffd24a', '#d89a1c', '#9a6a0c', '#644406')}.get(v, ramp('#ffd9a0', '#e0a050', '#b87a2e', '#8a5420', '#5a3414'))
    ICH = lueurP({'corrompu': '#7fffd0', 'champion': '#ff8a3a'}.get(v, '#ff6a2a')); SOMB = ramp('#5a3a20', '#46301a', '#342414', '#24180c', '#160e06'); P = []
    for s in (-1, 1):
        x = s * 4.4; P += seg((x, 0, 21), (x, 1, 11), (3.4, 3), BZ) + [(x, 1, 11, 3.2, 3.2, 2.2, SOMB, False)] + seg((x, 1, 11), (x, 0, 3), (3, 3.2), BZ) + [(x, 1.4, 1.4, 3.4, 4.4, 1.6, BZ, False)]
    P += [(0, 0, 21 + b * .2, 7, 5, 3.4, SOMB, False), (0, 0, 22 + b * .2, 6.6, 4.6, 3.2, BZ, False)]                         # bassin
    P += [(0, -.3, 30 + b * .4, 8.4, 5.8, 7.4, BZ, False), (0, 1.4, 34 + b * .4, 9, 5, 4.2, BZ, False)]                       # plastron
    P += [(s * 3.6, 5.2, 34.5 + b * .4, 3.6, 1, 2.6, BZ, False) for s in (-1, 1)] + [(0, 5.4, 28 + b * .4 - k * 2.4, 3, .9, .9, BZ, False) for k in range(3)]
    P += [(0, 5.9, 31 + b * .4, 1, .5, 6.4, ICH, False), (0, 6, 35 + b * .4, 1.6, .5, 1.6, ICH, False)]                      # veine d'ichor + cœur
    for s in (-1, 1):
        P += [(s * 10, 0, 36 + b * .4, 4.2, 4, 3.6, BZ, False), (s * 10, 0, 39.4 + b * .4, 2.4, 2.2, .8, BZ, False)]
        P += seg((s * 10.4, .4, 34), (s * 11.4, 2.5, 26), (3, 2.6), BZ) + [(s * 11.4, 2.5, 26, 2.8, 2.8, 1.8, SOMB, False)] + seg((s * 11.4, 2.5, 26), (s * 11.2, 4.5, 19), (2.8, 3), BZ)
        P += [(s * 11.2, 5, 17.6, 3, 3, 2.6, BZ, False)]
        for k in range(4): P.append((s * (8 + k * 1.6), 3.8, 37.8 + b * .4, .45, .45, .45, SOMB, False))                   # rivets
    z = b * .5
    P += [(0, .8, 43 + z, 4.6, 4.4, 4.8, BZ, False), (0, 5, 41.6 + z, 3.2, .7, .9, SOMB, False)]
    P += [(s * 1.7, 5.2, 44 + z, 1, .5, .6, ICH, False) for s in (-1, 1)]
    for k in range(7): P.append((0, -2.6 + k * 1, 48.6 + z - abs(k - 3) * .3, .9, .7, 1.8, BZ if k % 2 else SOMB, False))    # crête de bronze
    if v in ('veteran', 'champion'):
        P += seg((-12, 5, 14), (-12.5, 6, 46), (.7, .7), BOIS2) + seg((-12.5, 6, 46), (-12.6, 6.2, 51), (1.4, .3), FER if v == 'veteran' else OR)
    if v == 'champion': P += [(12.4, 6, 26, 1.2, 6, 6, ROUGE, False), (12.9, 6.4, 26, .8, 4, 4, OR, False)] + [(0, -1, 51 + z, 1.6, 5, 3, ROUGE, False)]
    if v == 'corrompu':
        for k in range(10): P.append((math.cos(k) * 7, 3 + math.sin(k * 2), 24 + k * 2.2, .7, .5, .7, ICH, False))
    return P
CREAT = {'cyclope': (cyclope, 130, 150, 65, 132), 'talos': (talos, 130, 150, 65, 132), 'sanglier': (sanglier, 150, 120, 75, 95), 'satyre': (satyre, 80, 110, 40, 100), 'lion': (lion, 140, 120, 70, 98), 'harpie': (harpie, 130, 130, 65, 118)}
def teinte(im, fn):
    p = im.load(); W, H = im.size
    for y in range(H):
        for x in range(W):
            r, g, bb, a = p[x, y]
            if a and (r, g, bb) != (27, 20, 16): p[x, y] = fn(r, g, bb) + (a,)
def lueur(im, c):
    p = im.load(); W, H = im.size
    add = [(x, y) for y in range(H) for x in range(W) if p[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and p[x + a, y + b][3] > 200 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for q in add: p[q] = c + (255,)
def variante(nom, v, f, combat=False):
    fn, W, H, ox, oy = CREAT[nom]
    if combat:   # vue de combat : tourné de profil vers la gauche, pixels ×2 comme le héros
        k = 1.75
        for _ in range(3):
            big = rendu(fn(f, 'normal' if v == 'shiny' else v), 260, 220, 130, 170, psi=math.radians(14 if nom == 'harpie' else 36), k=k); bb = big.getbbox()
            if bb[2] - bb[0] <= (130 if nom == 'harpie' else 150 if nom in ('cyclope', 'talos') else 112) or k < 1: break
            k *= (148 if nom in ('cyclope', 'talos') else 110) / (bb[2] - bb[0])
        im = big.crop((bb[0] - 3, bb[1] - 3, bb[2] + 3, bb[3] + 3)); im.info['pieds'] = (130 - bb[0] + 3, 170 - bb[1] + 3); W, H = im.size
    else: im = rendu(fn(f, 'normal' if v == 'shiny' else v), W, H, ox, oy)
    if v == 'corrompu':
        lueur(im, {'sanglier': (255, 120, 40), 'lion': (127, 212, 255), 'satyre': (199, 155, 255), 'harpie': (120, 255, 200), 'cyclope': (199, 155, 255), 'talos': (127, 255, 208)}[nom]); R = random.Random(f); p = im.load()
        for _ in range(40):
            x, y = R.randrange(W), R.randrange(H)
            if p[x, y][3] == 0: p[x, y] = {'sanglier': (255, 120, 40), 'lion': (127, 212, 255), 'satyre': (199, 155, 255), 'harpie': (120, 255, 200), 'cyclope': (199, 155, 255), 'talos': (127, 255, 208)}[nom] + (170,)
    if v == 'champion': lueur(im, (255, 214, 92))
    if v == 'shiny':
        def dore(r, g, b):
            l = (.3 * r + .55 * g + .15 * b) / 255
            pal = ((255, 250, 200), (255, 222, 96), (232, 176, 40), (176, 120, 24), (112, 70, 14))
            return pal[0 if l > .72 else 1 if l > .5 else 2 if l > .33 else 3 if l > .2 else 4]
        teinte(im, dore); lueur(im, (255, 250, 210))
        R = random.Random(9 + f); p = im.load()
        for _ in range(10):
            x, y = R.randrange(W), R.randrange(H)
            if p[x, y][3] > 200: p[x, y] = (255, 255, 230, 255)
    return im
if __name__ == '__main__':
    OUT = sys.argv[1]; meta = {}; noms = sys.argv[2:] or list(CREAT)
    for nom in noms:
        for v in ('normal', 'veteran', 'corrompu', 'champion', 'shiny'):
            fr = [variante(nom, v, f) for f in (0, 1)]; W, H = fr[0].size
            pl = Image.new('RGBA', (W * 2, H)); pl.alpha_composite(fr[0], (0, 0)); pl.alpha_composite(fr[1], (W, 0)); pl.save(f'{OUT}/iso_{nom}_{v}.png')
            bb = fr[0].getbbox(); m = {'w': W, 'h': H, 'pieds': [CREAT[nom][3], CREAT[nom][4] + (14 if nom == 'harpie' else 0)], 'haut': bb[3] - bb[1]}
            cb = [variante(nom, v, f, True) for f in (0, 1)]; cw = max(c.width for c in cb); ch = max(c.height for c in cb); px, py = cb[0].info['pieds']
            pl = Image.new('RGBA', (cw * 2, ch))
            for i, c in enumerate(cb): pl.alpha_composite(c, (i * cw + px - c.info['pieds'][0], py - c.info['pieds'][1]) if False else (i * cw, 0))
            pl.save(f'{OUT}/cb_{nom}_{v}.png'); m['cb'] = {'w': cw, 'h': ch, 'pieds': [px, py], 'haut': py - 3}
            meta[f'{nom}_{v}'] = m
    json.dump(meta, open(f'{OUT}/iso_ennemis.json', 'w'), separators=(',', ':')); print('ok')
