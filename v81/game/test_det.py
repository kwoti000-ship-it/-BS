import os, sys, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, netplay as N
seed=int(sys.argv[1]); ticks=int(sys.argv[2])
random.seed(seed)
modes=["gemgrab","knockout","hotzone"]; dm=random.choice(modes); mp=B.generate_empty_map()
pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
if len(sys.argv)>3: pool=[sys.argv[3]]+[x for x in pool if x!=sys.argv[3]]
a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode=dm,two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode=dm,map_data=mp); w.is_duel_mode=True
rg=[random.Random(7),random.Random(8)]; cur=[0,0]
class S:
    tick=0
    def bits_for_tick(self):
        if self.tick%12==0:
            cur[0]=rg[0].randrange(0,128); cur[1]=rg[1].randrange(0,128)
        return [cur[0],cur[1]]
    def finish_tick(self,w): pass
import os as _o
de=int(_o.environ.get('DRAW','0'))
s=S(); out=[]
for t in range(ticks):
    s.tick=t; N.step_world(s,w)
    if de and t%de==0:
        st=random.getstate(); screen.fill((0,0,0)); w.draw(); random.setstate(st)
    if t%60==59: out.append(N.state_hash(w))
print(a,b,dm); print(out)
