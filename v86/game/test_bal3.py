import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
for n in ["bruiser","naoya","mahoraga","reze","baldwin_iv","mogger","toji","storm","frost","medic","sukuna","yoin"]:
    random.seed(2)
    a=[n,"tank","tank"]; b=["tank","guardian","tank"]
    loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
    w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
    for p in w.players:
        p.net_ai=True
        if p.team==1: p.max_hp=p.hp=99999
    me=[p for p in w.players if p.archetype==n and p.team==0][0]
    me.max_hp=me.hp=99999
    ev={"split":0,"zone":0,"haz":0,"shield":0,"tb":0,"slash":0,"slide":0,"trail":0}
    for i in range(60*14):
        w.update(1/60)
        ev["split"]+=sum(1 for b_ in w.bullets if getattr(b_,'mg_split',False))
        ev["zone"]=max(ev["zone"],len(getattr(w,'bs_zones',[])))
        ev["haz"]=max(ev["haz"],len(w.hazards))
        ev["shield"]=max(ev["shield"],int(getattr(me,'shield',0)))
        ev["tb"]+=sum(1 for p in w.players if getattr(p,'rz_tb_until',0)>0)
        ev["slash"]+=sum(1 for b_ in w.bullets if b_.owner is me and b_.pierce and b_.radius==15)
        ev["slide"]=int(getattr(me,'slide_ready',0)>0)
    print(n,int(me.damage_dealt),ev)
