# ======================= V133: 겉모습 — 별가루로 사서 모든 캐릭터에 입히는 색. 그리기 전용, 온라인 상대에게도 보임 =======================
_SN = {
    # id: (이름, 값, 테두리 색). 온라인으로는 순서 번호만 보냄 → 뒤에만 더할 것
    "none": ("기본", 0, (120, 130, 160)),
    "ice": ("얼음", 250, (190, 240, 255)),
    "candy": ("솜사탕", 250, (255, 190, 230)),
    "stone": ("석상", 300, (170, 176, 190)),
    "lava": ("용암", 400, (255, 130, 40)),
    "shadow": ("그림자", 400, (150, 90, 255)),
    "neon": ("네온", 500, (60, 255, 220)),
    "gold": ("황금", 700, (255, 236, 150)),
    "holo": ("무지개 빛", 900, (255, 255, 255)),
}
_SN_ID = list(_SN)
_SN_G = {                   # 위 → 아래로 곱하는 색, 더하는 색, 밝기 유지(회색으로 바꾸지 않음)
    "ice": (((235, 250, 255), (110, 185, 255)), (26, 44, 66), False),
    "candy": (((255, 170, 220), (150, 205, 255)), (56, 40, 60), False),
    "stone": (((200, 204, 214), (140, 146, 160)), (14, 14, 18), False),
    "lava": (((90, 40, 40), (255, 130, 40)), (40, 6, 0), False),
    "shadow": (((80, 60, 130), (30, 24, 60)), (10, 4, 26), False),
    "neon": (((70, 80, 120), (40, 46, 84)), (4, 8, 20), False),
    "gold": (((255, 226, 120), (232, 160, 40)), (62, 40, 4), False),
}
_SN_C, _SN_ROW = {}, {}


def _sn_data():
    d = _mi_data()
    d.setdefault("sown", ["none"])
    d.setdefault("suse", "none")
    return d


def _sn_no():
    k = _sn_data()["suse"]
    return _SN_ID.index(k) if k in _SN else 0


def _sn_grad(w, h, cols):
    """위에서 아래로 바뀌는 색 판"""
    s = pygame.Surface((1, len(cols)))
    for i, c in enumerate(cols):
        s.set_at((0, i), c)
    return pygame.transform.smoothscale(s, (w, h))


def _sn_make(im, k, ph=0):
    """그림 하나를 겉모습 k 로 다시 칠함 (테두리 자리로 사방 4칸씩 커짐)"""
    P = 4
    w, h = im.get_size()
    out = pygame.Surface((w + P * 2, h + P * 2), pygame.SRCALPHA)
    if k == "holo":
        b = im.copy()
        R = [pygame.Color(0) for _ in range(9)]
        for i, c in enumerate(R):
            c.hsva = ((i * 45 + ph * 45) % 360, 42, 100, 100)
        b.blit(_sn_grad(w, h, R), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        b.fill((30, 30, 36), special_flags=pygame.BLEND_RGB_ADD)
        ed = pygame.Color(0)
        ed.hsva = (ph * 45 % 360, 45, 100, 100)
        ed = tuple(ed)[:3]
    else:
        g, add, _ = _SN_G[k]
        b = pygame.transform.grayscale(im)
        b.blit(_sn_grad(w, h, g), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        b.fill(add, special_flags=pygame.BLEND_RGB_ADD)
        ed = _SN[k][2]
    m = pygame.mask.from_surface(im, 110)
    wd = 3 if k in ("neon", "lava", "shadow", "holo") else 2
    line = m.to_surface(setcolor=ed + (255,), unsetcolor=(0, 0, 0, 0))
    for i in range(8):
        a = i * math.pi / 4
        out.blit(line, (P + round(math.cos(a) * wd), P + round(math.sin(a) * wd)))
    out.blit(b, (P, P))
    return out


def _sn_img(im, key, k, now=0.0):
    ph = int(now * 5) % 8 if k == "holo" else 0
    q = (key, k, ph)
    r = _SN_C.get(q)
    if r is None:
        if len(_SN_C) > 700:
            _SN_C.clear()
        try:
            r = _sn_make(im, k, ph)
        except Exception:
            r = im
        _SN_C[q] = r
    return r


def _sn_of(p):
    """이 선수가 입은 겉모습 (사람만)"""
    if not p.is_human or not TOUCHUI.in_match:
        return None
    w = p.world
    if p is w._find_me():
        k = _sn_data()["suse"]
    elif p is _tr_mate(w):
        n = NETPLAY.OPP_COS[2] if len(NETPLAY.OPP_COS) > 2 else 0
        k = _SN_ID[n] if n < len(_SN_ID) else "none"
    else:
        return None
    return k if k in _SN and k != "none" else None


_SN_CUR = [None, 0.0]
_sn_anim_prev, _sn_draw_prev = _anim, Player.draw


def _anim(arch, h, flip=False, pose="", flash=False):
    im = _sn_anim_prev(arch, h, flip, pose, flash)
    if _SN_CUR[0] is None or im is None:
        return im
    return _sn_img(im, (arch, h, flip, pose, flash), _SN_CUR[0], _SN_CUR[1])


def _sn_pdraw(self, surf, *a, **k):
    s = None
    try:
        s = _sn_of(self)
    except Exception:
        pass
    if s is None or "_rdk" in self.__dict__:
        return _sn_draw_prev(self, surf, *a, **k)
    if self.archetype not in _HERO_FX and self.alive and self.world.time >= getattr(self, "bs_stealth_until", 0.0):      # 글자 원 캐릭터는 둘레에 빛 고리
        for i in range(3):
            c = _SN[s][2]
            if s == "holo":
                c = pygame.Color(0)
                c.hsva = ((self.world.time * 120 + i * 60) % 360, 60, 100, 100)
            pygame.draw.circle(surf, c, self.pos, int(self.radius + 5 + i * 5 + 2 * math.sin(self.world.time * 5 + i)), 3)
    _SN_CUR[0], _SN_CUR[1] = s, self.world.time
    try:
        return _sn_draw_prev(self, surf, *a, **k)
    finally:
        _SN_CUR[0] = None


Player.draw = _sn_pdraw


def _sn_face():
    """가게 미리 보기에 세울 캐릭터: 가장 숙련도 높은 3D 캐릭터"""
    L = sorted(_pg_load().get("xp", {}).items(), key=lambda v: -v[1])
    return next((a for a, _ in L if a in _HERO_FX), "samul")


def _sn_preview(sc, k, r, now):
    a = _SN_ROW.setdefault("a", _sn_face())
    im = _hero(a, 150)
    if im is not None:
        im = _sn_img(im, ("shop", a), k, now)
        sc.blit(im, im.get_rect(midbottom=(r.centerx, r.y + 170)))


_sn_mi_prev = _mi_screen


def _mi_screen(screen, font):
    _SN_ROW.clear()
    return _sn_mi_prev(screen, font)


_sn_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _sn_pgclean_prev(s)
    m = s.get("mi") if isinstance(s.get("mi"), dict) else {}
    own = ["none"] + [k for k in (m.get("sown") if isinstance(m.get("sown"), list) else []) if isinstance(k, str) and k in _SN and k != "none"]
    out["mi"]["sown"] = list(dict.fromkeys(own))
    out["mi"]["suse"] = m.get("suse") if m.get("suse") in own else "none"
    return out
