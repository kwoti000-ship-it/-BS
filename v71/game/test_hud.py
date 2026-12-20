import os, sys, random, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa', BS_FORCE_FONT='1')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
random.seed(3)
pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
for i in range(240): w.update(1/60)
w.players[0].skill_q.ready_at=w.time+5; w.round=2
screen.fill((30,60,40)); w.draw()
pygame.image.save(screen,'/tmp/hud_a.png'); print("ANDROID",B.TOUCHUI.ANDROID)
