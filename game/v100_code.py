# ======================= V100: 라운드 청소 · 소환수 상한 · 픽/밴 카드 =======================
_V100_WIPE = ("bl_skels", "dc_skels", "dc_zones", "toxic_mushrooms", "warden_inks", "infinity_drones", "perfect_face_zones", "perfect_face_clones",
              "charger_barriers", "madness_speakers", "bs_zones", "ob_trail", "dg_smoke", "ld_lines", "mc_bars", "bd_spots", "km_husk", "hazards",
              "gg_sold", "reguard_traps", "cheater_walls", "mc_guil", "dc_knives", "dc_p")
_V100_PWIPE = ("bm_zones", "midorini_poison_pools", "rw_traps", "rg_dolls", "shironi_barriers", "naoya_trail", "wm_trail", "wm_swarm")
_V100_SUM = ("zeropang_summon", "infinity_drone")
_V100_DROP = ("_bs_tg", "_bs_last_attacker", "_bs_ld", "_jc_b", "_damage_assistors", "assassin_bleed_source", "_ai3_tr")
_v100_rr_prev = World.reset_round_state


def _v100_bury(w, dead):
    """죽은 소환수를 목록에서 뺌. 객체는 들고 있어서 메모리 번호가 다시 쓰이지 않음 (번호를 키로 쓰는 효과가 온라인에서 어긋나지 않게)"""
    w.__dict__.setdefault("_v100_grave", []).extend(dead)
    for p in dead:                      # 죽은 소환수가 물고 있던 다른 캐릭터 정보는 버림 (온라인 재동기 자료가 계속 커지던 것)
        d = p.__dict__
        for k in _V100_DROP:
            v = d.get(k)
            if v is not None:
                d[k] = type(v)() if isinstance(v, (dict, list, set)) else None
    ids = {id(p) for p in dead}
    w.players = [p for p in w.players if id(p) not in ids]


def _v100_reset(self, *a, **k):
    r = _v100_rr_prev(self, *a, **k)
    for n in _V100_WIPE:                # 지난 라운드의 장판·함정·소환물이 새 라운드에 남아 때리던 것
        v = self.__dict__.get(n)
        if isinstance(v, (list, dict, set)):
            setattr(self, n, type(v)())
    for p in self.__dict__.get("players", ()):
        for n in _V100_PWIPE:
            v = p.__dict__.get(n)
            if v and isinstance(v, (list, dict, set)):
                setattr(p, n, type(v)())
        if p.__dict__.get("wm_mode"):
            p.wm_mode = None
    s = [p for p in self.__dict__.get("players", ()) if p.archetype in _V100_SUM]
    if s:
        _v100_bury(self, s)
    return r


World.reset_round_state = _v100_reset
_v100_up_prev = World.update


def _v100_update(self, *a, **k):
    r = _v100_up_prev(self, *a, **k)
    t = self.time
    dead, live = [], {}
    for p in self.players:
        if p.archetype not in _V100_SUM:
            continue
        if not p.alive:
            dead.append(p)
        elif p.archetype == "zeropang_summon" and getattr(p, "yoon_owner", None) is None:
            b = p.__dict__.setdefault("_v100_born", t)
            if t - b > 18.0:            # 제로팡 소환수: 18초, 한 팀에 5마리까지 (전에는 끝없이 쌓여 하이스트에서 40마리)
                p.alive = False
                p.hp = 0
                dead.append(p)
            else:
                live.setdefault(p.team, []).append(p)
    for l in live.values():
        for p in l[:-5]:
            p.alive = False
            p.hp = 0
            dead.append(p)
    if dead:
        _v100_bury(self, dead)
    return r


World.update = _v100_update

_V100_F = {}


def _v100_face(arch, sz, dim):
    """카드 그림: 3D 그림이 있으면 그것, 없으면 역할 색 구슬에 첫 글자"""
    k = (arch, sz, dim)
    s = _V100_F.get(k)
    if s is None:
        if len(_V100_F) > 500:
            _V100_F.clear()
        s = _hero(arch, sz)
        if s is None:
            rl = _PK_ROLE.get(ARCHETYPE_ROLE.get(arch, ""), "rng")
            d = int(sz * 0.8)
            s = pygame.Surface((sz, sz), pygame.SRCALPHA)
            o = GLASSUI.orb(d, {"rng": (62, 112, 200), "mel": (196, 74, 86), "sup": (30, 150, 108)}[rl])
            s.blit(o, o.get_rect(center=(sz // 2, sz // 2)))
            f = pygame.font.SysFont("malgungothic", int(d * 0.5), bold=True).render((BRAWLER_KO_NAME.get(arch, arch) or "?")[0], True, (255, 255, 255))
            s.blit(f, f.get_rect(center=(sz // 2, sz // 2)))
        if dim:
            s = s.copy()
            s.fill((255, 255, 255, 105), special_flags=pygame.BLEND_RGBA_MULT)
        _V100_F[k] = s
    return s


def _v100_mark(screen, x, y, r, col, cross):
    for c, w in (((14, 12, 26), 11), (col, 6)):
        for a, b in ((((-1, -1), (1, 1)), ((-1, 1), (1, -1))) if cross else (((-1, 0), (-0.25, 0.8)), ((-0.25, 0.8), (1, -0.8)))):
            p, q = (x + a[0] * r, y + a[1] * r), (x + b[0] * r, y + b[1] * r)
            pygame.draw.line(screen, c, p, q, w)
            pygame.draw.circle(screen, c, p, w // 2)
            pygame.draw.circle(screen, c, q, w // 2)


def _cp_face(screen, r, arch, st):
    nm = BRAWLER_KO_NAME.get(arch, arch)
    big = r.h >= 130
    fs = 30 if big else 26
    tf = pygame.font.SysFont("malgungothic", fs, bold=True)
    nh = tf.get_height()
    sz = max(24, min(170, r.h - nh - (14 if big else 8)))
    s = _v100_face(arch, sz, st in ("ban", "p1", "p2"))
    cx, cy = r.centerx, r.y + 6 + sz // 2
    screen.blit(s, s.get_rect(center=(cx, cy)))
    col = {"ban": (165, 140, 148), "p1": (150, 228, 255), "p2": (255, 218, 140), "temp": (255, 240, 150), "hover": (255, 255, 255)}.get(st, (222, 222, 232))
    if st == "ban":
        _v100_mark(screen, cx, cy, min(30, sz // 3), (255, 80, 90), True)
    elif st in ("p1", "p2"):
        _v100_mark(screen, cx, cy, min(28, sz // 3), col, False)
    t = _cp_name(nm, tf, r.w - 16, col)
    screen.blit(t, (cx - t.get_width() // 2, r.bottom - nh // 2 - (8 if big else 3) - t.get_height() // 2))
    if st in ("", "temp", "hover"):
        rl = _PK_ROLE.get(ARCHETYPE_ROLE.get(arch, ""), "rng")
        rc = {"rng": (90, 160, 255), "mel": (255, 112, 112), "sup": (60, 214, 150)}[rl]
        pygame.draw.circle(screen, rc, (r.right - 20, r.y + 20) if big else (r.right - 14, r.y + 14), 8 if big else 6)
    if st in ("temp", "hover"):
        f = pygame.font.SysFont("malgungothic", 19, bold=True)
        h = f.render("한 번 더 누르면 확정" if st == "temp" else "한 번 더 누르면 선택", True, (255, 255, 255))
        if h.get_width() > r.w - 12:
            h = f.render("한 번 더!", True, (255, 255, 255))
        y = r.bottom - nh - (12 if big else 5) - h.get_height()
        b = pygame.Surface((h.get_width() + 16, h.get_height() + 4), pygame.SRCALPHA)
        pygame.draw.rect(b, (12, 12, 26, 190), b.get_rect(), border_radius=9)
        screen.blit(b, (cx - b.get_width() // 2, y - 2))
        screen.blit(h, (cx - h.get_width() // 2, y))


_V100_BM = [None]


def _bm_zone_art(surf, x, y, now):
    """비빔면 소스 장판: 매운 양념 웅덩이 + 면발 + 가운데 반숙 달걀 (한 번 그려 두고 고명만 천천히 돔)"""
    s = _V100_BM[0]
    if s is None:
        import random as _r
        R = _r.Random(7)
        s = pygame.Surface((400, 400), pygame.SRCALPHA)
        pts = []
        for k in range(72):
            an = math.tau * k / 72
            q = 184 + 5 * math.sin(an * 5) + 4 * math.sin(an * 9 + 1)
            pts.append((200 + math.cos(an) * q, 200 + math.sin(an) * q))
        pygame.draw.polygon(s, (150, 30, 20, 120), pts)
        for k in range(26):                     # 면발
            cx, cy, r0 = 200 + R.uniform(-80, 80), 200 + R.uniform(-80, 80), R.uniform(30, 82)
            a0 = R.uniform(0, math.tau)
            l = [(cx + math.cos(a0 + t * 0.12) * r0, cy + math.sin(a0 + t * 0.12) * r0 * 0.8) for t in range(R.randrange(14, 26))]
            l = [p for p in l if (p[0] - 200) ** 2 + (p[1] - 200) ** 2 < 168 ** 2]
            if len(l) > 2:
                pygame.draw.lines(s, (120, 40, 20, 170), False, [(p[0] + 1, p[1] + 3) for p in l], 6)
                pygame.draw.lines(s, (226, 132, 74, 200), False, l, 5)
                pygame.draw.lines(s, (246, 176, 116, 150), False, [(p[0], p[1] - 1) for p in l], 2)
        pygame.draw.polygon(s, (214, 58, 34, 235), pts, 4)
        pygame.draw.ellipse(s, (70, 16, 12, 120), (160, 172, 84, 66))      # 달걀
        pygame.draw.ellipse(s, (246, 240, 226, 255), (158, 164, 84, 66))
        pygame.draw.circle(s, (240, 150, 40), (200, 196), 20)
        pygame.draw.circle(s, (255, 196, 92), (194, 190), 8)
        _V100_BM[0] = s
    surf.blit(s, (x - 200, y - 200))
    for k in range(6):                          # 오이채·고추
        an = k * 1.047 + now * 0.7
        px, py = x + math.cos(an) * 118, y + math.sin(an) * 118
        dx, dy = math.cos(an + 1.2) * 15, math.sin(an + 1.2) * 15
        c = (104, 176, 74) if k % 2 else (214, 44, 34)
        pygame.draw.line(surf, (40, 20, 16), (px - dx, py - dy + 3), (px + dx, py + dy + 3), 8)
        pygame.draw.line(surf, c, (px - dx, py - dy), (px + dx, py + dy), 6)


# ---- 장판·충격파 그림: 밋밋한 반투명 원 → 성질(독·불·얼음·번개·어둠·회복)이 보이는 바닥 그림 ----
_FXA_B, _FXA_S, _FXA_N = {}, {}, [0]


def _fxa_elem(c, kind=0):
    r, g, b = c[0], c[1], c[2]
    m, n = max(r, g, b), min(r, g, b)
    if m - n < 38:
        return "dust"
    if m == g and g > r + 14:
        return "heal" if (kind == 1 or b > r + 25) else "poison"
    if m == r and g < b - 10:
        return "void"
    if m == r:
        return "spark" if g > 190 else "fire"
    if m == b and r > g + 8:
        return "void"
    return "ice"


def _fxa_mix(c, k, d=(255, 255, 255)):
    return tuple(int(c[i] + (d[i] - c[i]) * k) for i in range(3))


def _fxa_floor(c, el):
    """바닥 그림 원본 (지름 320, 반지름 158 = 실제 판정 크기)"""
    import random as _r
    R = _r.Random(hash_el(el) + c[0] * 7 + c[1] * 13 + c[2] * 17)
    S, C, Q = 320, 160, 158
    s = pygame.Surface((S, S), pygame.SRCALPHA)
    dk, lt = _fxa_mix(c, 0.55, (8, 6, 16)), _fxa_mix(c, 0.45)
    for k in range(Q, 0, -2):                                   # 가장자리가 진하고 가운데가 옅음
        u = k / Q
        pygame.draw.circle(s, (*_fxa_mix(dk, u * u * 0.55, c), int(70 + 95 * u ** 3)), (C, C), k)

    def spot(rad):
        q, a = rad * math.sqrt(R.random()), R.uniform(0, math.tau)
        return C + math.cos(a) * q, C + math.sin(a) * q

    if el == "poison":
        for _ in range(16):
            x, y = spot(136); q = R.uniform(4, 17)
            pygame.draw.circle(s, (*dk, 190), (x, y + 2), q + 2)
            pygame.draw.circle(s, (*c, 165), (x, y), q)
            pygame.draw.circle(s, (*lt, 210), (x - q * 0.3, y - q * 0.35), max(1.5, q * 0.28))
    elif el == "fire":
        for _ in range(9):                                      # 갈라진 바닥 사이로 불빛
            x, y = spot(60); a = R.uniform(0, math.tau); l = [(x, y)]
            for _k in range(7):
                a += R.uniform(-0.6, 0.6); x += math.cos(a) * 17; y += math.sin(a) * 17
                if (x - C) ** 2 + (y - C) ** 2 > 146 ** 2:
                    break
                l.append((x, y))
            if len(l) > 1:
                pygame.draw.lines(s, (40, 12, 8, 190), False, l, 9)
                pygame.draw.lines(s, (*c, 220), False, l, 5)
                pygame.draw.lines(s, (255, 226, 150, 230), False, l, 2)
        for k in range(26):
            a = math.tau * k / 26 + R.uniform(-0.08, 0.08); h = R.uniform(14, 36); w = 0.075
            p = [(C + math.cos(a - w) * 154, C + math.sin(a - w) * 154), (C + math.cos(a + 0.05) * (154 - h), C + math.sin(a + 0.05) * (154 - h)), (C + math.cos(a + w) * 154, C + math.sin(a + w) * 154)]
            pygame.draw.polygon(s, (*_fxa_mix(c, 0.25, (255, 210, 90)), 170), p)
    elif el == "ice":
        for k in range(9):
            a = math.tau * k / 9 + R.uniform(-0.2, 0.2); x, y = C, C; l = [(x, y)]
            for _k in range(6):
                a += R.uniform(-0.28, 0.28); x += math.cos(a) * 25; y += math.sin(a) * 25
                l.append((x, y))
                if R.random() < 0.55:
                    b = a + R.choice((-0.8, 0.8)); pygame.draw.line(s, (*lt, 150), (x, y), (x + math.cos(b) * 20, y + math.sin(b) * 20), 2)
            pygame.draw.lines(s, (*_fxa_mix(c, 0.7), 190), False, l, 3)
        for _ in range(13):
            x, y = spot(138); h = R.uniform(7, 17)
            pygame.draw.polygon(s, (*_fxa_mix(c, 0.35), 200), [(x, y - h), (x + h * 0.42, y), (x, y + h * 0.5), (x - h * 0.42, y)])
            pygame.draw.polygon(s, (240, 250, 255, 210), [(x, y - h), (x, y + h * 0.5), (x - h * 0.42, y)])
    elif el == "void":
        for k in range(5):                                      # 안으로 빨려드는 소용돌이
            l = []
            for t in range(34):
                q = 150 * (1 - t / 36.0); a = math.tau * k / 5 + t * 0.105
                l.append((C + math.cos(a) * q, C + math.sin(a) * q))
            pygame.draw.lines(s, (*dk, 170), False, l, 13)
            pygame.draw.lines(s, (*lt, 150), False, l, 4)
        for k in range(30, 0, -2):
            pygame.draw.circle(s, (8, 4, 16, min(230, 250 - k * 6)), (C, C), k)
    elif el == "spark":
        for _ in range(11):
            x, y = spot(110); a = R.uniform(0, math.tau); l = [(x, y)]
            for _k in range(5):
                a += R.choice((-1, 1)) * R.uniform(0.5, 1.1); x += math.cos(a) * 15; y += math.sin(a) * 15
                l.append((x, y))
            pygame.draw.lines(s, (*c, 180), False, l, 6)
            pygame.draw.lines(s, (255, 255, 240, 230), False, l, 2)
    elif el == "heal":
        for _ in range(12):
            x, y = spot(128); q = R.uniform(5, 12)
            for cc, e in ((dk, 2), (_fxa_mix(c, 0.6), 0)):
                pygame.draw.rect(s, (*cc, 200), (x - q - e, y - q * 0.36 - e, q * 2 + e * 2, q * 0.72 + e * 2), border_radius=2)
                pygame.draw.rect(s, (*cc, 200), (x - q * 0.36 - e, y - q - e, q * 0.72 + e * 2, q * 2 + e * 2), border_radius=2)
        pygame.draw.circle(s, (*lt, 130), (C, C), 108, 3)
    else:
        for k in range(8):
            a0 = math.tau * k / 8 + R.uniform(-0.2, 0.2); q = R.uniform(60, 146)
            l = [(C + math.cos(a0 + t * 0.09) * (q - t), C + math.sin(a0 + t * 0.09) * (q - t)) for t in range(9)]
            pygame.draw.lines(s, (*lt, 105), False, l, 6)
            pygame.draw.lines(s, (255, 255, 255, 100), False, l, 2)
    pygame.draw.circle(s, (*lt, 200), (C, C), Q, 3)
    return s


def hash_el(el):
    return sum(ord(x) * (i + 3) for i, x in enumerate(el))


def _fxa_get(c, el, r, a):
    """a = 투명도 0~255 (8단계). 투명도까지 구워 둬야 빨리 그려짐. 40MB 넘으면 오래된 것부터 버림"""
    c = tuple(max(0, min(255, int(v) // 16 * 16 + 8)) for v in c[:3])
    q = r
    a = max(1, min(8, (int(a) + 16) // 32))
    k = (c, el, q, a)
    s = _FXA_S.pop(k, None)
    if s is None:
        s = _FXA_S.pop((c, el, q, 8), None)
        if s is not None:
            _FXA_S[(c, el, q, 8)] = s
        else:
            b = _FXA_B.get((c, el))
            if b is None:
                if len(_FXA_B) > 60:
                    _FXA_B.clear()
                b = _FXA_B[(c, el)] = _fxa_floor(c, el)
            d = max(4, int(q * 320 / 158))
            s = (pygame.transform.smoothscale if d < 500 else pygame.transform.scale)(b, (d, d)).convert_alpha()
            _FXA_N[0] += d * d * 4
            if a != 8:
                _FXA_S[(c, el, q, 8)] = s
        if a != 8:
            s = s.copy()
            s.fill((255, 255, 255, a * 32 - 1), special_flags=pygame.BLEND_RGBA_MULT)
            _FXA_N[0] += s.get_width() ** 2 * 4
        while _FXA_N[0] > 40e6 and _FXA_S:
            o = _FXA_S.pop(next(iter(_FXA_S)))
            _FXA_N[0] -= o.get_width() ** 2 * 4
    _FXA_S[k] = s
    return s


_v100_hz_prev = World.draw_hazards


def _v100_hazards(self):
    if len(self.hazards) > 45:                 # 너무 많으면 가벼운 옛 그림으로
        return _v100_hz_prev(self)
    scr = self.screen
    cl = scr.get_clip()
    now = self.time
    few = len(self.hazards) < 14
    for h in self.hazards:
        pos, radius, value, team, remaining, color, kind = h[:7]
        a = max(0.0, min(1.0, remaining if remaining is not None else 1.0))
        r = int(radius)
        if a <= 0.03 or r <= 0:
            continue
        x, y = int(pos.x), int(pos.y)
        if x + r + 3 < cl.left or x - r - 3 > cl.right or y + r + 3 < cl.top or y - r - 3 > cl.bottom:
            continue
        el = _fxa_elem(color, 1 if value is not None and value < 0 else 0)
        s = _fxa_get(color, el, r, int(250 * min(1.0, a * 1.6)))
        w = s.get_width() // 2
        scr.blit(s, (x - w, y - w))
        if r >= 50 and few:                     # 살아 움직이는 알갱이 몇 개 (독 거품·불티·눈송이)
            c1 = _fxa_mix(color, 0.55)
            for k in range(6):
                u = (now * (0.55 + 0.09 * k) + k * 0.37 + x * 0.013) % 1.0
                an = k * 2.4 + y * 0.01
                if el == "void":
                    q = r * 0.9 * (1 - u); px, py = x + math.cos(an + u * 2.2) * q, y + math.sin(an + u * 2.2) * q
                else:
                    q = r * (0.25 + 0.1 * k); px, py = x + math.cos(an) * q, y + math.sin(an) * q - (0 if el == "ice" else u * 34)
                pygame.draw.circle(scr, c1, (int(px), int(py)), max(1, int((1 - u) * (6 if el == "poison" else 4) + 1)), 2 if el == "poison" else 0)
        pygame.draw.circle(scr, (80, 180, 255) if team == 0 else (255, 80, 120), (x, y), r, 3)
        if kind == 3:
            for p in self.players:
                if p.alive and p.team != team and (p.pos - pos).length() <= radius:
                    pygame.draw.line(scr, (255, 220, 220), (x, y), (int(p.pos.x), int(p.pos.y)), 3)


World.draw_hazards = _v100_hazards


_FXA_SPK = [(math.tau * k / 16 + 0.13 * math.sin(k * 5.1), 0.62 + 0.13 * math.sin(k * 2.7)) for k in range(16)]


def _v100_waves(self):
    """충격파: 가운데는 옅고 가장자리가 진한 물결 + 바깥으로 뻗는 갈기 (직접 그림: 크기가 계속 바뀌어 저장해 두면 더 느림)"""
    scr = self.screen
    cl = scr.get_clip()
    G = _GFX
    fxs = self.skill_fx[-26:]
    busy = len(fxs) > 10
    near = {}
    for fx in reversed(fxs):
        pos, radius, max_r, color, life = fx
        r = int(radius)
        if r <= 2:
            continue
        a = min(1.0, max(0.0, life) * 1.25) * ((max(0, min(255, color[3])) / 255.0 * 0.5 + 0.5) if len(color) == 4 else 1.0)
        if a <= 0.03:
            continue
        x, y = int(pos.x), int(pos.y)
        if x + r + 4 < cl.left or x - r - 4 > cl.right or y + r + 4 < cl.top or y - r - 4 > cl.bottom:
            continue
        if busy:                                           # 한자리에 같은 색이 겹쳐 쌓이면 둘까지만
            q = (x // 14, y // 14, color[0] >> 4, color[1] >> 4, color[2] >> 4)
            near[q] = near.get(q, 0) + 1
            if near[q] > 2:
                continue
        m = 235.0 / max(1, max(color[:3]))
        k = min(2.2, m)
        c0 = (min(255, int(color[0] * k)), min(255, int(color[1] * k)), min(255, int(color[2] * k)))
        c1 = _fxa_mix(c0, 0.35)
        if r < (170 if busy else 330):
            G.filled_circle(scr, x, y, r, (*c0, int(30 * a)))
        w = max(3, min(8 if busy else 16, r // 9))         # 안쪽으로 옅어지는 테
        st = 2 if busy or r > 200 else 1
        for i in range(0, w, st):
            al = int(200 * a * (1.0 - i / w) ** 1.6)
            (G.aacircle if i < 2 else G.circle)(scr, x, y, r - i, (*(c1 if i < 2 else c0), al))
            if st == 2 and r - i - 1 > 0:
                G.circle(scr, x, y, r - i - 1, (*c0, al))
        if r >= (70 if busy else 26):
            sa = (*c1, int(105 * a))
            for an, q in (_FXA_SPK[::2] if busy or r < 60 else _FXA_SPK):
                ca, sn = math.cos(an), math.sin(an)
                h = min(9.0, r * 0.05)
                G.filled_trigon(scr, int(x + ca * r * q), int(y + sn * r * q), int(x + ca * r - sn * h), int(y + sn * r + ca * h), int(x + ca * r + sn * h), int(y + sn * r - ca * h), sa)


World._draw_skill_fx_fast = _v100_waves


# ---- V101 상향평준화: 1대1 실측 승률이 낮은 브롤러의 체력·대미지를 올림 (맨 위 몇 명은 조금 내림) ----
_BAL101 = {"aizen": 1.25, "aizo": 0.95, "assassin": 1.28, "bad_idol": 0.78, "baldwin_iv": 1.18, "bunnyhop": 0.93, "chaos_rand": 0.97, "cheater": 1.27, "chunram": 1.03, "corrupted_toxic": 1.11, "crashno": 1.29, "death_creator": 1.14, "denji": 1.03, "despair": 1.15, "dragunov": 1.26, "eclipse": 1.24, "erceus": 1.12, "frost": 0.92, "full_rage": 0.95, "greek_gifter": 0.97, "grenadier": 1.14, "gundevil": 1.16, "hakari": 0.91, "higuruma": 1.12, "hitman": 1.07, "inferno": 1.05, "infinity_detector": 1.17, "jogo": 1.02, "kimoi": 0.98, "lane_devil": 0.96, "magma": 1.05, "mahoraga": 1.12, "marionettist": 0.95, "medic": 1.02, "midorini": 0.84, "mocobomb": 1.36, "mogger": 0.84, "naoya": 0.98, "nebulloid": 0.82, "nonbreath": 1.03, "nytrom": 1.18, "obsidian": 0.93, "okinawa": 1.15, "perfect_face": 0.98, "psyker": 0.82, "rainbowking": 1.23, "ranger": 1.5, "reaper": 0.78, "reguard": 1.24, "rewinder": 1.07, "saber": 0.94, "shadow": 1.31, "sheep_eat_human": 1.14, "shironi": 0.95, "shockworld": 0.94, "slasher": 0.96, "soul_master": 1.12, "spiderman": 0.98, "subaru": 1.16, "sukuna": 1.02, "tank": 1.1, "tokyo_madness": 0.98, "toxic": 0.94, "trickster": 0.96, "villain": 1.21, "voltrix": 1.04, "warden": 0.97, "warigari": 1.03, "yoin": 1.14, "yokai": 0.89, "yoon_suk_yeol": 0.86, "yoru": 1.29, "yuta": 1.18, "zeropang": 0.75}
_SPD101 = {"ranger": 45, "shadow": 18, "mocobomb": 18, "baldwin_iv": 40, "yoru": 18, "yuta": 14, "dragunov": 10, "reguard": 35, "cheater": 8, "aizen": 14,
           "grenadier": 38, "higuruma": 35, "infinity_detector": 28, "gundevil": 35, "sheep_eat_human": 30, "erceus": 30, "subaru": 20, "villain": 10, "soul_master": 0,
           "eclipse": 10, "crashno": 0, "assassin": 12, "okinawa": 10, "nytrom": 10, "hitman": 15, "rewinder": 15, "tank": 10}
_v101_init_prev = Player.__init__


def _v101_init(self, *a, **k):
    _v101_init_prev(self, *a, **k)
    m = _BAL101.get(self.archetype)
    if m and self.max_hp:
        for n in ("max_hp", "base_max_hp"):
            v = getattr(self, n, None)
            if v:
                setattr(self, n, max(1, int(round(v * m / 10.0) * 10)))
        self.hp = self.max_hp
        for n in ("damage", "base_damage"):
            v = getattr(self, n, None)
            if v:
                setattr(self, n, v * m)
    sp = _SPD101.get(self.archetype)
    if sp:
        for n in ("speed", "base_speed"):
            v = getattr(self, n, None)
            if v:
                setattr(self, n, v + sp)


Player.DC_HP = tuple(round(v * _BAL101.get("death_creator", 1.0) / 10.0) * 10.0 for v in Player.DC_HP)      # 죽음의 창시자는 몸 셋의 체력 합
_v101_i2 = _v101_init


def _v101_init(self, *a, **k):
    _v101_i2(self, *a, **k)
    if self.archetype == "death_creator":
        self.max_hp = self.base_max_hp = self.hp = sum(self.DC_HP)


Player.__init__ = _v101_init
for _a in _V74S:                            # 경기 중에 정해진 값으로 되돌리는 브롤러는 그 값 자체를 고침
    if _a in _BAL101:
        _s = list(_V74S[_a])
        if _s[0]:
            _s[0] = int(round(_s[0] * _BAL101[_a] / 10.0) * 10)
        if _s[1]:
            _s[1] = _s[1] * _BAL101[_a]
        if _s[3]:
            _s[3] = _s[3] + _SPD101.get(_a, 0)
        _V74S[_a] = tuple(_s)

_v101_zt_prev = _bs_zero_txt


def _bs_zero_txt(s):
    return _v101_zt_prev(s) or (isinstance(s, str) and s.rstrip().endswith((" -0", " +0")))


# ---- V106: 역할마다 다른 전술 (클라우드 A/B 로 고른 값). _ai3_sty = 시험용 {캐릭터: {손잡이: 값}} ----
_V106_ROLE = {}
_v106_k_prev, _v106_kv_prev = _ai3_k, _bs_kv


def _v106_sty(self, name):
    st = getattr(self, "_ai3_sty", None)
    if st:
        d = st.get(self.archetype)
        if d is not None and name in d:
            return d[name]
    d = _V106_ROLE.get(ARCHETYPE_ROLE.get(self.archetype))
    return d.get(name) if d else None


def _ai3_k(self, name):
    try:
        if _CN() is not None:
            return 0.0
    except Exception:
        pass
    v = _v106_sty(self, name)
    return _v106_k_prev(self, name) if v is None else v


def _bs_kv(self, name, default=0.0):
    if _CN() is not None:
        return default
    v = _v106_sty(self, name)
    return _v106_kv_prev(self, name, default) if v is None else v


def _v106_refund(prev, attr):
    def f(self, t, *a, **k):
        if attr == "skill_e" and self.archetype in ("rewinder", "denji") and _ai3_is_ai(self):      # AI 는 헛스킬을 아예 안 누름
            if self.archetype == "denji":
                if getattr(self, "denji_blood", 1.0) <= 0:
                    return False
            elif not any(b.alive and getattr(getattr(b, "owner", None), "team", self.team) != self.team for b in self.world.bullets):
                return False
        r = prev(self, t, *a, **k)
        s = getattr(self, attr, None)
        if s is not None and s.__dict__.get("_fail"):
            s._fail = False
            s.ready_at = min(s.ready_at, t + 1.0)
        return r
    return f


Player.cast_skill_q = _v106_refund(Player.cast_skill_q, "skill_q")
Player.cast_skill_e = _v106_refund(Player.cast_skill_e, "skill_e")


# ---- V106: 벽이 바뀌면 맵 전체(26ms)가 아니라 바뀐 칸 둘레만 다시 그림 (테두리 벽을 때리는 스킬마다 끊기던 것) ----
_v106_bake_prev, _v106_rp_prev, _v106_gdraw_prev = GridMap._bake, GridMap.repaint, GridMap.draw


def _v106_bake(self):
    _v106_bake_prev(self)
    self._mp_seen = [list(r) for r in self.grid]


def _v106_sync(self):
    """그려 둔 그림과 실제 벽이 다른 칸을 찾아 그 둘레만 고침"""
    seen, g = self.__dict__.get("_mp_seen"), self.grid
    if seen is None or self._cache is None or len(seen) != len(g):
        self._bake()
        return
    if seen == g:
        return
    ch = [(x, y) for y in range(len(g)) if seen[y] != g[y] for x in range(len(g[y])) if (seen[y][x] == 1) != (g[y][x] == 1)]
    self._mp_seen = [list(r) for r in g]
    if len(ch) > 60:
        self._bake()
        return
    done = set()
    for x, y in ch:                              # 붙어 있는 칸은 한 번에
        k = (x // 3, y // 3)
        if k not in done:
            done.add(k)
            _mp_paint(self, k[0] * 3 - 1, k[1] * 3 - 1, k[0] * 3 + 3, k[1] * 3 + 3)


def _v106_repaint(self, gx, gy):
    s = self.__dict__.get("_mp_seen")
    _v106_rp_prev(self, gx, gy)
    if s is not None and 0 <= gy < len(s) and 0 <= gx < len(s[gy]):
        s[gy][gx] = self.grid[gy][gx]


def _v106_gdraw(self, surf):
    _v106_sync(self)
    return _v106_gdraw_prev(self, surf)


GridMap._bake, GridMap.repaint, GridMap.draw = _v106_bake, _v106_repaint, _v106_gdraw


# ---- V107: 고정 숫자로 적힌 스킬 피해까지 모든 피해에 곱하는 배율 (V106 밸런스 2만 1천 판 승률에서 계산) ----
_OUT107 = {"aizen": 1.07, "aizo": 0.94, "akani": 1.06, "aoni": 0.97, "assassin": 1.06, "bad_idol": 0.85, "bunnyhop": 0.9, "chaos_rand": 0.96, "cheater": 1.11, "claude": 1.03, "corrupted_toxic": 1.03, "crashno": 1.11, "death_creator": 1.08, "despair": 1.06, "dragunov": 1.06, "eclipse": 1.07, "erceus": 1.06, "frost": 0.86, "full_rage": 0.97, "gojo_shibuya": 0.95, "grabber": 1.04, "greek_gifter": 0.95, "guardian": 0.97, "gundevil": 1.04, "hakari": 0.84, "inferno": 1.06, "infinity_detector": 1.07, "lane_devil": 0.96, "magma": 1.05, "mahoraga": 1.03, "marionettist": 0.94, "medic": 1.04, "midorini": 0.88, "mocobomb": 1.07, "mogger": 0.88, "naoya": 0.96, "nebulloid": 0.87, "nonbreath": 1.05, "nytrom": 1.03, "obsidian": 0.86, "okinawa": 1.11, "owl": 1.04, "psyker": 0.86, "ragdoller": 1.03, "rainbowking": 1.08, "ranger": 1.15, "reaper": 0.82, "reguard": 1.09, "rewinder": 1.06, "saber": 0.92, "sans": 0.85, "shadow": 1.07, "shironi": 0.91, "shockworld": 0.9, "slasher": 0.96, "soul_master": 1.09, "sukuna": 1.05, "tokyo_madness": 0.94, "toxic": 0.94, "trapper": 1.03, "trickster": 0.95, "villain": 1.04, "voltrix": 1.06, "warden": 0.96, "warigari": 1.03, "yoin": 1.07, "yokai": 0.86, "yoon_suk_yeol": 0.91, "yoru": 1.06, "yuta": 1.04, "zeropang": 0.84, "zeropang_summon": 0.84, "infinity_drone": 1.07}
