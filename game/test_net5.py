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
TM=os.environ.get('TM','yujunball')
def mkworld(sess):
    random.seed(sess.seed)
    if sess.n==3:
        mode=random.choice(["knockout","gemgrab","heist","hotzone"]); mp=B.pick_map(mode)[1]
        w=B.World(screen,font,mode=mode,two_players=False,practice_pair=None,competitive_lineups=None,competitive_loadouts=None,key_config=B.load_key_config(),is_3p=True,is_training=False,training_brawler=None)
        w.grid=B.GridMap(mode=mode,map_data=mp); w.is_duel_mode=False
        return w
    if TM=='coop':
        random.seed(sess.seed^0x3C0F); ids_=[x for x in B.BRAWLER_TYPES if x not in ('heist_safe','sandbag','random')]
        md=os.environ.get('RK','gemgrab'); B._BS_OFF[0]=False; B._CO[0]=tuple(random.sample(ids_,2)); B._RL[0]=B._rl_draw2() if os.environ.get('RV') else None
        mp=B.pick_map('knockout' if md=='default' else md)[1]
        w=B.World(screen,font,mode=md,two_players=True,practice_pair=None,competitive_lineups=None,competitive_loadouts=None,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
        w.grid=B.GridMap(mode=md,map_data=mp); B._bs_relocate(w); w.is_duel_mode=False; w._co=True; sess.intro_until=0; B._RL[0]=None
        print([(p.archetype,p.team,p.control if p.is_human else 'AI') for p in w.players]); assert [p.team for p in w.humans]==[0,0]; return w
    if TM=='surv':
        ids_=[x for x in B.BRAWLER_TYPES if x not in ('heist_safe','sandbag','random')]; random.seed(sess.seed^5); a_,b_=random.sample(ids_,2)
        w=B._sd_world(screen,font,B.load_key_config(),a_,b_,sess.seed&0xFFFFF); sess.intro_until=0; hp_=float(os.environ.get('RSH','1'))
        for p in w._rd_party: p._tw_dm=1.0/hp_
        print([p.archetype for p in w.players]); return w
    if TM=='vs':
        random.seed(sess.seed^0x7A1D); ids_=[x for x in B.BRAWLER_TYPES if x not in ('heist_safe','sandbag','random')]; a,b=random.sample(ids_,2); w,h,bo=B._vs_world(screen,font,B.load_key_config(),a,b,os.environ.get('RK','golem'),sess.seed%2==0); sess.intro_until=0; bo.hp=bo.max_hp*float(os.environ.get('RH','1')); print([p.archetype for p in w.players]); return w
    if TM=='raid':
        random.seed(sess.seed^0x7A1D); ids_=[x for x in B.BRAWLER_TYPES if x not in ('heist_safe','sandbag','random')]
        a,b=random.sample(ids_,2); w,h,bo=B._rd_world(screen,font,B.load_key_config(),a,os.environ.get('RK','golem'),os.environ.get('RV','norm'),mate=b); w._rd_net=True; sess.intro_until=0
        bo.hp=bo.max_hp*float(os.environ.get('RH','1')); 
        if os.environ.get('RV')=='rush' or os.environ.get('RSH'):
            q_=B._rs_scale; B._rs_scale=(lambda i,h=float(os.environ.get('RSH','1')): (h,.9+.1*i,1.0)); od=list(B._RD_BOSS); random.shuffle(od); w._rd_net=True; B._rn_start(w,od,sess.seed&0xFFFFF)
        print([p.archetype for p in w.players]); return w
    dm='knockout' if TM=='mirror' else random.choice(['knockout','gemgrab','hotzone','heist','yujunball']) if TM=='rule' else TM
    nm,mp=B.pick_map(dm)
    pool=[x for x in B.BRAWLER_TYPES if x not in ('heist_safe','sandbag','random')]; random.shuffle(pool)
    pin=[x for x in os.environ.get('PIN','').split(',') if x]; pool=pin+[x for x in pool if x not in pin]
    a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
    loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
    lu=(a,b)
    if TM=='mirror':
        lu,loads=B._mirror_lineups(2); B._MIRROR[0]=2
    B._RL[0]=(os.environ['RL'].split(',') if os.environ.get('RL') else B._rl_draw2()) if TM=='rule' else None
    B._BOSS_NEXT=dm=='boss'
    mm='hotzone' if dm=='boss' else dm
    w=B.World(screen,font,mode=mm,two_players=True,practice_pair=None,competitive_lineups=lu,competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode=mm,map_data=mp); B._bs_relocate(w); w.is_duel_mode=True
    print('map',nm,[p.archetype for p in w.players])
    return w
ws=[];st=[]
for s in ss:
    ws.append(mkworld(s)); st.append(random.getstate())
print("humans",[len(w.humans) for w in ws])
rngs=[random.Random(10+i) for i in range(n)]; cur=[0]*n
def bits(i,t):
    w=ws[i] if i<len(ws) else None
    if os.environ.get('SMART') and w is not None and w.yb is not None:
        me=next((p for p in w.players if p.team==i and p.alive and p.is_human),None)
        if me is None: return 0
        yb=w.yb; g=yb['pos'] if yb['own'] is not me else B._yb_goal(1-i)
        d=g-me.pos; b=0
        if d.x>14: b|=8
        if d.x<-14: b|=4
        if d.y>14: b|=2
        if d.y<-14: b|=1
        if (yb['own'] is me and abs(d.x)<430 and t%40<6) or (yb['own'] is not me and t%97<4): b|=32
        return b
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
            random.setstate(st[i]); N.step_world(s,ws[i]); st[i]=random.getstate(); k+=1
            if os.environ.get('DRIFT') and i==1 and s.tick%int(os.environ.get('DN','97'))==0: ws[1].players[0].pos.x+=float(os.environ['DRIFT']); ws[1].players[1].hp-=float(os.environ['DRIFT'])
    time.sleep(0.004)
print("ticks",[s.tick for s in ss],"desync",[s.desync_at for s in ss])
common=set(ss[0].hashes)
for s in ss[1:]: common&=set(s.hashes)
print("common",len(common),"all equal:",all(len({s.hashes[t] for s in ss})==1 for t in common))

print('hash tail equal', all(len({s.hashes[t] for s in ss})==1 for t in sorted(common)[-20:]) if common else None)
print('final D',[s.D for s in ss],'history(host)',Dlog)

print('resyncs',[s.resyncs for s in ss])
print('fixes',[getattr(x,'fixes',0) for x in ss],'bad',[getattr(x,'bad_total',0) for x in ss])

w=ws[0]; print('mode',w.mode,'round',w.round,'won',dict(w.rounds_won),'t %.1f'%w.time,'yb',(w.yb and (dict(w.yb['score']),round(w.yb['clock'],1),w.yb['own'] is not None)))
