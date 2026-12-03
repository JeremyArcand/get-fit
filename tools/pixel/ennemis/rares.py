import variants as V
from variants import *
from sprites import S, P, shade_round
from PIL import Image
import random, os

# l'acier comme troisième kit d'équipement
_kit = V.kit
def kit2(g):
    if g == 'steel': return ('steel', 'steelS', 'steelH')
    return _kit(g)
V.kit = kit2

SHINY = {
 'satyre': {'fur': '#e8a0c8', 'furS': '#b86a98', 'furH': '#ffd0ec', 'skin': '#f4dcc8', 'skinS': '#d0aa90', 'skinH': '#fff2e4', 'horn': '#ffcf3a', 'hornS': '#c9961c'},
 'sanglier': {'boar': '#d9a441', 'boarS': '#a8741e', 'boarH': '#f5d27a', 'tusk': '#ffffff'},
 'lion': {'lion': '#f2eee6', 'lionS': '#cfc6b4', 'lionH': '#ffffff', 'mane': '#ffcf3a', 'maneS': '#d49a1c', 'maneH': '#fff0a0', 'glowY': '#4fb3ff', 'glowO': '#1f6fb2'},
 'cyclope': {'cyc': '#6fa8dc', 'cycS': '#3d78b0', 'cycH': '#a8d0f0', 'eyeB': '#ff5d8f'},
 'talos': {'bronze': '#d8dde6', 'bronzeS': '#9aa3b2', 'bronzeH': '#ffffff', 'glowO': '#3fffc0', 'glowY': '#e0fff6'},
 'minotaure': {'mino': '#4a4068', 'minoS': '#2e2848', 'minoH': '#6e6494', 'horn': '#ffcf3a', 'hornS': '#c9961c', 'cloth2': '#1f6fb2', 'cloth2S': '#154a80'},
 'meduse': {'med': '#f0d9a0', 'medS': '#c9a860', 'medH': '#fff4d0', 'snake': '#e0a030', 'snakeS': '#a8701a', 'snakeH': '#ffe080', 'glowY': '#4fb3ff'},
 'cerbere': {'dog': '#d9a441', 'dogS': '#a8741e', 'dogH': '#f5d27a', 'lava': '#ff5d8f', 'eyeR': '#4fb3ff', 'red': '#9d4edd'},
}

def sparkles(s, seed, n=7):
    R = random.Random(seed); a = s.im.load(); w, h = s.im.size; done = 0
    for _ in range(400):
        if done >= n: break
        x, y = R.randrange(3, w - 3), R.randrange(3, h - 3)
        if any(a[x + dx, y + dy][3] for dx in range(-3, 4) for dy in range(-3, 4)): continue
        big = R.random() < .5
        a[x, y] = (255, 255, 255, 255)
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): a[x + d[0], y + d[1]] = (255, 236, 140, 255)
        if big:
            for d in ((2, 0), (-2, 0), (0, 2), (0, -2)): a[x + d[0], y + d[1]] = (255, 214, 90, 255)
        done += 1

def make_rare(key, kind):
    fn = dict((k, f) for k, f, *_ in ENN)[key]
    reset()
    if kind == 'shiny':
        swap({k: hexc(v) for k, v in SHINY[key].items()})
    s = fn()
    if kind == 'champion':
        EQ[key](s, 'steel'); s.outline()
        P['aura'] = (224, 69, 47); glow_outline(s, 'aura')
    else:
        P['aura'] = (255, 214, 90); glow_outline(s, 'aura'); sparkles(s, sum(map(ord, key)))
    reset(); return s

def mimic(open_):
    s = S(60, 60)
    for k, (x, y) in enumerate(((10, 55), (16, 57), (24, 56), (40, 57), (47, 55), (32, 58))):
        s.ell(x - 3, y - 2, x + 3, y + 2, 'gold'); s.px(x - 1, y - 1, 'goldH')
    s.rect(6, 32, 54, 54, 'wood'); s.rect(6, 32, 54, 33, 'woodH'); s.rect(6, 52, 54, 54, 'woodS')
    for y in (38, 44): s.line([(7, y), (53, y)], 'woodS')
    for x in (9, 28, 48): s.rect(x, 32, x + 3, 54, 'bronze'); s.rect(x, 32, x, 54, 'bronzeH')
    for x in range(14, 27, 3): s.px(x, 48, 'goldH')
    for x in range(33, 47, 3): s.px(x, 48, 'goldH')
    if open_:
        # gueule : intérieur sombre entre couvercle et caisse
        s.rect(8, 18, 52, 33, 'mouth'); s.rect(12, 21, 48, 31, 'out')
        # couvercle ouvert (face intérieure visible, légère perspective)
        s.poly([(10, 4), (50, 4), (54, 19), (6, 19)], 'wood'); s.poly([(10, 4), (50, 4), (51, 7), (9, 7)], 'woodH')
        s.poly([(12, 9), (48, 9), (50, 17), (10, 17)], 'woodS')
        for x0, x1 in ((12, 9), (29, 29), (46, 49)): s.poly([(x0, 4), (x0 + 3, 4), (x1 + 3, 19), (x1, 19)], 'bronze')
        s.rect(6, 18, 54, 19, 'bronzeS')
        # dents du haut et du bas, régulières
        for x in range(10, 51, 5): s.poly([(x, 20), (x + 4, 20), (x + 2, 25)], 'tusk'); s.px(x + 1, 20, 'white')
        for x in range(10, 51, 5): s.poly([(x, 33), (x + 4, 33), (x + 2, 28)], 'tusk')
        # yeux dans le noir
        for ex in (20, 37): s.rect(ex, 24, ex + 3, 26, 'glowY'); s.px(ex + 1, 25, 'white')
        # langue qui pend par-dessus le rebord
        s.poly([(25, 30), (35, 30), (36, 39), (33, 44), (27, 44), (24, 39)], 'red')
        s.line([(30, 32), (30, 41)], 'mouth'); s.poly([(26, 31), (29, 31), (28, 38), (26, 37)], 'redH')
    else:
        s.poly([(6, 32), (6, 22), (11, 15), (49, 15), (54, 22), (54, 32)], 'wood'); s.poly([(11, 15), (49, 15), (51, 18), (9, 18)], 'woodH')
        for x in (9, 28, 48): s.rect(x, 16, x + 3, 32, 'bronze'); s.rect(x, 16, x, 32, 'bronzeH')
        s.rect(6, 30, 54, 32, 'bronzeS')
        s.rect(26, 27, 34, 37, 'gold'); s.rect(26, 27, 34, 27, 'goldH'); s.rect(29, 30, 31, 34, 'out'); s.px(30, 31, 'glowY')
        for x in (12, 20, 38, 46): s.poly([(x, 33), (x + 1, 35), (x + 2, 33)], 'tusk')
    s.outline(); return s

if __name__ == '__main__':
    os.makedirs('out/rares', exist_ok=True)
    P.update({'mouth': (90, 20, 24), 'redH': (230, 110, 90)}); V.BASE.update({'mouth': (90, 20, 24), 'redH': (230, 110, 90)})
    prev = []
    for key, *_ in ENN:
        for kind in ('champion', 'shiny'):
            sp = make_rare(key, kind); sp.big(4).save(f'out/rares/{key}_{kind}.png'); prev.append(sp.big(2))
    for o in (False, True):
        sp = mimic(o); sp.big(4).save(f'out/rares/mimic_{"ouvert" if o else "ferme"}.png'); prev.append(sp.big(3))
    W = 1500; x = y = rh = 0; rows = Image.new('RGBA', (W, 1400), (241, 226, 200, 255))
    for im in prev:
        if x + im.width > W: x = 0; y += rh + 10; rh = 0
        rows.alpha_composite(im, (x, y)); x += im.width + 10; rh = max(rh, im.height)
    rows.crop((0, 0, W, y + rh)).save('out/rares/_preview.png'); print('ok')
