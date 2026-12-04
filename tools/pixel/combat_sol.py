"""Décor de combat d'Arcadie : lisière de forêt + clairière dallée (mêmes pierres que le chemin de l'île), vue de côté."""
import random, sys
from PIL import Image, ImageDraw
APP = sys.argv[1]; OUT = sys.argv[2]
R = random.Random(4); W, H = 195, 300
bg = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(bg)
for y in range(140):
    t = y / 140; d.line([(0, y), (W, y)], fill=(int(110 + 70 * t), int(180 + 40 * t), int(236 + 10 * t), 255))
for (x, y, r) in ((30, 30, 10), (44, 26, 13), (58, 31, 9), (140, 50, 11), (156, 46, 14), (171, 52, 9)):
    d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(255, 255, 255, 230))
d.rectangle([0, 120, W, H], fill=(112, 160, 70, 255))
def arbre(nom, x, y, assomb):
    im = Image.open(f'{APP}/assets/regions/{nom}.png').convert('RGBA'); a = im.split()[3]
    if assomb: im = Image.blend(im, Image.new('RGBA', im.size, (40, 80, 70, 255)), assomb); im.putalpha(a)
    bg.alpha_composite(im, (int(x - im.width / 2), int(y - im.height + 4)))
for i in range(14): arbre(R.choice(('v_pin_9', 'v_pin_10', 'v_cypres_10', 'v_olivier_9')), -6 + i * 15 + R.randint(-3, 3), 126 + R.randint(-3, 3), .45)
for i in range(9): arbre(R.choice(('v_pin_11', 'v_olivier_11', 'v_cypres_11', 'v_buisson_10')), -10 + i * 25 + R.randint(-4, 4), 142 + R.randint(-2, 3), .15)
d = ImageDraw.Draw(bg)
for y in range(146, 175):
    for x in range(W):
        if R.random() < .04: d.point((x, y), fill=(96, 144, 58, 255) if R.random() < .6 else (138, 184, 86, 255))
# dallage en perspective : rangées de pierres qui grandissent vers le bas (couleurs du chemin de l'île)
G = (112, 84, 54); PAL = [(164, 128, 86), (178, 142, 98), (150, 116, 76), (156, 122, 82)]; HI = (196, 164, 116); SH = (130, 98, 64)
d.rectangle([0, 166, W, H], fill=(118, 90, 60, 255)); y = 168; h = 3.4; row = 0
PAL = [(164, 128, 86), (178, 142, 98), (150, 116, 76), (156, 122, 82), (170, 140, 104), (146, 120, 90)]
while y < H:
    hh = max(3, int(round(h))); x = -R.random() * hh * 2
    while x < W:
        ww = hh * R.uniform(1.3, 2.3); x0, x1 = int(x) + 1, int(x + ww) - 1; j = R.randint(-1, 1) if hh > 5 else 0
        y0, y1 = y + 1 + j, y + hh - 1 + j; c = R.choice(PAL); rad = max(1, hh // 3)
        d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=c + (255,))
        d.line([(x0 + rad, y0), (x1 - rad, y0)], fill=HI + (255,)); d.line([(x0 + rad, y1), (x1 - rad, y1)], fill=SH + (255,))
        for _ in range(int(ww * hh / 14)):
            px, py = R.randint(x0, max(x0, x1)), R.randint(y0, max(y0, y1))
            if bg.getpixel((min(W - 1, px), min(H - 1, py)))[:3] == c: d.point((px, py), fill=(R.choice((SH, HI, c))) + (255,))
        if R.random() < .12: d.point((x1 + 1, y1), fill=(110, 150, 66, 255)); d.point((x1 + 1, y1 - 1), fill=(130, 170, 80, 255))
        x += ww + 1
    y += hh + 1; h *= 1.13; row += 1
# bordure : herbe qui déborde sur la première rangée
for x in range(0, W, 2):
    for k in range(R.randint(1, 4)): d.point((x + R.randint(0, 1), 167 + k - R.randint(0, 2)), fill=(96, 144, 58, 255) if k % 2 else (122, 170, 74, 255))
# ombres portées des deux combattants
sh = Image.new('RGBA', (W, H)); sd = ImageDraw.Draw(sh)
for (cx, cy, rx) in ((52, 233, 30), (144, 233, 34)): sd.ellipse([cx - rx, cy - 5, cx + rx, cy + 5], fill=(30, 20, 12, 90))
bg.alpha_composite(sh); bg.save(f'{OUT}/combat_arcadie.png'); bg.resize((W * 2, H * 2), Image.NEAREST).save('/tmp/combat_bg2.png'); print('ok')
