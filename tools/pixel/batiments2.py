"""Nouveaux bâtiments construits sur les terrains à bâtir de l'île (même style que iso.py).
   python3 batiments2.py <sortie>  →  <nom>.png + positions relatives au chantier (decalages.json)
   Dans l'app, position = position du terrain (PLOTS) + décalage."""
import sys, json, math, random
sys.argv = sys.argv[:1] + ['/tmp/_iso_inutile']
import iso
from iso import C, T, bx, col, cylinder, ell_ring, pr, outline_im, chantier, PLOTS, P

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


def bbox_rel(draw, n):
    i0, j0 = PLOTS[n]
    a = C(); random.seed(40 + n); chantier(a, i0, j0); outline_im(a.im); ba = a.im.getbbox()
    b = C(); draw(b, i0, j0); outline_im(b.im); bb = b.im.getbbox(); im = b.im.crop(bb)
    return im, [bb[0] - ba[0], bb[1] - ba[1]]


dec = {}
for nom, fn, n in (('fontaine', fontaine, 0),):
    im, off = bbox_rel(fn, n); im.save(f'{OUT}/{nom}.png'); dec[nom] = {'plot': n, 'dx': off[0], 'dy': off[1], 'w': im.width, 'h': im.height}
json.dump(dec, open(f'{OUT}/decalages.json', 'w'))
print(dec)
big = Image = None
from PIL import Image
im = Image.open(f'{OUT}/fontaine.png'); bg = Image.new('RGBA', im.size, (120, 170, 110, 255)); bg.alpha_composite(im); bg.resize((im.width * 4, im.height * 4), 0).save('/tmp/fontaine_bat.png')
