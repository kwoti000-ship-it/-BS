import os, random, sys, time, json
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
seed=int(sys.argv[1]); secs=float(sys.argv[2]); out=sys.argv[3]
rng=random.Random(seed)
pool=[b for b in B.BRAWLER_TYPES if b not in ("heist_safe","sandbag")]
res={}
t_end=time.time()+secs; n=0
while time.time()<t_end:
    p=pool[:]; rng.shuffle(p); a=p[:3]; b=p[3:6]
    random.seed(rng.random())
    try:
        loads={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
        w=B.World(screen,font,mode="knockout",two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=loads,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
        w.grid=B.GridMap(mode="knockout",map_data=B.generate_empty_map()); w.is_duel_mode=True
        dd={}
        for i in range(60*150):
            for q in w.players:
                if q.is_human: q.net_ai=True
                dd[q.archetype]=max(dd.get(q.archetype,0),getattr(q,'damage_dealt',0))
            w.update(1/60)
            if w.state=="match_over": break
            if w.state=="round_over":
                for k in range(200): w.update(1/60)
        mw=getattr(w,"match_winner",None)
        if mw is None:
            mw = 0 if w.rounds_won[0]>w.rounds_won[1] else (1 if w.rounds_won[1]>w.rounds_won[0] else -1)
        for t,lu in ((0,a),(1,b)):
            for x in lu:
                r=res.setdefault(x,[0,0,0,0.0])
                r[0]+=1; r[1]+= (mw==t); r[2]+= (mw not in (t,-1)); r[3]+=dd.get(x,0)
        n+=1
    except Exception as e:
        print("err",a,b,repr(e)[:120],flush=True)
json.dump(res,open(out,'w')); print("matches",n)
