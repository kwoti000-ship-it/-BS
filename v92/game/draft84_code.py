# ======================= V84 밴픽: 끝까지 내다보기 (상대도 계속 고른다고 보고 3명 릴레이 승률로 판단) =======================
# 후보마다 남은 밴·픽을 양쪽이 무난하게(강함+상성) 채운다고 굴려 본 뒤, 완성된 두 조합의 릴레이 승률(출전 순서까지 최적)로 비교.
# 상성은 실력표 + 상위 브롤러끼리 정밀 측정한 1대1 쌍 승률 (_v71_pwin).  공개 정보(밴·픽)만 씀.
_V84_W = {"m": 0.5, "nc": 14, "nb": 10, "carry": 0.72}


def _v84_val(c, opp, mode):
    s = _v71_str(c, mode)
    if not opp:
        return s
    m = sum(_v71_pwin(c, e, mode) for e in opp) / len(opp)
    return (1.0 - _V84_W["m"]) * s + _V84_W["m"] * m


def _v84_order(my, en, mode):
    """내 출전 순서: 상대가 강한 순(모드 기준)으로 나온다고 보고 릴레이 승률 최대"""
    try:
        import itertools
        eo = _v69_order(list(en), mode) if en else []
        if not eo:
            return _v69_order(list(my), mode)
        c = float(_V84_W.get("carry", 0.72))
        return list(max(itertools.permutations(list(my)), key=lambda o: _v72_relay_p(list(o), eo, mode, c)))
    except Exception:
        return _v69_order(list(my), mode)


def _v84_eval(my, en, mode):
    try:
        mo = _v84_order(my, en, mode)
        eo = _v69_order(list(en), mode)
        return _v72_relay_p(mo, eo, mode, float(_V84_W.get("carry", 0.72)))
    except Exception:
        return 0.5


def _v84_roll(my, en, av, mode, me_next):
    my, en = list(my), list(en)
    pool = sorted(av, key=lambda x: -_v71_str(x, mode))[:24]
    turn = 0 if me_next else 1
    while (len(my) < 3 or len(en) < 3) and pool:
        if turn == 0 and len(my) < 3:
            c = max(pool, key=lambda x: _v84_val(x, en, mode))
            my.append(c)
            pool.remove(c)
        elif turn == 1 and len(en) < 3:
            c = max(pool, key=lambda x: _v84_val(x, my, mode))
            en.append(c)
            pool.remove(c)
        turn = 1 - turn
    return _v84_eval(my, en, mode)


def _v84_pick(ban, unavailable, archetypes, my, enemy, default):
    try:
        if not _v71_table().get("modes"):
            return _v71_pick(ban, unavailable, archetypes, my, enemy, default)
        mode = _BS_CUR_MODE[0]
        av = [a for a in archetypes if a not in unavailable and a not in ("heist_safe", "sandbag", "random")]
        if not av:
            return default
        if ban:
            # 밴 단계: 이 브롤러를 빼면 (남은 밴은 양쪽이 가장 강한 걸 뺀다고 보고) 픽 결과가 나에게 얼마나 좋아지나
            cand = sorted(av, key=lambda a: -_v71_str(a, mode))[:int(_V84_W["nb"])]
            nb_left = max(0, 5 - len([x for x in unavailable]))      # 대략: 남은 밴 수
            best, bv = None, -1.0
            for b in cand:
                rest = [x for x in av if x != b]
                rest2 = sorted(rest, key=lambda a: -_v71_str(a, mode))[min(nb_left, 4):]
                v = 0.5 * _v84_roll(my, enemy, rest2, mode, True) + 0.5 * _v84_roll(my, enemy, rest2, mode, False)
                if v > bv:
                    bv, best = v, b
            return best or default
        cand = sorted(av, key=lambda a: -_v84_val(a, enemy, mode))[:int(_V84_W["nc"])]
        best, bv = None, -1.0
        for c in cand:
            rest = [x for x in av if x != c]
            v = _v84_roll(list(my) + [c], enemy, rest, mode, False)
            if v > bv:
                bv, best = v, c
        return best or default
    except Exception:
        return default


# ---- 실제 게임 연결 (A/B 결과로 켬) ----
_V84_USE = {"pick": True, "order": True}      # V84 채택 (A/B: V83 상대 경쟁전 통째)


def _v84_game_pick(ban, unavailable, archetypes, my, enemy, default):
    if _V84_USE["pick"]:
        return _v84_pick(ban, unavailable, archetypes, my, enemy, default)
    return _v71_pick(ban, unavailable, archetypes, my, enemy, default)


def _v84_game_order(ai_picks, human_picks, mode):
    if _V84_USE["order"]:
        try:
            return _v84_order(list(ai_picks), list(human_picks), mode)
        except Exception:
            pass
    return _v69_order(ai_picks, mode)
