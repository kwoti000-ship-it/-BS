# -*- coding: utf-8 -*-
"""크래시 검사: 전 모드(보스 사냥 포함) × 평지 경쟁전 끝까지 + 실제 맵 몇 판(보스 사냥은 핫존 맵). 예외가 하나라도 나면 실패(종료코드 1)."""
import os, sys, random, traceback, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common


def main(n=2):
    B = common.load_game()
    ids = common.brawlers(B)
    bad = 0
    t0 = time.time()
    games = 0
    for m in common.MODES:
        for k in range(n):
            R = random.Random(777 + k * 31 + common.MODES.index(m))
            s = R.sample(ids, 6)
            try:
                common.run_match(B, m, s[:3], s[3:], 4242 + k)
                games += 1
            except Exception:
                bad += 1
                traceback.print_exc()
        mp = {"knockout": "KNOCKOUT", "gemgrab": "GEMGRAB", "hotzone": "HOTZONE", "heist": "HEIST", "boss": "HOTZONE"}[m]
        gm = "hotzone" if m == "boss" else m
        for mi in (1, 2, 3):
            R = random.Random(99 + mi)
            s = R.sample(ids, 6)
            try:
                random.seed(mi)
                w = common.new_world(B, m, s[:3], s[3:])
                w.grid = B.GridMap(mode=gm, map_data=getattr(B, "MAP_%s_%d" % (mp, mi)))
                if hasattr(B, "_bs_relocate"):
                    B._bs_relocate(w)
                for i in range(60 * 90):
                    common._prep(w, None)
                    w.update(1 / 60)
                    if i % 900 == 0:
                        w.draw()
                    if w.state == "match_over":
                        break
                games += 1
            except Exception:
                bad += 1
                traceback.print_exc()
    print("crash test: games", games, "errors", bad, "secs", round(time.time() - t0))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main(int(sys.argv[1]) if len(sys.argv) > 1 else 2) else 0)
