import os, random, traceback
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
vec2=B.vec2
names=["bruiser","naoya","mahoraga","reze","baldwin_iv","mogger","yoin","toji","storm","frost","medic","sukuna","jogo"]
orig=B.Player._bs_tick
def chk(self,dt):
    try: orig(self,dt)
    except Exception: traceback.print_exc(); raise SystemExit(1)
B.Player._bs_tick=chk
for n in names:
    random.seed(5)
    a=[n,"medic","tank"]; b=["tank","guardian","scout"]
    loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
    w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map()); w.is_duel_mode=True
    me0=[p for p in w.players if p.archetype==n and p.team==0][0]
    for i in range(60*25):
        for p in w.players:
            if p.is_human: p.net_ai=True
        if i%90==10:
            me=[p for p in w.players if p.archetype==n and p.team==0 and p.alive]
            en=[p for p in w.players if p.team==1 and p.alive]
            if me and en:
                m=me[0]; d=en[0].pos-m.pos
                for sk in (getattr(m,'skill_q',None),getattr(m,'skill_e',None)):
                    if sk: sk.use(m,w.time,w.bullets,d)
                if n=="bruiser": m.slide(w.time,d)
        w.update(1/60)
        if i%600==0: screen.fill((0,0,0)); w.draw()
    print(n,w.state,int(me0.damage_dealt),int(me0.hp),int(me0.max_hp),me0.alive)
