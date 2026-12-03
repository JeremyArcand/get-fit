from sprites import S, P, shade_round
from PIL import Image
import math

P.update({
 'fur': (122, 82, 50), 'furS': (84, 54, 32), 'furH': (164, 116, 74), 'hoof': (40, 30, 24),
 'boar': (86, 60, 50), 'boarS': (56, 38, 32), 'boarH': (124, 92, 76), 'tusk': (244, 236, 214), 'white': (255, 255, 255), 'eyeR': (255, 60, 40),
 'lion': (214, 160, 70), 'lionS': (166, 112, 40), 'lionH': (240, 196, 110), 'mane': (170, 86, 34), 'maneS': (120, 56, 22), 'maneH': (212, 120, 50),
 'cyc': (150, 168, 120), 'cycS': (108, 124, 84), 'cycH': (186, 202, 150), 'eyeW': (250, 246, 230), 'eyeB': (40, 110, 180),
 'bronze': (184, 121, 46), 'bronzeS': (122, 74, 30), 'bronzeH': (232, 176, 82), 'glowO': (255, 160, 40), 'glowY': (255, 236, 120),
 'mino': (110, 66, 44), 'minoS': (74, 42, 28), 'minoH': (150, 96, 64), 'horn': (232, 220, 190), 'hornS': (170, 156, 124),
 'med': (150, 190, 150), 'medS': (100, 140, 104), 'medH': (196, 226, 190), 'snake': (70, 150, 70), 'snakeS': (40, 100, 44), 'snakeH': (130, 200, 100),
 'dog': (70, 64, 84), 'dogS': (42, 38, 54), 'dogH': (112, 104, 132), 'mouth': (90, 20, 24), 'snout': (196, 136, 128), 'snoutH': (226, 172, 162), 'spike': (196, 200, 206), 'lava': (255, 110, 30),
 'cloth2': (150, 60, 40), 'cloth2S': (104, 40, 26), 'gold': (224, 172, 50), 'goldS': (160, 110, 28), 'goldH': (252, 224, 120),
})

class SO(S):
    def __init__(s, w, h, oy):
        super().__init__(w, h + oy); s.oy = oy
    def _p(s, pts): return [(x, y + s.oy) for x, y in pts]
    def rect(s, x0, y0, x1, y1, k): super().rect(x0, y0 + s.oy, x1, y1 + s.oy, k)
    def ell(s, x0, y0, x1, y1, k): super().ell(x0, y0 + s.oy, x1, y1 + s.oy, k)
    def poly(s, pts, k): super().poly(s._p(pts), k)
    def line(s, pts, k, w=1): super().line(s._p(pts), k, w)
    def px(s, x, y, k): super().px(x, y + s.oy, k)

def leg(s, x, y, h, k, ks, w=3):
    s.rect(x, y, x + w, y + h, k); s.rect(x + w, y, x + w, y + h, ks)

def satyre():
    s = SO(56, 68, 4)
    # pattes de bouc (digitigrades)
    for x in (22, 31):
        s.poly([(x, 40), (x + 7, 40), (x + 8, 50), (x + 4, 58), (x + 6, 64), (x + 1, 64), (x - 1, 56), (x + 2, 50)], 'fur')
        s.line([(x + 6, 41), (x + 7, 50)], 'furS'); s.rect(x, 63, x + 6, 65, 'hoof')
    s.ell(19, 34, 41, 46, 'fur'); s.ell(21, 35, 39, 42, 'furH')
    # torse
    s.poly([(20, 20), (38, 20), (40, 38), (18, 38)], 'skin'); s.poly([(33, 20), (38, 20), (40, 38), (35, 38)], 'skinS')
    s.line([(29, 24), (29, 34)], 'skinS'); s.line([(24, 27), (27, 27)], 'skinS')
    # bras et flûte de Pan
    s.rect(14, 24, 20, 28, 'skin'); s.rect(10, 22, 14, 26, 'skin')
    for i in range(5): s.rect(4 + i * 2, 18 + i, 5 + i * 2, 30, 'wood' if i % 2 else 'woodH')
    s.rect(4, 26, 13, 27, 'leatherS')
    s.rect(38, 24, 42, 36, 'skin'); s.rect(41, 24, 42, 36, 'skinS')
    # tête
    shade_round(s, 28, 13, 7, 'skin', 'skinS', 'skinH')
    s.poly([(21, 15), (27, 22), (33, 15), (29, 19)], 'furS')  # barbe
    s.px(24, 12, 'eye'); s.px(25, 12, 'eye'); s.line([(22, 10), (26, 9)], 'furS')
    s.rect(20, 14, 21, 15, 'skinS')
    # oreilles et cornes recourbées
    s.poly([(34, 11), (40, 9), (36, 14)], 'skin')
    for i in range(10):
        a = math.radians(200 + i * 22); s.rect(int(31 + 4 * math.cos(a)) + i // 3, int(5 + 4 * math.sin(a)) - i // 4, int(31 + 4 * math.cos(a)) + i // 3 + 1, int(5 + 4 * math.sin(a)) - i // 4 + 1, 'hornS' if i > 6 else 'horn')
    s.rect(22, 5, 30, 8, 'furS'); s.rect(22, 4, 27, 5, 'fur')
    s.outline(); return s

def sanglier():
    s = S(96, 64)
    s.line([(86, 26), (91, 22), (90, 17), (93, 15)], 'boarS', 2)
    s.poly([(28, 16), (44, 7), (62, 10), (78, 18), (88, 28), (86, 44), (76, 48), (36, 48), (28, 40)], 'boar')
    s.poly([(30, 34), (86, 36), (86, 44), (76, 48), (36, 48), (28, 40)], 'boarS')
    s.poly([(34, 14), (44, 9), (62, 12), (76, 19), (60, 17), (44, 14)], 'boarH')
    for x in range(30, 76, 4): s.poly([(x, 13 - max(0, 6 - abs(x - 46) // 4)), (x + 2, 3 + abs(x - 46) // 5), (x + 4, 14 - max(0, 6 - abs(x - 46) // 4))], 'boarS')
    for x in (36, 44, 70, 78):
        s.rect(x, 44, x + 4, 57, 'boar'); s.rect(x + 3, 44, x + 4, 57, 'boarS'); s.rect(x - 1, 57, x + 5, 60, 'hoof')
    s.poly([(34, 16), (22, 20), (12, 27), (5, 33), (5, 42), (12, 45), (26, 45), (34, 42)], 'boar')
    s.poly([(30, 18), (20, 22), (12, 28), (22, 26), (30, 24)], 'boarH')
    s.poly([(5, 40), (12, 45), (26, 45), (34, 42), (24, 41)], 'boarS')
    s.ell(0, 33, 7, 44, 'snout'); s.ell(1, 34, 5, 40, 'snoutH'); s.px(2, 38, 'out'); s.px(4, 38, 'out')
    s.poly([(24, 19), (27, 7), (32, 17)], 'boar'); s.poly([(26, 17), (27, 11), (30, 17)], 'snout')
    s.rect(17, 27, 19, 28, 'out'); s.px(17, 27, 'eyeR')
    s.line([(13, 45), (9, 41), (8, 36), (10, 31)], 'tusk', 2); s.px(10, 30, 'white')
    s.line([(19, 45), (16, 41), (16, 37)], 'tusk', 2)
    s.outline(); return s

def lion():
    s = S(96, 68)
    s.ell(30, 18, 88, 54, 'lion'); s.ell(32, 20, 84, 38, 'lionH'); s.ell(34, 40, 88, 56, 'lionS')
    for x in (38, 50, 72, 82): leg(s, x, 46, 16, 'lion', 'lionS', 6); s.rect(x - 1, 60, x + 7, 63, 'lionS')
    s.line([(86, 30), (93, 22), (94, 12)], 'lion', 3); s.ell(90, 6, 96, 14, 'mane')
    # crinière
    for i in range(16):
        a = math.radians(90 + i * 22.5); r = 18 + (i % 2) * 3
        s.ell(int(26 + r * math.cos(a)) - 6, int(30 + r * math.sin(a)) - 6, int(26 + r * math.cos(a)) + 6, int(30 + r * math.sin(a)) + 6, 'maneS' if i % 3 == 0 else 'mane')
    s.ell(10, 14, 42, 48, 'mane'); s.ell(13, 16, 36, 36, 'maneH')
    shade_round(s, 22, 32, 10, 'lion', 'lionS', 'lionH')
    s.ell(8, 32, 20, 42, 'lionH'); s.rect(9, 33, 12, 35, 'out'); s.line([(10, 41), (18, 41)], 'maneS')
    s.rect(16, 27, 18, 28, 'glowY'); s.px(16, 27, 'glowO'); s.rect(24, 27, 26, 28, 'glowY')
    for (x, y) in ((14, 42), (17, 43)): s.px(x, y, 'tusk')
    s.outline(); return s

def cyclope():
    s = S(64, 84)
    for x in (20, 34): leg(s, x, 54, 24, 'cyc', 'cycS', 8); s.rect(x - 1, 77, x + 9, 80, 'cycS')
    s.poly([(17, 50), (47, 50), (50, 62), (14, 62)], 'leather'); s.poly([(40, 50), (47, 50), (50, 62), (43, 62)], 'leatherS')
    s.ell(12, 22, 52, 56, 'cyc'); s.ell(14, 24, 40, 44, 'cycH'); s.ell(30, 32, 52, 56, 'cycS')
    s.line([(32, 30), (32, 48)], 'cycS'); s.line([(20, 36), (28, 38)], 'cycS')
    # bras + massue
    s.rect(4, 26, 13, 50, 'cyc'); s.rect(4, 26, 6, 50, 'cycH')
    s.poly([(2, 48), (8, 48), (12, 8), (4, 6)], 'wood'); shade_round(s, 7, 8, 6, 'wood', 'woodS', 'woodH')
    for (x, y) in ((3, 6), (11, 4), (6, 2)): s.px(x, y, 'spike')
    s.rect(51, 28, 58, 52, 'cyc'); s.rect(56, 28, 58, 52, 'cycS')
    # tête et œil unique
    shade_round(s, 32, 16, 11, 'cyc', 'cycS', 'cycH')
    s.ell(23, 9, 37, 21, 'eyeW'); s.ell(26, 11, 34, 19, 'eyeB'); s.ell(28, 13, 32, 17, 'out'); s.px(28, 13, 'white')
    s.line([(22, 7), (38, 7)], 'cycS', 2); s.line([(25, 24), (35, 24)], 'cycS')
    for x in (27, 31): s.rect(x, 24, x + 1, 26, 'tusk')
    s.outline(); return s

def talos():
    s = S(64, 86)
    for x in (18, 36): s.rect(x, 54, x + 10, 80, 'bronze'); s.rect(x + 8, 54, x + 10, 80, 'bronzeS'); s.rect(x, 54, x + 1, 80, 'bronzeH'); s.rect(x - 2, 78, x + 12, 83, 'bronzeS'); s.rect(x, 64, x + 10, 66, 'bronzeS')
    s.rect(14, 22, 50, 56, 'bronze'); s.rect(42, 22, 50, 56, 'bronzeS'); s.rect(14, 22, 17, 55, 'bronzeH')
    s.rect(14, 46, 50, 50, 'bronzeS')
    for (x, y) in ((18, 26), (46, 26), (18, 42), (46, 42), (32, 26)): s.px(x, y, 'bronzeH'); s.px(x + 1, y + 1, 'bronzeS')
    s.ell(26, 30, 38, 42, 'bronzeS'); s.ell(28, 32, 36, 40, 'glowO'); s.ell(30, 34, 34, 38, 'glowY')
    for side, x in ((-1, 4), (1, 52)):
        s.rect(x, 24, x + 8, 56, 'bronze'); s.rect(x + 6 if side > 0 else x, 24, x + 8 if side > 0 else x + 2, 56, 'bronzeS' if side > 0 else 'bronzeH')
        s.rect(x - 1, 20, x + 9, 27, 'bronzeS'); s.rect(x - 1, 54, x + 9, 60, 'bronze')
    s.rect(22, 4, 42, 22, 'bronze'); s.rect(38, 4, 42, 22, 'bronzeS'); s.rect(22, 4, 24, 21, 'bronzeH')
    s.rect(24, 11, 40, 14, 'out'); s.rect(25, 12, 39, 13, 'glowO'); s.px(28, 12, 'glowY'); s.px(29, 12, 'glowY')
    s.rect(27, 0, 37, 4, 'bronzeS'); s.rect(30, 17, 34, 19, 'bronzeS')
    s.outline(); return s

def minotaure():
    s = SO(84, 90, 10)
    for x in (28, 46): leg(s, x, 58, 22, 'mino', 'minoS', 9); s.rect(x - 1, 79, x + 10, 84, 'hoof')
    s.poly([(25, 54), (59, 54), (62, 66), (22, 66)], 'cloth2'); s.poly([(50, 54), (59, 54), (62, 66), (53, 66)], 'cloth2S'); s.rect(25, 53, 59, 55, 'gold')
    s.poly([(18, 26), (66, 26), (60, 56), (24, 56)], 'mino'); s.poly([(20, 28), (44, 28), (40, 46), (24, 46)], 'minoH'); s.poly([(50, 28), (66, 26), (60, 56), (48, 56)], 'minoS')
    s.line([(42, 30), (42, 50)], 'minoS'); s.line([(30, 38), (38, 38)], 'minoS'); s.line([(46, 38), (54, 38)], 'minoS')
    s.rect(8, 28, 19, 54, 'mino'); s.rect(8, 28, 10, 54, 'minoH'); s.rect(65, 28, 76, 54, 'mino'); s.rect(73, 28, 76, 54, 'minoS')
    # hache double (labrys)
    s.rect(4, 10, 7, 80, 'wood'); s.rect(4, 10, 4, 80, 'woodH')
    s.poly([(6, 14), (-2, 6), (-2, 26)], 'steel'); s.poly([(6, 14), (16, 4), (16, 26)], 'steel'); s.line([(15, 5), (15, 25)], 'steelH'); s.rect(3, 12, 8, 17, 'gold')
    # tête de taureau
    s.ell(26, 6, 52, 30, 'mino'); s.ell(28, 8, 42, 20, 'minoH'); s.ell(22, 18, 38, 32, 'minoH')
    s.rect(25, 24, 27, 26, 'out'); s.rect(32, 24, 34, 26, 'out'); s.ell(26, 28, 34, 35, 'gold'); s.ell(28, 30, 32, 33, 'minoH')
    s.rect(30, 13, 32, 15, 'eyeR'); s.rect(40, 13, 42, 15, 'eyeR')
    s.poly([(26, 10), (16, 6), (12, -2), (20, 2), (28, 6)], 'horn'); s.poly([(48, 8), (58, 2), (62, -6), (60, 4), (52, 12)], 'horn')
    s.line([(16, 6), (12, -2)], 'hornS'); s.line([(58, 2), (62, -6)], 'hornS')
    s.poly([(50, 14), (56, 12), (54, 18)], 'mino')
    s.outline(); return s

def meduse():
    s = S(72, 80)
    # queue de serpent
    s.poly([(26, 44), (46, 44), (52, 60), (66, 66), (68, 74), (40, 76), (24, 70), (22, 56)], 'snake')
    s.poly([(30, 60), (52, 60), (66, 66), (40, 72), (26, 68)], 'snakeS')
    for x in range(28, 64, 5): s.line([(x, 62), (x + 3, 70)], 'snakeH')
    s.poly([(28, 48), (40, 48), (38, 70), (30, 70)], 'medH')
    s.ell(60, 70, 72, 78, 'snake')
    # torse
    s.poly([(24, 26), (44, 26), (46, 46), (22, 46)], 'med'); s.poly([(38, 26), (44, 26), (46, 46), (40, 46)], 'medS')
    s.poly([(24, 34), (44, 34), (44, 40), (24, 40)], 'gold'); s.line([(24, 36), (44, 36)], 'goldS')
    s.rect(14, 28, 24, 32, 'med'); s.rect(8, 22, 14, 30, 'med')
    s.rect(44, 28, 50, 44, 'med'); s.rect(48, 28, 50, 44, 'medS')
    # tête
    shade_round(s, 32, 17, 8, 'med', 'medS', 'medH')
    s.rect(26, 15, 28, 16, 'glowY'); s.rect(32, 15, 34, 16, 'glowY'); s.line([(28, 22), (32, 22)], 'medS')
    # cheveux serpents
    for i, (dx, dy, k) in enumerate(((-12, -6, 0), (-8, -12, 1), (-2, -14, 0), (4, -14, 1), (10, -11, 0), (14, -4, 1), (-14, 2, 1), (16, 4, 0))):
        x0, y0 = 32 + dx // 2, 14 + dy // 3
        x1, y1 = 32 + dx, 14 + dy
        s.line([(x0, y0), ((x0 + x1) // 2 + (3 if k else -3), (y0 + y1) // 2), (x1, y1)], 'snake', 2)
        s.ell(x1 - 2, y1 - 2, x1 + 2, y1 + 2, 'snakeH'); s.px(x1 - 1, y1, 'eyeR')
    s.outline(); return s

CERB_HEADS = ((42, 13), (28, 30), (38, 48))
def collar(i):
    hx, hy = CERB_HEADS[i]; bx, by = 52, 37 + i * 7
    return int(hx + 6 + (bx - hx - 6) * .5), int(hy + 1 + (by - hy - 1) * .5)
def cerbere():
    s = SO(112, 84, 6)
    s.line([(100, 40), (106, 30), (104, 20), (108, 14)], 'dog', 3); s.poly([(105, 14), (110, 6), (111, 16)], 'lava'); s.px(109, 10, 'glowY')
    for x, k in ((88, 'dogS'), (98, 'dogS')):
        s.rect(x, 52, x + 6, 76, k); s.rect(x - 1, 75, x + 8, 79, 'dogS')
    s.poly([(44, 36), (58, 28), (92, 30), (104, 40), (102, 56), (90, 62), (54, 62), (44, 54)], 'dog')
    s.poly([(58, 30), (92, 32), (100, 40), (70, 38)], 'dogH')
    s.poly([(44, 50), (102, 52), (90, 62), (54, 62)], 'dogS')
    for x in (48, 60):
        s.rect(x, 56, x + 6, 76, 'dog'); s.rect(x + 5, 56, x + 6, 76, 'dogS'); s.rect(x - 2, 75, x + 7, 79, 'dog'); s.px(x - 1, 78, 'tusk'); s.px(x + 2, 78, 'tusk')
    for i, (hx, hy) in enumerate(CERB_HEADS):
        s.poly([(hx + 2, hy - 4), (hx + 10, hy + 5), (54, 44 + i * 7), (50, 30 + i * 8)], 'dog' if i != 1 else 'dogH')
        cx, cy = collar(i)
        s.rect(cx - 4, cy - 2, cx + 4, cy + 2, 'red')
        for sx in (cx - 3, cx, cx + 3): s.px(sx, cy, 'spike')
    for i, (hx, hy) in enumerate(CERB_HEADS):
        shade_round(s, hx + 4, hy, 7, 'dog', 'dogS', 'dogH')
        s.poly([(hx - 2, hy - 3), (hx - 14, hy - 1), (hx - 14, hy + 2), (hx - 2, hy + 2)], 'dog')
        s.poly([(hx - 2, hy - 3), (hx - 14, hy - 1), (hx - 13, hy - 3)], 'dogH')
        s.rect(hx - 15, hy - 2, hx - 13, hy, 'out')
        s.poly([(hx - 2, hy + 3), (hx - 13, hy + 3), (hx - 11, hy + 8), (hx - 2, hy + 8)], 'mouth')
        s.poly([(hx - 2, hy + 6), (hx - 11, hy + 7), (hx - 10, hy + 10), (hx - 2, hy + 9)], 'dog')
        s.line([(hx - 11, hy + 5), (hx - 4, hy + 6)], 'lava')
        for tx in (hx - 12, hx - 9, hx - 6, hx - 3): s.px(tx, hy + 3, 'tusk'); s.px(tx, hy + 4, 'tusk')
        for tx in (hx - 10, hx - 7, hx - 4): s.px(tx, hy + 6, 'tusk')
        s.poly([(hx + 2, hy - 5), (hx + 4, hy - 13), (hx + 8, hy - 5)], 'dog'); s.poly([(hx + 4, hy - 6), (hx + 5, hy - 10), (hx + 7, hy - 6)], 'dogS')
        s.rect(hx - 1, hy - 3, hx + 1, hy - 2, 'eyeR'); s.px(hx - 1, hy - 3, 'glowY')
    s.outline(); return s

ENN = [('satyre', satyre, 'Satyre', 'Forêt d\'Arcadie'), ('sanglier', sanglier, 'Sanglier d\'Érymanthe', 'Boss · étape 5'),
       ('lion', lion, 'Lion de Némée', 'Boss · étape 10'), ('cyclope', cyclope, 'Cyclope', 'Grottes du Parnasse'),
       ('talos', talos, 'Talos', 'Volcan d\'Héphaïstos'), ('minotaure', minotaure, 'Minotaure', 'Boss · étape 15'),
       ('meduse', meduse, 'Méduse', 'Mont Olympe'), ('cerbere', cerbere, 'Cerbère', 'Boss · étape 20')]
if __name__ == '__main__':
    import os; os.makedirs('out/ennemis', exist_ok=True)
    ims = []
    for key, fn, *_ in ENN:
        sp = fn(); sp.big(4).save(f'out/ennemis/{key}.png'); ims.append(sp.big(3))
    W = sum(i.width for i in ims) + 20 * len(ims); H = max(i.height for i in ims)
    prev = Image.new('RGBA', (W, H + 10), (241, 226, 200, 255)); x = 0
    for i in ims: prev.alpha_composite(i, (x, H - i.height)); x += i.width + 20
    prev.save('out/ennemis/_preview.png'); print('ok')
