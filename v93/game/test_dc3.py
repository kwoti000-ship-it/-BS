import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
from pygame.math import Vector2 as vec2
random.seed(1)
a=['death_creator','tank','ranger']; b=['ranger','tank','assassin']
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
dc=[p for p in w.players if p.archetype=='death_creator'][0]
print("color",dc.color)
dc.pos=vec2(600,500); 
for i in range(5): w.update(1/60); dc.pos=vec2(600,500)
# 원 그리며 이동
import math
for i in range(150):
    dc.pos=vec2(600+i*3, 500+60*math.sin(i/12)); w.update(1/60); 
    dc.pos=vec2(600+i*3, 500+60*math.sin(i/12))
print("이동중", [tuple(map(int,p)) for p in dc.dc_pos])
dc.pos=dc.pos+vec2(160,0); w.update(1/60)
print("점멸후", [tuple(map(int,p)) for p in dc.dc_pos])
for i in range(30): w.update(1/60)
screen.fill((20,30,20)); w.draw(); pygame.image.save(screen,'/tmp/dc2.png')
