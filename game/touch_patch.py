# -*- coding: utf-8 -*-
# 모바일: 모든 모드 카메라 줌 / 쿨타임 기반 버튼 / 이동방향 표시 / 줌 화질 / 꾹 누르면 연타  (extra_patch 다음에 exec)

# 1) 카메라 줌: 온라인·로컬·2P·3인 상관없이 항상 내 브롤러 중심 (모바일)
rep('''        if self.is_3p:
            return None
        ctrl = getattr(self, "cam_control", None)
        if ctrl is None:
            if self.two_players or self.is_training and False:
                return None
            ctrl = "wasd"
''', '''        ctrl = getattr(self, "cam_control", None) or "wasd"
''')

# 2) 꾹 누르면 연타: E 스킬도 누르고 있는 동안 계속 시전 시도 (쿨타임은 cast_skill_e 가 검사)
rep('            pressed_e = use_e_key and not getattr(h, "prev_e_key", False)\n',
    '            pressed_e = use_e_key\n')

# 3) 줌 화질: 부드럽게 확대 (너무 느린 기기는 자동으로 빠른 방식으로 내림)
rep('''        if dst.get_size() == (WIDTH, HEIGHT):
            pygame.transform.scale(src, (WIDTH, HEIGHT), dst)
        else:
            dst.blit(pygame.transform.scale(src, (WIDTH, HEIGHT)), (0, 0))
        self.screen = self._real_screen
''', '''        import time as _tm
        _t0 = _tm.perf_counter()
        if getattr(self, "_zoom_hq", True):
            big = pygame.transform.smoothscale(src, (WIDTH, HEIGHT))
            dst.blit(big, (0, 0))
            _dt = _tm.perf_counter() - _t0
            self._zoom_avg = getattr(self, "_zoom_avg", _dt) * 0.9 + _dt * 0.1
            if getattr(self, "_zoom_n", 0) > 40 and self._zoom_avg > 0.018:
                self._zoom_hq = False             # 기기가 못 버티면 빠른 방식으로
            self._zoom_n = getattr(self, "_zoom_n", 0) + 1
        elif dst.get_size() == (WIDTH, HEIGHT):
            pygame.transform.scale(src, (WIDTH, HEIGHT), dst)
        else:
            dst.blit(pygame.transform.scale(src, (WIDTH, HEIGHT)), (0, 0))
        self.screen = self._real_screen
''')

# 4) 쿨타임 상태 동기화 + 이동방향 화살표
rep("    def _draw_markers(self):\n",
'''    def _find_me(self):
        ctrl = getattr(self, "cam_control", None) or "wasd"
        me = None
        for p in self.players:
            if getattr(p, "control", None) == ctrl and p.alive:
                me = p
        return me

    def _touch_sync(self):
        me = self._find_me()
        if me is None or self.state != "playing":
            TOUCHUI.CD = None
            return
        t = self.time
        sil = t < getattr(me, "skill_silence_until", 0.0) or t < getattr(me, "frozen_until", 0.0)
        cd = {}
        for k, attr in (("q", "skill_q"), ("e", "skill_e")):
            sk = getattr(me, attr, None)
            if sk is None and k == "q":
                sk = getattr(me, "skill", None)
            if sk is None:
                cd[k] = None
                continue
            rem = max(0.0, sk.ready_at - t)
            cd[k] = (rem, float(sk.cooldown), rem <= 0.0 and not sil)
        rem = max(0.0, getattr(me, "blink_ready_at", 0.0) - t)
        tot = max(rem, float(getattr(me, "blink_cooldown", 0.0) or 8.0))
        cd["f"] = (rem, tot, rem <= 0.0 and t >= getattr(me, "frozen_until", 0.0))
        TOUCHUI.CD = cd

    def _draw_move_arrow(self):
        d = TOUCHUI.move_dir() if TOUCHUI.OVERLAY else None
        me = self._find_me()
        if d is None or me is None or not getattr(self, "_cam_on", False):
            return
        Z = self.CAM_ZOOM
        r = self._cam_rect
        sx = (me.pos.x - r.x) * Z
        sy = (me.pos.y - r.y) * Z
        base = me.radius * Z + 26
        now = self.time
        ang = math.atan2(d[1], d[0])
        ca, sa = math.cos(ang), math.sin(ang)
        for i in range(3):                    # 점점 커지는 갈매기 3개 (살짝 흐르는 애니메이션)
            ph = (now * 3.2 - i * 0.33) % 1.0
            dist = base + i * 20 + 4 * math.sin(now * 8)
            sz = 9 + i * 3
            cx, cy = sx + ca * dist, sy + sa * dist
            tip = (cx + ca * sz, cy + sa * sz)
            b1 = (cx - ca * sz * 0.5 - sa * sz, cy - sa * sz * 0.5 + ca * sz)
            b2 = (cx - ca * sz * 0.5 + sa * sz, cy - sa * sz * 0.5 - ca * sz)
            al = int(130 + 100 * (1.0 - ph) * (i + 1) / 3)
            sfc = pygame.Surface((int(sz * 3) + 8, int(sz * 3) + 8), pygame.SRCALPHA)
            o = (sz * 1.5 + 4 - cx, sz * 1.5 + 4 - cy)
            pts = [(tip[0] + o[0], tip[1] + o[1]), (b1[0] + o[0], b1[1] + o[1]), (cx + o[0] - ca * sz * 0.1, cy + o[1] - sa * sz * 0.1), (b2[0] + o[0], b2[1] + o[1])]
            pygame.draw.polygon(sfc, (0, 0, 0, min(255, al)), pts)
            inner = [(pts[0][0] * 0.0 + (p[0] - (sz * 1.5 + 4)) * 0.7 + sz * 1.5 + 4, (p[1] - (sz * 1.5 + 4)) * 0.7 + sz * 1.5 + 4) for p in pts]
            pygame.draw.polygon(sfc, (255, 255, 255, min(255, al)), inner)
            self.screen.blit(sfc, (cx - sz * 1.5 - 4, cy - sz * 1.5 - 4))

    def _draw_markers(self):
''')
rep("            try:\n                self._draw_markers()\n            except Exception:\n                pass\n",
    "            try:\n                self._touch_sync()\n                self._draw_markers()\n                self._draw_move_arrow()\n            except Exception:\n                pass\n")
