import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
random.seed(1)
a=['shield_counter','tank','scout']; b=['tank','guardian','storm']
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
for i in range(30): w.update(1/60)
sc=[p for p in w.players if p.archetype=='shield_counter'][0]; en=[p for p in w.players if p.team!=sc.team][0]
print("max",sc.hyper_charge_max)
en.max_hp=en.hp=1e9
for i in range(120): en.take_damage(150, sc)
print("charge",sc.hyper_charge, "active",sc.hyper_charge_active)
sc.hyper_charge=sc.hyper_charge_max-100
en.take_damage(150, sc)
print("after fill active",sc.hyper_charge_active, sc.hyper_charge_until>w.time)
