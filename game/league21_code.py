# ================ V155: 해설 박자 — 킬이 먼저, 지난 얘기는 버리고, 말이 비지 않게 ================
def _lgw_life(s):
    return 1.5 + 0.058 * len(s)


def _lgw_free(self):
    """지금 말하는 사람이 없고 숨도 돌렸나"""
    if self.cur is None:
        return True
    return not self.__dict__.get("nxt") and _bs_time.time() - self.cur[3] > _lgw_life(self.cur[1]) + 0.55


def _lgw_can(self, pr, now):
    if self.cur is None or _lgw_free(self):
        return True
    u = now - self.cur[3]
    c = self.cur[2]
    return pr > c and u > 0.5 or pr == c and pr >= 5 and u > 1.3                    # 더 급하면 바로, 똑같이 급하면(연속 킬) 한마디는 듣고


def _lgw_say(self, k, pr=1, **kw):
    now = _bs_time.time()
    if not _lgw_can(self, pr, now):
        return
    L = [s for s in _LG_SAY[k] if s not in self.used] or sorted(_LG_SAY[k], key=self.used.index)[:max(1, len(_LG_SAY[k]) // 2)]
    s = self.R.choice(L)
    _lg_said(s)
    who = 0 if k in ("go", "first", "kill", "double", "triple", "goal", "gem", "win", "set", "match", "ban", "pick") else 1
    self.nxt, self.cur = None, (who, _lg_josa(s.format(**kw)), pr, now)


def _lgw_talk(self, L, pr=1, who=1):
    now = _bs_time.time()
    if not _lgw_can(self, pr, now):
        return False
    old = self.__dict__.setdefault("topic", [])
    L = [q for q in L if q[0] not in old and q[1] not in self.used]
    if not L:
        return False
    k, t = L[0] if self.R.random() < 0.6 else self.R.choice(L[:6])
    old.append(k)
    del old[:-9]
    _lg_said(t)
    t = _lg_josa(t)
    q = re.split(r"(?<=[.!?]) ", t, maxsplit=1)
    if len(q) > 1 and len(t) <= 30:                                                # 짧으면 한 자막에
        q = [t]
    self.cur, self.nxt = (who, q[0].rstrip("."), pr, now), (q[1].rstrip(".") if len(q) > 1 else None)
    return True


_LgCast.say, _LgCast.talk, _LgCast.free = _lgw_say, _lgw_talk, _lgw_free
_lgw_ev_prev = _lg_say_events


def _lg_say_events(w, m, cast, pop, mem):
    E, V = w._lg["ev"], w.__dict__.get("_lgv")
    if E and V:
        e = E[-1]
        if e[4] < 2:                                                               # 누가 왜 잡았는지: 변수 설명보다 먼저
            s = _lgv_why(m, V[-1])
            last = w.mode == "default" and not any(p.alive and p.team == e[3][0] and p.__dict__.get("_lg") for p in w.players)
            pn = lambda q: _LG_T[m["t"][q[0]]][6][q[1]]
            if s is None and e[2]:
                s = R_VIS.choice(("%s가 %s 잡아냅니다!", "%s, %s 쓰러뜨렸습니다!", "%s의 마무리! %s 아웃!")) % (pn(e[2]), pn(e[3]))
            if last and e[2]:
                s = R_VIS.choice(("마지막 %s까지 잡아냅니다! %s가 끝냈어요", "끝났습니다! %s 쓰러지고, 마무리는 %s!", "%s까지 아웃! %s가 문을 닫습니다")) % (pn(e[3]), pn(e[2]))
            if s:
                if not w._lg["first"]:
                    s = "첫 킬, " + s
                cast.talk([("why%d%d%d" % (m["set"], m["game"], len(V)), s)], 6, 0)
        else:
            cast.nxt = None
            cast.cur = None if cast.cur is not None and cast.cur[2] < 7 else cast.cur
            cast.say("double" if e[4] == 2 else "triple", 7, p=_LG_T[m["t"][e[2][0]]][6][e[2][1]])
    return _lgw_ev_prev(w, m, cast, pop, mem)
