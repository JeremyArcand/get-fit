"""Héros vu de dos qui marche (4 images × 3 rangs) → heros_dos.png (24×36 par image)."""
from PIL import Image, ImageDraw
P = {'out': (34, 26, 22), 'skin': (226, 170, 120), 'skinS': (184, 124, 84), 'bro': (200, 136, 56), 'broS': (150, 96, 36), 'broH': (240, 190, 100),
     'red': (190, 56, 40), 'redS': (140, 36, 26), 'cloth': (232, 220, 196), 'clothS': (196, 180, 150), 'crest': (60, 120, 220), 'crestS': (36, 80, 160),
     'wood': (132, 88, 48), 'steel': (220, 224, 230), 'leather': (120, 80, 46), 'cape': (40, 70, 140), 'capeS': (26, 46, 100), 'gold': (232, 180, 56)}
W, H = 24, 36

def outline(im):
    a = im.load(); add = []
    for y in range(H):
        for x in range(W):
            if a[x, y][3] == 0 and any(0 <= x + dx < W and 0 <= y + dy < H and a[x + dx, y + dy][3] > 200 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): add.append((x, y))
    for x, y in add: a[x, y] = P['out'] + (255,)

def frame(f, tier):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); c = lambda k: P[k] + (255,)
    bob = (0, 1, 0, 1)[f]; L = (0, -2, 0, 1)[f]; R = (0, 1, 0, -2)[f]
    tun, tunS = (('cloth', 'clothS') if tier == 1 else ('red', 'redS'))
    # jambes (la jambe qui avance remonte un peu)
    d.rectangle([8, 26 + L, 10, 33 + L], fill=c('skin')); d.rectangle([13, 26 + R, 15, 33 + R], fill=c('skinS'))
    d.rectangle([8, 32 + L, 10, 33 + L], fill=c('leather')); d.rectangle([13, 32 + R, 15, 33 + R], fill=c('leather'))
    if tier == 3:  # cape
        d.polygon([(6, 12 + bob), (17, 12 + bob), (19, 29 + bob), (4, 29 + bob)], fill=c('cape')); d.polygon([(12, 12 + bob), (17, 12 + bob), (19, 29 + bob), (13, 29 + bob)], fill=c('capeS'))
    # jupe à lanières + dos
    d.rectangle([7, 21 + bob, 16, 26 + bob], fill=c(tun))
    for x in range(8, 16, 2): d.line([(x, 22 + bob), (x, 26 + bob)], fill=c(tunS))
    if tier != 3:
        d.rectangle([7, 12 + bob, 16, 21 + bob], fill=c('bro' if tier > 1 else tun)); d.rectangle([13, 12 + bob, 16, 21 + bob], fill=c('broS' if tier > 1 else tunS))
        d.line([(11, 13 + bob), (11, 20 + bob)], fill=c('broS' if tier > 1 else tunS))
    # bras droit + lance
    d.rectangle([17, 14 + bob, 18, 20 + bob], fill=c('skinS'))
    d.line([(19, 1 + bob), (19, 34 + bob)], fill=c('wood')); d.polygon([(18, 3 + bob), (19, 0 + bob), (20, 3 + bob)], fill=c('steel'))
    # bouclier (dos du bouclier, à gauche)
    d.ellipse([0, 12 + bob, 8, 25 + bob], fill=c('bro')); d.ellipse([1, 13 + bob, 7, 24 + bob], fill=c('leather')); d.line([(2, 18 + bob), (6, 18 + bob)], fill=c('wood'))
    if tier == 3: d.ellipse([0, 12 + bob, 8, 25 + bob], outline=c('gold'))
    # nuque + casque + crête
    d.rectangle([9, 9 + bob, 14, 12 + bob], fill=c('skinS'))
    d.ellipse([7, 2 + bob, 16, 11 + bob], fill=c('bro')); d.ellipse([12, 3 + bob, 16, 10 + bob], fill=c('broS')); d.point((9, 4 + bob), fill=c('broH'))
    d.rectangle([10, -1 + bob, 13, 5 + bob], fill=c('crest')); d.rectangle([12, -1 + bob, 13, 5 + bob], fill=c('crestS'))
    outline(im); return im

sheet = Image.new('RGBA', (W * 4, H * 3))
for t in (1, 2, 3):
    for f in range(4): sheet.alpha_composite(frame(f, t), (f * W, (t - 1) * H))
sheet.save('out/heros_dos.png'); sheet.resize((W * 4 * 4, H * 3 * 4), Image.NEAREST).save('/tmp/hd.png'); print('ok')
