"""Prépare les ennemis pour les îles : planche harpie à l'échelle native (×4 → ×1, même format que les autres)
   et pieds.json (point d'appui au sol de chaque planche, dans l'image de repos)."""
import json, sys
from PIL import Image
A = sys.argv[1]; OUT = sys.argv[2]
fly, atk = Image.open(f'{A}/harpy_fly.png').convert('RGBA'), Image.open(f'{A}/harpy_attack.png').convert('RGBA')
f = [fly.crop((k * 336, 0, k * 336 + 336, 336)).resize((84, 84), Image.NEAREST) for k in range(4)]
a = [atk.crop((k * 336, 0, k * 336 + 336, 336)).resize((84, 84), Image.NEAREST) for k in range(3)]
def teinte(im, c, k):
    o = im.copy(); px = o.load()
    for y in range(o.height):
        for x in range(o.width):
            p = px[x, y]
            if p[3]: px[x, y] = tuple(round(p[i] * (1 - k) + c[i] * k) for i in range(3)) + (p[3],)
    return o
coup = [teinte(f[0], (255, 255, 255), .85), teinte(f[0], (230, 80, 60), .45), f[0]]
pl = Image.new('RGBA', (84 * 4, 84 * 3))
for k, im in enumerate(f): pl.alpha_composite(im, (k * 84, 0))
for k, im in enumerate(a + [f[0]] * 2): pl.alpha_composite(im, (k * 84, 84))
for k, im in enumerate(coup): pl.alpha_composite(im, (k * 84, 168))
pl.save(f'{OUT}/harpie_normal.png')
sh = json.load(open(f'{A}/ennemis/sheets.json'))
plan = dict(sh['planches']); plan['harpie_normal'] = {'cadre': [84, 84], 'images': [4, 5, 3]}
pieds = {}
for nom, m in plan.items():
    im = Image.open(f'{OUT}/harpie_normal.png' if nom == 'harpie_normal' else f'{A}/ennemis/{nom}.png').convert('RGBA')
    W, H = m['cadre']; b = im.crop((0, 0, W, H)).getbbox()
    # x : milieu du corps (repos), y : bas des pieds ; harpie : elle vole, on l'ancre sous ses serres + 10 px
    pieds[nom] = [round((b[0] + b[2]) / 2), b[3] + (10 if nom.startswith('harpie') else 0), b[3] - b[1], b[2] - b[0]]
json.dump({'planches': plan, 'pieds': pieds}, open(f'{OUT}/iso.json', 'w'), separators=(',', ':'))
print(len(pieds), pieds['satyre_normal'], pieds['harpie_normal'], pieds.get('sanglier_champion'))
