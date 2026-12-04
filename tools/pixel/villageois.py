"""Villageois de l'île (14×20, de trois quarts vers la droite) : 10 métiers × 4 images (marche 0-1-2, travail 3)
   → out/villageois.png (une ligne par métier) + l'ordre dans VILLAGEOIS."""
from PIL import Image
from personnages import Px, sh, O
OUT = 'out'
PEAU = [(240, 192, 150), (214, 150, 100), (160, 104, 66)]
VILLAGEOIS = [
 ('ouvrier', dict(peau=1, tun=(190, 140, 80), chap='casque', acc='marteau')),
 ('boulanger', dict(peau=0, tun=(240, 236, 226), chap='toque', acc='pain', tablier=(250, 250, 250))),
 ('marchande', dict(peau=1, tun=(170, 70, 140), chap='voile', acc='panier', robe=1)),
 ('forgeron', dict(peau=2, tun=(110, 90, 80), chap=None, acc='marteau', tablier=(120, 76, 42), barbe=1)),
 ('pretresse', dict(peau=0, tun=(246, 244, 236), chap='laurier', acc='flamme', robe=1)),
 ('garde', dict(peau=1, tun=(170, 50, 40), chap='casque_cr', acc='lance')),
 ('berger', dict(peau=1, tun=(150, 170, 110), chap='petase', acc='baton')),
 ('pecheur', dict(peau=2, tun=(70, 110, 160), chap='bonnet', acc='canne')),
 ('philosophe', dict(peau=0, tun=(220, 214, 196), chap=None, acc='rouleau', barbe=2, robe=1)),
 ('enfant', dict(peau=1, tun=(230, 180, 60), chap=None, acc='cerceau', petit=1))]


def villageois(p, fi):
    f = Px(14, 20); sk = PEAU[p['peau']]; t = p['tun']; t2 = sh(t, .78); pt = p.get('petit')
    by = 19; top = 5 if pt else 2                                     # haut de la tête
    marche = fi in (0, 2); pas = {0: -1, 1: 0, 2: 1, 3: 0}[fi]
    # jambes
    if not p.get('robe'):
        f.r(5 + min(0, pas), by - 4, 6 + min(0, pas), by - 1, sk); f.r(8 + max(0, pas), by - 4, 9 + max(0, pas), by - 1, sh(sk, .85))
        f.p(5 + min(0, pas), by, (90, 60, 40)); f.p(9 + max(0, pas), by, (90, 60, 40))
    # corps
    y0 = top + 7; y1 = by - (1 if p.get('robe') else 4)
    for y in range(y0, y1 + 1):
        w = 3 + (y - y0) // 5 if p.get('robe') else 3
        f.r(7 - w, y, 6 + w, y, t); f.r(8, y, 6 + w, y, t2)
    if p.get('tablier'): f.r(5, y0 + 2, 8, y1, p['tablier'])
    f.r(4, y0 + 4, 9, y0 + 4, sh(t, .6))                              # ceinture
    # bras (le bras avant bouge en travaillant)
    f.r(3, y0 + 1, 4, y0 + 5 + (fi == 3), sk); f.r(10, y0 + 1, 10, y0 + 5, sh(sk, .85))
    # tête
    f.ell(7, top + 3.5, 3, 3.5, lambda d, x, y: sk if x < 9 else sh(sk, .88))
    f.p(9, top + 3, (30, 24, 30)); f.p(10, top + 5, sh(sk, .7))
    if p.get('barbe'): f.r(7, top + 5, 10, top + 7, (220, 216, 210) if p['barbe'] == 2 else (80, 50, 30))
    hc = (60, 40, 26)
    ch = p.get('chap')
    if ch is None: f.r(4, top, 9, top + 1, hc); f.r(4, top + 2, 5, top + 4, hc)
    elif ch == 'casque': f.r(3, top - 1, 10, top + 1, (240, 200, 60)); f.r(4, top - 2, 9, top - 2, (240, 200, 60))
    elif ch == 'toque': f.r(4, top - 4, 9, top + 1, (252, 252, 252)); f.r(3, top - 4, 10, top - 3, (252, 252, 252))
    elif ch == 'voile': f.r(3, top - 1, 10, top + 1, sh(t, 1.2)); f.r(3, top + 2, 4, top + 8, sh(t, 1.2))
    elif ch == 'laurier': f.r(4, top, 9, top + 1, (200, 150, 60)); f.p(4, top - 1, (90, 170, 70)); f.p(6, top - 1, (90, 170, 70)); f.p(8, top - 1, (90, 170, 70))
    elif ch == 'casque_cr': f.r(3, top - 1, 10, top + 2, (206, 150, 72)); f.r(5, top - 3, 8, top - 2, (200, 40, 40))
    elif ch == 'petase': f.r(2, top, 11, top, (150, 110, 70)); f.r(4, top - 2, 9, top - 1, (170, 126, 80))
    elif ch == 'bonnet': f.r(4, top - 1, 9, top + 1, (200, 60, 50)); f.p(10, top, (200, 60, 50))
    # accessoires
    a = p['acc']; hx, hy = 3, y0 + 5 + (fi == 3)
    if a == 'marteau':
        if fi == 3: f.r(1, hy - 5, 1, hy, (120, 80, 44)); f.r(0, hy - 6, 3, hy - 5, (160, 160, 170))
        else: f.r(2, hy, 2, hy + 4, (120, 80, 44)); f.r(1, hy + 4, 4, hy + 5, (160, 160, 170))
    elif a == 'pain': f.ell(2, hy - 1, 2.5, 1.5, lambda d, x, y: (210, 150, 70) if d > .4 else (240, 190, 110))
    elif a == 'panier': f.r(1, hy, 4, hy + 2, (170, 120, 60)); f.p(2, hy - 1, (220, 60, 50)); f.p(3, hy - 1, (240, 200, 60))
    elif a == 'flamme': f.r(2, hy - 1, 3, hy + 1, (200, 160, 60)); f.p(2, hy - 3 - (fi % 2), (255, 160, 40)); f.p(3, hy - 2, (255, 220, 90))
    elif a == 'lance': f.r(2, top - 3, 2, by, (130, 88, 48)); f.r(1, top - 5, 3, top - 4, (200, 210, 220))
    elif a == 'baton': f.r(2, top, 2, by, (130, 88, 48)); f.r(1, top - 1, 2, top, (130, 88, 48))
    elif a == 'canne': f.line(2, hy, 0, top - 4, (150, 110, 70)); f.line(0, top - 4, 0, top + 6, (220, 220, 230))
    elif a == 'rouleau': f.r(1, hy - 2, 4, hy - 1, (240, 226, 190)); f.p(1, hy - 2, (170, 120, 60))
    elif a == 'cerceau': f.ell(1.5, by - 3, 2, 3, lambda d, x, y: (150, 100, 50) if d > .45 else None)
    return f.img()


sheet = Image.new('RGBA', (14 * 4, 20 * len(VILLAGEOIS)))
for j, (_, p) in enumerate(VILLAGEOIS):
    for fi in range(4): sheet.alpha_composite(villageois(p, fi), (fi * 14, j * 20))
sheet.save(f'{OUT}/villageois.png')
bg = Image.new('RGBA', sheet.size, (120, 170, 110, 255)); bg.alpha_composite(sheet); bg.resize((sheet.width * 6, sheet.height * 6), 0).save('/tmp/villageois.png')
print('ok')
