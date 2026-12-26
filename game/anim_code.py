# ── 3D 캐릭터 애니메이션 · 발사/착탄 이펙트 ──
_ANIM_IMG = {}
_GLOW = {}
_HERO_FX = {"ranger": (120, 255, 170), "tank": (120, 170, 255), "assassin": (255, 70, 150), "medic": (110, 255, 210),
            "grenadier": (255, 160, 60), "guardian": (255, 220, 90), "artillery": (255, 120, 60), "vanguard": (255, 90, 70),
            "trapper": (190, 230, 90), "storm": (110, 190, 255),
            "scout": (255, 190, 80), "bruiser": (255, 80, 60), "toxic": (130, 255, 80), "frost": (150, 225, 255),
            "warden": (190, 205, 240), "ember": (255, 110, 30), "zeropang": (60, 255, 230), "voltrix": (255, 235, 70),
            "mocobomb": (255, 150, 200), "crashno": (190, 130, 255)}


# 공격 그림에서 몸이 앞뒤로 쏠린 만큼 (렌더 단위). 그릴 때 빼서 제자리에 고정
_ATK_LEAN = {'ranger': (0.12, -0.25, -0.09), 'tank': (-0.27, 0.49, 0.2), 'assassin': (0.02, 0.54, 0.24), 'medic': (-0.14, 0.31, 0.08), 'grenadier': (-0.37, 0.41, 0.32), 'guardian': (-0.25, 0.43, 0.25), 'artillery': (0.14, -0.55, -0.22), 'vanguard': (-0.32, 0.54, 0.34), 'trapper': (-0.22, 0.34, 0.14), 'storm': (-0.11, -0.09, 0.29), 'scout': (0.14, -0.18, -0.02), 'bruiser': (-0.27, 0.51, 0.24), 'toxic': (-0.32, 0.36, 0.27), 'frost': (-0.2, 0.38, 0.14), 'warden': (-0.22, 0.44, 0.28), 'ember': (-0.12, 0.25, 0.18), 'zeropang': (-0.04, 0.67, 0.34), 'voltrix': (-0.2, 0.31, 0.11), 'mocobomb': (-0.06, 0.14, 0.12), 'crashno': (-0.44, 0.62, 0.48)}

_ANIM_POSES = ("", "_i1", "_i2", "_i3", "_w0", "_w1", "_w2", "_w3", "_w4", "_w5", "_a0", "_a1", "_a2")
_ANIM_BASE = {}          # (캐릭터, 키) → {동작: 줄인 그림}, 발끝 위치


def _anim_load(arch, h):
    """한 캐릭터의 동작 그림 전부를 한 번에 (크기는 서 있는 몸 높이 기준)"""
    k = (arch, h)
    if k not in _ANIM_BASE:
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "hero")
        frames, foot = {}, 0
        try:
            sc = None
            for p in _ANIM_POSES:
                src = pygame.image.load(os.path.join(d, arch + p + ".png")).convert_alpha()
                if sc is None:
                    bb = src.get_bounding_rect(min_alpha=20)
                    sc = h / float(bb.h)
                    foot = int(bb.bottom * sc)
                frames[p] = pygame.transform.smoothscale(src, (max(1, int(src.get_width() * sc)), max(1, int(src.get_height() * sc))))
        except Exception as e:
            print("anim load fail", arch, e)
        _ANIM_BASE[k] = (frames, foot)
    return _ANIM_BASE[k]


def _anim(arch, h, flip=False, pose="", flash=False):
    k = (arch, h, flip, pose, flash)
    if k not in _ANIM_IMG:
        im = _anim_load(arch, h)[0].get(pose)
        if im is not None:
            if flip:
                im = pygame.transform.flip(im, True, False)
            if flash:
                im = im.copy()
                im.fill((150, 150, 150), special_flags=pygame.BLEND_RGB_ADD)
        _ANIM_IMG[k] = im
    return _ANIM_IMG[k]


def _glow(r, col, power=1.0):
    r = max(2, int(r))
    k = (r, col, int(power * 8))
    s = _GLOW.get(k)
    if s is None:
        s = pygame.Surface((r * 2, r * 2))
        for i in range(r, 0, -1):
            f = (1.0 - i / float(r + 1)) ** 1.6 * power
            pygame.draw.circle(s, [min(255, int(c * f * 1.5)) for c in col], (r, r), i)
        _GLOW[k] = s
    return s


def _add(surf, x, y, r, col, power=1.0):
    g = _glow(r, col, power)
    surf.blit(g, (int(x) - g.get_width() // 2, int(y) - g.get_height() // 2), special_flags=pygame.BLEND_RGB_ADD)


_SHADOW = {}


def _shadow(w):
    s = _SHADOW.get(w)
    if s is None:
        s = _SHADOW[w] = pygame.Surface((w, max(4, w // 3)), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (0, 0, 0, 90), s.get_rect())
    return s


def _fx_add(world, kind, x, y, col, dur, dx=1.0, dy=0.0, r=10):
    fx = world.__dict__.setdefault("_bs_fx", [])
    fx.append((kind, x, y, col, world.time, dur, dx, dy, r))
    del fx[:-60]


def _fx_draw(world, surf):
    now = world.time
    fx = world.__dict__.get("_bs_fx")
    if not fx or world.__dict__.get("_bs_fx_t") == now:
        return
    world._bs_fx_t = now
    keep = []
    for f in fx:
        kind, x, y, col, t0, dur, dx, dy, r = f
        k = (now - t0) / dur
        if not 0 <= k < 1:
            continue
        keep.append(f)
        if kind == "dust":
            rr = int(r * (0.5 + k))
            d = _shadow(rr * 2)
            surf.blit(d, (x - rr, y - d.get_height() // 2 - k * 6))
        elif kind == "muzzle":
            _add(surf, x, y, r * (1.9 - k), col, 1.0 - k * 0.6)
            px, py = -dy, dx
            n = 1.0 - k
            for a, l in ((0.0, 2.3), (0.55, 1.5), (-0.55, 1.5)):
                ex = x + (dx + px * a) * r * l * (0.6 + k)
                ey = y + (dy + py * a) * r * l * (0.6 + k)
                pygame.draw.line(surf, col, (x, y), (ex, ey), max(1, int(r * 0.35 * n)))
            pygame.draw.circle(surf, (255, 255, 240), (int(x), int(y)), max(1, int(r * 0.55 * n)))
        else:  # hit: 링 + 파편
            _add(surf, x, y, r * (1.2 + k), col, 0.9 * (1 - k))
            pygame.draw.circle(surf, col, (int(x), int(y)), int(r * (0.5 + 1.8 * k)), max(1, int(4 * (1 - k))))
            for i in range(6):
                a = i * 1.047 + (x + y) % 1.0
                c, s_ = math.cos(a), math.sin(a)
                d0, d1 = r * (0.6 + 2.0 * k), r * (1.1 + 2.3 * k)
                pygame.draw.line(surf, (255, 250, 230), (x + c * d0, y + s_ * d0), (x + c * d1, y + s_ * d1), max(1, int(3 * (1 - k))))
    fx[:] = keep


_P_draw_under = _P_draw_flat


def _bs_draw_anim(self, surf):
    arch = self.archetype
    if arch not in _HERO_FX:
        _P_draw_under(self, surf)
        _fx_draw(self.world, surf)
        return
    if getattr(self, "_portrait", False):
        big = _anim(arch, 320)
        if big is not None:
            surf.blit(big, big.get_rect(center=(int(self.pos.x), int(self.pos.y))))
            return
    _P_draw_under(self, surf)
    try:
        now = self.world.time
        x, y, rad = self.pos.x, self.pos.y, self.radius
        if not self.alive or now < getattr(self, "bs_stealth_until", 0.0):
            _fx_draw(self.world, surf)
            return
        lp = getattr(self, "_lp", None)
        step = math.hypot(x - lp[0], y - lp[1]) if lp else 0.0
        if 0.35 < step < 60:
            self._mv_until = now + 0.12
            old = getattr(self, "_walk", 0.0)
            self._walk = old + step
            if int(old / 34) != int(self._walk / 34):          # 발 디딜 때 먼지 + 내 발소리
                _fx_add(self.world, "dust", x, y + rad * 1.5, (0, 0, 0), 0.3, r=int(rad * 0.45))
                if getattr(self.world, "human", None) is self:
                    _sfx("step", 0.22, None, None, 0.2)
            d = x - lp[0]
            if abs(d) > 0.3:
                self._face_l = d < 0
        self._lp = (x, y)
        atk = now - getattr(self, "_atk_t", -9.0)
        rx = ry = 0.0
        if 0 <= atk < 0.34:                       # 준비 → 타격 → 마무리
            pose = "_a0" if atk < 0.07 else ("_a1" if atk < 0.21 else "_a2")
            ax, ay = getattr(self, "_atk_d", (1.0, 0.0))
            self._face_l = ax < 0
        elif now < getattr(self, "_mv_until", 0.0):
            pose = "_w%d" % (int(getattr(self, "_walk", 0.0) / 12) % 6)
        else:                                      # 대기: 캐릭터마다 다른 버릇
            i = int(now * 4.5 + (self.team * 3 + len(arch))) % 8
            pose = ("", "_i1", "_i2", "_i3", "", "", "", "")[i]
        hp = self.hp
        if hp < getattr(self, "_lhp", hp) - 1:
            self._hurt = now + 0.09
        self._lhp = hp
        flip = getattr(self, "_face_l", self.team == 1)
        hh = max(24, int(rad * 3.2))
        im = _anim(arch, hh, flip, pose, now < getattr(self, "_hurt", 0.0))
        if im is not None:
            if pose[:2] == "_a":
                lean = _ATK_LEAN[arch][int(pose[2])] * hh / 3.4
                rx += lean if flip else -lean
            sh = _shadow(int(rad * 2.3))
            surf.blit(sh, (x - sh.get_width() // 2, y + rad * 1.6 - sh.get_height() * 0.7))
            at = (int(x + rx - im.get_width() / 2), int(y + rad * 1.6 + ry - _anim_load(arch, hh)[1]))
            g = self.world.grid
            if self.is_human and g.world_to_grid(self.pos) in g.bushes:          # 덤불 속이면 반투명
                im = im.copy()
                im.set_alpha(150)
            surf.blit(im, at)
        _fx_draw(self.world, surf)
    except Exception as e:
        print("anim fail", e)


Player.draw = _bs_draw_anim


def _mark_attack(p, aim_dir, muzzle=True):
    d = vec2(aim_dir) if aim_dir is not None else vec2(1, 0)
    d = d.normalize() if d.length_squared() > 1e-6 else vec2(1, 0)
    p._atk_t = p.world.time
    p._atk_d = (d.x, d.y)
    if muzzle:
        _fx_add(p.world, "muzzle", p.pos.x + d.x * p.radius * 1.7, p.pos.y + d.y * p.radius * 1.7,
                _HERO_FX[p.archetype], 0.13, d.x, d.y, max(7, int(p.radius * 0.7)))


_P_fire_anim = Player.fire


def _bs_fire_anim(self, t, aim_dir):
    nf = self.next_fire
    _P_fire_anim(self, t, aim_dir)
    try:
        if self.next_fire != nf and self.alive and self.archetype in _HERO_FX:
            _mark_attack(self, aim_dir)
    except Exception as e:
        print("fire fx fail", e)


Player.fire = _bs_fire_anim


def _anim_cast(prev):
    def cast(self, *a, **k):
        r = prev(self, *a, **k)
        try:
            if r is not False and self.alive and self.archetype in _HERO_FX:
                d = getattr(self, "_aim_d", None) or self.vel
                _mark_attack(self, d, False)
                _fx_add(self.world, "hit", self.pos.x, self.pos.y, _HERO_FX[self.archetype], 0.3, r=int(self.radius * 1.2))
        except Exception as e:
            print("cast fx fail", e)
        return r
    return cast


Player.cast_skill_q = _anim_cast(Player.cast_skill_q)
Player.cast_skill_e = _anim_cast(Player.cast_skill_e)

_B_draw_anim = Bullet.draw


def _bs_bdraw_anim(self, surf, *a):
    o = self.owner
    col = _HERO_FX.get(getattr(o, "archetype", None))
    if col is None or not self.alive:
        return _B_draw_anim(self, surf, *a)
    try:
        x, y, r = self.pos.x, self.pos.y, max(5, self.radius)
        dim = 0.45 if o.archetype == "storm" else 1.0          # 탄이 여러 발인 캐릭터는 덜 번지게
        v = self.vel
        sp = v.length()
        if sp > 1:
            dx, dy = v.x / sp, v.y / sp
            far = math.hypot(x - self.origin.x, y - self.origin.y)
            for i in range(5, 0, -1):
                back = min(far, i * r * 1.15)
                _add(surf, x - dx * back, y - dy * back, r * (1.5 - i * 0.18), col, (0.75 - i * 0.11) * dim)
        _add(surf, x, y, r * 2.4, col, 0.85 * dim)
        res = _B_draw_anim(self, surf, *a)
        pygame.draw.circle(surf, (255, 255, 245), (int(x), int(y)), max(2, int(r * 0.4)))
        return res
    except Exception:
        return _B_draw_anim(self, surf, *a)


Bullet.draw = _bs_bdraw_anim
_B_update_anim = Bullet.update


def _bs_bupdate_anim(self, dt, grid, players):
    was = self.alive
    _B_update_anim(self, dt, grid, players)
    if was and not self.alive:
        o = self.owner
        col = _HERO_FX.get(getattr(o, "archetype", None))
        w = getattr(o, "world", None)
        if col is not None and w is not None:
            _fx_add(w, "hit", self.pos.x, self.pos.y, col, 0.22, r=max(8, int(self.radius * 1.6)))


Bullet.update = _bs_bupdate_anim



_P_create_anim = World.create_player


def _bs_create_anim(self, *a, **k):
    p = _P_create_anim(self, *a, **k)
    try:
        if p is not None and p.archetype in _HERO_FX:            # 경기 시작 때 미리 불러와서 싸우다 안 끊기게
            _anim_load(p.archetype, max(24, int(p.radius * 3.2)))
    except Exception:
        pass
    return p


World.create_player = _bs_create_anim

