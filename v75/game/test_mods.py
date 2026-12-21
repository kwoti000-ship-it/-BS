import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', BS_FORCE_FONT='1')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, netplay as N
for mod in (0,2,3,4,6):
  for md in ("heist","knockout"):
    N.ONLINE_MOD[0]=mod
    random.seed(5)
    pool=B.BRAWLER_TYPES.copy(); random.shuffle(pool)
    a=[pool.pop(0) for _ in range(3)]; b=[pool.pop(0) for _ in range(3)]
    loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
    w=B.World(screen,font,mode=md,two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode=md,map_data=B.generate_empty_map()); w.is_duel_mode=True
    for i in range(600): w.update(1/60)
    print(mod, md, w.state, [ (p.archetype[:8], int(p.max_hp)) for p in w.players][:4], getattr(w,'mod_dmg',1))
