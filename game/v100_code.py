# ======================= V100: 라운드 청소 · 소환수 상한 · 픽/밴 카드 =======================
_V100_WIPE = ("bl_skels", "dc_skels", "dc_zones", "toxic_mushrooms", "warden_inks", "infinity_drones", "perfect_face_zones", "perfect_face_clones",
              "charger_barriers", "madness_speakers", "bs_zones", "ob_trail", "dg_smoke", "ld_lines", "mc_bars", "bd_spots", "km_husk", "hazards")
_V100_SUM = ("zeropang_summon", "infinity_drone")
_v100_rr_prev = World.reset_round_state


def _v100_bury(w, dead):
    """죽은 소환수를 목록에서 뺌. 객체는 들고 있어서 메모리 번호가 다시 쓰이지 않음 (번호를 키로 쓰는 효과가 온라인에서 어긋나지 않게)"""
    w.__dict__.setdefault("_v100_grave", []).extend(dead)
    ids = {id(p) for p in dead}
    w.players = [p for p in w.players if id(p) not in ids]


def _v100_reset(self, *a, **k):
    r = _v100_rr_prev(self, *a, **k)
    for n in _V100_WIPE:                # 지난 라운드의 장판·함정·소환물이 새 라운드에 남아 때리던 것
        v = self.__dict__.get(n)
        if isinstance(v, (list, dict, set)):
            setattr(self, n, type(v)())
    for p in self.__dict__.get("players", ()):
        if p.__dict__.get("bm_zones"):
            p.bm_zones = []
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
