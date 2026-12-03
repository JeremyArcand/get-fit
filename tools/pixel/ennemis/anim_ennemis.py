"""Sprite sheets d'animation : repos (4), attaque (4), coup reçu (3).
Les ennemis regardent vers la gauche : avant = -x."""
from PIL import Image, ImageChops
import os, json
import variants as V
from variants import ENN, make
import rares as R

PX, PY = 30, 10  # marge autour du sprite pour les déplacements

def pad(im):
    c = Image.new('RGBA', (im.width + 2 * PX, im.height + PY), (0, 0, 0, 0))
    c.alpha_composite(im, (PX, PY)); return c

def shift(im, dx=0, dy=0):
    c = Image.new('RGBA', im.size, (0, 0, 0, 0)); c.alpha_composite(im, (dx, dy)) if dx >= 0 and dy >= 0 else c.paste(im, (dx, dy), im); return c

def shear(im, k):
    """penche le haut du sprite de k px (négatif = vers l'avant), le bas reste fixe"""
    w, h = im.size; c = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for y in range(h):
        off = round(k * (h - 1 - y) / (h - 1))
        row = im.crop((0, y, w, y + 1)); c.paste(row, (off, y), row)
    return c

def breathe(im, d):
    """la moitié du haut descend de d px (respiration), le bas ne bouge pas"""
    if d == 0: return im
    w, h = im.size; m = h * 3 // 5
    c = Image.new('RGBA', im.size, (0, 0, 0, 0))
    bot = im.crop((0, m, w, h)); c.paste(bot, (0, m), bot)
    top = im.crop((0, 0, w, m)); c.paste(top, (0, d), top)
    return c

def tint(im, rgb, a):
    r, g, b, al = im.split()
    col = Image.new('RGBA', im.size, rgb + (255,))
    mix = Image.blend(im, col, a); mix.putalpha(al); return mix

def slash(im):
    """arc d'impact devant le monstre (à gauche)"""
    from PIL import ImageDraw
    c = im.copy(); d = ImageDraw.Draw(c); bb = im.getbbox()
    r = max(10, (bb[3] - bb[1]) // 2); cx = max(bb[0] + r - 6, r + 1); cy = (bb[1] + bb[3]) // 2 - 2
    box = (cx - r, cy - r, cx + r, cy + r)
    d.arc(box, 125, 235, fill=(255, 214, 90, 255), width=5)
    d.arc((box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1), 135, 225, fill=(255, 255, 255, 255), width=3)
    return c

from PIL import ImageDraw
W_, Y_, O_, R_ = (255, 255, 255, 255), (255, 214, 90, 255), (255, 140, 40, 255), (224, 69, 47, 255)

def fx(im, f):
    c = im.copy(); f(ImageDraw.Draw(c), c.getbbox()); return c

def star(d, x, y, r):
    d.polygon([(x - r, y), (x - r // 4, y - r // 4), (x, y - r), (x + r // 4, y - r // 4), (x + r, y), (x + r // 4, y + r // 4), (x, y + r), (x - r // 4, y + r // 4)], fill=Y_)
    q = max(1, r // 3); d.polygon([(x - q * 2, y), (x, y - q * 2), (x + q * 2, y), (x, y + q * 2)], fill=W_)

def dust(d, x, y, n=3):
    for i in range(n): r = 3 + i; d.ellipse((x + i * 6 - r, y - r - i, x + i * 6 + r, y + r - i), fill=(214, 196, 168, 220))

def claws(d, x, y, h):
    for i in range(3):
        p, q = (x + i * 10, y), (x + i * 10 - h // 4, y + h)
        d.line([p, q], fill=R_, width=4); d.line([p, q], fill=W_, width=2)

def legkick(im, ang=45):
    """isole la jambe avant (bas-gauche) et la lève vers l'avant"""
    x0, y0, x1, y1 = im.getbbox(); H = y1 - y0; hip = y1 - int(H * .3); cx = (x0 + x1) // 2
    leg = Image.new('RGBA', im.size); reg = im.crop((x0, hip, cx, y1)); leg.paste(reg, (x0, hip))
    body = im.copy(); body.paste(Image.new('RGBA', (cx - x0, y1 - hip)), (x0, hip))
    leg = leg.rotate(-ang, center=(cx - 2, hip), resample=Image.NEAREST)
    body.alpha_composite(leg); return body

def kick(d, x, y):
    d.arc((x - 14, y - 12, x + 14, y + 12), 120, 250, fill=Y_, width=4); d.arc((x - 13, y - 11, x + 13, y + 11), 135, 235, fill=W_, width=2)

def shock(d, x, y, w):
    d.arc((x - w, y - 5, x + w, y + 5), 180, 360, fill=Y_, width=2); d.arc((x - w // 2, y - 3, x + w // 2, y + 3), 180, 360, fill=W_, width=2)
    for k in (-1, 1): d.line([(x + k * w, y), (x + k * (w + 4), y - 6)], fill=(214, 196, 168, 255), width=2)

def beam(d, x0, y, x1, col, core=W_):
    d.line([(x1, y), (x0, y)], fill=col, width=5); d.line([(x1, y), (x0, y)], fill=core, width=2)
    d.ellipse((x1 - 4, y - 4, x1 + 4, y + 4), fill=col); d.ellipse((x1 - 2, y - 2, x1 + 2, y + 2), fill=core)

def fire(d, x, y, L, s):
    d.polygon([(x, y - 3), (x - L, y - 9 - s), (x - L - 4, y), (x - L, y + 9 + s), (x, y + 3)], fill=R_)
    d.polygon([(x, y - 2), (x - L + 6, y - 6 - s), (x - L + 2, y), (x - L + 6, y + 6 + s), (x, y + 2)], fill=O_)
    d.polygon([(x, y - 1), (x - L // 2, y - 3), (x - L // 2 - 2, y), (x - L // 2, y + 3), (x, y + 1)], fill=Y_)

def head(im, frac=.3):
    """point avant de la tête : colonne la plus à gauche dans le haut du sprite"""
    bb = im.getbbox(); top = im.crop((0, bb[1], im.width, bb[1] + int((bb[3] - bb[1]) * frac))).getbbox()
    return top[0], bb[1] + (top[1] + top[3]) // 2

def up(im, dy): return shift(im, 0, -dy) if dy else im

def ATK(key, b):
    bb = b.getbbox(); x0, y0, x1, y1 = bb; mid = (y0 + y1) // 2; H = y1 - y0
    if key == 'satyre':   # coup de sabot
        return [shift(shear(b, 4), 2, 0), up(shear(b, 6), 3),
                up(legkick(shift(shear(b, 4), -4, 0), 25), 1), fx(legkick(shift(shear(b, 6), -8, 0), 60), lambda d, q: star(d, q[0] + 1, q[3] - int(H * .3), 9)), shift(b, -4, 0), b]
    if key == 'sanglier':  # charge
        return [fx(shift(b, 4, 0), lambda d, q: dust(d, q[2] - 6, y1 - 3)), fx(shift(b, -10, 0), lambda d, q: dust(d, q[2] - 2, y1 - 3, 4)),
                fx(shift(b, -18, 0), lambda d, q: (dust(d, q[2], y1 - 3, 4), star(d, q[0] + 1, mid + 6, 8))), shift(b, -8, 0), b]
    if key == 'lion':      # bond et griffes
        return [shift(breathe(b, 3), 3, 0), up(shift(b, -8, 0), 6),
                fx(up(shift(b, -14, 0), 3), lambda d, q: claws(d, q[0] - 4, q[1] + 2, H // 2)), shift(b, -6, 0), b]
    if key == 'cyclope':   # massue écrasante
        return [shear(b, 6), up(shear(b, 8), 2), fx(shift(shear(b, -6), -8, 0), lambda d, q: (slash_d(d, q), shock(d, q[0] + 4, y1 - 1, 12))),
                shift(shear(b, -3), -4, 0), b]
    if key == 'talos':     # coup de poing
        return [fx(shift(shear(b, 3), 3, 0), lambda d, q: dust(d, q[2] - 8, q[1] + 6, 2)),
                fx(shift(shear(b, -4), -12, 0), lambda d, q: star(d, q[0] + 1, mid - 4, 10)), shift(b, -5, 0), b]
    if key == 'minotaure': # hache
        return [shear(b, 5), fx(shift(shear(b, -2), -6, 0), slash_d), fx(shift(shear(b, -6), -10, 0), lambda d, q: (slash_d(d, q), star(d, q[0] + 2, mid, 7))),
                shift(b, -4, 0), b]
    if key == 'meduse':    # regard pétrifiant (magie)
        t = b.crop((0, y0, b.width, y0 + H // 4)).getbbox(); hx, hy = (t[0] + t[2]) // 2 - 4, y0 + int(H * .24); G = (90, 230, 140, 255)
        return [tint(b, (90, 230, 140), .2), fx(tint(b, (90, 230, 140), .35), lambda d, q: d.ellipse((hx - 3, hy - 3, hx + 3, hy + 3), fill=G)),
                fx(b, lambda d, q: beam(d, hx, hy, hx - 14, G)), fx(b, lambda d, q: beam(d, hx, hy, 3, G)),
                fx(b, lambda d, q: beam(d, hx, hy, 3, (190, 255, 210, 255))), tint(b, (90, 230, 140), .15)]
    if key == 'cerbere':   # souffle de feu (magie)
        hx, hy = head(b, .55)
        return [shear(b, 3), fx(tint(b, (255, 140, 40), .2), lambda d, q: fire(d, hx, hy, 8, 0)),
                fx(shift(b, -2, 0), lambda d, q: fire(d, hx - 2, hy, hx - 4, 2)), fx(shift(b, -2, 0), lambda d, q: fire(d, hx - 2, hy, hx - 8, 5)), b]
    raise KeyError(key)

def slash_d(d, q):
    x0, y0, x1, y1 = q; r = max(10, (y1 - y0) // 2); cx = max(x0 + r - 6, r + 1); cy = (y0 + y1) // 2 - 2
    box = (cx - r, cy - r, cx + r, cy + r)
    d.arc(box, 125, 235, fill=Y_, width=5); d.arc((box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1), 135, 225, fill=W_, width=3)

def frames(base, key):
    b = pad(base)
    idle = [breathe(b, d) for d in (0, 1, 2, 1)]
    hit = [tint(b, (255, 255, 255), .85), tint(shift(b, 4, 0), (224, 69, 47), .35), shift(b, 2, 0)]
    return {'repos': idle, 'attaque': ATK(key, b), 'coup': hit}

def mimic_frames():
    f, o = pad(R.mimic(False).im), pad(R.mimic(True).im)
    idle = [f, shift(f, 1, 0), f, shift(f, 0, 0)]
    idle[3] = Image.new('RGBA', f.size); idle[3].paste(f, (-1, 0), f)
    atk = [shift(f, 2, 0), breathe(o, 2), fx(shift(o, -8, 0), lambda d, q: star(d, q[0] + 2, (q[1] + q[3]) // 2, 8)), shift(o, -3, 0), f]
    hit = [tint(o, (255, 255, 255), .85), tint(shift(o, 4, 0), (224, 69, 47), .35), shift(f, 2, 0)]
    return {'repos': idle, 'attaque': atk, 'coup': hit}

def mimic_open_frames():
    f, o = pad(R.mimic(False).im), pad(R.mimic(True).im)
    idle = [breathe(o, d) for d in (0, 1, 2, 1)]
    atk = [shift(o, 3, 0), breathe(o, 3), fx(shift(o, -8, 0), lambda d, q: star(d, q[0] + 2, (q[1] + q[3]) // 2, 8)), shift(o, -3, 0), o]
    hit = [tint(o, (255, 255, 255), .85), tint(shift(o, 4, 0), (224, 69, 47), .35), shift(o, 2, 0)]
    return {'repos': idle, 'attaque': atk, 'coup': hit}

def sheet(fr):
    fw, fh = fr['repos'][0].size; n = max(len(v) for v in fr.values())
    s = Image.new('RGBA', (fw * n, fh * 3), (0, 0, 0, 0))
    for r, k in enumerate(('repos', 'attaque', 'coup')):
        for c, im in enumerate(fr[k]): s.alpha_composite(im, (c * fw, r * fh))
    return s, fw, fh

if __name__ == '__main__':
    os.makedirs('out/anim', exist_ok=True)
    V.P.update({'mouth': (90, 20, 24), 'redH': (230, 110, 90)}); V.BASE.update({'mouth': (90, 20, 24), 'redH': (230, 110, 90)})
    meta = {}
    jobs = []
    for key, *_ in ENN:
        for t, name in ((1, 'normal'), (2, 'veteran'), (3, 'corrompu')): jobs.append((f'{key}_{name}', lambda k=key, t=t: make(k, t)))
        for kind in ('champion', 'shiny'): jobs.append((f'{key}_{kind}', lambda k=key, kd=kind: R.make_rare(k, kd)))
    for name, fn in jobs:
        fr = frames(fn().im, name.split('_')[0]); s, fw, fh = sheet(fr); s.save(f'out/anim/{name}.png'); meta[name] = {'cadre': [fw, fh], 'images': [len(fr[k]) for k in ('repos', 'attaque', 'coup')]}
    fr = mimic_frames(); s, fw, fh = sheet(fr); s.save('out/anim/mimic.png'); meta['mimic'] = {'cadre': [fw, fh], 'images': [len(fr[k]) for k in ('repos', 'attaque', 'coup')]}
    fr = mimic_open_frames(); s, fw, fh = sheet(fr); s.save('out/anim/mimic_ouvert.png'); meta['mimic_ouvert'] = {'cadre': [fw, fh], 'images': [len(fr[k]) for k in ('repos', 'attaque', 'coup')]}
    json.dump({'lignes': ['repos', 'attaque', 'coup'], 'planches': meta}, open('out/anim/sheets.json', 'w'), indent=1)
    # aperçu
    prev = [Image.open(f'out/anim/{k}_normal.png') for k, *_ in ENN] + [Image.open('out/anim/mimic.png')]
    W = sum(p.width for p in prev[:3]) * 2 + 60
    print(len(meta), 'sheets')
