# -*- coding: utf-8 -*-
"""YUJUN CLIENT — 검색(/) → 맵(M), PC 는 L·N·S 키로도 여는 보조(치트) 클라이언트.

원칙
- '입력 비트'와 '내 화면'만 건드린다. 온라인은 락스텝이라 상대 기기 계산을 바꾸지 않아 화면이 안 어긋난다.
- 온라인 입력은 D틱 뒤에 적용된다 → 모든 판단을 '내 입력이 실제로 먹는 순간'의 미래 상태로 한다.
- 억지 회피 금지: 맞아도 별거 아니면 무시, 내 이동 방향에서 제일 적게 벗어나는 쪽만 고른다.
- 능력치를 바꾸는 3개(특수 탭)는 netplay 가 양쪽 기기에 같은 틱으로 알린다.
패치노트에 기능을 그대로 적어 둔다 (누구나 같은 메뉴를 열 수 있음)."""
import json
import math
import os
import random
import sys
import time

import pygame

import glassui as G

B_UP, B_DOWN, B_LEFT, B_RIGHT, B_BLINK, B_Q, B_E, B_SLIDE = 1, 2, 4, 8, 16, 32, 64, 128
MOVE = B_UP | B_DOWN | B_LEFT | B_RIGHT
DT = 1.0 / 60.0

CATS = [("dodge", "회피"), ("attack", "공격"), ("move", "이동"), ("info", "정보"), ("sync", "특수"), ("tier", "티어")]
MODS = [
    ("GhostMove", "dodge", "고스트 무빙", "맞을 탄만 골라 최소한으로 비켜섬. 가던 방향은 유지"),
    ("FakeStep", "dodge", "페이크 스텝", "상대가 쏜 직후 방향을 꺾어서 예측샷을 흘려보냄"),
    ("SafeBlink", "dodge", "세이프 점멸", "걸어서 못 피하는 큰 피해만 점멸·슬라이딩으로 회피"),
    ("ZoneGuard", "dodge", "장판 가드", "위험 장판은 돌아가고, 지나갈 이득이 크면 그냥 통과"),
    ("AutoSkill", "attack", "스마트 스킬", "스킬 종류마다 제일 잘 맞는 순간에만 사용"),
    ("KillCalc", "attack", "킬각 계산기", "지금 잡을 수 있으면 표시·마무리. 유준볼은 골각도 표시"),
    ("LagCancel", "attack", "지연 상쇄", "쿨이 끝나는 바로 그 틱에 스킬이 나가게 미리 입력"),
    ("RangeKeep", "move", "사거리 유지", "나는 닿고 상대는 안 닿는 거리로 살짝 보정"),
    ("SmartPath", "move", "벽 타기", "벽에 막히면 막힌 쪽을 알아서 돌아감"),
    ("AutoPick", "move", "자동 줍기", "가까운 젬·오브·유준볼 공 쪽으로 살짝 보정"),
    ("CoolScan", "info", "쿨타임 스캐너", "상대 Q·E·점멸이 몇 초 남았는지 머리 위에 표시"),
    ("Opening", "info", "빈틈 포착", "상대 스킬이 전부 빠진 순간 초록 링"),
    ("BulletPath", "info", "탄 궤적", "나한테 맞을 탄만 빨간 선으로 표시"),
    ("ESP", "info", "위치 추적", "수풀에 숨은 적도 보임"),
    ("Hitbox", "info", "히트박스", "모든 판정 크기를 선으로 표시"),
    ("Edge", "sync", "쿨타임 8% 단축", "내 스킬 쿨이 조금 더 빨리 돎"),
    ("FullHyperCharge", "sync", "풀 하이퍼", "하이퍼차지 항상 켜짐 (티 많이 남)"),
    ("GodMode", "sync", "무적", "피해를 안 받음 (티 많이 남)"),
]
NAMES = [m[0] for m in MODS]
CLIENT_MODS = ("GhostMove", "FakeStep", "SafeBlink", "ZoneGuard", "AutoSkill", "KillCalc", "LagCancel", "RangeKeep", "SmartPath", "AutoPick")
LEVELED = ("GhostMove", "FakeStep", "SafeBlink", "AutoSkill", "RangeKeep")
PRESETS = [
    ("자연스럽게", {"GhostMove": 1, "FakeStep": 1, "SafeBlink": 1, "ZoneGuard": 2, "LagCancel": 2, "CoolScan": 2, "Opening": 2}),
    ("균형", {"GhostMove": 2, "FakeStep": 2, "SafeBlink": 2, "ZoneGuard": 2, "AutoSkill": 2, "KillCalc": 2, "LagCancel": 2, "SmartPath": 2, "AutoPick": 2,
             "CoolScan": 2, "Opening": 2, "BulletPath": 2}),
    ("최대", {"GhostMove": 3, "FakeStep": 3, "SafeBlink": 3, "ZoneGuard": 3, "AutoSkill": 3, "KillCalc": 3, "LagCancel": 3, "RangeKeep": 3, "SmartPath": 3,
             "AutoPick": 3, "CoolScan": 3, "Opening": 3, "BulletPath": 3, "ESP": 3}),
    ("전부 끄기", {}),
]
SLIDERS = ('bruiser', 'vanguard', 'corrupted_toxic', 'trapper', 'guardian', 'reinhard', 'akani', 'subaru', 'shironi', 'aoni', 'sukuna', 'magma', 'slasher')
AIM_BLINK = ("gojo", "gojo_shibuya", "oblivion", "rewinder", "aizen")          # 점멸 방향이 '이동 방향'이 아닌 캐릭 → 회피용으로 안 씀

ON = set()                    # 켜 둔 기능 (netplay.CHEAT 와 같은 객체)
LV = {n: 2 for n in NAMES}    # 세기 1 약 · 2 중 · 3 강
SHOW_LIST = [True]
_DIRS = [(0.0, 0.0)] + [(math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)) for i in range(8)]
_BITS = [0, B_RIGHT, B_RIGHT | B_DOWN, B_DOWN, B_LEFT | B_DOWN, B_LEFT, B_LEFT | B_UP, B_UP, B_RIGHT | B_UP]


# ---------------------------------------------------------------- 저장
def _path():
    try:
        import touchui
        return os.path.join(touchui.data_dir(), "client.json")
    except Exception:
        return None


def load():
    try:
        d = json.load(open(_path(), encoding="utf-8"))
        LV.update({k: int(v) for k, v in d.get("lv", {}).items() if k in LV and 1 <= int(v) <= 3})
        ON.update(k for k in d.get("on", []) if k in LV and k not in ("GodMode", "FullHyperCharge"))
        SHOW_LIST[0] = bool(d.get("list", True))
    except Exception:
        pass


def save():
    try:
        json.dump({"on": sorted(ON), "lv": LV, "list": SHOW_LIST[0]}, open(_path(), "w", encoding="utf-8"))
    except Exception:
        pass


# ---------------------------------------------------------------- 상태
class Ctx:
    def __init__(self):
        self.out = 0            # 마지막으로 낸 방향 번호
        self.hold = 0           # 방향 유지 틱
        self.side = 1.0
        self.nf = {}            # 적 id -> 마지막 next_fire
        self.flip_t = -9.0
        self.ready = {}         # 'q'/'e' -> 준비된 시각
        self.press = {}         # 원래 누른 시각
        self.est = {}           # (캐릭, 칸) -> 내 스킬 실측 피해
        self.ssp = {}           # (캐릭, 칸) -> 탄속
        self.track = []         # [끝나는 시각, 표적, 시작 체력, 키]
        self.last_cast = -9.0
        self.spd = 0.0
        self.seen = {}          # 탄 id -> 처음 본 시각
        self.pos = []           # 막힘 감지
        self.danger = 0.0       # 화면 표시용: 가만히 있으면 맞을 피해
        self.hits = []          # 화면 표시용: 맞을 탄 선
        self.kill = None        # 킬각 표적
        self.changed = 0
        self.ticks = 0
        self.path_dir = 0
        self.path_until = -9.0


_CTX = {}


def ctx(w):
    c = _CTX.get("c")
    if c is None or _CTX.get("w") is not w:
        c = _CTX["c"] = Ctx()
        _CTX["w"] = w
    return c


def _dir_of(bits):
    x = (1 if bits & B_RIGHT else 0) - (1 if bits & B_LEFT else 0)
    y = (1 if bits & B_DOWN else 0) - (1 if bits & B_UP else 0)
    if not x and not y:
        return 0
    a = math.atan2(y, x)
    return 1 + int(round(a / (math.pi / 4))) % 8


def _spec(w, arch):
    m = sys.modules.get(type(w).__module__)
    sp = getattr(m, "_SU", {}).get(arch, {})
    return sp.get("i") or ["attack", "attack"], sp.get("r") or [None, None]


def _foes(w, me):
    return [e for e in w.players if e.alive and e.team != me.team and e.archetype not in ("heist_safe", "sandbag", "bruiser_turret")]


_ZONES = ("reze_bombs", "shockworld_fields", "oblivion_fields", "perfect_face_zones", "charger_bombs", "zeropang_traps", "reguard_traps", "toxic_mushrooms", "traps", "grenades")


def _hazards(w, me):
    out = []
    for h in getattr(w, "hazards", ()) or ():
        try:
            if h[3] != me.team and h[6] in (0, 2, 3, 4) and h[4] > 0.05:
                out.append((h[0].x, h[0].y, float(h[1]), float(h[2])))
        except Exception:
            pass
    for nm in _ZONES:
        for d in getattr(w, nm, ()) or ():
            try:
                g = d.get if isinstance(d, dict) else (lambda k, z=None, _d=d: getattr(_d, k, z))
                o = g("owner")
                tm = g("team", getattr(o, "team", None))
                if tm is None or tm == me.team:
                    continue
                p = g("pos")
                out.append((p.x, p.y, float(g("radius", 80.0) or 80.0), 160.0))
            except Exception:
                pass
    return out


# ---------------------------------------------------------------- 핵심
def process(bits, w, me, lead=0, flight=(), raw=None):
    """bits: 내 입력. lead: 몇 틱 뒤에 적용되는지. flight: 그 사이 이미 보낸 입력들. raw: 쿨과 상관없이 실제로 누르고 있는 비트"""
    if not (ON & set(CLIENT_MODS)) or me is None or not me.alive or w.state != "playing":
        return bits
    c = ctx(w)
    now = w.time
    c.ticks += 1
    raw = bits if raw is None else raw
    for k, b in (("q", B_Q), ("e", B_E), ("f", B_BLINK)):
        if raw & b:
            c.press[k] = now
    mod = sys.modules.get(type(w).__module__)
    TILE = getattr(mod, "TILE", 45)
    blocked = w.grid.blocked
    lt = lead * DT
    frozen = getattr(me, "frozen_until", 0.0) > now + lt
    v0 = me.vel
    vl = math.hypot(v0.x, v0.y)
    base = float(getattr(me, "speed", 220.0) or 220.0)
    if vl > 40.0:
        c.spd = vl if c.spd <= 0 else c.spd + (vl - c.spd) * 0.5
    sp = min(900.0, c.spd if c.spd > 40 else base)
    rr = float(getattr(me, "radius", 20) or 20)

    # ---- 내 입력이 먹는 순간의 내 위치 (이미 보낸 입력을 따라 이동)
    px, py = me.pos.x, me.pos.y
    traj = [(px, py, v0.x, v0.y)]
    for fb in flight:
        d = _DIRS[_dir_of(fb)]
        nx, ny = px + d[0] * sp * DT, py + d[1] * sp * DT
        if not blocked(int(nx // TILE), int(py // TILE)):
            px = nx
        if not blocked(int(px // TILE), int(ny // TILE)):
            py = ny
        traj.append((px, py, d[0] * sp, d[1] * sp))

    foes = _foes(w, me)
    foe = min(foes, key=lambda e: (e.pos.x - px) ** 2 + (e.pos.y - py) ** 2) if foes else None
    ud = _dir_of(bits)
    lvd = LV.get("GhostMove", 2)
    use_dodge = "GhostMove" in ON or "SafeBlink" in ON
    H = 0.52

    # ---- 위협 모으기: (상대 위치, 속도, 시작시각, 남은시간, 판정, 피해, 탄)
    thr = []
    imm = max(getattr(me, "shield_until", 0.0), getattr(me, "invulnerable_until", 0.0)) - now - lt
    if use_dodge or "AutoSkill" in ON or "BulletPath" in ON or "FakeStep" in ON:
        react = 0.0 if lead > 0 else (0.10, 0.05, 0.0)[lvd - 1]
        live = set()
        for b in w.bullets:
            o = getattr(b, "owner", None)
            if not b.alive or o is None or getattr(o, "team", me.team) == me.team:
                continue
            bv = b.vel
            s2 = bv.x * bv.x + bv.y * bv.y
            if s2 < 900.0:
                continue
            bx, by = b.pos.x + bv.x * lt, b.pos.y + bv.y * lt
            rx, ry = px - bx, py - by
            if rx * rx + ry * ry > 640000.0:
                continue
            s1 = math.sqrt(s2)
            life = H
            md = getattr(b, "max_dist", None)
            if md:
                try:
                    life = min(H, (float(md) - math.hypot(b.pos.x - b.origin.x, b.pos.y - b.origin.y)) / s1 - lt)
                except Exception:
                    pass
            if life <= 0.0:
                continue
            br = float(getattr(b, "radius", 8) or 8)
            if rx * bv.x + ry * bv.y < 0 and rx * rx + ry * ry > (rr + br + 30) ** 2:
                continue                                  # 이미 지나간 탄
            if react:
                live.add(id(b))
                t0 = c.seen.setdefault(id(b), now)
                if now - t0 < react:
                    continue
            thr.append((bx, by, bv.x, bv.y, 0.0, life, rr + br, float(getattr(b, "damage", 100.0) or 100.0), b))
        if react and len(c.seen) > 60:
            c.seen = {k: v for k, v in c.seen.items() if k in live}
        # 곧 쏠 탄 (온라인: 조준이 이미 보낸 입력으로 정해지는 탄) — 게임 자동조준과 같은 식으로 예측
        if lead > 0:
            for e in foes:
                tf = max(0.0, float(getattr(e, "next_fire", 0.0) or 0.0) - now)
                if tf >= lt or getattr(e, "frozen_until", 0.0) > now + tf:
                    continue
                rng = max(320.0, float(getattr(e, "range", 300) or 300))
                bs = max(120.0, float(getattr(e, "bullet_speed", 700) or 700))
                mx, my, mvx, mvy = traj[min(len(traj) - 1, int(round(tf / DT)))]
                ex, ey = e.pos.x + e.vel.x * tf, e.pos.y + e.vel.y * tf
                dd = math.hypot(mx - ex, my - ey)
                if dd > rng * 1.12 + 30 or dd < 30:
                    continue
                if not w.grid.los((ex, ey), (mx, my)):
                    continue
                T = dd / bs
                for _ in range(3):
                    T = max(0.0, math.hypot(mx + mvx * T - ex, my + mvy * T - ey) - rr) / bs
                T = min(T, 0.9)
                ax, ay = mx + mvx * T - ex, my + mvy * T - ey
                al = math.hypot(ax, ay)
                if al < 1:
                    continue
                ax, ay = ax / al * bs, ay / al * bs
                ago = lt - tf
                thr.append((ex + ax * ago, ey + ay * ago, ax, ay, 0.0, min(H, rng / bs - ago), rr + 9.0, float(getattr(e, "damage", 100) or 100), None))

    def wall_ok(bx, by, x, y):
        try:
            return w.grid.los((bx, by), (x, y))
        except Exception:
            return True

    def bullet_danger(vx, vy, ox=0.0, oy=0.0, collect=None):
        """이 속도로 계속 가면 앞으로 H초 동안 맞을 피해 (가까스로 스치는 건 일부만)"""
        tot = 0.0
        first = 9.0
        for bx, by, bvx, bvy, _t0, life, rad, dm, b in thr:
            x0, y0 = bx - px - ox, by - py - oy
            wx, wy = bvx - vx, bvy - vy
            q = wx * wx + wy * wy
            ts = 0.0 if q < 1e-6 else max(0.0, min(life, -(x0 * wx + y0 * wy) / q))
            dx, dy = x0 + wx * ts, y0 + wy * ts
            m2 = dx * dx + dy * dy
            if m2 >= (rad + 9.0) ** 2 or ts < imm:
                continue
            if not wall_ok(bx, by, px + ox + vx * ts, py + oy + vy * ts):
                continue                                  # 벽에 막힐 탄은 무시
            m = math.sqrt(m2)
            if m < rad:
                tot += dm * (1.0 + 0.25 * (1.0 - ts / H))
                first = min(first, ts)
                if collect is not None:
                    collect.append((b, bx, by, bvx, bvy, ts))
            else:
                tot += dm * 0.25 * (1.0 - (m - rad) / 9.0)
        return tot, first

    haz = _hazards(w, me) if "ZoneGuard" in ON else []

    def haz_cost(vx, vy):
        tot = 0.0
        for hx, hy, hr, dps in haz:
            for ts in (0.12, 0.3, 0.5):
                x, y = px + vx * ts - hx, py + vy * ts - hy
                if x * x + y * y < (hr + rr * 0.3) ** 2:
                    tot += dps * 0.17
        return tot

    mhp = max(1.0, float(me.max_hp))
    hp = max(1.0, float(me.hp))
    udx, udy = _DIRS[ud]
    c.hits = []
    du, tu = bullet_danger(udx * sp, udy * sp, collect=c.hits)
    c.danger = du

    out = ud
    mode = getattr(w, "mode", "")
    yb = getattr(w, "yb", None) if mode == "yujunball" else None
    ball = yb is not None and yb["own"] is me                    # 공을 든 동안 Q/E 는 슛 → 자동 스킬이 끼어들지 않음
    want_free = ud == 0
    if not frozen:
        # ---------------- 이동 후보 채점 ----------------
        bias = [0.0] * 9
        fdx = fdy = fl = 0.0
        if foe is not None:
            fdx, fdy = foe.pos.x + foe.vel.x * lt * 0.6 - px, foe.pos.y + foe.vel.y * lt * 0.6 - py
            fl = math.hypot(fdx, fdy) or 1.0
            fdx, fdy = fdx / fl, fdy / fl
        # 페이크 스텝: 적이 쏜 걸 확인한 순간 옆 방향을 바꿈 → 예측샷이 빗나감
        if "FakeStep" in ON and foe is not None:
            lf = LV.get("FakeStep", 2)
            for e in foes:
                nf = float(getattr(e, "next_fire", 0.0) or 0.0)
                p0 = c.nf.get(id(e))
                if p0 is not None and nf > p0 + 0.05 and now - c.flip_t > 0.16:
                    c.side = -c.side
                    c.flip_t = now
                c.nf[id(e)] = nf
            er = max(320.0, float(getattr(foe, "range", 300) or 300))
            lat = abs(udx * -fdy + udy * fdx)
            if fl < er * 1.2 and (ud == 0 or lat < 0.8):
                k = (0.28, 0.42, 0.55)[lf - 1] * (1.0 if ud else 0.8)
                for i in range(1, 9):
                    bias[i] += (_DIRS[i][0] * -fdy + _DIRS[i][1] * fdx) * c.side * k
        if "RangeKeep" in ON and foe is not None:
            mr, er = float(getattr(me, "range", 300) or 300), float(getattr(foe, "range", 300) or 300)
            want = min(mr - 25.0, max(er + 60.0, mr * 0.72)) if mr > er + 60 else (max(80.0, mr * 0.55) if mr < er - 70 else mr * 0.78)
            rad_u = udx * fdx + udy * fdy
            if ud == 0 or abs(rad_u) < 0.55:                # 내가 일부러 붙거나 빼는 중이면 안 건드림
                err = max(-1.0, min(1.0, (fl - want) / 120.0))
                if abs(err) > 0.25 and fl < mr * 2.2:
                    k = (0.22, 0.34, 0.5)[LV.get("RangeKeep", 2) - 1]
                    for i in range(1, 9):
                        bias[i] += (_DIRS[i][0] * fdx + _DIRS[i][1] * fdy) * err * k
        if "AutoPick" in ON:
            best, bv = None, 0.0
            for g in getattr(w, "gems", ()) or ():
                d = math.hypot(g.x - px, g.y - py)
                if d < 190 and 1.6 * (1 - d / 260) > bv:
                    bv, best = 1.6 * (1 - d / 260), g
            for it in getattr(w, "powerups", ()) or ():
                d = math.hypot(it[0].x - px, it[0].y - py)
                if d < 160 and 1.0 * (1 - d / 220) > bv:
                    bv, best = 1.0 * (1 - d / 220), it[0]
            if yb is not None and yb["own"] is None and yb["phase"] == "play":
                bq = yb["pos"] + yb["vel"] * 0.18
                d = math.hypot(bq.x - px, bq.y - py)
                if d < 300 and 2.0 * (1 - d / 420) > bv:
                    bv, best = 2.0 * (1 - d / 420), bq
            if best is not None:
                gx, gy = best.x - px, best.y - py
                gl = math.hypot(gx, gy) or 1.0
                if ud == 0 or (udx * gx + udy * gy) / gl > -0.2:
                    for i in range(1, 9):
                        bias[i] += (_DIRS[i][0] * gx + _DIRS[i][1] * gy) / gl * min(0.62, bv * 0.5)
        zone = None
        if mode == "hotzone" and not getattr(w, "boss_hunt", False):
            try:
                zc, zr = w.hotzone_center, float(w.hotzone_radius)
                if math.hypot(px - zc.x, py - zc.y) <= zr:
                    zone = (zc.x, zc.y, zr)
            except Exception:
                zone = None
        thr_min = max(18.0, mhp * (0.05, 0.03, 0.02)[lvd - 1])
        kill_now = foe is not None and foe.hp <= float(getattr(me, "damage", 100) or 100) * 1.05 and fl < float(getattr(me, "range", 300) or 300) \
            and float(getattr(me, "next_fire", 0.0) or 0.0) - now - lt < 0.25
        lethal = du >= hp * 0.9
        dodge = "GhostMove" in ON and du > thr_min and not (kill_now and not lethal)
        maxdev = (0.70, 0.0, -0.75)[lvd - 1] if not lethal else -1.1          # 내 방향과의 최소 코사인
        hz_u = haz_cost(udx * sp, udy * sp) if haz else 0.0
        need = dodge or any(abs(x) > 0.05 for x in bias) or hz_u > mhp * 0.02
        stuck = False
        if "SmartPath" in ON and ud:
            q1x, q1y = px + udx * (rr + 16), py + udy * (rr + 16)
            stuck = blocked(int(q1x // TILE), int(q1y // TILE))
        if stuck:
            if now >= c.path_until or c.path_dir == 0:
                c.path_dir = _around(w, px, py, ud, TILE)
                c.path_until = now + 0.18
            if c.path_dir:
                out = c.path_dir
        elif need:
            bs_, bi = -1e18, ud
            keep_s = None
            for i in range(9):
                dx, dy = _DIRS[i]
                if i:
                    x1, y1 = px + dx * (rr + 14), py + dy * (rr + 14)
                    if blocked(int(x1 // TILE), int(y1 // TILE)):
                        continue
                    if ud:
                        cs = dx * udx + dy * udy
                        if cs < maxdev - 1e-6:
                            continue
                    else:
                        cs = 0.0
                elif ud:
                    if maxdev > 0.5:
                        continue
                    cs = 0.0
                else:
                    cs = 0.35                                     # 안 움직이던 중이면 되도록 가만히
                s = cs * (1.0 if ud else 0.5) + bias[i]
                if dodge:
                    dg = bullet_danger(dx * sp, dy * sp)[0]
                    s -= dg / hp * (7.0, 11.0, 16.0)[lvd - 1]
                    if dg >= hp * 0.95:
                        s -= 3.0
                if haz:
                    hc = haz_cost(dx * sp, dy * sp)
                    s -= hc / hp * 6.0
                if zone is not None:
                    zd = math.hypot(px + dx * sp * 0.35 - zone[0], py + dy * sp * 0.35 - zone[1])
                    if zd > zone[2]:
                        s -= 0.9
                if i == c.out and c.hold > 0:
                    keep_s = s
                if s > bs_:
                    bs_, bi = s, i
            out = bi if keep_s is None or bs_ - keep_s > (0.35 if c.hold > 3 else 0.2) else c.out      # 방향이 파르르 떨리지 않게 잠깐은 유지
        if out == c.out:
            c.hold = max(0, c.hold - 1)
        else:
            c.hold = 7
        c.out = out
    nb = (bits & ~MOVE) | _BITS[out]
    if out != ud:
        c.changed += 1
    odx, ody = _DIRS[out]

    # ---------------- 점멸·슬라이딩 ----------------
    if "SafeBlink" in ON and not frozen and thr:
        nb = _safe_blink(nb, w, me, c, bullet_danger, blocked, TILE, px, py, sp, odx, ody, foe, now, lt, hp, mhp)
    # ---------------- 스킬 ----------------
    sil = max(getattr(me, "skill_silence_until", 0.0), getattr(me, "frozen_until", 0.0)) > now + lt
    _learn(c, w, me, now)
    if not sil and not ball:
        nb = _skills(nb, bits, raw, w, me, c, foes, px, py, now, lt, du, hp, mhp, mode)
    if "LagCancel" in ON:
        for k, b, sk in (("q", B_Q, getattr(me, "skill_q", None)), ("e", B_E, getattr(me, "skill_e", None))):
            if sk is not None and not sil and not ball and now - c.press.get(k, -9.0) < 0.4 and -0.05 <= sk.ready_at - now <= lt + DT:
                nb |= b
        if now - c.press.get("f", -9.0) < 0.3 and 0 < getattr(me, "blink_ready_at", 0.0) - now <= lt + DT:
            nb |= B_BLINK
    return nb


def _around(w, px, py, ud, TILE):
    """벽에 막혔을 때: 조금 옆으로 가면 원래 방향이 다시 열리는 가장 가까운 쪽"""
    bl = w.grid.blocked
    udx, udy = _DIRS[ud]
    best, bv = 0, 1e9
    for off in (1, -1, 2, -2, 3, -3):
        i = 1 + (ud - 1 + off) % 8
        dx, dy = _DIRS[i]
        for n in range(1, 11):
            x, y = px + dx * n * 24, py + dy * n * 24
            if bl(int(x // TILE), int(y // TILE)):
                break
            fx, fy = x + udx * 46, y + udy * 46
            if not bl(int(fx // TILE), int(fy // TILE)) and not bl(int((x + udx * 90) // TILE), int((y + udy * 90) // TILE)):
                v = n + abs(off) * 0.8
                if v < bv:
                    bv, best = v, i
                break
    return best


def _safe_blink(nb, w, me, c, bullet_danger, blocked, TILE, px, py, sp, odx, ody, foe, now, lt, hp, mhp):
    lv = LV.get("SafeBlink", 2)
    walk, first = bullet_danger(odx * sp, ody * sp)
    if walk < max(hp * (0.42, 0.30, 0.22)[lv - 1], mhp * 0.10) and walk < hp * 0.92:
        return nb                                                    # 걸어서 피했거나 맞아도 되는 피해
    if first > 0.17:
        return nb                                                    # 아직 이름: 맞기 직전에만
    can_b = now + lt >= getattr(me, "blink_ready_at", 0.0) and me.archetype not in AIM_BLINK
    can_s = me.archetype in SLIDERS and now + lt >= getattr(me, "slide_ready", 0.0)
    if not (can_b or can_s):
        return nb
    R = 180.0 if can_b else 210.0
    haz = _hazards(w, me)
    er = float(getattr(foe, "range", 300) or 300) if foe is not None else 0.0
    mr = float(getattr(me, "range", 300) or 300)
    best, bv, bd = 0, 1e18, 1e18
    for i in range(1, 9):
        dx, dy = _DIRS[i]
        L = 0.0
        for n in range(1, 9):
            x, y = px + dx * R * n / 8.0, py + dy * R * n / 8.0
            if blocked(int(x // TILE), int(y // TILE)):
                break
            L = R * n / 8.0
        if L < R * 0.55:
            continue
        ox, oy = dx * L, dy * L
        dg = bullet_danger(0.0, 0.0, ox, oy)[0]
        for hx, hy, hr, dps in haz:
            if (px + ox - hx) ** 2 + (py + oy - hy) ** 2 < hr * hr:
                dg += dps * 0.8
        v = dg
        if foe is not None:
            fd = math.hypot(foe.pos.x - px - ox, foe.pos.y - py - oy)
            v += abs(fd - mr * 0.75) * 0.06 * (mhp / 1500.0)
            if mr > er + 60 and fd < er:
                v += mhp * 0.05
        if v < bv:
            bv, best, bd = v, i, dg
    if best and bd < walk * 0.4:
        c.out, c.hold = best, 4
        return (nb & ~MOVE) | _BITS[best] | (B_BLINK if can_b else B_SLIDE)
    return nb


def _learn(c, w, me, now):
    keep = []
    for x in c.track:
        end, tg, h0, key, n0 = x
        if now >= end or not tg.alive:
            got = h0 - max(0.0, tg.hp if tg.alive else 0.0)
            if 10 < got < 6000:
                old = c.est.get(key)
                c.est[key] = got if old is None else old * 0.6 + got * 0.4
        else:
            keep.append(x)
            if key not in c.ssp:
                v = [math.hypot(b.vel.x, b.vel.y) for b in w.bullets if b.owner is me and b.alive]
                v = [q for q in v if q > 60 and abs(q - float(getattr(me, "bullet_speed", 0) or 0)) > 5]
                if v:
                    c.ssp[key] = sorted(v)[len(v) // 2]
    c.track = keep


_OFF = ("attack", "shot", "aoe", "cc", "stun", "pull")
_DEF = ("shield", "heal", "invis")
_SET = ("buff", "ult", "summon", "trap")
_MULT = {"attack": 2.0, "shot": 1.7, "aoe": 2.0, "cc": 0.9, "stun": 1.0, "pull": 1.1, "move": 1.0, "skull": 4.0}


def _skills(nb, bits, raw, w, me, c, foes, px, py, now, lt, du, hp, mhp, mode):
    auto, kc = "AutoSkill" in ON, "KillCalc" in ON
    c.kill = None
    if not foes or not (auto or kc):
        return nb
    kinds, rng = _spec(w, me.archetype)
    tg = getattr(me, "_bs_tg", None)
    if tg is None or not tg.alive or tg.team == me.team or tg.archetype == "heist_safe":
        tg = min(foes, key=lambda e: (e.pos.x - px) ** 2 + (e.pos.y - py) ** 2)
    ex, ey = tg.pos.x + tg.vel.x * lt * 0.7, tg.pos.y + tg.vel.y * lt * 0.7
    dx, dy = ex - px, ey - py
    d = math.hypot(dx, dy) or 1.0
    nx, ny = dx / d, dy / d
    mr = float(getattr(me, "range", 300) or 300)
    try:
        los = w.grid.los((px, py), (ex, ey))
    except Exception:
        los = True
    safe_t = max(getattr(tg, "shield_until", 0.0), getattr(tg, "invulnerable_until", 0.0))
    held = getattr(tg, "sacrifice_ruler_until", 0.0) > now + lt
    stun = getattr(tg, "frozen_until", 0.0) > now + lt + 0.05
    slow = getattr(tg, "slow_until", 0.0) > now + lt + 0.1
    lat = abs(tg.vel.x * -ny + tg.vel.y * nx)
    th, mh = tg.hp / max(1.0, tg.max_hp), hp / mhp
    lv = LV.get("AutoSkill", 2)
    basic = float(getattr(me, "damage", 100) or 100)
    cand = []
    skq, ske = getattr(me, "skill_q", None), getattr(me, "skill_e", None)
    for i, (k, b, sk) in enumerate((("q", B_Q, skq), ("e", B_E, ske))):
        if sk is None or (k == "e" and sk is skq):
            continue
        rdy = sk.ready_at - now
        if rdy > lt + DT * 0.5:
            c.ready.pop(k, None)
            continue
        since = c.ready.setdefault(k, now)
        kind = kinds[i] if i < len(kinds) else "attack"
        r = rng[i] if i < len(rng) else None
        shape, reach = (r[0], float(r[1])) if r else (None, mr)
        key = (me.archetype, k)
        est = c.est.get(key, basic * _MULT.get(kind, 1.2))
        ssp = c.ssp.get(key, 950.0)
        fly = d / ssp if shape == "l" else 0.12
        inv = safe_t > now + lt + fly
        inr = d <= reach * (0.94 if shape in ("l", None) else 0.97) + (tg.radius if shape in ("c", "t") else 0.0)
        see = los or shape in ("c", "t")
        killer = kind in _OFF or kind in ("move", "skull")
        if kc and killer and not inv and not held and inr and see and tg.hp <= est * 0.92:
            c.kill = tg
            cand.append((10.0, b, k, kind, key))
            continue
        if not auto:
            continue
        wait = now - since
        p = 0.0
        if kind in _OFF:
            if inr and see and not inv and not held:
                hitw = tg.radius + 24.0
                sure = stun or shape in ("c", "t") or lat * fly < hitw
                if sure:
                    p = 5.0 + (2.0 if stun else 0.6 if slow else 0.0) + (0.8 if kind in ("cc", "stun", "pull") and not stun else 0.0)
                    if lv == 1 and not (stun or slow or th < 0.6 or wait > 1.2):
                        p = 0.0
                elif wait > (2.2, 1.4, 0.9)[lv - 1] and d < reach * 0.7:
                    p = 3.0
                if kind in ("cc", "stun", "pull") and stun:
                    p = 0.0                                            # 이미 묶인 적에게 겹쳐 쓰지 않음
        elif kind == "heal":
            if mh < 0.42 or (mh < 0.72 and d < mr * 1.6):
                p = 8.0 if mh < 0.42 else 4.0
        elif kind in ("shield", "invis"):
            if du >= max(mhp * 0.11, hp * 0.28) or (mh < 0.35 and d < mr * 1.2):
                p = 9.0
        elif kind in _SET:
            if kind == "trap":
                if (d <= reach and see and not inv) or _on_goal(w, me, px, py) and d < 640:
                    p = 3.2
            elif d <= max(mr * 1.1, min(reach, 900.0) if shape else mr * 1.1) and not (mh < 0.18 and kind != "ult"):
                p = 3.0 if (d < mr * 1.05 or wait > 1.0) else 0.0
        elif kind in ("move", "blink"):
            gap = d - mr * 0.85
            if 0 < gap < max(reach, 160.0) * 0.95 and mh > 0.45 and mh >= th - 0.12 and see:
                p = 3.0 + (3.0 if th < 0.35 else 0.0)
            elif kind == "blink" and du > hp * 0.5:
                p = 6.5
            elif d < reach * 0.6 and wait > 2.0 and mh > 0.4:
                p = 2.4
        elif kind == "skull":
            p = 0.0
        if p > 0:
            cand.append((p, b, k, kind, key))
    if not cand or now - c.last_cast < (0.22, 0.12, 0.06)[lv - 1]:
        return nb
    p, b, k, kind, key = max(cand, key=lambda x: x[0])
    c.last_cast = now
    c.ready.pop(k, None)
    if kind in _OFF or kind in ("move", "skull"):
        c.track.append((now + lt + 1.0, tg, tg.hp, key, 0))
        del c.track[:-6]
    return nb | b


def _on_goal(w, me, px, py):
    try:
        m = getattr(w, "mode", "")
        if m in ("hotzone", "gemgrab"):
            z = w.hotzone_center
            return math.hypot(px - z.x, py - z.y) < 130
    except Exception:
        pass
    return False


# ---------------------------------------------------------------- 내 화면 표시 (월드 좌표)
_F = {}


def font(sz):
    f = _F.get(sz)
    if f is None:
        f = _F[sz] = pygame.font.SysFont("malgungothic", sz, True)
    return f


def _txt(sc, s, x, y, sz, col, ol=(0, 0, 0)):
    k = (s, sz, col)
    t = _F.get(k)
    if t is None:
        if len(_F) > 500:
            for q in [q for q in _F if isinstance(q, tuple)][:250]:
                _F.pop(q, None)
        a, o = font(sz).render(s, True, col), font(sz).render(s, True, ol)
        t = pygame.Surface((a.get_width() + 4, a.get_height() + 4), pygame.SRCALPHA)
        for ox, oy in ((0, 2), (4, 2), (2, 0), (2, 4)):
            t.blit(o, (ox, oy))
        t.blit(a, (2, 2))
        _F[k] = t
    sc.blit(t, (x - t.get_width() // 2, y - t.get_height() // 2))


def overlay(w, me):
    """World.draw_skill_fx 뒤에 호출. 상대 화면에는 안 보인다."""
    if me is None or not me.alive or not ON:
        return
    c = ctx(w)
    sc, now = w.screen, w.time
    yb = getattr(w, "yb", None)
    if "KillCalc" in ON and yb is not None and yb["own"] is me:     # 골각: 지금 차면 들어가는 방향이 초록, 막히면 빨강
        try:
            mod = sys.modules.get(type(w).__module__)
            g = mod._yb_goal(1 - me.team)
            fs = [e for e in w.players if e.alive and e.team != me.team and mod._yb_can(e)]
            for oy in (0, -62, 62, -112, 112):
                q = pygame.math.Vector2(g.x, g.y + oy)
                if (q - me.pos).length() > mod._yb_dist_stop(mod.YB_V0) * 0.95:
                    continue
                ok = mod._yb_clear(w, me.pos, q, 13) and mod._yb_blocked_by(w, me, q, fs) < 0.25
                pygame.draw.line(sc, (80, 255, 140) if ok else (255, 90, 80), (int(me.pos.x), int(me.pos.y)), (int(q.x), int(q.y)), 4 if ok else 1)
        except Exception:
            pass
    if "BulletPath" in ON:
        for b, bx, by, vx, vy, ts in c.hits[:10]:
            p0 = (int(b.pos.x), int(b.pos.y)) if b is not None else (int(bx), int(by))
            pygame.draw.line(sc, (255, 60, 60), p0, (int(bx + vx * ts), int(by + vy * ts)), 2)
        if c.danger > me.max_hp * 0.05:
            pygame.draw.circle(sc, (255, 70, 70), (int(me.pos.x), int(me.pos.y)), int(me.radius) + 9, 2)
    for e in w.players:
        if not e.alive or e.team == me.team or e.archetype in ("heist_safe", "sandbag", "bruiser_turret"):
            continue
        x, y = int(e.pos.x), int(e.pos.y)
        sk = [("Q", getattr(e, "skill_q", None)), ("E", getattr(e, "skill_e", None))]
        rem = [max(0.0, s.ready_at - now) if s is not None else None for _n, s in sk]
        bl = max(0.0, float(getattr(e, "blink_ready_at", 0.0) or 0.0) - now)
        if "CoolScan" in ON:
            yy = y - int(e.radius) - 66
            for i, (nm, rm) in enumerate((("Q", rem[0]), ("E", rem[1]), ("F", bl))):
                if rm is None:
                    continue
                cx = x - 34 + i * 34
                rdy = rm <= 0.05
                pygame.draw.circle(sc, (12, 14, 26), (cx, yy), 15)
                pygame.draw.circle(sc, (255, 84, 84) if rdy else (96, 104, 130), (cx, yy), 15, 3)
                _txt(sc, nm if rdy else ("%.0f" % rm if rm >= 1 else "%.1f" % rm), cx, yy, 15 if rdy else 14, (255, 120, 120) if rdy else (200, 210, 235))
        if "Opening" in ON:
            q = [r for r in rem if r is not None]
            if q and min(q) > 0.8:
                k = 0.5 + 0.5 * math.sin(now * 9)
                pygame.draw.circle(sc, (70, 255, 140), (x, y), int(e.radius) + 12 + int(4 * k), 3)
        if "KillCalc" in ON and c.kill is e:
            _txt(sc, "킬각", x, y + int(e.radius) + 46, 24, (255, 70, 70))
            for a in range(4):
                an = now * 3 + a * math.pi / 2
                r0 = e.radius + 16
                pygame.draw.line(sc, (255, 60, 60), (x + math.cos(an) * r0, y + math.sin(an) * r0), (x + math.cos(an) * (r0 + 12), y + math.sin(an) * (r0 + 12)), 4)


# ---------------------------------------------------------------- 메뉴 (2.5D 글래스)
PANEL = pygame.Rect(170, 64, 1640, 950)
_U = {"open": False, "cat": "dodge", "bg": None, "t0": 0.0, "sig": None, "surf": None, "anim": {}, "msg": None}


def is_open():
    return _U["open"]


def set_open(v):
    _U["open"] = bool(v)
    _U["bg"], _U["surf"], _U["t0"] = None, None, time.time()
    if not v:
        save()


def _rects():
    P = PANEL
    R = {"close": pygame.Rect(P.right - 96, P.y + 24, 66, 66), "list": pygame.Rect(P.right - 420, P.y + 30, 300, 56)}
    for i, (c, _n) in enumerate(CATS):
        R["cat:" + c] = pygame.Rect(P.x + 30, P.y + 128 + i * 104, 236, 88)
    n = 0
    for m in MODS:
        if m[1] != _U["cat"]:
            continue
        R["mod:" + m[0]] = pygame.Rect(P.x + 300 + (n % 2) * 658, P.y + 128 + (n // 2) * 172, 640, 154)
        n += 1
    if _U["cat"] == "tier":                                   # 티어 조작: 티어 12칸 + 점수 버튼
        import rating as rt
        for i in range(len(rt.TIERS)):
            R["tier:%d" % i] = pygame.Rect(P.x + 300 + (i % 4) * 329, P.y + 128 + (i // 4) * 172, 312, 154)
        for i, (k, _n) in enumerate(TIER_BTNS):
            R["pt:" + k] = pygame.Rect(P.x + 300 + i * 263, P.bottom - 112, 246, 78)
        return R
    for i, (nm, _d) in enumerate(PRESETS):
        R["pre:%d" % i] = pygame.Rect(P.x + 300 + i * 329, P.bottom - 112, 312, 78)
    return R


TIER_BTNS = [("un", "배치 전"), ("-500", "-500점"), ("-100", "-100점"), ("+100", "+100점"), ("+500", "+500점")]


def set_rating(value=None, delta=0):
    """내 기기의 랭크 점수를 바꿈. value=None, delta=0 이면 배치고사 전으로."""
    import rating as rt
    d = rt.load()
    if value is None and not delta:
        d["rating"], d["games"] = rt.START, 0
    else:
        d["rating"] = max(100, int(value if value is not None else d["rating"] + delta))
        d["games"] = max(int(d["games"]), rt.PLACEMENT)        # 배치고사는 끝난 걸로
    d["protect"] = 0
    d.pop("pending", None)
    d["hist"] = (d["hist"] + [d["rating"]])[-30:]
    d["peak"] = max(d["peak"], d["rating"])
    d["best_ti"] = max(int(d.get("best_ti", 0)), rt.disp_ti(d))
    rt.save(d)
    return d


def _tier_tap(k):
    import rating as rt
    if k.startswith("tier:"):
        i = int(k[5:])
        lo, hi = rt.TIERS[i][1], rt.tier_hi(i)
        d = set_rating(int((lo + hi) / 2) if hi else lo + 150)
    elif k == "pt:un":
        d = set_rating()
    else:
        d = set_rating(delta=int(k[3:]))
    _U["msg"] = (_tier_now(d) + " 적용", time.time() + 1.6)
    _U["surf"] = None


def _tier_now(d=None):
    import rating as rt
    d = d or rt.load()
    if not rt.placed(d):
        return "배치고사 %d/%d" % (d["games"], rt.PLACEMENT)
    return "%s %d점" % (rt.tier_label(d["rating"]), d["rating"])


def lv_rect(rc, i):
    return pygame.Rect(rc.x + 26 + i * 62, rc.bottom - 50, 56, 34)


def tap(x, y):
    """메뉴가 열려 있으면 탭을 전부 먹는다. True = 처리함"""
    if not _U["open"]:
        return False
    if time.time() - _U["t0"] < 0.12:
        return True
    R = _rects()
    for k, rc in R.items():
        if not rc.inflate(8, 8).collidepoint(x, y):
            continue
        if k == "close":
            set_open(False)
        elif k == "list":
            SHOW_LIST[0] = not SHOW_LIST[0]
        elif k.startswith("cat:"):
            _U["cat"] = k[4:]
        elif k.startswith(("tier:", "pt:")):
            _tier_tap(k)
            return True
        elif k.startswith("pre:"):
            nm, d = PRESETS[int(k[4:])]
            ON.clear()
            ON.update(d)
            LV.update(d)
            _U["msg"] = (nm + " 적용", time.time() + 1.6)
        elif k.startswith("mod:"):
            n = k[4:]
            if n in LEVELED and n in ON:
                for i in range(3):
                    if lv_rect(rc, i).inflate(8, 14).collidepoint(x, y):
                        LV[n] = i + 1
                        save()
                        return True
            if n in ON:
                ON.discard(n)
            else:
                ON.add(n)
        save()
        return True
    if not PANEL.collidepoint(x, y):
        set_open(False)
    return True


_CATC = {"dodge": (72, 160, 255), "attack": (255, 108, 92), "move": (72, 214, 150), "info": (182, 122, 255), "sync": (255, 186, 70), "tier": (255, 96, 140)}


def _render():
    P = PANEL
    s = pygame.Surface((P.w + 80, P.h + 80), pygame.SRCALPHA)
    ox, oy = 40 - P.x, 40 - P.y
    G.panel(s, P.move(ox, oy), (26, 34, 66), 208, 34, 12)
    t = font(46).render("YUJUN CLIENT", True, (255, 255, 255))
    s.blit(t, (P.x + 34 + ox, P.y + 26 + oy))
    n = len(ON)
    t2 = font(26).render("켜진 기능 %d개" % n if n else "꺼짐", True, (120, 255, 180) if n else (160, 172, 205))
    s.blit(t2, (P.x + 54 + t.get_width() + ox, P.y + 44 + oy))
    R = _rects()
    for k, rc in R.items():
        r = rc.move(ox, oy)
        if k == "close":
            G.button(s, r, (150, 52, 66), r=18, lip=7)
            c = r.center
            for a in (-1, 1):
                pygame.draw.line(s, (255, 255, 255), (c[0] - 13, c[1] - 13 * a), (c[0] + 13, c[1] + 13 * a), 6)
        elif k == "list":
            G.button(s, r, (52, 62, 104), r=18, lip=6)
            q = font(24).render("화면 목록 " + ("켜짐" if SHOW_LIST[0] else "꺼짐"), True, (230, 236, 255))
            s.blit(q, (r.centerx - q.get_width() // 2, r.centery - q.get_height() // 2))
        elif k.startswith("cat:"):
            c = k[4:]
            sel = c == _U["cat"]
            col = _CATC[c]
            G.button(s, r, col if sel else (44, 54, 92), pressed=0.8 if sel else 0.0, r=22, lip=9)
            nm = dict(CATS)[c]
            cnt = sum(1 for m in MODS if m[1] == c and m[0] in ON)
            q = font(36).render(nm, True, (255, 255, 255) if sel else (200, 210, 238))
            s.blit(q, (r.x + 26, r.centery - q.get_height() // 2 + (6 if sel else 0)))
            if cnt:
                pygame.draw.circle(s, (20, 26, 48), (r.right - 38, r.centery + (6 if sel else 0)), 21)
                q = font(24).render(str(cnt), True, (120, 255, 180))
                s.blit(q, (r.right - 38 - q.get_width() // 2, r.centery + (6 if sel else 0) - q.get_height() // 2))
        elif k.startswith("mod:"):
            nid = k[4:]
            m = next(m for m in MODS if m[0] == nid)
            on = nid in ON
            col = _CATC[m[1]]
            G.panel(s, r, tuple(int(x * 0.42) + 12 for x in col) if on else (38, 46, 78), 214 if on else 178, 24, 9, glow=col if on else None, sh=False)
            q = font(35).render(m[2], True, (255, 255, 255) if on else (206, 214, 238))
            s.blit(q, (r.x + 26, r.y + 14))
            q = font(22).render(m[3], True, (214, 224, 250) if on else (146, 158, 194))
            s.blit(q, (r.x + 26, r.y + 62))
            G.toggle(s, r.right - 118, r.y + 18, on, col=col)
            if nid in LEVELED:
                for i, lb in enumerate(("약", "중", "강")):
                    lr = lv_rect(r, i)
                    a = on and LV[nid] == i + 1
                    pygame.draw.rect(s, (col if a else (24, 30, 56)) + (255,), lr, border_radius=12)
                    pygame.draw.rect(s, (255, 255, 255, 120 if a else 46), lr, 2, border_radius=12)
                    q = font(21).render(lb, True, (255, 255, 255) if a else (138, 150, 186))
                    s.blit(q, (lr.centerx - q.get_width() // 2, lr.centery - q.get_height() // 2))
        elif k.startswith("tier:"):
            import rating as rt
            import tierart
            i = int(k[5:])
            me = rt.load()
            on = rt.placed(me) and rt.tier_of(me["rating"]) == i
            col = tierart.TIER_COLS[i]
            G.panel(s, r, tuple(int(x * 0.34) + 10 for x in col) if on else (38, 46, 78), 224 if on else 188, 24, 9, glow=col if on else None, sh=False)
            em = tierart.emblem_base(i, 29)
            s.blit(em, em.get_rect(center=(r.x + 70, r.centery)))
            q = font(30).render(rt.TIERS[i][0], True, (255, 255, 255))
            s.blit(q, (r.x + 134, r.centery - q.get_height() + 2))
            q = font(21).render("%d점~" % rt.TIERS[i][1], True, (170, 182, 220))
            s.blit(q, (r.x + 134, r.centery + 10))
        elif k.startswith("pt:"):
            G.button(s, r, (120, 60, 80) if k == "pt:un" else (58, 78, 158), r=22, lip=9)
            q = font(31).render(dict(TIER_BTNS)[k[3:]], True, (255, 255, 255))
            s.blit(q, (r.centerx - q.get_width() // 2, r.centery - q.get_height() // 2))
        elif k.startswith("pre:"):
            nm, d = PRESETS[int(k[4:])]
            same = bool(d) and set(d) == ON and all(LV[x] == d[x] for x in d if x in LEVELED)
            G.button(s, r, (40, 170, 120) if same else (120, 60, 80) if not d else (58, 78, 158), pressed=0.7 if same else 0.0, r=22, lip=9)
            q = font(31).render(nm, True, (255, 255, 255))
            s.blit(q, (r.centerx - q.get_width() // 2, r.centery - q.get_height() // 2 + (5 if same else 0)))
    if _U["cat"] == "tier":
        q = font(30).render("지금: " + _tier_now(), True, (255, 225, 120))
        s.blit(q, (P.x + 300 + ox, P.y + 128 + 3 * 172 + 14 + oy))
    return s


def draw(surf):
    """화면 맨 위: 켜진 기능 목록 + 메뉴"""
    now = time.time()
    if _U["open"]:
        if _U["bg"] is None:
            _U["bg"] = G.blurred(surf, PANEL.inflate(0, 0), 12, 0.6) or False
        a = min(1.0, (now - _U["t0"]) / 0.16)
        sig = (tuple(sorted(ON)), tuple(sorted(LV.items())), _U["cat"], SHOW_LIST[0])
        if sig != _U["sig"] or _U["surf"] is None:
            _U["sig"], _U["surf"] = sig, _render()
        if _U["bg"]:
            bg = _U["bg"]
            if not _U.get("masked") is bg:
                bg = bg.convert_alpha()
                bg.blit(G.rounded_mask(PANEL.w, PANEL.h, 34), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                _U["bg"] = _U["masked"] = bg
            surf.blit(bg, PANEL.topleft)
        dy = int((1 - a) ** 2 * 60)
        surf.blit(_U["surf"], (PANEL.x - 40, PANEL.y - 40 + dy))
        if _U["msg"] and now < _U["msg"][1]:
            q = font(30).render(_U["msg"][0], True, (130, 255, 190))
            surf.blit(q, (PANEL.centerx - q.get_width() // 2 - 120, PANEL.y + 40))
        return
    if SHOW_LIST[0] and ON:
        L = [m for m in MODS if m[0] in ON]
        k = tuple(m[0] for m in L)
        s = _U.get("ls")
        if s is None or _U.get("lk") != k:
            f = font(20)
            tx = [(f.render(m[2], True, (240, 244, 255)), _CATC[m[1]]) for m in L]
            tx.sort(key=lambda q: -q[0].get_width())
            W = tx[0][0].get_width() + 26
            s = pygame.Surface((W, len(tx) * 27), pygame.SRCALPHA)
            for i, (q, col) in enumerate(tx):
                w1 = q.get_width() + 18
                pygame.draw.rect(s, (10, 14, 30, 130), (W - w1 - 4, i * 27, w1, 26))
                pygame.draw.rect(s, col + (255,), (W - 4, i * 27, 4, 26))
                s.blit(q, (W - w1 + 4, i * 27 + 1))
            _U["ls"], _U["lk"] = s, k
        surf.blit(s, (surf.get_width() - s.get_width(), 210))
