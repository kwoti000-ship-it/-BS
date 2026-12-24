import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
from pygame.math import Vector2 as vec2
random.seed(2)
a=['death_creator','tank','ranger']; b=['ranger','tank','assassin']
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
dc=[p for p in w.players if p.archetype=='death_creator'][0]; en=[p for p in w.players if p.team!=dc.team][0]
dc.pos=vec2(700,500); en.pos=vec2(1100,520)
for i in range(5): w.update(1/60)
dc.cast_skill_q(w.time, vec2(1,0)); dc.cast_skill_e(w.time, vec2(1,0)); dc.attack(vec2(1,0)) if hasattr(dc,'attack') else None
shots={40:'/tmp/dc_a.png',100:'/tmp/dc_b.png'}
for i in range(130):
    dc.pos=vec2(700,500); en.pos=vec2(1100,520); en.hp=en.max_hp
    w.update(1/60)
    if i in shots:
        screen.fill((20,30,20)); w.draw(); pygame.image.save(screen.subsurface(pygame.Rect(500,250,900,500)),shots[i])
print("ok", dc.dc_pos[0], dc.dc_hp)
