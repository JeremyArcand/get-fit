from PIL import Image, ImageDraw
import math, random

W, H = 195, 1000
im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
C = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) + (255,)
def px(x, y, c):
    if 0 <= x < W and 0 <= y < H: im.putpixel((int(x), int(y)), C(c))
def rect(x0, y0, x1, y1, c): d.rectangle([x0, y0, x1, y1], fill=C(c))
def ell(x0, y0, x1, y1, c): d.ellipse([x0, y0, x1, y1], fill=C(c))
def poly(p, c): d.polygon(p, fill=C(c))
def line(p, c, w=1): d.line(p, fill=C(c), width=w)
R = random.Random(4)

# zones (du bas vers le haut) : y0, y1, couleurs de fond
ZONES = [
 ('village', 860, 1000, '#7ed957', '#5fbf3f'),
 ('arcadie', 700, 860, '#3fa34d', '#2f8a3e'),
 ('parnasse', 550, 700, '#8fa6c8', '#6f86ad'),
 ('volcan', 400, 550, '#5a2a2a', '#3e1c1c'),
 ('crete', 260, 400, '#38c6d9', '#1fa6c0'),
 ('olympe', 120, 260, '#bfe3ff', '#9ccbf0'),
 ('enfers', 0, 120, '#3a1f5c', '#26133f'),
]
for name, y0, y1, a, b in ZONES:
    rect(0, y0, W, y1, a)
    for _ in range(260): px(R.randrange(W), R.randrange(y0, y1), b)
# fondus entre zones (tramage)
for _, y0, _, a, _ in ZONES[:-1]:
    pass
for i in range(len(ZONES) - 1):
    yb = ZONES[i][1]; up = ZONES[i + 1][3]
    for y in range(yb - 8, yb):
        for x in range(W):
            if (x + y) % 2 == 0 and R.random() < (yb - y) / 8: px(x, y, up)

def tree(x, y, s=1, k=('#2f8a3e', '#56c05a', '#1c5e2a')):
    rect(x - 1, y, x + 1, y + 5 * s, '#6b4226')
    ell(x - 6 * s, y - 8 * s, x + 6 * s, y + 3 * s, k[2]); ell(x - 6 * s, y - 9 * s, x + 5 * s, y + 1 * s, k[0]); ell(x - 4 * s, y - 8 * s, x + 1 * s, y - 3 * s, k[1])
def pine(x, y):
    rect(x, y, x + 1, y + 3, '#5a3a22')
    for i, w in enumerate((7, 5, 3)): poly([(x - w, y - i * 4), (x + 1 + w, y - i * 4), (x + 0.5, y - i * 4 - 7)], '#1f6b3a' if i % 2 else '#2b8a48')
def house(x, y, roof='#e0452f'):
    rect(x, y, x + 9, y + 7, '#fff3dc'); rect(x + 7, y, x + 9, y + 7, '#e8d3b0'); poly([(x - 2, y), (x + 4.5, y - 6), (x + 11, y)], roof); rect(x + 3, y + 3, x + 5, y + 7, '#7a4a2a')
def flower(x, y, c): px(x, y, c); px(x + 1, y, c); px(x, y + 1, c); px(x + 1, y + 1, '#ffe14d')
def mountain(x, y, w, h, base='#7d8db0', shade='#5c6c90', snow=None):
    poly([(x, y), (x + w / 2, y - h), (x + w, y)], base); poly([(x + w / 2, y - h), (x + w, y), (x + w / 2 + 2, y)], shade)
    if snow: poly([(x + w / 2 - w / 7, y - h + h / 3), (x + w / 2, y - h), (x + w / 2 + w / 7, y - h + h / 3), (x + w / 2, y - h + h / 4)], snow)
def temple(x, y, c='#fff6e0', roof='#ffcf3a'):
    rect(x, y, x + 22, y + 2, '#d9c7a4')
    for cx in range(x + 2, x + 21, 5): rect(cx, y - 10, cx + 2, y, c)
    rect(x, y - 13, x + 22, y - 10, roof); poly([(x - 1, y - 13), (x + 11, y - 20), (x + 23, y - 13)], roof)

# --- village / prairie
rect(0, 930, W, 936, '#4fb3ff'); line([(0, 931), (W, 933)], '#a8dcff')
for x in range(0, W, 3): px(x, 934, '#2f8de0')
for (x, y, r) in ((20, 900, '#e0452f'), (34, 908, '#2f7de0'), (150, 960, '#e0452f'), (165, 952, '#f08a24'), (24, 975, '#e0452f')): house(x, y, r)
for _ in range(70): flower(R.randrange(W - 2), R.randrange(865, 1000), R.choice(['#ff5d8f', '#ffffff', '#b07dff', '#ff9a3d']))
for (x, y) in ((176, 880), (8, 950), (182, 990), (60, 870)): tree(x, y)
# --- forêt d'Arcadie
for _ in range(46):
    x, y = R.randrange(4, W - 4), R.randrange(712, 860)
    if abs(x - (97 + 55 * math.sin(y / 58))) > 18: tree(x, y, 1, R.choice([('#2f8a3e', '#56c05a', '#1c5e2a'), ('#3aa04a', '#7ad66a', '#226b31'), ('#4a9a2a', '#9ee05a', '#2e6a1a')]))
for (x, y) in ((40, 780), (150, 740), (120, 830)): ell(x, y, x + 4, y + 3, '#ff3b3b'); px(x + 1, y + 1, '#ffffff'); rect(x + 1, y + 3, x + 2, y + 5, '#fff3dc')
temple(150, 800, '#fff6e0', '#56c05a')
# --- grottes du Parnasse
for (x, y, w, h) in ((-10, 640, 70, 70), (40, 610, 60, 50), (120, 650, 90, 80), (150, 600, 60, 40)): mountain(x, y + 40, w, h, '#7d8db0', '#5c6c90', '#ffffff')
for (x, y) in ((30, 655), (150, 690), (96, 588)):
    ell(x, y, x + 14, y + 12, '#1b1430'); rect(x, y + 6, x + 14, y + 12, '#1b1430'); ell(x + 3, y + 3, x + 11, y + 12, '#000000')
for (x, y) in ((22, 690), (60, 620), (170, 630), (110, 690)):
    poly([(x, y), (x + 2, y - 7), (x + 4, y)], '#c77dff'); poly([(x + 3, y), (x + 5, y - 5), (x + 7, y)], '#9d4edd'); px(x + 2, y - 5, '#ffffff')
rect(118, 560, 124, 640, '#7fd4ff');
for y in range(560, 640, 3): px(119 + (y % 4), y, '#ffffff')
ell(110, 636, 132, 646, '#bfe9ff')
# --- volcan d'Héphaïstos
poly([(20, 545), (98, 420), (176, 545)], '#4a2626'); poly([(98, 420), (176, 545), (110, 545)], '#331818')
poly([(82, 440), (98, 420), (114, 440)], '#ff5a1f'); ell(84, 414, 112, 428, '#ff8c2a'); ell(90, 416, 106, 424, '#ffe14d')
for (pts) in ([(96, 430), (88, 470), (94, 500), (82, 545)], [(102, 432), (116, 480), (110, 515), (124, 545)], [(98, 434), (60, 500), (40, 545)]):
    line(pts, '#ff5a1f', 3); line(pts, '#ffb02e', 1)
for _ in range(40):
    x, y = R.randrange(W), R.randrange(400, 550)
    if R.random() < .5: px(x, y, '#ff8c2a')
for (x, y, r) in ((92, 395, 7), (104, 385, 9), (96, 372, 6)): ell(x - r, y - r, x + r, y + r, '#8c7f86'); ell(x - r + 2, y - r + 1, x + r - 3, y + r - 4, '#b3a7ad')
for (x, y) in ((30, 470), (160, 455), (24, 520), (175, 520)): rect(x, y, x + 3, y + 8, '#1a0e0e'); px(x + 1, y - 1, '#ff5a1f')
# --- Labyrinthe de Crète
ell(20, 285, 175, 385, '#f5d98b'); ell(26, 290, 169, 378, '#ffe9a8')
mx, my = 58, 300
for i in range(7):
    d.rectangle([mx + i * 6, my + i * 5, mx + 80 - i * 6, my + 66 - i * 5], outline=C('#2e9e4a'), width=2)
for (x, y) in ((mx + 38, my), (mx + 80, my + 30), (mx + 40, my + 66), (mx, my + 30), (mx + 50, my + 10)): rect(x, y, x + 3, y + 2, '#ffe9a8')
for (x, y) in ((30, 330), (165, 300), (160, 360)):
    rect(x, y, x + 1, y + 10, '#8a5a2a')
    for a in (-60, -20, 20, 60, 180): line([(x, y), (x + 8 * math.cos(math.radians(a - 90)), y + 6 * math.sin(math.radians(a - 90)))], '#2fb04a', 2)
for _ in range(60):
    x, y = R.randrange(W), R.randrange(262, 400)
    if im.getpixel((x, y))[:3] in ((56, 198, 217), (31, 166, 192)): line([(x, y), (x + 3, y)], '#a8f0ff')
# --- Mont Olympe
for (x, y, w, h) in ((-20, 262, 100, 110), (60, 262, 110, 140), (130, 262, 90, 100)): mountain(x, y, w, h, '#a9b8d6', '#8796b8', '#ffffff')
temple(104, 132, '#ffffff', '#ffcf3a'); ell(98, 112, 136, 120, '#fff7c2')
for (x, y, w) in ((10, 150, 40), (140, 170, 44), (60, 200, 36), (20, 230, 30)):
    ell(x, y, x + w, y + 10, '#ffffff'); ell(x + 6, y - 5, x + w - 8, y + 6, '#ffffff'); line([(x + 4, y + 9), (x + w - 4, y + 9)], '#d6ecff')
for i, c in enumerate(('#ff5d5d', '#ffb02e', '#ffe14d', '#56c05a', '#4fb3ff', '#9d4edd')):
    d.arc([150 + i, 175 + i, 230 - i, 255 - i], 180, 270, fill=C(c), width=1)
# --- Les Enfers
line([(0, 80), (60, 70), (120, 86), (195, 74)], '#3dffb0', 4); line([(0, 80), (60, 70), (120, 86), (195, 74)], '#b8ffe6', 1)
rect(78, 16, 118, 60, '#120a20'); ell(78, 4, 118, 30, '#120a20'); ell(84, 12, 112, 30, '#7a2cff'); rect(84, 22, 112, 60, '#7a2cff'); ell(90, 18, 106, 30, '#c79bff')
for x in (70, 120): rect(x, 20, x + 6, 60, '#2a1840'); ell(x - 1, 12, x + 7, 22, '#ff5a1f'); px(x + 3, 14, '#ffe14d')
for _ in range(30): px(R.randrange(W), R.randrange(0, 115), '#c79bff')

# --- chemin sinueux
pathx = lambda y: 97 + 55 * math.sin(y / 58)
for y in range(8, 992):
    x = pathx(y); ell(x - 6, y - 1, x + 6, y + 1, '#7a5230')
for y in range(8, 992):
    x = pathx(y); ell(x - 5, y - 1, x + 5, y + 1, '#f4d58d')
for y in range(10, 990, 6):
    x = pathx(y); px(x - 2, y, '#e2b866'); px(x + 2, y + 3, '#e2b866')

base_im = im.copy()
# --- étapes
DIG = {'0': ['111', '101', '101', '101', '111'], '1': ['010', '110', '010', '010', '111'], '2': ['111', '001', '111', '100', '111'], '3': ['111', '001', '111', '001', '111'], '4': ['101', '101', '111', '001', '001'], '5': ['111', '100', '111', '001', '111'], '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '010', '010', '010'], '8': ['111', '101', '111', '101', '111'], '9': ['111', '101', '111', '001', '111']}
def num(n, cx, cy, c):
    s = str(n); w = len(s) * 4 - 1; x0 = cx - w // 2
    for i, ch in enumerate(s):
        for r, row in enumerate(DIG[ch]):
            for k, b in enumerate(row):
                if b == '1': px(x0 + i * 4 + k, cy - 2 + r, c)
nodes = []
ys = list(range(975, 20, -48))
CUR = 8
for i, y in enumerate(ys):
    n = i + 1; x = pathx(y); boss = n % 5 == 0
    r = 10 if boss else 8
    ell(x - r - 1, y - r + 1, x + r + 1, y + r + 3, '#00000055'[:7])
    if n < CUR: fill, ring, txt = ('#ffcf3a', '#b8860b', '#6b3e00')
    elif n == CUR: fill, ring, txt = ('#4fb3ff', '#1d5fa8', '#ffffff')
    elif n <= 10: fill, ring, txt = ('#ffffff', '#7a5230', '#7a5230')
    else: fill, ring, txt = ('#c9c2d6', '#6e6680', '#6e6680')
    if boss and n >= CUR: fill = '#ff5a5a' if n <= 10 else '#c9a0a0'; ring = '#8a1f1f'; txt = '#ffffff'
    ell(x - r - 1, y - r - 1, x + r + 1, y + r + 1, '#2a1a10'); ell(x - r, y - r, x + r, y + r, ring); ell(x - r + 1, y - r, x + r - 1, y + r - 2, fill)
    ell(x - r + 3, y - r + 2, x - r + 6, y - r + 4, '#ffffff')
    num(n, int(x), int(y), txt)
    if n < CUR:
        for k, sx in enumerate((-6, 0, 6)):
            sy = y + r + 3 - (2 if k == 1 else 0)
            for (dx, dy) in ((0, -2), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, 1), (1, 1), (0, -1)): px(x + sx + dx, sy + dy, '#ffe14d')
    if n > 10:
        lx, ly = int(x) + r - 2, int(y) - r - 2
        rect(lx, ly + 3, lx + 6, ly + 8, '#ffcf3a'); d.arc([lx + 1, ly, lx + 5, ly + 6], 180, 360, fill=C('#2a1a10')); px(lx + 3, ly + 5, '#2a1a10')
    nodes.append((n, x, y))
big = im.resize((W * 2, H * 2), Image.NEAREST)
big.save('out/saga.png')
print([(n, round(x / W * 100, 1), round(y / H * 100, 2)) for n, x, y in nodes if n in (5, 8, 10, 11, 15, 20)])

import json
base_im.resize((W * 2, H * 2), Image.NEAREST).save('out/saga_base.png')
json.dump({"width": W, "height": H, "scale": 2, "nodes": [{"n": n, "x": round(x, 1), "y": y, "boss": n % 5 == 0} for n, x, y in nodes],
  "regions": [{"id": z[0], "y0": z[1], "y1": z[2]} for z in ZONES]}, open('out/saga_nodes.json', 'w'), indent=1)
