# ================ V150: 진 팀이 다음 모드를 고름 ================

def _lgw_mode(m, cast, left):
    """지난 세트를 진 팀이 다음 모드를 고름: 자기 장기 캐릭터가 상대보다 유리한 모드"""
    lo = 1 - m["log"][-1][1]
    S = [[a for a in _LG_T[t][5].split() if a in BRAWLER_TYPES][:6] for t in m["t"]]
    k = max(left, key=lambda x: _lg_prob(S[lo], S[1 - lo], x) + m["R"].gauss(0, 0.04))
    nm = _LG_T[m["t"][lo]][0]
    cast.talk([("modepick", m["R"].choice(("지난 세트를 진 %s, %s 선택! 자신 있는 모드로 갑니다" % (nm, _LG_MODE[k][0]), "%s 감독이 %s 골랐습니다! 여기서 못 이기면 어렵거든요" % (nm, _LG_MODE[k][0] + ("를" if (ord(_LG_MODE[k][0][-1]) - 0xAC00) % 28 == 0 else "을")))))], 6, 1)
    return k
