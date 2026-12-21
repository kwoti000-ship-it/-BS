import os, sys, random, time
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', BS_FORCE_FONT='1')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
random.seed(3)
pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
for i in range(120): w.update(1/60)
kinds=["speed","firespeed","heal","damage","hyper","shield","cd_reset","lifesteal","crit","range","regen"]
w.powerups=[[B.vec2(600+i*70,400),k] for i,k in enumerate(kinds)]
me=w.players[0]; me.pos=B.vec2(900,600)
t=w.time
me.speed_boost_until=t+7; me.damage_boost_until=t+3; me.crit_until=t+9; me.regen_until=t+5
w.cam_control=None
screen.fill((0,0,0)); w.draw()
pygame.image.save(screen,'/tmp/orb.png')
# 모든 효과 먹어보기 (예외 없이 처리되는지)
for k in kinds:
    w.powerups=[[B.vec2(me.pos.x,me.pos.y),k]]
    w.update_powerups(1/60)
print("picked ok", len(w.powerups), me.hp, me.shield_until>w.time, me.lifesteal_until>w.time)
