import os,sys,random,traceback,json
os.environ.update(SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy')
sys.path.insert(0,'/home/claude/bsapk/game')
import pygame; pygame.init(); screen=pygame.display.set_mode((1980,1080)); font=pygame.font.Font(None,24)
import brawl as B
kind,N,flags,seed0=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4])
mode=sys.argv[5] if len(sys.argv)>5 else "knockout"
for k_ in B._V69: B._V69[k_]=(k_ in flags.split(','))
gear=os.environ.get("GEAR")
_AIMB=os.environ.get("AIMB")
if _AIMB:
    _sa=B.smart_aim; _W=[None]
    def _smart(sp,tp,tv,ps):
        w=_W[0]; bl=None
        if w is not None:
            for p in w.players:
                if p.pos is sp: bl=float(_AIMB) if getattr(p,'_bs_new',False) else None
        if bl is None: return _sa(sp,tp,tv,ps)
        to=tp-sp
        if to.length_squared()==0: return None
        aim=B.compute_intercept(sp,tp,tv,max(ps,1e-3),max_time=2.0)
        if aim is None or aim.length_squared()==0: return to
        if to.normalize().dot(aim.normalize())<B.math.cos(B.math.radians(65.0)): return to
        return aim*bl+to*(1-bl)
    B.smart_aim=_smart
types=[a for a in B.BRAWLER_TYPES if a not in ("heist_safe","sandbag","random")]
res=[0,0,0]
for k in range(N):
  for vt in (0,1):
    R=random.Random(seed0+k); 
    if kind in ("duel","mirror"): pool=R.sample(types,2); a,b=[pool[0]],[pool[1]]
    elif kind=="mirror": pool=R.sample(types,1); a,b=[pool[0]],[pool[0]]
    else: pool=R.sample(types,6); a,b=pool[:3],pool[3:]
    random.seed(seed0*7+k)
    lo={0:[B.random_loadout_for_brawler(x) for x in a],1:[B.random_loadout_for_brawler(x) for x in b]}
    for _key,_env in (("star_power","SP"),("gadget","GD")):
        if os.environ.get(_env) is not None:
            for i in range(len(lo[vt])): lo[vt][i][_key]=int(os.environ[_env])
    if gear:
        for i,x in enumerate((a,b)[vt]): lo[vt][i]["gears"]=gear.split(',')
    order=os.environ.get("ORDER")
    if order and kind not in ("duel","mirror"):
        L=(a,b)[vt]; Lo=lo[vt]
        S=B._BS_MODE_STR.get(mode,{})
        if order=="model":
            sys.path.insert(0,'/tmp/evo'); import v70draft as NV
            other=(b,a)[vt]
            if os.environ.get("BASEORDER")=="desc": other=B._v69_order(other,mode)
            o=NV.order(L,other,mode); idx=[L.index(x) for x in o]
        else:
            idx=sorted(range(3),key=lambda i:-S.get(L[i],50)) if order=="desc" else sorted(range(3),key=lambda i:S.get(L[i],50))
        L2=[L[i] for i in idx]; lo[vt]=[Lo[i] for i in idx]
        if vt==0: a=L2
        else: b=L2
        if os.environ.get("BASEORDER")=="desc":
            ob=(b,a)[vt]; oL=lo[1-vt]; ix=sorted(range(3),key=lambda i:-S.get(ob[i],50)); ob2=[ob[i] for i in ix]; lo[1-vt]=[oL[i] for i in ix]
            if vt==0: b=ob2
            else: a=ob2
    w=B.World(screen,font,mode=mode,two_players=True,practice_pair=None,competitive_lineups=(a,b),competitive_loadouts=lo,key_config=B.load_key_config(),is_3p=False,is_training=False,training_brawler=None)
    _mp={"knockout":"KNOCKOUT","gemgrab":"GEMGRAB","hotzone":"HOTZONE","heist":"HEIST"}[mode]
    if _AIMB: _W[0]=w
    w.grid=B.GridMap(mode=mode,map_data=getattr(B,"MAP_%s_%d"%(_mp,k%3+1))); w.is_duel_mode=True
    for i in range(60*(60 if kind in ("duel","mirror") else 110)):
        for p in w.players:
            if p.is_human: p.net_ai=True
            p._bs_force_pro=True; p._bs_v69=(os.environ.get('V69BOTH')!='0') or (p.team==vt); p._bs_new=(p.team==vt)
            if p.team==vt:
                if os.environ.get("DODGEW"): p._bs_dodge_w=float(os.environ["DODGEW"])
                if os.environ.get("SKW"): p._bs_skill_wait=float(os.environ["SKW"])
        try: w.update(1/60)
        except Exception: traceback.print_exc(); raise SystemExit(1)
        if w.state in("round_over","match_over") and kind not in ("duel","mirror"): break
        if kind in ("duel","mirror") and not all(p.alive for p in w.players if p.archetype not in("heist_safe",)): break
    if kind in ("duel","mirror"):
        P={p.team:p for p in w.players if p.archetype!="heist_safe"}
        r=lambda p:(p.hp/p.max_hp if p.alive else 0)
        d=r(P[vt])-r(P[1-vt]); rw = vt if d>0.02 else ((1-vt) if d<-0.02 else -1)
    else:
        rw=getattr(w,'round_winner',None)
    res[0 if rw==vt else (2 if rw in (0,1) else 1)]+=1
    if os.environ.get("TAG"):
        _hp={p.team:round(p.hp/max(1,p.max_hp),3) if p.alive else 0.0 for p in w.players if p.archetype!="heist_safe"}
        rec={"id":"%s-%d-%d"%(os.environ["TAG"],seed0+k,vt),"exp":os.environ.get("EXP",kind),"new":os.environ.get("NEWV","new"),"base":os.environ.get("BASEV","base"),"kind":kind,"seed":seed0+k,"mode":mode,"map":k%3+1,"new_team":vt,"lineups":[a,b],"winner":rw if rw in (0,1) else -1,"new_won":rw==vt,"draw":rw not in (0,1),"t":round(w.time,1),"hp":_hp}
        open('/tmp/evo/raw_%s.jsonl'%os.environ["TAG"],'a').write(json.dumps(rec,ensure_ascii=False)+"\n")
print(json.dumps({"kind":kind,"mode":mode,"flags":flags,"gear":gear,"order":os.environ.get("ORDER"),"sp":os.environ.get("SP"),"gd":os.environ.get("GD"),"V69_draw_V68":res}),flush=True)
