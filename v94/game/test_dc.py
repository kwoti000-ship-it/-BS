import os, random, math
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
from pygame.math import Vector2 as vec2
random.seed(3)
a=['death_creator','ranger','tank']; b=['ranger','tank','assassin']
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
dc=[p for p in w.players if p.archetype=='death_creator'][0]
en=[p for p in w.players if p.team!=dc.team]
print("dc",dc.max_hp,dc.hp,dc.radius,dc.damage, "en",len(en))
for i in range(120): w.update(1/60)
print("hp",dc.hp,dc.dc_hp,[tuple(map(int,p)) for p in dc.dc_pos])
# 스킬
tg=en[0]; tg.pos=dc.pos+vec2(250,0); tg.hp=tg.max_hp
dc.cast_skill_q(w.time, vec2(1,0)); dc.cast_skill_e(w.time, vec2(1,0))
print("skels",len(w.dc_skels),"zones",len(w.dc_zones))
h0=tg.hp
for i in range(300): w.update(1/60)
print("target dmg", h0-tg.hp)
# 세그먼트 피해
dc.hp_before=dc.hp
tg2=en[0]
for part,(i) in enumerate((2,0)):
    d=dc.dc_hp[i]
    dc.dc_src_pos=dc.dc_pos[i]; dc.take_damage(5000, tg2)
    print("part",i,"hp",dc.dc_hp,"total",dc.hp,"alive",dc.alive,"mult",dc.dc_mult())
# 총알 몸통 판정
b0=B.Bullet(tg2, dc.dc_pos[1].copy(), vec2(1,0)*0.1, 100, radius=6, life=1)
print("hit body", dc.dc_hit(dc.dc_pos[1], 6), dc.dc_hit_i)
dc.dc_src_pos=dc.dc_pos[1]; dc.take_damage(99999,tg2)
w.update(1/60)
print("final", dc.dc_hp, dc.hp, dc.alive)
screen.fill((20,30,20)); w.draw(); pygame.image.save(screen,'/tmp/dc.png')
for k in range(30):
    for i in (0,1,2):
        if dc.dc_hp[i]>0:
            dc.dc_src_pos=dc.dc_pos[i]; dc.take_damage(99999,tg2)
    w.update(1/60)
    if k in (0,1,3): print(k,[int(x) for x in dc.dc_hp],int(dc.hp),dc.alive,"mult",round(dc.dc_mult(),2))
    if not dc.alive: break
print("끝", dc.alive, [int(x) for x in dc.dc_hp], dc.hp)
