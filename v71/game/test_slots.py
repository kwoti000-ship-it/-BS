import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, netplay as N
N.TEAM_N[0]=3
random.seed(1); pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
for md in ("knockout","gemgrab"):
    w=B.World(screen,font,mode=md,two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode=md,map_data=B.generate_empty_map()); w.is_duel_mode=True
    for i in range(60): w.update(1/60)
    log=[]
    for k in range(3):
        p=N._active(w,1)
        if p is None: break
        x0=p.pos.x
        for i in range(90): w.update(1/60)
        log.append((p.archetype[:10], N.slot_owner(w,1), getattr(p,'net_ai',None), round(p.pos.x-x0)))
        p.take_damage(999999, None)
        for i in range(200): w.update(1/60)
    print(md, w.state, log, "members", N.team_members(3))
