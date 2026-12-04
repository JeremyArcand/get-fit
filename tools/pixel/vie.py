"""Petite faune et vent de l'île : vie.png (planche) + vent.png
   rangée 0 : goéland en vol, 4 images de 13×9 · rangée 1 : pigeon au sol, 3 images (repos, picore, tête levée) 9×8
   rangée 2-4 : papillons (rouge, jaune, bleu), 2 images 7×5 · vent.png : 2 tourbillons 48×14"""
import math, sys
from PIL import Image, ImageDraw
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
O = (34, 26, 22, 255); W = (250, 248, 240, 255); G = (176, 184, 192, 255); GD = (120, 128, 140, 255); Y = (246, 190, 60, 255)
def contour(im):
    a = im.load(); w, h = im.size; add = []
    for y in range(h):
        for x in range(w):
            if a[x, y][3] == 0 and any(0 <= x + dx < w and 0 <= y + dy < h and a[x + dx, y + dy][3] > 200 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): add.append((x, y))
    for p in add: a[p] = O
def goeland(f):
    im = Image.new('RGBA', (13, 9)); p = im.load(); cx, cy = 6, 5
    ang = (38, 12, -22, 12)[f]
    for side in (-1, 1):
        for t in range(1, 6):
            x = cx + side * t; y = cy - round(math.tan(math.radians(ang)) * t * .9) - (1 if f == 0 and t > 3 else 0)
            if 0 <= x < 13 and 0 <= y < 9: p[x, y] = G if t >= 4 else W
    for (x, y, c) in ((5, 5, W), (6, 5, W), (7, 5, W), (6, 6, G), (8, 4, W), (9, 4, Y)): p[x, y] = c
    contour(im); return im
def pigeon(f):
    im = Image.new('RGBA', (9, 8)); d = ImageDraw.Draw(im)
    B, BS, N = (150, 156, 172, 255), (110, 116, 134, 255), (90, 150, 140, 255)
    d.ellipse([1, 3, 6, 6], fill=B); d.line([(1, 5), (0, 4)], fill=BS); d.line([(3, 5), (5, 5)], fill=BS)
    hx, hy = ((6, 2), (7, 4), (6, 1))[f]
    d.rectangle([hx - 1, hy, hx, hy + 1], fill=N if f != 1 else B); im.putpixel((hx, hy), B); im.putpixel((hx + 1, hy + 1), Y if f == 1 else (200, 120, 80, 255))
    im.putpixel((3, 7), (220, 110, 90, 255)); im.putpixel((5, 7), (220, 110, 90, 255))
    contour(im); return im
def papillon(c, f):
    im = Image.new('RGBA', (7, 5)); p = im.load(); cH = tuple(min(255, v + 60) for v in c[:3]) + (255,)
    if f == 0:
        for (x, y) in ((1, 0), (2, 0), (1, 1), (2, 1), (4, 0), (5, 0), (4, 1), (5, 1), (2, 2), (4, 2)): p[x, y] = c
        p[1, 0] = cH; p[5, 0] = cH
    else:
        for (x, y) in ((2, 1), (2, 2), (4, 1), (4, 2)): p[x, y] = c
    for y in (1, 2, 3): p[3, y] = O
    return im
pl = Image.new('RGBA', (13 * 4, 9 + 8 + 5 * 3))
for f in range(4): pl.alpha_composite(goeland(f), (f * 13, 0))
for f in range(3): pl.alpha_composite(pigeon(f), (f * 9, 9))
for k, c in enumerate(((236, 96, 96, 255), (252, 216, 92, 255), (110, 168, 230, 255))):
    for f in range(2): pl.alpha_composite(papillon(c, f), (f * 7, 17 + k * 5))
pl.save(f'{OUT}/vie.png')
v = Image.new('RGBA', (48, 28)); d = ImageDraw.Draw(v)
for k in range(2):
    pts = [(x, 7 + k * 14 + round(math.sin(x / (6 + k * 2)) * 2)) for x in range(0, 34)]
    for (x, y) in pts: v.putpixel((x, y), (255, 255, 255, 120 + min(100, x * 4)))
    cx, cy, r = 39, 5 + k * 14, 4.5                                      # boucle du tourbillon
    for t in range(0, 300, 12):
        a = math.radians(t + 100); x, y = round(cx + r * math.cos(a) * (1 - t / 600)), round(cy + r * math.sin(a) * (1 - t / 600))
        if 0 <= x < 48: v.putpixel((x, y), (255, 255, 255, 220))
v.save(f'{OUT}/vent.png')
big = Image.new('RGBA', (pl.width * 8, pl.height * 8), (118, 168, 72, 255)); big.alpha_composite(pl.resize((pl.width * 8, pl.height * 8), 0)); big.save('/tmp/vie_prev.png')
