"""모든 브롤러의 Q/E 를 빈 경기장에서 실제로 써 보고 모양·사거리를 잼 → game/skill_range.py
python tools/measure_skills.py   (brawl.py 를 만든 뒤 실행)"""
import os, sys, random, math
os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(ROOT, "game")); sys.path.insert(0, ".")
import pygame
pygame.init(); screen = pygame.display.set_mode((1980, 1080)); font = pygame.font.Font(None, 20)
import brawl as B
V = B.vec2
base = B.World(screen, font, mode="knockout", two_players=True)


def run(arch, slot, dummy=None, aim=300.0, ticks=150):
    random.seed(5)
    w = B.World(screen, font, mode="knockout", two_players=True)
    w.grid.blocked = lambda *a: False
    w.grid.los = lambda *a: True
    me = w.create_player(arch, 0, V(700, 540), arch, is_human=True)
    foe = w.create_player("tank", 1, V(700, 540) + V(dummy if dummy else (900, -450)), "tank", is_human=True)
    for p in (me, foe):
        p.control = None
    foe.hp = foe.max_hp = 10 ** 7
    w.players = [me, foe]
    w.humans = [me, foe]
    me.skill_silence_until = 0
    p0, f0 = V(me.pos), V(foe.pos)
    shots, seen, moved, hit = [], set(), 0.0, False
    sk = getattr(me, "skill_" + slot, None) or me.skill
    sk.ready_at = 0
    cast = getattr(me, "cast_skill_" + slot)
    cast(w.time, V(aim, 0))
    for i in range(ticks):
        for b in w.bullets:
            if id(b) not in seen and b.owner is me:
                seen.add(id(b))
                v = V(b.vel)
                if v.length() > 1:
                    reach = getattr(b, "max_dist", None) or v.length() * getattr(b, "life", 1.0)
                    shots.append((math.degrees(math.atan2(v.y, v.x)), min(900.0, float(reach)), float(b.radius)))
        w.update(1 / 60)
        if i < 60:
            moved = max(moved, (me.pos - p0).length())
        if foe.hp < foe.max_hp - 0.5 or (foe.pos - f0).length() > 12:
            hit = True
    return shots, moved, hit


def measure(arch, slot):
    kind = dict(zip("qe", B._BS_MAN.get(arch, ("", "")))).get(slot, "")
    shots, moved, _ = run(arch, slot)
    if moved > 60:
        return ("dash", int(min(600, moved)), 0)
    if shots:
        angs = [s[0] for s in shots]
        reach = int(max(s[1] for s in shots))
        rad = int(max(s[2] for s in shots))
        spread = max(abs(a) for a in angs)
        if spread > 150:
            return ("self", reach, 0)
        ang = sorted({int(round(x / 3.0)) * 3 for x in angs})
        if len(ang) > 9:                                    # 너무 촘촘하면 부채꼴 9줄로
            ang = sorted({ang[int(i * (len(ang) - 1) / 8)] for i in range(9)})
        return ("shot", reach, max(8, rad), tuple(ang))     # 투사체 하나하나의 각도·사거리·굵기
    front = [d for d in (70, 150, 250, 350, 460, 580) if run(arch, slot, (d, 0), aim=d)[2]]
    back = run(arch, slot, (-70, 0), aim=200)[2]
    if back:
        r = max([80] + [d for d in (150, 250, 350) if run(arch, slot, (-d, 0), aim=200)[2]]) if run(arch, slot, (-110, 0), aim=200)[2] else 80
        return ("self", int(r), 0)
    if front:
        far = max(front)
        if kind in ("aoe", "trap", "cc", "stun", "summon", "ult") and far >= 250:
            off = run(arch, slot, (250, 110), aim=273)
            return ("point", int(far), 130 if off[2] else 80)
        return ("line", int(far), 30)
    return ("buff", 0, 0)


if __name__ == "__main__":
    out = {}
    for n, a in enumerate(B.ARCHETYPE_ROLE):
        row = {}
        for slot in "qe":
            try:
                row[slot] = measure(a, slot)
            except Exception as e:
                print("skip", a, slot, e, file=sys.stderr)
                row[slot] = ("line", 350, 20)
        out[a] = (row["q"], row["e"])
        print(n, a, out[a], file=sys.stderr, flush=True)
    with open("skill_range.py", "w", encoding="utf-8") as f:
        f.write("# tools/measure_skills.py 가 잰 값: (모양, 거리, 크기)\n_SK_RANGE = {\n")
        for a, v in out.items():
            f.write("    %r: %r,\n" % (a, v))
        f.write("}\n")
