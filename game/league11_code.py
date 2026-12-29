# ================ V150: 이긴 팀도 조합이 바뀜 + 진 팀이 다음 모드를 고름 ================
_lgw_adj_prev = _lgb_adjust


def _lgw_rest(m, win, out):
    """이긴 판에서 가장 많이 때린 캐릭터는 이번 세트에서 쉼. 그 자리에 상대를 보고 새 캐릭터"""
    if m["ru"] in ("mirror", "lucky", "king") or max(m["g"]) >= _LG_G2W[m["mode"]]:
        return out
    R, md, D = m["R"], m["mode"], m["last"]
    j = max(range(3), key=lambda k: D[(win, k)][2])
    o = m["pk"][win][j]
    un = set(m["pk"][0]) | set(m["pk"][1]) | m["used"] | {o} | set(m.get("bans") or ())
    P = [a for a in (m.get("pool") or _lg_ids()) if a not in un] or [a for a in _lg_ids() if a not in un]
    if not P:
        return out
    rest, foe = m["pk"][win][:j] + m["pk"][win][j + 1:], m["pk"][1 - win]
    sg = _LG_T[m["t"][win]][5].split()
    a = max(P, key=lambda x: _lg_prob(rest + [x], foe, md) - 0.04 * min(2.0, _LG_SEEN.get(x, 0.0)) + (0.03 if x in sg else 0.0) + R.gauss(0, 0.02))
    m["pk"][win][j] = a
    m["used"].add(o)
    out[win] = ["판 1등 %s 쉬고 %s 등장!" % (_lg_nm(o), _lg_nm(a)), a, o, j]
    return out


def _lgb_adjust(m, win):
    pk = m["pk"] = [list(m["pk"][0]), list(m["pk"][1])]
    out = _lgw_adj_prev(m, win)
    return _lgw_rest(m, win, out)


def _lgw_mode(m, cast, left):
    """지난 세트를 진 팀이 다음 모드를 고름: 자기 장기 캐릭터가 상대보다 유리한 모드"""
    lo = 1 - m["log"][-1][1]
    S = [[a for a in _LG_T[t][5].split() if a in BRAWLER_TYPES][:6] for t in m["t"]]
    k = max(left, key=lambda x: _lg_prob(S[lo], S[1 - lo], x) + m["R"].gauss(0, 0.04))
    nm = _LG_T[m["t"][lo]][0]
    cast.talk([("modepick", m["R"].choice(("지난 세트를 진 %s, %s 선택! 자신 있는 모드로 갑니다" % (nm, _LG_MODE[k][0]), "%s 감독이 %s 골랐습니다! 여기서 못 이기면 어렵거든요" % (nm, _LG_MODE[k][0] + ("를" if (ord(_LG_MODE[k][0][-1]) - 0xAC00) % 28 == 0 else "을")))))], 6, 1)
    return k
