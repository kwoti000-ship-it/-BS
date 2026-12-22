import os, sys, random, hashlib
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,20)
mod = sys.argv[3] if len(sys.argv)>3 else 'brawl_orig'
B = __import__(mod)
seed=int(sys.argv[1]); draw=int(sys.argv[2]); TICKS=int(sys.argv[4]) if len(sys.argv)>4 else 1800
random.seed(seed)
duel_mode=random.choice(["gemgrab","knockout","hotzone"]); mp=B.generate_empty_map()
pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
t0=[pool.pop(0) for _ in range(3)]; t1=[pool.pop(0) for _ in range(3)]
lineups=(t0,t1)
loads={0:[B.random_loadout_for_brawler(a) for a in t0],1:[B.random_loadout_for_brawler(a) for a in t1]}
world=B.World(screen,font,mode=duel_mode,two_players=True,practice_pair=None,competitive_lineups=lineups,competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
world.grid=B.GridMap(mode=duel_mode,map_data=mp); world.is_duel_mode=True
K=pygame
class VK:
    def __init__(s,d): s.d=d
    def __getitem__(s,k): return k in s.d
cur=set()
pygame.key.get_pressed=lambda: VK(cur)
rng=random.Random(seed*7+1)  # input script (separate rng)
keys1=[K.K_w,K.K_a,K.K_s,K.K_d]; keys2=[K.K_UP,K.K_DOWN,K.K_LEFT,K.K_RIGHT]
hs=[]
dt=1/60
for t in range(TICKS):
    if t%20==0:
        cur.clear()
        for k in keys1+keys2:
            if rng.random()<0.4: cur.add(k)
        for k in (K.K_f,K.K_q,K.K_e,K.K_DELETE,K.K_PAGEUP,K.K_PAGEDOWN):
            if rng.random()<0.25: cur.add(k)
    world.fps=60.0
    world.update(dt)
    if draw:
        st=random.getstate()
        screen.fill((0,0,0)); world.draw(); 
        random.setstate(st)
    if t%300==299:
        sig=[(round(p.pos.x,3),round(p.pos.y,3),round(p.hp,2),p.alive) for p in world.players]
        hs.append(hashlib.md5(repr((sig,round(world.time,4),len(world.bullets))).encode()).hexdigest()[:8])
print(seed,draw,hs, world.state)
