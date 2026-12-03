from PIL import Image, ImageDraw
import math, random

P = {
 'out': (27, 20, 16), 'skin': (226, 170, 120), 'skinS': (184, 124, 84), 'skinH': (244, 204, 160),
 'eye': (40, 30, 24), 'wood': (122, 78, 40), 'woodS': (86, 52, 26), 'woodH': (160, 108, 58),
 'bro': (184, 121, 46), 'broS': (122, 74, 30), 'broH': (232, 176, 82), 'broL': (250, 222, 140),
 'gold': (224, 172, 50), 'goldS': (160, 110, 28), 'goldH': (252, 224, 120),
 'red': (176, 52, 34), 'redS': (120, 30, 22), 'redH': (220, 96, 64),
 'blue': (40, 110, 180), 'blueS': (24, 70, 128), 'blueH': (96, 160, 220),
 'cloth': (216, 196, 154), 'clothS': (170, 146, 104), 'clothH': (238, 224, 190),
 'steel': (196, 200, 206), 'steelS': (130, 136, 146), 'steelH': (240, 244, 248),
 'stone': (168, 156, 140), 'stoneS': (118, 108, 96), 'stoneH': (206, 196, 180),
 'tile': (186, 86, 52), 'tileS': (132, 56, 34), 'tileH': (224, 128, 86),
 'thatch': (196, 164, 88), 'thatchS': (148, 118, 56), 'thatchH': (226, 200, 128),
 'fire': (246, 134, 50), 'fireH': (255, 214, 92), 'fireS': (196, 64, 30),
 'smoke': (150, 140, 132), 'smokeH': (190, 182, 174), 'dark': (52, 40, 32), 'grass': (110, 140, 70), 'grassS': (78, 104, 50),
 'cape': (32, 60, 110), 'capeS': (20, 38, 74), 'glow': (255, 240, 170), 'leather': (140, 92, 54), 'leatherS': (100, 62, 34),
}

class S:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)
    def c(s, k): return P[k] + (255,)
    def rect(s, x0, y0, x1, y1, k): s.d.rectangle([x0, y0, x1, y1], fill=s.c(k))
    def ell(s, x0, y0, x1, y1, k): s.d.ellipse([x0, y0, x1, y1], fill=s.c(k))
    def poly(s, pts, k): s.d.polygon(pts, fill=s.c(k))
    def line(s, pts, k, w=1): s.d.line(pts, fill=s.c(k), width=w)
    def px(s, x, y, k):
        if 0 <= x < s.w and 0 <= y < s.h: s.im.putpixel((x, y), s.c(k))
    def outline(s, k='out'):
        a = s.im.load(); add = []
        for y in range(s.h):
            for x in range(s.w):
                if a[x, y][3] == 0:
                    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        nx, ny = x+dx, y+dy
                        if 0 <= nx < s.w and 0 <= ny < s.h and a[nx, ny][3] and a[nx, ny][:3] != P[k]:
                            add.append((x, y)); break
        for x, y in add: a[x, y] = P[k] + (255,)
    def big(s, f): return s.im.resize((s.w*f, s.h*f), Image.NEAREST)

def shade_round(s, cx, cy, r, base, sh, hi, hl=None):
    for y in range(cy-r, cy+r+1):
        for x in range(cx-r, cx+r+1):
            d = math.hypot(x-cx, y-cy)
            if d <= r + .3:
                lx, ly = (x-cx)/max(r,1), (y-cy)/max(r,1)
                v = -lx*.6 - ly*.8
                k = hi if v > .45 else (sh if v < -.35 else base)
                if hl and v > .8 and d < r*.75: k = hl
                s.px(x, y, k)

# ---------------- HERO ----------------
def hero(tier, pose='idle', bob=0):
    s = S(48, 64); b = bob
    T = {1: ('cloth','clothS','clothH'), 2: ('red','redS','redH'), 3: ('red','redS','redH')}[tier]
    if tier == 3:  # cape
        s.poly([(17,25+b),(31,25+b),(35,58),(13,58)], 'cape')
        s.poly([(27,26+b),(31,25+b),(35,58),(29,58)], 'capeS')
    # legs
    for lx in (19, 26):
        s.rect(lx, 45, lx+3, 57, 'skin'); s.rect(lx+3, 45, lx+3, 57, 'skinS')
    # greaves / sandals
    if tier >= 2:
        g = ('gold','goldS','goldH') if tier == 3 else ('bro','broS','broH')
        for lx in (19, 26):
            s.rect(lx, 49, lx+3, 56, g[0]); s.rect(lx, 49, lx, 56, g[2]); s.rect(lx+3, 49, lx+3, 56, g[1])
    for lx in (18, 26):
        s.rect(lx, 57, lx+4, 59, 'leather'); s.rect(lx, 59, lx+4, 59, 'leatherS')
    # tunic skirt
    s.poly([(16,37+b),(32,37+b),(34,47),(14,47)], T[0])
    for x in range(14, 35, 3): s.line([(x, 41+b), (x, 47)], T[1])
    s.line([(16,37+b),(14,47)], T[2])
    if tier == 3:
        s.rect(14, 46, 34, 47, 'gold')
    # torso
    if tier == 1:
        s.rect(17, 26+b, 31, 38+b, T[0]); s.rect(28, 26+b, 31, 38+b, T[1]); s.rect(17, 26+b, 18, 38+b, T[2])
        s.line([(18,26+b),(30,38+b)], 'leather', 2)
    else:
        g = ('gold','goldS','goldH','glow') if tier == 3 else ('bro','broS','broH','broL')
        s.rect(17, 26+b, 31, 38+b, g[0]); s.rect(28, 26+b, 31, 38+b, g[1]); s.rect(17, 26+b, 19, 37+b, g[2])
        s.line([(24,28+b),(24,36+b)], g[1]); s.line([(20,31+b),(23,31+b)], g[1]); s.line([(25,31+b),(28,31+b)], g[1])
        s.px(19, 27+b, g[3]); s.px(20, 27+b, g[3])
        s.rect(17, 37+b, 31, 38+b, 'leather')
        if tier == 3: s.rect(17, 37+b, 31, 37+b, 'goldH')
    # shoulders
    s.ell(14, 25+b, 19, 30+b, 'skin'); s.ell(29, 25+b, 34, 30+b, 'skin')
    # back arm (shield arm)
    s.rect(31, 29+b, 34, 38+b, 'skin'); s.rect(34, 29+b, 34, 38+b, 'skinS')
    # head
    shade_round(s, 24, 18+b, 6, 'skin', 'skinS', 'skinH')
    s.rect(22, 24+b, 26, 25+b, 'skinS')  # neck
    # face
    if tier < 3:
        s.px(22, 20+b, 'eye'); s.px(26, 20+b, 'eye'); s.px(21, 19+b, 'skinS'); s.px(27, 19+b, 'skinS'); s.line([(23,23+b),(25,23+b)], 'skinS')
    # helmet
    if tier == 1:
        s.d.pieslice([17, 11+b, 31, 25+b], 180, 360, fill=s.c('leather'))
        s.line([(17,18+b),(31,18+b)], 'leatherS'); s.px(20, 13+b, 'woodH'); s.px(21, 13+b, 'woodH')
    elif tier == 2:
        s.d.pieslice([17, 10+b, 31, 24+b], 180, 360, fill=s.c('bro'))
        s.rect(17, 17+b, 19, 22+b, 'bro'); s.rect(29, 17+b, 31, 22+b, 'broS'); s.rect(17, 16+b, 31, 17+b, 'broS')
        s.px(20, 12+b, 'broL'); s.px(21, 12+b, 'broH'); s.px(19, 13+b, 'broH')
        # crest
        for i in range(15):
            a = math.pi * (1 - i/14); x = 24 + int(8*math.cos(a)); y = 10+b - int(5*math.sin(a))
            s.rect(x-1, y-2, x+1, y, 'blue'); s.px(x, y-2, 'blueH')
        s.rect(23, 8+b, 25, 11+b, 'broS')
    else:
        s.d.pieslice([16, 9+b, 32, 25+b], 180, 360, fill=s.c('gold'))
        s.rect(16, 17+b, 32, 25+b, 'gold'); s.rect(29, 17+b, 32, 25+b, 'goldS')
        s.rect(20, 18+b, 28, 19+b, 'out'); s.rect(23, 19+b, 25, 24+b, 'out')  # T slit
        s.px(19, 11+b, 'glow'); s.px(20, 11+b, 'goldH'); s.px(18, 12+b, 'goldH'); s.rect(17, 14+b, 17, 22+b, 'goldH')
        for i in range(19):
            a = math.pi * (1 - i/18); x = 24 + int(10*math.cos(a)); y = 11+b - int(6*math.sin(a))
            s.rect(x-1, y-3, x+1, y, 'red'); s.px(x, y-3, 'redH')
        s.rect(23, 7+b, 25, 10+b, 'goldS')
    if tier < 3:
        s.px(22, 20+b, 'eye'); s.px(26, 20+b, 'eye'); s.line([(23,23+b),(25,23+b)], 'skinS')
    # shield
    if tier == 1:
        s.rect(32, 30+b, 41, 42+b, 'wood'); s.rect(32, 30+b, 41, 30+b, 'woodH')
        for x in (35, 38): s.line([(x, 31+b), (x, 42+b)], 'woodS')
        s.rect(32, 35+b, 41, 36+b, 'leatherS')
    else:
        R = 9 if tier == 2 else 11; cx, cy = 37, 37+b
        g = ('bro','broS','broH','broL') if tier == 2 else ('gold','goldS','goldH','glow')
        shade_round(s, cx, cy, R, g[0], g[1], g[2], g[3])
        s.d.ellipse([cx-R+2, cy-R+2, cx+R-2, cy+R-2], outline=s.c(g[1]))
        if tier == 2:
            s.poly([(cx-3,cy+3),(cx,cy-4),(cx+3,cy+3)], 'out'); s.poly([(cx-1,cy+3),(cx,cy),(cx+1,cy+3)], g[0])
        else:
            s.d.ellipse([cx-6, cy-6, cx+6, cy+6], fill=s.c('blue')); s.d.ellipse([cx-6, cy-6, cx+6, cy+6], outline=s.c('blueS'))
            for k in range(8):
                a = k*math.pi/4; s.line([(cx, cy), (cx+int(5*math.cos(a)), cy+int(5*math.sin(a)))], 'goldH')
            s.px(cx, cy, 'glow')
    # weapon arm + weapon
    if pose == 'none':
        pass
    elif pose == 'attack':
        s.rect(4, 29+b, 16, 32+b, 'skin'); s.rect(4, 32+b, 16, 32+b, 'skinS')
        s.line([(0, 30+b), (44, 30+b)], 'wood', 2) if False else None
        s.line([(1, 30+b), (14, 30+b)], 'wood'); s.line([(1, 31+b), (14, 31+b)], 'woodS')
        s.poly([(0,28+b),(-6,30+b),(0,33+b)], 'steel')
    else:
        s.rect(12, 28+b, 15, 40+b, 'skin'); s.rect(12, 28+b, 12, 40+b, 'skinH'); s.rect(12, 39+b, 15, 41+b, 'skinS')
        if tier == 1:
            s.line([(13, 40+b), (8, 24+b)], 'wood', 3); shade_round(s, 8, 23+b, 3, 'wood', 'woodS', 'woodH')
        elif tier == 2:
            s.line([(10, 3), (10, 60)], 'wood', 2); s.line([(11, 3), (11, 60)], 'woodS')
            s.poly([(10,-1),(8,4),(13,4)], 'steel'); s.px(10, 1, 'steelH'); s.rect(9, 4, 12, 5, 'broS')
        else:
            s.rect(13, 25+b, 14, 39+b, 'steel'); s.rect(13, 25+b, 13, 39+b, 'steelH')
            s.poly([(12,25+b),(15,25+b),(13,19+b)], 'steelH')
            s.rect(10, 38+b, 17, 39+b, 'gold')
            for (gx, gy) in ((11,21),(17,23),(10,28),(18,30)): s.px(gx, gy+b, 'glow')
    s.outline()
    return s

def hero_attack():
    s = S(64, 64)
    h = hero(2, 'idle_no_weapon' , 0)
    return None

# simpler dedicated attack frame for tier 2: lunge with spear forward
def hero2_attack(frame):
    s = hero(2, 'attack', 1 if frame == 1 else 0)
    big = S(64, 64); big.im.paste(s.im, (14, 0), s.im)
    if frame == 0:
        big.line([(2, 31), (28, 31)], 'wood'); big.line([(2, 32), (28, 32)], 'woodS')
        big.poly([(2,29),(-4,31),(2,34)], 'steel')
    else:
        big.line([(0, 31), (20, 31)], 'wood'); big.line([(0, 32), (20, 32)], 'woodS')
        for i, x in enumerate(range(0, 12, 3)): big.px(x, 27 - i % 2, 'steelH'); big.px(x+1, 36 + i % 2, 'steelH')
    big.outline()
    return big

# ---------------- FORGE ----------------
def forge(level):
    random.seed(level)
    s = S(64, 64)
    s.ell(2, 54, 61, 63, 'grassS'); s.ell(4, 54, 59, 61, 'grass')
    if level == 1:
        s.rect(12, 34, 44, 56, 'wood'); s.rect(40, 34, 44, 56, 'woodS'); s.rect(12, 34, 13, 56, 'woodH')
        for y in range(36, 56, 4): s.line([(13, y), (43, y)], 'woodS')
        s.poly([(8,36),(28,18),(48,36)], 'thatch'); s.poly([(28,18),(48,36),(38,36)], 'thatchS')
        for x in range(10, 47, 3): s.line([(x, 35), (x+2, 31)], 'thatchH')
        s.rect(24, 44, 31, 56, 'dark'); s.rect(25, 45, 30, 56, 'fireS'); s.rect(26, 50, 29, 56, 'fire')
        # anvil outside
        s.rect(48, 50, 58, 52, 'steelS'); s.rect(50, 47, 57, 50, 'steel'); s.rect(46, 47, 50, 48, 'steel'); s.rect(52, 52, 55, 56, 'steelS')
        s.px(51, 47, 'steelH'); s.px(52, 47, 'steelH')
        for i, (x, y) in enumerate(((40,14),(42,10),(39,6))): s.ell(x-2, y-2, x+2, y+2, 'smokeH' if i else 'smoke')
    elif level == 2:
        s.rect(8, 30, 50, 56, 'stone'); s.rect(44, 30, 50, 56, 'stoneS'); s.rect(8, 30, 9, 56, 'stoneH')
        for row, y in enumerate(range(33, 56, 4)):
            s.line([(9, y), (49, y)], 'stoneS')
            for x in range(9 + (row % 2) * 4, 49, 8): s.line([(x, y-3), (x, y)], 'stoneS')
        s.poly([(4,32),(29,16),(54,32)], 'tile'); s.poly([(29,16),(54,32),(42,32)], 'tileS')
        for y in range(20, 32, 3): s.line([(29-(y-16)*25//16, y), (29+(y-16)*25//16, y)], 'tileS')
        s.line([(4,32),(29,16)], 'tileH')
        s.rect(38, 8, 45, 24, 'stone'); s.rect(43, 8, 45, 24, 'stoneS'); s.rect(37, 6, 46, 8, 'stoneS')
        s.ell(17, 38, 31, 50, 'dark'); s.rect(17, 44, 31, 56, 'dark')
        s.ell(19, 40, 29, 50, 'fireS'); s.rect(19, 45, 29, 56, 'fireS'); s.rect(21, 47, 27, 56, 'fire'); s.rect(23, 50, 25, 56, 'fireH')
        s.rect(52, 50, 61, 52, 'steelS'); s.rect(53, 47, 60, 50, 'steel'); s.rect(50, 47, 53, 48, 'steel'); s.rect(55, 52, 58, 56, 'steelS')
        s.line([(56, 46), (60, 40)], 'wood'); s.rect(58, 38, 62, 41, 'steelS')
        for i, (x, y, r) in enumerate(((42,4,2),(44,0,3),(40,-3,3))): s.ell(x-r, y-r, x+r, y+r, 'smoke' if i == 0 else 'smokeH')
    else:
        s.rect(4, 30, 60, 56, 'stoneS'); s.rect(4, 30, 60, 33, 'bro'); s.rect(4, 30, 60, 30, 'broH')
        s.poly([(2,31),(32,12),(62,31)], 'bro'); s.poly([(32,12),(62,31),(46,31)], 'broS'); s.line([(2,31),(32,12)], 'broH')
        s.poly([(18,28),(32,19),(46,28)], 'broS'); s.ell(29, 21, 35, 27, 'fire'); s.px(32, 23, 'fireH'); s.px(31, 24, 'glow')
        for x in (8, 18, 42, 52):
            s.rect(x, 34, x+4, 56, 'stoneH'); s.rect(x+3, 34, x+4, 56, 'stone'); s.rect(x-1, 33, x+5, 34, 'stone'); s.rect(x-1, 55, x+5, 56, 'stone')
        s.rect(24, 36, 40, 56, 'dark'); s.ell(24, 30, 40, 44, 'dark')
        s.rect(26, 40, 38, 56, 'fireS'); s.ell(26, 34, 38, 46, 'fireS'); s.rect(28, 44, 36, 56, 'fire'); s.rect(30, 48, 34, 56, 'fireH'); s.rect(31, 51, 33, 56, 'glow')
        s.rect(46, 2, 54, 22, 'stone'); s.rect(51, 2, 54, 22, 'stoneS'); s.rect(45, 0, 55, 3, 'bro')
        for (x, y) in ((48,-2),(50,-1),(47,-3)): s.px(x, max(0,y+2), 'fire')
        for (x, y) in ((44,6),(56,4),(42,10),(58,9),(49,8)): s.px(x, y, 'fireH')
        s.ell(7, 4, 15, 12, 'smoke'); s.ell(12, 0, 22, 8, 'smokeH')
        s.rect(10, 36, 15, 37, 'red'); s.rect(49, 36, 54, 37, 'red')
        s.rect(56, 46, 63, 48, 'steelS'); s.rect(57, 44, 62, 46, 'steel'); s.px(58, 44, 'steelH')
    s.outline()
    return s

if __name__ == '__main__':
    F = 6
    heroes = [hero(1), hero(2), hero(3)]
    anim = [hero(2, 'idle', 0), hero(2, 'idle', 1), hero(2, 'attack', 1)]
    sheet = Image.new('RGBA', (6*48*F + 5*F*4, 64*F), (0, 0, 0, 0))
    x = 0
    for sp in heroes + anim:
        sheet.paste(sp.big(F), (x, 0)); x += 48*F + F*4
    sheet.save('/home/claude/pixel/hero_sheet.png')
    fsheet = Image.new('RGBA', (3*64*F + 2*F*4, 64*F), (0, 0, 0, 0))
    for i in range(3): fsheet.paste(forge(i+1).big(F), (i*(64*F + F*4), 0))
    fsheet.save('/home/claude/pixel/forge_sheet.png')
    # preview on background
    for name in ('hero_sheet', 'forge_sheet'):
        im = Image.open(f'/home/claude/pixel/{name}.png'); bg = Image.new('RGBA', im.size, (241, 226, 200, 255)); bg.alpha_composite(im); bg.save(f'/home/claude/pixel/{name}_preview.png')
    print('ok')
