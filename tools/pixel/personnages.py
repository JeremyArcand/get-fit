"""Portraits des personnages invocables à la Fontaine (bustes 32×32) → out/persos.png (une ligne) + persos.json (ordre)."""
import json, math, os
from PIL import Image
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
O = (30, 20, 18)


class Px:
    def __init__(s, w, h): s.w, s.h = w, h; s.a = [[None] * w for _ in range(h)]
    def p(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.w and 0 <= y < s.h and c: s.a[y][x] = c
    def r(s, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1): s.p(x, y, c)
    def ell(s, cx, cy, rx, ry, fn):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2
                if d <= 1: s.p(x, y, fn(d, x, y))
    def line(s, x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n) + 1): s.p(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, c)
    def img(s):
        im = Image.new('RGBA', (s.w, s.h)); px = im.load()
        for y in range(s.h):
            for x in range(s.w):
                if s.a[y][x]: px[x, y] = tuple(s.a[y][x]) + (255,)
        add = [(x, y) for y in range(s.h) for x in range(s.w) if px[x, y][3] == 0 and any(
            0 <= x + dx < s.w and 0 <= y + dy < s.h and px[x + dx, y + dy][3] and px[x + dx, y + dy][:3] != O for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for x, y in add: px[x, y] = O + (255,)
        return im


def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
PEAU = {'claire': (240, 192, 150), 'mate': (214, 150, 100), 'foncee': (150, 96, 62)}
CHEV = {'brun': (92, 58, 34), 'noir': (44, 32, 30), 'blond': (232, 190, 96), 'roux': (196, 96, 44), 'gris': (180, 176, 170)}
BRONZE = ((240, 198, 122), (206, 150, 72), (150, 100, 44))
OR = ((255, 240, 160), (240, 190, 60), (180, 120, 30))
ACIER = ((236, 242, 250), (180, 192, 210), (120, 132, 156))


def buste(p):
    f = Px(32, 32); sk = PEAU[p['peau']]; sk2, sk3 = sh(sk, .82), sh(sk, 1.08); vt = p['vet']; vt2, vt3 = sh(vt, .78), sh(vt, 1.15)
    # épaules et vêtement
    for y in range(24, 32):
        w = 9 + (y - 24) * 0.8
        f.r(16 - w, y, 15 + w, y, vt); f.r(17, y, 15 + w, y, vt2); f.p(16 - w, y, vt3)
    if p.get('torse'): f.r(12, 24, 19, 31, sk); f.r(16, 24, 19, 31, sk2); f.r(12, 28, 19, 28, sk2)   # torse nu sous le manteau
    if p.get('armure'):
        a = p['armure']; f.r(10, 24, 21, 31, a[1]); f.r(10, 24, 15, 31, a[0]); f.r(19, 24, 21, 31, a[2]); f.r(15, 26, 16, 30, a[2])
        f.ell(8, 25, 3, 2, lambda d, x, y: a[0] if x < 8 else a[1]); f.ell(23, 25, 3, 2, lambda d, x, y: a[2])
    # cou et tête
    f.r(14, 20, 17, 24, sk2); f.p(14, 21, sk)
    f.ell(15.5, 14, 5.5, 6.5, lambda d, x, y: sk3 if x < 14 and y < 12 else sk2 if x > 18 else sk)
    f.p(10, 14, sk2); f.p(21, 14, sk2)
    # visage
    f.p(13, 14, (34, 26, 30)); f.p(18, 14, (34, 26, 30)); f.p(12, 14, (250, 250, 250)); f.p(19, 14, (250, 250, 250)); f.p(15, 16, sk2); f.p(16, 17, sk2)
    f.r(14, 18, 17, 18, sh(sk, .7) if not p.get('femme') else (200, 90, 90))
    hc = CHEV[p['chev']]; hc2, hc3 = sh(hc, .75), sh(hc, 1.2)
    f.r(12, 13, 14, 13, hc2); f.r(17, 13, 19, 13, hc2)      # sourcils
    if p.get('barbe'):
        for y in range(16, 22):
            w = 5 - max(0, y - 19); f.r(15.5 - w, y, 15.5 + w, y, hc)
        f.r(14, 18, 17, 18, sh(hc, .6)); f.p(13, 17, hc3)
    # cheveux
    st = p.get('coiffe', 'court')
    if st in ('court', 'long', 'queue', 'boucles'):
        f.ell(15.5, 9, 6.5, 3.5, lambda d, x, y: hc3 if x < 13 and y < 8 else hc2 if x > 18 else hc)
        f.r(9, 9, 10, 14, hc); f.r(21, 9, 22, 14, hc2)
        if st == 'long':
            f.r(8, 12, 10, 26, hc); f.r(21, 12, 23, 26, hc2); f.r(9, 14, 9, 25, hc3)
        if st == 'queue':
            f.r(20, 12, 23, 13, hc2); f.r(22, 13, 24, 22, hc); f.p(22, 14, hc3)
        if st == 'boucles':
            for (x, y) in ((9, 9), (11, 7), (14, 6), (17, 6), (20, 7), (22, 9), (9, 13), (22, 13)): f.ell(x, y, 1.6, 1.6, lambda d, xx, yy: hc3 if d < .4 else hc)
    # coiffes
    cq = p.get('casque')
    if cq == 'corinthien':
        a = p.get('metal', BRONZE)
        f.ell(15.5, 12, 7, 7.5, lambda d, x, y: a[0] if x < 14 and y < 10 else a[2] if x > 19 else a[1])
        f.r(10, 13, 21, 14, O); f.r(15, 14, 16, 19, a[1]); f.p(13, 13, (60, 40, 30)); f.p(18, 13, (60, 40, 30))
        cr = p.get('crete', (200, 50, 40))
        for x in range(9, 23):
            yy = 5 - round(4 * math.sqrt(max(0, 1 - ((x - 15.5) / 7) ** 2)))
            f.r(x, yy, x, 6, cr); f.p(x, yy, sh(cr, 1.25))
    elif cq == 'laurier':
        for x in range(10, 22, 2): f.p(x, 8 - (1 if 12 < x < 20 else 0), (90, 170, 70)); f.p(x + 1, 9 - (1 if 12 < x < 20 else 0), (60, 130, 50))
    elif cq == 'diademe':
        f.r(10, 9, 21, 9, OR[1]); f.p(15, 8, (120, 220, 255)); f.p(16, 8, OR[0])
    elif cq == 'petase':                 # chapeau de voyageur (Ulysse)
        f.ell(15.5, 9, 9, 2, lambda d, x, y: (150, 110, 70) if x < 16 else (120, 86, 52)); f.ell(15.5, 7, 4.5, 3, lambda d, x, y: (170, 126, 80))
    elif cq == 'lion':                   # tête du lion de Némée
        L, L2, M = (232, 178, 90), (196, 140, 64), (150, 92, 40)
        f.ell(15.5, 7, 8.5, 5, lambda d, x, y: M if d > .7 else L if x < 16 else L2)
        f.r(7, 10, 9, 24, M); f.r(22, 10, 24, 24, M)
        f.p(12, 5, O); f.p(19, 5, O); f.r(14, 8, 17, 8, (90, 50, 30)); f.p(9, 2, L); f.p(22, 2, L2)
        for x in range(10, 22, 2): f.p(x, 11, (250, 246, 230))
    elif cq == 'capuche':
        c = p['vet']; f.ell(15.5, 12, 8, 8.5, lambda d, x, y: c if d > .55 or y < 9 else None); f.r(7, 12, 9, 24, c); f.r(22, 12, 24, 24, vt2)
    # accessoires
    acc = p.get('acc')
    if acc == 'arc':
        for dy in range(-12, 13):
            x = 27 + round(3 * math.cos(dy / 12 * math.pi / 2)); f.p(x, 18 + dy, (140, 92, 50)); f.p(x + 1, 18 + dy, (100, 64, 32) if abs(dy) < 11 else None)
        f.line(27, 6, 27, 30, (220, 220, 230))
    elif acc == 'lance':
        f.line(27, 2, 27, 31, (130, 88, 48)); f.r(26, 1, 28, 5, ACIER[1]); f.p(27, 0, ACIER[0])
    elif acc == 'lyre':
        f.line(24, 18, 25, 30, OR[1]); f.line(30, 18, 29, 30, OR[2]); f.r(24, 29, 30, 30, OR[1]); f.r(24, 18, 30, 18, OR[0])
        for x in (26, 27, 28): f.line(x, 19, x, 28, (230, 230, 240))
    elif acc == 'bourse':
        f.ell(26, 27, 3.5, 3.5, lambda d, x, y: (150, 104, 60) if x < 26 else (118, 76, 42)); f.r(25, 23, 27, 24, (118, 76, 42)); f.p(26, 27, OR[1])
    elif acc == 'baton':
        f.line(26, 4, 27, 31, (130, 88, 48)); f.ell(25, 5, 2.5, 2.5, lambda d, x, y: (130, 88, 48) if d > .5 else None)
    elif acc == 'massue':
        f.line(25, 14, 28, 31, (120, 80, 44)); f.ell(25, 11, 3, 4.5, lambda d, x, y: (150, 100, 56) if x < 25 else (110, 72, 38)); f.p(23, 9, (90, 60, 30)); f.p(27, 12, (90, 60, 30))
    elif acc == 'bouclier':
        f.ell(26, 25, 5.5, 6.5, lambda d, x, y: BRONZE[2] if d > .72 else BRONZE[0] if x < 26 else BRONZE[1]); f.ell(26, 25, 2, 2, lambda d, x, y: (200, 50, 40))
    elif acc == 'toison':
        f.ell(26, 26, 4.5, 4, lambda d, x, y: OR[0] if (x + y) % 3 else OR[1])
    elif acc == 'hache':
        f.line(26, 12, 26, 31, (120, 80, 44)); f.ell(28, 13, 3, 4, lambda d, x, y: ACIER[0] if x < 28 else ACIER[1]); f.ell(24, 13, 2.5, 3.5, lambda d, x, y: ACIER[1])
    return f.img()


PERSOS = [
 # id, nom, rareté, apparence
 ('hoplite', "Hoplite d'Argos", 0, dict(peau='mate', chev='brun', casque='corinthien', crete=(200, 50, 40), vet=(170, 60, 50), armure=BRONZE, acc='bouclier')),
 ('archere', 'Archère de Crète', 0, dict(peau='claire', chev='noir', coiffe='queue', femme=1, vet=(70, 130, 80), acc='arc')),
 ('berger', "Berger d'Arcadie", 0, dict(peau='mate', chev='brun', coiffe='boucles', barbe=1, vet=(200, 186, 150), acc='baton')),
 ('marchand', "Marchand d'Athènes", 0, dict(peau='claire', chev='gris', coiffe='court', barbe=1, vet=(120, 70, 150), acc='bourse')),
 ('atalante', 'Atalante', 1, dict(peau='claire', chev='blond', coiffe='long', femme=1, cq=None, casque='diademe', vet=(80, 140, 90), acc='arc')),
 ('castor', 'Castor', 1, dict(peau='claire', chev='blond', coiffe='court', casque='laurier', vet=(60, 110, 200), armure=ACIER)),
 ('orphee', 'Orphée', 1, dict(peau='claire', chev='brun', coiffe='boucles', casque='laurier', vet=(230, 226, 214), acc='lyre')),
 ('amazone', 'Amazone', 1, dict(peau='foncee', chev='noir', coiffe='queue', femme=1, vet=(170, 60, 60), armure=BRONZE, acc='hache')),
 ('thesee', 'Thésée', 2, dict(peau='mate', chev='noir', coiffe='court', casque='corinthien', crete=(240, 240, 240), metal=ACIER, vet=(60, 80, 160), armure=ACIER, acc='lance')),
 ('hippolyte', 'Hippolyte', 2, dict(peau='foncee', chev='noir', coiffe='long', femme=1, casque='diademe', vet=(150, 40, 60), armure=OR, acc='lance')),
 ('jason', 'Jason', 2, dict(peau='claire', chev='roux', coiffe='boucles', barbe=1, vet=(40, 120, 150), armure=BRONZE, acc='toison')),
 ('achille', 'Achille', 3, dict(peau='claire', chev='blond', casque='corinthien', crete=(220, 40, 40), metal=OR, vet=(180, 30, 40), armure=OR, acc='lance')),
 ('ulysse', 'Ulysse', 3, dict(peau='mate', chev='roux', coiffe='court', barbe=1, casque='petase', vet=(60, 70, 110), acc='arc')),
 ('heracles', 'Héraclès', 4, dict(peau='mate', chev='noir', coiffe='boucles', barbe=1, casque='lion', vet=(232, 178, 90), torse=1, acc='massue')),
]
sheet = Image.new('RGBA', (32 * len(PERSOS), 32))
for i, (_, _, _, p) in enumerate(PERSOS): sheet.alpha_composite(buste(p), (i * 32, 0))
sheet.save(f'{OUT}/persos.png')
json.dump([x[0] for x in PERSOS], open(f'{OUT}/persos.json', 'w'))
bg = Image.new('RGBA', sheet.size, (60, 46, 34, 255)); bg.alpha_composite(sheet)
w = bg.width // 2; a = Image.new('RGBA', (w, 64)); a.paste(bg.crop((0, 0, w, 32)), (0, 0)); a.paste(bg.crop((w, 0, bg.width, 32)), (0, 32)); a.resize((w * 5, 320), 0).save('/tmp/persos.png')
print(len(PERSOS))
