from sprites import S, P, hero, forge, shade_round
from PIL import Image
import math, random

P.update({'marble': (236, 230, 216), 'marbleS': (186, 176, 160), 'marbleH': (252, 250, 244),
 'sky': (246, 214, 162), 'sky2': (240, 196, 140), 'sun': (250, 184, 92), 'hill1': (214, 178, 128), 'hill2': (196, 156, 104), 'hill3': (176, 134, 86),
 'ground': (190, 150, 100), 'groundS': (160, 122, 78), 'path': (220, 196, 156), 'pathS': (184, 158, 118),
 'olive': (110, 130, 70), 'oliveS': (76, 94, 48), 'oliveH': (150, 168, 96), 'trunk': (96, 70, 44),
 'purple': (122, 84, 140), 'purpleS': (84, 54, 100), 'purpleH': (168, 128, 184),
 'sea': (98, 156, 196), 'seaS': (76, 132, 176), 'seaH': (150, 196, 222), 'land': (232, 208, 160), 'landS': (204, 176, 124),
 'fog': (241, 226, 200), 'fogS': (222, 204, 176), 'cave': (44, 34, 28), 'cave2': (60, 46, 36), 'cave3': (78, 60, 46), 'floor': (92, 68, 48), 'floorS': (70, 52, 38),
 'awnR': (196, 64, 44), 'awnW': (240, 230, 210), 'ampho': (176, 92, 52), 'flag': (40, 110, 180)})

def temple():
    s = S(64, 56)
    s.rect(4, 48, 59, 55, 'marbleS'); s.rect(6, 46, 57, 49, 'marble'); s.rect(8, 44, 55, 46, 'marbleH')
    for x in range(10, 55, 8):
        s.rect(x, 22, x+4, 43, 'marble'); s.rect(x+3, 22, x+4, 43, 'marbleS'); s.rect(x, 22, x, 43, 'marbleH')
        s.rect(x-1, 20, x+5, 21, 'marbleS'); s.rect(x-1, 43, x+5, 44, 'marbleS')
    s.rect(6, 15, 57, 19, 'marble'); s.rect(6, 18, 57, 19, 'marbleS')
    for x in range(8, 56, 4): s.rect(x, 16, x+1, 17, 'blue' if (x//4) % 2 else 'tile')
    s.poly([(4,15),(32,2),(59,15)], 'marble'); s.poly([(32,2),(59,15),(46,15)], 'marbleS'); s.line([(4,15),(32,2)], 'marbleH')
    s.poly([(14,13),(32,5),(50,13)], 'tile'); s.ell(29, 7, 35, 13, 'gold'); s.px(31, 9, 'glow')
    s.rect(26, 26, 37, 43, 'dark'); s.rect(29, 30, 34, 43, 'gold'); s.rect(30, 32, 33, 43, 'goldH'); s.px(31, 30, 'glow')
    s.outline(); return s

def stade():
    s = S(72, 48)
    for x in range(6, 67, 6):
        s.rect(x, 6, x+2, 20, 'marble'); s.rect(x+2, 6, x+2, 20, 'marbleS')
    s.rect(4, 4, 68, 6, 'marbleS'); s.rect(4, 18, 68, 22, 'stoneS')
    for i, x in enumerate((10, 36, 62)):
        s.line([(x, 4), (x, -4)], 'wood'); s.rect(x+1, -4, x+6, -1, 'flag' if i != 1 else 'red')
    s.ell(2, 16, 69, 47, 'out'); s.ell(3, 17, 68, 46, 'tile'); s.ell(4, 18, 67, 45, 'tileS')
    s.ell(5, 19, 66, 44, 'tile'); s.ell(14, 24, 57, 39, 'grassS'); s.ell(15, 25, 56, 38, 'grass')
    s.d.ellipse([9, 21, 62, 42], outline=s.c('awnW'))
    for x in range(24, 48, 6): s.px(x, 31, 'grassS'); s.px(x+2, 33, 'oliveH')
    s.rect(34, 20, 37, 24, 'awnW')
    s.outline(); return s

def agora():
    s = S(72, 50)
    s.rect(2, 10, 69, 13, 'tile'); s.poly([(0,10),(8,2),(63,2),(71,10)], 'tile'); s.poly([(40,2),(63,2),(71,10),(48,10)], 'tileS')
    for x in range(4, 68, 4): s.line([(x, 3), (x-2, 9)], 'tileS')
    s.rect(2, 13, 69, 15, 'marbleS')
    for x in range(5, 68, 8):
        s.rect(x, 15, x+3, 36, 'marble'); s.rect(x+3, 15, x+3, 36, 'marbleS')
    s.rect(4, 16, 67, 36, 'stoneS') if False else None
    for x in range(9, 64, 8): s.rect(x, 16, x+3, 36, 'cave3')
    s.rect(2, 36, 69, 39, 'marbleS')
    for i, x in enumerate((8, 40)):
        for k in range(0, 22, 4): s.rect(x+k, 38, x+k+1, 42, 'awnR' if (k//4+i) % 2 == 0 else 'awnW')
        s.rect(x-1, 42, x+23, 43, 'wood'); s.line([(x, 43), (x, 48)], 'wood'); s.line([(x+22, 43), (x+22, 48)], 'wood')
        for k in range(3): shade_round(s, x+5+k*6, 46, 2, 'fire' if i else 'oliveH', 'fireS' if i else 'oliveS', 'fireH' if i else 'olive')
    for x in (34, 66):
        s.ell(x-3, 41, x+3, 48, 'ampho'); s.rect(x-1, 38, x+1, 41, 'ampho'); s.px(x-2, 43, 'tileH')
    s.outline(); return s

def olive(s, x, y):
    s.rect(x+4, y+8, x+5, y+14, 'trunk')
    for (dx, dy, r, k) in ((0,4,4,'oliveS'),(7,3,4,'olive'),(3,0,4,'olive'),(4,3,3,'oliveH')): s.ell(x+dx-r+2, y+dy-r+2, x+dx+r+2, y+dy+r+2, k)

def harpie():
    s = S(56, 52)
    for side in (-1, 1):
        cx = 28 + side*6
        pts = [(cx, 18), (cx+side*24, 2), (cx+side*26, 12), (cx+side*22, 18), (cx+side*24, 26), (cx+side*14, 28)]
        s.poly(pts, 'purple')
        for k in range(4): s.line([(cx+side*(8+k*4), 14+k), (cx+side*(12+k*4), 24)], 'purpleS')
        s.line([(cx, 18), (cx+side*24, 2)], 'purpleH')
    s.poly([(22,20),(34,20),(36,38),(20,38)], 'purpleS'); s.poly([(23,20),(30,20),(29,36),(21,36)], 'purple')
    shade_round(s, 28, 14, 6, 'skin', 'skinS', 'skinH')
    s.rect(22, 6, 34, 9, 'dark'); s.rect(21, 8, 23, 18, 'dark'); s.rect(33, 8, 35, 18, 'dark')
    s.px(26, 14, 'red'); s.px(30, 14, 'red'); s.line([(26,18),(30,18)], 'skinS')
    for x in (24, 31):
        s.line([(x, 38), (x, 44)], 'gold'); s.line([(x-2, 46), (x, 44)], 'goldS'); s.line([(x+2, 46), (x, 44)], 'goldS')
    s.outline(); return s

def icon(kind):
    s = S(16, 16)
    if kind == 'glaive':
        s.line([(3, 12), (12, 3)], 'steel', 2); s.line([(4, 12), (12, 4)], 'steelH'); s.line([(2, 10), (6, 14)], 'gold', 2); s.rect(1, 13, 3, 15, 'leather')
    elif kind == 'bouclier':
        shade_round(s, 8, 8, 6, 'bro', 'broS', 'broH', 'broL'); s.poly([(6,10),(8,5),(10,10)], 'out')
    elif kind == 'casque':
        s.d.pieslice([3, 4, 13, 14], 180, 360, fill=s.c('bro')); s.rect(3, 9, 5, 13, 'bro'); s.rect(11, 9, 13, 13, 'broS'); s.px(5, 6, 'broL')
        s.line([(3, 3), (8, 1), (13, 3)], 'blue', 2)
    elif kind == 'armure':
        s.rect(4, 3, 11, 13, 'bro'); s.rect(9, 3, 11, 13, 'broS'); s.rect(4, 3, 5, 12, 'broH'); s.line([(8, 5), (8, 11)], 'broS'); s.rect(2, 3, 3, 6, 'bro'); s.rect(12, 3, 13, 6, 'broS')
    else:
        s.d.arc([3, 1, 13, 9], 0, 180, fill=s.c('goldS')); shade_round(s, 8, 11, 3, 'blue', 'blueS', 'blueH')
    s.outline(); return s

def village():
    W, H = 195, 215; s = S(W, H)
    for y in range(H):
        k = 'sky' if y < 40 else 'sky2'
        s.line([(0, y), (W, y)], k)
    for y in range(38, 44, 2):
        for x in range(y % 4, W, 4): s.px(x, y, 'sky2' if y < 40 else 'sky')
    shade_round(s, 152, 26, 12, 'sun', 'sun', 'fireH')
    for (cx, cy) in ((30, 18), (100, 12)):
        s.ell(cx, cy, cx+20, cy+6, 'marbleH'); s.ell(cx+6, cy-3, cx+16, cy+4, 'marbleH')
    s.poly([(0,70),(40,52),(80,62),(120,48),(160,58),(195,50),(195,215),(0,215)], 'hill1')
    s.poly([(0,96),(50,84),(110,92),(160,80),(195,88),(195,215),(0,215)], 'hill2')
    s.poly([(0,128),(70,118),(130,124),(195,116),(195,215),(0,215)], 'hill3')
    s.poly([(0,150),(195,144),(195,215),(0,215)], 'ground')
    random.seed(3)
    for _ in range(140):
        x, y = random.randrange(W), random.randrange(150, H); s.px(x, y, 'groundS')
    s.poly([(84,215),(112,215),(104,150),(92,150)], 'path')
    for y in range(152, 215, 5):
        for x in range(80, 116, 6): s.px(x + (y//5) % 3, y, 'pathS')
    for (x, y) in ((4, 112), (170, 104), (42, 132), (150, 128), (178, 150)): olive(s, x, y)
    s.im.alpha_composite(temple().im, (66, 40))
    s.im.alpha_composite(forge(2).im, (-2, 96))
    s.im.alpha_composite(stade().im, (122, 120))
    s.im.alpha_composite(agora().im, (2, 162))
    s.im.alpha_composite(hero(2).im, (74, 116))
    return s

def carte():
    W, H = 195, 250; s = S(W, H)
    s.rect(0, 0, W, H, 'sea')
    random.seed(5)
    for _ in range(60):
        x, y = random.randrange(W-6), random.randrange(H); s.line([(x, y), (x+3, y)], 'seaH' if random.random() < .5 else 'seaS')
    land = [(45,10),(150,10),(165,30),(155,60),(145,85),(125,95),(110,105),(116,130),(120,150),(102,159),(85,165),(75,150),(66,140),(56,160),(47,168),(35,168),(24,160),(30,140),(36,120),(23,107),(10,90),(17,65),(24,40),(15,25),(20,11)]
    s.poly([(x+2, y+3) for x, y in land], 'landS'); s.poly(land, 'land'); s.d.polygon(land, outline=s.c('pathS'))
    s.poly([(60,200),(85,193),(115,196),(135,199),(140,206),(127,216),(100,215),(75,215),(60,209)], 'land')
    s.ell(150, 105, 180, 125, 'land')
    for _ in range(160):
        x, y = random.randrange(W), random.randrange(H)
        if s.im.getpixel((x, y))[:3] == P['land']: s.px(x, y, 'landS')
    for (x, y, w, h) in ((95, 25, 14, 20), (107, 31, 12, 14), (40, 62, 10, 13), (50, 65, 8, 10)):
        s.poly([(x, y+h), (x+w//2, y), (x+w, y+h)], 'stone'); s.poly([(x+w//2, y), (x+w, y+h), (x+w//2+1, y+h)], 'stoneS'); s.px(x+w//2, y+1, 'marbleH')
    s.poly([(161,116),(165,106),(169,116)], 'tileS'); s.px(165, 104, 'fire')
    for (x, y) in ((96, 112), (104, 116), (92, 118), (100, 121)): shade_round(s, x, y, 3, 'olive', 'oliveS', 'oliveH')
    for (a, b) in (((69, 136), (98, 120)), ((65, 131), (50, 84)), ((74, 130), (106, 50))):
        for t in range(0, 21):
            x = a[0] + (b[0]-a[0])*t/20; y = a[1] + (b[1]-a[1])*t/20 - math.sin(t/20*math.pi)*6
            if t % 2 == 0: s.px(int(x), int(y), 'out')
    for (cx, cy, rx, ry) in ((165, 113, 26, 18), (152, 123, 17, 11), (100, 205, 46, 17), (30, 150, 26, 20), (20, 165, 17, 13)):
        for y in range(cy-ry, cy+ry+1):
            for x in range(cx-rx, cx+rx+1):
                d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
                if d <= 1 and (d < .7 or (x+y) % 2 == 0): s.px(x, y, 'fog' if d < .5 or (x*y) % 3 else 'fogS')
    for (x, y, k) in ((69, 136, 'blue'), (50, 81, 'tile'), (98, 118, 'marbleH'), (106, 48, 'marbleH')):
        s.ell(x-3, y+1, x+3, y+3, 'landS'); s.line([(x, y-12), (x, y+2)], 'out'); s.poly([(x+1, y-12), (x+9, y-9), (x+1, y-6)], k); s.line([(x+1, y-12), (x+9, y-9)], 'out'); s.line([(x+1, y-6), (x+9, y-9)], 'out')
    for (x, y) in ((58, 128), (63, 124), (72, 124)):
        s.rect(x, y, x+5, y+4, 'marbleH'); s.poly([(x-1, y), (x+2, y-3), (x+6, y)], 'tile')
    s.ell(42, 86, 52, 94, 'dark'); s.rect(42, 90, 52, 94, 'dark'); s.ell(44, 88, 50, 94, 'out')
    for (x, y) in ((162, 111), (97, 202), (27, 150)):
        s.rect(x, y, x+6, y+5, 'marbleH'); s.rect(x+1, y-3, x+1, y, 'out'); s.rect(x+5, y-3, x+5, y, 'out'); s.rect(x+2, y-4, x+4, y-4, 'out'); s.px(x+3, y+2, 'out')
    return s

def combat(actors=True):
    W, H = 195, 150; s = S(W, H)
    for y in range(H): s.line([(0, y), (W, y)], 'cave' if y < 40 else ('cave2' if y < 100 else 'cave'))
    random.seed(9)
    for row, y in enumerate(range(30, 112, 8)):
        for x in range(-((row % 2) * 7), W, 14):
            s.d.rectangle([x, y, x+12, y+6], outline=s.c('cave'))
            if random.random() < .3: s.rect(x+2, y+2, x+5, y+3, 'cave3')
    for x in range(0, W, 9):
        h = random.randrange(6, 22); s.poly([(x, 0), (x+8, 0), (x+4, h)], 'cave'); s.line([(x+1, 0), (x+4, h)], 'cave3')
    s.rect(0, 112, W, H, 'floor')
    for y in range(114, H, 7):
        for x in range((y // 7) % 2 * 9, W, 18): s.rect(x, y, x+16, y+5, 'floorS'); s.rect(x+1, y, x+15, y, 'cave3')
    for tx in (18, 104):
        s.rect(tx, 54, tx+2, 70, 'wood'); s.rect(tx-2, 52, tx+4, 54, 'steelS')
        s.ell(tx-3, 40, tx+5, 53, 'fire'); s.ell(tx-1, 44, tx+3, 52, 'fireH'); s.px(tx+1, 46, 'glow')
        for r in range(14, 24, 3):
            for a in range(0, 360, 20):
                x = int(tx+1 + r*math.cos(math.radians(a))); y = int(48 + r*math.sin(math.radians(a)))
                if 0 <= x < W and 0 <= y < 112 and (x+y) % 3 == 0: s.px(x, y, 'cave3')
    s.ell(30, 140, 70, 146, 'cave'); s.ell(128, 140, 168, 146, 'cave')
    if not actors: return s
    from PIL import ImageOps
    h = hero(2, 'attack', 0); s.im.alpha_composite(ImageOps.mirror(h.im), (22, 80))
    s.line([(60, 110), (96, 110)], 'wood'); s.line([(60, 111), (96, 111)], 'woodS'); s.poly([(96,107),(104,110),(96,114)], 'steelH'); s.d.polygon([(96,107),(104,110),(96,114)], outline=s.c('out'))
    s.im.alpha_composite(harpie().im, (118, 44))
    for (x, y) in ((112, 66), (116, 60), (110, 72), (120, 70)): s.px(x, y, 'fireH')
    return s

def save(sc, name, f):
    sc.big(f).save(f'out/{name}.png')

save(village(), 'village', 2)
save(carte(), 'carte', 2)
save(combat(), 'combat', 2)
for k in ('glaive', 'bouclier', 'casque', 'armure', 'amulette'): save(icon(k), 'ic_' + k, 4)
print('ok')
