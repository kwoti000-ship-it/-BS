# ======================= V110: 연속 처치 (더블 킬 …) =======================
# 화면과 소리만. 경기 규칙·난수에는 손대지 않아서 온라인에서도 안전함
_SK_NAME = {2: ("더블 킬!", (120, 210, 255)), 3: ("트리플 킬!", (190, 140, 255)), 4: ("쿼드라 킬!", (255, 150, 90)), 5: ("펜타 킬!", (255, 90, 120))}
_SK_GAP = 9.0
_sk_kill_prev = World.on_kill


def _sk_on_kill(self, attacker, victim):
    r = _sk_kill_prev(self, attacker, victim)
    try:
        if attacker is None or attacker is victim or getattr(attacker, "team", None) == getattr(victim, "team", None) or getattr(victim, "is_minion", False) \
                or victim.archetype in ("heist_safe", "sandbag", "bruiser_turret") or getattr(self, "_tut", False):
            return r
        t = self.time
        d = self.__dict__.setdefault("_sk", {})
        c = d.get(id(attacker))
        n = c[0] + 1 if c is not None and t - c[1] <= _SK_GAP else 1
        d[id(attacker)] = (n, t)
        tot = self.__dict__.setdefault("_sk_tot", {})
        tot[attacker.team] = tot.get(attacker.team, 0) + 1
        msg = None
        if not self.__dict__.get("_sk_first"):
            self._sk_first = True
            if len([p for p in self.players if p.archetype != "heist_safe"]) > 2:
                msg = ("첫 처치!", (255, 120, 120), "step_ok")
        if n >= 2:
            nm, col = _SK_NAME[min(5, n)]
            msg = (nm, col, "hyper" if n >= 3 else "crit")
        if msg is not None:
            self._sk_msg = (msg[0], msg[1], _bs_time.time(), attacker.archetype, attacker.team, msg[2])
            _sfx(msg[2], 0.9)
    except Exception:
        pass
    return r


World.on_kill = _sk_on_kill
_sk_draw_prev = World.draw
_SK_C = {}


def _sk_draw(self, *a, **k):
    r = _sk_draw_prev(self, *a, **k)
    m = self.__dict__.get("_sk_msg")
    if m is None:
        return r
    u = _bs_time.time() - m[2]
    if u > 2.0 or self.state == "match_over":
        self._sk_msg = None
        return r
    try:
        sc = getattr(self, "_real_screen", None) or self.screen
        key = (m[0], m[3], m[4])
        c = _SK_C.get(key)
        if c is None:
            if len(_SK_C) > 12:
                _SK_C.clear()
            f = _ui_font_big(64)
            t, o = f.render(m[0], True, m[1]), f.render(m[0], True, (12, 14, 34))
            h = _hero(m[3], 104) or _v100_face(m[3], 84, False)
            s = pygame.Surface((t.get_width() + 200, 116), pygame.SRCALPHA)
            tc = (70, 130, 240) if m[4] == 0 else (225, 80, 80)
            for i in range(s.get_width()):                                        # 양끝이 흐려지는 띠
                e = min(1.0, i / 90.0, (s.get_width() - i) / 90.0)
                pygame.draw.line(s, (*[int(v * 0.35) for v in tc], int(205 * e)), (i, 24), (i, 104))
            for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 5)):
                s.blit(o, (136 + dx, 64 - t.get_height() // 2 + dy))
            s.blit(t, (136, 64 - t.get_height() // 2))
            s.blit(h, h.get_rect(midbottom=(82, 110)))
            c = _SK_C[key] = s
        e = min(1.0, u / 0.14)
        c.set_alpha(int(255 * min(1.0, e, (2.0 - u) / 0.35)))
        x = WIDTH // 2 - c.get_width() // 2 + int((1 - e) ** 2 * 160)
        sc.blit(c, (x, int(HEIGHT * 0.165)))
    except Exception:
        self._sk_msg = None
    return r


World.draw = _sk_draw
