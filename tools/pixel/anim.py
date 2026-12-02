from sprites import S, P, hero, shade_round
from scenes import combat as combat_bg
from PIL import Image, ImageOps
import math

P.update({'feather': (118, 96, 132), 'featherS': (78, 60, 92), 'featherH': (176, 156, 186), 'featherT': (226, 214, 226),
          'hair': (46, 30, 52), 'hairH': (92, 66, 104), 'pale': (214, 196, 170), 'paleS': (168, 148, 124), 'beak': (214, 150, 52),
          'talon': (40, 30, 24), 'leg': (204, 170, 70), 'legS': (150, 118, 40), 'spark': (255, 246, 200), 'white': (255, 255, 255)})

def hero_attack(f):
    """Hoplite niveau 2, tourné vers la droite. f: 0 garde, 1 armé, 2 fente, 3 impact, 4 retour."""
    dx = {0: 0, 1: -2, 2: 4, 3: 5, 4: 1}[f]; bob = {0: 0, 1: 1, 2: 1, 3: 1, 4: 0}[f]
    s = S(92, 64)
    body = ImageOps.mirror(hero(2, 'none', bob).im)
    s.im.alpha_composite(body, (4 + dx, 0))
    sx, sy = 4 + dx + 33, 29 + bob  # épaule du bras armé (côté droit après miroir)
    reach = {0: 6, 1: 2, 2: 12, 3: 14, 4: 8}[f]
    s.rect(sx, sy, sx + reach, sy + 3, 'skin'); s.rect(sx, sy + 3, sx + reach, sy + 3, 'skinS')
    hx = sx + reach
    back, front = {0: (22, 18), 1: (28, 14), 2: (16, 26), 3: (14, 28), 4: (20, 20)}[f]
    y = sy + 1
    s.line([(hx - back, y), (hx + front, y)], 'wood'); s.line([(hx - back, y + 1), (hx + front, y + 1)], 'woodS')
    tx = hx + front
    s.poly([(tx, y - 2), (tx + 6, y), (tx, y + 3)], 'steel'); s.px(tx + 2, y, 'steelH'); s.rect(tx - 1, y - 1, tx, y + 2, 'broS')
    s.outline()
    if f == 2:
        for k, yy in enumerate((y - 8, y + 2, y + 12)):
            s.line([(dx - 2 + k * 2, yy), (dx + 6 + k * 2, yy)], 'white')
    if f == 3:
        cx, cy = min(tx + 6, 88), y
        for a in range(0, 360, 45):
            r = 5 if a % 90 == 0 else 3
            s.line([(cx, cy), (cx + int(r * math.cos(math.radians(a))), cy + int(r * math.sin(math.radians(a))))], 'spark')
        s.px(cx, cy, 'white')
    return s

def wing(s, rx, ry, base, near):
    cols = ('feather', 'featherH', 'featherT', 'featherS') if near else ('featherS', 'feather', 'featherH', 'out')
    a0 = math.radians(base); bl = 17
    wx, wy = rx + bl * math.cos(a0), ry + bl * math.sin(a0)
    feathers = []
    for i in range(10):
        t = i / 9; ox, oy = rx + (wx - rx) * t, ry + (wy - ry) * t
        fa = math.radians(base + 62 - t * 48); L = 9 + t * 17
        feathers.append((ox, oy, fa, L))
    for (ox, oy, fa, L) in feathers:
        tx, ty = ox + L * math.cos(fa), oy + L * math.sin(fa)
        nx, ny = -math.sin(fa) * 1.8, math.cos(fa) * 1.8
        s.poly([(ox + nx, oy + ny), (tx, ty), (ox - nx, oy - ny)], cols[0])
        s.line([(ox + L * .5 * math.cos(fa), oy + L * .5 * math.sin(fa)), (tx, ty)], cols[3])
        s.px(int(tx), int(ty), cols[2])
    for (ox, oy, fa, L) in feathers[::2]:
        s.line([(ox, oy), (ox + L * .45 * math.cos(fa), oy + L * .45 * math.sin(fa))], cols[1], 4)
    s.line([(rx, ry), (wx, wy)], cols[1], 3); s.line([(rx, ry - 1), (wx, wy - 1)], cols[2])

def harpy(f):
    """f 0-3 : vol (ailes haut, milieu, bas, milieu) ; 4-5 : piqué ; 6 : touchée."""
    s = S(84, 84)
    bob = {0: 0, 1: 1, 2: 2, 3: 1, 4: 2, 5: 4, 6: 1}[f] + 12
    ang = {0: -80, 1: -30, 2: 20, 3: -30, 4: -55, 5: 0, 6: -45}[f]
    rx, ry = 46, 28 + bob
    tilt = 3 if f in (4, 5) else 0
    wing(s, rx + 4, ry - 2, ang - 14, False)
    # queue
    s.poly([(46, 34 + bob + 8), (62, 44 + bob + 8), (58, 47 + bob + 8), (44, 38 + bob + 8)], 'featherS')
    s.poly([(46, 34 + bob + 8), (64, 40 + bob + 8), (60, 43 + bob + 8)], 'feather')
    # pattes et serres
    lx = 40 - tilt * 2
    for k, ox in enumerate((0, 5)):
        x0, y0 = lx + ox + 2, 44 + bob
        x1, y1 = (x0 - 4 - tilt * 2, y0 + 8) if f in (4, 5) else (x0 - 1, y0 + 9)
        s.line([(x0, y0), (x1, y1)], 'leg', 2); s.px(x0, y0 + 2, 'legS')
        for d in (-3, 0, 3): s.line([(x1, y1), (x1 + d - (2 if f in (4, 5) else 0), y1 + 3)], 'talon')
    # corps à plumes
    s.poly([(38 - tilt, 20 + bob + 8), (50, 20 + bob + 8), (52, 34 + bob + 8), (44, 38 + bob + 8), (36 - tilt, 32 + bob + 8)], 'feather')
    for yy in range(32, 45, 3):
        for xx in range(38 - tilt, 41, 4): s.px(xx + (yy % 2), yy + bob, 'featherH')
    s.poly([(38 - tilt, 20 + bob + 8), (43, 20 + bob + 8), (41, 30 + bob + 8), (37 - tilt, 30 + bob + 8)], 'pale')
    # cheveux qui flottent vers l'arrière
    hx, hy = 38 - tilt * 2, 20 + bob
    wave = {0: 0, 1: 1, 2: 2, 3: 1, 4: 0, 5: -1, 6: 2}[f]
    s.poly([(hx - 1, hy - 6), (hx + 8, hy - 6), (hx + 16, hy - 2 + wave), (hx + 20, hy + 5 + wave), (hx + 12, hy + 4), (hx + 15, hy + 11 - wave), (hx + 6, hy + 7), (hx + 4, hy + 2)], 'hair')
    s.line([(hx + 4, hy - 5), (hx + 16, hy + wave)], 'hairH')
    # tête
    shade_round(s, hx, hy, 6, 'pale', 'paleS', 'white')
    s.rect(hx - 5, hy - 7, hx + 6, hy - 4, 'hair'); s.rect(hx + 3, hy - 4, hx + 6, hy + 3, 'hair')
    s.rect(hx - 3, hy - 1, hx - 2, hy - 1, 'red'); s.px(hx + 1, hy - 1, 'red'); s.px(hx - 5, hy + 1, 'paleS'); s.px(hx - 6, hy + 2, 'paleS')
    s.line([(hx - 4, hy + 4), (hx - 2, hy + 4)], 'redS')
    wing(s, rx, ry, ang, True)
    s.outline()
    if f == 6:
        a = s.im.load()
        for y in range(s.h):
            for x in range(s.w):
                if a[x, y][3] and (x + y) % 2 == 0: a[x, y] = (255, 255, 255, 255)
    return s

def strip(frames, f):
    w, h = frames[0].w, frames[0].h
    im = Image.new('RGBA', (w * len(frames) * f, h * f), (0, 0, 0, 0))
    for i, fr in enumerate(frames): im.paste(fr.big(f), (i * w * f, 0))
    return im

F = 4
strip([hero_attack(i) for i in range(5)], F).save('out/hero_attack.png')
strip([harpy(i) for i in range(4)], F).save('out/harpy_fly.png')
strip([harpy(i) for i in (4, 5, 6)], F).save('out/harpy_attack.png')
prev = Image.new('RGBA', (92 * 5 * 3, 64 * 3 + 84 * 3 + 20), (241, 226, 200, 255))
prev.alpha_composite(strip([hero_attack(i) for i in range(5)], 3), (0, 0))
prev.alpha_composite(strip([harpy(i) for i in range(5)], 3), (0, 64 * 3 + 20))
prev.save('out/anim_preview.png')
print('ok')

bg = combat_bg(False)
bg.ell(30, 140, 74, 146, 'cave'); bg.ell(130, 140, 170, 146, 'cave')
bg.big(2).save('out/combat_base.png')  # décor sans personnages, pour l'app
bg.im.alpha_composite(hero_attack(2).im, (10, 80))
bg.im.alpha_composite(harpy(1).im, (108, 22))
bg.big(2).save('out/combat.png')
print('combat ok')
