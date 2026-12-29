# ======================= V127: 경기장 바닥 3D 그림 (tools/render_floors.py) =======================
_FL_MODE = {"knockout": "plaza", "gemgrab": "mine", "hotzone": "tech", "heist": "vault", "yujunball": "pitch"}
_FL_WALL = {        # 레이드 · 서바이벌 전용 벽 색: 바닥 둘(그림이 없을 때만 씀), 윗면, 앞면, 모서리
    "forest": ((14, 30, 22), (17, 35, 25), (82, 74, 58), (42, 38, 30), (150, 176, 120)),
    "lava": ((28, 18, 18), (34, 22, 20), (92, 62, 58), (48, 30, 30), (255, 150, 90)),
    "palace": ((30, 20, 48), (36, 24, 56), (120, 92, 150), (62, 44, 84), (255, 214, 130)),
    "grave": ((18, 22, 32), (22, 26, 38), (84, 92, 112), (42, 46, 60), (170, 190, 230)),
    "sea": ((12, 34, 44), (15, 40, 50), (70, 120, 128), (34, 62, 70), (160, 230, 230)),
    "tower": ((22, 18, 40), (26, 22, 46), (128, 100, 62), (66, 50, 34), (255, 220, 140)),
}
_FL_BOSS = {"golem": "lava", "queen": "palace", "lord": "grave", "kraken": "sea", "clock": "tower"}
_FL = {}


def _fl_img(n):
    """바닥 그림. 메모리를 아끼려고 최근 두 장만 들고 있음"""
    if n in _FL:
        _FL[n] = _FL.pop(n)
        return _FL[n]
    try:
        im = pygame.image.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "bg", "f_%s.jpg" % n)).convert()
        im.fill((212, 212, 216), special_flags=pygame.BLEND_RGB_MULT)
        if n == "pitch":                                                         # 잔디 줄무늬
            for x in range(0, MAP_W, 4):
                im.fill((4, 12, 5), (x * TILE, 0, TILE * 2, MAP_H * TILE), special_flags=pygame.BLEND_RGB_ADD)
    except Exception:
        im = None
    while len(_FL) >= 2:
        _FL.pop(next(iter(_FL)))
    _FL[n] = im
    return im


def _fl_of(g):
    return _fl_img(g.__dict__.get("floor") or _FL_MODE.get(g.mode, "ruins"))


def _fl_set(w, n):
    """이 경기장의 바닥을 바꿈 (그림만. 판정과 무관)"""
    g = getattr(w, "grid", None)
    if g is not None and g.__dict__.get("floor") != n:
        g.floor = n
        try:
            g._bake()
        except Exception:
            pass


_fl_draw_prev = World.draw


def _fl_draw(self, *a, **k):
    r = self.__dict__.get("_rd")
    if r is not None:
        _fl_set(self, "forest" if self.__dict__.get("_sv") else _FL_BOSS.get(r["kind"], "plaza"))
    return _fl_draw_prev(self, *a, **k)


World.draw = _fl_draw
_MAP_THEME[None] = ((26, 21, 17), (31, 25, 20), (124, 100, 74), (66, 52, 38), (240, 208, 150))          # 섬멸전: 모래 유적 벽
