"""Équipement du héros (poupée à habiller) → app/assets/heros/
   dos.png    : vue de dos (route), 24×36, 4 images de marche
   face.png   : vue de face (onglet Héros), 48×64, 2 images (respiration)
   profil.png : vue de profil (combat), 92×64, 5 images (garde, armé, fente, impact, retour)
   icones.png : icônes 16×16, une ligne par modèle, une colonne par rareté
   heros.json : index des lignes + ordre de superposition des calques
Chaque objet = un modèle (forme) × une rareté (palette). L'app superpose les calques selon l'équipement porté."""
import json, math, os
from PIL import Image, ImageOps

OUT = os.environ.get('OUT', 'out/heros')
os.makedirs(OUT, exist_ok=True)

BASE = {
 'o': (30, 20, 18), 'blanc': (255, 255, 255), 'oeil': (34, 26, 30),
 'sk3': (246, 196, 146), 'sk2': (222, 158, 108), 'sk1': (184, 118, 76), 'sk0': (136, 80, 52),
 'hr2': (96, 60, 38), 'hr1': (66, 40, 26), 'hr0': (44, 26, 18),
 'le2': (156, 104, 60), 'le1': (118, 76, 42), 'le0': (84, 52, 28),
 'wd2': (176, 122, 70), 'wd1': (134, 88, 48), 'wd0': (92, 58, 32),
 'pg2': (214, 66, 52), 'pg1': (170, 42, 36), 'pg0': (118, 26, 26),        # pagne
 'fl2': (230, 230, 236), 'fl1': (180, 180, 192),                           # flèches, corde
}
# palettes de rareté : M métal (4 tons), C tissu (3), A garniture (2), G gemme, P pelage (3) + crinière (2)
RARE = [
 dict(M=[(240, 198, 122), (206, 150, 72), (160, 106, 44), (108, 68, 30)], C=[(176, 132, 88), (140, 98, 62), (98, 66, 42)],
      A=[(206, 150, 72), (160, 106, 44)], G=(120, 200, 120), P=[(232, 184, 104), (198, 144, 70), (150, 100, 44)], N=[(132, 80, 38), (96, 56, 26)]),
 dict(M=[(238, 244, 252), (186, 198, 216), (128, 142, 168), (80, 90, 114)], C=[(96, 152, 238), (56, 104, 202), (34, 64, 142)],
      A=[(238, 244, 252), (150, 164, 188)], G=(90, 170, 255), P=[(236, 236, 240), (196, 198, 210), (146, 148, 166)], N=[(120, 124, 146), (80, 84, 104)]),
 dict(M=[(248, 238, 255), (204, 180, 236), (148, 116, 198), (94, 66, 142)], C=[(180, 112, 234), (130, 70, 192), (86, 40, 132)],
      A=[(255, 226, 120), (214, 160, 50)], G=(255, 140, 255), P=[(150, 120, 200), (112, 84, 164), (76, 54, 122)], N=[(60, 40, 96), (40, 26, 68)]),
 dict(M=[(152, 142, 164), (88, 78, 100), (54, 46, 64), (32, 26, 38)], C=[(222, 54, 62), (162, 26, 42), (102, 14, 28)],
      A=[(255, 130, 80), (220, 44, 32)], G=(255, 80, 60), P=[(70, 62, 74), (48, 42, 52), (30, 26, 34)], N=[(200, 40, 40), (130, 20, 26)]),
 dict(M=[(255, 248, 196), (252, 210, 92), (214, 152, 40), (152, 98, 20)], C=[(255, 252, 242), (234, 224, 202), (192, 172, 142)],
      A=[(160, 250, 255), (60, 200, 232)], G=(130, 255, 255), P=[(255, 226, 120), (240, 184, 60), (190, 130, 30)], N=[(255, 246, 200), (230, 196, 110)]),
]


def pal(r):
    p = dict(BASE); R = RARE[r]
    for i, c in enumerate(R['M']): p['m%d' % (3 - i)] = c
    for i, c in enumerate(R['C']): p['c%d' % (2 - i)] = c
    p['a1'], p['a0'] = R['A']; p['g'] = R['G']
    for i, c in enumerate(R['P']): p['p%d' % (2 - i)] = c
    p['n1'], p['n0'] = R['N']
    return p


class Px:
    def __init__(s, w, h, r=0):
        s.w, s.h, s.rar, s.P = w, h, r, pal(r); s.a = [[None] * w for _ in range(h)]
    def p(s, x, y, k):
        x, y = int(round(x)), int(round(y))
        if k and 0 <= x < s.w and 0 <= y < s.h: s.a[y][x] = s.P[k] if isinstance(k, str) else k
    def r(s, x0, y0, x1, y1, k):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1): s.p(x, y, k)
    def row(s, y, x0, x1, k): s.r(x0, y, x1, y, k)
    def col(s, x, y0, y1, k): s.r(x, y0, x, y1, k)
    def ell(s, cx, cy, rx, ry, fn):
        """fn(d, x, y) → clé de couleur ; d = distance normalisée (0 centre, 1 bord)"""
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2
                if d <= 1: s.p(x, y, fn(d, x, y))
    def line(s, x0, y0, x1, y1, k):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n) + 1): s.p(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, k)
    def img(s, contour=True):
        im = Image.new('RGBA', (s.w, s.h)); px = im.load()
        for y in range(s.h):
            for x in range(s.w):
                if s.a[y][x]: px[x, y] = s.a[y][x] + (255,)
        if contour:
            o = BASE['o']
            add = [(x, y) for y in range(s.h) for x in range(s.w) if px[x, y][3] == 0 and any(
                0 <= x + dx < s.w and 0 <= y + dy < s.h and px[x + dx, y + dy][3] and px[x + dx, y + dy][:3] != o for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            for x, y in add: px[x, y] = o + (255,)
        return im


def eclat(f, x, y, fi, r):
    """petit scintillement pour les objets mythiques et légendaires"""
    if r < 3: return
    k = 'blanc' if fi % 2 == 0 else 'a1'
    f.p(x, y, k)
    if fi % 2 == 0: f.p(x - 1, y, 'a1'); f.p(x + 1, y, 'a1'); f.p(x, y - 1, 'a1'); f.p(x, y + 1, 'a1')


MODELES = {
 'arme': [('glaive', 'Glaive'), ('epee', 'Épée'), ('lance', 'Lance'), ('hache', 'Hache'), ('arc', 'Arc')],
 'bouclier': [('parma', 'Parma'), ('scutum', 'Scutum'), ('hoplon', 'Hoplon')],
 'casque': [('cuir', 'Casque de cuir'), ('mirmillon', 'Casque de mirmillon'), ('corinthien', 'Casque corinthien')],
 'armure': [('cuir', 'Plastron de cuir'), ('ecailles', "Cotte d'écailles"), ('cuirasse', 'Cuirasse')],
 'cape': [('courte', 'Cape courte'), ('longue', 'Grande cape'), ('lion', 'Peau de lion')],
 'amulette': [('amulette', 'Amulette')],
}

# =====================================================================  VUE DE DOS (24×36)
DW, DH = 24, 36
def dos_pose(fi):
    return dict(b=(0, 1, 0, 1)[fi], L=(0, -2, 0, 1)[fi], R=(0, 1, 0, -2)[fi], sw=(0, 1, 0, -1)[fi], fi=fi)


def dos_jambe(f, x, y0, lum, gauche):
    mid, lo = ('sk2', 'sk1') if lum else ('sk1', 'sk0')
    for y in range(y0, y0 + 10): f.row(y, x, x + 2, mid); f.p(x + 2, y, lo)
    f.r(x, y0 + 4, x + 2, y0 + 5, 'sk1' if lum else 'sk0'); f.p(x + 1, y0 + 6, 'sk3' if lum else 'sk2')
    for y in (y0 + 7, y0 + 9): f.row(y, x, x + 2, 'le1')
    f.row(y0 + 10, x - (1 if gauche else 0), x + 2 + (0 if gauche else 1), 'le0')


def dos_corps(q):
    f = Px(DW, DH); b = q['b']
    dos_jambe(f, 8, 25 + q['L'], True, True); dos_jambe(f, 12, 25 + q['R'], False, False)
    for y in range(21 + b, 26 + b): f.row(y, 8, 15, 'pg1'); f.p(8, y, 'pg2'); f.p(15, y, 'pg0')
    f.p(11, 22 + b, 'pg0'); f.p(12, 23 + b, 'pg0'); f.p(11, 24 + b, 'pg0'); f.p(9, 23 + b, 'pg2'); f.row(25 + b, 9, 14, 'pg0')
    f.row(19 + b, 8, 15, 'le1'); f.row(20 + b, 8, 15, 'le1'); f.row(19 + b, 8, 11, 'le2'); f.row(20 + b, 13, 15, 'le0')
    rows = {11: (8, 15), 12: (6, 17), 13: (6, 17), 14: (6, 17), 15: (7, 16), 16: (7, 16), 17: (8, 15), 18: (8, 15)}
    for y, (x0, x1) in rows.items():
        f.row(y + b, x0, x1, 'sk2'); f.row(y + b, 12, x1, 'sk1')
        if 12 <= y <= 16: f.p(x1, y + b, 'sk0')
    f.row(11 + b, 8, 10, 'sk3'); f.row(12 + b, 7, 9, 'sk3'); f.p(6, 13 + b, 'sk3'); f.p(6, 14 + b, 'sk3')
    f.r(8, 14 + b, 9, 15 + b, 'sk3'); f.row(16 + b, 8, 10, 'sk1'); f.r(14, 14 + b, 15, 14 + b, 'sk2'); f.row(16 + b, 13, 14, 'sk0')
    for y in range(13, 19): f.p(11, y + b, 'sk1')
    f.p(9, 17 + b, 'sk3')
    f.r(10, 9 + b, 13, 11 + b, 'sk1'); f.p(10, 9 + b, 'sk2'); f.p(10, 10 + b, 'sk2')
    rows = {2: (10, 13), 3: (9, 14), 4: (8, 15), 5: (8, 15), 6: (8, 15), 7: (8, 15), 8: (9, 14), 9: (10, 13)}
    for y, (x0, x1) in rows.items(): f.row(y + b, x0, x1, 'hr1'); f.row(y + b, 13, x1, 'hr0')
    for x, y in ((10, 3), (9, 4), (10, 4), (9, 5), (11, 6)): f.p(x, y + b, 'hr2')
    f.p(12, 5 + b, 'hr0'); f.p(10, 7 + b, 'hr0')
    f.p(7, 6 + b, 'sk2'); f.p(7, 7 + b, 'sk1'); f.p(16, 6 + b, 'sk1'); f.p(16, 7 + b, 'sk0')
    f.row(9 + b, 10, 13, 'sk1'); f.p(10, 9 + b, 'sk2')
    return f


def dos_bras(q):
    f = Px(DW, DH); b, sw = q['b'], q['sw']
    ax, ay = 18, 12 + b
    for y in range(ay, ay + 8): f.row(y, ax - 1, ax, 'sk1'); f.p(ax - 1, y, 'sk2' if y < ay + 3 else 'sk1')
    f.p(ax, ay + 2, 'sk0'); f.p(ax - 1, ay + 4, 'sk0')
    f.r(ax - 1, ay + 8 + sw, ax, ay + 9 + sw, 'sk1')
    # bras gauche (souvent caché par le bouclier)
    for y in range(ay, ay + 8): f.row(y, 5, 6, 'sk2'); f.p(6, y, 'sk1')
    f.p(5, ay + 1, 'sk3'); f.r(5, ay + 8 - sw, 6, ay + 9 - sw, 'sk2')
    return f


def dos_main(q): return 18, 20 + q['b'] + q['sw']     # x, y du poing droit


def dos_arme(m, r, q):
    f = Px(DW, DH, r); b, fi = q['b'], q['fi']; ax, hy = dos_main(q)
    if m in ('glaive', 'epee'):
        n = 6 if m == 'glaive' else 10
        f.p(ax - 1, hy - 1, 'le1' if r < 2 else 'a0')
        f.row(hy + 1, ax - 2, ax + 1, 'm1' if m == 'glaive' else 'a0')
        if m == 'epee': f.p(ax - 2, hy + 1, 'a1'); f.p(ax + 1, hy + 1, 'a1')
        for i in range(1, n + 1): f.p(ax, hy + 1 + i, 'm3' if i < n - 1 else 'm2'); f.p(ax + 1, hy + 1 + i, 'm1')
        f.p(ax, hy + n + 2, 'm1')
        eclat(f, ax, hy + 4, fi, r)
    elif m == 'lance':
        for y in range(1 + b, 34 + b): f.p(ax + 2, y, 'wd1' if y % 6 else 'wd0')
        f.p(ax + 1, 3 + b, 'm2'); f.p(ax + 2, 0 + b, 'm3'); f.r(ax + 2, 1 + b, ax + 2, 3 + b, 'm2'); f.p(ax + 3, 3 + b, 'm1'); f.p(ax + 3, 2 + b, 'm1')
        f.row(4 + b, ax + 1, ax + 3, 'a0')
        eclat(f, ax + 2, 1 + b, fi, r)
    elif m == 'hache':
        for y in range(hy - 9, hy + 5): f.p(ax + 1, y, 'wd1' if y % 4 else 'wd0')
        cy = hy - 9
        for dy in range(-3, 4):
            w = 3 - abs(dy) // 2
            f.row(cy + dy, ax + 2, ax + 1 + w, 'm2'); f.row(cy + dy, ax - w, ax, 'm2')
        f.col(ax + 4, cy - 3, cy + 3, 'm3'); f.col(ax - 3, cy - 3, cy + 3, 'm1'); f.r(ax, cy - 1, ax + 2, cy + 1, 'a0')
        eclat(f, ax + 4, cy - 2, fi, r)
    elif m == 'arc':
        # carquois dans le dos, plumes qui dépassent de l'épaule droite
        for y in range(8 + b, 19 + b): f.row(y, 13, 15, 'le1'); f.p(15, y, 'le0'); f.p(13, y, 'le2')
        f.row(10 + b, 13, 15, 'm1'); f.row(17 + b, 13, 15, 'm1')
        for x, y in ((13, 6), (14, 5), (15, 6)): f.col(x, y + b, 7 + b, 'c1'); f.p(x, y + b, 'c2')
        # arc dans la main gauche
        lx, ly = 4, 20 + b - q['sw']
        for dy in range(-10, 11):
            x = lx - round(2.6 * math.cos(dy / 10 * math.pi / 2))
            f.p(x, ly + dy, 'wd1' if abs(dy) > 2 else 'le0'); f.p(x + 1, ly + dy, 'wd0' if abs(dy) < 9 else None)
        f.col(lx + 1, ly - 9, ly + 9, 'fl1')
        f.p(lx - 2, ly - 10, 'm2'); f.p(lx - 2, ly + 10, 'm2')
        eclat(f, lx - 2, ly - 6, fi, r)
    return f


def dos_bouclier(m, r, q):
    f = Px(DW, DH, r); b, fi = q['b'], q['fi']
    if m == 'parma':
        cx, cy = 4, 18 + b
        f.ell(cx, cy, 4, 5, lambda d, x, y: 'm2' if d > .7 and x <= cx else 'm1' if d > .7 else 'wd1' if d < .5 else 'wd0')
        f.row(cy, cx - 2, cx + 2, 'le0'); f.r(cx + 3, cy - 1, cx + 4, cy + 1, 'sk2')
    elif m == 'scutum':
        x0, x1, y0, y1 = 0, 6, 12 + b, 27 + b
        f.r(x0, y0, x1, y1, 'wd1'); f.r(x0 + 1, y0 + 1, x1 - 1, y1 - 1, 'wd0')
        f.row(y0, x0, x1, 'm2'); f.row(y1, x0, x1, 'm1')
        for y in range(y0, y1 + 1): f.p(x0, y, 'c1'); f.p(x1, y, 'm1')
        f.r(2, y0 + 6, 4, y0 + 7, 'le2'); f.r(5, y0 + 6, 6, y0 + 8, 'sk2')
    else:
        cx, cy = 4, 18 + b
        f.ell(cx, cy, 5, 7, lambda d, x, y: 'm3' if d > .72 and x < cx else 'm1' if d > .72 else 'wd1' if d < .4 else 'wd0')
        f.r(cx - 1, cy - 1, cx + 1, cy, 'le2'); f.r(cx + 3, cy - 1, cx + 4, cy + 1, 'sk2')
    eclat(f, 1, 14 + b, fi, r)
    return f


def dos_casque(m, r, q):
    f = Px(DW, DH, r); b, fi = q['b'], q['fi']
    if m == 'cuir':
        rows = {2: (10, 13), 3: (9, 14), 4: (8, 15), 5: (8, 15), 6: (8, 15)}
        for y, (x0, x1) in rows.items(): f.row(y + b, x0, x1, 'le1'); f.row(y + b, 13, x1, 'le0')
        f.p(10, 3 + b, 'le2'); f.p(9, 4 + b, 'le2'); f.row(7 + b, 8, 15, 'm1'); f.row(7 + b, 8, 10, 'm2')
        f.col(11, 2 + b, 6 + b, 'le0'); f.p(11, 4 + b, 'm2')
        f.r(7, 7 + b, 7, 9 + b, 'le1'); f.r(16, 7 + b, 16, 9 + b, 'le0')
    elif m == 'mirmillon':
        rows = {2: (10, 13), 3: (9, 14), 4: (8, 15), 5: (8, 15), 6: (8, 15), 7: (8, 15), 8: (8, 15)}
        for y, (x0, x1) in rows.items(): f.row(y + b, x0, x1, 'm2'); f.row(y + b, 13, x1, 'm1')
        f.p(15, 7 + b, 'm0'); f.p(15, 8 + b, 'm0'); f.p(9, 4 + b, 'm3'); f.p(10, 3 + b, 'm3'); f.p(9, 5 + b, 'm3')
        f.row(9 + b, 6, 17, 'm1'); f.row(9 + b, 6, 10, 'm2'); f.p(6, 9 + b, 'm3'); f.p(17, 9 + b, 'm0')
        for y in range(-1, 8): f.p(11, y + b, 'c2' if y < 3 else 'c1'); f.p(12, y + b, 'c1' if y < 3 else 'c0')
    else:  # corinthien : couvre la tête et la nuque, crête de crin
        rows = {2: (10, 13), 3: (9, 14), 4: (8, 15), 5: (8, 15), 6: (8, 15), 7: (8, 15), 8: (8, 15), 9: (8, 15), 10: (9, 14)}
        for y, (x0, x1) in rows.items(): f.row(y + b, x0, x1, 'm2'); f.row(y + b, 13, x1, 'm1')
        f.row(10 + b, 9, 14, 'm1'); f.p(9, 4 + b, 'm3'); f.p(10, 3 + b, 'm3'); f.p(9, 5 + b, 'm3'); f.col(15, 6 + b, 9 + b, 'm0')
        f.row(8 + b, 8, 15, 'a0')
        for y in range(-1, 9):
            f.p(11, y + b, 'c2' if y < 4 else 'c1'); f.p(12, y + b, 'c1' if y < 4 else 'c0')
        f.p(10, 9 + b, 'c1'); f.p(13, 9 + b, 'c0'); f.p(11, 9 + b, 'c1'); f.p(12, 9 + b, 'c0')
        f.p(14, 10 + b + fi % 2, 'c1')
    eclat(f, 9, 4 + b, fi, r)
    return f


def dos_armure(m, r, q):
    f = Px(DW, DH, r); b, fi = q['b'], q['fi']
    rows = {11: (8, 15), 12: (6, 17), 13: (6, 17), 14: (6, 17), 15: (7, 16), 16: (7, 16), 17: (8, 15), 18: (8, 15)}
    if m == 'cuir':   # harnais de cuir croisé + épaulière
        for y in range(11, 19):
            k = y - 11
            for x in (8 + k, 15 - k): f.p(x, y + b, 'le1'); f.p(x + 1, y + b, 'le0')
        f.r(10, 14 + b, 13, 15 + b, 'm1'); f.p(10, 14 + b, 'm2')
        f.r(14, 11 + b, 17, 13 + b, 'le1'); f.row(11 + b, 14, 17, 'le2'); f.p(17, 13 + b, 'le0'); f.p(15, 12 + b, 'm2')
        f.row(18 + b, 8, 15, 'c1'); f.row(18 + b, 8, 10, 'c2')
    elif m == 'ecailles':
        for y, (x0, x1) in rows.items():
            for x in range(x0, x1 + 1):
                k = 'm2' if (x + (y // 2) % 2) % 2 == 0 else 'm1'
                if y % 2 == 0: k = 'm0' if x >= 12 else 'm1'
                elif x >= 12 and k == 'm2': k = 'm1'
                f.p(x, y + b, k)
        f.row(11 + b, 8, 11, 'm3'); f.p(6, 12 + b, 'm3'); f.p(7, 12 + b, 'm3')
        f.row(18 + b, 8, 15, 'c1')
    else:             # cuirasse musclée : dos sculpté + épaulières + ptéruges
        for y, (x0, x1) in rows.items(): f.row(y + b, x0, x1, 'm2'); f.row(y + b, 12, x1, 'm1'); f.p(x1, y + b, 'm0')
        f.row(11 + b, 8, 10, 'm3'); f.r(8, 13 + b, 9, 15 + b, 'm3'); f.row(16 + b, 8, 10, 'm1'); f.row(16 + b, 13, 14, 'm0')
        for y in range(13, 19): f.p(11, y + b, 'm1')
        f.r(5, 11 + b, 7, 13 + b, 'a1'); f.p(5, 11 + b, 'blanc' if r == 4 else 'a1'); f.r(16, 11 + b, 18, 13 + b, 'a0')
        for x in range(8, 16): f.r(x, 19 + b, x, 22 + b, 'c1' if x % 2 else 'c0')
        f.row(19 + b, 8, 15, 'a0')
    eclat(f, 9, 14 + b, fi, r)
    return f


def dos_cape(m, r, q):
    f = Px(DW, DH, r); b, fi = q['b'], q['fi']; ond = (0, 1, 0, -1)[fi]
    if m in ('courte', 'longue'):
        bas = 22 if m == 'courte' else 30
        for y in range(11 + b, bas + b):
            t = (y - 11 - b) / (bas - 11); o = ond if y > 18 + b else 0
            x0 = round(6 - 2.2 * t) + o; x1 = round(17 + 2.2 * t) + o
            f.row(y, x0, x1, 'c1'); f.p(x0, y, 'c2'); f.p(x0 + 1, y, 'c2'); f.p(x1, y, 'c0'); f.p(x1 - 1, y, 'c0')
            if y > 14 + b:
                for xs in (9, 13): f.p(xs + o + (1 if y > 24 + b else 0), y, 'c0')
                f.p(11 + o, y, 'c2')
        f.row(bas + b - 1, round(6 - 2.2) + ond, round(17 + 2.2) + ond, 'c0')
        f.row(11 + b, 7, 16, 'a0'); f.p(7, 11 + b, 'a1')
    else:  # peau de lion : crinière autour du cou, pelage sur le dos, pattes et queue
        for y in range(12 + b, 25 + b):
            o = ond if y > 18 + b else 0; t = (y - 12 - b) / 12
            x0 = round(7 - 1.5 * t) + o; x1 = round(16 + 1.5 * t) + o
            f.row(y, x0, x1, 'p1'); f.p(x0, y, 'p2'); f.p(x1, y, 'p0')
            if y % 3 == 0: f.p(10 + o, y, 'p0'); f.p(13 + o, y + 1, 'p0')
        for x in range(7, 17): f.p(x, 25 + b + ond + (x % 2), 'p1')
        for x0 in (5, 17):   # pattes sur les épaules
            f.r(x0, 12 + b, x0 + 1, 17 + b, 'p1'); f.p(x0, 17 + b, 'p0'); f.p(x0 + 1, 17 + b, 'blanc' if r == 4 else 'p2')
        for y in range(9, 13):   # crinière
            f.row(y + b, 8 if y > 9 else 9, 15 if y > 9 else 14, 'n0' if y % 2 else 'n1')
        f.p(8, 12 + b, 'n1'); f.p(15, 12 + b, 'n0')
        for i in range(6): f.p(15 + i // 2 + ond, 25 + b + i, 'p1')    # queue
        f.p(18 + ond, 31 + b, 'n0'); f.p(18 + ond, 32 + b, 'n0')
    eclat(f, 8, 16 + b, fi, r)
    return f


# =====================================================================  VUE DE FACE (48×64)
FW, FH = 48, 64
def face_corps(bob):
    f = Px(FW, FH); b = bob
    for lx, lum in ((19, True), (26, False)):
        for y in range(46, 57): f.row(y, lx, lx + 3, 'sk2' if lum else 'sk2'); f.p(lx + 3, y, 'sk1'); f.p(lx, y, 'sk3' if lum and y < 50 else 'sk2')
        f.row(50, lx, lx + 3, 'sk1'); f.p(lx + 1, 49, 'sk3')
        for y in (52, 55): f.row(y, lx, lx + 3, 'le1')
        f.p(lx + 1, 53, 'le0'); f.p(lx + 2, 54, 'le0')
        f.row(57, lx - 1, lx + 4, 'le1'); f.row(58, lx - 1, lx + 4, 'le0')
    # pagne
    for y in range(40 + b, 47):
        t = (y - 40 - b) / 6; x0 = round(17 + t); x1 = round(31 - t)
        f.row(y, x0, x1, 'pg1'); f.p(x0, y, 'pg2'); f.p(x1, y, 'pg0')
    f.col(24, 41 + b, 46, 'pg0'); f.col(23, 42 + b, 45, 'pg2'); f.row(46, 20, 28, 'pg0')
    # ceinture
    f.row(38 + b, 17, 31, 'le1'); f.row(39 + b, 17, 31, 'le0'); f.row(38 + b, 17, 22, 'le2')
    f.r(23, 38 + b, 25, 39 + b, (206, 150, 72)); f.p(23, 38 + b, (240, 198, 122))
    # torse nu
    for y in range(25, 38):
        x0, x1 = (16, 32) if y < 31 else (17, 31)
        f.row(y + b, x0, x1, 'sk2'); f.row(y + b, 25, x1, 'sk1'); f.p(x1, y + b, 'sk0')
    f.row(25 + b, 17, 22, 'sk3'); f.r(18, 27 + b, 22, 29 + b, 'sk3')            # pectoral gauche éclairé
    f.r(26, 27 + b, 30, 29 + b, 'sk2')
    f.row(30 + b, 18, 23, 'sk1'); f.row(30 + b, 25, 30, 'sk0'); f.col(24, 26 + b, 37 + b, 'sk1')
    for yy in (32, 35):                                                         # abdominaux
        f.r(21, yy + b, 23, yy + 1 + b, 'sk3'); f.r(25, yy + b, 27, yy + 1 + b, 'sk2')
        f.row(yy + 2 + b, 21, 23, 'sk1'); f.row(yy + 2 + b, 25, 27, 'sk0')
    f.p(24, 37 + b, 'sk0')
    # épaules
    f.ell(16, 27 + b, 3, 3, lambda d, x, y: 'sk3' if d < .4 and x < 16 else 'sk2')
    f.ell(32, 27 + b, 3, 3, lambda d, x, y: 'sk1' if x > 32 else 'sk2')
    # cou et tête
    f.r(21, 22 + b, 27, 25 + b, 'sk1'); f.row(22 + b, 21, 27, 'sk0'); f.r(21, 23 + b, 22, 25 + b, 'sk2')
    f.ell(24, 16 + b, 6, 7, lambda d, x, y: 'sk3' if d < .35 and x < 23 and y < 15 + b else 'sk1' if x > 27 else 'sk2')
    f.p(17, 17 + b, 'sk1'); f.p(31, 17 + b, 'sk0')                                # oreilles
    # visage
    f.row(15 + b, 20, 22, 'hr1'); f.row(15 + b, 26, 28, 'hr1')                    # sourcils
    f.r(21, 17 + b, 22, 17 + b, 'oeil'); f.r(26, 17 + b, 27, 17 + b, 'oeil'); f.p(21, 17 + b, 'blanc'); f.p(26, 17 + b, 'blanc')
    f.col(24, 18 + b, 19 + b, 'sk1'); f.p(25, 20 + b, 'sk1')
    f.row(21 + b, 23, 25, 'sk0'); f.row(22 + b, 22, 26, 'sk1')
    # cheveux courts
    for y in range(8, 15):
        w = {8: 3, 9: 5, 10: 6, 11: 6, 12: 7, 13: 7, 14: 7}[y]
        f.row(y + b, 24 - w, 24 + w, 'hr1')
    f.r(17, 14 + b, 18, 17 + b, 'hr1'); f.r(30, 14 + b, 31, 17 + b, 'hr0')
    f.row(14 + b, 19, 29, None)
    for x in range(19, 30, 2): f.p(x, 14 + b, 'hr1')
    f.row(9 + b, 21, 25, 'hr2'); f.r(19, 10 + b, 22, 11 + b, 'hr2'); f.r(27, 10 + b, 30, 13 + b, 'hr0')
    return f


def face_brasD(bob):   # bras armé (côté gauche de l'image)
    f = Px(FW, FH); b = bob
    for y in range(28, 41): f.row(y + b, 12, 15, 'sk2'); f.p(12, y + b, 'sk3' if y < 34 else 'sk2'); f.p(15, y + b, 'sk1')
    f.row(34 + b, 12, 15, 'sk1'); f.r(12, 41 + b, 15, 43 + b, 'sk2'); f.row(43 + b, 12, 15, 'sk1')
    return f


def face_brasG(bob):
    f = Px(FW, FH); b = bob
    for y in range(28, 41): f.row(y + b, 33, 36, 'sk1'); f.p(33, y + b, 'sk2')
    f.row(34 + b, 33, 36, 'sk0'); f.r(33, 41 + b, 36, 43 + b, 'sk1')
    return f


def face_arme(m, r, bob, fi):
    f = Px(FW, FH, r); b = bob; hx, hy = 13, 42 + b
    if m in ('glaive', 'epee'):
        n = 9 if m == 'glaive' else 15
        f.r(hx - 2, hy - 1, hx + 4, hy - 1, 'a0' if m == 'epee' else 'm1'); f.p(hx - 2, hy - 1, 'a1')
        for i in range(1, n + 1):
            y = hy - 1 - i; f.p(hx, y, 'm3'); f.p(hx + 1, y, 'm2'); f.p(hx + 2, y, 'm1')
        f.p(hx + 1, hy - 2 - n, 'm2'); f.r(hx, hy + 2, hx + 2, hy + 3, 'le1'); f.p(hx + 1, hy + 4, 'a0')
        eclat(f, hx + 1, hy - 6, fi, r)
    elif m == 'lance':
        for y in range(2 + b, 62): f.p(10, y, 'wd1' if y % 7 else 'wd0'); f.p(11, y, 'wd0')
        f.r(9, 4 + b, 12, 7 + b, 'm2'); f.r(10, 1 + b, 11, 3 + b, 'm3'); f.p(12, 6 + b, 'm1'); f.row(8 + b, 9, 12, 'a0')
        eclat(f, 10, 3 + b, fi, r)
    elif m == 'hache':
        for y in range(22 + b, 50 + b): f.p(10, y, 'wd1' if y % 5 else 'wd0'); f.p(11, y, 'wd0')
        cy = 25 + b
        for dy in range(-5, 6):
            w = 5 - abs(dy) // 2
            f.row(cy + dy, 12, 11 + w, 'm2'); f.row(cy + dy, 10 - w, 9, 'm2')
        f.col(16, cy - 5, cy + 5, 'm1'); f.col(5, cy - 5, cy + 5, 'm3'); f.r(9, cy - 2, 12, cy + 2, 'a0'); f.p(10, cy - 1, 'a1')
        eclat(f, 5, cy - 3, fi, r)
    elif m == 'arc':
        cy = 38 + b
        for dy in range(-18, 19):
            x = 9 - round(4 * math.cos(dy / 18 * math.pi / 2))
            f.p(x, cy + dy, 'wd1' if abs(dy) > 3 else 'le0'); f.p(x + 1, cy + dy, 'wd0' if abs(dy) < 16 else None)
        f.col(10, cy - 17, cy + 17, 'fl1'); f.p(5, cy - 18, 'm2'); f.p(5, cy + 18, 'm2')
        f.r(4, cy - 3, 6, cy + 3, 'c1')
        # carquois derrière l'épaule
        for i in range(3): f.col(13 + i * 2, 16 + b, 21 + b, 'c1'); f.p(13 + i * 2, 16 + b, 'c2')
        eclat(f, 5, cy - 12, fi, r)
    return f


def face_bouclier(m, r, bob, fi):
    f = Px(FW, FH, r); b = bob
    if m == 'parma':
        cx, cy = 37, 38 + b
        f.ell(cx, cy, 7, 7, lambda d, x, y: ('m3' if x < cx else 'm1') if d > .72 else 'wd2' if d < .5 and x < cx else 'wd1' if d < .5 else 'wd0')
        f.ell(cx, cy, 2, 2, lambda d, x, y: 'm3' if d < .3 else 'm1'); f.p(cx - 3, cy - 3, 'c1'); f.p(cx + 3, cy + 3, 'c1')
    elif m == 'scutum':
        x0, x1, y0, y1 = 31, 44, 25 + b, 51 + b
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): f.p(x, y, 'c2' if x < x0 + 3 else 'c0' if x > x1 - 3 else 'c1')
        for y in range(y0, y1 + 1): f.p(x0, y, 'm2'); f.p(x1, y, 'm0')
        f.row(y0, x0, x1, 'm3'); f.row(y1, x0, x1, 'm1')
        cx, cy = 37, 38 + b
        f.ell(cx, cy, 2, 2, lambda d, x, y: 'm3' if d < .3 else 'm1')
        for i in range(1, 6): f.p(cx - 2 - i, cy - i // 2, 'a1'); f.p(cx + 2 + i, cy - i // 2, 'a0')     # ailes
        f.line(cx, cy - 4, cx - 1, cy - 9, 'a1'); f.line(cx, cy + 4, cx + 1, cy + 9, 'a1')                # éclair
    else:
        cx, cy = 37, 37 + b
        f.ell(cx, cy, 10, 10, lambda d, x, y: ('m3' if x < cx else 'm0') if d > .78 else 'm3' if d < .25 and x < cx else 'm2' if x < cx + 2 else 'm1')
        f.ell(cx, cy, 5, 5, lambda d, x, y: 'c2' if d < .3 else 'c1')
        for k in range(8):
            a = k * math.pi / 4; f.p(cx + round(4 * math.cos(a)), cy + round(4 * math.sin(a)), 'a1')
        f.p(cx, cy, 'g')
    eclat(f, 33, 31 + b, fi, r)
    return f


def face_casque(m, r, bob, fi):
    f = Px(FW, FH, r); b = bob
    if m == 'cuir':
        for y in range(8, 16):
            w = {8: 3, 9: 5, 10: 6, 11: 7, 12: 7, 13: 7, 14: 7, 15: 7}[y]
            f.row(y + b, 24 - w, 24 + w, 'le1'); f.row(y + b, 26, 24 + w, 'le0')
        f.row(9 + b, 21, 23, 'le2'); f.p(19, 11 + b, 'le2'); f.col(24, 8 + b, 14 + b, 'le0')
        f.row(15 + b, 17, 31, 'm1'); f.row(15 + b, 17, 22, 'm2'); f.p(24, 15 + b, 'm3')
        f.r(17, 16 + b, 18, 21 + b, 'le1'); f.r(30, 16 + b, 31, 21 + b, 'le0')
    elif m == 'mirmillon':
        for y in range(7, 15):
            w = {7: 3, 8: 5, 9: 6, 10: 7, 11: 7, 12: 7, 13: 7, 14: 7}[y]
            f.row(y + b, 24 - w, 24 + w, 'm2'); f.row(y + b, 26, 24 + w, 'm1')
        f.row(8 + b, 21, 23, 'm3'); f.p(19, 10 + b, 'm3'); f.p(18, 11 + b, 'm3')
        f.row(15 + b, 14, 34, 'm1'); f.row(15 + b, 14, 22, 'm2'); f.row(16 + b, 14, 34, 'm0'); f.p(14, 15 + b, 'm3')     # large bord
        f.r(17, 16 + b, 18, 22 + b, 'm2'); f.r(30, 16 + b, 31, 22 + b, 'm1')                                            # protège-joues
        for y in range(1, 8):     # crête en aileron, vue de face : étroite
            f.row(y + b, 23, 25, 'c1'); f.p(23, y + b, 'c2'); f.p(25, y + b, 'c0')
        f.p(24, 0 + b, 'c2'); f.p(22, 5 + b, 'c1'); f.p(26, 5 + b, 'c0'); f.p(22, 6 + b, 'c1'); f.p(26, 6 + b, 'c0')
        f.r(23, 4 + b, 25, 7 + b, 'm1')
    else:
        for y in range(7, 24):
            w = {7: 3, 8: 5, 9: 6, 10: 7, 11: 7, 12: 8, 13: 8, 14: 8, 15: 8, 16: 8, 17: 8, 18: 8, 19: 8, 20: 8, 21: 7, 22: 7, 23: 6}[y]
            f.row(y + b, 24 - w, 24 + w, 'm2'); f.row(y + b, 27, 24 + w, 'm1'); f.p(24 + w, y + b, 'm0')
        f.row(8 + b, 21, 23, 'm3'); f.col(17, 11 + b, 21 + b, 'm3'); f.p(18, 10 + b, 'm3')
        f.r(19, 16 + b, 29, 17 + b, 'o'); f.r(23, 17 + b, 25, 23 + b, 'o'); f.col(24, 17 + b, 21 + b, 'm2')      # fente en T + nasal
        f.p(21, 16 + b, 'oeil'); f.p(27, 16 + b, 'oeil')
        f.row(12 + b, 16, 32, 'a0'); f.row(12 + b, 16, 20, 'a1')
        for y in range(1, 8):     # crête de crin, vue de face : haute et étroite qui s'évase
            w = 1 if y < 4 else 2
            f.row(y + b, 24 - w, 24 + w, 'c1'); f.p(24 - w, y + b, 'c2'); f.p(24 + w, y + b, 'c0')
        f.p(24, 0 + b, 'c2')
        f.r(23, 3 + b, 25, 7 + b, 'm1')
    eclat(f, 19, 10 + b, fi, r)
    return f


def face_armure(m, r, bob, fi):
    f = Px(FW, FH, r); b = bob
    if m == 'cuir':
        for y in range(25, 38):
            x0, x1 = (17, 31) if y < 31 else (18, 30)
            f.row(y + b, x0, x1, 'le1'); f.row(y + b, 25, x1, 'le0'); f.p(x0, y + b, 'le2')
        f.row(30 + b, 19, 29, 'le0'); f.col(24, 26 + b, 37 + b, 'le0')
        for x, y in ((19, 27), (29, 27), (19, 34), (29, 34), (24, 31)): f.p(x, y + b, 'm3')
        f.r(14, 25 + b, 18, 28 + b, 'le1'); f.r(30, 25 + b, 34, 28 + b, 'le0'); f.row(25 + b, 14, 18, 'le2')
        for x in range(18, 31, 3): f.r(x, 40 + b, x + 1, 43 + b, 'le1'); f.p(x + 1, 43 + b, 'le0')
        f.row(37 + b, 18, 30, 'c1')
    elif m == 'ecailles':
        for y in range(25, 40):
            x0, x1 = (15, 33) if y < 31 else (17, 31)
            for x in range(x0, x1 + 1):
                k = 'm2' if (x + (y // 2) % 2 * 1) % 2 == 0 else 'm1'
                if y % 2 == 0: k = 'm1' if x < 26 else 'm0'
                if x < 21 and y < 31 and y % 2: k = 'm3' if x % 2 == 0 else 'm2'
                f.p(x, y + b, k)
        f.row(38 + b, 17, 31, 'c1'); f.row(39 + b, 17, 31, 'c0'); f.r(23, 38 + b, 25, 39 + b, 'a1')
        f.row(25 + b, 20, 28, 'c1')
    else:
        for y in range(25, 39):
            x0, x1 = (16, 32) if y < 31 else (17, 31)
            f.row(y + b, x0, x1, 'm2'); f.row(y + b, 25, x1, 'm1'); f.p(x1, y + b, 'm0')
        f.row(25 + b, 17, 22, 'm3'); f.r(18, 27 + b, 22, 29 + b, 'm3'); f.r(26, 27 + b, 30, 29 + b, 'm2')
        f.row(30 + b, 18, 23, 'm1'); f.row(30 + b, 25, 30, 'm0'); f.col(24, 26 + b, 38 + b, 'm1')
        for yy in (32, 35):
            f.r(21, yy + b, 23, yy + 1 + b, 'm3'); f.r(25, yy + b, 27, yy + 1 + b, 'm2'); f.row(yy + 2 + b, 21, 23, 'm1'); f.row(yy + 2 + b, 25, 27, 'm0')
        f.row(38 + b, 17, 31, 'a0'); f.row(38 + b, 17, 21, 'a1')
        f.ell(16, 26 + b, 3, 2, lambda d, x, y: 'a1' if x < 16 else 'a0'); f.ell(32, 26 + b, 3, 2, lambda d, x, y: 'a0')
        for x in range(17, 32, 2): f.r(x, 39 + b, x + 1, 44 + b, 'c1'); f.p(x, 39 + b, 'c2'); f.p(x + 1, 44 + b, 'c0')
    eclat(f, 19, 28 + b, fi, r)
    return f


def face_amulette(m, r, bob, fi):
    f = Px(FW, FH, r); b = bob
    f.line(21, 23 + b, 24, 27 + b, 'a0'); f.line(27, 23 + b, 24, 27 + b, 'a0')
    f.ell(24, 29 + b, 1.5, 1.5, lambda d, x, y: 'm3' if d > .5 else 'g'); f.p(24, 29 + b, 'g')
    if r >= 2: f.p(23, 28 + b, 'blanc')
    eclat(f, 26, 28 + b, fi, r)
    return f


def face_cape(m, r, bob, fi, avant):
    """arrière : le pan visible de chaque côté du corps ; avant : agrafe, crinière et pattes."""
    f = Px(FW, FH, r); b = bob; ond = fi % 2
    if not avant:
        bas = 47 if m == 'courte' else 59 if m == 'longue' else 52
        cP = ('c2', 'c1', 'c0') if m != 'lion' else ('p2', 'p1', 'p0')
        for y in range(24 + b, bas):
            t = (y - 24 - b) / max(1, bas - 24); w = round(17 + 6 * t)
            x0, x1 = 24 - w + (ond if y > 40 else 0), 24 + w - 1 + (ond if y > 40 else 0)
            f.row(y, x0, x1, cP[1]); f.row(y, x0, x0 + 1, cP[0]); f.row(y, x1 - 1, x1, cP[2])
            if y % 4 == 0 and y > 30: f.p(x0 + 3, y, cP[2]); f.p(x1 - 3, y, cP[2])
        if m == 'lion':
            for i in range(5): f.p(24 + 6 + ond, bas + i, 'p1')
    else:
        if m == 'lion':
            for y in range(20, 27):     # crinière autour du cou et des épaules
                w = {20: 7, 21: 9, 22: 10, 23: 11, 24: 11, 25: 10, 26: 9}[y]
                for x in range(24 - w, 24 + w + 1):
                    if abs(x - 24) > 3 or y > 24: f.p(x, y + b, 'n1' if (x + y) % 3 else 'n0')
            for x0 in (14, 31):          # pattes avant
                f.r(x0, 27 + b, x0 + 3, 33 + b, 'p1'); f.p(x0, 27 + b, 'p2'); f.row(33 + b, x0, x0 + 3, 'p0')
                for k in range(4): f.p(x0 + k, 34 + b, 'blanc' if r == 4 else 'p2' if k % 2 else 'p0')
        else:
            f.ell(16, 26 + b, 2, 2, lambda d, x, y: 'a1' if d < .6 else 'a0'); f.ell(32, 26 + b, 2, 2, lambda d, x, y: 'a1' if d < .6 else 'a0')
            f.p(16, 26 + b, 'g'); f.p(32, 26 + b, 'g')
        eclat(f, 15, 25 + b, fi, r)
    return f


# =====================================================================  VUE DE PROFIL (combat, 92×64, tourné vers la droite)
PW, PH = 92, 64
PDX = {0: 0, 1: -2, 2: 4, 3: 5, 4: 1}; PBOB = {0: 0, 1: 1, 2: 1, 3: 1, 4: 0}


def miroir_place(im, fi):
    """calque de face (48×64) → retourné et placé dans l'image de profil"""
    c = Image.new('RGBA', (PW, PH)); c.alpha_composite(ImageOps.mirror(im), (4 + PDX[fi], 0)); return c


def profil_attaque(m, r, fi):
    f = Px(PW, PH, r); b = PBOB[fi]
    sx, sy = 4 + PDX[fi] + 32, 29 + b                      # épaule du bras armé
    if m == 'arc':
        reach = {0: 8, 1: 9, 2: 10, 3: 10, 4: 6}[fi]
    else:
        reach = {0: 6, 1: 2, 2: 12, 3: 14, 4: 8}[fi]
    f.r(sx, sy, sx + reach, sy + 3, 'sk2'); f.row(sy + 3, sx, sx + reach, 'sk1'); f.row(sy, sx, sx + reach, 'sk3')
    hx, hy = sx + reach, sy + 1
    f.r(hx, sy - 1, hx + 2, sy + 4, 'sk2'); f.col(hx + 2, sy - 1, sy + 4, 'sk1')
    tip = None
    if m == 'poing':
        tip = (hx + 3, hy + 1)
    elif m in ('glaive', 'epee'):
        n = 10 if m == 'glaive' else 15
        ang = {0: -60, 1: -140, 2: 0, 3: 0, 4: -35}[fi]
        a = math.radians(ang); dx, dy = math.cos(a), math.sin(a)
        gx, gy = hx + 1, hy + 1
        f.line(gx - dy * 3, gy + dx * 3, gx + dy * 3, gy - dx * 3, 'a0' if m == 'epee' else 'm1')
        f.line(gx - dx * 3, gy - dy * 3, gx - dx * 1, gy - dy * 1, 'le1')
        for i in range(1, n + 1):
            x, y = gx + dx * i, gy + dy * i
            f.p(x, y, 'm3'); f.p(x - dy, y + dx, 'm1' if i < n else None)
        tip = (gx + dx * (n + 1), gy + dy * (n + 1))
    elif m == 'hache':
        ang = {0: -70, 1: -150, 2: -10, 3: 15, 4: -45}[fi]
        a = math.radians(ang); dx, dy = math.cos(a), math.sin(a); gx, gy = hx + 1, hy + 1
        for i in range(-3, 13): f.p(gx + dx * i, gy + dy * i, 'wd1'); f.p(gx + dx * i - dy * .6, gy + dy * i + dx * .6, 'wd0')
        cx, cy = gx + dx * 11, gy + dy * 11
        for t in range(-5, 6):
            w = 4 - abs(t) // 2
            for k in range(1, w + 1):
                for sgn in (1, -1):
                    f.p(cx + dx * t + (-dy) * k * sgn, cy + dy * t + dx * k * sgn, 'm2' if sgn > 0 else 'm1')
        f.p(cx, cy, 'a0'); tip = (cx + dx * 2, cy + dy * 2)
    elif m == 'lance':
        back, front = {0: (22, 18), 1: (28, 14), 2: (16, 26), 3: (14, 28), 4: (20, 20)}[fi]
        f.row(hy, hx - back, hx + front, 'wd1'); f.row(hy + 1, hx - back, hx + front, 'wd0')
        tx = hx + front
        for i in range(6):
            h = (6 - i) // 2; f.col(tx + i, hy - h + 1, hy + h, 'm2' if i < 3 else 'm3')
        f.row(hy, tx, tx + 5, 'm3'); f.r(tx - 1, hy - 1, tx, hy + 2, 'a0'); tip = (tx + 6, hy)
    elif m == 'arc':
        bx, by = hx + 2, hy + 1
        for dy in range(-14, 15):
            x = bx + round(3.5 * math.cos(dy / 14 * math.pi / 2)); f.p(x, by + dy, 'wd1' if abs(dy) > 2 else 'le0'); f.p(x - 1, by + dy, 'wd0' if abs(dy) < 13 else None)
        f.p(bx, by - 14, 'm2'); f.p(bx, by + 14, 'm2')
        pull = {0: 0, 1: 9, 2: 0, 3: 0, 4: 0}[fi]
        f.line(bx, by - 13, bx - pull, by, 'fl1'); f.line(bx - pull, by, bx, by + 13, 'fl1')
        if fi in (0, 1):   # flèche encochée
            f.row(by, bx - pull, bx + 6, 'wd2'); f.p(bx + 7, by, 'm3'); f.p(bx + 6, by - 1, 'm2'); f.p(bx + 6, by + 1, 'm2')
            f.p(bx - pull, by - 1, 'c2'); f.p(bx - pull, by + 1, 'c1')
        elif fi in (2, 3):  # flèche en vol
            ax = {2: 62, 3: 80}[fi]
            f.row(by, ax - 10, ax, 'wd2'); f.p(ax + 1, by, 'm3'); f.p(ax, by - 1, 'm2'); f.p(ax, by + 1, 'm2'); f.p(ax - 10, by - 1, 'c2'); f.p(ax - 10, by + 1, 'c1')
            tip = (ax + 2, by)
    im = f.img()
    if fi == 2 and m != 'arc':   # traits de vitesse
        g = Px(PW, PH, r)
        for k, yy in enumerate((22, 32, 42)): g.row(yy + b, PDX[fi] - 2 + k * 2, PDX[fi] + 6 + k * 2, 'blanc')
        im.alpha_composite(g.img(contour=False))
    if fi == 3 and tip:
        g = Px(PW, PH, r); cx, cy = min(tip[0] + 3, 88), tip[1]
        for a in range(0, 360, 45):
            rr = 5 if a % 90 == 0 else 3
            g.line(cx, cy, cx + round(rr * math.cos(math.radians(a))), cy + round(rr * math.sin(math.radians(a))), (255, 246, 200) if r < 3 else 'a1')
        g.p(cx, cy, 'blanc'); im.alpha_composite(g.img(contour=False))
    return im


# =====================================================================  ICÔNES 16×16
def icone(slot, m, r):
    f = Px(16, 16, r)
    if slot == 'arme':
        if m in ('glaive', 'epee'):
            n = 8 if m == 'glaive' else 11
            for i in range(n): f.p(3 + i, 12 - i, 'm3'); f.p(4 + i, 12 - i, 'm1'); f.p(4 + i, 13 - i, 'm2')
            f.line(1, 11, 5, 15, 'a0' if m == 'epee' else 'm1'); f.line(1, 14, 2, 13, 'le1'); f.p(0, 15, 'a0')
        elif m == 'lance':
            f.line(1, 14, 12, 3, 'wd1'); f.line(2, 14, 13, 3, 'wd0')
            f.r(12, 1, 14, 3, 'm2'); f.p(15, 0, 'm3'); f.p(14, 1, 'm3'); f.p(11, 4, 'a0'); f.p(12, 4, 'a0')
        elif m == 'hache':
            f.line(3, 14, 10, 4, 'wd1'); f.line(4, 14, 11, 4, 'wd0')
            f.ell(7, 4, 2.6, 3.4, lambda d, x, y: 'm3' if x < 7 else 'm2'); f.ell(14, 6, 2.2, 3.4, lambda d, x, y: 'm1')
            f.r(9, 4, 11, 6, 'a0')
        else:
            for dy in range(-7, 8):
                x = 3 + round(6 * math.cos(dy / 7 * math.pi / 2)); f.p(x, 8 + dy, 'wd1' if abs(dy) > 1 else 'le0'); f.p(x + 1, 8 + dy, 'wd0' if abs(dy) < 6 else None)
            f.col(3, 1, 15, 'fl1'); f.p(3, 1, 'm2'); f.p(3, 15, 'm2')
            f.row(8, 3, 13, 'wd2'); f.p(14, 8, 'm3'); f.p(13, 7, 'm2'); f.p(13, 9, 'm2'); f.p(3, 7, 'c2'); f.p(3, 9, 'c1'); f.p(4, 7, 'c2'); f.p(4, 9, 'c1')
    elif slot == 'bouclier':
        if m == 'scutum':
            f.r(3, 1, 12, 14, 'c1'); f.col(3, 1, 14, 'm3'); f.col(12, 1, 14, 'm0'); f.row(1, 3, 12, 'm3'); f.row(14, 3, 12, 'm1')
            f.ell(7.5, 7.5, 1.6, 1.6, lambda d, x, y: 'm3'); f.row(7, 4, 6, 'a1'); f.row(7, 9, 11, 'a1')
        else:
            R = 6 if m == 'parma' else 7
            f.ell(7.5, 7.5, R, R, lambda d, x, y: ('m3' if x < 8 else 'm1') if d > .7 else ('wd1' if m == 'parma' else 'm2') if x < 9 else ('wd0' if m == 'parma' else 'm1'))
            f.ell(7.5, 7.5, 2, 2, lambda d, x, y: 'c1' if m == 'hoplon' else 'm3'); f.p(7, 7, 'g' if m == 'hoplon' else 'm3')
    elif slot == 'casque':
        if m == 'cuir':
            f.ell(8, 9, 6, 5.5, lambda d, x, y: 'le2' if x < 7 and y < 8 else 'le1' if x < 10 else 'le0'); f.r(2, 10, 13, 15, None)
            f.row(10, 2, 13, 'm2'); f.r(3, 11, 4, 14, 'le1'); f.r(11, 11, 12, 14, 'le0')
        elif m == 'mirmillon':
            f.ell(8, 9, 5, 4.5, lambda d, x, y: 'm3' if x < 7 and y < 8 else 'm2' if x < 10 else 'm1'); f.r(2, 10, 13, 15, None)
            f.row(10, 1, 14, 'm1'); f.row(11, 1, 14, 'm0'); f.r(4, 12, 5, 14, 'm2'); f.r(11, 12, 12, 14, 'm1')
            for x in range(4, 12): f.col(x, 2 + abs(x - 8) // 2, 4, 'c1'); f.p(x, 2 + abs(x - 8) // 2, 'c2')
        else:
            f.ell(8, 9, 5.5, 6, lambda d, x, y: 'm3' if x < 7 and y < 8 else 'm2' if x < 10 else 'm1')
            f.row(10, 5, 11, 'o'); f.col(8, 10, 14, 'o'); f.col(8, 11, 12, 'm2')
            for x in range(3, 13): f.col(x, 1 + abs(x - 8) // 2, 3, 'c1'); f.p(x, 1 + abs(x - 8) // 2, 'c2')
    elif slot == 'armure':
        def torse(k, ks):
            for y in range(2, 15):
                x0, x1 = (1, 14) if y < 6 else (3, 12)
                f.row(y, x0, x1, k); f.row(y, 9 if y >= 6 else 11, x1, ks)
            f.r(6, 2, 9, 3, None); f.p(5, 2, None); f.p(10, 2, None)
        if m == 'cuir':
            torse('le1', 'le0'); f.row(4, 1, 5, 'le2')
            for x, y in ((5, 7), (10, 7), (5, 11), (10, 11)): f.p(x, y, 'm3')
            f.row(13, 3, 12, 'c1')
        elif m == 'ecailles':
            torse('m2', 'm1')
            for y in range(3, 15):
                for x in range(1, 15):
                    if f.a[y][x] and y % 2 == 0: f.p(x, y, 'm1' if x < 9 else 'm0')
            f.row(13, 3, 12, 'c1')
        else:
            torse('m2', 'm1'); f.r(4, 6, 6, 8, 'm3'); f.col(8, 6, 12, 'm1'); f.r(5, 10, 6, 11, 'm3'); f.r(9, 10, 10, 11, 'm0')
            f.row(4, 1, 4, 'a1'); f.row(4, 11, 14, 'a0'); f.row(13, 3, 12, 'a0')
            for x in range(3, 13, 2): f.col(x, 14, 15, 'c1')
    elif slot == 'cape':
        if m == 'lion':
            f.ell(8, 10, 6, 5, lambda d, x, y: 'p1' if x < 10 else 'p0'); f.ell(8, 5, 4, 4, lambda d, x, y: 'n1' if d > .5 else 'p2')
            f.p(6, 4, 'o'); f.p(10, 4, 'o'); f.p(8, 6, 'o')
        else:
            bas = 12 if m == 'courte' else 15
            for y in range(2, bas + 1):
                w = 3 + (y - 2) * 5 // 13; f.row(y, 8 - w, 7 + w, 'c1'); f.p(8 - w, y, 'c2'); f.p(7 + w, y, 'c0')
                if y > 5: f.p(6, y, 'c0'); f.p(9, y, 'c2')
            f.row(2, 4, 11, 'a0'); f.p(4, 2, 'g'); f.p(11, 2, 'g')
    else:
        f.line(3, 1, 8, 8, 'a0'); f.line(12, 1, 8, 8, 'a0')
        f.ell(8, 11, 3.5, 3.5, lambda d, x, y: 'm3' if d > .55 and x < 8 else 'm1' if d > .55 else 'g'); f.p(7, 10, 'blanc')
    return f.img()


# =====================================================================  ASSEMBLAGE DES PLANCHES
def planche(rows, w, h, n):
    sh = Image.new('RGBA', (w * n, h * len(rows))); idx = {}
    for i, (k, frames) in enumerate(rows):
        idx[k] = i
        for j, im in enumerate(frames): sh.alpha_composite(im, (j * w, i * h))
    return sh, idx


ITEMS = [(s, m, r) for s, L in MODELES.items() for m, _ in L for r in range(5)]

# --- dos
D = [dos_pose(i) for i in range(4)]
rows = [('corps', [dos_corps(q).img() for q in D]), ('bras', [dos_bras(q).img() for q in D])]
FN = {'arme': dos_arme, 'bouclier': dos_bouclier, 'casque': dos_casque, 'armure': dos_armure, 'cape': dos_cape}
for s, m, r in ITEMS:
    if s in FN: rows.append((f'{s}.{m}.{r}', [FN[s](m, r, q).img() for q in D]))
dos, idos = planche(rows, DW, DH, 4)

# --- face
rows = [('corps', [face_corps(b).img() for b in (0, 1)]), ('brasD', [face_brasD(b).img() for b in (0, 1)]), ('brasG', [face_brasG(b).img() for b in (0, 1)])]
FF = {'arme': face_arme, 'bouclier': face_bouclier, 'casque': face_casque, 'armure': face_armure, 'amulette': face_amulette}
for s, m, r in ITEMS:
    if s == 'cape':
        rows.append((f'cape.{m}.{r}', [face_cape(m, r, b, b, False).img() for b in (0, 1)]))
        rows.append((f'cape.{m}.{r}.av', [face_cape(m, r, b, b, True).img() for b in (0, 1)]))
    else:
        rows.append((f'{s}.{m}.{r}', [FF[s](m, r, b, b).img() for b in (0, 1)]))
face, iface = planche(rows, FW, FH, 2)

# --- profil : calques de face retournés (sans le bras armé ni l'arme) + bras d'attaque
frow = dict(rows)
prow = []
for k, fr in rows:
    if k == 'brasD' or k.startswith('arme.'): continue
    prow.append((k, [miroir_place(fr[PBOB[i]], i) for i in range(5)]))
for m in ['poing'] + [m for m, _ in MODELES['arme']]:
    for r in (range(5) if m != 'poing' else [0]):
        prow.append((f'atk.{m}.{r}' if m != 'poing' else 'atk.poing', [profil_attaque(m, r, i) for i in range(5)]))
profil, iprofil = planche(prow, PW, PH, 5)

# --- icônes
L = [(s, m) for s, l in MODELES.items() for m, _ in l]
ico = Image.new('RGBA', (16 * 5, 16 * len(L)))
for i, (s, m) in enumerate(L):
    for r in range(5): ico.alpha_composite(icone(s, m, r), (r * 16, i * 16))

dos.save(f'{OUT}/dos.png'); face.save(f'{OUT}/face.png'); profil.save(f'{OUT}/profil.png'); ico.save(f'{OUT}/icones.png')
meta = {
 'dos': {'w': DW, 'h': DH, 'n': 4, 'rows': idos, 'ordre': ['corps', 'armure', 'cape', 'bras', 'casque', 'arme', 'bouclier']},
 'face': {'w': FW, 'h': FH, 'n': 2, 'rows': iface, 'ordre': ['cape', 'corps', 'armure', 'amulette', 'brasG', 'brasD', 'cape+', 'arme', 'bouclier', 'casque']},
 'profil': {'w': PW, 'h': PH, 'n': 5, 'rows': iprofil, 'ordre': ['cape', 'corps', 'armure', 'amulette', 'brasG', 'bouclier', 'casque', 'cape+', 'attaque']},
 'icones': {'t': 16, 'rows': {f'{s}.{m}': i for i, (s, m) in enumerate(L)}},
 'modeles': {s: [[m, n] for m, n in l] for s, l in MODELES.items()},
}
json.dump(meta, open(f'{OUT}/heros.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('dos', dos.size, 'face', face.size, 'profil', profil.size, 'icônes', ico.size)
