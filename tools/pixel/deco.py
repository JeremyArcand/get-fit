"""Décorations du village (cosmétiques). `mkdir -p out/deco && python3 deco.py`"""
from sprites import S, P
P.update({'marble': (236, 230, 216), 'marbleS': (186, 176, 160), 'marbleH': (252, 250, 244), 'eau': (98, 156, 196), 'eauH': (190, 226, 246)})

def colonne():
    s = S(14, 36)
    s.rect(1, 31, 12, 34, 'marbleS'); s.rect(2, 29, 11, 31, 'marble')
    s.rect(4, 6, 9, 29, 'marble'); s.rect(4, 6, 4, 29, 'marbleH'); s.rect(9, 6, 9, 29, 'marbleS'); s.line([(6, 7), (6, 28)], 'marbleS')
    s.rect(2, 3, 11, 6, 'marble'); s.rect(1, 1, 12, 3, 'marbleH'); s.outline(); return s

def statue():
    s = S(22, 42)
    s.rect(3, 34, 18, 40, 'marbleS'); s.rect(4, 32, 17, 35, 'marble')
    s.poly([(7, 16), (14, 16), (16, 32), (5, 32)], 'marble'); s.line([(13, 17), (15, 31)], 'marbleS'); s.line([(10, 19), (9, 31)], 'marbleS'); s.line([(7, 17), (6, 31)], 'marbleH')
    s.rect(7, 12, 14, 18, 'marble'); s.rect(4, 13, 6, 21, 'marbleS'); s.rect(15, 11, 17, 13, 'marble'); s.rect(17, 5, 18, 32, 'marbleS')
    s.poly([(16, 5), (17, 1), (19, 5)], 'marbleH'); s.ell(2, 18, 8, 27, 'gold'); s.px(4, 20, 'goldH')
    s.ell(7, 5, 14, 12, 'marble'); s.rect(7, 3, 14, 6, 'gold'); s.rect(9, 1, 12, 3, 'goldS'); s.px(9, 9, 'marbleS'); s.px(12, 9, 'marbleS')
    s.outline(); return s

def fontaine():
    s = S(38, 28)
    s.ell(1, 14, 36, 26, 'marbleS'); s.ell(1, 12, 36, 23, 'marble'); s.ell(4, 14, 33, 21, 'eau')
    s.line([(8, 17), (13, 17)], 'eauH'); s.line([(24, 19), (29, 19)], 'eauH')
    s.rect(17, 7, 20, 17, 'marble'); s.rect(20, 7, 20, 17, 'marbleS'); s.ell(12, 5, 25, 10, 'marble'); s.ell(14, 5, 23, 8, 'eau')
    for x, y in ((18, 1), (19, 1), (16, 3), (21, 3), (14, 6), (23, 6), (12, 10), (25, 10), (11, 13), (26, 13)): s.px(x, y, 'eauH')
    s.outline(); return s

for n, f in (('colonne', colonne), ('statue', statue), ('fontaine', fontaine)): f().big(4).save(f'out/deco/{n}.png')
print('ok')
