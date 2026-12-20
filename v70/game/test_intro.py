import os, sys, random, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', BS_FORCE_FONT='1')
if len(sys.argv)>1 and sys.argv[1]=='android': os.environ.update(ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, netplay as N, rating as R
R._PATH='/tmp/rt2.json'
random.seed(3)
pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
for i in range(60): w.update(1/60)
class S: pass
s=S(); s.pid=0; s.n=2; s.opp_rating=1760; s.opp_pid=0xBEEF
w.cam_control='wasd'
for k,t in enumerate((0.5,1.2,2.2)):
    screen.fill((0,0,0)); w.draw()
    N.draw_matchup(s,w,screen,t,2.83)
    pygame.image.save(screen,'/tmp/intro%d.png'%k)
w.draw(); B.World.draw_hud if hasattr(B.World,'draw_hud') else None
pygame.image.save(screen,'/tmp/lineup_%s.png'%('and' if B.TOUCHUI.ANDROID else 'pc'))
print("ok", B.TOUCHUI.ANDROID)
