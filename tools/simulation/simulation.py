import random, math, statistics as st, json
random.seed(7)
W=26; D=W*7
plan={0:'muscu',1:'course',2:'muscu',3:'course',4:'muscu',5:'hockey',6:'repos'}
MET={'muscu':5.0,'course':9.0,'hockey':8.0}
CAT={'muscu':'force','course':'cardio','hockey':'cardio'}
exam={7,8,15,16}; sick=11; vacances={18,19,20}   # 3 semaines sans aucun entraînement
days=[]; rhr=68.0; hrv=45.0
for d in range(D):
    w=d//7; dow=d%7; t=plan[dow]
    p=0.12
    if w in exam: p=0.45
    if w==sick or w in vacances: p=1.0
    done = t!='repos' and random.random()>p
    mins=0
    if done: mins={'muscu':random.gauss(58,8),'course':random.gauss(30,5),'hockey':60}[t]
    steps=random.gauss(9500,1800)*(0.35 if w==sick else 1)*(0.7 if dow==6 else 1)
    sleep=random.gauss(76,8)-(9 if w in exam else 0)
    if dow in(5,6) and random.random()<0.25: sleep-=18   # party
    days.append(dict(w=w,dow=dow,t=t,done=done,mins=max(0,mins),steps=max(0,steps),sleep=max(30,min(100,sleep))))
for i,x in enumerate(days):
    win=days[max(0,i-27):i+1]
    cardio=sum(y['mins'] for y in win if y['done'] and CAT[y['t']]=='cardio')/4
    rhr+=((68-9*min(1,cardio/90))-rhr)/70
    x['rhr']=rhr+random.gauss(0,1.8)
# --- XP ---
K=0.42
def cost(n): return int(300*n**0.75)
xp=0;lvl=1;bank=0
etats={'Reposé':0,'Normal':0,'Fatigué':0}
for i,x in enumerate(days):
    prev=days[i-1]['sleep'] if i else 75
    etat='Reposé' if prev>=80 else ('Fatigué' if prev<60 else 'Normal'); etats[etat]+=1
    g=0
    if x['done']:
        base=MET[x['t']]*x['mins']*K*(0.75 if x['t']=='hockey' else 1)
        b=min(bank,base*0.5); bank-=b
        g=(base+b)*(1.25 if etat=='Reposé' else 1)
    else: bank=min(bank+40,120)
    g+=min(x['steps'],12000)/1000*3
    x['g']=g; xp+=g
    while xp>=cost(lvl): xp-=cost(lvl); lvl+=1
    x['hero']=lvl+xp/cost(lvl)
# --- scores (résultats) ---
fs=0
for i,x in enumerate(days):
    if x['t']=='muscu' and x['done']: fs+=x['mins']/60
    else: fs*=0.9985
    x['fs']=100*(1-math.exp(-fs/60))
    x['es']=max(0,min(100,(68-st.mean(y['rhr'] for y in days[max(0,i-27):i+1]))/9*100))
TH=[0,8,16,25,34,44,54,65,77,90]
def tgt(s): return sum(1 for t in TH if s>=t)
# --- bâtiments: montée par résultats (cooldown 7 j, 3 j sous record), baisse par inactivité ---
class B:
    def __init__(s): s.l=1;s.rec=1;s.cd=0;s.last=-99;s.idle_steps=0
    def step(s,day,target,active):
        if active: s.last=day; s.idle_steps=0
        s.cd-=1
        if target>s.l and s.cd<=0 and day-s.last<=7:
            s.l+=1; s.cd=4 if s.l<=s.rec else 14; s.rec=max(s.rec,s.l)
        idle=day-s.last
        if idle>=14 and idle%14==0:
            s.l=max(math.ceil(s.rec/2),s.l-1)
        return s.l
forge,stade,agora=B(),B(),B()
weekdone={}
for w in range(W): weekdone[w]=sum(1 for y in days if y['w']==w and y['done'])
compl=0
for i,x in enumerate(days):
    w=x['w']
    x['forge']=forge.step(i,tgt(x['fs']),x['done'] and x['t']=='muscu')
    x['stade']=stade.step(i,tgt(x['es']),x['done'] and CAT[x['t']]=='cardio')
    if x['dow']==6 and weekdone[w]>=4: compl+=1
    x['agora']=agora.step(i,1+min(9,int(math.sqrt(compl*2))),x['done'])
rows=[]
for w in range(W):
    x=days[w*7+6]
    rows.append([w+1,weekdone[w],round(x['hero'],1),round(st.mean(y['rhr'] for y in days[max(0,w*7-21):w*7+7]),1),x['forge'],x['stade'],x['agora']])
print('sem séances héros FCrep Forge Stade Agora')
for r in rows: print(*r)
print(etats)
json.dump(rows,open('rows3.json','w'))
