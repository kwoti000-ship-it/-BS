"""두 세션(방장/참가자)을 메모리 전송으로 이어 실제 brawl.World 를 락스텝으로 돌려 결과를 비교."""
import os, sys, random, time, threading
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, netplay as N
lat=float(sys.argv[1]); loss=float(sys.argv[2]); secs=float(sys.argv[3])
ta,tb=N.make_loopback_pair(lat,loss)
host=N.Session(ta,'h','123456',seed=777,delay=8); guest=N.Session(tb,'g','123456')
# 핸드셰이크
t0=time.time()
while not (host.started and guest.started):
    host.lobby_tick(); guest.lobby_tick(); time.sleep(0.01)
    assert time.time()-t0<10, "handshake timeout"
print("handshake ok, D=",guest.D,"seed=",guest.seed)
def mkworld(sess):
    random.seed(sess.seed)
    dm=random.choice(["gemgrab","knockout","hotzone"]); mp=B.generate_empty_map()
    pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
    t0_=[pool.pop(0) for _ in range(3)]; t1_=[pool.pop(0) for _ in range(3)]
    loads={0:[B.random_loadout_for_brawler(a) for a in t0_],1:[B.random_loadout_for_brawler(a) for a in t1_]}
    w=B.World(screen,font,mode=dm,two_players=True,practice_pair=None,competitive_lineups=(t0_,t1_),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode=dm,map_data=mp); w.is_duel_mode=True
    return w
wa=mkworld(host); wb=mkworld(guest)
rngs={'h':random.Random(5),'g':random.Random(6)}
cur={'h':0,'g':0}
def bits(role,t):
    if t%15==0: cur[role]=rngs[role].randrange(0,128)
    return cur[role]
# 같은 프로세스에서 random 전역 상태를 공유하므로, 두 월드는 번갈아 실행하며 각자 상태 저장/복원
st={'h':random.getstate(),'g':random.getstate()}
# 각 월드 생성 직후 상태는 생성 시점 기준이어야 하므로 다시 맞춘다
random.seed(777); 
for r,(s,w) in {'h':(host,wa),'g':(guest,wb)}.items(): pass
# 간단히: 월드 생성 후의 난수 상태를 각자 보관
random.seed(777); _=mkworld(host); st['h']=random.getstate()
random.seed(777); _=mkworld(guest); st['g']=random.getstate()
end=time.time()+secs; ticks={'h':0,'g':0}
def stepper(role,sess,world):
    # 한 번에 가능한 만큼 진행
    n=0
    while n<4:
        if not sess.advance(bits(role,sess.tick)): break
        random.setstate(st[role]); N.step_world(sess,world); st[role]=random.getstate()
        n+=1
    ticks[role]+=n
while time.time()<end:
    host.pump(); guest.pump()
    stepper('h',host,wa); stepper('g',guest,wb)
    if host.tick>=guest.tick+0 and False: pass
    time.sleep(0.004)
print("ticks h/g:",host.tick,guest.tick,"desync:",host.desync_at,guest.desync_at)
ha=N.state_hash(wa); 
# 같은 tick 으로 맞춘 뒤 비교
lo=min(host.tick,guest.tick)
print("hash host",host.hashes.get(lo-1-((lo-1)%60)+0) , "hash guest", guest.hashes.get(lo-1-((lo-1)%60)))
common=[t for t in host.hashes if t in guest.hashes]
print("common hash ticks:",len(common),"all equal:",all(host.hashes[t]==guest.hashes[t] for t in common))
