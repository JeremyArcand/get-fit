"""Héros vu de dos qui marche (4 images × 3 rangs) → heros_dos.png (24×36 par image).
Rang 1 : gladiateur torse nu (débutant)  ·  Rang 2 : mirmillon (casque, manica, jambière)  ·  Rang 3 : champion (cuirasse, cape)."""
from PIL import Image
P = {
 'o': (30, 20, 18),
 'sk3': (246, 196, 146), 'sk2': (222, 158, 108), 'sk1': (184, 118, 76), 'sk0': (136, 80, 52),
 'hr2': (96, 60, 38), 'hr1': (66, 40, 26), 'hr0': (44, 26, 18),
 'le2': (156, 104, 60), 'le1': (118, 76, 42), 'le0': (84, 52, 28),
 're2': (214, 66, 52), 're1': (170, 42, 36), 're0': (118, 26, 26),
 'br3': (255, 226, 140), 'br2': (232, 176, 72), 'br1': (190, 128, 44), 'br0': (134, 84, 30),
 'st2': (236, 240, 246), 'st1': (178, 188, 202), 'st0': (112, 122, 140),
 'cl2': (238, 228, 204), 'cl1': (204, 188, 158),
 'bl2': (84, 140, 232), 'bl1': (52, 98, 196), 'bl0': (32, 62, 140),
}
W, H = 24, 36


class F:
    def __init__(s): s.a = [[None] * W for _ in range(H)]
    def p(s, x, y, k):
        if 0 <= x < W and 0 <= y < H and k: s.a[y][x] = P[k]
    def r(s, x0, y0, x1, y1, k):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.p(x, y, k)
    def row(s, y, x0, x1, k): s.r(x0, y, x1, y, k)
    def img(s):
        im = Image.new('RGBA', (W, H)); px = im.load()
        for y in range(H):
            for x in range(W):
                if s.a[y][x]: px[x, y] = s.a[y][x] + (255,)
        # contour sombre d'un pixel
        add = [(x, y) for y in range(H) for x in range(W) if px[x, y][3] == 0 and any(
            0 <= x + dx < W and 0 <= y + dy < H and px[x + dx, y + dy][3] and px[x + dx, y + dy][:3] != P['o'] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for x, y in add: px[x, y] = P['o'] + (255,)
        return im


def jambe(f, x, y0, lum, tier, gauche):
    """jambe de 3 px de large, du haut de la cuisse (y0) au pied."""
    hi, mid, lo = ('sk2', 'sk2', 'sk1') if lum else ('sk1', 'sk1', 'sk0')
    for y in range(y0, y0 + 10):
        f.row(y, x, x + 2, mid); f.p(x + 2, y, lo)
        if lum: f.p(x, y, hi if y < y0 + 4 else mid)
    f.r(x, y0 + 4, x + 2, y0 + 5, lo if not lum else 'sk1')          # creux du genou
    f.p(x + 1, y0 + 6, hi if lum else 'sk2')                          # mollet
    # sandales à lanières qui montent sur le mollet
    for y in (y0 + 7, y0 + 9): f.row(y, x, x + 2, 'le1')
    if tier == 2 and gauche:                                          # jambière de bronze (mirmillon)
        f.r(x, y0 + 5, x + 2, y0 + 8, 'br1'); f.p(x, y0 + 5, 'br3'); f.p(x, y0 + 6, 'br2'); f.p(x + 2, y0 + 8, 'br0')
    if tier == 3:
        f.r(x, y0 + 5, x + 2, y0 + 8, 'br2'); f.p(x, y0 + 5, 'br3'); f.p(x + 2, y0 + 7, 'br1'); f.p(x + 2, y0 + 8, 'br1')
    f.row(y0 + 10, x - (1 if gauche else 0), x + 2 + (0 if gauche else 1), 'le0')   # semelle


def frame(fi, tier):
    f = F()
    bob = (0, 1, 0, 1)[fi]          # le corps descend quand les pieds se croisent
    L = (0, -2, 0, 1)[fi]           # jambe gauche (côté bouclier)
    R = (0, 1, 0, -2)[fi]           # jambe droite
    sw = (0, 1, 0, -1)[fi]          # balancement du bras qui tient l'épée
    b = bob

    # ---- jambes ----
    jambe(f, 8, 25 + L, True, tier, True)
    jambe(f, 12, 25 + R, False, tier, False)

    # ---- cape (rang 3), derrière le corps ----
    if tier == 3:
        ond = (0, 1, 0, -1)[fi]
        for y in range(11 + b, 30 + b):
            t = (y - 11 - b) / 18
            x0 = round(6 - 2.2 * t) + (ond if y > 22 + b else 0); x1 = round(17 + 2.2 * t) + (ond if y > 22 + b else 0)
            f.row(y, x0, x1, 're1'); f.p(x0, y, 're2'); f.p(x0 + 1, y, 're2')
            f.p(x1, y, 're0'); f.p(x1 - 1, y, 're0')
            for xs in (9, 13):                                         # plis
                if y > 14 + b: f.p(xs + (ond if y > 22 + b else 0) + (1 if y > 24 + b else 0), y, 're0')
            if y > 14 + b: f.p(11 + (ond if y > 22 + b else 0), y, 're2')
        f.row(29 + b, 4 + ond, 19 + ond, 're0')

    # ---- pagne (subligaculum) + ceinture ----
    if tier != 3:
        for y in range(21 + b, 26 + b):
            f.row(y, 8, 15, 're1'); f.p(8, y, 're2'); f.p(15, y, 're0')
        f.p(11, 22 + b, 're0'); f.p(12, 23 + b, 're0'); f.p(11, 24 + b, 're0'); f.p(9, 23 + b, 're2')
        f.row(25 + b, 9, 14, 're0')
    else:  # ptéruges (lanières de cuir) sous la cape
        for y in range(25 + b, 28 + b): f.row(y, 7, 16, None)
    belt = ('br2', 'br1', 'br0') if tier >= 2 else ('le2', 'le1', 'le0')
    if tier != 3:
        f.row(19 + b, 8, 15, belt[1]); f.row(20 + b, 8, 15, belt[1]); f.row(19 + b, 8, 11, belt[0]); f.row(20 + b, 13, 15, belt[2])
        if tier == 2: f.row(18 + b, 8, 15, 'br1'); f.row(18 + b, 8, 10, 'br3')

    # ---- dos ----
    if tier < 3:
        rows = {11: (8, 15), 12: (6, 17), 13: (6, 17), 14: (6, 17), 15: (7, 16), 16: (7, 16), 17: (8, 15), 18: (8, 15)}
        for y, (x0, x1) in rows.items():
            f.row(y + b, x0, x1, 'sk2'); f.row(y + b, 12, x1, 'sk1')
            if 12 <= y <= 16: f.p(x1, y + b, 'sk0')
        f.row(11 + b, 8, 10, 'sk3'); f.row(12 + b, 7, 9, 'sk3'); f.p(6, 13 + b, 'sk3'); f.p(6, 14 + b, 'sk3')   # trapèze et épaule
        f.r(8, 14 + b, 9, 15 + b, 'sk3'); f.row(16 + b, 8, 10, 'sk1')                                       # omoplate gauche
        f.r(14, 14 + b, 15, 14 + b, 'sk2'); f.row(16 + b, 13, 14, 'sk0')                                    # omoplate droite
        for y in range(13, 19): f.p(11, y + b, 'sk1')                                                       # colonne
        f.p(9, 17 + b, 'sk3')
    else:  # cuirasse musclée sous la cape : seules les épaulières dépassent
        f.r(6, 11 + b, 8, 13 + b, 'br2'); f.p(6, 11 + b, 'br3'); f.r(15, 11 + b, 17, 13 + b, 'br1'); f.p(17, 13 + b, 'br0')
        f.row(11 + b, 9, 14, 'br1'); f.row(11 + b, 9, 10, 'br3')

    # ---- bras droit + glaive ----
    ax, ay = 18, 12 + b
    if tier == 2:   # manica : bras enroulé de bandes de tissu
        for y in range(ay, ay + 8): f.row(y, ax - 1, ax, 'cl2' if y % 2 else 'cl1')
        f.r(ax - 2, ay, ax, ay + 1, 'br2'); f.p(ax - 2, ay, 'br3')                              # petite épaulière
    else:
        for y in range(ay, ay + 8): f.row(y, ax - 1, ax, 'sk1'); f.p(ax - 1, y, 'sk2' if y < ay + 3 else 'sk1')
        f.p(ax, ay + 2, 'sk0'); f.p(ax - 1, ay + 4, 'sk0')
        if tier == 3: f.r(ax - 2, ay, ax, ay + 1, 'br2'); f.p(ax - 2, ay, 'br3')
    hy = ay + 8 + sw
    f.r(ax - 1, hy, ax, hy + 1, 'sk1' if tier != 2 else 'cl1')                         # poing
    # garde et lame du glaive, tenu pointe vers le bas, légèrement vers l'extérieur
    f.row(hy + 1, ax - 2, ax + 1, 'br1' if tier < 3 else 'br2')
    blade = ('st2', 'st1') if tier < 3 else ('br3', 'br2')
    for i in range(1, 7): f.p(ax, hy + 1 + i, blade[0]); f.p(ax + 1, hy + 1 + i, blade[1])
    f.p(ax, hy + 8, blade[1])                                                          # pointe
    f.p(ax - 1, hy - 1, 'le1' if tier < 3 else 'br1')                                   # pommeau

    # ---- bras gauche + bouclier (vu de dos : on voit l'intérieur et la poignée) ----
    if tier == 1:      # parma : petit bouclier rond en bois
        cx, cy, rx, ry = 4, 18 + b, 4, 5
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                d = ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2
                if d <= 1: f.p(x, y, 'le1' if d < .55 else 'le2' if x < cx else 'le0')
        f.row(cy, cx - 2, cx + 2, 'le0'); f.p(cx - 2, cy - 3, 'le2')
        f.r(cx + 3, cy - 1, cx + 4, cy + 1, 'sk2')                                      # main sur la poignée
    elif tier == 2:    # scutum : grand bouclier rectangulaire rouge, cerclé de bronze
        x0, x1, y0, y1 = 0, 6, 12 + b, 26 + b
        f.r(x0, y0, x1, y1, 'le1'); f.r(x0 + 1, y0 + 1, x1 - 1, y1 - 1, 'le0')
        f.row(y0, x0, x1, 'br2'); f.row(y1, x0, x1, 'br1')
        for y in range(y0, y1 + 1): f.p(x0, y, 'br2'); f.p(x1, y, 'br1')
        f.r(2, y0 + 6, 4, y0 + 7, 'le2'); f.r(5, y0 + 6, 6, y0 + 8, 'sk2')               # poignée + main
    else:              # hoplon de champion, cerclé d'or
        cx, cy, rx, ry = 4, 18 + b, 5, 7
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                d = ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2
                if d <= 1: f.p(x, y, 'br3' if d > .72 and x < cx else 'br1' if d > .72 else 'le1' if d < .4 else 'le0')
        f.r(cx - 1, cy - 1, cx + 1, cy, 'le2'); f.r(cx + 3, cy - 1, cx + 4, cy + 1, 'sk2')

    # ---- nuque et tête ----
    f.r(10, 9 + b, 13, 11 + b, 'sk1'); f.p(10, 9 + b, 'sk2'); f.p(10, 10 + b, 'sk2')
    if tier == 1:      # cheveux courts, oreilles
        rows = {2: (10, 13), 3: (9, 14), 4: (8, 15), 5: (8, 15), 6: (8, 15), 7: (8, 15), 8: (9, 14), 9: (10, 13)}
        for y, (x0, x1) in rows.items(): f.row(y + b, x0, x1, 'hr1'); f.row(y + b, 13, x1, 'hr0')
        f.p(10, 3 + b, 'hr2'); f.p(9, 4 + b, 'hr2'); f.p(10, 4 + b, 'hr2'); f.p(9, 5 + b, 'hr2'); f.p(11, 6 + b, 'hr2')
        f.p(12, 5 + b, 'hr0'); f.p(10, 7 + b, 'hr0')
        f.p(7, 6 + b, 'sk2'); f.p(7, 7 + b, 'sk1'); f.p(16, 6 + b, 'sk1'); f.p(16, 7 + b, 'sk0')     # oreilles
        f.row(9 + b, 10, 13, 'sk1'); f.p(10, 9 + b, 'sk2')
    else:              # casque de bronze à large bord + crête
        rows = {2: (10, 13), 3: (9, 14), 4: (8, 15), 5: (8, 15), 6: (8, 15), 7: (8, 15), 8: (8, 15)}
        for y, (x0, x1) in rows.items(): f.row(y + b, x0, x1, 'br2'); f.row(y + b, 13, x1, 'br1')
        f.p(15, 7 + b, 'br0'); f.p(15, 8 + b, 'br0'); f.p(9, 4 + b, 'br3'); f.p(10, 3 + b, 'br3'); f.p(9, 5 + b, 'br3')
        f.row(9 + b, 6, 17, 'br1'); f.row(9 + b, 6, 10, 'br2'); f.p(6, 9 + b, 'br3'); f.p(17, 9 + b, 'br0')     # bord
        cr = ('bl2', 'bl1', 'bl0') if tier == 2 else ('re2', 're1', 're0')
        f.p(11, 1 + b, cr[0]); f.p(12, 1 + b, cr[1])
        for y in range(-1, 8):  # crête qui suit le crâne
            f.p(11, y + b, cr[0] if y < 3 else cr[1]); f.p(12, y + b, cr[1] if y < 3 else cr[2])
        if tier == 3:          # panache qui dépasse et ondule
            f.p(11, -2 + b, cr[0]); f.p(13, 0 + b + (fi % 2), cr[1]); f.p(10, 0 + b, cr[0])
    return f.img()


sheet = Image.new('RGBA', (W * 4, H * 3))
for t in (1, 2, 3):
    for fi in range(4): sheet.alpha_composite(frame(fi, t), (fi * W, (t - 1) * H))
sheet.save('out/heros_dos.png')
sheet.resize((W * 4 * 6, H * 3 * 6), Image.NEAREST).save('/tmp/hd.png'); print('ok')
