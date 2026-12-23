import os, random
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
vec2=B.vec2
def mk(n):
    random.seed(2)
    a=[n,"tank","tank"]; b=["tank","guardian","tank"]
    loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
    w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map())
    for p in w.players:
        p.net_ai=False if False else True
        if p.team==1: p.max_hp=p.hp=99999; p.speed=0
    me=[p for p in w.players if p.archetype==n and p.team==0][0]
    for p in w.players:
        if p is not me: p.net_ai=True
    return w,me
for n in ["medic","naoya","toji","yoin","frost"]:
    w,me=mk(n)
    en=[p for p in w.players if p.team==1][0]
    for i in range(30): w.update(1/60)
    me.pos=en.pos-vec2(150,0)
    d=en.pos-me.pos
    for sk in (me.skill_q,me.skill_e):
        before=me.damage_dealt
        sk.ready_at=0; sk.use(me,w.time,w.bullets,d)
        for i in range(90): w.update(1/60)
        print(n,sk.mode,int(me.damage_dealt-before),"zones",len(getattr(w,'bs_zones',[])))
        me.pos=en.pos-vec2(150,0)
    if n=="frost":
        for i in range(300):
            me.fire(w.time,d); w.update(1/60)
        print("frost zones seen", len(getattr(w,'bs_zones',[])), int(me.damage_dealt))
w,me=mk("yoin")
en=[p for p in w.players if p.team==1][0]
for i in range(30): w.update(1/60)
me.pos=en.pos-vec2(150,0); d=en.pos-me.pos
me.skill_e.ready_at=0; me.skill_e.use(me,w.time,w.bullets,d)
print(len(w.bullets), [ (int(b.pos.x-en.pos.x),int(b.pos.y-en.pos.y),b.alive) for b in w.bullets][:5])
for i in range(20): w.update(1/60)
print([ (int(b.pos.x-en.pos.x),int(b.pos.y-en.pos.y),b.alive) for b in w.bullets][:5], me.damage_dealt, me.alive, me.skill_e.ready_at-w.time)
