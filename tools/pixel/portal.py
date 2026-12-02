from PIL import Image, ImageDraw
import math, random
def C(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))+(255,)
OUT=C('#1b1410')
def outline(im):
    a=im.load(); w,h=im.size; add=[]
    for y in range(h):
        for x in range(w):
            if a[x,y][3]==0:
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    nx,ny=x+dx,y+dy
                    if 0<=nx<w and 0<=ny<h and a[nx,ny][3] and a[nx,ny]!=OUT: add.append((x,y));break
    for p in add: a[p]=OUT
def portal(f):
    W,H=36,40; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    # vortex
    cx,cy,rx,ry=18,23,9,12
    for y in range(cy-ry,cy+ry+1):
        for x in range(cx-rx,cx+rx+1):
            dx,dy=(x-cx)/rx,(y-cy)/ry; r=math.hypot(dx,dy)
            if r<=1:
                a=math.atan2(dy,dx); s=(a*3/math.pi + r*5 - f*0.5)%2
                col='#ffe9a8' if r<.22 else ('#7fd4ff' if s<.7 else ('#2f8de0' if s<1.4 else '#9d4edd'))
                if r>.85: col='#1d5fa8'
                im.putpixel((x,y),C(col))
    for k in range(6):
        a=f*0.8+k*math.pi/3; x=cx+int(6*math.cos(a)); y=cy+int(8*math.sin(a)); im.putpixel((x,y),C('#ffffff'))
    # columns
    for x0 in (3,28):
        d.rectangle([x0,12,x0+4,36],fill=C('#ece6d8')); d.rectangle([x0+3,12,x0+4,36],fill=C('#bab0a0')); d.line([(x0+2,13),(x0+2,35)],fill=C('#d8cfbf'))
        d.rectangle([x0-1,10,x0+5,12],fill=C('#d8cfbf')); d.rectangle([x0-1,36,x0+5,38],fill=C('#d8cfbf'))
    # pediment + gold
    d.rectangle([1,7,34,10],fill=C('#ece6d8')); d.rectangle([1,9,34,10],fill=C('#bab0a0'))
    for x in range(3,33,4): d.rectangle([x,8,x+1,8],fill=C('#c4623a') if (x//4)%2 else C('#1f6fb2'))
    d.polygon([(0,7),(18,0),(35,7)],fill=C('#ece6d8')); d.polygon([(18,0),(35,7),(27,7)],fill=C('#bab0a0'))
    d.ellipse([15,2,21,6],fill=C('#ffcf3a')); im.putpixel((17,3),C('#fff6c8'))
    d.rectangle([0,38,35,39],fill=C('#bab0a0'))
    outline(im); return im
frames=[portal(f) for f in range(6)]
S=4
sheet=Image.new('RGBA',(36*6*S,40*S),(0,0,0,0))
for i,fr in enumerate(frames): sheet.paste(fr.resize((36*S,40*S),Image.NEAREST),(i*36*S,0))
sheet.save('out/portail_sheet.png'); frames[0].resize((36*S,40*S),Image.NEAREST).save('out/portail.png')
def cloud(seed,W=80,H=40):
    R=random.Random(seed); im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    blobs=[]
    for _ in range(7):
        r=R.randint(9,15); blobs.append((R.randint(2,W-2*r-2),R.randint(2,H-2*r-5),r))
    blobs+=[(4,H-26,11),(W-28,H-26,11),(26,H-30,13)]
    for x,y,r in blobs: d.ellipse([x,y+3,x+2*r,y+2*r+3],fill=C('#cfe3f5'))
    for x,y,r in blobs: d.ellipse([x,y,x+2*r,y+2*r],fill=C('#ffffff'))
    for x,y,r in blobs: d.ellipse([x+3,y+2,x+r,y+r//2+2],fill=C('#ffffff'))
    a=im.load()
    for y in range(H):
        for x in range(W):
            if a[x,y][3] and a[x,y][:3]==(255,255,255) and y>H*0.62 and (x+y)%2==0: a[x,y]=C('#e6f1fb')
    return im
for i in range(3): cloud(i+3).resize((80*4,40*4),Image.NEAREST).save(f'out/nuage{i+1}.png')
prev=Image.new('RGBA',(900,200),(79,179,255,255))
prev.alpha_composite(sheet.resize((sheet.width//2,sheet.height//2),Image.NEAREST),(0,10))
for i in range(3): prev.alpha_composite(Image.open(f'out/nuage{i+1}.png').resize((160,80),Image.NEAREST),(440+i*150,60))
prev.save('out/_prev_portail.png'); print('ok')
