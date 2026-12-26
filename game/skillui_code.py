# ======================= 스킬 아이콘 · 범위 · 사용 불가 표시 =======================
for _a, _d in _SU.items():
    if _d.get('i'):
        _BS_ICON_CACHE[_a] = {"q": _d['i'][0], "e": _d['i'][1], "f": "blink" if _a in ("rewinder", "aizen") else "move", "s": "move"}

_SU_LAY = {}


def _su_target(w, me):
    tg = getattr(me, '_bs_tg', None)
    if tg is not None and getattr(tg, 'alive', False) and tg.team != me.team:
        return tg
    best, bd = None, 1e18
    for e in w.players:
        if e.alive and e.team != me.team:
            d = (e.pos - me.pos).length_squared()
            if d < bd:
                bd, best = d, e
    return best


def _su_state(w, me):
    """{'q': (범위종류, 거리, 대상이 거리 안인가, 못 쓰는 이유 또는 None, 쿨 남음)}"""
    t = w.time
    spec = (_SU.get(me.archetype) or {}).get('r') or [None, None]
    tg = _su_target(w, me)
    dist = (tg.pos - me.pos).length() if tg is not None else 1e9
    why = None
    if t < getattr(me, 'frozen_until', 0.0):
        why = '기절!'
    elif t < getattr(me, 'skill_silence_until', 0.0):
        why = '침묵!'
    out = {}
    for i, k in enumerate(('q', 'e')):
        sk = getattr(me, 'skill_' + k, None) or (getattr(me, 'skill', None) if k == 'q' else None)
        if sk is None:
            continue
        r = spec[i]
        inr = True
        if r and r[0] in ('t', 'c', 'l'):
            inr = dist <= r[1] + (tg.radius if tg is not None else 0)
        out[k] = (r[0] if r else None, r[1] if r else 0, inr, why, max(0.0, sk.ready_at - t))
    return out, tg


# 원래 가장 가까운(약한) 적을 알아서 노리는 스킬 → 끌어서 조준하면 그쪽 적을 노림 (사거리)
_AIM_PICK = {('gundevil', 1): 600.0, ('toji', 1): 900.0, ('sheep_eat_human', 1): 900.0}
_PICK_COS = math.cos(math.radians(40))


def _in_cone(world, h, d):
    out = []
    for e in world.players:
        if e.alive and e.team != h.team:
            v = e.pos - h.pos
            if v.length_squared() > 0 and v.normalize().dot(d) >= _PICK_COS:
                out.append(e)
    return out


def _sk_shape(arch, i):
    """(모양, 사거리, 굵기, 각도들). 손으로 적은 표(_SU)의 거리 + 실제로 재 본 투사체 모양(_SK_RANGE)"""
    if (arch, i) in _AIM_PICK:
        return ('pick', _AIM_PICK[(arch, i)], 0, (0,))
    if arch == 'hitman' and i == 1:
        return ('dash', 165.0, 0, (90,))             # 조준의 옆으로 구르는 스킬
    if arch == 'warigari' and i == 0:
        return ('dash', 200.0, 0, (-90, 0, 90))      # 앞·왼쪽·오른쪽 중 무작위 순간이동
    if (arch, i) in (('toxic', 0), ('chaos_rand', 1)):
        return ('random', 0.0, 0, (0,))
    m = (_SK_RANGE.get(arch) or (None, None))[i]
    s = ((_SU.get(arch) or {}).get('r') or [None, None])[i]
    if s:
        k, R = s[0], float(s[1])
        if k == 'c':
            if m and m[0] == 'shot' and len(m[3]) < 9:      # 실제로는 앞으로 쏘는 스킬 → 탄 길대로
                return ('line', float(m[1]), m[2], m[3])
            if m and m[0] == 'point':
                return ('point', float(m[1]), m[2], (0,))
            return ('circle', R, 0, (0,))
        if k == 'm':
            return ('dash', R, 0, (0,))
        if k == 't':
            return ('target', R, 0, (0,))
        if m and m[0] == 'point':
            return ('point', R, m[2], (0,))
        if m and m[0] == 'shot':
            return ('line', R, m[2], m[3])
        if m and m[0] == 'dash':
            return ('dash', R, 0, (0,))
        return ('line', R, 22, (0,))
    if m:
        if m[0] == 'shot':
            return ('line', float(m[1]), m[2], m[3])
        if m[0] == 'point':
            return ('point', float(m[1]), m[2], (0,))
        if m[0] in ('dash', 'line'):
            return (m[0], float(m[1]), m[2] or 22, (0,))
        if m[0] == 'self':
            return ('circle', float(m[1]), 0, (0,))
    return ('buff', 0.0, 0, (0,))


def _sk_reach(me):
    return tuple(max(60.0, _sk_shape(me.archetype, i)[1]) for i in (0, 1))


def _cast_values(world, h):
    ci = getattr(world, "_cast_in", None)
    if getattr(world, "_online", False) and ci is not None:
        return ci.get(getattr(h, "control", None), (0, 0))
    if getattr(h, "control", None) == "wasd" and TOUCHUI is not None:
        return TOUCHUI.cast_values((h.pos.x, h.pos.y), _sk_reach(h))
    return (0, 0)


def _real_key(k):
    real = getattr(TOUCHUI, "_orig_get_pressed", None) if TOUCHUI is not None else None
    try:
        return bool(real is not None and k is not None and real()[k])
    except Exception:
        return False


def _manual_cast(world, h, auto_dir):
    """버튼을 놓았을 때 한 번 발동. 코드 1 = 자동 조준, 그 밖에는 끌어 놓은 방향·거리"""
    vals = _cast_values(world, h)
    if vals[1] == 0xFFFF:                             # 슛 신호: 지금 공을 들고 있을 때만
        if getattr(world, "yb", None) is not None and world.yb["own"] is h:
            _yb_human_shot(world, h, vals[0] & 255)
        return
    for i, v in enumerate(vals):
        if not v:
            continue
        code, dist = v & 255, v >> 8
        d = auto_dir
        if code >= 2:
            kind, R, _w, _a = _sk_shape(h.archetype, i)
            x, y = TOUCHUI.code_dir(code)
            L = max(40.0, dist / 255.0 * R) if kind == 'point' else max(100.0, R)
            d = vec2(x, y) * L
        if d.length_squared() > 0:
            h._aim_d = d.normalize()
        cast = h.cast_skill_q if i == 0 else h.cast_skill_e
        everyone = world.players
        if code >= 2 and (h.archetype, i) in _AIM_PICK:
            x, y = TOUCHUI.code_dir(code)
            aimed = _in_cone(world, h, vec2(x, y))
            if aimed:                                # 겨눈 쪽에 적이 있으면 그 안에서만 고르게
                world.players = [p for p in everyone if p.team == h.team or p in aimed]
        try:
            cast(world.time, d)
        finally:
            if world.players is not everyone:
                world.players = everyone


def _clip(world, a, d, R):
    """a 에서 d 방향으로 벽에 닿기 전까지의 거리"""
    step, n = 14.0, 0.0
    while n + step <= R:
        n += step
        gx, gy = world.grid.world_to_grid(vec2(a.x + d.x * n, a.y + d.y * n))
        if world.grid.blocked(gx, gy):
            return n - step * 0.5
    return R


# 탄이 없는 근접 평타: (거리, 반각도). 반각 180 = 가까운 적을 알아서 때림
_ATK_MELEE = {'baldwin_iv': (180, 75), 'charger': (140, 75), 'saber': (220, 60), 'slasher': (220, 60),
              'death_deal': (460, 75), 'toji': (80, 180), 'yoin': (125, 180), 'leesin': (80, 180),
              'leesin_corrupted': (80, 180), 'naoya': (60, 180)}


def _atk_guide(w, me, d, foes, hit, lay, dirty, disc):
    """평타 조준선: 실제로 잰 탄 하나하나의 길 (분열은 노랑, 맞으면 갈라지는 탄은 점선)"""
    white, gold = (255, 255, 255), (255, 214, 70)
    arch = me.archetype
    paths, onhit, hd, over = _ATK_PATH.get(arch) or ((), (), 0, 0)
    reach = float(getattr(me, "range", 400) or 0)
    if arch == 'full_rage':                       # 스핀봇: 원래 조준과 상관없이 돌면서 쏨
        disc(me.pos.x, me.pos.y, reach, white, 30)
        return
    if arch in _ATK_MELEE or not paths:
        R, half = _ATK_MELEE.get(arch, (reach, 8))
        if half >= 180:
            disc(me.pos.x, me.pos.y, R, white, 35)
            return
        base = math.atan2(d.y, d.x)
        pts = [me.pos] + [me.pos + vec2(math.cos(base + math.radians(a)), math.sin(base + math.radians(a))) * R
                          for a in range(-half, half + 1, max(1, half // 6))]
        dirty.append(pygame.draw.polygon(lay, white + (45,), pts))
        dirty.append(pygame.draw.polygon(lay, white + (220,), pts, 3))
        for e in foes:
            v = e.pos - me.pos
            n = v.length()
            if 0 < n <= R + e.radius and v.dot(d) / n >= math.cos(math.radians(half)):
                hit.append(e)
        return

    def at(q):
        return vec2(me.pos.x + q[0] * d.x - q[1] * d.y, me.pos.y + q[0] * d.y + q[1] * d.x)

    def walk(pts, shift):
        """벽에 닿으면 거기서 끊은 점들"""
        out = [at(pts[0]) + shift]
        for q in pts[1:]:
            a, b = out[-1], at(q) + shift
            v = b - a
            L = v.length()
            if L < 1:
                continue
            if not over:
                c = _clip(w, a, v / L, L)
                if c < L - 7:
                    out.append(a + v / L * c)
                    return out
            out.append(b)
        return out

    def stroke(pts, r, c, dashed):
        for a, b in zip(pts, pts[1:]):
            v = b - a
            L = v.length()
            if L < 1:
                continue
            u = v / L
            side = vec2(-u.y, u.x) * r
            if not dashed:
                dirty.append(pygame.draw.polygon(lay, c + (38,), [a + side, b + side, b - side, a - side]))
                dirty.append(pygame.draw.line(lay, c + (215,), a, b, 3))
            else:
                for j in range(int(L // 26) + 1):
                    dirty.append(pygame.draw.line(lay, c + (225,), a + u * min(L, j * 26), a + u * min(L, j * 26 + 14), 4))
        dirty.append(pygame.draw.circle(lay, c + (235,), pts[-1], max(5, int(r)), 2))

    if arch == 'avantgarde' and (getattr(me, 'av_n', 0) + 1) % 4 == 0:      # 네 번째마다 '걸작!' 두 갈래 추가
        paths = list(paths) + [(((int(24 * math.cos(g)), int(24 * math.sin(g))), (int(reach * math.cos(g)), int(reach * math.sin(g)))), 10, 1)
                               for g in (-0.25, 0.25)]
    first = None                                  # 처음 맞는 적까지의 거리
    for pts, r, child in paths:
        line = walk(pts, vec2(0, 0))
        stroke(line, r, gold if child else white, False)
        for a, b in zip(line, line[1:]):
            v = b - a
            for e in foes:
                t = max(0.0, min(1.0, (e.pos - a).dot(v) / max(1.0, v.length_squared())))
                if (e.pos - a - v * t).length() <= e.radius + r:
                    hit.append(e)
                    if not child:
                        along = (e.pos - me.pos).dot(d)
                        first = along if first is None else min(first, along)
    if first is None and not over and _clip(w, me.pos, d, hd) < hd - 7:
        return                                    # 벽에 막혀 맞을 수 없으면 분열도 없음
    shift = d * (first - hd) if first is not None else vec2(0, 0)
    for pts, r in onhit:
        stroke(walk(pts, shift), r, gold, True)


def _su_guide(w):
    """조준하고 있을 때만: 사거리 · 투사체 길 · 범위 · 맞는 적"""
    if TOUCHUI is None:
        return
    me = w._find_me()
    if me is None or not me.alive or w.state != "playing":
        return
    cfg = (getattr(w, "key_config", None) or {}).get("p1", {})
    TOUCHUI.SKILL_KEYS = {"q": cfg.get("skill_q", pygame.K_q), "e": cfg.get("skill_e", pygame.K_e)}
    if getattr(TOUCHUI, "BALL", False):
        return                                    # 유준볼 슛 안내는 _yb_aim_guide 가 그림
    pos = (me.pos.x, me.pos.y)
    pv = TOUCHUI.skill_preview(pos, _sk_reach(me))
    atk = TOUCHUI.aim_preview(pos) if pv is None else 0
    if pv is None and not atk:
        return
    sc = w.screen
    W2, H2 = sc.get_size()
    lay = _SU_LAY.get((W2, H2))
    if lay is None:
        lay = _SU_LAY[(W2, H2)] = pygame.Surface((W2, H2), pygame.SRCALPHA)
    dirty = []
    st, tg = _su_state(w, me)
    foes = [e for e in w.players if e.alive and e.team != me.team
            and not (w.grid.world_to_grid(e.pos) in w.grid.bushes and (e.pos - me.pos).length() > 140 and e.reveal_until <= w.time)]
    hit = []
    title = None

    def band(d, R, half, c):
        L = _clip(w, me.pos, d, R)
        a, b = me.pos + d * (me.radius + 4), me.pos + d * max(me.radius + 6, L)
        q = vec2(-d.y, d.x) * half
        pts = [a + q, b + q, b - q, a - q]
        dirty.append(pygame.draw.polygon(lay, c + (55,), pts))
        dirty.append(pygame.draw.line(lay, c + (210,), a + q, b + q, 3))
        dirty.append(pygame.draw.line(lay, c + (210,), a - q, b - q, 3))
        dirty.append(pygame.draw.circle(lay, c + (230,), (int(b.x), int(b.y)), int(half), 3))
        for e in foes:
            v = e.pos - me.pos
            along, side = v.dot(d), abs(v.x * d.y - v.y * d.x)
            if 0 <= along <= L + e.radius and side <= half + e.radius:
                hit.append(e)

    def disc(cx, cy, rr, c, fill=45):
        rr = max(8, int(rr))
        dirty.append(pygame.draw.circle(lay, c + (fill,), (int(cx), int(cy)), rr))
        dirty.append(pygame.draw.circle(lay, c + (220,), (int(cx), int(cy)), rr, 4))
        for e in foes:
            if (e.pos - vec2(cx, cy)).length() <= rr + e.radius:
                hit.append(e)

    if atk:
        x, y = TOUCHUI.code_dir(atk)
        _atk_guide(w, me, vec2(x, y), foes, hit, lay, dirty, disc)
    else:
        slot, v = pv
        i = 0 if slot == "q" else 1
        kind, R, wid, angs = _sk_shape(me.archetype, i)
        c = (80, 170, 255) if slot == "q" else (255, 165, 70)
        cd = st.get(slot, (None, 0, True, None, 0.0))[4]
        code, dist = v & 255, v >> 8
        if v == 0:
            c = (255, 80, 80)
        if code >= 2:
            x, y = TOUCHUI.code_dir(code)
            d = vec2(x, y)
        else:
            d = (tg.pos - me.pos) if tg is not None else vec2(1, 0)
            dist = int(min(1.0, d.length() / max(1.0, R)) * 255)
            d = d.normalize() if d.length_squared() > 0 else vec2(1, 0)
        if kind == 'circle':
            disc(me.pos.x, me.pos.y, R, c)
        elif kind == 'point':
            dirty.append(pygame.draw.circle(lay, c + (110,), (int(me.pos.x), int(me.pos.y)), int(R), 2))
            L = max(40.0, dist / 255.0 * R)
            p = me.pos + d * L
            dirty.append(pygame.draw.line(lay, c + (170,), me.pos + d * (me.radius + 4), p, 3))
            disc(p.x, p.y, max(45, wid), c, 70)
        elif kind == 'line':
            base = math.atan2(d.y, d.x)
            for off in angs:
                a = base + math.radians(off)
                band(vec2(math.cos(a), math.sin(a)), R, max(9.0, float(wid)), c)
        elif kind == 'dash':
            base = math.atan2(d.y, d.x)
            for off in angs:
                a = base + math.radians(off)
                dd = vec2(math.cos(a), math.sin(a))
                L = _clip(w, me.pos, dd, R)
                n = max(1, int(L // 34))
                for j in range(n):
                    dirty.append(pygame.draw.line(lay, c + (230,), me.pos + dd * (L * j / n), me.pos + dd * (L * (j + 0.6) / n), 6))
                p = me.pos + dd * L
                disc(p.x, p.y, me.radius + 4, c, 80)
        elif kind == 'pick':
            base = math.atan2(d.y, d.x)
            pts = [me.pos] + [me.pos + vec2(math.cos(base + math.radians(a)), math.sin(base + math.radians(a))) * R
                              for a in range(-40, 41, 8)]
            dirty.append(pygame.draw.polygon(lay, c + (35,), pts))
            dirty.append(pygame.draw.polygon(lay, c + (200,), pts, 3))
            aimed = _in_cone(w, me, d)
            aimed = [e for e in aimed if e in foes]
            if aimed:
                key = (lambda e: (e.hp, (e.pos - me.pos).length())) if me.archetype == 'toji' else (lambda e: (e.pos - me.pos).length())
                hit.append(min(aimed, key=key))
        elif kind == 'target':
            rr = int(R)
            for j in range(28):
                a0 = j * 6.2832 / 28
                pygame.draw.arc(lay, c + (220,), (pos[0] - rr, pos[1] - rr, rr * 2, rr * 2), a0, a0 + 0.13, 5)
            dirty.append(pygame.Rect(int(pos[0]) - rr - 6, int(pos[1]) - rr - 6, rr * 2 + 12, rr * 2 + 12))
            if tg is not None and (tg.pos - me.pos).length() <= R + tg.radius:
                hit.append(tg)
        else:
            disc(me.pos.x, me.pos.y, me.radius + 18, c, 60)
        names = BRAWLER_SKILL_NAMES.get(me.archetype, {})
        ko = {'circle': "내 주변", 'point': "지정 위치", 'line': "투사체", 'dash': "이동", 'target': "대상 지정", 'buff': "자신 강화", 'pick': "겨눈 쪽 적 노리기", 'random': "무작위 (조준 안 됨)"}
        sk = getattr(me, "skill_" + slot, None) or me.skill
        bits = ["%s  %s" % (slot.upper(), names.get(slot.upper(), "")), ko.get(kind, "")]
        if R and kind not in ('buff', 'random'):
            bits.append("사거리 %d" % int(R))
        bits.append("쿨타임 %g초" % round(float(sk.cooldown), 1))
        if v == 0:
            bits.append("놓으면 취소")
        elif cd > 0:
            bits.append("%.1f초 남음" % cd)
        title = "  ·  ".join(b for b in bits if b)

    for e in hit:                                   # 지금 놓으면 닿는 적
        ex, ey, er = int(e.pos.x), int(e.pos.y), int(e.radius) + 12
        dirty.append(pygame.draw.circle(lay, (255, 60, 60, 245), (ex, ey), er, 5))
    if dirty:
        area = dirty[0].unionall(dirty[1:]).inflate(30, 30).clip(lay.get_rect())
        sc.blit(lay, area.topleft, area)
        lay.fill((0, 0, 0, 0), area)
    if title:
        t = _ui_font_big(30).render(title, True, (255, 255, 255))
        r = pygame.Rect(0, 0, t.get_width() + 44, t.get_height() + 16)
        v_ = getattr(w, "_cam_view_rect", None)
        r.midbottom = (int(me.pos.x), int(me.pos.y - me.radius - 70))
        r.clamp_ip(sc.get_rect())
        pygame.draw.rect(sc, (24, 20, 48), r, border_radius=18)
        pygame.draw.rect(sc, (150, 130, 255), r, 2, border_radius=18)
        sc.blit(t, (r.x + 22, r.y + 8))


_su_pl_prev = World.draw_players


def _su_draw_players(self):
    r = _su_pl_prev(self)
    try:
        _su_guide(self)               # 캐릭터·효과 위에 그려야 조준이 잘 보임
    except Exception:
        pass
    return r


World.draw_players = _su_draw_players
if NETPLAY is not None:
    NETPLAY._G['reach'] = _sk_reach

_su_sync_prev = World._touch_sync


def _su_touch_sync(self):
    _su_sync_prev(self)
    try:
        me = self._find_me()
        hint = {}
        if me is not None and TOUCHUI.CD is not None:
            st, _tg = _su_state(self, me)
            for k, (kind, R, inr, why, cd) in st.items():
                if why:
                    hint[k] = why
                elif cd <= 0 and not inr and kind == 't':
                    hint[k] = '대상 없음'
        TOUCHUI.HINT = hint
    except Exception:
        pass


World._touch_sync = _su_touch_sync
