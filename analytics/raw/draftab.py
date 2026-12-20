import os,sys,random,traceback,json,time
os.environ.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy')
sys.path.insert(0,'/home/claude/bsapk/game'); sys.path.insert(0,'/tmp/evo')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B, v70draft as N
seed0,NN,mode,tag=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
types=[a for a in B.BRAWLER_TYPES if a not in ("heist_safe","sandbag","random")]
out=open('/tmp/evo/raw_%s.jsonl'%tag,'a')
def draft(newteam, first, pool):
    bans={0:[],1:[]}; picks={0:[],1:[]}
    for tm in (0,1):
        for _ in range(3):
            un=bans[0]+bans[1]
            if tm==newteam: x=N.ban(un,pool,mode)
            elif os.environ.get("BASED")=="v70": x=N.ban(un,pool,mode)
            else:
                B._BS_CUR_MODE[0]=mode
                x=B._bs_ai_pick(True,un,pool,picks[tm],picks[1-tm],pool[0])
            bans[tm].append(x)
    cur=first
    while len(picks[0])<3 or len(picks[1])<3:
        un=bans[0]+bans[1]+picks[0]+picks[1]
        ke=3-len(picks[1-cur])
        if cur==newteam:
            if os.environ.get("NEWD")=="la": x=N.pick_la(un,pool,picks[cur],picks[1-cur],mode,ke,cur)
            else: x=N.pick(un,pool,picks[cur],picks[1-cur],mode,ke)
        elif os.environ.get("BASED")=="v70": x=N.pick(un,pool,picks[cur],picks[1-cur],mode,ke)
        else:
            B._BS_CUR_MODE[0]=mode
            x=B._bs_ai_pick(False,un,pool,picks[cur],picks[1-cur],pool[0])
        picks[cur].append(x); cur=1-cur
    return bans,picks
for k in range(NN):
  R=random.Random(seed0+k); pool=R.sample(types,60)
  for newteam in (0,1):
    for first in (0,1):
        bans,picks=draft(newteam,first,pool)
        a=B._v69_order(picks[0],mode); b=B._v69_order(picks[1],mode)
        random.seed(seed0*13+k*4+newteam*2+first)
        lo={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
        t0=time.time()
        w=B.World(screen,font,mode=mode,two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=lo,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
        _mp={"knockout":"KNOCKOUT","gemgrab":"GEMGRAB","hotzone":"HOTZONE","heist":"HEIST"}[mode]
        mi=k%3+1
        w.grid=B.GridMap(mode=mode,map_data=getattr(B,"MAP_%s_%d"%(_mp,mi))); w.is_duel_mode=True
        for i in range(60*110):
            for p in w.players:
                if p.is_human: p.net_ai=True
                p._bs_force_pro=True; p._bs_v69=True
            try: w.update(1/60)
            except Exception: traceback.print_exc(); raise SystemExit(1)
            if w.state in("round_over","match_over"): break
        rw=getattr(w,'round_winner',None)
        rec={"id":"%s-%d-%d-%d"%(tag,seed0+k,newteam,first),"exp":"draft","new":os.environ.get("NEWV","v70draft"),"base":os.environ.get("BASEV","v69"),"seed":seed0+k,"mode":mode,"map":mi,"new_team":newteam,"first_picker":first,"new_first":newteam==first,"bans":bans,"picks":picks,"order":[a,b],"winner":rw if rw in (0,1) else -1,"new_won":(rw==newteam),"draw":rw not in (0,1),"t":round(w.time,1)}
        out.write(json.dumps(rec,ensure_ascii=False)+"\n"); out.flush()
print("done",tag)
