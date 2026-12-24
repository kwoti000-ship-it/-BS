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


def _su_guide(w):
    me = w._find_me()
    if me is None or not me.alive or w.state != "playing":
        return
    st, tg = _su_state(w, me)
    sc = w.screen
    mx, my = int(me.pos.x), int(me.pos.y)
    held = set(getattr(TOUCHUI, '_btn_fingers', {}).values()) if TOUCHUI is not None else set()
    try:
        keys = pygame.key.get_pressed()
        cfg = w.key_config.get("p1", {})
        for k in ('q', 'e'):
            if keys[cfg.get("skill_" + k, getattr(pygame, "K_" + k))]:
                held.add(k)
    except Exception:
        pass
    W2, H2 = sc.get_size()
    lay = _SU_LAY.get((W2, H2))
    if lay is None:
        lay = _SU_LAY[(W2, H2)] = pygame.Surface((W2, H2), pygame.SRCALPHA)
    dirty = []
    d = (tg.pos - me.pos) if tg is not None else vec2(1, 0)
    d = d.normalize() if d.length_squared() > 0 else vec2(1, 0)
    for k, col in (('q', (80, 170, 255)), ('e', (255, 160, 70))):
        if k not in st:
            continue
        kind, R, inr, why, cd = st[k]
        if kind is None:
            continue
        hold = k in held
        ready = cd <= 0 and why is None
        if not ready and not hold:
            continue                      # 쿨타임 중에는 눌렀을 때만 보여줌
        c = col if (ready and inr) else (255, 60, 60) if (hold or kind == 't') else col
        al = 230 if hold else (110 if inr else 70)
        wd = 7 if hold else 3
        if kind in ('c', 't'):
            rr = int(R)
            box = pygame.Rect(mx - rr - 8, my - rr - 8, rr * 2 + 16, rr * 2 + 16)
            if hold:
                dirty.append(pygame.draw.circle(lay, c + (38,), (mx, my), rr))
            if kind == 't':               # 대상이 필요한 스킬: 점선 원
                for j in range(28):
                    a0 = j * 6.2832 / 28
                    pygame.draw.arc(lay, c + (al,), (mx - rr, my - rr, rr * 2, rr * 2), a0, a0 + 0.13, wd + 1)
                if tg is not None and inr and ready:
                    tx, ty, tr = int(tg.pos.x), int(tg.pos.y), int(tg.radius) + 14
                    pygame.draw.circle(lay, c + (240,), (tx, ty), tr, 5)
                    for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        pygame.draw.line(lay, c + (240,), (tx + ex * (tr - 10), ty + ey * (tr - 10)), (tx + ex * (tr + 14), ty + ey * (tr + 14)), 5)
                    dirty.append(pygame.Rect(tx - tr - 20, ty - tr - 20, tr * 2 + 40, tr * 2 + 40))
            else:
                pygame.draw.circle(lay, c + (al,), (mx, my), rr, wd)
            dirty.append(box)
        else:                             # 직선(사거리) / 이동 거리
            off = 16 if k == 'q' else -16
            p = vec2(-d.y, d.x) * off
            a = me.pos + p + d * (me.radius + 8)
            b = me.pos + p + d * R
            if kind == 'l' and hold:
                q = vec2(-d.y, d.x) * 34
                pts = [me.pos + q, me.pos - q, me.pos + d * R - q, me.pos + d * R + q]
                dirty.append(pygame.draw.polygon(lay, c + (45,), pts))
            n = max(1, int((b - a).length() // 36))
            for j in range(n):
                s0 = a + (b - a) * (j / n)
                s1 = a + (b - a) * ((j + 0.62) / n)
                dirty.append(pygame.draw.line(lay, c + (al,), s0, s1, wd + 1))
            head = [b + d * 20, b - d * 8 + vec2(-d.y, d.x) * 16, b - d * 8 - vec2(-d.y, d.x) * 16]
            dirty.append(pygame.draw.polygon(lay, c + (al,), head))
        if hold and (why or cd > 0 or not inr):
            msg = why or ('쿨타임 %.1f' % cd if cd > 0 else ('대상 없음 - 더 가까이!' if kind == 't' else '거리 밖!'))
            tx_ = _ui_font_big(38).render(msg, True, (255, 90, 90))
            ol = _ui_font_big(38).render(msg, True, (0, 0, 0))
            px, py = mx - tx_.get_width() // 2, my - int(me.radius) - 120 - (0 if k == 'q' else 40)
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                sc.blit(ol, (px + dx, py + dy))
            sc.blit(tx_, (px, py))
    if dirty:
        area = dirty[0].unionall(dirty[1:]).inflate(30, 30).clip(lay.get_rect())
        sc.blit(lay, area.topleft, area)
        lay.fill((0, 0, 0, 0), area)


_su_fx_prev = World.draw_skill_fx


def _su_draw_skill_fx(self):
    try:
        _su_guide(self)
    except Exception:
        pass
    return _su_fx_prev(self)


World.draw_skill_fx = _su_draw_skill_fx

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
                elif cd <= 0 and not inr:
                    hint[k] = '대상 없음' if kind == 't' else '거리 밖'
        TOUCHUI.HINT = hint
    except Exception:
        pass


World._touch_sync = _su_touch_sync
