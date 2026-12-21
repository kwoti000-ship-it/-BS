import os, sys, random, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', BS_FORCE_FONT='1', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, touchui as T
random.seed(3)
pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
two = len(sys.argv)>1 and sys.argv[1]=='2p'
w=B.World(screen,font,mode="knockout",two_players=two,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
T.in_match=True
for i in range(400): w.update(1/60)
me=w.players[0]; me.skill_q.ready_at=w.time+4.3
T._joy.update(id=1, base=(300,800), cur=(400,740))
T._btn_fingers[5]='q'
screen.fill((0,0,0)); w.draw(); T.draw_overlay(screen)
pygame.image.save(screen,'/tmp/touch_a.png')
print("CD",T.CD, "bits", T._touch_bits(), "cam_on", w._cam_on)
me.skill_q.ready_at=0; w.draw(); print("bits ready", T._touch_bits(), "zoom_hq", getattr(w,'_zoom_hq',None))
