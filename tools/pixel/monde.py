"""Carte des îles (style Mario) : vignettes des 7 îles + décor de combat par région."""
import sys, json, colorsys, random, math
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; APP = sys.argv[2]
arc = Image.open('/tmp/region_arcadie.png').convert('RGBA')
# fond bleu du rendu d'aperçu → transparent
px = arc.load()
for y in range(arc.height):
    for x in range(arc.width):
        if px[x, y][:3] == (126, 182, 220): px[x, y] = (0, 0, 0, 0)
def recolor(im, fn):
    im = im.copy(); p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            if a: p[x, y] = fn(r, g, b) + (a,)
    return im
def hsv_map(dh, sat, val, verts_seuls=True, autres=None):
    def f(r, g, b):
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if .15 < h < .45 and s > .2:                         # verts → thème
            h2 = (h + dh) % 1; s2 = min(1, s * sat); v2 = min(1, v * val)
        elif autres: return autres(r, g, b)
        else: return (r, g, b)
        return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(h2, s2, v2))
    return f
TH = {
 'arcadie': None,
 'parnasse': hsv_map(.38, .15, .85, autres=lambda r, g, b: (int(r * .8), int(g * .8), int(b * .9))),
 'volcan': hsv_map(-.28, .9, .45, autres=lambda r, g, b: (min(255, int(r * .7 + 40)), int(g * .45), int(b * .35))),
 'crete': hsv_map(-.2, .55, 1.15, autres=lambda r, g, b: (min(255, int(r * 1.05)), min(255, int(g * .95)), int(b * .8))),
 'olympe': hsv_map(.0, .05, 1.5, autres=lambda r, g, b: (min(255, int(r * .5 + 128)), min(255, int(g * .5 + 128)), min(255, int(b * .5 + 135)))),
 'enfers': hsv_map(.55, .8, .45, autres=lambda r, g, b: (int(r * .5 + 30), int(g * .3), int(b * .45 + 20))),
}
W0 = 170
def vignette(im): k = W0 / im.width; return im.resize((W0, round(im.height * k)), Image.LANCZOS)
# village : île + temple + quelques bâtiments
vil = Image.open(f'{APP}/assets/ile/ile.png').convert('RGBA')
pos = json.loads(open(f'{APP}/index.html').read().split('const ISO=')[1].split(';\n')[0])
for k in ('temple', 'colisee', 'forge3', 'stade', 'agora', 'bibliotheque', 'portail'):
    x, y, w, h, d = pos[k]; vil.alpha_composite(Image.open(f'{APP}/assets/ile/{k}.png').convert('RGBA'), (x, y))
vigs = {'village': vignette(vil), 'arcadie': vignette(arc)}
for k, fn in TH.items():
    if fn: vigs[k] = vignette(recolor(arc, fn))
# repère par île (dessiné par-dessus la vignette)
def repere(k, im):
    d = ImageDraw.Draw(im); w, h = im.size; cx, cy = w // 2, int(h * .33)
    if k == 'volcan':
        d.polygon([(cx - 26, cy + 6), (cx - 6, cy - 30), (cx + 6, cy - 30), (cx + 26, cy + 6)], fill=(70, 40, 36)); d.polygon([(cx - 6, cy - 30), (cx + 6, cy - 30), (cx + 3, cy - 20), (cx - 3, cy - 20)], fill=(255, 120, 30))
        d.line([(cx, cy - 22), (cx - 4, cy - 2)], fill=(255, 140, 40), width=2); d.ellipse([cx - 6, cy - 44, cx + 8, cy - 32], fill=(120, 110, 110))
    if k == 'crete':
        for i in range(4): d.rectangle([cx - 24 + i * 4, cy - 10 + i * 3, cx + 24 - i * 4, cy + 8 - i * 3], outline=(150, 110, 70), width=2)
    if k == 'olympe':
        d.rectangle([cx - 18, cy - 6, cx + 18, cy + 4], fill=(240, 236, 228)); d.polygon([(cx - 22, cy - 6), (cx, cy - 18), (cx + 22, cy - 6)], fill=(224, 172, 50))
        for i in range(5): d.rectangle([cx - 16 + i * 8, cy - 4, cx - 14 + i * 8, cy + 4], fill=(200, 196, 188))
    if k == 'parnasse':
        d.ellipse([cx - 20, cy - 16, cx + 20, cy + 10], fill=(120, 116, 120)); d.ellipse([cx - 8, cy - 6, cx + 8, cy + 8], fill=(30, 26, 30))
    if k == 'enfers':
        d.ellipse([cx - 16, cy - 8, cx + 16, cy + 8], fill=(30, 14, 20)); d.ellipse([cx - 10, cy - 4, cx + 10, cy + 5], fill=(255, 80, 30))
    return im
for k, im in vigs.items(): repere(k, im).save(f'{OUT}/vig_{k}.png')
print({k: v.size for k, v in vigs.items()})

# décor de combat d'Arcadie, en pixels ×1 (affiché ×2) : ciel, lisière de forêt, clairière, deux socles
R = random.Random(4); W, H = 195, 300
bg = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / 140
    if y < 140: c = (int(110 + 70 * t), int(180 + 40 * t), int(236 + 10 * t))
    else: c = (0, 0, 0)
    d.line([(0, y), (W, y)], fill=c + (255,))
for (x, y, r) in ((30, 30, 10), (44, 26, 13), (58, 31, 9), (140, 50, 11), (156, 46, 14), (171, 52, 9)):
    d.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=(255, 255, 255, 230))
d.rectangle([0, 120, W, H], fill=(112, 160, 70, 255))
def arbre(nom, x, y, assomb):
    im = Image.open(f'{APP}/assets/regions/{nom}.png').convert('RGBA')
    if assomb: im = Image.blend(im, Image.new('RGBA', im.size, (40, 80, 70, 255)), assomb); im.putalpha(Image.open(f'{APP}/assets/regions/{nom}.png').convert('RGBA').split()[3])
    bg.alpha_composite(im, (int(x - im.width / 2), int(y - im.height + 4)))
for i in range(14): arbre(R.choice(('v_pin_9', 'v_pin_10', 'v_cypres_10', 'v_olivier_9')), -6 + i * 15 + R.randint(-3, 3), 126 + R.randint(-3, 3), .45)
for i in range(9): arbre(R.choice(('v_pin_11', 'v_olivier_11', 'v_cypres_11', 'v_buisson_10')), -10 + i * 25 + R.randint(-4, 4), 142 + R.randint(-2, 3), .15)
d = ImageDraw.Draw(bg)
for y in range(150, H):
    for x in range(0, W, 1):
        if R.random() < .035: d.point((x, y), fill=(96, 144, 58, 255) if R.random() < .6 else (138, 184, 86, 255))
d.ellipse([-30, 170, W + 30, 330], fill=(150, 116, 76, 255)); d.ellipse([-24, 176, W + 24, 324], fill=(164, 128, 86, 255))
for _ in range(120):
    x, y = R.randrange(W), R.randrange(180, H)
    if bg.getpixel((x, y))[:3] == (164, 128, 86): d.point((x, y), fill=(150, 116, 76, 255) if R.random() < .6 else (182, 146, 100, 255))
for (cx, cy, rx) in ((52, 232, 38), (144, 232, 40)):
    d.ellipse([cx - rx, cy - 7 + 3, cx + rx, cy + 7 + 3], fill=(90, 70, 46, 255)); d.ellipse([cx - rx, cy - 7, cx + rx, cy + 7], fill=(122, 168, 76, 255)); d.ellipse([cx - rx + 5, cy - 5, cx + rx - 5, cy + 4], fill=(140, 186, 90, 255))
bg.save(f'{OUT}/combat_arcadie.png'); bg.resize((W * 2, H * 2), Image.NEAREST).save('/tmp/combat_bg.png')
