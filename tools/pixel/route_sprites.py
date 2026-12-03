"""Sprites du décor de la route (vue de face, pixel art 1x) → sprites.png + sprites.json"""
import sys, json, math, random
from PIL import Image, ImageDraw
sys.argv = [sys.argv[0], '/tmp/iso_tmp']
import iso4 as I
from iso4 import P, spr, VEG, outline_im

OUT = 'out'
import os; os.makedirs(OUT, exist_ok=True)

def canvas(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
c = lambda k: P[k] + (255,) if isinstance(k, str) and k in P else (tuple(int(k[i:i + 2], 16) for i in (1, 3, 5)) + (255,))

def maison():
    im, d = canvas(22, 20)
    d.rectangle([2, 9, 19, 19], fill=c('#f4e6cc')); d.rectangle([14, 9, 19, 19], fill=c('#dcc8a6'))
    d.polygon([(0, 10), (11, 1), (21, 10)], fill=c('#d8553a')); d.polygon([(11, 1), (21, 10), (11, 10)], fill=c('#a83c28'))
    d.rectangle([8, 13, 11, 19], fill=c('#7a4a2a')); d.rectangle([14, 12, 16, 14], fill=c('#7ab8e8'))
    outline_im(im); return im
def colonne():
    im, d = canvas(10, 34)
    d.rectangle([1, 30, 8, 33], fill=c('marbleS')); d.rectangle([2, 4, 7, 30], fill=c('marble')); d.rectangle([6, 4, 7, 30], fill=c('marbleS')); d.line([(4, 5), (4, 29)], fill=c('marbleS'))
    d.rectangle([0, 1, 9, 4], fill=c('marbleH')); outline_im(im); return im
def colonne_brisee():
    im, d = canvas(10, 22)
    d.rectangle([1, 18, 8, 21], fill=c('marbleS')); d.polygon([(2, 18), (2, 6), (5, 3), (7, 7), (7, 18)], fill=c('marble')); d.rectangle([6, 7, 7, 18], fill=c('marbleS'))
    outline_im(im); return im
def palmier():
    im, d = canvas(26, 34)
    d.line([(13, 33), (12, 22), (14, 12)], fill=c('#8a5a2a'), width=3)
    for a in (-160, -120, -70, -20, 20):
        x2, y2 = 13 + 12 * math.cos(math.radians(a)), 12 + 7 * math.sin(math.radians(a)) + 4
        d.line([(13, 11), (x2, y2)], fill=c('#2f8a3e'), width=3); d.line([(13, 11), (x2, y2 - 1)], fill=c('#5ac05a'))
    outline_im(im); return im
def cristal():
    im, d = canvas(16, 20)
    d.polygon([(2, 19), (5, 6), (8, 19)], fill=c('#9d4edd')); d.polygon([(5, 6), (8, 19), (6, 19)], fill=c('#7a2cb0'))
    d.polygon([(7, 19), (10, 2), (14, 19)], fill=c('#c77dff')); d.polygon([(10, 2), (14, 19), (11, 19)], fill=c('#9d4edd')); d.point((9, 6), fill=c('#ffffff'))
    outline_im(im); return im
def stalagmite():
    im, d = canvas(14, 26)
    d.polygon([(1, 25), (7, 1), (13, 25)], fill=c('#43305f')); d.polygon([(7, 1), (13, 25), (8, 25)], fill=c('#26163c')); d.line([(5, 12), (6, 7)], fill=c('#5e4880'))
    outline_im(im); return im
def roche_lave():
    im, d = canvas(22, 16)
    d.polygon([(1, 15), (3, 6), (9, 2), (16, 4), (21, 15)], fill=c('#3e1d1e')); d.polygon([(9, 2), (16, 4), (21, 15), (12, 15)], fill=c('#2a1416'))
    d.line([(6, 14), (8, 9), (12, 8)], fill=c('#ff5a1f')); d.line([(14, 14), (15, 10)], fill=c('#ffb02e'))
    outline_im(im); return im
def brasero():
    im, d = canvas(12, 26)
    d.rectangle([5, 10, 7, 25], fill=c('#2a1840')); d.ellipse([1, 6, 11, 12], fill=c('#2a1840'))
    d.polygon([(2, 8), (6, 0), (10, 8)], fill=c('#ff5a1f')); d.polygon([(4, 8), (6, 3), (8, 8)], fill=c('#ffe14d'))
    outline_im(im); return im
def nuage():
    im, d = canvas(40, 16)
    d.ellipse([0, 5, 22, 15], fill=c('#ffffff')); d.ellipse([12, 1, 32, 14], fill=c('#ffffff')); d.ellipse([24, 6, 39, 15], fill=c('#ffffff'))
    d.line([(4, 14), (35, 14)], fill=c('#d6ecff')); return im
def statue():
    im, d = canvas(14, 30)
    d.rectangle([1, 22, 12, 29], fill=c('marbleS')); d.rectangle([2, 20, 11, 23], fill=c('marble'))
    d.rectangle([4, 7, 9, 20], fill=c('marble')); d.rectangle([8, 7, 9, 20], fill=c('marbleS')); d.ellipse([4, 2, 9, 8], fill=c('marble')); d.rectangle([4, 1, 9, 3], fill=c('gold'))
    d.line([(11, 2), (11, 20)], fill=c('marbleS')); outline_im(im); return im
def temple_loin():
    im, d = canvas(40, 26)
    d.rectangle([1, 22, 38, 25], fill=c('marbleS'))
    for x in range(4, 36, 6): d.rectangle([x, 10, x + 3, 22], fill=c('marble')); d.line([(x + 3, 10), (x + 3, 22)], fill=c('marbleS'))
    d.rectangle([2, 7, 37, 10], fill=c('marble')); d.polygon([(1, 7), (20, 0), (38, 7)], fill=c('#d8553a'))
    outline_im(im); return im

SPR = {}
for k in ('olivier', 'cypres', 'pin', 'buisson', 'rocher'):
    im, _ = spr(lambda s, k=k: VEG[k](s, 1.0)); SPR[k] = im
for k, f in (('maison', maison), ('colonne', colonne), ('colonne_brisee', colonne_brisee), ('palmier', palmier), ('cristal', cristal), ('stalagmite', stalagmite),
             ('roche_lave', roche_lave), ('brasero', brasero), ('nuage', nuage), ('statue', statue), ('temple', temple_loin)):
    SPR[k] = f()
# planche
x = 0; Hh = max(i.height for i in SPR.values()); sheet = Image.new('RGBA', (sum(i.width + 2 for i in SPR.values()), Hh)); meta = {}
for k, im in SPR.items():
    sheet.alpha_composite(im, (x, Hh - im.height)); meta[k] = [x, Hh - im.height, im.width, im.height]; x += im.width + 2
sheet.save(f'{OUT}/sprites.png'); json.dump(meta, open(f'{OUT}/sprites.json', 'w'))
sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save('/tmp/sheet.png'); print(meta)
