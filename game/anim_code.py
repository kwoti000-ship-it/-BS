# ── 3D 캐릭터 애니메이션 · 발사/착탄 이펙트 ──
_ANIM_IMG = {}
_HERO_FX = {"ranger": (120, 255, 170), "tank": (120, 170, 255), "assassin": (255, 70, 150), "medic": (110, 255, 210),
            "grenadier": (255, 160, 60), "guardian": (255, 220, 90), "artillery": (255, 120, 60), "vanguard": (255, 90, 70),
            "trapper": (190, 230, 90), "storm": (110, 190, 255),
            "scout": (255, 190, 80), "bruiser": (255, 80, 60), "toxic": (130, 255, 80), "frost": (150, 225, 255),
            "warden": (190, 205, 240), "ember": (255, 110, 30), "zeropang": (60, 255, 230), "voltrix": (255, 235, 70),
            "mocobomb": (255, 150, 200), "crashno": (190, 130, 255),
            "reaper": (255, 70, 90), "yokai": (255, 150, 70), "trickster": (200, 120, 255), "alea": (255, 205, 70), "akani": (255, 90, 60), "aoni": (80, 190, 255), "shironi": (205, 235, 255), "midorini": (120, 235, 90), "soul_master": (80, 240, 210), "magma": (255, 130, 30)}


# 공격 그림에서 몸이 앞뒤로 쏠린 만큼 (렌더 단위). 그릴 때 빼서 제자리에 고정
_ATK_LEAN = {'ranger': (0.12, -0.25, -0.09), 'tank': (-0.27, 0.49, 0.2), 'assassin': (0.02, 0.54, 0.24), 'medic': (-0.14, 0.31, 0.08), 'grenadier': (-0.37, 0.41, 0.32), 'guardian': (-0.25, 0.43, 0.25), 'artillery': (0.14, -0.55, -0.22), 'vanguard': (-0.32, 0.54, 0.34), 'trapper': (-0.22, 0.34, 0.14), 'storm': (-0.11, -0.09, 0.29), 'scout': (0.14, -0.18, -0.02), 'bruiser': (-0.27, 0.51, 0.24), 'toxic': (-0.32, 0.36, 0.27), 'frost': (-0.2, 0.38, 0.14), 'warden': (-0.22, 0.44, 0.28), 'ember': (-0.12, 0.25, 0.18), 'zeropang': (-0.04, 0.67, 0.34), 'voltrix': (-0.2, 0.31, 0.11), 'mocobomb': (-0.06, 0.14, 0.12), 'crashno': (-0.44, 0.62, 0.48), 'reaper': (-0.43, 0.56, 0.34), 'yokai': (-0.19, 0.36, 0.11), 'trickster': (-0.28, 0.34, 0.06), 'alea': (-0.18, 0.34, 0.14), 'akani': (-0.39, 0.61, 0.43), 'aoni': (-0.26, 0.55, 0.29), 'shironi': (-0.21, 0.38, 0.11), 'midorini': (-0.27, 0.34, 0.18), 'soul_master': (-0.19, 0.34, 0.11), 'magma': (-0.26, 0.5, 0.32)}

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
                    size = (max(1, int(src.get_width() * sc)), max(1, int(src.get_height() * sc)))      # 움직임 그림은 용량 때문에 작게 저장돼 있음 → 기본 그림 크기에 맞춤
                frames[p] = pygame.transform.smoothscale(src, size)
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


def _cast_draw(surf, p):
    """스킬: 발밑에 크게 퍼지는 고리와 솟는 파편 (캐릭터 뒤에 그림)"""
    k = (p.world.time - getattr(p, "_cast_t", -9.0)) / 0.45
    if not 0 <= k < 1:
        return
    col = _HERO_FX[p.archetype]
    x, y, r = p.pos.x, p.pos.y, p.radius * 1.25
    R = r * (0.7 + 2.3 * (1.0 - (1.0 - k) ** 3))
    rect = pygame.Rect(0, 0, int(R * 2), int(R * 1.1))
    rect.center = (int(x), int(y + r * 0.9))
    w = max(1, int(6 * (1 - k)))
    pygame.draw.ellipse(surf, (40, 24, 44), rect.inflate(4, 3), w + 2)
    pygame.draw.ellipse(surf, col, rect, w)
    for i in range(8):
        a = i * 0.785
        px, py = x + math.cos(a) * R, y + r * 0.9 + math.sin(a) * 0.55 * R
        h = r * (1.3 - k) * (1.0 if i % 2 else 0.65)
        tri = [(px - 4 * (1 - k), py), (px, py - h * 1.4), (px + 4 * (1 - k), py)]
        pygame.draw.polygon(surf, col, tri)
        pygame.draw.polygon(surf, (255, 250, 235), tri, 1)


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
        elif kind == "muzzle":                       # 평타: 작고 짧은 섬광
            px, py = -dy, dx
            L, W = r * (1.1 - k * 0.5), r * 0.42 * (1.0 - k)
            pts = [(x + px * W, y + py * W), (x + dx * L, y + dy * L), (x - px * W, y - py * W), (x - dx * W * 0.6, y - dy * W * 0.6)]
            pygame.draw.polygon(surf, col, pts)
            pygame.draw.polygon(surf, (40, 24, 44), pts, 1)
            pygame.draw.circle(surf, (255, 250, 225), (int(x), int(y)), max(1, int(W * 0.7)))
        elif kind == "hit":                          # 착탄: 작은 파편
            for i in range(4):
                a = i * 1.571 + 0.785 + (x % 1.0)
                c, s_ = math.cos(a), math.sin(a)
                d0, d1 = r * (0.3 + 1.1 * k), r * (0.8 + 1.2 * k)
                pygame.draw.line(surf, col, (x + c * d0, y + s_ * d0), (x + c * d1, y + s_ * d1), max(1, int(3 * (1 - k))))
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
        dur = getattr(self, "_atk_len", 0.14)
        if 0 <= atk < dur:
            k = atk / dur
            if getattr(self, "_atk_skill", False):      # 스킬: 준비를 길게 끌고 크게 타격
                pose = "_a0" if k < 0.32 else ("_a1" if k < 0.74 else "_a2")
            else:                                       # 평타: 준비 없이 톡 치고 바로 복귀
                pose = "_a1" if k < 0.45 else "_a2"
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
                if getattr(self, "_atk_skill", False) and pose == "_a1":      # 스킬 타격 순간만 살짝 커짐
                    im = pygame.transform.smoothscale(im, (int(im.get_width() * 1.14), int(im.get_height() * 1.14)))
                    ry += im.get_height() * 0.04
            _cast_draw(surf, self)
            sh = _shadow(int(rad * 2.3))
            surf.blit(sh, (x - sh.get_width() // 2, y + rad * 1.6 - sh.get_height() * 0.7))
            foot = _anim_load(arch, hh)[1] * im.get_height() / max(1, _anim(arch, hh, False, "").get_height() if pose[:2] != "_a" else _anim(arch, hh, False, pose).get_height())
            at = (int(x + rx - im.get_width() / 2), int(y + rad * 1.6 + ry - foot))
            g = self.world.grid
            if self.is_human and g.world_to_grid(self.pos) in g.bushes:          # 덤불 속이면 반투명
                im = im.copy()
                im.set_alpha(150)
            surf.blit(im, at)
        _fx_draw(self.world, surf)
    except Exception as e:
        print("anim fail", e)


Player.draw = _bs_draw_anim


def _mark_attack(p, aim_dir, skill=False):
    d = vec2(aim_dir) if aim_dir is not None else vec2(1, 0)
    d = d.normalize() if d.length_squared() > 1e-6 else vec2(1, 0)
    now = p.world.time
    if not skill and getattr(p, "_atk_skill", False) and now - getattr(p, "_atk_t", -9.0) < getattr(p, "_atk_len", 0.0):
        return                                   # 스킬 동작 중에는 평타가 끊지 않음
    p._atk_t = now
    p._atk_d = (d.x, d.y)
    p._atk_skill = skill
    gap = max(0.05, getattr(p, "next_fire", now) - now)
    p._atk_len = 0.55 if skill else min(0.15, max(0.07, gap * 0.45))
    col = _HERO_FX[p.archetype]
    if skill:
        p._cast_t = now
    else:
        _fx_add(p.world, "muzzle", p.pos.x + d.x * p.radius * 1.55, p.pos.y + d.y * p.radius * 1.55,
                col, 0.07, d.x, d.y, max(6, int(p.radius * 0.6)))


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
                _mark_attack(self, getattr(self, "_aim_d", None) or self.vel, True)
        except Exception as e:
            print("cast fx fail", e)
        return r
    return cast


Player.cast_skill_q = _anim_cast(Player.cast_skill_q)
Player.cast_skill_e = _anim_cast(Player.cast_skill_e)

# ── 탄: 캐릭터별 모양 (번짐 없이 외곽선 그림) ──
_SHOT_KIND = {"ranger": "bullet", "tank": "wave", "assassin": "dagger", "medic": "syringe", "grenadier": "bomb",
              "guardian": "wave", "artillery": "shell", "vanguard": "axe", "trapper": "gear", "storm": "bolt",
              "scout": "bullet", "bruiser": "glove", "toxic": "flask", "frost": "shard", "warden": "shell",
              "ember": "flame", "zeropang": "claw", "voltrix": "bolt", "mocobomb": "bomb", "crashno": "wave",
              "reaper": "axe", "yokai": "flame", "trickster": "shard", "alea": "gear", "akani": "wave", "aoni": "glove",
              "shironi": "shard", "midorini": "flask", "soul_master": "bolt", "magma": "flame"}

# ── 3D 2차분 56명 (tools/heroes2.py) ──
_HERO_FX.update({"kite": (130, 210, 255), "samul": (255, 190, 80), "baduk": (170, 200, 255), "grabber": (255, 170, 60), "nebulloid": (200, 120, 255), "psyker": (225, 110, 255), "rewinder": (255, 90, 70), "bunnyhop": (255, 150, 190), "sacrifice": (255, 60, 90), "shockworld": (90, 220, 255), "nytrom": (255, 110, 50), "despair": (130, 110, 240), "chunram": (110, 190, 255), "reguard": (80, 230, 255), "okinawa": (80, 220, 235), "perfect_face": (235, 225, 255), "infinity_detector": (90, 255, 220), "mogger": (255, 200, 70), "oblivion": (170, 110, 255), "red_dragon_apocalypse": (255, 90, 40), "cheater": (80, 255, 130), "nebula": (255, 160, 235), "warigari": (255, 80, 180), "marionettist": (220, 60, 120), "sheep_eat_human": (245, 240, 250), "corrupted_toxic": (200, 100, 255), "coco": (190, 120, 80), "inferno": (255, 130, 30), "charger": (230, 150, 90), "yoin": (200, 205, 225), "full_rage": (255, 60, 120), "tokyo_madness": (255, 80, 170), "villain": (255, 50, 80), "alphamale": (255, 190, 140), "shield_counter": (255, 140, 60), "death_creator": (120, 255, 160), "hitman": (220, 220, 235), "avantgarde": (255, 90, 130), "eclipse": (255, 200, 80), "slasher": (230, 80, 70), "ragdoller": (240, 190, 110), "nonbreath": (255, 220, 110), "bibimmyeon": (255, 110, 60), "memory_patcher": (90, 255, 170), "saptipus": (200, 160, 100), "marcus": (235, 225, 200), "excusemesir": (100, 150, 240), "void_worm": (130, 255, 205), "lane_devil": (255, 80, 110), "greek_gifter": (240, 205, 120), "obsidian": (255, 140, 60), "bad_idol": (255, 60, 100), "chaos_rand": (255, 210, 60), "death_deal": (255, 190, 90), "dragunov": (200, 210, 150), "kimoi": (250, 235, 90), "hunter": (190, 230, 90), "worms": (255, 150, 150), "owl": (230, 190, 120)})
_ATK_LEAN.update({'kite': (-0.25, 0.4, 0.2), 'samul': (-0.2, 0.42, 0.18), 'baduk': (-0.25, 0.4, 0.2), 'grabber': (-0.3, 0.35, 0.25), 'nebulloid': (-0.2, 0.33, 0.1), 'psyker': (-0.21, 0.36, 0.11), 'rewinder': (-0.37, 0.43, 0.31), 'bunnyhop': (-0.39, 0.46, 0.34), 'sacrifice': (-0.31, 0.46, 0.27), 'shockworld': (-0.25, 0.51, 0.26), 'nytrom': (0.11, -0.24, -0.09), 'despair': (-0.23, 0.39, 0.12), 'chunram': (-0.41, 0.62, 0.36), 'reguard': (-0.23, 0.47, 0.24), 'okinawa': (-0.33, 0.5, 0.29), 'perfect_face': (-0.21, 0.36, 0.11), 'infinity_detector': (0.12, -0.26, -0.1), 'mogger': (-0.31, 0.62, 0.32), 'oblivion': (-0.18, 0.31, 0.09), 'red_dragon_apocalypse': (-0.25, 0.51, 0.26), 'cheater': (0.11, -0.24, -0.09), 'nebula': (-0.23, 0.39, 0.12), 'warigari': (0.13, -0.28, -0.1), 'marionettist': (-0.18, 0.31, 0.09), 'sheep_eat_human': (-0.25, 0.51, 0.26), 'corrupted_toxic': (-0.35, 0.4, 0.29), 'coco': (-0.37, 0.43, 0.31), 'inferno': (-0.24, 0.41, 0.12), 'charger': (-0.23, 0.47, 0.24), 'yoin': (0.11, -0.23, -0.08), 'full_rage': (0.11, -0.24, -0.09), 'tokyo_madness': (-0.22, 0.31, 0.09), 'villain': (-0.24, 0.41, 0.12), 'alphamale': (-0.23, 0.47, 0.24), 'shield_counter': (-0.33, 0.5, 0.29), 'death_creator': (-0.21, 0.36, 0.11), 'hitman': (0.12, -0.26, -0.1), 'avantgarde': (-0.41, 0.62, 0.36), 'eclipse': (-0.31, 0.46, 0.27), 'slasher': (-0.32, 0.38, 0.27), 'ragdoller': (-0.35, 0.4, 0.29), 'nonbreath': (-0.22, 0.31, 0.09), 'bibimmyeon': (-0.41, 0.62, 0.36), 'memory_patcher': (0.1, -0.21, -0.08), 'saptipus': (-0.33, 0.5, 0.29), 'marcus': (-0.35, 0.4, 0.29), 'excusemesir': (-0.38, 0.58, 0.34), 'void_worm': (-0.24, 0.41, 0.12), 'lane_devil': (-0.31, 0.46, 0.27), 'greek_gifter': (-0.32, 0.38, 0.27), 'obsidian': (-0.27, 0.55, 0.28), 'bad_idol': (-0.22, 0.31, 0.09), 'chaos_rand': (-0.39, 0.46, 0.34), 'death_deal': (0.1, -0.21, -0.08), 'dragunov': (0.11, -0.23, -0.08), 'kimoi': (-0.21, 0.36, 0.11), 'hunter': (0.12, -0.26, -0.1), 'worms': (-0.39, 0.46, 0.34), 'owl': (-0.23, 0.47, 0.24)})
_SHOT_KIND.update({"kite": "wave", "samul": "wave", "baduk": "shell", "grabber": "gear", "nebulloid": "shard", "psyker": "shard", "rewinder": "bomb", "bunnyhop": "bomb", "sacrifice": "dagger", "shockworld": "glove", "nytrom": "bolt", "despair": "flask", "chunram": "wave", "reguard": "gear", "okinawa": "wave", "perfect_face": "shard", "infinity_detector": "bolt", "mogger": "gear", "oblivion": "flask", "red_dragon_apocalypse": "flame", "cheater": "bullet", "nebula": "shard", "warigari": "bolt", "marionettist": "dagger", "sheep_eat_human": "glove", "corrupted_toxic": "flask", "coco": "gear", "inferno": "flame", "charger": "wave", "yoin": "bullet", "full_rage": "bullet", "tokyo_madness": "wave", "villain": "bolt", "alphamale": "glove", "shield_counter": "axe", "death_creator": "dagger", "hitman": "shell", "avantgarde": "flask", "eclipse": "wave", "slasher": "axe", "ragdoller": "bomb", "nonbreath": "wave", "bibimmyeon": "flask", "memory_patcher": "bolt", "saptipus": "shell", "marcus": "dagger", "excusemesir": "shard", "void_worm": "claw", "lane_devil": "claw", "greek_gifter": "bomb", "obsidian": "shard", "bad_idol": "wave", "chaos_rand": "gear", "death_deal": "bullet", "dragunov": "shell", "kimoi": "flask", "hunter": "dagger", "worms": "claw", "owl": "claw"})
_SHOT_KIND.pop("death_creator", None); _HERO_FX.pop("death_creator", None)          # 머리·몸통·꼬리가 따로 맞는 캐릭터라 부위가 보이는 원래 그림을 씀
_SHOT_IMG = {}


def _shot_sprite(kind, col, team, r, step):
    """오른쪽을 향한 탄 그림을 4배로 그려 줄임 (step: 24방향)"""
    k = (kind, col, team, r, step)
    im = _SHOT_IMG.get(k)
    if im is not None:
        return im
    base = _SHOT_IMG.get((kind, col, team, r))
    if base is None:
        S = r * 4                                    # 4배 캔버스에서 반지름
        W = S * 6
        c = W // 2
        g = pygame.Surface((W, W), pygame.SRCALPHA)
        ink = (34, 22, 40)
        tc = {0: (60, 150, 255), 1: (255, 80, 110)}.get(team, (90, 210, 120))
        hi = tuple(min(255, v + 90) for v in col)
        lw = max(3, S // 4)
        P = lambda pts: [(c + x * S, c + y * S) for x, y in pts]

        def poly(pts, fill, line=ink):
            pygame.draw.polygon(g, fill, P(pts))
            pygame.draw.polygon(g, line, P(pts), lw)

        def disc(x, y, rr, fill, line=ink):
            pygame.draw.circle(g, fill, (c + x * S, c + y * S), rr * S)
            pygame.draw.circle(g, line, (c + x * S, c + y * S), rr * S, lw)

        # 꼬리: 팀 색 두 줄 (누구 탄인지 구분)
        for yy, x0 in ((-0.45, -2.5), (0.45, -2.1)):
            pygame.draw.line(g, tc, (c + x0 * S, c + yy * S), (c - 1.0 * S, c + yy * S), max(3, S // 5))
        if kind == "bullet":
            poly([(-1.1, -.55), (.4, -.55), (1.35, 0), (.4, .55), (-1.1, .55)], col)
            poly([(-1.1, -.55), (-.55, -.55), (-.55, .55), (-1.1, .55)], tc)
            pygame.draw.line(g, hi, P([(-.4, -.25)])[0], P([(.6, -.25)])[0], lw)
        elif kind == "dagger":
            poly([(-.3, -.42), (1.6, 0), (-.3, .42)], (225, 232, 245))
            poly([(-.55, -.75), (-.25, -.75), (-.25, .75), (-.55, .75)], col)
            poly([(-1.25, -.22), (-.55, -.22), (-.55, .22), (-1.25, .22)], tc)
        elif kind == "syringe":
            poly([(-.9, -.45), (.6, -.45), (.6, .45), (-.9, .45)], (240, 245, 250))
            poly([(-.45, -.45), (.6, -.45), (.6, .45), (-.45, .45)], col)
            pygame.draw.line(g, ink, P([(.6, 0)])[0], P([(1.55, 0)])[0], lw)
            poly([(-1.35, -.6), (-1.1, -.6), (-1.1, .6), (-1.35, .6)], tc)
        elif kind == "bomb":
            disc(0, 0, 1.0, (66, 64, 86))
            poly([(-.25, -1.3), (.25, -1.3), (.25, -.92), (-.25, -.92)], tc)
            disc(.3, -1.45, .26, (255, 190, 50))
            disc(-.35, -.35, .24, (175, 172, 200), (66, 64, 86))
            poly([(-.95, .1), (.95, .1), (.9, .42), (-.9, .42)], col)
        elif kind == "shell":
            poly([(-1.0, -.75), (.35, -.75), (1.25, -.3), (1.25, .3), (.35, .75), (-1.0, .75)], (120, 128, 150))
            poly([(-.55, -.75), (-.1, -.75), (-.1, .75), (-.55, .75)], col)
            poly([(-1.25, -.55), (-1.0, -.55), (-1.0, .55), (-1.25, .55)], tc)
        elif kind == "wave":
            arc = [(math.cos(a) * 1.35 - .35, math.sin(a) * 1.35) for a in [i * .2 - 1.2 for i in range(13)]]
            inner = [(math.cos(a) * .7 - .35, math.sin(a) * 1.0) for a in [1.2 - i * .2 for i in range(13)]]
            poly(arc + inner, col)
            pygame.draw.lines(g, hi, False, P(arc[2:-2]), lw)
        elif kind == "axe":
            poly([(-1.4, -.16), (.5, -.16), (.5, .16), (-1.4, .16)], (150, 98, 60))
            poly([(.1, -.3), (.95, -1.05), (1.35, 0), (.95, 1.05), (.1, .3)], (215, 222, 235))
            poly([(-.1, -.34), (.3, -.34), (.3, .34), (-.1, .34)], tc)
        elif kind == "gear":
            poly([(math.cos(i * math.pi / 8) * (1.25 if i % 2 == 0 else .85), math.sin(i * math.pi / 8) * (1.25 if i % 2 == 0 else .85)) for i in range(16)], (190, 198, 214))
            disc(0, 0, .5, col)
            disc(0, 0, .18, tc)
        elif kind == "bolt":
            poly([(-1.5, -.2), (-.2, -.75), (0, -.2), (1.5, -.1), (.15, .75), (-.05, .2)], col)
            pygame.draw.line(g, (255, 255, 240), P([(-.9, -.15)])[0], P([(.8, .0)])[0], lw)
        elif kind == "glove":
            poly([(-1.25, -.5), (-.55, -.5), (-.55, .5), (-1.25, .5)], tc)
            disc(.25, 0, .95, col)
            disc(-.1, .65, .42, col)
            disc(.45, -.35, .18, hi, col)
        elif kind == "flask":
            poly([(-1.35, -.28), (-.6, -.28), (-.6, .28), (-1.35, .28)], (200, 240, 225))
            poly([(-1.6, -.36), (-1.35, -.36), (-1.35, .36), (-1.6, .36)], (150, 98, 60))
            disc(.15, 0, .95, col)
            disc(.4, -.3, .2, hi, col)
            disc(-.15, .3, .12, hi, col)
        elif kind == "shard":
            poly([(-1.3, 0), (-.2, -.6), (1.6, 0), (-.2, .6)], col)
            poly([(-.2, -.6), (1.6, 0), (-.2, 0)], (235, 250, 255))
            pygame.draw.line(g, tc, P([(-1.3, 0)])[0], P([(-.2, 0)])[0], lw)
        elif kind == "flame":
            poly([(-1.8, -.2), (-.9, -.35), (-1.3, -.9), (-.1, -.95), (.8, -.6), (1.15, 0), (.8, .6), (-.1, .95), (-1.3, .9), (-.9, .35), (-1.8, .2)], (235, 80, 40))
            disc(.15, 0, .62, (255, 160, 45), (255, 160, 45))
            disc(.35, 0, .32, (255, 232, 140), (255, 232, 140))
        else:  # claw
            for yy in (-.6, 0, .6):
                poly([(-1.2, yy - .2), (.3, yy - .14), (1.4 - abs(yy), yy + .1), (.2, yy + .2)], col)
        base = _SHOT_IMG[(kind, col, team, r)] = g
    ang = step * 15
    im = pygame.transform.rotozoom(base, -ang, 0.25)
    _SHOT_IMG[k] = im
    return im


_B_draw_anim = Bullet.draw


def _bs_bdraw_anim(self, surf, *a):
    o = self.owner
    kind = _SHOT_KIND.get(getattr(o, "archetype", None))
    if kind is None or not self.alive or self.color_override is not None:
        return _B_draw_anim(self, surf, *a)
    try:
        r = int(max(7, min(18, self.radius * 1.25)))
        if kind in ("bomb", "gear"):                 # 굴러가는 것
            step = int(math.hypot(self.pos.x - self.origin.x, self.pos.y - self.origin.y) / 12) % 24
        else:
            step = int(round(math.degrees(math.atan2(self.vel.y, self.vel.x)) / 15)) % 24
        im = _shot_sprite(kind, _HERO_FX[o.archetype], o.team, r, step)
        surf.blit(im, (int(self.pos.x) - im.get_width() // 2, int(self.pos.y) - im.get_height() // 2))
    except Exception as e:
        print("shot fail", e)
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
            _fx_add(w, "hit", self.pos.x, self.pos.y, col, 0.13, r=max(6, int(self.radius * 1.2)))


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

