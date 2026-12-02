from PIL import Image
C = {'o': (27,20,16), 'r': (224,69,47), 'R': (255,140,120), 'd': (150,40,28), 'y': (255,207,58), 'Y': (255,240,170), 'b': (79,179,255), 'B': (29,95,168), 'g': (86,192,90), 'G': (47,138,62), 's': (196,200,206), 'S': (120,126,136), 'w': (255,255,255), 'c': (196,98,58), 'C': (240,160,110), 'k': (110,78,40), 'm': (236,230,216), 'p': (157,78,221), 'P': (199,155,255)}
I = {
'coeur': ["................",".ooo......ooo...","orrRo....oRrro..","orRRro..orrrro..","orRrrroorrrrro..","orrrrrrrrrrrdo..",".orrrrrrrrrrdo..","..orrrrrrrrdo...","...orrrrrrdo....","....orrrrdo.....",".....orrdo......","......odo.......",".......o........","................","................","................"],
'lune': ["................","......oooo......","....ooYYYyo.....","...oYYYoooo.....","..oYYYo.........","..oYYo..........",".oYYyo..........",".oYYyo..........",".oYYyo..........",".oyyyyo.........","..oyyyyo....o...","..oyyyyyoooooo..","...ooyyyyyyyo...",".....oooooooo...","................","................"],
'pas': ["................","................","................","......ooo.......",".....obbbo......",".....obbbo......",".....obbbooo....","....obbwbbbbo...","...obbbwbbbbbo..","..obbbbbbbbbbbo.",".obbbbbbbbbbbbo.",".owwwwwwwwwwwwo.","..oooooooooooo..","................","................","................"],
'haltere': ["................","................","................","..oo........oo..","oossoo....oossoo","osSsSo....osSsSo","osSsSooooooSsSso","osSsSkkkkkkSsSso","osSsSooooooSsSso","osSsSo....osSsSo","oossoo....oossoo","..oo........oo..","................","................","................","................"],
'flamme': ["................","......o.........",".....oro........",".....orro.......","....orrro..o....","...orrCro.oro...","...orCCCrorro...","..orCCyCCrrro...","..orCyyyCCrro...","..orCyYyyCCro...","..orCyYYyCCro...","..orCyYYyCrro...","...orCyyCrro....","....oorrroo.....","......ooo.......","................"],
'batterie': ["................","................","..oooooooooooo..","..oggggggggmmo..","..oGGggggggmmoo.","..oGGggggggmmoo.","..oGGggggggmmoo.","..oGGggggggmmoo.","..oggggggggmmo..","..oooooooooooo..","................","................","................","................","................","................"],
'chrono': ["......ooo.......",".......o........","....ooooooo.....","...owwwwwwwo....","..owwwwowwwwo...","..owwwwowwwwo...",".owwwwwowwwwwo..",".owwwwwooowwwo..",".owwwwwwwwwwwo..",".owwwwwwwwwwwo..","..owwwwwwwwwo...","..owwwwwwwwwo...","...owwwwwwwo....","....ooooooo.....","................","................"],
'forge': ["................",".......oo.......",".......SS.......","......oooo......","....occcccoo....","...occcCcccco...","..oooooooooooo..","...ommmmmmmmo...","...omoooooomo...","...omorryromo...","...omoryyromo...","...omoooooomo...","..oooooooooooo..","................","................","................"],
'stade': ["................","................","..m.m.m.m.m.m...","..m.m.m.m.m.m...","..oooooooooooo..",".occcccccccccco.","occgggggggggcco.","occgggggggggcco.","occgggggggggcco.",".occcccccccccco.","..oooooooooooo..","................","................","................","................","................"],
'agora': ["................","..oooooooooooo..",".occcccccccccco.","oooooooooooooooo",".m.m.m.m.m.m.m..",".m.m.m.m.m.m.m..",".m.m.m.m.m.m.m..",".m.m.m.m.m.m.m..","oooooooooooooooo","..rwrwr..rwrwr..","..o...o..o...o..","................","................","................","................","................"],
'temple': [".......oo.......",".....oyyyyo.....","...oyyyyyyyyo...","..oooooooooooo..","..ommmmmmmmmmo..","..oooooooooooo..","..m.m.m..m.m.m..","..m.m.m..m.m.m..","..m.m.mooom.m.m.","..m.m.myyym.m..","..m.m.myyym.m..","..m.m.myyym.m..",".oooooooooooooo.","oooooooooooooooo","................","................"],
}
for n, rows in I.items():
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(rows[:16]):
        for x, ch in enumerate(row[:16]):
            if ch in C: im.putpixel((x, y), C[ch] + (255,))
    im.resize((64, 64), Image.NEAREST).save(f'out/ui/{n}.png')
sheet = Image.new('RGBA', (len(I) * 72, 64), (241, 226, 200, 255))
for i, n in enumerate(I): sheet.alpha_composite(Image.open(f'out/ui/{n}.png'), (i * 72, 0))
sheet.save('out/ui/_preview.png'); print('ok')
