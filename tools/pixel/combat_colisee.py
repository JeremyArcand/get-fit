"""Décor de combat de l'arène du Colisée : gradins en arcades, foule, bannières, sable."""
import sys, json, math, random
import combat_decors as K
from combat_decors import c, couche, contour, ombre_portee, halo, bruit, fissure, ambiance, W, H
from PIL import Image, ImageDraw
OUT = sys.argv[1]
PIE = (c('#f0dcb4'), c('#dcc298'), c('#c4a678'), c('#a4865c'), c('#7a6040'))
def decor(seed):
    R = random.Random(seed); bg = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(bg); fl = []
    for y in range(120):
        t = y / 120; d.line([(0, y), (W, y)], fill=(int(110 + 100 * t), int(170 + 56 * t), int(230 + 16 * t), 255))
    for (x, y, r) in ((30, 22, 10), (46, 18, 12), (150, 30, 12), (166, 26, 10)):
        d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(255, 255, 255, 235)); d.ellipse([x - r + 2, y, x + r - 2, y + r * .55], fill=(226, 234, 246, 235))
    L, d = couche()
    # mur courbe du Colisée : 3 étages d'arcades
    for e, (y0, h, ha) in enumerate(((40, 30, 20), (70, 32, 22), (102, 40, 28))):
        d.rectangle([0, y0, W, y0 + h], fill=PIE[1]); d.line([(0, y0), (W, y0)], fill=PIE[0]); d.line([(0, y0 + 1), (W, y0 + 1)], fill=PIE[0])
        d.rectangle([0, y0 + h - 3, W, y0 + h], fill=PIE[2]); d.line([(0, y0 + h), (W, y0 + h)], fill=PIE[3])
        pas = 22 if e < 2 else 26; off = (e % 2) * 11
        for x in range(-off, W + 10, pas):
            ax0, ax1, top = x + 5, x + pas - 5, y0 + h - ha
            d.rectangle([ax0, top + 5, ax1, y0 + h - 3], fill=c('#3a2a1c')); d.pieslice([ax0, top, ax1, top + 10], 180, 360, fill=c('#3a2a1c'))
            d.arc([ax0 - 1, top - 1, ax1 + 1, top + 11], 180, 360, fill=PIE[0])
            for k in range(R.randint(2, 4)):                                    # foule
                px, py = R.randint(ax0 + 1, ax1 - 2), R.randint(top + 6, y0 + h - 6)
                d.rectangle([px, py, px + 1, py + 2], fill=R.choice((c('#c0392b'), c('#e0b040'), c('#f2e8d0'), c('#3e6aa8'), c('#8a5a3a'))))
                d.point((px, py - 1), fill=c('#d8a878'))
            d.rectangle([x + pas - 5, y0 + 2, x + pas + 4, y0 + h - 3], fill=PIE[1]); d.line([(x + pas - 5, y0 + 2), (x + pas - 5, y0 + h - 3)], fill=PIE[0]); d.line([(x + pas + 4, y0 + 2), (x + pas + 4, y0 + h - 3)], fill=PIE[2])
        bruit(d, R, (0, y0 + 2, W - 1, y0 + h - 2), [PIE[2], PIE[3]], 60)
        for _ in range(4): fissure(d, R, R.randint(0, W), y0 + 3, R.randint(3, 8), PIE[3])
    # bannières
    for x in (34, 98, 162):
        d.rectangle([x - 6, 42, x + 6, 66], fill=c('#a8281c')); d.rectangle([x + 3, 42, x + 6, 66], fill=c('#7a1a12'))
        d.polygon([(x - 6, 66), (x, 62), (x + 6, 66), (x + 6, 70), (x, 66), (x - 6, 70)], fill=c('#a8281c')); d.ellipse([x - 3, 48, x + 3, 54], fill=c('#e0b040')); d.line([(x - 7, 42), (x + 7, 42)], fill=c('#e0b040'))
    # muret de l'arène + braseros
    d.rectangle([0, 142, W, 160], fill=PIE[2]); d.line([(0, 142), (W, 142)], fill=PIE[0]); d.line([(0, 160), (W, 160)], fill=PIE[4])
    for x in range(0, W, 14): d.line([(x, 143), (x, 159)], fill=PIE[3])
    bruit(d, R, (0, 144, W - 1, 158), [PIE[1], PIE[3]], 50)
    for x in (22, 173):
        d.rectangle([x - 2, 128, x + 2, 142], fill=c('#5a4a3c')); d.polygon([(x - 7, 124), (x + 7, 124), (x + 4, 130), (x - 4, 130)], fill=c('#7a6a5a')); fl.append((x * 2, 122 * 2))
    contour(L, c('#4a3624')); bg.alpha_composite(L)
    for (fx, fy) in fl: halo(bg, fx // 2, fy // 2 + 2, 18, (255, 150, 60), 120)
    # sable de l'arène
    d = ImageDraw.Draw(bg); d.rectangle([0, 160, W, H], fill=c('#d8b884'))
    for y in range(160, H):
        for x in range(W):
            r = R.random()
            if r < .05: d.point((x, y), fill=c('#c4a26c'))
            elif r < .08: d.point((x, y), fill=c('#e8cc9c'))
    for _ in range(40):                                                         # traces, cailloux
        x, y = R.randint(0, W), R.randint(170, H - 4); d.line([(x, y), (x + R.randint(3, 9), y)], fill=c('#c09c68'))
    for _ in range(12): x, y = R.randint(0, W), R.randint(172, H - 4); d.point((x, y), fill=c('#9a8a7a'))
    om = Image.new('RGBA', (W, H)); od = ImageDraw.Draw(om)
    for y in range(160, 176): od.line([(0, y), (W, y)], fill=(60, 40, 20, int(90 * (1 - (y - 160) / 16))))
    for (cx, cy, rx) in ((52, 233, 30), (144, 233, 34)): od.ellipse([cx - rx, cy - 5, cx + rx, cy + 5], fill=(70, 46, 20, 90))
    bg.alpha_composite(om)
    for (fx, fy) in fl: halo(bg, fx // 2, 178, 22, (255, 150, 60), 50)
    ambiance(bg, (255, 210, 150), 18)
    return bg, fl
bg, fl = decor(3); bg.save(f'{OUT}/combat_colisee.png'); json.dump({'arene': {'flammes': fl}}, open(f'{OUT}/combat_colisee.json', 'w'))
bg.resize((W * 2, H * 2), Image.NEAREST).save('/tmp/colisee.png'); print('ok')
