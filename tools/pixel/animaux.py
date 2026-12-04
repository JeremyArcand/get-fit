"""Compagnons de l'Animalerie : 3 animaux × 4 stades × 2 images (32×32) → out/animaux.png
   lignes : une par espèce (voir DESS) · colonnes : stade0 i0, stade0 i1, … stade3 i1 (bébé → légendaire), puis œuf i0, œuf i1"""
import math, os
from PIL import Image
from personnages import Px, sh, O
OUT = 'out'
BL = (255, 255, 255); OEIL = (30, 24, 30)
G3, G2, G1 = (255, 240, 150), (246, 196, 60), (206, 140, 30)


def chouette(f, k, st, fi):
    cx, by = 16, 30 - fi                        # bas du corps
    c1, c2, c3 = ((150, 120, 96), (118, 92, 70), (196, 168, 140)) if st < 3 else (G2, G1, G3)
    rx, ry = 6.5 * k, 8 * k; cy = by - ry
    f.ell(cx, cy, rx, ry, lambda d, x, y: c3 if x < cx - 1 and y < cy else c2 if x > cx + 2 else c1)
    f.ell(cx, cy + ry * .35, rx * .55, ry * .5, lambda d, x, y: (236, 222, 196) if st < 3 else (255, 250, 220))     # ventre
    for i in range(3): f.p(cx - 2 + i * 2, cy + ry * .35 + (i % 2), c2)
    hy = cy - ry * .55
    for sx in (-1, 1):                          # grands yeux
        ex = cx + sx * 2.6 * k
        f.ell(ex, hy, 2.2 * k, 2.2 * k, lambda d, x, y: (250, 226, 120) if d > .35 else OEIL)
        f.p(ex - .6, hy - .6, BL)
    f.p(cx, hy + 2 * k, (230, 160, 50)); f.p(cx, hy + 2 * k + 1, (200, 120, 40))
    f.p(cx - rx * .7, cy - ry + 1, c2); f.p(cx - rx * .7 + 1, cy - ry, c2); f.p(cx + rx * .7, cy - ry + 1, c2); f.p(cx + rx * .7 - 1, cy - ry, c2)   # aigrettes
    wy = cy + (1 if fi else 0)
    f.r(cx - rx - 1, wy - 2, cx - rx, wy + 3, c2); f.r(cx + rx, wy - 2, cx + rx + 1, wy + 3, c2)   # ailes
    f.p(cx - 2, by, (230, 160, 50)); f.p(cx + 2, by, (230, 160, 50))
    if st >= 2: f.r(cx - 3, hy - 4 * k, cx + 3, hy - 4 * k, (90, 170, 70))      # couronne de laurier


def chien(f, k, st, fi):
    by = 30; c1, c2, c3 = ((176, 120, 70), (136, 88, 48), (214, 160, 104)) if st < 3 else (G2, G1, G3)
    x0 = 16 - 8 * k
    f.ell(16, by - 7 * k, 8 * k, 5 * k, lambda d, x, y: c3 if y < by - 8 * k else c1 if x < 20 else c2)          # corps
    for lx in (16 - 5 * k, 16 + 5 * k):                                                                        # pattes
        f.r(lx - 1, by - 4 * k, lx, by, c2); f.p(lx - 1, by, c3)
    hx, hy = 16 + 8 * k, by - 12 * k                                                                           # tête
    f.ell(hx, hy, 4.5 * k, 4 * k, lambda d, x, y: c3 if x < hx and y < hy else c1)
    f.ell(hx + 3.5 * k, hy + 1.5 * k, 2.2 * k, 1.6 * k, lambda d, x, y: c3); f.p(hx + 5.5 * k, hy + 1 * k, OEIL)   # museau + truffe
    f.p(hx + 1, hy - 1, OEIL); f.p(hx + 1, hy - 2, BL)
    f.r(hx - 3 * k, hy - 2 * k, hx - 2 * k, hy + 3 * k, c2)                                                    # oreille
    a = .6 if fi else -.2                                                                                       # queue qui remue
    for t in range(int(6 * k)): f.p(16 - 8 * k - t * math.cos(a), by - 8 * k - t * math.sin(a), c2)
    if st >= 2: f.r(hx - 3 * k, hy + 3 * k, hx + 1 * k, hy + 3 * k + 1, (200, 50, 40)); f.p(hx - k, hy + 3 * k + 2, G2)   # collier


def pegase(f, k, st, fi, ailes=True, pal=None):
    by = 30; c1, c2, c3 = pal or (((236, 236, 244), (196, 198, 214), (255, 255, 255)) if st < 3 else (G3, G2, (255, 252, 220)))
    cr = (140, 190, 255) if st < 3 else (255, 160, 80)
    f.ell(15, by - 9 * k, 8 * k, 4.5 * k, lambda d, x, y: c3 if y < by - 10 * k else c1 if x < 18 else c2)      # corps
    for lx in (15 - 6 * k, 15 - 3 * k, 15 + 3 * k, 15 + 6 * k):
        f.r(lx, by - 6 * k, lx + max(1, k), by, c2 if lx > 15 else c1); f.p(lx, by, (120, 110, 120))
    nx, ny = 15 + 7 * k, by - 13 * k                                                                            # cou + tête
    f.r(nx - 1, ny, nx + 1, by - 9 * k, c1)
    f.ell(nx + 2.5 * k, ny - 1.5 * k, 3.5 * k, 2.4 * k, lambda d, x, y: c3 if y < ny - 2 * k else c1)
    f.p(nx + 2 * k, ny - 2.5 * k, OEIL); f.p(nx + 1, ny - 4 * k, c2)
    for t in range(int(5 * k)): f.p(nx - 1 - t * .3, ny - 2 + t, cr)                                           # crinière
    for t in range(int(5 * k)): f.p(15 - 8 * k - t * .6, by - 10 * k + t, cr)                                  # queue
    wy = by - 11 * k; up = 1 if fi else 0                                                                       # aile qui bat
    for i in range(int(7 * k) if ailes else 0):
        h = int((i + 2) * (.9 if up else .45)); f.r(13 - i * .5, wy - h, 13 - i * .5 + 1, wy, c3 if i % 2 else c2)
    if st >= 2: f.r(nx + k, ny - 1, nx + 4 * k, ny - 1, (150, 90, 50))                                       # bride


def poulain(f, k, st, fi):
    pal = ((170, 120, 80), (136, 92, 58), (206, 160, 112)) if st < 3 else None
    pegase(f, k, st, fi, ailes=False, pal=pal)


def lionceau(f, k, st, fi, tete=True, pal=None):
    by = 30; c1, c2, c3 = pal or (((222, 170, 90), (186, 136, 64), (246, 206, 130)) if st < 3 else (G2, G1, G3))
    f.ell(16, by - 7 * k, 8 * k, 5 * k, lambda d, x, y: c3 if y < by - 8 * k else c1 if x < 20 else c2)
    for lx in (16 - 5 * k, 16 + 5 * k): f.r(lx - 1, by - 4 * k, lx + 1, by, c2); f.p(lx - 1, by, c3)
    a = .7 if fi else .3
    for t in range(int(7 * k)): f.p(16 - 8 * k - t * math.cos(a), by - 7 * k - t * math.sin(a), c2)
    tx, ty = 16 - 8 * k - 7 * k * math.cos(a), by - 7 * k - 7 * k * math.sin(a); f.ell(tx, ty, 1.5, 1.5, lambda d, x, y: (120, 70, 30))
    if tete:
        hx, hy = 16 + 8 * k, by - 12 * k
        if st >= 1: f.ell(hx, hy, 6 * k, 5.5 * k, lambda d, x, y: (150, 86, 36) if st < 3 else (230, 140, 40))      # crinière
        f.ell(hx, hy, 4 * k, 3.8 * k, lambda d, x, y: c3 if x < hx and y < hy else c1)
        f.p(hx - 3 * k, hy - 3.5 * k, c2); f.p(hx + 3 * k, hy - 3.5 * k, c2)
        f.p(hx - 1, hy - 1, OEIL); f.p(hx + 2, hy - 1, OEIL); f.p(hx + .5, hy + 1.5, (120, 60, 40))
    return by


def serpent(f, k, st, fi):
    c1, c2, c3 = ((90, 170, 90), (60, 128, 64), (150, 210, 120)) if st < 3 else (G2, G1, G3)
    cx, cy = 15, 25
    for i, (rx, ry, dy) in enumerate(((9 * k, 3.5 * k, 2), (7 * k, 3 * k, -2 * k), (5 * k, 2.5 * k, -5 * k))):
        f.ell(cx, cy + dy, rx, ry, lambda d, x, y: c3 if y < cy + dy - 1 else c1 if (x + y) % 3 else c2)
    hx, hy = cx + 3 * k, cy - 10 * k + (1 if fi else 0)
    f.r(cx + 1, hy + 2, cx + 3, cy - 6 * k, c1)
    f.ell(hx, hy, 3 * k, 2.2 * k, lambda d, x, y: c3 if y < hy else c1); f.p(hx + 1, hy - 1, OEIL)
    if fi: f.p(hx + 3.5 * k, hy + 1, (220, 50, 50)); f.p(hx + 4.5 * k, hy, (220, 50, 50)); f.p(hx + 4.5 * k, hy + 2, (220, 50, 50))
    if st >= 2: f.p(hx - 1, hy - 2.5 * k, G2); f.p(hx, hy - 3 * k, G3); f.p(hx + 1, hy - 2.5 * k, G2)


def ailes_dos(f, x, y, k, up, c, c2):
    for i in range(int(7 * k)):
        h = int((i + 2) * (.9 if up else .45)); f.r(x - i * .5, y - h, x - i * .5 + 1, y, c if i % 2 else c2)


def griffon(f, k, st, fi):
    by = lionceau(f, k, st, fi, tete=False)
    ailes_dos(f, 15, by - 9 * k, k, fi, (236, 230, 220), (190, 170, 150))
    hx, hy = 16 + 8 * k, by - 12 * k
    f.ell(hx, hy, 4 * k, 3.6 * k, lambda d, x, y: (250, 250, 250) if y < hy + 1 else (220, 220, 220))
    f.p(hx + 1, hy - 1, OEIL); f.r(hx + 3 * k, hy, hx + 5 * k, hy + 1, (240, 180, 50)); f.p(hx + 5 * k, hy + 2, (240, 180, 50))


def orthros(f, k, st, fi):
    chien(f, k, st, fi)
    by = 30; hx, hy = 16 + 5 * k, 30 - 15 * k; c1, c3 = ((176, 120, 70), (214, 160, 104)) if st < 3 else (G2, G3)
    f.ell(hx, hy, 3.6 * k, 3.2 * k, lambda d, x, y: c3 if y < hy else c1); f.p(hx + 1, hy - 1, (220, 40, 40)); f.ell(hx + 3 * k, hy + 1, 1.6 * k, 1.2 * k, lambda d, x, y: c3)
    for t in range(int(5 * k)): f.p(16 - 8 * k - t, by - 9 * k - t * .3 + (t % 2), (90, 170, 90))
    f.p(16 - 13 * k, by - 11 * k, (220, 50, 50))


def chimere(f, k, st, fi):
    lionceau(f, k, max(st, 1), fi, pal=(((200, 120, 70), (160, 90, 50), (230, 160, 100)) if st < 3 else None))
    hx, hy = 16 + 8 * k, 30 - 12 * k
    f.line(hx - 2 * k, hy - 4 * k, hx - 4 * k, hy - 8 * k, (230, 220, 200)); f.line(hx + 1, hy - 4 * k, hx + 2 * k, hy - 8 * k, (230, 220, 200))   # cornes
    if fi: f.p(hx + 4 * k, hy + 1, (255, 140, 40)); f.p(hx + 5 * k, hy, (255, 200, 60))                                                         # flammèche


def hippocampe(f, k, st, fi):
    c1, c2, c3 = ((90, 170, 200), (60, 130, 170), (150, 210, 230)) if st < 3 else (G2, G1, G3)
    by = 28; hx, hy = 17 + 3 * k, by - 15 * k
    f.ell(16, by - 8 * k, 4.5 * k, 6 * k, lambda d, x, y: c3 if x < 15 else c1)                   # poitrail
    for t in range(int(10 * k)):                                                                   # queue de poisson enroulée
        a = t / (10 * k) * 4; f.ell(16 - 3 * k + math.cos(a) * 4 * k * (1 - t / 14), by - 2 * k + math.sin(a) * 3 * k, 1.6 * k * (1 - t / 16) + .6, 1.6 * k * (1 - t / 16) + .6, lambda d, x, y: c2)
    f.ell(hx, hy, 3.5 * k, 2.6 * k, lambda d, x, y: c3 if y < hy else c1); f.p(hx + 1, hy - 1, OEIL)
    for t in range(int(5 * k)): f.p(hx - 3 * k, hy - 1 + t, (240, 240, 255))                     # crinière d'écume
    f.r(16 + 2 * k, by - 9 * k + (1 if fi else 0), 16 + 4 * k, by - 7 * k + (1 if fi else 0), c2)  # nageoire


OEUFS = {'chouette': ((150, 120, 96), (90, 70, 56)), 'chien': ((236, 220, 190), (150, 100, 60)), 'poulain': ((240, 240, 246), (170, 120, 80)),
         'lionceau': ((246, 206, 130), (200, 140, 60)), 'serpent': ((150, 210, 120), (60, 128, 64)),
         'griffon': ((246, 206, 130), (250, 250, 250)), 'pegase': ((240, 240, 255), (140, 190, 255)), 'orthros': ((214, 160, 104), (90, 170, 90)),
         'chimere': ((230, 160, 100), (255, 140, 40)), 'hippocampe': ((150, 210, 230), (60, 130, 170))}


def oeuf(f, esp, fi):
    a, b = OEUFS[esp]; hyb = esp in ('griffon', 'pegase', 'orthros', 'chimere', 'hippocampe')
    cx, cy = 16, 18 + (1 if fi else 0)
    f.ell(cx, cy, 8, 11, lambda d, x, y: (sh(a, 1.12) if x < cx - 2 and y < cy - 3 else sh(a, .85) if x > cx + 3 else a) if not hyb or y < cy else b)
    for (x, y) in ((13, 13), (19, 16), (15, 22), (20, 24), (12, 19)): f.ell(x, y, 1.3, 1.1, lambda d, xx, yy: b if not hyb else a)
    f.p(12, 11, (255, 255, 255)); f.p(13, 10, (255, 255, 255))
    if hyb:
        for (x, y) in ((6, 8), (26, 12), (8, 26))[fi::2] + ((25, 4),): f.p(x, y, G3); f.p(x - 1, y, G2); f.p(x + 1, y, G2); f.p(x, y - 1, G2); f.p(x, y + 1, G2)


DESS = [('chouette', chouette), ('chien', chien), ('poulain', poulain), ('lionceau', lionceau), ('serpent', serpent), ('griffon', griffon), ('pegase', pegase), ('orthros', orthros), ('chimere', chimere), ('hippocampe', hippocampe)]
K = [.55, .72, .88, 1.0]
sheet = Image.new('RGBA', (32 * 10, 32 * len(DESS)))
for j, (_, fn) in enumerate(DESS):
    for st in range(4):
        for fi in range(2):
            f = Px(32, 32); fn(f, K[st], st, fi); im = f.img()
            if st == 3:   # aura dorée et étincelles du stade légendaire
                g = Px(32, 32)
                for (x, y) in ((4, 6), (27, 9), (6, 20), (26, 24))[fi::2] + ((15, 3),): g.p(x, y, G3); g.p(x - 1, y, G2); g.p(x + 1, y, G2); g.p(x, y - 1, G2); g.p(x, y + 1, G2)
                im.alpha_composite(g.img())
            sheet.alpha_composite(im, ((st * 2 + fi) * 32, j * 32))
    for fi in range(2):
        f = Px(32, 32); oeuf(f, DESS[j][0], fi); sheet.alpha_composite(f.img(), ((8 + fi) * 32, j * 32))
sheet.save(f'{OUT}/animaux.png')
bg = Image.new('RGBA', sheet.size, (120, 170, 110, 255)); bg.alpha_composite(sheet); bg.resize((sheet.width * 4, sheet.height * 4), 0).save('/tmp/animaux.png')
print('ok')
