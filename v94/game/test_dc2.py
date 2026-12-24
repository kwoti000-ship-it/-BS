import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', ANDROID_ARGUMENT='/tmp/aa', ANDROID_PRIVATE='/tmp/aa')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
for seed in range(4):
    random.seed(seed)
    a=['death_creator','tank','ranger']; b=['assassin','guardian','storm'][seed%3:]+['ranger']
    loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
    w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
    dc=[p for p in w.players if p.archetype=='death_creator'][0]
    casts=[0,0]; 
    for i in range(3600):
        w.update(1/60)
        if i%20==0: w.draw()
        if i%600==0 and dc.alive: dc.hyper_charge_active=False
    print(seed,"dc alive",dc.alive,[int(x) for x in dc.dc_hp],"skels",len(getattr(w,'dc_skels',[])),"state",w.state)
