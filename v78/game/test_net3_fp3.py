"""3인 락스텝 테스트: 실제 brawl.World(is_3p=True) 3개를 메모리 전송으로 이어 해시 비교."""
import os, sys, random, time
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, netplay as N
lat=float(sys.argv[1]); loss=float(sys.argv[2]); secs=float(sys.argv[3]); n=int(sys.argv[4]) if len(sys.argv)>4 else 3
hub=N.LoopbackHub(lat,loss)
ids=[N.HOST_ID,'g%08x'%1,'g%08x'%2][:n]
ss=[N.Session(hub.transport(ids[0]),ids[0],'123456',n=n,host=True,seed=int(os.environ.get('SEED',4242)))]
for i in ids[1:]: ss.append(N.Session(hub.transport(i),i,'123456',n=2,host=False))
ss[0].host_ready=True
for s_ in ss[1:]: s_.my_ready=True
t0=time.time()
while not all(s.started for s in ss):
    for s in ss: s.lobby_tick()
    time.sleep(0.01); assert time.time()-t0<15,"handshake timeout"
print("handshake ok D=",[s.D for s in ss],"pids",[s.pid for s in ss],"n",[s.n for s in ss])
def mkworld(sess):
    random.seed(sess.seed)
    if sess.n==3:
        mode=random.choice(["knockout","gemgrab","heist","hotzone"]); mp=B.generate_empty_map()
        w=B.World(screen,font,mode=mode,two_players=False,practice_pair=None,competitive_lineups=None,competitive_loadouts=None,key_config=B.load_key_config(),is_3p=True,is_training=False,training_brawler=None)
        w.grid=B.GridMap(mode=mode,map_data=mp); w.is_duel_mode=False
    else:
        dm=random.choice(["gemgrab","knockout","hotzone"]); mp=B.generate_empty_map()
        pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
        a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
        loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
        w=B.World(screen,font,mode=dm,two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
        w.grid=B.GridMap(mode=dm,map_data=mp); w.is_duel_mode=True
    return w
ws=[];st=[]
for s in ss:
    ws.append(mkworld(s)); st.append(random.getstate())
print("humans",[len(w.humans) for w in ws])
F={}
rngs=[random.Random(10+i) for i in range(n)]; cur=[0]*n
def bits(i,t):
    if t%15==0: cur[i]=rngs[i].randrange(0,128)
    return cur[i]
import struct
nxt=[0]*n; Dlog=[]
end=time.time()+secs
while time.time()<end:
    for i,s in enumerate(ss):
        s.pump(); s.service_resync(ws[i]); s.apply_resync(ws[i]); k=0
        if time.time()>=nxt[i]:
            nxt[i]=time.time()+0.25; s._tx(b'P',struct.pack('<d',time.time()))
        s.adapt(False)
        if not Dlog or Dlog[-1]!=s.D and i==0: Dlog.append(s.D)
        while k<4:
            if not s.advance(bits(i,s.tick)): break
            N.step_world(s,ws[i]); k+=1
            if s.tick%30==29:
                w=ws[i]
                F.setdefault(i,{})[s.tick]={'pl':[(round(p.pos.x,4),round(p.pos.y,4),round(p.hp,2),p.alive,round(getattr(p,'next_fire',0),3),round(p.skill_q.ready_at,3) if hasattr(p,'skill_q') and p.skill_q else 0) for p in w.players],
                  'bul':sorted((round(b.pos.x,2),round(b.pos.y,2)) for b in w.bullets),'nz':len(getattr(w,'bs_zones',[])),'haz':len(getattr(w,'hazards',[])),'state':w.state,'round':getattr(w,'round',0)}
            if os.environ.get('STRAY') and i==1: [random.random() for _ in range(int(os.environ['STRAY']))]
            if os.environ.get('DRIFT') and i==1 and s.tick%7==0: ws[1].players[0].pos.x+=float(os.environ['DRIFT']); ws[1].players[1].hp-=float(os.environ['DRIFT'])
    time.sleep(0.004)
print('resyncs',[s.resyncs for s in ss],'rs_times',[len(s.rs_times) for s in ss])
print("ticks",[s.tick for s in ss],"desync",[s.desync_at for s in ss])
common=set(ss[0].hashes)
for s in ss[1:]: common&=set(s.hashes)
print("common",len(common),"all equal:",all(len({s.hashes[t] for s in ss})==1 for t in common))

print('final D',[s.D for s in ss],'history(host)',Dlog)

print('fixes',[getattr(x,'fixes',0) for x in ss],'bad',[getattr(x,'bad_total',0) for x in ss])

common=sorted(set(F[0])&set(F[1]))
first=None
for t in common:
    a,b=F[0][t],F[1][t]
    pa,pb=a['pl'],b['pl']
    big=any(abs(x[0]-y[0])>3 or abs(x[1]-y[1])>3 or abs(x[2]-y[2])>4 or x[3]!=y[3] for x,y in zip(pa,pb))
    if big or len(a['bul'])!=len(b['bul']) or a['state']!=b['state']:
        first=t;break
print("first big diff tick",first)
if first:
    for t in common[max(0,common.index(first)-2):common.index(first)+1]:
        a,b=F[0][t],F[1][t]
        print(t,"state",a['state'],b['state'],"round",a['round'],b['round'],"bul",len(a['bul']),len(b['bul']),"zones",a['nz'],b['nz'],a['haz'],b['haz'])
        for x,y in zip(a['pl'],b['pl']): 
            if x!=y: print("   ",x,"\n   ",y)
