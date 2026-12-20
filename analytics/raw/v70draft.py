import json, math
T = json.load(open('/tmp/evo/tables.json'))
def _lg(p): p=min(0.97,max(0.03,p)); return math.log(p/(1-p))
def _sg(x): return 1/(1+math.exp(-x))
def solo(a):
    w,n=T["solo"].get(a,[0,0]); return (w+5*0.5)/(n+10)
def strength(a,mode):
    w,n=T["mode"].get(mode,{}).get(a,[0,0]); return (w+10*solo(a))/(n+10)
def pwin(a,b,mode):
    base=_sg(_lg(strength(a,mode))-_lg(strength(b,mode)))
    w,n=T["pair"].get(a+"|"+b,[0,0])
    return (w+6*base)/(n+6)
def pick(unavail, pool, my, enemy, mode, ke):
    av=[a for a in pool if a not in unavail]
    def val(c):
        s=strength(c,mode)
        m=sum(pwin(c,e,mode) for e in enemy)/len(enemy) if enemy else s
        v=0.5*s+0.5*m
        import os
        rk=float(os.environ.get('RISK','0.25'))
        if not enemy and not my: rk=float(os.environ.get('RISK_FIRST',str(rk)))
        if ke>0 and rk>0:
            rest=[x for x in av if x!=c]
            top=sorted((pwin(x,c,mode) for x in rest),reverse=True)[:max(1,ke)]
            v-=rk*(sum(top)/len(top)-0.5)
        return v
    return max(av,key=val)
def ban(unavail, pool, mode):
    av=[a for a in pool if a not in unavail]
    return max(av,key=lambda a:strength(a,mode))

import itertools
def relay_p(my, en, mode, carry=0.72):
    from functools import lru_cache
    @lru_cache(None)
    def f(i,j,who):
        if i>=len(my): return 0.0
        if j>=len(en): return 1.0
        p=pwin(my[i],en[j],mode)
        if who==0: p*=carry
        elif who==1: p=1-(1-p)*carry
        return p*f(i,j+1,0)+(1-p)*f(i+1,j,1)
    return f(0,0,-1)
def order(my, en_order, mode):
    best=max(itertools.permutations(my),key=lambda o:relay_p(tuple(o),tuple(en_order),mode))
    return list(best)

def _greedy_rest(un, pool, picks, cur, mode):
    picks={0:list(picks[0]),1:list(picks[1])}; un=list(un)
    while len(picks[0])<3 or len(picks[1])<3:
        if len(picks[cur])>=3: cur=1-cur; continue
        av=[a for a in pool if a not in un]
        en=picks[1-cur]
        def v(c):
            s=strength(c,mode); m=sum(pwin(c,e,mode) for e in en)/len(en) if en else s
            return 0.5*s+0.5*m
        x=max(av,key=v); picks[cur].append(x); un.append(x); cur=1-cur
    return picks
def pick_la(unavail, pool, my, enemy, mode, ke, me=0):
    av=[a for a in pool if a not in unavail]
    def val(c):
        s=strength(c,mode); m=sum(pwin(c,e,mode) for e in enemy)/len(enemy) if enemy else s
        return 0.5*s+0.5*m
    cands=sorted(av,key=val,reverse=True)[:8]
    best=None;bv=-1
    for c in cands:
        P={me:list(my)+[c],1-me:list(enemy)}
        P=_greedy_rest(list(unavail)+[c],pool,P,1-me,mode)
        a=P[me]; b=P[1-me]
        bo=order(b,a,mode) if False else sorted(b,key=lambda x:-strength(x,mode))
        ao=order(a,bo,mode)
        v=relay_p(tuple(ao),tuple(bo),mode)
        if v>bv: bv=v;best=c
    return best
