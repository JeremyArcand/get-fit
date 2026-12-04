"""Accessoires du décor de combat (pixel art ×1, affiché ×2), tirés au hasard à chaque combat."""
import json, sys, math, random
from PIL import Image, ImageDraw
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
O = (27, 20, 16)
def c(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
def contour(im):
    p = im.load(); W, H = im.size
    add = [(x, y) for y in range(H) for x in range(W) if p[x, y][3] == 0 and any(0 <= x + a < W and 0 <= y + b < H and p[x + a, y + b][3] > 200 and p[x + a, y + b][:3] != O for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for q in add: p[q] = O + (255,)
    return im
def toile(w, h): im = Image.new('RGBA', (w, h)); return im, ImageDraw.Draw(im)
def rocher(seed, w=18, h=12):
    R = random.Random(seed); im, d = toile(w + 2, h + 2)
    pts = [(1, h), (2, h * .5), (w * .25, 2 + R.random() * 2), (w * .6, 1), (w - 2, h * .35), (w, h)]
    d.polygon(pts, fill=c('#8a8478')); d.polygon([(2, h * .5), (w * .25, 3), (w * .6, 1), (w * .55, h * .45), (w * .2, h * .6)], fill=c('#b0aa9c'))
    d.polygon([(w * .6, 1), (w - 2, h * .35), (w, h), (w * .6, h)], fill=c('#6a645a')); d.line([(w * .4, h * .55), (w * .5, h * .8)], fill=c('#5a544c'))
    for _ in range(4): d.point((R.randint(3, w - 3), R.randint(int(h * .3), h - 1)), fill=c('#78a048'))
    return contour(im)
def torche(f):
    im, d = toile(10, 30)
    d.rectangle([4, 10, 5, 29], fill=c('#7a5232')); d.rectangle([5, 10, 5, 29], fill=c('#5a3a22')); d.rectangle([2, 8, 7, 11], fill=c('#4a4a52')); d.rectangle([3, 8, 6, 8], fill=c('#8a8a92'))
    fl = [((5, 0), (8, 7), (5, 8), (2, 7)), ((4, 1), (8, 6), (5, 8), (2, 6)), ((6, 0), (8, 6), (5, 8), (1, 7))][f]
    d.polygon(fl, fill=c('#ff8a2a')); d.polygon([(fl[0][0], fl[0][1] + 3), (6, 7), (4, 7)], fill=c('#ffe066'))
    return contour(im)
def os_crane():
    im, d = toile(22, 10)
    d.ellipse([1, 1, 9, 8], fill=c('#efe6cc')); d.rectangle([3, 6, 7, 9], fill=c('#efe6cc')); d.point((3, 4), fill=O); d.point((4, 4), fill=O); d.point((6, 4), fill=O); d.point((7, 4), fill=O)
    d.line([(4, 8), (4, 9)], fill=c('#b8ad90')); d.line([(6, 8), (6, 9)], fill=c('#b8ad90'))
    d.line([(11, 8), (20, 4)], fill=c('#efe6cc'), width=2); d.ellipse([9, 6, 12, 9], fill=c('#efe6cc')); d.ellipse([18, 2, 21, 5], fill=c('#efe6cc'))
    d.line([(12, 3), (19, 8)], fill=c('#ddd2b4'), width=2); d.ellipse([10, 1, 13, 4], fill=c('#ddd2b4')); d.ellipse([18, 7, 21, 9], fill=c('#ddd2b4'))
    return contour(im)
def champignons():
    im, d = toile(16, 12)
    for (x, y, r, col) in ((4, 5, 4, '#d8402e'), (11, 7, 3, '#e0b040'), (8, 9, 2, '#d8402e')):
        d.rectangle([x - 1, y, x, y + 4], fill=c('#f2e8d0')); d.pieslice([x - r, y - r, x + r, y + r], 180, 360, fill=c(col))
        if col == '#d8402e': d.point((x - 1, y - 2), fill=c('#ffffff')); d.point((x + 1, y - 1), fill=c('#ffffff'))
    return contour(im)
def fleurs(seed):
    R = random.Random(seed); im, d = toile(16, 12); col = R.choice(('#ff6a6a', '#ffffff', '#ffd84a', '#8ab4ff', '#d08aff'))
    for _ in range(5):
        x, y = R.randint(2, 13), R.randint(4, 9); d.line([(x, y), (x, 11)], fill=c('#4e8a34')); d.point((x - 1, y), fill=c(col)); d.point((x + 1, y), fill=c(col)); d.point((x, y - 1), fill=c(col)); d.point((x, y), fill=c('#ffe066'))
    return im
def souche():
    im, d = toile(18, 14)
    d.rectangle([3, 5, 14, 13], fill=c('#7a5232')); d.rectangle([11, 5, 14, 13], fill=c('#5a3a22')); d.ellipse([3, 2, 14, 8], fill=c('#c89a62')); d.ellipse([6, 4, 11, 6], outline=c('#a07440'))
    d.polygon([(1, 13), (4, 10), (5, 13)], fill=c('#7a5232')); d.polygon([(13, 13), (14, 10), (17, 13)], fill=c('#5a3a22')); d.point((5, 6), fill=c('#78a048')); d.point((6, 6), fill=c('#78a048'))
    return contour(im)
def colonne():
    im, d = toile(14, 30)
    d.rectangle([1, 26, 12, 29], fill=c('#d8d0c0')); d.rectangle([3, 8, 10, 26], fill=c('#ece6da')); d.rectangle([8, 8, 10, 26], fill=c('#c4bcac'))
    for x in (5, 7): d.line([(x, 9), (x, 25)], fill=c('#d0c8b8'))
    d.polygon([(3, 8), (5, 5), (7, 7), (9, 4), (10, 8)], fill=c('#ece6da')); d.point((4, 16), fill=c('#78a048')); d.point((4, 17), fill=c('#5a8a3a')); d.point((9, 20), fill=c('#78a048'))
    return contour(im)
def amphore():
    im, d = toile(20, 12)
    d.ellipse([1, 3, 12, 11], fill=c('#c4703c')); d.ellipse([3, 4, 9, 8], fill=c('#e0905a')); d.rectangle([11, 5, 14, 8], fill=c('#c4703c')); d.line([(2, 6), (10, 6)], fill=c('#1b1410'))
    d.polygon([(15, 9), (18, 7), (19, 11), (15, 11)], fill=c('#a85a2e')); d.polygon([(6, 11), (8, 9), (10, 11)], fill=c('#a85a2e'))
    return contour(im)
def banniere(f):
    im, d = toile(16, 32)
    d.rectangle([2, 2, 3, 31], fill=c('#7a5232')); d.rectangle([1, 1, 4, 2], fill=c('#e0b040'))
    dx = (0, 1, 0)[f]; d.polygon([(4, 4), (14 + dx, 5), (14 + dx, 18), (9 + dx, 15), (4, 18)], fill=c('#c0392b')); d.polygon([(4, 4), (14 + dx, 5), (14 + dx, 7), (4, 6)], fill=c('#e05a48'))
    d.ellipse([7 + dx, 8, 11 + dx, 12], fill=c('#e0b040'))
    return contour(im)
def feu(f):
    im, d = toile(18, 16)
    for (a, b) in (((2, 14), (15, 11)), ((3, 11), (15, 14))): d.line([a, b], fill=c('#6a4428'), width=2)
    for x in (1, 5, 12, 16): d.ellipse([x - 1, 12, x + 2, 15], fill=c('#8a8478'))
    fl = [(9, 1), (13, 10), (9, 12), (5, 10)] if f == 0 else [(8, 2), (13, 9), (9, 12), (5, 9)] if f == 1 else [(10, 1), (13, 10), (9, 12), (4, 10)]
    d.polygon(fl, fill=c('#ff8a2a')); d.polygon([(9, 5 + f % 2), (11, 10), (7, 10)], fill=c('#ffe066'))
    return contour(im)
def nuage(seed):
    R = random.Random(seed); im, d = toile(44, 16)
    for (x, y, r) in ((10, 10, 6), (18, 7, 8), (28, 8, 7), (35, 11, 5)): d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=(255, 255, 255, 235))
    d.rectangle([4, 11, 40, 13], fill=(232, 240, 250, 235)); return im
def herbes():
    im, d = toile(14, 10)
    for x in range(1, 13, 2):
        h = 4 + (x * 7) % 5; d.line([(x, 9), (x + (1 if x % 4 else -1), 9 - h)], fill=c('#5a9a3a') if x % 3 else c('#8ac454'))
    return im
P = {'rocher_a': [rocher(1)], 'rocher_b': [rocher(7, 12, 9)], 'rocher_c': [rocher(3, 24, 14)], 'torche': [torche(k) for k in range(3)], 'os': [os_crane()],
     'champignons': [champignons()], 'fleurs_a': [fleurs(2)], 'fleurs_b': [fleurs(5)], 'souche': [souche()], 'colonne': [colonne()], 'amphore': [amphore()],
     'banniere': [banniere(k) for k in range(3)], 'feu': [feu(k) for k in range(3)], 'nuage_a': [nuage(1)], 'nuage_b': [nuage(4)], 'herbes': [herbes()]}
meta = {}; x = 0; Hm = max(f.height for v in P.values() for f in v); Wt = sum(v[0].width * len(v) + 1 for v in P.values())
sheet = Image.new('RGBA', (Wt, Hm))
for k, frs in P.items():
    w, h = frs[0].size; meta[k] = {'x': x, 'w': w, 'h': h, 'n': len(frs)}
    for i, f in enumerate(frs): sheet.alpha_composite(f, (x + i * w, 0))
    x += w * len(frs) + 1
sheet.save(f'{OUT}/deco_combat.png'); json.dump(meta, open(f'{OUT}/deco_combat.json', 'w'), separators=(',', ':'))
pv = Image.new('RGBA', (sheet.width + 8, sheet.height + 8), (112, 160, 70, 255)); pv.alpha_composite(sheet, (4, 4)); pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save('/tmp/deco_prev.png'); print(sheet.size)
