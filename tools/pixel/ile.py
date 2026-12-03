"""Île flottante du village + bâtiments séparés (cliquables). `python3 ile.py` → out/ile/"""
import os, random, math
os.makedirs('out/ile', exist_ok=True)
from sprites import S, P, hero, forge, shade_round
import scenes
from scenes import temple, stade, agora, olive
P.update({'rock': (150, 120, 100), 'rockS': (112, 86, 72), 'rockD': (80, 60, 52), 'rockH': (186, 156, 128),
 'dirt': (150, 104, 66), 'dirtS': (112, 74, 44), 'grassH': (150, 178, 92), 'grass2': (128, 160, 80),
 'water': (98, 168, 214), 'waterH': (196, 232, 250), 'waterS': (70, 132, 186), 'sand': (230, 206, 156), 'sandS': (204, 176, 124),
 'root': (96, 70, 44), 'crys': (120, 210, 230), 'crysH': (220, 250, 255), 'flowR': (230, 90, 90), 'flowY': (250, 214, 90), 'flowW': (250, 246, 236)})

W, H = 340, 300
CX, CY, RX, RY = 170, 112, 160, 90

def edge(t):  # bord irrégulier de la surface
    return 1 + .045 * math.sin(t * 5 + 1) + .03 * math.sin(t * 11 + 2) + .02 * math.sin(t * 17)

def surface_pts(dy=0, k=1.0):
    return [(CX + RX * k * edge(a) * math.cos(a), CY + dy + RY * k * edge(a) * math.sin(a)) for a in [i * 2 * math.pi / 160 for i in range(160)]]

def island():
    s = S(W, H); random.seed(7)
    # dessous rocheux : cône irrégulier
    pts = []
    for i in range(0, 41):
        t = i / 40; x = CX - RX * .96 + t * RX * 1.92
        pts.append((x, CY + RY * .55 * math.sqrt(max(0, 1 - ((x - CX) / (RX * .98)) ** 2))))
    bottom = []
    for i in range(40, -1, -1):
        t = i / 40; x = CX - RX * .96 + t * RX * 1.92; u = abs(x - CX) / (RX * .96)
        depth = 186 * (1 - u ** 1.6) + 10 * math.sin(i * 1.7) + 6 * math.sin(i * 3.1)
        bottom.append((x, CY + 40 + depth * .62 + 20 * (1 - u)))
    s.poly(pts + bottom, 'rockS')
    # strates
    for k, col in ((.25, 'rock'), (.55, 'rockD')):
        band = [(x, y - (y - (CY + 40)) * k) for x, y in bottom]
        s.poly(pts + band, col if k < .5 else 'rockS')
    s.poly(pts + [(x, y - (y - (CY + 40)) * .7) for x, y in bottom], 'rock')
    for _ in range(260):
        x = random.randrange(20, W - 20); y = random.randrange(CY + 40, H - 4)
        if s.im.getpixel((x, y))[3]: s.px(x, y, random.choice(('rockD', 'rockH', 'rockS')))
    # racines qui pendent + cristaux
    for x in range(40, 300, 17):
        y0 = CY + 50 + random.randrange(0, 20); L = random.randrange(8, 26)
        for k in range(L): s.px(x + int(2 * math.sin(k / 3)), y0 + k, 'root')
    for (x, y) in ((120, 228), (196, 246), (150, 262), (232, 214)):
        s.poly([(x, y), (x + 3, y - 8), (x + 6, y)], 'crys'); s.px(x + 3, y - 6, 'crysH'); s.poly([(x + 4, y), (x + 7, y + 6), (x + 9, y)], 'crys')
    # bord de terre sous l'herbe
    s.poly(surface_pts(10), 'dirtS'); s.poly(surface_pts(6), 'dirt')
    for _ in range(120):
        a = random.uniform(0.15, math.pi - .15); x = CX + RX * edge(a) * math.cos(a); y = CY + RY * edge(a) * math.sin(a) + random.randrange(1, 9)
        s.px(int(x), int(y), 'dirtS')
    # herbe
    s.poly(surface_pts(), 'grassS'); s.poly(surface_pts(-2, .985), 'grass')
    s.poly(surface_pts(-4, .93), 'grass2') if False else None
    for _ in range(500):
        a = random.uniform(0, 2 * math.pi); r = math.sqrt(random.random()) * .95
        x = CX + RX * r * math.cos(a); y = CY + RY * r * math.sin(a)
        s.px(int(x), int(y), random.choice(('grassS', 'grassH', 'grass2')))
    # place centrale + chemins
    for (x, y) in ((170, 80), (80, 100), (268, 98), (56, 168), (284, 158), (146, 186)):
        s.line([(CX, CY + 8), (x, y)], 'sandS', 9)
    for (x, y) in ((170, 80), (80, 100), (268, 98), (56, 168), (284, 158), (146, 186)):
        s.line([(CX, CY + 8), (x, y)], 'sand', 7)
    s.ell(CX - 32, CY - 7, CX + 32, CY + 23, 'sandS'); s.ell(CX - 30, CY - 6, CX + 30, CY + 21, 'sand'); s.d.ellipse([CX - 18, CY, CX + 18, CY + 16], outline=s.c('sandS'))
    for _ in range(160):
        x, y = random.randrange(W), random.randrange(H)
        if s.im.getpixel((x, y))[:3] == P['sand']: s.px(x, y, 'sandS')
    # étang + ruisseau + cascade
    s.ell(212, 166, 250, 186, 'waterS'); s.ell(214, 167, 248, 184, 'water'); s.line([(220, 172), (230, 172)], 'waterH'); s.line([(236, 178), (242, 178)], 'waterH')
    s.line([(236, 184), (246, 196), (250, 204)], 'waterS', 6); s.line([(236, 184), (246, 196), (250, 204)], 'water', 4)
    for y in range(200, H):
        a = max(0, 1 - (y - 200) / 100)
        for x in range(246, 256):
            k = 'waterH' if (x + y // 3) % 5 == 0 else 'water'
            c = P[k]; s.im.putpixel((x, y), c + (int(255 * a),))
    # arbres, fleurs, rochers
    for (x, y) in ((10, 96), (300, 74), (318, 120), (96, 150), (196, 52), (114, 40), (272, 168), (22, 150), (300, 150), (60, 70), (240, 70), (36, 112), (90, 32), (262, 36), (320, 136), (130, 192), (204, 196), (8, 128)):
        olive(s, x, y)
    for _ in range(70):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(.6, .92)
        x = int(CX + RX * r * math.cos(a)); y = int(CY + RY * r * math.sin(a))
        if s.im.getpixel((x, y))[:3] in (P['grass'], P['grassS'], P['grassH'], P['grass2']): s.px(x, y, random.choice(('flowR', 'flowY', 'flowW')))
    for (x, y) in ((40, 132), (318, 96), (200, 200)):
        shade_round(s, x, y, 3, 'stone', 'stoneS', 'stoneH')
    # petits rochers flottants
    for (x, y, r) in ((14, 230, 6), (322, 214, 5), (300, 262, 4)):
        s.poly([(x - r, y), (x + r, y), (x + 2, y + r * 2), (x - 1, y + r * 2 + 2)], 'rockS'); s.ell(x - r, y - 3, x + r, y + 2, 'grass'); s.ell(x - r + 1, y - 3, x + r - 1, y, 'grassH')
    return s

def colisee():
    s = S(86, 60)
    s.ell(2, 30, 83, 58, 'stoneS'); s.rect(2, 18, 83, 44, 'stone'); s.ell(2, 4, 83, 32, 'stone')
    s.ell(9, 8, 76, 28, 'stoneS'); s.ell(11, 13, 74, 29, 'sand'); s.ell(22, 17, 62, 26, 'sandS'); s.ell(24, 18, 60, 25, 'sand')
    for x in range(12, 74, 6): s.line([(x, 10 + abs(x - 43) // 10), (x, 13 + abs(x - 43) // 10)], 'stone')
    for tier, y0 in enumerate((31, 42)):
        for x in range(6, 80, 8):
            dy = int(6 * (1 - ((x + 2 - 43) / 42) ** 2)); y = y0 + dy - (2 if tier == 0 else 0)
            if y + 7 > 56: continue
            s.rect(x, y + 2, x + 4, y + 8, 'dark'); s.rect(x + 1, y + 1, x + 3, y + 1, 'dark'); s.px(x + 1, y + 7, 'fireS') if tier == 1 and x % 16 == 6 else None
    s.ell(2, 4, 83, 10, 'stoneH') if False else s.line([(10, 8), (30, 5), (56, 5), (76, 8)], 'stoneH')
    s.poly([(66, 2), (86, 2), (86, 24), (80, 20), (76, 14), (70, 10)], 'out') ; s.poly([(66, 2), (86, 2), (86, 24), (80, 20), (76, 14), (70, 10)], 'out')
    im = s.im; px = im.load()
    for y in range(0, 24):
        for x in range(60, 86):
            if px[x, y][:3] == P['out'] and px[x, y][3]: px[x, y] = (0, 0, 0, 0)
    for x, c in ((14, 'red'), (43, 'blue'), (64, 'red')):
        y = 5 if x != 64 else 9
        s.line([(x, y), (x, y - 9)], 'wood'); s.rect(x + 1, y - 9, x + 6, y - 6, c)
    s.outline(); return s

def bibliotheque():
    s = S(66, 60)
    s.rect(2, 52, 63, 59, 'marbleS'); s.rect(4, 50, 61, 53, 'marble'); s.rect(6, 48, 59, 50, 'marbleH')
    s.rect(8, 30, 57, 48, 'stoneH'); s.rect(8, 28, 57, 30, 'marbleS')
    for x in (9, 21, 41, 53):
        s.rect(x, 30, x + 3, 48, 'marble'); s.rect(x + 3, 30, x + 3, 48, 'marbleS')
    for x in (14, 46):
        s.rect(x, 33, x + 4, 45, 'dark'); s.rect(x, 33, x + 4, 34, 'blue')
        for y in (36, 39, 42): s.line([(x, y), (x + 4, y)], 'woodH'); s.px(x + 1, y - 1, 'redH'); s.px(x + 3, y - 1, 'blueH')
    s.rect(27, 34, 38, 48, 'dark'); s.ell(27, 30, 38, 40, 'dark'); s.rect(29, 38, 36, 48, 'gold'); s.ell(29, 34, 36, 42, 'gold'); s.rect(31, 40, 34, 48, 'goldH')
    s.rect(10, 14, 55, 28, 'marble'); s.rect(10, 26, 55, 28, 'marbleS')
    for x in (12, 22, 41, 51):
        s.rect(x, 15, x + 2, 26, 'marbleH'); s.rect(x + 2, 15, x + 2, 26, 'marbleS')
    for x in (16, 44): s.rect(x, 16, x + 3, 25, 'blue'); s.rect(x + 3, 16, x + 3, 25, 'blueS'); s.px(x + 1, 18, 'goldH')
    s.rect(26, 17, 39, 25, 'dark'); s.rect(28, 19, 37, 23, 'cloth'); s.line([(28, 21), (37, 21)], 'clothS')
    s.poly([(6, 14), (33, 1), (60, 14)], 'marble'); s.poly([(33, 1), (60, 14), (46, 14)], 'marbleS'); s.line([(6, 14), (33, 1)], 'marbleH')
    s.poly([(16, 12), (33, 4), (50, 12)], 'blue')
    shade_round(s, 33, 9, 3, 'gold', 'goldS', 'goldH'); s.px(32, 8, 'out'); s.px(34, 8, 'out')
    s.outline(); return s

def save(sp, name, f=2): sp.big(f).save(f'out/ile/{name}.png')

if __name__ == '__main__':
    save(island(), 'ile')
    save(temple(), 'temple'); save(stade(), 'stade'); save(agora(), 'agora'); save(colisee(), 'colisee'); save(bibliotheque(), 'bibliotheque')
    for l in (1, 2, 3): save(forge(l), f'forge{l}')
    from PIL import Image
    hs = [hero(t) for t in (1, 2, 3)]; sh = Image.new('RGBA', (48 * 3, 64))
    for i, h in enumerate(hs): sh.alpha_composite(h.im, (48 * i, 0))
    sh.resize((48 * 3 * 2, 128), Image.NEAREST).save('out/ile/heros.png')
    print('ok')
