# -*- coding: utf-8 -*-
"""모든 브롤러 Q/E 를 거리마다 움직이는 상대에게 실제로 써서 (피해, 행동불가 시간, 내 회복) 을 잼 → game/skill_dmg.py
BS_GAME=game python tools/measure_skill_dmg.py"""
import os, sys, random, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "evo"))
import common
DIST = (45, 90, 140, 200, 270, 350, 440, 540, 660, 800, 960)
SECS = 3.0


def cast_once(B, a, slot, L, seed):
    V = B.vec2
    random.seed(seed * 977 + L)
    w = common.new_world(B, "knockout", ["tank"], ["tank"])
    w.grid.blocked = lambda *x: False
    w.grid.los = lambda *x: True
    me = w.create_player(a, 0, V(990 - L / 2, 540), a)
    foe = w.create_player("tank", 1, V(990 + L / 2, 540), "tank")
    w.players = [me, foe]; w.humans = []; w.human = None
    w.bullets[:] = []; w.hazards[:] = []; w.gas_start = 1e9
    foe.max_hp = foe.hp = 5000.0
    me.hp = me.max_hp * 0.5
    for p in (me, foe):
        p.is_human = True; p.control = None                         # 사람 취급(입력 없음): 캐릭터 고유 처리는 그대로 돌게
        p.next_fire = 1e9
    w.time = 10.0
    me.target = foe
    sk = getattr(me, "skill_" + slot, None)
    if sk is None or (slot == "e" and sk is getattr(me, "skill_q", None)):
        return None
    sk.ready_at = 0
    side = random.choice((1.0, -1.0)); nxt = w.time + random.uniform(0.2, 0.7)
    foe.vel = V(0, side * 215.0)
    dealt = cc = heal = moved = 0.0
    p0 = V(me.pos)
    hp0 = me.hp
    d = foe.pos - me.pos
    t0 = w.time
    r = (me.cast_skill_q if slot == "q" else me.cast_skill_e)(w.time, d)
    used = sk.ready_at > t0
    for i in range(int(SECS * 60)):
        t = w.time
        me.next_fire = foe.next_fire = 1e9
        if t >= nxt:
            nxt = t + random.uniform(0.35, 0.95); side = random.choice((1.0, -1.0, 0.0))
        hard = t < getattr(foe, "frozen_until", 0.0)
        kb = t < getattr(foe, "knockback_until", 0.0) or t < getattr(foe, "spiderman_pull_until", 0.0)
        if hard:
            cc += 1 / 60
        elif t < getattr(foe, "slow_until", 0.0):
            cc += 0.2 / 60
        if t < getattr(foe, "skill_silence_until", 0.0):
            cc += 0.25 / 60
        if not hard and not kb:
            y = foe.pos.y + side * 215.0 / 60
            foe.pos = V(foe.pos.x, max(200, min(880, y))); foe.vel = V(0, side * 215.0)
        w.update(1 / 60)
        dealt += min(2500.0, max(0.0, 5000.0 - foe.hp)); foe.hp = foe.max_hp = 5000.0; foe.alive = True
        moved = max(moved, (me.pos - p0).length())
        heal = max(heal, me.hp - hp0)
        if w.state != "playing":
            w.state = "playing"
        if me not in w.players or foe not in w.players:
            w.players = [me, foe]
    return dealt, cc, heal, moved, used, float(getattr(sk, "cooldown", 6.0))


def one(a):
    B = common.load_game()
    row = {}
    for slot in "qe":
        D = []; C = []; H = M = cd = 0.0; use = 0
        for L in DIST:
            R = []
            for s in (1, 2, 3):
                try:
                    r = cast_once(B, a, slot, L, s)
                except Exception as e:
                    r = None
                if r:
                    R.append(r)
            n = max(1, len(R))
            D.append(int(sum(x[0] for x in R) / n)); C.append(round(sum(x[1] for x in R) / n, 2))
            H = max(H, sum(x[2] for x in R) / n); M = max(M, sum(x[3] for x in R) / n)
            use += sum(x[4] for x in R)
            if R:
                cd = R[0][5]
        row[slot] = (tuple(D), tuple(C), int(H), int(M), round(cd, 1), use)
    return a, row


if __name__ == "__main__":
    from multiprocessing import Pool
    B = common.load_game()
    ids = sys.argv[1].split(",") if len(sys.argv) > 1 else common.brawlers(B)
    res = {}
    with Pool(2) as p:
        for a, o in p.imap_unordered(one, ids):
            res[a] = o
            print(len(res), a, o, flush=True)
    if len(sys.argv) < 2:
        with open(os.path.join(ROOT, "game", "skill_dmg.py"), "w", encoding="utf-8") as f:
            f.write("# tools/measure_skill_dmg.py 가 잰 값: 거리(_SKD_D)마다 (피해, 행동불가 초), 회복, 이동 거리, 쿨타임, 발동 횟수\n_SKD_D = %r\n_SKD = {\n" % (DIST,))
            for a in ids:
                f.write("    %r: %r,\n" % (a, (res[a]["q"], res[a]["e"])))
            f.write("}\n")
