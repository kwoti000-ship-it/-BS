# -*- coding: utf-8 -*-
"""모든 브롤러의 '거리별 실제 평타 초당 피해'를 움직이는 상대에게 쏴서 잼 → game/dps_table.py (AI 가 설 거리를 정할 때 씀)
BS_GAME=game python tools/measure_dps.py"""
import os, sys, random, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "evo"))
import common
DIST = (36, 55, 90, 130, 180, 240, 310, 390, 480, 580, 700, 840, 1000)
SECS = 5.0


def one(a):
    B = common.load_game()
    V = B.vec2
    out = []
    for L in DIST:
        runs = []
        for seed in (1, 2, 3):
            random.seed(seed * 1013 + L * 7)
            w = common.new_world(B, "knockout", ["tank"], ["tank"])
            w.grid.blocked = lambda *x: False
            w.grid.los = lambda *x: True
            me = w.create_player(a, 0, V(500, 540), a)
            foe = w.create_player("tank", 1, V(500 + L, 540), "tank")
            w.players = [me, foe]; w.humans = []; w.human = None
            w.bullets[:] = []; w.hazards[:] = []
            w.gas_start = 1e9
            foe.max_hp = foe.hp = 6000.0
            for p in (me, foe):
                p.is_human = True; p.control = None                 # 사람 취급(입력 없음): 캐릭터 고유 처리(update_ai 안의 tick)는 그대로 돌게
            c0 = V(990 - L / 2, 540); base = c0; side = 1.0; nxt = 0.0; y = 0.0
            dealt = 0.0
            n = int(SECS * 60)
            for i in range(n):
                t = w.time
                if t >= nxt:
                    nxt = t + random.uniform(0.35, 0.95)
                    side = random.choice((1.0, -1.0, 1.0, -1.0, 0.0))
                y = max(-260.0, min(260.0, y + side * 215.0 / 60))
                if abs(y) >= 259:
                    side = -side
                me.pos = V(c0); me.hp = me.max_hp; me.alive = True
                me.vel = V(0, 0)
                foe.pos = V(c0.x + L, 540 + y); foe.vel = V(0, side * 215.0)
                me.target = foe
                foe.frozen_until = 0.0
                foe.skill_silence_until = 1e9
                try:
                    d = B._bs_aim(me, foe, me.bullet_speed)
                except Exception:
                    d = foe.pos - me.pos
                me.fire(t, d)
                w.update(1 / 60)
                dealt += min(1500.0, max(0.0, 6000.0 - foe.hp)); foe.hp = 6000.0; foe.max_hp = 6000.0; foe.alive = True
                if w.state != "playing":
                    w.state = "playing"
                if me not in w.players or foe not in w.players:
                    w.players = [me, foe]
            runs.append(dealt / SECS)
        out.append(int(round(sorted(runs)[1])))              # 우연한 이벤트가 끼지 않게 가운데 값
    return a, out


if __name__ == "__main__":
    from multiprocessing import Pool
    B = common.load_game()
    ids = [a for a in common.brawlers(B)]
    if len(sys.argv) > 1:
        for a in sys.argv[1].split(","):
            print(one(a))
        sys.exit()
    res = {}
    with Pool(2) as p:
        for a, o in p.imap_unordered(one, ids):
            res[a] = o
            print(len(res), a, o, flush=True)
    with open(os.path.join(ROOT, "game", "dps_table.py"), "w", encoding="utf-8") as f:
        f.write("# tools/measure_dps.py 가 잰 값: 좌우로 움직이는 상대에게 넣은 초당 평타 피해 (거리 _DPS_D 마다)\n_DPS_D = %r\n_DPS_T = {\n" % (DIST,))
        for a in ids:
            f.write("    %r: %r,\n" % (a, tuple(res[a])))
        f.write("}\n")
