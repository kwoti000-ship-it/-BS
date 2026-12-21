import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
pairs=[("jogo","denji"),("tokyo_madness","ranger"),("trickster","coco"),("scout","higuruma"),("shield_counter","sans"),("full_rage","jogo")]
for a0,b0 in pairs:
    random.seed(3)
    a=[a0,"medic","tank"]; b=[b0,"bruiser","scout" if b0!="scout" else "tank"]
    loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
    w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map()); w.is_duel_mode=True
    for p in w.humans: p.net_ai=True
    for i in range(60*25):
        for p in w.players:
            if p.is_human: p.net_ai=True
        w.update(1/60)
        if i%300==0: screen.fill((0,0,0)); w.draw()
    st=[(p.archetype[:8],int(p.damage_dealt)) for p in w.players]
    print(a0,b0,w.state,st, "tm",[getattr(p,'tm_hits',None) for p in w.players if p.archetype=='tokyo_madness'])
random.seed(1); a=["shield_counter","medic","tank"]; b=["coco","tank","medic"]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
for i in range(30): w.update(1/60)
sc=[p for p in w.players if p.archetype=="shield_counter"][0]; v=[p for p in w.players if p.team!=sc.team][0]
v.take_damage(100,sc); print("sc dealt",sc.damage_dealt)
d=[p for p in w.players if p.team!=sc.team][0]
