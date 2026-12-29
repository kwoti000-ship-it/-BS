# ======================= V123: 발자국 효과 · 친구 화면에도 보이는 꾸미기 =======================
# 그리기 전용 (경기 결과와 무관). 상대 팀 사람의 발자국은 숨은 위치가 드러나므로 그리지 않음
_TR = {
    # id: (이름, 값, 색). 온라인으로는 순서 번호만 보냄 → 뒤에만 더할 것
    "none": ("기본", 0, (120, 130, 160)),
    "dust": ("별가루", 120, (255, 224, 120)),
    "heart": ("하트", 120, (255, 120, 170)),
    "bubble": ("물방울", 160, (130, 215, 255)),
    "flame": ("불씨", 160, (255, 140, 60)),
    "snow": ("눈송이", 220, (200, 236, 255)),
    "petal": ("꽃잎", 220, (255, 176, 214)),
    "note": ("음표", 300, (190, 160, 255)),
    "rainbow": ("무지개", 400, (255, 120, 120)),
}
_TR_ID, _KE_ID = list(_TR), list(_KE)
_TR_S = {}                                                                     # 선수별 지나온 자리: {id(선수): [마지막 자리, [(x, y, 시각, 번호)]]}
_TR_RB = ((255, 90, 90), (255, 170, 60), (255, 236, 90), (110, 226, 120), (90, 170, 255), (190, 120, 255))


def _tr_shape(sc, k, x, y, u, i):
    """발자국 하나. u = 나이 0~1"""
    f = 1.0 - u
    c = _TR[k][2]
    a = i * 2.4
    if k == "dust":
        s = 3 + 9 * f
        pts = [(x + math.cos(a + q * math.pi / 4) * (s if q % 2 == 0 else s * 0.38), y - 10 * u + math.sin(a + q * math.pi / 4) * (s if q % 2 == 0 else s * 0.38)) for q in range(8)]
        pygame.draw.polygon(sc, c if i % 2 else (255, 250, 214), pts)
    elif k == "heart":
        s = 4 + 7 * f
        y -= 26 * u
        for sg in (-1, 1):
            pygame.draw.circle(sc, c, (x + sg * s * 0.45, y), s * 0.55)
        pygame.draw.polygon(sc, c, [(x - s * 0.95, y + s * 0.2), (x + s * 0.95, y + s * 0.2), (x, y + s * 1.2)])
    elif k == "bubble":
        s = 4 + (i * 7 % 5) + 5 * u
        y -= 34 * u
        pygame.draw.circle(sc, c, (x + math.sin(a + u * 6) * 5, y), s, 2)
        pygame.draw.circle(sc, (255, 255, 255), (x + math.sin(a + u * 6) * 5 - s * 0.35, y - s * 0.35), 2)
    elif k == "flame":
        s = 13 * f + 1
        y -= 20 * u
        pygame.draw.polygon(sc, (255, int(90 + 90 * f), 40), [(x - s * 0.6, y), (x + math.sin(a) * 4, y - s * 1.7), (x + s * 0.6, y), (x, y + s * 0.6)])
        pygame.draw.circle(sc, (255, 226, 120), (x, y), max(1, s * 0.35))
    elif k == "snow":
        s = 4 + 7 * f
        for j in range(3):
            v = vec2(s, 0).rotate(60 * j + i * 20 + u * 60)
            pygame.draw.line(sc, c, (x - v.x, y - v.y), (x + v.x, y + v.y), 2)
    elif k == "petal":
        s = 4 + 6 * f
        v, n = vec2(s, 0).rotate(i * 50 + u * 200), vec2(0, s * 0.55).rotate(i * 50 + u * 200)
        x, y = x + math.sin(a + u * 4) * 9, y - 14 * u
        pygame.draw.polygon(sc, c if i % 3 else (255, 214, 232), [(x + v.x, y + v.y), (x + n.x, y + n.y), (x - v.x, y - v.y), (x - n.x, y - n.y)])
    elif k == "note":
        s = 3 + 3 * f
        y -= 30 * u
        c = _TR_RB[i % 6]
        pygame.draw.ellipse(sc, c, (x - s * 1.3, y - s, s * 2.6, s * 2))
        pygame.draw.line(sc, c, (x + s * 1.1, y), (x + s * 1.1, y - s * 4.4), 2)
        pygame.draw.line(sc, c, (x + s * 1.1, y - s * 4.4), (x + s * 2.6, y - s * 3.2), 3)


def _tr_draw(sc, k, L, now):
    """지나온 자리 목록을 그림 (오래된 것부터)"""
    L = [q for q in L if 0 <= now - q[2] < 0.9]
    if k == "rainbow":
        for q, r in zip(L, L[1:]):
            u = (now - r[2]) / 0.9
            d = vec2(r[0] - q[0], r[1] - q[1])
            if 0 < d.length_squared() < 90 ** 2:
                n = vec2(-d.y, d.x).normalize()
                for j, c in enumerate(_TR_RB):
                    o = n * ((j - 2.5) * 4.4 * (1 - u * 0.6))
                    pygame.draw.line(sc, c, (q[0] + o.x, q[1] + o.y), (r[0] + o.x, r[1] + o.y), max(1, int(5 * (1 - u))))
        return
    for x, y, t, i in L:
        _tr_shape(sc, k, x, y, (now - t) / 0.9, i)


def _tr_data():
    d = _mi_data()
    d.setdefault("town", ["none"])
    d.setdefault("tuse", "none")
    return d


def _cos_mine():
    """온라인으로 보내는 꾸미기 번호 (처치 효과, 발자국)"""
    d = _tr_data()
    return (_KE_ID.index(d["use"]) if d["use"] in _KE else 0), (_TR_ID.index(d["tuse"]) if d["tuse"] in _TR else 0), _sn_no()


NETPLAY.COS_MINE = _cos_mine


def _tr_mate(w):
    """온라인에서 함께 하는 다른 사람 (없으면 None)"""
    if not getattr(w, "_online", False) or getattr(w, "is_3p", False) or len(getattr(w, "humans", [])) != 2:
        return None
    me = w._find_me()
    return next((p for p in w.humans if p is not me), None)


_tr_nfx_prev = _nfx_draw


def _nfx_draw(w):
    if TOUCHUI.in_match:
        try:
            me, now = w._find_me(), w.time
            S = [(me, _tr_data()["tuse"])]
            m = _tr_mate(w)
            if m is not None and me is not None and m.team == me.team:
                n = NETPLAY.OPP_COS[1]
                S.append((m, _TR_ID[n] if n < len(_TR_ID) else "none"))
            if len(_TR_S) > 12:
                _TR_S.clear()
            for p, k in S:
                if p is None or k == "none" or k not in _TR:
                    continue
                q = _TR_S.setdefault(id(p), [None, [], 0])
                if q[1] and now < q[1][-1][2]:                                       # 새 경기
                    q[1], q[0] = [], None
                hid = not p.alive or now < getattr(p, "bs_stealth_until", 0.0) or getattr(p, "sheep_invisible_until", 0.0) > now
                x, y = p.pos.x, p.pos.y + p.radius * 0.7
                if not hid and (q[0] is None or (x - q[0][0]) ** 2 + (y - q[0][1]) ** 2 > 22 ** 2):
                    q[0] = (x, y)
                    q[2] += 1
                    q[1] = q[1][-40:] + [(x, y, now, q[2])]
                _tr_draw(w.screen, k, q[1], now)
        except Exception:
            pass
    _tr_nfx_prev(w)


_tr_kill_prev = World.on_kill


def _tr_on_kill(self, attacker, victim):
    r = _tr_kill_prev(self, attacker, victim)
    try:
        m = _tr_mate(self) if TOUCHUI.in_match else None
        if m is not None and attacker is m and victim is not m and victim.team != m.team and _tw_main(victim) and victim.archetype != "heist_safe":
            n = NETPLAY.OPP_COS[0]
            if 0 < n < len(_KE_ID):
                if _MI["w"] is not self:
                    _mi_reset(self)
                _MI["fx"].append((_KE_ID[n], vec2(victim.pos), _bs_time.time()))
    except Exception:
        pass
    return r


World.on_kill = _tr_on_kill


def _tr_preview(sc, k, r, now, i):
    """가게 칸 안에서 8자 모양으로 도는 미리 보기"""
    L = []
    for j in range(16):
        t = now - (15 - j) * 0.055
        a = t * 3.0 + i
        L.append((r.centerx + math.sin(a) * r.w * 0.33, r.y + 84 + math.sin(a * 2) * 34, t, int(t / 0.055)))
    _tr_draw(sc, k, L, now)


_tr_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _tr_pgclean_prev(s)
    m = s.get("mi") if isinstance(s.get("mi"), dict) else {}
    own = ["none"] + [k for k in (m.get("town") if isinstance(m.get("town"), list) else []) if isinstance(k, str) and k in _TR and k != "none"]
    out["mi"]["town"] = list(dict.fromkeys(own))
    out["mi"]["tuse"] = m.get("tuse") if m.get("tuse") in own else "none"
    return out
