"""Ennemis en vue isométrique (trois quarts face, tournés vers la gauche), à la même finesse que le héros
   (dessinés ×2, affichés à moitié). 2 images de respiration. Variantes : normal, vétéran, champion, corrompu, doré."""
import math, random, json, sys
from PIL import Image
from enemies import P, S, shade_round
import variants as V

def ombre_sol(s, cx, cy, rx, ry):
    a = Image.new('RGBA', s.im.size); from PIL import ImageDraw
    ImageDraw.Draw(a).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(20, 30, 20, 0)); s.im.alpha_composite(a)
def jambe_bouc(s, x, y, f):
    s.poly([(x, y), (x + 7, y), (x + 8, y + 9), (x + 5, y + 16), (x + 7, y + 22), (x + 1, y + 22), (x - 1, y + 15), (x + 1, y + 9)], 'fur')
    s.line([(x + 6, y + 1), (x + 7, y + 9)], 'furS'); s.line([(x + 1, y + 2), (x + 1, y + 8)], 'furH'); s.rect(x, y + 21, x + 7, y + 23, 'hoof')

def satyre(f=0):
    s = S(64, 76); b = f            # f=1 : inspire (torse +1 px)
    jambe_bouc(s, 22, 50, f); jambe_bouc(s, 34, 50, f)
    s.ell(19, 42 + b, 45, 56, 'fur'); s.ell(22, 43 + b, 40, 50, 'furH'); s.ell(36, 46, 45, 56, 'furS')
    # torse de face, un peu tourné
    s.poly([(20, 25 + b), (42, 25 + b), (44, 44), (19, 44)], 'skin'); s.poly([(36, 25 + b), (42, 25 + b), (44, 44), (38, 44)], 'skinS')
    s.line([(31, 29 + b), (31, 41)], 'skinS'); s.line([(24, 32 + b), (29, 32 + b)], 'skinS'); s.line([(33, 32 + b), (36, 32 + b)], 'skinS')
    s.px(25, 29 + b, 'skinH'); s.px(26, 29 + b, 'skinH')
    # bras droit (côté écran droit) le long du corps, bras gauche tient la flûte de Pan devant
    s.rect(42, 28 + b, 46, 42, 'skin'); s.rect(45, 28 + b, 46, 42, 'skinS'); s.rect(42, 42, 46, 45, 'skin')
    s.rect(12, 30 + b, 20, 34 + b, 'skin'); s.rect(9, 27 + b, 13, 31 + b, 'skin')
    for i in range(6): s.rect(5 + i * 2, 20 + i + b, 6 + i * 2, 33 + b, 'wood' if i % 2 else 'woodH')
    s.rect(5, 29 + b, 16, 30 + b, 'leatherS')
    # tête trois quarts
    shade_round(s, 30, 17 + b, 8, 'skin', 'skinS', 'skinH')
    s.poly([(23, 19 + b), (30, 30 + b), (36, 19 + b), (31, 23 + b)], 'furS'); s.poly([(26, 21 + b), (30, 27 + b), (33, 21 + b)], 'fur')     # barbe
    s.rect(25, 15 + b, 26, 16 + b, 'eye'); s.rect(31, 15 + b, 32, 16 + b, 'eye'); s.line([(24, 13 + b), (27, 12 + b)], 'furS'); s.line([(30, 12 + b), (33, 13 + b)], 'furS')
    s.px(28, 19 + b, 'skinS'); s.line([(27, 21 + b), (30, 21 + b)], 'skinS')
    s.poly([(37, 14 + b), (44, 11 + b), (39, 18 + b)], 'skin'); s.poly([(23, 14 + b), (17, 12 + b), (22, 18 + b)], 'skinS')     # oreilles
    s.ell(22, 7 + b, 38, 13 + b, 'furS'); s.ell(24, 7 + b, 35, 11 + b, 'fur')                                             # cheveux
    for side, x0 in ((-1, 25), (1, 35)):                                                                                  # cornes en spirale
        for i in range(11):
            a = math.radians(250 - side * 0 + i * 26 * side); r = 4 - i * .15
            x = x0 + side * (i // 2) + r * math.cos(a); y = 6 + b - i * .35 + r * math.sin(a)
            s.rect(int(x), int(y), int(x) + 1, int(y) + 1, 'hornS' if i > 7 else 'horn')
    s.outline(); return s

def sanglier(f=0):
    s = S(96, 68); b = f
    # pattes : arrière (droite, derrière) puis avant (gauche, devant)
    for (x, y, k) in ((70, 44, 'boarS'), (58, 48, 'boarS'), (36, 48, 'boar'), (22, 50, 'boar')):
        s.rect(x, y, x + 6, y + 13, k); s.rect(x + 4, y, x + 6, y + 13, 'boarS'); s.rect(x - 1, y + 12, x + 7, y + 15, 'hoof')
    # corps massif en trois quarts : avant (gauche, proche) plus gros
    s.ell(34, 14 + b, 88, 52, 'boar'); s.ell(36, 16 + b, 76, 38 + b, 'boarH'); s.ell(60, 26, 88, 52, 'boarS')
    s.ell(14, 20 + b, 52, 56, 'boar'); s.ell(16, 22 + b, 40, 40 + b, 'boarH')
    # crête de poils raides le long du dos
    for i in range(12):
        x = 30 + i * 5; y = int(14 + b + abs(i - 5) * 1.2)
        s.poly([(x - 2, y + 3), (x, y - 5), (x + 3, y + 3)], 'boarS'); s.px(x, y - 3, 'spike')
    # tête basse vers la gauche, groin rose, défenses
    s.ell(4, 30 + b, 32, 54, 'boar'); s.ell(6, 31 + b, 22, 44 + b, 'boarH')
    s.ell(1, 42 + b, 15, 54 + b, 'snout'); s.ell(3, 43 + b, 11, 49 + b, 'snoutH'); s.px(5, 48 + b, 'mouth'); s.px(9, 48 + b, 'mouth')
    for (x0, d) in ((14, -1), (5, 1)): s.poly([(x0, 52 + b), (x0 + 2, 52 + b), (x0 + 1 + d * 4, 44 + b)], 'tusk')
    s.rect(13, 35 + b, 15, 37 + b, 'eyeR'); s.px(13, 35 + b, 'white'); s.rect(23, 36 + b, 24, 37 + b, 'eyeR')
    s.poly([(24, 26 + b), (30, 18 + b), (31, 29 + b)], 'boarS'); s.poly([(8, 30 + b), (10, 22 + b), (15, 31 + b)], 'boar')   # oreilles
    s.line([(88, 30), (93, 26), (92, 21)], 'boarS', 2)                                                                     # queue
    s.outline(); return s

def lion(f=0):
    s = S(96, 72); b = f
    s.line([(80, 34), (88, 24), (90, 14), (86, 10)], 'lionS', 3); s.ell(83, 6, 91, 14, 'maneS')                          # queue relevée
    for (x, y, k) in ((70, 46, 'lionS'), (58, 50, 'lionS')): s.rect(x, y, x + 6, y + 16, k); s.rect(x - 1, y + 15, x + 7, y + 18, 'lionS')
    s.ell(32, 22 + b, 84, 56, 'lion'); s.ell(36, 24 + b, 72, 40 + b, 'lionH'); s.ell(58, 34, 84, 56, 'lionS')             # corps
    for (x, y) in ((22, 50), (36, 52)): s.rect(x, y, x + 7, y + 16, 'lion'); s.rect(x + 5, y, x + 7, y + 16, 'lionS'); s.rect(x - 1, y + 14, x + 8, y + 18, 'lionH')
    # crinière en couronne, tête trois quarts vers la gauche
    rnd = random.Random(3)
    for i in range(22):
        a = i * 2 * math.pi / 22; r = 17 + rnd.randint(-1, 2); x, y = 22 + r * math.cos(a), 34 + b + r * math.sin(a) * .95
        s.ell(int(x) - 5, int(y) - 5, int(x) + 5, int(y) + 5, ('mane', 'maneS', 'maneH')[(i + (1 if math.cos(a) < 0 else 0)) % 3 if math.sin(a) < .3 else 1])
    s.ell(8, 20 + b, 36, 48 + b, 'mane'); shade_round(s, 21, 34 + b, 10, 'lion', 'lionS', 'lionH')
    s.ell(12, 37 + b, 24, 46 + b, 'lionH'); s.poly([(15, 37 + b), (20, 37 + b), (17.5, 40 + b)], 'eye')                  # museau, truffe
    s.line([(17, 41 + b), (17, 43 + b)], 'lionS'); s.line([(14, 44 + b), (17, 43 + b), (21, 44 + b)], 'lionS')
    s.rect(14, 31 + b, 16, 32 + b, 'eye'); s.rect(23, 31 + b, 25, 32 + b, 'eye'); s.px(14, 31 + b, 'glowY'); s.px(23, 31 + b, 'glowY')
    s.line([(13, 29 + b), (17, 30 + b)], 'lionS'); s.line([(22, 30 + b), (26, 29 + b)], 'lionS')
    s.ell(9, 22 + b, 15, 28 + b, 'lionS'); s.ell(27, 22 + b, 33, 28 + b, 'lionS')                                          # oreilles
    s.outline(); return s

def harpie(f=0):
    s = S(80, 76); up = f == 0
    W = ('#5a4a7a', '#3a2c54', '#8a78b0')
    P.update({'aile': (110, 92, 150), 'aileS': (70, 56, 104), 'aileH': (164, 148, 200), 'serre': (212, 170, 60), 'cheveux': (44, 30, 52), 'plume': (128, 108, 160)})
    def aile(side):
        cx = 40 + side * 6
        pts = [(cx, 30), (cx + side * 34, 8 if up else 30), (cx + side * 38, 14 if up else 40), (cx + side * 30, 26 if up else 48), (cx + side * 20, 34 if up else 50), (cx + side * 8, 40)]
        s.poly(pts, 'aile')
        for k in range(5):
            t = k / 5; x = cx + side * (12 + 22 * t); y0 = (18 if up else 32) + k * (2 if up else 3)
            s.line([(x, y0), (x + side * 3, y0 + 14 - k)], 'aileS')
        s.line([(cx, 30), (cx + side * 34, 8 if up else 30)], 'aileH')
    aile(1); aile(-1)
    # corps d'oiseau + torse
    s.ell(30, 32, 50, 56, 'plume'); s.ell(32, 34, 44, 48, 'aileH')
    s.poly([(33, 22), (47, 22), (48, 36), (32, 36)], 'skin'); s.poly([(43, 22), (47, 22), (48, 36), (44, 36)], 'skinS')
    for x in (35, 44): s.line([(x, 56), (x - 1, 64), (x - 3, 67)], 'serre', 2); s.line([(x - 1, 64), (x + 2, 67)], 'serre', 2)
    s.poly([(36, 54), (44, 54), (40, 62)], 'aileS')
    # tête et longue chevelure sombre
    s.ell(30, 4, 50, 30, 'cheveux'); shade_round(s, 40, 15, 7, 'skin', 'skinS', 'skinH')
    s.rect(36, 14, 37, 15, 'eyeR'); s.rect(42, 14, 43, 15, 'eyeR'); s.line([(38, 19), (41, 19)], 'skinS')
    s.ell(32, 5, 48, 11, 'cheveux')
    s.outline(); return s

CREAT = {'satyre': satyre, 'sanglier': sanglier, 'lion': lion, 'harpie': harpie}
def variante(nom, v, f):
    V.reset()
    if v == 'corrompu':
        cols, _, au = V.DARK.get(nom, ({}, [], '#c79bff')); V.swap({k: V.hexc(c) for k, c in cols.items()}); P['aura'] = V.hexc(au)
    if v == 'shiny':
        V.swap({k: (min(255, int(c[0] * .55 + 120)), min(255, int(c[1] * .5 + 90)), int(c[2] * .25 + 20)) for k, c in V.BASE.items() if k not in ('out', 'eye', 'white', 'eyeR', 'mouth')})
    s = CREAT[nom](f)
    if v == 'veteran': P['bronzeA'] = (184, 121, 46); V.glow_outline(s, 'bronzeA')
    if v == 'champion': V.glow_outline(s, 'gold'); P['goldA'] = (255, 236, 150); V.glow_outline(s, 'goldA')
    if v == 'corrompu': V.glow_outline(s, 'aura'); V.aura(s, sum(map(ord, nom)), 'aura')
    if v == 'shiny':
        R = random.Random(9 + f); a = s.im.load(); w, h = s.im.size
        for _ in range(8):
            x, y = R.randrange(2, w - 2), R.randrange(2, h - 2)
            if a[x, y][3]: a[x, y] = (255, 255, 230, 255)
    V.reset(); return s.im

if __name__ == '__main__':
    OUT = sys.argv[1]; meta = {}
    for nom in CREAT:
        for v in ('normal', 'veteran', 'corrompu', 'champion', 'shiny'):
            fr = [variante(nom, v, f) for f in (0, 1)]; w, h = fr[0].size
            pl = Image.new('RGBA', (w * 2, h)); pl.alpha_composite(fr[0], (0, 0)); pl.alpha_composite(fr[1], (w, 0))
            pl.save(f'{OUT}/iso_{nom}_{v}.png')
            b = fr[0].getbbox(); meta[f'{nom}_{v}'] = {'w': w, 'h': h, 'pieds': [round((b[0] + b[2]) / 2), b[3] + (10 if nom == 'harpie' else 0)], 'haut': b[3] - b[1]}
    json.dump(meta, open(f'{OUT}/iso_ennemis.json', 'w'), separators=(',', ':'))
    prev = Image.new('RGBA', (5 * 100, 4 * 80), (112, 160, 70, 255))
    for r, nom in enumerate(CREAT):
        for c, v in enumerate(('normal', 'veteran', 'corrompu', 'champion', 'shiny')):
            im = Image.open(f'{OUT}/iso_{nom}_{v}.png'); w = im.width // 2; prev.alpha_composite(im.crop((0, 0, w, im.height)), (c * 100, r * 80))
    prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save('/tmp/iso_enn.png'); print('ok')
