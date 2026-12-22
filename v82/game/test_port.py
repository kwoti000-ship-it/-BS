import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
random.seed(3)
a=['death_creator','tank','scout']; b=['shield_counter','guardian','storm']
loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
for i in range(5): w.update(1/60)
print([(p.archetype,p.team,round(p.pos.x),round(p.pos.y),p.radius) for p in w.players])
def portrait(w,p,size=300):
    tmp=pygame.Surface((size,size),pygame.SRCALPHA)
    old=B.vec2(p.pos.x,p.pos.y); new=B.vec2(size/2,size/2); dl=new-old
    scr=w.screen
    dc=getattr(p,'dc_pos',None)
    p.pos=new.copy()
    if dc is not None:
        for i in range(len(dc)): dc[i]=dc[i]+dl
    p.draw(tmp)
    p.pos=old
    if dc is not None:
        for i in range(len(dc)): dc[i]=dc[i]-dl
    return tmp
for i,p in enumerate(w.players):
    s=portrait(w,p); pygame.image.save(s,'/tmp/port%d.png'%i)
print("ok")
