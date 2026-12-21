# -*- coding: utf-8 -*-
# 죽음의 창시자(death_creator) 패치 — apply_patches.py 에서 exec 됨 (rep 사용 가능)

# ---- 데이터 테이블 ----
rep('    "alphamale",\n    "shield_counter",\n]\nBRAWLER_SKILL_NAMES', '    "alphamale",\n    "shield_counter",\n    "death_creator",\n]\nBRAWLER_SKILL_NAMES')
rep('    "alphamale": {"Q": "프로틴 인퓨전 (Protein Infusion)"',
    '    "death_creator": {"Q": "해골 군단 소환", "E": "혈도 난무 (영역 지정)", "DASH": "뱀처럼 질주"},\n    "alphamale": {"Q": "프로틴 인퓨전 (Protein Infusion)"')
rep('    "alphamale": "상위 1% 알파메일 (Top 1% Alpha Male)",',
    '    "alphamale": "상위 1% 알파메일 (Top 1% Alpha Male)",\n    "death_creator": "죽음의 창시자 (Death Creator)",')
rep('    "alphamale": "special",\n', '    "alphamale": "special",\n    "death_creator": "special",\n')
rep('    "alphamale": "melee",\n', '    "alphamale": "melee",\n    "death_creator": "marksman",\n')
rep('    "alphamale": (1150, 150, 0.5, 520, 185),', '    "alphamale": (1150, 150, 0.5, 520, 185),\n    "death_creator": (1100, 150, 0.65, 520, 165),')

# ---- 스탯 / 스킬 슬롯 ----
rep('        elif self.archetype == "alphamale":\n            self.max_hp = 4150\n',
'''        elif self.archetype == "death_creator":
            self.radius = 22
            self.max_hp = 3200          # 머리 900 + 몸통 1500 + 꼬리 800
            self.speed = 165
            self.damage = 150
            self.fire_rate = 0.65
            self.range = 520
            self.bullet_speed = 520
        elif self.archetype == "alphamale":
            self.max_hp = 4150
''')
rep('        if self.archetype == "alphamale":\n            self.skill_q = Skill(9.0)',
'''        if self.archetype == "death_creator":
            self.skill_q = Skill(13.0)  # 해골 군단 소환
            self.skill_q.mode = "q"
            self.skill_e = Skill(18.0)  # 혈도 난무: 영역 지정 칼 난사
            self.skill_e.mode = "e"
            self.skill = self.skill_q
        if self.archetype == "alphamale":
            self.skill_q = Skill(9.0)''')

# ---- 평타: 핏빛 파이어볼 ----
rep('        if self.archetype == "alphamale":\n            # 알파메일 평타',
'''        if self.archetype == "death_creator":
            _f = dmg * self.dc_mult()
            _offs = (-0.2, 0.0, 0.2) if is_hyper else (0.0,)
            _ba = math.atan2(aim.y, aim.x)
            for _o in _offs:
                _d = vec2(math.cos(_ba + _o), math.sin(_ba + _o))
                b = Bullet(self, self.pos + _d * 26, _d * bs, _f, radius=11, max_dist=self.range * 1.1,
                           life=1.5, explosive=True, ex_radius=62)
                b.color_override = (190, 10, 25)
                b.dc_fire = True
                self.world.bullets.append(b)
            self.shots_fired += len(_offs)
            self.last_attack_mode = "death_creator"
            return
        if self.archetype == "alphamale":
            # 알파메일 평타''')

# ---- 스킬 본체 ----
rep('        elif user.archetype == "alphamale":\n            world = user.world\n            mode = getattr(self, "mode", "q")',
'''        elif user.archetype == "death_creator":
            world = user.world
            mode = getattr(self, "mode", "q")
            dirn = aim_dir.normalize() if aim_dir.length_squared() > 0 else getattr(user, "last_move_dir", vec2())
            if dirn.length_squared() < 0.1:
                dirn = vec2(1, 0)
            dirn = dirn.normalize()
            is_hyper = getattr(user, "hyper_charge_active", False) and world.time < getattr(user, "hyper_charge_until", 0.0)
            dcm = user.dc_mult()
            if not hasattr(world, "dc_skels"):
                world.dc_skels = []
            if not hasattr(world, "dc_zones"):
                world.dc_zones = []
            if mode == "q":
                # Q 「해골 군단 소환」 — 해골병 6기(하이퍼 10기)가 적을 추적해 물어뜯는다
                n = 8 if is_hyper else 5
                for i in range(n):
                    ang = math.tau * i / n
                    world.dc_skels.append({
                        "pos": user.pos + vec2(math.cos(ang), math.sin(ang)) * 62.0,
                        "team": user.team, "owner": user, "hp": 120.0,
                        "born": world.time + 0.02 * i, "dir": vec2(math.cos(ang), math.sin(ang)),
                        "life": 8.0 if is_hyper else 6.5, "cd": 0.3,
                        "dmg": user.damage * dcm * 0.30, "spd": 185.0 + 5 * (i % 3),
                    })
                world.dc_emit("ring", user.pos.x, user.pos.y, 0, 0, 0.7, 150, (190, 20, 35))
                world.dc_emit("ring", user.pos.x, user.pos.y, 0, 0, 0.5, 90, (235, 228, 208))
                for sk in world.dc_skels[-n:]:
                    world.dc_burst(sk["pos"], 8, (235, 228, 208), 160, 0.6, 5)
                    world.dc_burst(sk["pos"], 4, (190, 20, 35), 120, 0.6, 5)
                if hasattr(world, "damage_texts"):
                    world.damage_texts.append([user.pos.copy() + vec2(0, -50), "일어나라, 해골 군단!", (230, 230, 210), 1.1])
                if hasattr(world, "skill_fx"):
                    world.skill_fx.append([user.pos.copy(), 0.0, 110.0, (170, 20, 30), 0.5])
                    world.skill_fx.append([user.pos.copy(), 0.0, 70.0, (230, 230, 210), 0.35])
                if hasattr(world, "shake"):
                    world.shake.append(("dc_q_" + str(id(user)), 8, 0.25))
            else:
                # E 「혈도 난무」 — 영역을 지정, 안에 있는 적에게 피 묻은 칼을 난사
                enemies = [e for e in world.players if e.alive and e.team != user.team]
                aimed = user.pos + dirn * 380.0
                center = aimed
                if enemies:
                    tg = min(enemies, key=lambda e: (e.pos - aimed).length_squared())
                    if (tg.pos - aimed).length() < 170.0:
                        center = tg.pos.copy()
                    elif aim_dir.length_squared() <= 0.01:
                        tg2 = min(enemies, key=lambda e: (e.pos - user.pos).length_squared())
                        if (tg2.pos - user.pos).length() < 650.0:
                            center = tg2.pos.copy()
                center = vec2(max(120, min(WIDTH - 120, center.x)), max(120, min(HEIGHT - 120, center.y)))
                tele = 0.45
                world.dc_zones.append({
                    "c": center, "r": 230.0 if is_hyper else 190.0, "owner": user, "team": user.team,
                    "start": world.time + tele, "t0": world.time,
                    "end": world.time + tele + (3.4 if is_hyper else 2.6), "next": world.time + tele,
                    "dmg": user.damage * dcm * 0.08,
                })
                world.dc_emit("ring", center.x, center.y, 0, 0, 0.45, 230.0 if is_hyper else 190.0, (255, 60, 70))
                world.dc_burst(user.pos, 10, (190, 15, 25), 200, 0.5, 5)
                if hasattr(world, "damage_texts"):
                    world.damage_texts.append([user.pos.copy() + vec2(0, -50), "혈도 난무!", (230, 40, 50), 1.0])
        elif user.archetype == "alphamale":
            world = user.world
            mode = getattr(self, "mode", "q")''')

# ---- 하이퍼차지 ----
rep('                if self.archetype == "alphamale":\n                    # [하이퍼차지] 본즈 그라인딩',
'''                if self.archetype == "death_creator":
                    # [하이퍼차지] 죽음의 군림: 10초, 공격력 감소 무시 + 부러진 부위 30% 복구 + 3연 파이어볼
                    self.hyper_charge_duration = 10.0
                    self.hyper_charge_until = self.world.time + 10.0
                    self.hyper_charge_speed_boost = 1.25
                    self.speed_boost_until = max(getattr(self, "speed_boost_until", 0.0), self.hyper_charge_until)
                    self.attack_boost_until = max(getattr(self, "attack_boost_until", 0.0), self.hyper_charge_until)
                    if hasattr(self, "dc_hp"):
                        for _i in range(3):
                            if self.dc_hp[_i] <= 0:
                                self.dc_hp[_i] = self.dc_max[_i] * 0.2
                        self.hp = sum(self.dc_hp)
                    if hasattr(self.world, "damage_texts"):
                        self.world.damage_texts.append([self.pos.copy() + vec2(0, -50), "죽음의 군림", (230, 40, 50), 1.6])
                if self.archetype == "alphamale":
                    # [하이퍼차지] 본즈 그라인딩''')

# ---- 봇 AI ----
rep('                    elif self.archetype == "alphamale" and hasattr(self, "skill_q") and getattr(self, "skill_e", None) is not None:',
'''                    elif self.archetype == "death_creator" and hasattr(self, "skill_q") and getattr(self, "skill_e", None) is not None:
                        if dist < 560:
                            if not self.cast_skill_e(self.world.time, skill_dir):
                                self.cast_skill_q(self.world.time, skill_dir)
                        else:
                            self.cast_skill_q(self.world.time, skill_dir)
                    elif self.archetype == "alphamale" and hasattr(self, "skill_q") and getattr(self, "skill_e", None) is not None:''')

# ---- 탄환 충돌: 몸통/꼬리 판정 ----
rep('            if _web_stick_hit or (p.pos - self.pos).length() <= self.radius + p.radius:\n                # 빌런 패시브',
    '            if _web_stick_hit or ((p.dc_hit(self.pos, self.radius) if (getattr(p, "archetype", None) == "death_creator" and hasattr(p, "dc_hp")) else ((p.pos - self.pos).length() <= self.radius + p.radius))):\n                # 빌런 패시브')

# ---- Player: take_damage 래핑 + 세그먼트 로직 + 그리기 ----
rep('    def take_damage(self, dmg, attacker):\n        if not self.alive:\n            return 0.0\n        # ═══ [무적쉴드',
'''    def take_damage(self, dmg, attacker):
        if self.archetype != "death_creator" or not hasattr(self, "dc_hp") or not self.alive:
            return self._take_damage_orig(dmg, attacker)
        alive_i = [i for i in range(3) if self.dc_hp[i] > 0]
        if not alive_i:
            return self._take_damage_orig(dmg, attacker)
        src = getattr(self, "dc_src_pos", None)
        self.dc_src_pos = None
        if self.dc_hit_t == self.world.time and self.dc_hit_i in alive_i:
            idx = self.dc_hit_i
        else:
            ap = src if src is not None else (attacker.pos if attacker is not None and hasattr(attacker, "pos") else None)
            idx = min(alive_i, key=lambda i: (self.dc_pos[i] - ap).length_squared()) if ap is not None else alive_i[0]
        self.dc_hit_t = -1.0
        if len(alive_i) > 1:
            dmg = min(dmg, self.dc_hp[idx])
        before = self.hp
        r = self._take_damage_orig(dmg, attacker)
        applied = max(0.0, before - self.hp)
        if applied > self.dc_hp[idx] and len(alive_i) > 1:
            applied = self.dc_hp[idx]
            self.hp = before - applied
        self.dc_hp[idx] = max(0.0, self.dc_hp[idx] - applied)
        if self.dc_hp[idx] <= 0 and len(alive_i) > 1 and hasattr(self.world, "damage_texts"):
            self.world.damage_texts.append([self.dc_pos[idx].copy() + vec2(0, -30), ["머리", "몸통", "꼬리"][idx] + " 파괴!", (255, 80, 60), 1.1])
            if hasattr(self.world, "shake"):
                self.world.shake.append(("dc_br_" + str(id(self)) + "_" + str(idx), 10, 0.3))
        if self.alive and sum(self.dc_hp) <= 2.0:
            self.dc_hp = [0.0, 0.0, 0.0]
            for _k in range(4):
                if not self.alive:
                    break
                self._take_damage_orig(max(1.0, self.hp) * 50.0 + 9999.0, attacker)
        return r

    def _take_damage_orig(self, dmg, attacker):
        if not self.alive:
            return 0.0
        # ═══ [무적쉴드''')

rep('    def has_star_power(self, power_id):',
'''    DC_HP = (900.0, 1500.0, 800.0)

    def dc_init(self):
        self.dc_hp = list(self.DC_HP)
        self.dc_max = list(self.DC_HP)
        r = self.radius
        self.dc_rad = [r, r * 1.22, r * 0.82]
        self.dc_pos = [self.pos.copy(), self.pos - vec2(r * 2.0, 0), self.pos - vec2(r * 3.9, 0)]
        self.dc_trail = []
        self.dc_last = self.pos.copy()
        self.dc_back = vec2(-1, 0)
        self.dc_hit_i = -1
        self.dc_hit_t = -1.0
        self.dc_src_pos = None

    def dc_broken(self):
        return sum(1 for h in self.dc_hp if h <= 0)

    def dc_mult(self):
        if not hasattr(self, "dc_hp"):
            return 1.0
        if getattr(self, "hyper_charge_active", False) and self.world.time < getattr(self, "hyper_charge_until", 0.0):
            return 1.0
        return max(0.4, 1.0 - 0.2 * self.dc_broken())

    def dc_hit(self, bpos, brad):
        best, bd = -1, 1e9
        for i in range(3):
            if self.dc_hp[i] <= 0:
                continue
            d = (self.dc_pos[i] - bpos).length() - self.dc_rad[i]
            if d <= brad and d < bd:
                bd, best = d, i
        if best >= 0:
            self.dc_hit_i = best
            self.dc_hit_t = self.world.time
            return True
        return False

    def dc_pts(self):
        if hasattr(self, "dc_hp"):
            return [(self.dc_pos[i], self.dc_rad[i]) for i in range(3) if self.dc_hp[i] > 0]
        return [(self.pos, self.radius)]

    def dc_snap(self, back=None):
        if back is None:
            back = getattr(self, "dc_back", vec2(-1, 0))
        sp = self.radius * 1.95
        self.dc_trail = []
        self.dc_pos[0] = self.pos.copy()
        self.dc_pos[1] = self.pos + back * sp
        self.dc_pos[2] = self.pos + back * (sp * 1.95)
        self.dc_last = self.pos.copy()

    def dc_follow(self):
        sp = self.radius * 1.95
        self.dc_pos[0] = self.pos.copy()
        last = getattr(self, "dc_last", None)
        if last is None:
            self.dc_snap()
            last = self.dc_last
        mv = self.pos - last
        d = mv.length()
        if d > 110.0:                       # 점멸/순간이동: 몸통·꼬리도 같이 따라붙기
            self.dc_back = (-mv / d) if d > 0.01 else vec2(-1, 0)
            self.dc_snap(self.dc_back)
            return
        tr = self.dc_trail
        if d >= 3.0:
            tr.insert(0, self.pos.copy())
            fc = getattr(self, "dc_face", vec2(1, 0))
            self.dc_face = (fc + (mv / d - fc) * 0.35)
            if self.dc_face.length_squared() > 0.001:
                self.dc_face = self.dc_face.normalize()
            self.dc_back = -mv / d
            self.dc_last = self.pos.copy()
        pts = [self.pos] + tr
        need = [sp, sp * 1.95]
        out = []
        acc = 0.0
        k = 0
        for tgt in need:
            while k < len(pts) - 1:
                seg = (pts[k + 1] - pts[k]).length()
                if acc + seg >= tgt:
                    break
                acc += seg
                k += 1
            if k < len(pts) - 1:
                seg = (pts[k + 1] - pts[k]).length()
                f = (tgt - acc) / seg if seg > 0.001 else 0.0
                out.append(pts[k] + (pts[k + 1] - pts[k]) * f)
            else:
                out.append(pts[-1] + getattr(self, "dc_back", vec2(-1, 0)) * (tgt - acc))
        self.dc_pos[1], self.dc_pos[2] = out
        # 오래된 궤적 정리
        total = 0.0
        for j in range(len(tr)):
            prev = pts[j]
            total += (tr[j] - prev).length()
            if total > need[-1] + 40:
                del tr[j + 1:]
                break

    def dc_sync(self):
        if not hasattr(self, "dc_hp"):
            self.dc_init()
        if not self.alive:
            self.dc_was_dead = True
            return
        if getattr(self, "dc_was_dead", False):
            self.dc_was_dead = False
            self.dc_hp = list(self.dc_max)
            self.hp = sum(self.dc_hp)
            self.dc_snap()
        if self.hp <= 0:
            self.dc_hp = [0.0, 0.0, 0.0]
            return
        S = sum(self.dc_hp)
        alive_i = [i for i in range(3) if self.dc_hp[i] > 0]
        if not alive_i:
            return
        if self.hp > S + 0.5:
            sur = self.hp - S
            room = [(self.dc_max[i] - self.dc_hp[i]) for i in alive_i]
            tr = sum(room)
            if tr > 0:
                for k, i in enumerate(alive_i):
                    self.dc_hp[i] += min(room[k], sur * room[k] / tr)
        elif self.hp < S - 0.5:
            de = S - self.hp
            wsum = sum(self.dc_hp[i] for i in alive_i)
            for i in alive_i:
                self.dc_hp[i] = max(1.0, self.dc_hp[i] - de * self.dc_hp[i] / wsum)
        self.hp = sum(self.dc_hp)
        self.dc_follow()

    def _dc_draw_extra(self, surf):
        if not hasattr(self, "dc_hp"):
            self.dc_init()
        now = self.world.time
        tc = (80, 200, 255) if self.team == 0 else ((120, 255, 130) if self.team == 2 else (255, 90, 70))
        P = self.dc_pos
        R = self.dc_rad
        ip = lambda v: (int(v.x), int(v.y))
        hyper = getattr(self, "hyper_charge_active", False) and now < getattr(self, "hyper_charge_until", 0.0)
        if hyper:
            for i in range(3):
                if self.dc_hp[i] > 0:
                    pygame.draw.circle(surf, (200, 20, 30), ip(P[i]), int(R[i] * (1.5 + 0.15 * math.sin(now * 8 + i))), 3)
        for i in (0, 1):
            pygame.draw.line(surf, (60, 8, 14), ip(P[i]), ip(P[i + 1]), int(R[i + 1] * 1.1))
        glow_c = (60, 140, 240) if self.team == 0 else (245, 90, 150)
        # 꼬리
        t_alive = self.dc_hp[2] > 0
        d1 = P[2] - P[1]
        d1 = d1.normalize() if d1.length_squared() > 0.01 else vec2(-1, 0)
        nrm = vec2(-d1.y, d1.x)
        pts = [ip(P[2] + nrm * R[2]), ip(P[2] - nrm * R[2]), ip(P[2] + d1 * R[2] * 2.4)]
        pygame.draw.polygon(surf, self.color if t_alive else (80, 72, 72), pts)
        pygame.draw.polygon(surf, (30, 0, 6), pts, 2)
        pygame.draw.circle(surf, self.color if t_alive else (80, 72, 72), ip(P[2]), int(R[2]))
        pygame.draw.circle(surf, glow_c, ip(P[2]), int(R[2]), 2)
        # 몸통
        b_alive = self.dc_hp[1] > 0
        bc = self.color if b_alive else (78, 70, 70)
        pygame.draw.circle(surf, bc, ip(P[1]), int(R[1]))
        pygame.draw.circle(surf, glow_c, ip(P[1]), int(R[1]), 3)
        for k in (-1, 0, 1):
            a = P[1] + nrm * (k * R[1] * 0.42)
            pygame.draw.line(surf, (235, 225, 205) if b_alive else (120, 112, 108), ip(a - d1 * R[1] * 0.5), ip(a + d1 * R[1] * 0.5), 3)
        # 부러진 부위 X
        for i in (1, 2):
            if self.dc_hp[i] <= 0:
                c = P[i]
                pygame.draw.line(surf, (255, 70, 50), (int(c.x - 9), int(c.y - 9)), (int(c.x + 9), int(c.y + 9)), 4)
                pygame.draw.line(surf, (255, 70, 50), (int(c.x + 9), int(c.y - 9)), (int(c.x - 9), int(c.y + 9)), 4)
        # 부위별 체력바 (머리=노랑, 몸통=빨강, 꼬리=보라)
        cols = ((255, 205, 80), (255, 70, 70), (175, 125, 255))
        for i in range(3):
            w, h = 46, 6
            bx, by = int(P[i].x - w / 2), int(P[i].y - R[i] - (15 if i else 44))
            pygame.draw.rect(surf, (0, 0, 0), pygame.Rect(bx - 2, by - 2, w + 4, h + 4), border_radius=2)
            pygame.draw.rect(surf, (36, 14, 18), pygame.Rect(bx, by, w, h), border_radius=2)
            fw = int(w * max(0.0, self.dc_hp[i]) / self.dc_max[i])
            if fw > 0:
                pygame.draw.rect(surf, cols[i], pygame.Rect(bx, by, fw, h), border_radius=2)

    def _dc_draw_head(self, surf):
        t = self.world.time
        f = getattr(self, "dc_face", vec2(1, 0))
        n = vec2(-f.y, f.x)
        R = self.radius
        k = R / 22.0 * 1.5
        P0 = self.pos
        L = lambda u, v: (int(P0.x + (f.x * u + n.x * v) * k), int(P0.y + (f.y * u + n.y * v) * k))
        alive = self.dc_hp[0] > 0
        hyper = getattr(self, "hyper_charge_active", False) and t < getattr(self, "hyper_charge_until", 0.0)
        _bc = tuple(self.color) if hasattr(self, "color") else (158, 26, 34)       # 몸통과 같은 팀 색
        scale = _bc if alive else (98, 88, 88)
        dark = tuple(max(0, int(c * 0.35)) for c in _bc) if alive else (48, 44, 44)
        bone = (238, 228, 205) if alive else (140, 134, 126)
        tc = (80, 230, 255) if self.team == 0 else ((120, 255, 130) if self.team == 2 else (255, 90, 70))
        pygame.draw.circle(surf, tc, (int(P0.x), int(P0.y)), int(R * 1.5), 2)
        # 뿔 (뒤로 휜)
        for sg in (-1, 1):
            horn = [L(-2, sg * 9), L(-14, sg * 14), L(-26, sg * 18), L(-36, sg * 26), L(-22, sg * 10), L(-10, sg * 6)]
            pygame.draw.polygon(surf, bone, horn)
            pygame.draw.polygon(surf, dark, horn, 2)
            for i in range(3):
                sp = [L(-5 - i * 6, sg * (13 - i)), L(-8 - i * 6, sg * (19 - i)), L(-11 - i * 6, sg * (13 - i))]
                pygame.draw.polygon(surf, dark, sp)
        # 두개골 + 주둥이
        skull = [L(-14, -14), L(0, -17), L(14, -10), L(26, -7), L(34, -4), L(34, 4), L(26, 7), L(14, 10), L(0, 17), L(-14, 14)]
        pygame.draw.polygon(surf, scale, skull)
        pygame.draw.polygon(surf, dark, skull, 3)
        pygame.draw.line(surf, dark, L(-10, 0), L(32, 0), 2)
        for i in range(4):
            u = -6 + i * 7
            pygame.draw.line(surf, tuple(min(255, int(c * 1.3 + 25)) for c in _bc) if alive else (120, 112, 108), L(u, -4), L(u + 3, -8), 2)
            pygame.draw.line(surf, tuple(min(255, int(c * 1.3 + 25)) for c in _bc) if alive else (120, 112, 108), L(u, 4), L(u + 3, 8), 2)
        # 눈썹 능선 + 눈
        eye_c = (255, 130, 40) if hyper else (255, 215, 60)
        for sg in (-1, 1):
            pygame.draw.line(surf, dark, L(0, sg * 13), L(14, sg * 7), 4)
            e = L(7, sg * 9)
            if alive:
                pygame.draw.circle(surf, eye_c, e, max(3, int(4 * k)))
                pygame.draw.line(surf, (20, 0, 4), L(5, sg * 9), L(9, sg * 9), 2)
            else:
                pygame.draw.line(surf, (20, 0, 4), (e[0] - 3, e[1] - 3), (e[0] + 3, e[1] + 3), 2)
                pygame.draw.line(surf, (20, 0, 4), (e[0] + 3, e[1] - 3), (e[0] - 3, e[1] + 3), 2)
            pygame.draw.circle(surf, (20, 0, 4), L(29, sg * 2.5), max(1, int(1.6 * k)))
        # 송곳니
        gap = 3.5 + 1.5 * math.sin(t * 5)
        for sg in (-1, 1):
            fang = [L(30, sg * (gap + 2)), L(40, sg * (gap + 0.5)), L(33, sg * (gap - 1))]
            pygame.draw.polygon(surf, (250, 245, 230) if alive else (150, 145, 138), fang)
        # 표준 체력바 + 이름표 (합계 체력)
        hp_ratio = max(0.0, min(1.0, getattr(self, "display_hp", self.hp) / max(1, self.max_hp)))
        bar_w, bar_h = 44, 9
        bx = self.pos.x - bar_w / 2
        by = self.pos.y - R - 24
        if self.team == 0:
            top_c = (110, 220, 255); bot_c = (35, 130, 215); acc = (180, 240, 255)
        elif self.team == 2:
            top_c = (150, 255, 160); bot_c = (50, 180, 85); acc = (200, 255, 210)
        else:
            top_c = (255, 130, 110); bot_c = (200, 55, 45); acc = (255, 195, 180)
        if hp_ratio < 0.30:
            top_c = (255, 190, 80); bot_c = (225, 70, 35); acc = (255, 230, 170)
        pygame.draw.rect(surf, (0, 0, 0), pygame.Rect(int(bx) - 3, int(by) - 3, bar_w + 6, bar_h + 6), border_radius=3)
        pygame.draw.rect(surf, (16, 22, 20), pygame.Rect(int(bx), int(by), bar_w, bar_h), border_radius=2)
        fw = max(0, int(bar_w * hp_ratio))
        if fw > 0:
            g = self.world.get_cached_surface(max(1, fw), bar_h)
            for yi in range(bar_h):
                fr = yi / max(1, bar_h - 1)
                pygame.draw.line(g, (int(top_c[0] * (1 - fr) + bot_c[0] * fr), int(top_c[1] * (1 - fr) + bot_c[1] * fr), int(top_c[2] * (1 - fr) + bot_c[2] * fr)), (0, yi), (fw - 1, yi))
            pygame.draw.line(g, acc, (0, 0), (fw - 1, 0), 1)
            surf.blit(g, (int(bx), int(by)))
        hf = self.world.get_font(13, True)
        for txt, col, ox, oy in ((str(int(self.hp)), (0, 0, 0), 1, 1), (str(int(self.hp)), (0, 0, 0), -1, -1), (str(int(self.hp)), (255, 255, 255), 0, 0)):
            im = self.world.get_cached_text(txt, col, hf)
            surf.blit(im, (int(bx + bar_w / 2 - im.get_width() / 2 + ox), int(by - im.get_height() - 4 + oy)))
        nf = self.world.get_font(14, True)
        nm = self.world.get_cached_text(self.name, tc, nf)
        nsh = self.world.get_cached_text(self.name, (0, 0, 0), nf)
        nw, nh = nm.get_size()
        nx, ny = self.pos.x - nw / 2, self.pos.y + R + 3
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)):
            surf.blit(nsh, (int(nx + ox), int(ny + oy)))
        bgs = self.world.get_cached_surface(nw + 8, nh + 4)
        bgs.fill((0, 0, 0, 140))
        surf.blit(bgs, (int(nx - 4), int(ny - 2)))
        surf.blit(nm, (int(nx), int(ny)))

    def has_star_power(self, power_id):''')
rep('        now = self.world.time\n        base_surf = surf\n        if self.archetype == "toji" and now < getattr(self, "toji_phase_until", 0.0):',
    '        now = self.world.time\n        base_surf = surf\n        if self.archetype == "death_creator":\n            self._dc_draw_extra(surf)\n            self._dc_draw_head(surf)\n            return\n        if self.archetype == "toji" and now < getattr(self, "toji_phase_until", 0.0):')

# ---- World: 업데이트 / 해골병 / 칼 영역 / 그리기 ----
rep('            self.update_turrets(dt)\n            self.update_infinity_drones(dt)',
    '            self.update_turrets(dt)\n            self.update_dc(dt)\n            self.update_infinity_drones(dt)')
rep('    def update_turrets(self, dt):',
'''    def dc_emit(self, kind, x, y, vx, vy, life, r, col, delay=0.0, ang=0.0):
        if not hasattr(self, "dc_p"):
            self.dc_p = []
        if len(self.dc_p) > 420:
            return
        self.dc_p.append({"k": kind, "x": x, "y": y, "vx": vx, "vy": vy, "t0": self.time + delay,
                          "life": life, "r": r, "col": col, "a": ang})

    def dc_n(self):
        self.dc_ctr = (getattr(self, "dc_ctr", 0) * 1103515245 + 12345) & 0x7FFFFFFF
        return (self.dc_ctr >> 8 & 0xFFFF) / 65535.0

    def dc_burst(self, pos, n, col, spd=240.0, life=0.5, rad=5.0):
        for _ in range(n):
            a = self.dc_n() * math.tau
            s_ = spd * (0.35 + 0.65 * self.dc_n())
            self.dc_emit("dot", pos.x, pos.y, math.cos(a) * s_, math.sin(a) * s_ - 40, life * (0.6 + 0.5 * self.dc_n()), rad * (0.6 + 0.8 * self.dc_n()), col)

    def update_dc(self, dt):
        dcs = [p for p in self.players if getattr(p, "archetype", None) == "death_creator"]
        for p in dcs:
            p.dc_sync()
        if not dcs and not getattr(self, "dc_skels", None) and not getattr(self, "dc_zones", None) and not getattr(self, "dc_p", None):
            return
        t = self.time
        if not hasattr(self, "dc_p"):
            self.dc_p = []
        # 하이퍼 오라 / 부위 파괴 연출
        for p in dcs:
            if not p.alive or not hasattr(p, "dc_hp"):
                continue
            if getattr(p, "hyper_charge_active", False) and t < getattr(p, "hyper_charge_until", 0.0):
                for i in range(3):
                    if p.dc_hp[i] > 0:
                        self.dc_emit("dot", p.dc_pos[i].x + (self.dc_n() - 0.5) * 30, p.dc_pos[i].y + (self.dc_n() - 0.5) * 20,
                                     0, -70, 0.5, 6, (255, 60 + int(80 * self.dc_n()), 30))
            br = [h <= 0 for h in p.dc_hp]
            old = getattr(p, "dc_br_prev", br)
            for i in range(3):
                if br[i] and not old[i]:
                    self.dc_burst(p.dc_pos[i], 26, (190, 15, 25), 330, 0.7, 7)
                    self.dc_burst(p.dc_pos[i], 12, (235, 228, 208), 280, 0.8, 5)
                    self.dc_emit("ring", p.dc_pos[i].x, p.dc_pos[i].y, 0, 0, 0.4, 90, (255, 80, 60))
            p.dc_br_prev = br
        # 핏빛 파이어볼 추적 (궤적 / 폭발)
        fb = getattr(self, "dc_fb", None)
        if fb is None:
            fb = self.dc_fb = []
        for b in self.bullets:
            if getattr(b, "dc_fire", False) and not getattr(b, "dc_tracked", False):
                b.dc_tracked = True
                fb.append(b)
        for b in list(fb):
            if b.alive:
                for _ in range(2):
                    self.dc_emit("dot", b.pos.x + (self.dc_n() - 0.5) * 8, b.pos.y + (self.dc_n() - 0.5) * 8,
                                 (self.dc_n() - 0.5) * 60, (self.dc_n() - 0.5) * 60 - 20, 0.35, 8,
                                 (255, 70 + int(90 * self.dc_n()), 30))
                self.dc_last_fb = b.pos.copy()
                b.dc_lp = b.pos.copy()
            else:
                lp = getattr(b, "dc_lp", None)
                if lp is not None:
                    self.dc_emit("ring", lp.x, lp.y, 0, 0, 0.32, 95, (255, 60, 40))
                    self.dc_emit("ring", lp.x, lp.y, 0, 0, 0.22, 55, (255, 200, 120))
                    self.dc_burst(lp, 18, (200, 15, 25), 360, 0.55, 7)
                    self.dc_burst(lp, 8, (255, 150, 60), 280, 0.4, 5)
                fb.remove(b)
        skels = getattr(self, "dc_skels", None)
        if skels is None:
            skels = self.dc_skels = []
        for s in list(skels):
            s["life"] -= dt
            if s["life"] <= 0 or s["hp"] <= 0:
                self.dc_burst(s["pos"], 12, (235, 228, 208), 220, 0.6, 5)
                self.dc_emit("ring", s["pos"].x, s["pos"].y, 0, 0, 0.3, 40, (200, 40, 50))
                skels.remove(s)
                continue
            if t - s.get("born", -9) < 0.45:
                continue                                  # 소환 연출 중에는 일어나는 중
            enemies = [e for e in self.players if e.alive and e.team != s["team"]]
            if enemies:
                best, bd, bpt = None, 1e18, None
                for e in enemies:
                    for (pp, rr) in e.dc_pts():
                        d2 = (pp - s["pos"]).length_squared()
                        if d2 < bd:
                            bd, best, bpt = d2, e, (pp, rr)
                if bpt is None:
                    continue
                dv = bpt[0] - s["pos"]
                d = dv.length()
                if d > 0.01:
                    s["dir"] = dv / d
                if d > bpt[1] + 14:
                    step = dv / max(d, 0.01) * s["spd"] * dt
                    for ax in ((step.x, step.y), (step.x, 0.0), (0.0, step.y)):
                        np_ = s["pos"] + vec2(ax[0], ax[1])
                        gx, gy = self.grid.world_to_grid(np_)
                        if not self.grid.blocked(gx, gy):
                            s["pos"] = np_
                            break
                    if int(t * 60) % 4 == 0:
                        self.dc_emit("dot", s["pos"].x, s["pos"].y + 6, 0, -45, 0.35, 5, (140, 40, 200))
                s["cd"] -= dt
                if d <= bpt[1] + 20 and s["cd"] <= 0:
                    s["cd"] = 0.7
                    s["swing"] = t
                    best.dc_src_pos = bpt[0].copy() if hasattr(best, "dc_hp") else None
                    best.take_damage(s["dmg"], s["owner"])
                    ang = math.atan2(dv.y, dv.x)
                    self.dc_emit("slash", bpt[0].x, bpt[0].y, 0, 0, 0.25, 34, (255, 235, 235), ang=ang)
                    self.dc_burst(bpt[0], 6, (200, 15, 25), 200, 0.4, 4)
            for b in self.bullets:
                if b.alive and getattr(b, "owner", None) is not None and b.owner.team != s["team"] \
                        and (b.pos - s["pos"]).length() <= b.radius + 13:
                    s["hp"] -= b.damage
                    self.dc_burst(s["pos"], 5, (235, 228, 208), 200, 0.4, 4)
                    if not getattr(b, "pierce", False):
                        b.alive = False
        zones = getattr(self, "dc_zones", None)
        if zones is None:
            zones = self.dc_zones = []
        if not hasattr(self, "dc_knives"):
            self.dc_knives = []
        kn = self.dc_knives
        for z in list(zones):
            if t >= z["end"] or not z["owner"].alive:
                self.dc_emit("ring", z["c"].x, z["c"].y, 0, 0, 0.45, z["r"] * 1.05, (255, 60, 70))
                zones.remove(z)
                continue
            # 가장자리 핏빛 안개
            for _ in range(2):
                a = self.dc_n() * math.tau
                rr0 = z["r"] * (0.85 + 0.15 * self.dc_n())
                self.dc_emit("dot", z["c"].x + math.cos(a) * rr0, z["c"].y + math.sin(a) * rr0, 0, -55, 0.6, 7, (170, 15, 28))
            if t < z["start"]:
                continue
            while z["next"] <= t:
                z["next"] += 0.07
                n_i = int(z["next"] * 100)
                for e in self.players:
                    if not e.alive or e.team == z["team"]:
                        continue
                    pts = [(pp, rr) for (pp, rr) in e.dc_pts() if (pp - z["c"]).length() <= z["r"] + rr * 0.5]
                    if not pts:
                        continue
                    pp, rr = pts[n_i % len(pts)]
                    if hasattr(e, "dc_hp"):
                        e.dc_src_pos = pp.copy()
                    e.take_damage(z["dmg"], z["owner"])
                    kx = pp.x + ((n_i * 7) % 21 - 10)
                    ky = pp.y + ((n_i * 13) % 21 - 10)
                    kn.append({"x": kx, "y": ky, "t": t, "a": ((n_i * 53) % 40 - 20) * 0.012, "hit": True})
                    for _ in range(3):
                        a2 = self.dc_n() * math.tau
                        sp2 = 80 + 200 * self.dc_n()
                        self.dc_emit("dot", kx, ky, math.cos(a2) * sp2, math.sin(a2) * sp2 - 60, 0.45, 5, (200, 10, 25), delay=0.1)
                a = (n_i * 2.399) % math.tau
                rr_ = z["r"] * (((n_i * 37) % 100) / 100.0) ** 0.5
                kn.append({"x": z["c"].x + math.cos(a) * rr_, "y": z["c"].y + math.sin(a) * rr_, "t": t,
                           "a": ((n_i * 29) % 40 - 20) * 0.012, "hit": False})
        if len(kn) > 120:
            del kn[:len(kn) - 120]
        while kn and t - kn[0]["t"] > 0.7:
            kn.pop(0)
        pl = self.dc_p
        self.dc_p = [q for q in pl if t - q["t0"] < q["life"]]

    def draw_dc_fx(self):
        # 바닥 레이어: 마법진 / 소환진
        t = self.time
        scr = self.screen
        for z in getattr(self, "dc_zones", None) or []:
            r = int(z["r"])
            S = r * 2 + 12
            s = pygame.Surface((S, S), pygame.SRCALPHA)
            c = (S // 2, S // 2)
            active = t >= z["start"]
            if active:
                pulse = 0.5 + 0.5 * math.sin(t * 12)
                pygame.draw.circle(s, (120, 5, 15, int(90 + 40 * pulse)), c, r)
                pygame.draw.circle(s, (210, 20, 35, int(60 + 40 * pulse)), c, int(r * 0.62))
            else:
                prog = (t - z["t0"]) / max(0.01, z["start"] - z["t0"])
                pygame.draw.circle(s, (200, 20, 30, 45), c, r)
                pygame.draw.circle(s, (255, 60, 60, 220), c, int(r * (1.0 + 0.7 * (1 - prog))), 3)
            pygame.draw.circle(s, (255, 50, 60, 240), c, r, 6)
            pygame.draw.circle(s, (255, 120, 120, 200), c, int(r * 0.9), 2)
            rot = t * (1.1 if active else 0.4)
            for k in range(6):
                a1 = rot + k * math.tau / 6
                p1 = (c[0] + math.cos(a1) * r * 0.45, c[1] + math.sin(a1) * r * 0.45)
                p2 = (c[0] + math.cos(a1) * r * 0.93, c[1] + math.sin(a1) * r * 0.93)
                pygame.draw.line(s, (255, 90, 90, 220), p1, p2, 3)
                pygame.draw.circle(s, (255, 150, 150, 230), (int(p2[0]), int(p2[1])), 5)
            for off in (0.0, math.pi / 3):
                pts = [(c[0] + math.cos(-rot * 1.3 + off + k * math.tau / 3) * r * 0.56,
                        c[1] + math.sin(-rot * 1.3 + off + k * math.tau / 3) * r * 0.56) for k in range(3)]
                pygame.draw.polygon(s, (255, 70, 80, 230), pts, 3)
            pygame.draw.circle(s, (255, 70, 80, 230), c, int(r * 0.56), 2)
            scr.blit(s, (int(z["c"].x - S // 2), int(z["c"].y - S // 2)))
        for s_ in getattr(self, "dc_skels", None) or []:
            age = t - s_.get("born", -9)
            if age < 0.6:
                rr = int(46 * min(1.0, age / 0.2))
                pygame.draw.circle(scr, (140, 15, 30), (int(s_["pos"].x), int(s_["pos"].y + 8)), rr, 3)
                pygame.draw.circle(scr, (60, 5, 12), (int(s_["pos"].x), int(s_["pos"].y + 8)), max(1, rr - 6))

    def draw_dc_top(self):
        t = self.time
        scr = self.screen
        # 파이어볼 글로우
        for b in getattr(self, "dc_fb", None) or []:
            if b.alive:
                x, y = int(b.pos.x), int(b.pos.y)
                g = pygame.Surface((70, 70), pygame.SRCALPHA)
                pygame.draw.circle(g, (255, 40, 30, 50), (35, 35), 34)
                pygame.draw.circle(g, (255, 90, 40, 90), (35, 35), 22)
                pygame.draw.circle(g, (255, 200, 120, 200), (35, 35), 9)
                scr.blit(g, (x - 35, y - 35))
        # 해골병
        for s_ in getattr(self, "dc_skels", None) or []:
            age = t - s_.get("born", -9)
            x, y = int(s_["pos"].x), int(s_["pos"].y)
            rise = min(1.0, age / 0.45)
            y += int((1 - rise) * 18)
            d = s_.get("dir", vec2(1, 0))
            tc = (80, 200, 255) if s_["team"] == 0 else ((120, 255, 130) if s_["team"] == 2 else (255, 90, 70))
            bob = int(2 * math.sin(t * 12 + x * 0.1))
            pygame.draw.ellipse(scr, (10, 5, 10), pygame.Rect(x - 12, y + 12, 24, 8))
            bone = (236, 230, 214)
            # 갈비뼈 몸통
            pygame.draw.rect(scr, (40, 30, 34), pygame.Rect(x - 7, y + bob + 2, 14, 13), border_radius=3)
            for k in range(3):
                pygame.draw.line(scr, bone, (x - 7, y + bob + 5 + k * 4), (x + 7, y + bob + 5 + k * 4), 2)
            # 뼈 칼
            sw = 0.0
            if t - s_.get("swing", -9) < 0.2:
                sw = (1 - (t - s_.get("swing", -9)) / 0.2) * 1.4
            ang = math.atan2(d.y, d.x) + sw
            hx, hy = x + math.cos(ang) * 11, y + bob + 7 + math.sin(ang) * 11
            tx, ty = x + math.cos(ang) * 25, y + bob + 7 + math.sin(ang) * 25
            pygame.draw.line(scr, (190, 190, 205), (int(hx), int(hy)), (int(tx), int(ty)), 4)
            pygame.draw.line(scr, (190, 15, 25), (int(hx + (tx - hx) * 0.5), int(hy + (ty - hy) * 0.5)), (int(tx), int(ty)), 3)
            # 두개골
            pygame.draw.circle(scr, tc, (x, y + bob - 2), 15, 2)
            pygame.draw.circle(scr, bone, (x, y + bob - 2), 12)
            pygame.draw.rect(scr, bone, pygame.Rect(x - 6, y + bob + 5, 12, 6), border_radius=2)
            for sx in (-4, 4):
                pygame.draw.circle(scr, (15, 0, 5), (x + sx, y + bob - 3), 4)
                pygame.draw.circle(scr, (255, 40, 40), (x + sx, y + bob - 3), 2)
            for k in (-3, 0, 3):
                pygame.draw.line(scr, (70, 50, 50), (x + k, y + bob + 7), (x + k, y + bob + 10), 1)
            w = int(24 * max(0.0, s_["hp"]) / 120.0)
            pygame.draw.rect(scr, (30, 10, 12), pygame.Rect(x - 12, y - 26, 24, 4))
            pygame.draw.rect(scr, (255, 80, 80), pygame.Rect(x - 12, y - 26, w, 4))
        # 칼
        for k in getattr(self, "dc_knives", None) or []:
            age = t - k["t"]
            if age < 0 or age > 0.7:
                continue
            fall = 0.12
            ca, sa = math.cos(k["a"]), math.sin(k["a"])
            def dagger(cx, cy, al):
                pts = [(0, 14), (-5, -6), (0, -34), (5, -6)]
                rot = [(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in pts]
                pygame.draw.polygon(scr, (int(215 * al), int(215 * al), int(235 * al)), rot)
                g1 = (cx + (-9) * ca - (-6) * sa, cy + (-9) * sa + (-6) * ca)
                g2 = (cx + 9 * ca - (-6) * sa, cy + 9 * sa + (-6) * ca)
                pygame.draw.line(scr, (int(120 * al), int(20 * al), int(30 * al)), g1, g2, 3)
                pygame.draw.polygon(scr, (int(200 * al), int(10 * al), int(25 * al)), [rot[0], rot[1], (cx + (-2) * ca - (-16) * sa, cy + (-2) * sa + (-16) * ca), (cx + 2 * ca - (-16) * sa, cy + 2 * sa + (-16) * ca), rot[3]])
                pygame.draw.line(scr, (int(60 * al), int(30 * al), int(30 * al)), (cx, cy + 14), (cx, cy + 26), 4)
            if age < fall:
                p = age / fall
                yy = k["y"] - 180 * (1 - p) ** 1.5
                for j in (3, 2, 1):
                    dagger(k["x"], yy - 40 * j * (1 - p), 0.25 + 0.15 * (3 - j))
                dagger(k["x"], yy, 1.0)
            else:
                a = max(0.0, 1 - (age - fall) / (0.7 - fall))
                if age < fall + 0.25:
                    dagger(k["x"], k["y"] - 6, a)
                pygame.draw.ellipse(scr, (int(130 * a) + 20, 4, 12), pygame.Rect(int(k["x"] - 12 * (1.3 - a * 0.3)), int(k["y"] - 4), int(24 * (1.3 - a * 0.3)), 9))
                if k.get("hit") and age < fall + 0.1:
                    pygame.draw.line(scr, (255, 220, 220), (int(k["x"] - 14), int(k["y"] - 14)), (int(k["x"] + 14), int(k["y"] + 14)), 3)
        # 입자
        for q in getattr(self, "dc_p", None) or []:
            age = t - q["t0"]
            if age < 0 or age >= q["life"]:
                continue
            pr = age / q["life"]
            if q["k"] == "dot":
                x = q["x"] + q["vx"] * age
                y = q["y"] + q["vy"] * age + 260 * age * age
                r = max(1, int(q["r"] * (1 - pr)))
                c = q["col"]
                f = 1 - 0.55 * pr
                pygame.draw.circle(scr, (int(c[0] * f), int(c[1] * f), int(c[2] * f)), (int(x), int(y)), r)
            elif q["k"] == "ring":
                r = int(q["r"] * (1 - (1 - pr) ** 2))
                if r > 2:
                    pygame.draw.circle(scr, q["col"], (int(q["x"]), int(q["y"])), r, max(1, int(5 * (1 - pr))))
            elif q["k"] == "slash":
                R_ = int(q["r"])
                rect = pygame.Rect(int(q["x"] - R_), int(q["y"] - R_), R_ * 2, R_ * 2)
                a0 = -q["a"] - 0.9 + pr * 0.5
                try:
                    pygame.draw.arc(scr, q["col"], rect, a0, a0 + 1.5, max(1, int(5 * (1 - pr))))
                except Exception:
                    pass

    def update_turrets(self, dt):''')
rep('        self.draw_cheater_walls()\n', '        self.draw_cheater_walls()\n        self.draw_dc_fx()\n')

rep('        if _camT is not None:\n            self._cam_apply(_camT)\n', '        self.draw_dc_top()\n        if _camT is not None:\n            self._cam_apply(_camT)\n')
