"""Nouveaux bâtiments construits sur les terrains à bâtir de l'île (même style que iso.py).
   python3 batiments2.py <sortie>  →  <nom>.png + positions relatives au chantier (decalages.json)
   Dans l'app, position = position du terrain (PLOTS) + décalage."""
import sys, json, math, random
sys.argv = sys.argv[:1] + ['/tmp/_iso_inutile']
import iso
from iso import C, T, bx, col, cylinder, ell_ring, pr, outline_im, chantier, PLOTS, P, roof_x, roof_y, amphore, pot_fleurs, brasero, banc, tonneau, caisse

OUT = 'out/bat2'
import os; os.makedirs(OUT, exist_ok=True)
P.update({'eau': (88, 164, 214), 'eauS': (62, 128, 184), 'eauH': (196, 232, 250), 'eauD': (44, 100, 160), 'piece': (250, 206, 70)})


def fontaine(s, i0, j0):
    """Fontaine des vœux : grand bassin de marbre, vasque à deux étages, statue dorée de Tyché"""
    x, y = i0 * T + 3, j0 * T + 3; w = 3 * T - 6; cx, cy = x + w / 2, y + w / 2
    # dallage
    s.poly([(x, y, 0), (x + w, y, 0), (x + w, y + w, 0), (x, y + w, 0)], 'marbleS')
    for k in range(0, int(w), 6):
        s.line((x + k, y, 0), (x + k, y + w, 0), 'marbleD'); s.line((x, y + k, 0), (x + w, y + k, 0), 'marbleD')
    pot_fleurs(s, x + 3, y + 3, 'flowR'); pot_fleurs(s, x + w - 3, y + 3, 'flowW'); banc(s, x + 2, y + w - 4, 7)
    # bassin
    cylinder(s, cx, cy, 0, 19, 5, 'marble', 'marbleS', 'marbleH')
    ell_ring(s, cx, cy, 5, 16.5, 'eauS'); ell_ring(s, cx, cy, 5, 14, 'eau')
    random.seed(3)
    for _ in range(9):                                   # pièces au fond de l'eau
        a, r = random.random() * 6.28, random.random() * 12; s.wpx(cx + r * math.cos(a), cy + r * math.sin(a), 5, 'piece')
    for a in (2.2, 2.6, 3.0): s.wpx(cx + 11 * math.cos(a), cy + 11 * math.sin(a), 5, 'eauH')
    # pilier, vasque haute
    cylinder(s, cx, cy, 5, 3.5, 9, 'marble', 'marbleS', 'marbleH')
    cylinder(s, cx, cy, 13, 10, 3, 'marble', 'marbleS', 'marbleH'); ell_ring(s, cx, cy, 16, 8.5, 'eauS'); ell_ring(s, cx, cy, 16, 7.5, 'eau')
    for a in (2.4, 2.8): s.wpx(cx + 5 * math.cos(a), cy + 5 * math.sin(a), 16, 'eauH')
    # jets d'eau qui retombent de la vasque haute dans le bassin
    for a in [k * 0.9 + .3 for k in range(7)]:
        for t in range(7):
            r = 10 + t * 1.1; z = 15 - t * t * .3
            s.wpx(cx + r * math.cos(a), cy + r * math.sin(a), z, 'eauH' if t % 2 == 0 else 'eau')
    cylinder(s, cx, cy, 16, 2.5, 4, 'marble', 'marbleS', 'marbleH')
    # statue dorée de Tyché
    sx, sy = pr(cx, cy, 20); sx, sy = round(sx), round(sy)
    d = s.d; G, GH, GS = s.c('gold'), s.c('goldH'), s.c('bro')
    d.polygon([(sx - 4, sy), (sx + 4, sy), (sx + 3, sy - 9), (sx - 3, sy - 9)], fill=G)        # robe
    d.polygon([(sx + 1, sy), (sx + 4, sy), (sx + 3, sy - 9), (sx + 1, sy - 9)], fill=GS)
    d.rectangle([sx - 3, sy - 14, sx + 3, sy - 9], fill=G); d.rectangle([sx + 1, sy - 14, sx + 3, sy - 9], fill=GS)   # buste
    d.ellipse([sx - 2, sy - 19, sx + 2, sy - 14], fill=GH); d.ellipse([sx - 1, sy - 21, sx + 2, sy - 18], fill=G)    # tête + chignon
    d.line([(sx - 3, sy - 13), (sx - 6, sy - 18)], fill=GH, width=2)                          # bras levé
    d.polygon([(sx + 3, sy - 12), (sx + 8, sy - 15), (sx + 9, sy - 12), (sx + 4, sy - 9)], fill=G)   # corne d'abondance
    d.ellipse([sx + 7, sy - 18, sx + 11, sy - 14], fill=s.c('flowR')); s.px(sx + 9, sy - 17, 'flowY'); s.px(sx + 8, sy - 15, 'leaf')
    s.px(sx - 1, sy - 18, 'goldH'); s.px(sx - 2, sy - 6, 'goldH'); s.px(sx - 6, sy - 19, 'goldH')
    pot_fleurs(s, x + w - 3, y + w - 3, 'blueH'); pot_fleurs(s, x + 3, y + w - 3, 'flowY') if False else None


def animalerie(s, i0, j0):
    """Animalerie : écurie en bois au toit de chaume, enclos, abreuvoir, foin, niche"""
    x, y = i0 * T + 3, j0 * T + 3; w = 3 * T - 6
    s.poly([(x, y, 0), (x + w, y, 0), (x + w, y + w, 0), (x, y + w, 0)], 'grassH')
    random.seed(5)
    for _ in range(30): s.wpx(x + random.random() * w, y + random.random() * w, 0, random.choice(('grass', 'grass2', 'dirt')))
    # écurie au fond
    bx(s, x + 2, y + 2, 0, 24, 18, 14, 'wood')
    for k in range(4, 24, 4): s.line((x + 2 + k, y + 20, 0), (x + 2 + k, y + 20, 14), 'woodS')
    s.poly([(x + 10, y + 20, 0), (x + 18, y + 20, 0), (x + 18, y + 20, 10), (x + 10, y + 20, 10)], 'dark')   # porte
    s.line((x + 10, y + 20, 10), (x + 18, y + 20, 0), 'woodH'); s.line((x + 10, y + 20, 0), (x + 18, y + 20, 10), 'woodH')
    roof_x(s, x, y, 14, 28, 22, 10, 'thatch', 'wood')
    # niche à droite
    bx(s, x + 31, y + 4, 0, 9, 9, 6, 'wood'); roof_x(s, x + 30, y + 3, 6, 11, 11, 4, 'tile', 'wood')
    s.poly([(x + 40, y + 7, 0), (x + 40, y + 10, 0), (x + 40, y + 10, 4), (x + 40, y + 7, 4)], 'dark')
    # enclos devant
    pts = [(x + 1, y + 24), (x + w - 1, y + 24), (x + w - 1, y + w - 1), (x + 1, y + w - 1)]
    for (X, Y) in pts: bx(s, X - 1, Y - 1, 0, 2, 2, 7, 'wood')
    for k in range(1, 4): bx(s, x + k * (w - 2) / 4, y + w - 2, 0, 1.5, 1.5, 6, 'wood')
    for (a, b) in ((1, 2), (2, 3), (3, 0)):
        (X1, Y1), (X2, Y2) = pts[a], pts[b]
        s.line((X1, Y1, 6), (X2, Y2, 6), 'woodH'); s.line((X1, Y1, 3), (X2, Y2, 3), 'wood')
    # abreuvoir + foin
    bx(s, x + 6, y + 30, 0, 10, 4, 3, 'wood'); s.poly([(x + 7, y + 31, 3), (x + 15, y + 31, 3), (x + 15, y + 33, 3), (x + 7, y + 33, 3)], 'eau')
    bx(s, x + 26, y + 28, 0, 8, 6, 5, 'thatch'); bx(s, x + 27, y + 29, 5, 6, 4, 3, 'thatch')
    if not s.ruine:
        for (dx, dy, c) in ((14, 34, 'awnW'), (19, 37, 'woodH'), (35, 36, 'awnW')):
            sx, sy = pr(x + dx, y + dy, 0); sx, sy = round(sx), round(sy)
            s.d.ellipse([sx - 2, sy - 3, sx + 2, sy], fill=s.c(c)); s.px(sx - 2, sy - 4, c); s.px(sx - 3, sy - 4, 'fire'); s.px(sx - 2, sy - 5, 'red')
    tonneau(s, x + w + 2, y + 18)
    # chouette perchée sur le poteau
    sx, sy = pr(x + w - 1, y + 24, 8); sx, sy = round(sx), round(sy)
    s.d.ellipse([sx - 2, sy - 6, sx + 2, sy], fill=s.c('woodH')); s.px(sx - 1, sy - 4, 'goldH'); s.px(sx + 1, sy - 4, 'goldH')


def trophees(s, i0, j0):
    """Salle des trophées : petit temple de marbre à coupole dorée, portes de bronze, coupe géante et bannières"""
    x, y = i0 * T + 3, j0 * T + 3; w = 3 * T - 6
    bx(s, x, y, 0, w, w, 2, 'marble'); bx(s, x + 3, y + 3, 2, w - 6, w - 6, 2, 'marble')
    bx(s, x + 6, y + 6, 4, w - 12, w - 16, 18, 'stone')
    for k in range(4): col(s, x + 8 + k * (w - 16) / 3, y + w - 8, 4, 18)
    for k in range(3): col(s, x + w - 6, y + 9 + k * (w - 20) / 2, 4, 18)
    s.poly([(x + w / 2 - 4, y + w - 10, 4), (x + w / 2 + 4, y + w - 10, 4), (x + w / 2 + 4, y + w - 10, 16), (x + w / 2 - 4, y + w - 10, 16)], 'bro')   # portes
    s.line((x + w / 2, y + w - 10, 4), (x + w / 2, y + w - 10, 16), 'broD')
    bx(s, x + 4, y + 4, 22, w - 8, w - 8, 3, 'marble')
    s.line((x + 4, y + w - 4, 24), (x + w - 4, y + w - 4, 24), 'red')
    cylinder(s, x + w / 2, y + w / 2, 25, 11, 3, 'marble', 'marbleS', 'marbleH')
    for zz in range(28, 36):                                       # coupole dorée
        r = 10 * math.sqrt(max(0, 1 - ((zz - 28) / 8) ** 2)); cylinder(s, x + w / 2, y + w / 2, zz, r, 1, 'gold', 'bro', 'goldH')
    sx, sy = pr(x + w / 2, y + w / 2, 37); sx, sy = round(sx), round(sy)
    d = s.d; G, GH, GS = s.c('gold'), s.c('goldH'), s.c('bro')
    d.rectangle([sx - 1, sy - 4, sx + 1, sy], fill=GS); d.polygon([(sx - 5, sy - 12), (sx + 5, sy - 12), (sx + 3, sy - 5), (sx - 3, sy - 5)], fill=G)   # coupe au sommet
    d.rectangle([sx - 3, sy - 12, sx - 2, sy - 7], fill=GH); s.px(sx - 6, sy - 11, 'gold'); s.px(sx + 6, sy - 11, 'bro')
    for k, cyy in enumerate((y + 12, y + 24)):                    # boucliers accrochés au mur latéral
        if s.ruine: break
        sx, sy = pr(x + w - 6, cyy, 13); s.d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=s.c(('bro', 'red')[k])); s.d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=s.c('goldH'))
    brasero(s, x - 2, y + w + 1); brasero(s, x + w + 1, y + w - 6)
    for X, c in ((x + 8, 'red'), (x + w - 14, 'blue')):           # bannières
        s.poly([(X, y + w - 3, 14), (X + 5, y + w - 3, 14), (X + 5, y + w - 3, 6), (X + 2.5, y + w - 3, 8), (X, y + w - 3, 6)], c)
        s.wpx(X + 2.5, y + w - 3, 12, 'gold')


def bbox_rel(draw, n):
    i0, j0 = PLOTS[n]
    a = C(); random.seed(40 + n); chantier(a, i0, j0); outline_im(a.im); ba = a.im.getbbox()
    b = C(); draw(b, i0, j0); outline_im(b.im); bb = b.im.getbbox(); im = b.im.crop(bb)
    return im, [bb[0] - ba[0], bb[1] - ba[1]]


dec = {}
for nom, fn, n in (('fontaine', fontaine, 0), ('animalerie', animalerie, 1), ('trophees', trophees, 2)):
    im, off = bbox_rel(fn, n); im.save(f'{OUT}/{nom}.png'); dec[nom] = {'plot': n, 'dx': off[0], 'dy': off[1], 'w': im.width, 'h': im.height}
json.dump(dec, open(f'{OUT}/decalages.json', 'w'))
print(dec)
big = Image = None
from PIL import Image
im = Image.open(f'{OUT}/trophees.png'); bg = Image.new('RGBA', im.size, (120, 170, 110, 255)); bg.alpha_composite(im); bg.resize((im.width * 4, im.height * 4), 0).save('/tmp/fontaine_bat.png')
