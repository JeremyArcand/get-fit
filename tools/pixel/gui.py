"""Interface du jeu en pixel art → app/assets/ui/gui/
   Cadres 9-tranches (affichés ×2 avec border-image) + planche d'icônes 16×16 (une ligne) + bouton de carte."""
import json, math, os
from PIL import Image

OUT = os.environ.get('OUT', 'out/gui'); os.makedirs(OUT, exist_ok=True)
O = (30, 20, 18)


class Px:
    def __init__(s, w, h): s.w, s.h = w, h; s.a = [[None] * w for _ in range(h)]
    def p(s, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y][x] = c
    def r(s, x0, y0, x1, y1, c):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1): s.p(x, y, c)
    def ell(s, cx, cy, rx, ry, fn):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2
                if d <= 1:
                    c = fn(d, x, y)
                    if c: s.p(x, y, c)
    def line(s, x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n) + 1): s.p(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, c)
    def img(s, contour=False):
        im = Image.new('RGBA', (s.w, s.h)); px = im.load()
        for y in range(s.h):
            for x in range(s.w):
                if s.a[y][x]: px[x, y] = tuple(s.a[y][x]) + (255,)
        if contour:
            add = [(x, y) for y in range(s.h) for x in range(s.w) if px[x, y][3] == 0 and any(
                0 <= x + dx < s.w and 0 <= y + dy < s.h and px[x + dx, y + dy][3] and px[x + dx, y + dy][:3] != O for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            for x, y in add: px[x, y] = O + (255,)
        return im


def coins(f, n=1):
    """coins arrondis en pixels (retire n pixels en escalier)"""
    for (cx, cy, dx, dy) in ((0, 0, 1, 1), (f.w - 1, 0, -1, 1), (0, f.h - 1, 1, -1), (f.w - 1, f.h - 1, -1, -1)):
        for i in range(n):
            for j in range(n - i): f.a[cy + dy * i][cx + dx * j] = None


# ---------------------------------------------------------------- cadres
def cadre():  # 16×16, tranche 6 : cadre de bois cloué + parchemin
    f = Px(16, 16)
    f.r(0, 0, 15, 15, O)
    f.r(1, 1, 14, 14, (150, 96, 52)); f.r(1, 1, 14, 1, (196, 136, 78)); f.r(1, 1, 1, 14, (180, 122, 68))
    f.r(14, 1, 14, 14, (108, 66, 34)); f.r(1, 14, 14, 14, (96, 58, 30))
    f.r(2, 3, 13, 3, (128, 80, 42)); f.r(3, 2, 3, 13, (128, 80, 42))      # veines du bois
    f.r(4, 4, 11, 11, (74, 46, 24))                                            # rainure intérieure
    f.r(5, 5, 10, 10, (243, 227, 192))                                         # parchemin
    f.r(5, 5, 10, 5, (226, 204, 160)); f.r(5, 5, 5, 10, (232, 212, 170))
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13)): f.p(x, y, (240, 200, 90))   # clous
    coins(f, 1)
    return f.img()


def fente():  # 12×12, tranche 4 : encart creusé dans le parchemin
    f = Px(12, 12)
    f.r(0, 0, 11, 11, (184, 146, 100))
    f.r(1, 1, 10, 10, (236, 214, 170)); f.r(1, 1, 10, 1, (206, 176, 128)); f.r(1, 1, 1, 10, (214, 186, 140))
    f.r(1, 10, 10, 10, (248, 234, 206)); f.r(10, 2, 10, 10, (244, 228, 196))
    coins(f, 1)
    return f.img()


def bouton(base, hi, lo, deep):  # 12×14, tranches 4/4/6/4 : bouton bombé avec lèvre
    f = Px(12, 14)
    f.r(0, 0, 11, 13, O)
    f.r(1, 1, 10, 11, base); f.r(1, 1, 10, 2, hi); f.r(1, 1, 1, 10, hi)
    f.r(10, 2, 10, 10, lo); f.r(1, 10, 10, 11, lo); f.r(1, 12, 10, 12, deep)
    f.p(2, 3, (255, 255, 255)); f.p(3, 2, (255, 255, 255))
    coins(f, 1)
    return f.img()


def slot():  # 12×12, tranche 4 : case d'inventaire sombre
    f = Px(12, 12)
    f.r(0, 0, 11, 11, O)
    f.r(1, 1, 10, 10, (58, 42, 32)); f.r(1, 1, 10, 2, (34, 24, 18)); f.r(1, 1, 2, 10, (40, 28, 22))
    f.r(1, 10, 10, 10, (92, 70, 52)); f.r(10, 3, 10, 10, (84, 62, 46))
    coins(f, 1)
    return f.img()


def tag():  # 10×10, tranche 3 : étiquette en bois
    f = Px(10, 10)
    f.r(0, 0, 9, 9, O); f.r(1, 1, 8, 8, (120, 76, 40)); f.r(1, 1, 8, 1, (162, 108, 60)); f.r(1, 8, 8, 8, (86, 52, 26))
    coins(f, 1)
    return f.img()


def ruban():  # 16×12, tranche 5 : planche-titre
    f = Px(16, 12)
    f.r(0, 0, 15, 11, O); f.r(1, 1, 14, 10, (138, 86, 44)); f.r(1, 1, 14, 2, (186, 128, 72)); f.r(1, 9, 14, 10, (92, 56, 28))
    f.r(1, 5, 14, 5, (112, 68, 34))
    for x, y in ((2, 3), (13, 3), (2, 8), (13, 8)): f.p(x, y, (240, 200, 90))
    coins(f, 1)
    return f.img()


def barre(fond, plein):  # 8×8 : jauge
    f = Px(8, 8); f.r(0, 0, 7, 7, O); f.r(1, 1, 6, 6, fond); f.r(1, 1, 6, 1, tuple(max(0, c - 30) for c in fond))
    return f.img()


# ---------------------------------------------------------------- icônes 16×16
G3, G2, G1, G0 = (255, 240, 150), (246, 196, 60), (206, 140, 30), (140, 88, 20)
R2, R1, R0 = (255, 110, 96), (220, 52, 52), (150, 26, 34)
S3, S2, S1 = (246, 248, 252), (196, 204, 218), (130, 140, 160)
W2, W1, W0 = (184, 128, 74), (140, 92, 50), (96, 60, 30)
B2, B1, B0 = (120, 186, 255), (60, 130, 220), (36, 80, 160)
V2, V1, V0 = (130, 220, 110), (70, 170, 70), (40, 110, 50)
P2, P1 = (250, 236, 200), (220, 196, 150)
BLANC = (255, 255, 255)


def ic_or(f):
    f.ell(7.5, 8, 6, 6, lambda d, x, y: G1 if d > .62 else G3 if x < 7 and y < 7 else G2)
    f.r(6, 5, 8, 11, G1); f.r(7, 5, 7, 11, G3); f.p(4, 5, BLANC)
def ic_energie(f):
    pts = [(9, 1), (3, 9), (7, 9), (5, 15), (12, 6), (8, 6), (10, 1)]
    from PIL import ImageDraw
    for y in range(16):
        for x in range(16):
            if _dans(pts, x + .5, y + .5): f.p(x, y, G2 if x > 6 else G3)
def _dans(pts, x, y):
    c = False; n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def etoile(f, c1, c2):
    pts = [(8 + 7.5 * math.cos(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else .45), 8.5 + 7.5 * math.sin(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else .45)) for i in range(10)]
    for y in range(16):
        for x in range(16):
            if _dans(pts, x + .5, y + .5): f.p(x, y, c1 if x < 8 else c2)
def ic_xp(f): etoile(f, G3, G2); f.p(6, 7, BLANC)
def ic_atk(f):
    for i in range(10): f.p(4 + i, 11 - i, S3); f.p(5 + i, 11 - i, S1); f.p(5 + i, 12 - i, S2)
    f.line(1, 10, 6, 15, G1); f.line(1, 14, 3, 12, W1); f.p(0, 15, G2)
def ic_def(f):
    for y in range(1, 15):
        w = 6 if y < 9 else max(0, 6 - (y - 8))
        f.r(8 - w, y, 7 + w, y, B1)
    for y in range(1, 15):
        w = 6 if y < 9 else max(0, 6 - (y - 8))
        if w: f.p(8 - w, y, B2); f.p(7 + w, y, B0)
    f.r(7, 2, 8, 13, G2); f.r(3, 6, 12, 7, G2); f.p(3, 2, BLANC)
def ic_pv(f):
    M = ["..XXX...XXX..", ".XXXXX.XXXXX.", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", ".XXXXXXXXXXX.", "..XXXXXXXXX..", "...XXXXXXX...", "....XXXXX....", ".....XXX.....", "......X......"]
    for j, row in enumerate(M):
        for i, ch in enumerate(row):
            if ch == 'X': f.p(1 + i, 3 + j, R0 if (i > 8 and j > 2) or j > 7 else R1)
    f.r(3, 4, 4, 5, R2); f.p(3, 4, BLANC); f.p(2, 6, R2)

def ic_marteau(f):
    f.line(3, 14, 10, 7, W1); f.line(4, 14, 11, 7, W0)
    for i in range(6):
        f.p(7 + i, 1 + i, S2); f.p(8 + i, 1 + i, S2); f.p(9 + i, 1 + i, S1); f.p(6 + i, 2 + i, S3)
    f.r(11, 3, 14, 4, S1)
def ic_fusion(f):
    for cx, cy in ((3, 11), (12, 11), (7.5, 3)):
        f.ell(cx, cy, 2.2, 2.2, lambda d, x, y: (186, 120, 255) if d > .4 else (240, 210, 255))
    f.line(4, 10, 7, 7, G2); f.line(11, 10, 8, 7, G2); f.line(7.5, 5, 7.5, 7, G2)
    f.ell(7.5, 8.5, 1.6, 1.6, lambda d, x, y: BLANC)
def ic_sac(f):
    f.ell(8, 10, 6, 5, lambda d, x, y: W2 if x < 7 else W1)
    f.r(6, 3, 9, 5, W1); f.r(5, 2, 10, 2, W2); f.r(6, 5, 9, 5, W0)
    f.ell(8, 11, 2, 2, lambda d, x, y: G2); f.p(7, 10, G3)
def ic_equiper(f):
    for i in range(5): f.p(3 + i, 8 + i, V1); f.p(3 + i, 7 + i, V2)
    for i in range(8): f.p(7 + i, 12 - i, V1); f.p(7 + i, 11 - i, V2)
def ic_retirer(f):
    for i in range(10): f.p(3 + i, 3 + i, R1); f.p(4 + i, 3 + i, R2); f.p(12 - i, 3 + i, R1); f.p(13 - i, 3 + i, R0)
def ic_livre(f):
    f.r(2, 3, 13, 13, (150, 60, 50)); f.r(3, 3, 13, 12, (190, 80, 64)); f.r(4, 12, 13, 13, P2); f.r(4, 13, 13, 13, P1)
    f.r(2, 3, 3, 13, (110, 40, 36)); f.r(7, 6, 11, 6, G2); f.r(7, 8, 10, 8, G2)
def ic_trophee(f):
    f.r(4, 2, 11, 8, G2); f.r(4, 2, 6, 8, G3); f.r(10, 2, 11, 8, G1)
    f.p(2, 3, G2); f.p(2, 4, G2); f.p(3, 5, G2); f.p(13, 3, G1); f.p(13, 4, G1); f.p(12, 5, G1)
    f.r(5, 9, 10, 9, G1); f.r(7, 10, 8, 11, G1); f.r(5, 12, 10, 13, G2); f.r(5, 13, 10, 13, G0)
def ic_parchemin(f):
    f.r(3, 3, 12, 12, P2); f.r(3, 3, 12, 3, P1); f.r(2, 2, 13, 2, W1); f.r(2, 13, 13, 13, W1); f.r(2, 1, 2, 3, W2); f.r(13, 12, 13, 14, W2)
    for y in (5, 7, 9, 11): f.r(5, y, 10 - (y == 11) * 2, y, (150, 120, 90))
def ic_cadenas(f):
    for y in range(2, 8):
        f.r(4, y, 5, y, S1); f.r(10, y, 11, y, S1)
    f.r(5, 1, 10, 2, S1); f.r(6, 3, 9, 3, None)
    f.r(3, 7, 12, 14, G2); f.r(3, 7, 4, 14, G3); f.r(11, 7, 12, 14, G1); f.r(3, 14, 12, 14, G0); f.r(7, 9, 8, 12, G0)

def ic_sablier(f):
    f.r(3, 1, 12, 2, W1); f.r(3, 13, 12, 14, W1)
    for y in range(3, 13):
        w = abs(y - 7.5) * .8 + .5; f.r(round(7.5 - w), y, round(7.5 + w), y, (200, 228, 250))
    f.r(6, 10, 9, 12, G2); f.r(7, 6, 8, 7, G2); f.p(7, 8, G2)
def ic_lune(f):
    f.ell(8, 8, 6, 6, lambda d, x, y: None if ((x - 11) / 5.5) ** 2 + ((y - 6) / 5.5) ** 2 < 1 else G2 if x > 4 else G3)
def ic_haltere(f):
    f.r(4, 7, 11, 8, S1); f.r(1, 4, 3, 11, (70, 70, 80)); f.r(12, 4, 14, 11, (70, 70, 80)); f.r(1, 4, 1, 11, (120, 120, 130)); f.r(12, 4, 12, 11, (120, 120, 130))
def ic_pas(f):
    for cx, cy in ((5, 10), (11, 5)):
        f.ell(cx, cy, 2, 3, lambda d, x, y: W2 if x < cx else W1)
        for k in range(3): f.p(cx - 2 + k * 2, cy - 5, W1)

def ic_coffre(f):
    f.r(1, 7, 14, 14, W1); f.r(1, 3, 14, 7, W2); f.r(1, 7, 14, 7, W0); f.r(2, 2, 13, 2, W2)
    f.r(1, 3, 1, 14, G1); f.r(14, 3, 14, 14, G1); f.r(6, 6, 9, 9, G2); f.p(7, 8, O)
def ic_carte(f):
    f.r(1, 2, 14, 13, P2)
    for x in range(1, 15):
        if x in (5, 10): f.r(x, 2, x, 13, P1)
    f.line(3, 11, 6, 7, (200, 80, 60)); f.line(6, 7, 9, 9, (200, 80, 60)); f.line(9, 9, 11, 5, (200, 80, 60))
    f.line(11, 3, 13, 5, R1); f.line(13, 3, 11, 5, R1)
    f.r(1, 2, 14, 2, W1); f.r(1, 13, 14, 13, W1)
def ic_plus(f): f.r(6, 2, 9, 13, V1); f.r(2, 6, 13, 9, V1); f.r(6, 2, 7, 13, V2); f.r(2, 6, 13, 7, V2)
def ic_aller(f):
    for y in range(2, 14):
        w = 6 - abs(y - 7.5); f.r(8, y, 8 + max(0, round(w)), y, B1)
    f.r(2, 6, 8, 9, B1); f.r(2, 6, 8, 6, B2)
def ic_rejouer(f):
    for a in range(60, 350, 6):
        for rr in (4.5, 5.5):
            f.p(8 + rr * math.cos(math.radians(a)), 8.5 + rr * math.sin(math.radians(a)), B1)
    for y in range(0, 7):
        w = 3 - abs(y - 3); f.r(12 - w, y + 1, 12 + w, y + 1, B1)

def ic_combat(f):
    for i in range(11):
        f.p(2 + i, 2 + i, S3); f.p(3 + i, 2 + i, S1)
        f.p(13 - i, 2 + i, S2); f.p(12 - i, 2 + i, S1)
    f.line(1, 11, 4, 14, G1); f.line(11, 14, 14, 11, G1)
def ic_colonne(f):
    f.r(3, 1, 12, 2, P2); f.r(4, 3, 11, 3, P1); f.r(5, 4, 10, 12, P2)
    for x in (6, 8): f.r(x, 4, x, 12, P1)
    f.r(4, 13, 11, 13, P1); f.r(3, 14, 12, 14, P2)
def ic_check(f):
    f.ell(7.5, 7.5, 7, 7, lambda d, x, y: V1 if d > .0 else V1)
    for i in range(3): f.p(4 + i, 7 + i, BLANC); f.p(4 + i, 8 + i, BLANC)
    for i in range(5): f.p(7 + i, 9 - i, BLANC); f.p(7 + i, 10 - i, BLANC)
def ic_info(f):
    f.ell(7.5, 7.5, 7, 7, lambda d, x, y: B1); f.r(7, 6, 8, 12, BLANC); f.r(7, 3, 8, 4, BLANC)
def ic_niveau(f):
    f.ell(7.5, 7.5, 7, 7, lambda d, x, y: G1 if d > .7 else G2)
    for i in range(4): f.r(7 - i, 3 + i, 8 + i, 3 + i, G3)
    f.r(6, 7, 9, 12, G3)
def ic_fermer(f):
    for i in range(10): f.r(3 + i, 3 + i, 4 + i, 4 + i, BLANC); f.r(11 - i, 3 + i, 12 - i, 4 + i, BLANC)


def haut_parleur(f):
    f.r(2, 6, 4, 10, S2); f.r(2, 6, 2, 10, S3)
    for i in range(5): f.r(5 + i, 6 - i, 5 + i, 10 + i, S1 if i > 2 else S2)
def ic_son(f):
    haut_parleur(f)
    for a in range(-40, 41, 10):
        for rr, c in ((3.5, B2), (6.5, B1)):
            f.p(9.5 + rr * math.cos(math.radians(a)), 8 + rr * math.sin(math.radians(a)), c)
def ic_muet(f):
    haut_parleur(f)
    for i in range(5): f.p(11 + i, 6 + i, R1); f.p(15 - i, 6 + i, R1); f.p(11 + i, 5 + i, R2); f.p(15 - i, 5 + i, R2)
def ic_note(f):
    f.ell(5, 12, 2.5, 2, lambda d, x, y: B1 if x > 4 else B2); f.ell(12, 10, 2.5, 2, lambda d, x, y: B1 if x > 11 else B2)
    f.r(7, 3, 7, 12, B0); f.r(14, 1, 14, 10, B0); f.r(7, 2, 14, 3, B0); f.r(7, 2, 14, 2, B1)


def ic_drachme(f):
    f.ell(7.5, 8, 6.5, 6.5, lambda d, x, y: S1 if d > .66 else S3 if x < 7 and y < 7 else S2)
    f.ell(7.5, 8.5, 2.6, 3, lambda d, x, y: (120, 110, 100))         # chouette d'Athéna
    f.p(6, 7, G2); f.p(9, 7, G2); f.p(7, 10, (90, 80, 70)); f.p(8, 10, (90, 80, 70)); f.p(5, 4, BLANC)


ICONES = [('or', ic_or), ('energie', ic_energie), ('xp', ic_xp), ('atk', ic_atk), ('def', ic_def), ('pv', ic_pv), ('marteau', ic_marteau),
          ('fusion', ic_fusion), ('sac', ic_sac), ('equiper', ic_equiper), ('retirer', ic_retirer), ('livre', ic_livre), ('trophee', ic_trophee),
          ('parchemin', ic_parchemin), ('cadenas', ic_cadenas), ('sablier', ic_sablier), ('lune', ic_lune), ('haltere', ic_haltere), ('pas', ic_pas),
          ('coffre', ic_coffre), ('carte', ic_carte), ('plus', ic_plus), ('aller', ic_aller), ('rejouer', ic_rejouer), ('combat', ic_combat),
          ('colonne', ic_colonne), ('check', ic_check), ('info', ic_info), ('niveau', ic_niveau), ('fermer', ic_fermer), ('son', ic_son), ('muet', ic_muet), ('note', ic_note), ('drachme', ic_drachme), ('etoile', ic_xp)]
sheet = Image.new('RGBA', (16 * len(ICONES), 16))
for i, (n, fn) in enumerate(ICONES):
    f = Px(16, 16); fn(f); sheet.alpha_composite(f.img(contour=n not in ('fermer',)), (i * 16, 0))
sheet.save(f'{OUT}/icones.png')


# ---------------------------------------------------------------- bouton de carte (32×32)
def bouton_boutique():
    """étal de marchand : auvent rayé, comptoir, marchandises"""
    f = Px(32, 32)
    for x in (4, 27): f.r(x, 9, x + 1, 28, W1)                       # poteaux
    f.r(3, 18, 28, 27, W2); f.r(3, 18, 28, 19, (206, 150, 90)); f.r(3, 26, 28, 27, W0)   # comptoir
    for x in range(5, 27, 4): f.r(x, 21, x, 25, W1)
    f.ell(9, 16, 2.5, 2.5, lambda d, x, y: R1 if x > 8 else R2)       # pomme
    f.r(13, 13, 16, 17, P2); f.r(13, 13, 16, 13, P1); f.p(14, 12, W1)  # jarre
    f.ell(21, 16, 3, 2, lambda d, x, y: G2 if y < 16 else G1); f.p(20, 15, G3)   # pièces
    for y in range(3, 11):                                           # auvent rayé
        x0 = 2 - (y - 3) // 3; x1 = 29 + (y - 3) // 3
        for x in range(x0, x1 + 1): f.p(x, y, R1 if (x // 4) % 2 == 0 else BLANC)
    for x in range(1, 31):
        if x % 4 < 2: f.p(x, 11, R1 if (x // 4) % 2 == 0 else BLANC)
    f.r(2, 3, 29, 3, R0)
    return f.img(contour=True)


def bouton_quetes():
    """parchemin des quêtes du jour avec un sceau de cire"""
    f = Px(32, 32)
    for y in range(5, 28): f.r(6, y, 25, y, P2)
    for y in range(7, 26, 3): f.r(9, y, 21 - (y % 2) * 3, y, (170, 140, 100))
    for y in (3, 4, 5, 6): f.r(4, y, 27, y, W2 if y in (4, 5) else W1)
    for y in (26, 27, 28, 29): f.r(4, y, 27, y, W2 if y in (27, 28) else W1)
    f.r(3, 3, 3, 6, W0); f.r(28, 3, 28, 6, W0); f.r(3, 26, 3, 29, W0); f.r(28, 26, 28, 29, W0)
    f.ell(21, 21, 4, 4, lambda d, x, y: R1 if d > .35 else R2)       # sceau
    f.r(20, 19, 21, 21, (255, 220, 200)); f.p(20, 23, (255, 220, 200)); f.p(21, 23, (255, 220, 200))
    f.r(19, 25, 20, 28, R0); f.r(22, 25, 23, 27, R0)                  # rubans
    return f.img(contour=True)


def bouton_carte():
    f = Px(32, 32)
    # parchemin déroulé, légèrement incliné
    for y in range(6, 27):
        x0 = 4 + (y - 6) // 7; x1 = 27 + (y - 6) // 7
        f.r(x0, y, x1, y, P2)
    for y in range(6, 27):
        for x in range(4, 31):
            if f.a[y][x] and (x + y) % 9 == 0: f.p(x, y, P1)
    # rouleaux
    for y in range(4, 9): f.r(2, y, 30, y, W1 if y in (4, 8) else W2)
    f.r(2, 4, 3, 8, W0); f.r(29, 4, 30, 8, W0)
    for y in range(25, 30): f.r(5, y, 31, y, W1 if y in (25, 29) else W2)
    # chemin pointillé, forêt, montagne, X
    for i, (x, y) in enumerate([(8, 22), (10, 21), (12, 20), (14, 19), (15, 17), (17, 16), (19, 15), (21, 14), (22, 12)]):
        if i % 2 == 0: f.r(x, y, x + 1, y, (200, 80, 60))
    for cx, cy in ((10, 15), (13, 13)):
        f.ell(cx, cy, 2, 2, lambda d, x, y: V1 if x > cx - 1 else V2); f.p(cx, cy + 2, W1)
    for y in range(10, 15):
        w = y - 10; f.r(18 - w, y, 18 + w, y, (150, 140, 160)); f.p(18 - w, y, (190, 182, 200))
    f.p(18, 10, BLANC); f.r(17, 11, 19, 11, BLANC)
    f.line(23, 9, 26, 12, R1); f.line(26, 9, 23, 12, R1); f.line(24, 9, 27, 12, R0)
    return f.img(contour=True)


for n, im in [('cadre', cadre()), ('fente', fente()), ('slot', slot()), ('tag', tag()), ('ruban', ruban()),
              ('b_argile', bouton((216, 104, 58), (240, 150, 100), (176, 76, 40), (120, 46, 24))),
              ('b_or', bouton((236, 184, 56), (255, 222, 120), (196, 142, 30), (140, 96, 16))),
              ('b_vert', bouton((90, 168, 74), (140, 210, 110), (60, 128, 50), (38, 86, 34))),
              ('b_bleu', bouton((70, 136, 214), (130, 184, 250), (46, 98, 170), (28, 62, 120))),
              ('b_parchemin', bouton((243, 227, 192), (255, 246, 222), (214, 190, 146), (164, 132, 90))),
              ('b_pierre', bouton((160, 152, 144), (190, 184, 176), (128, 120, 112), (92, 86, 80))),
              ('b_rouge', bouton((206, 60, 52), (240, 110, 96), (160, 36, 34), (110, 20, 24))),
              ('carte_btn', bouton_carte()), ('boutique_btn', bouton_boutique()), ('quetes_btn', bouton_quetes())]:
    im.save(f'{OUT}/{n}.png')
json.dump([n for n, _ in ICONES], open(f'{OUT}/icones.json', 'w'))
prev = Image.new('RGBA', (16 * len(ICONES), 16), (243, 227, 192, 255)); prev.alpha_composite(sheet)
prev.resize((prev.width * 4, 64), 0).save('/tmp/icones_gui.png')
print('ok', len(ICONES))
