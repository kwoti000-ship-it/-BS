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
        base = me.radius * Z + 20
        now = self.time
        ang = math.atan2(d[1], d[0])
        ca, sa = math.cos(ang), math.sin(ang)
        for i in range(1):                    # 작은 갈매기 하나
            ph = (now * 3.2 - i * 0.33) % 1.0
            dist = base + 2 * math.sin(now * 6)
            sz = 6
            cx, cy = sx + ca * dist, sy + sa * dist
            tip = (cx + ca * sz, cy + sa * sz)
            b1 = (cx - ca * sz * 0.5 - sa * sz, cy - sa * sz * 0.5 + ca * sz)
            b2 = (cx - ca * sz * 0.5 + sa * sz, cy - sa * sz * 0.5 - ca * sz)
            al = 150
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


# 5) 오브(파워업 구슬): 한국어 이름 + 크고 선명한 구슬 + 먹은 효과 표시
rep('return (90, 220, 255), "SPD"', 'return (90, 220, 255), "속도"')
rep('return (255, 240, 120), "AS"', 'return (255, 240, 120), "공속"')
rep('return (120, 255, 150), "HEAL"', 'return (120, 255, 150), "회복"')
rep('return (255, 150, 120), "DMG"', 'return (255, 150, 120), "공격"')
rep('return (180, 100, 255), "HC"', 'return (180, 100, 255), "하이퍼"')
rep('return (200, 200, 255), "SH"', 'return (200, 200, 255), "쉴드"')
rep('return (255, 200, 100), "CD"', 'return (255, 200, 100), "쿨초기"')
rep('return (200, 60, 90), "LS"', 'return (200, 60, 90), "흡혈"')
rep('return (255, 80, 200), "CR"', 'return (255, 80, 200), "치명"')
rep('return (120, 180, 255), "RG"', 'return (120, 180, 255), "사거리"')
rep('return (160, 255, 120), "RN"', 'return (160, 255, 120), "재생"')
rep('        if hasattr(self, "damage_texts"):\n            self.damage_texts.append([player.pos.copy(), label, col, 1.0])\n        if hasattr(self, "skill_fx"):\n            self.skill_fx.append([pos.copy(), 0.0, 45.0, col, 0.35])',
    '        if hasattr(self, "skill_fx"):\n            self.skill_fx.append([pos.copy(), 0.0, 45.0, col, 0.35])')

_ORB_NEW = '''    _ORB_CACHE = {}

    def _orb_surface(self, kind):
        c = World._ORB_CACHE.get(kind)
        if c is not None:
            return c
        col, label = self.get_powerup_style(kind)
        R = 20
        S = 4                                   # 4배로 그려서 줄이면 테두리가 매끈함
        big = pygame.Surface(((R * 2 + 12) * S, (R * 2 + 12) * S), pygame.SRCALPHA)
        c0 = (R + 6) * S
        pygame.draw.circle(big, (0, 0, 0, 120), (c0 + 2 * S, c0 + 3 * S), R * S)
        pygame.draw.circle(big, (255, 255, 255, 255), (c0, c0), R * S)
        dark = tuple(int(v * 0.45) for v in col)
        pygame.draw.circle(big, (*dark, 255), (c0, c0), (R - 2) * S)
        steps = 14
        for k in range(steps):                  # 안쪽으로 갈수록 밝아지는 구 느낌
            f = k / (steps - 1.0)
            rr = int((R - 3) * S * (1.0 - f * 0.78))
            cc = tuple(min(255, int(dark[i] + (col[i] - dark[i]) * min(1.0, f * 1.4) + (255 - col[i]) * max(0.0, f - 0.7) * 0.9)) for i in range(3))
            pygame.draw.circle(big, (*cc, 255), (c0 - int(f * 4 * S), c0 - int(f * 5 * S)), max(1, rr))
        pygame.draw.circle(big, (255, 255, 255, 235), (c0 - 7 * S, c0 - 9 * S), 3 * S)
        pygame.draw.circle(big, (255, 255, 255, 120), (c0 - 3 * S, c0 - 11 * S), 2 * S)
        surf = pygame.transform.smoothscale(big, (R * 2 + 12, R * 2 + 12))
        f = self.get_font(12 if len(label) <= 2 else 10, True)
        tx = f.render(label, True, (255, 255, 255))
        sh = f.render(label, True, (10, 10, 20))
        cx, cy = (R * 2 + 12) // 2, (R * 2 + 12) // 2 + 2
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            surf.blit(sh, (cx - sh.get_width() // 2 + dx, cy - sh.get_height() // 2 + dy))
        surf.blit(tx, (cx - tx.get_width() // 2, cy - tx.get_height() // 2))
        World._ORB_CACHE[kind] = surf
        return surf

    def draw_powerups(self):
        for pos, kind in self.powerups:
            col, label = self.get_powerup_style(kind)
            y_off = math.sin(self.time * 3.0 + pos.x * 0.01) * 5.0
            cx, cy = int(pos.x), int(pos.y + y_off)
            ph = (self.time * 1.3 + pos.x * 0.003) % 1.0          # 퍼져나가는 링
            rr = int(22 + 18 * ph)
            ring = self.get_cached_surface(rr * 2 + 6, rr * 2 + 6)
            pygame.draw.circle(ring, (*col, int(150 * (1.0 - ph))), (rr + 3, rr + 3), rr, 3)
            self.screen.blit(ring, (cx - rr - 3, cy - rr - 3))
            orb = self._orb_surface(kind)
            self.screen.blit(orb, (cx - orb.get_width() // 2, cy - orb.get_height() // 2))
            for k in range(2):                                      # 공전하는 반짝이
                a0 = self.time * 2.4 + k * math.pi
                sx, sy = cx + math.cos(a0) * 27, cy + math.sin(a0) * 11
                pygame.draw.circle(self.screen, (255, 255, 255), (int(sx), int(sy)), 2)

    _BUFFS = (("speed_boost_until", "속도", (90, 220, 255)), ("attack_boost_until", "공속", (255, 240, 120)),
              ("damage_boost_until", "공격", (255, 150, 120)), ("shield_until", "쉴드", (200, 200, 255)),
              ("lifesteal_until", "흡혈", (220, 70, 100)), ("crit_until", "치명", (255, 80, 200)),
              ("range_until", "사거리", (120, 180, 255)), ("regen_until", "재생", (160, 255, 120)),
              ("hyper_charge_until", "하이퍼", (180, 100, 255)))

    def _draw_buffs(self, p):
        # 먹은 오브 효과를 캐릭터 발밑에 이름+남은 시간으로 표시
        items = []
        for attr, nm, col in self._BUFFS:
            rem = getattr(p, attr, 0.0) - self.time
            if attr == "hyper_charge_until" and not getattr(p, "hyper_charge_active", False):
                continue
            if 0.0 < rem <= 20.0:
                items.append((nm, col, rem))
        if not items:
            return
        f = self.get_font(11, True)
        w = 40
        x0 = int(p.pos.x - len(items) * w / 2.0)
        y = int(p.pos.y + p.radius + 30)
        for i, (nm, col, rem) in enumerate(items[:5]):
            r = pygame.Rect(x0 + i * w, y, w - 3, 14)
            pygame.draw.rect(self.screen, (10, 12, 24), r, border_radius=6)
            fr = max(0.0, min(1.0, rem / 10.0))
            pygame.draw.rect(self.screen, col, (r.x + 1, r.y + 1, max(2, int((r.w - 2) * fr)), r.h - 2), border_radius=5)
            tx = f.render(nm, True, (255, 255, 255))
            sh = f.render(nm, True, (0, 0, 0))
            self.screen.blit(sh, (r.centerx - tx.get_width() // 2 + 1, r.centery - tx.get_height() // 2 + 1))
            self.screen.blit(tx, (r.centerx - tx.get_width() // 2, r.centery - tx.get_height() // 2))

'''
_a = src.index("    def draw_powerups(self):\n")
_b = src.index("    def draw_players(self):\n")
src = src[:_a] + _ORB_NEW + src[_b:]
rep("            if not hide:\n                p.draw(self.screen)\n",
    "            if not hide:\n                p.draw(self.screen)\n                try:\n                    self._draw_buffs(p)\n                except Exception:\n                    pass\n")
rep("        _hudz = False\n        if _hudz:\n",
    "        try:\n            import netplay as _npp\n            _npp.local_pin_frame(self, self.screen)\n        except Exception:\n            pass\n        _hudz = False\n        if _hudz:\n")


# 6) 대미지·대사·효과 텍스트: 합치기 + 개수 제한 + 화면 밖이면 가장자리에 붙여서 표시 + 렌더 캐시(렉 방지)
_DT_NEW = """    def draw_damage_texts(self):
        lst = self.damage_texts
        if not lst:
            return
        if len(lst) > 90:                      # 너무 많이 쌓이면 오래된 것부터 버림
            lst.sort(key=lambda e: e[3])
            del lst[:len(lst) - 90]
        res_scale = self._text_res_scale()
        cache = self.__dict__.setdefault("_dt_cache", {})
        if len(cache) > 500:
            cache.clear()
        cr = getattr(self, "_cam_rect", None) if getattr(self, "_cam_on", False) else None
        if cr is None:
            cr = pygame.Rect(0, 0, WIDTH, HEIGHT)
        zoom = WIDTH / float(max(1, cr.w))
        # 1) 근처(반경 70) 같은 색의 숫자 대미지는 합산, 같은 대사는 ×N 으로 합침
        groups = []
        for e in lst:
            pos = e[0]
            for g in groups:
                if (g["pos"] - pos).length_squared() < 4900:
                    g["items"].append(e)
                    break
            else:
                groups.append({"pos": pos, "items": [e]})
        # 대미지 숫자: 짧은 간격으로 계속 들어오는 딜은 한 숫자에 계속 더해짐 (1+1=2)
        import time as _tm3
        nowc = _tm3.time()
        combos = self.__dict__.setdefault("_combos", [])
        seen = self.__dict__.setdefault("_dmg_seen", set())
        cur_ids = set()
        for e in lst:
            if not self._is_damage_num(e[1]):
                continue
            cur_ids.add(id(e))
            if id(e) in seen:
                continue
            try:
                v = abs(int(float(e[1])))
            except ValueError:
                continue
            best = None
            for c in combos:
                if nowc - c["last"] < 0.7 and (c["pos"] - e[0]).length_squared() < 120 * 120:
                    best = c
                    break
            if best is None:
                best = {"pos": e[0].copy(), "total": 0, "last": nowc, "t0": nowc, "hit": nowc}
                combos.append(best)
            best["total"] += v
            best["last"] = nowc
            best["hit"] = nowc
            best["pos"] = best["pos"] * 0.7 + e[0] * 0.3
        self._dmg_seen = seen & cur_ids | cur_ids
        combos[:] = [c for c in combos if nowc - c["last"] < 1.1][-12:]
        for c in combos:
            since = nowc - c["last"]
            val = c["total"]
            tt = min(1.0, val / 1500.0)
            fsize = int((36 + 30 * tt) * res_scale)
            pop = 1.0 + 0.45 * max(0.0, 1 - (nowc - c["hit"]) / 0.12)
            fsize = int(fsize * pop / max(1.0, zoom ** 0.25))
            fsize = max(28, min(100, fsize // 3 * 3))
            col = (255, 255 - int(150 * tt), 90 - int(60 * tt))
            key = ("%d" % val, col, fsize, False)
            srf = cache.get(key)
            if srf is None:
                f = self.get_font(fsize, True)
                main = f.render(key[0], True, col); ink = f.render(key[0], True, (10, 8, 16))
                th = max(2, fsize // 11)
                srf = pygame.Surface((main.get_width() + th * 2 + 6, main.get_height() + th * 2 + 6), pygame.SRCALPHA)
                for dx in range(-th, th + 1):
                    for dy in range(-th, th + 1):
                        if dx * dx + dy * dy <= th * th + 1 and (dx or dy):
                            srf.blit(ink, (th + 3 + dx, th + 3 + dy))
                srf.blit(main, (th + 3, th + 3))
                cache[key] = srf
            a = 255 if since < 0.75 else int(255 * max(0.0, 1 - (since - 0.75) / 0.35))
            s2 = srf
            if zoom > 1.05:
                s2 = pygame.transform.scale(srf, (max(2, int(srf.get_width() / zoom)), max(2, int(srf.get_height() / zoom))))
            if a < 255:
                s2 = s2.copy() if s2 is srf else s2
                s2.set_alpha(a)
            sh = 4.0 * max(0.0, 1 - (nowc - c["hit"]) / 0.1)
            x = c["pos"].x + math.sin(nowc * 70) * sh
            y = c["pos"].y - 52 - since * 30
            w2, h2 = s2.get_width() / 2, s2.get_height() / 2
            x = max(cr.x + w2 + 6, min(cr.right - w2 - 6, x))
            y = max(cr.y + h2 + 6, min(cr.bottom - h2 - 6, y))
            self.screen.blit(s2, (int(x - w2), int(y - h2)))
        for g in groups:
            merged = {}
            order = []
            for e in g["items"]:
                txt, col, life = e[1], e[2], e[3]
                opts = e[4] if len(e) >= 5 else {}
                num = self._is_damage_num(txt)
                k = ("#", tuple(col)) if num else (txt, tuple(col))
                m = merged.get(k)
                if m is None:
                    m = merged[k] = {"txt": txt, "col": col, "life": life, "n": 0, "sum": 0, "num": num, "opts": opts, "pos": e[0], "new": life}
                    order.append(k)
                m["n"] += 1
                if num:
                    try:
                        m["sum"] += abs(int(float(txt)))
                    except ValueError:
                        pass
                m["new"] = max(m["new"], life)
                if life > m["life"]:
                    m["life"] = life
                    m["pos"] = e[0]
            items = []
            subs = self.__dict__.setdefault("_subs", {})
            import time as _tm2; nowt = _tm2.time()
            for k in order:
                m = merged[k]
                if m["num"]:
                    continue
                _tx = m["txt"].strip()
                if len(_tx) <= 7 and _tx.count(" ") <= 1:     # 짧은 효과 단어(퍼펙트!, 회피, 각성…)는 캐릭터 위에
                    items.append(m)
                    continue
                sd = subs.get(m["txt"])
                if sd is None:
                    _ids = set(id(e) for e in g["items"] if e[1] == m["txt"])
                    subs[m["txt"]] = {"col": m["col"], "t0": nowt, "last": nowt, "n": len(_ids), "seen": _ids}
                else:
                    ids = set(id(e) for e in g["items"] if e[1] == m["txt"])
                    new = len(ids - sd["seen"])
                    if new:
                        sd["n"] += new
                        sd["last"] = nowt
                    sd["seen"] |= ids
                    if len(sd["seen"]) > 400:
                        sd["seen"] = ids
            items.sort(key=lambda m: (not m["num"], m["life"]), reverse=True)
            items = items[:5]                  # 한 자리에서 최대 5줄
            stack = 0.0
            g_life = max([mm["life"] for mm in items] + [0.0])
            for idx, m in enumerate(items):
                life = max(0.0, min(1.0, m["life"]))
                a = int(255 * min(1.0, life * 2.2))
                if a <= 8:
                    continue
                bordered = m["opts"].get("border", False)
                if m["num"]:
                    val = m["sum"]
                    text = "%d" % val                      # 합계 숫자 하나로
                    tt = min(1.0, val / 1500.0)
                    fsize = int((34 + 30 * tt) * res_scale)
                    _h = (255, 255 - int(150 * tt), 90 - int(60 * tt))   # 작으면 노랑 → 크면 주황·빨강
                    col = _h if tuple(m["col"])[:3] in ((255, 80, 80), (255, 60, 60), (255, 100, 100)) or True else m["col"]
                else:
                    text = m["txt"] if m["n"] == 1 else "%s ×%d" % (m["txt"], m["n"])
                    fsize = int((34 if bordered else 30) * res_scale)
                    col = m["col"]
                pop = 1.0 + 0.55 * max(0.0, (m["new"] - 0.8) / 0.2)    # 새로 맞을 때마다 펑 커짐
                fsize = int(fsize * pop / max(1.0, zoom ** 0.25))
                fsize = max(26, min(96, fsize // 3 * 3))
                key = (text, tuple(col), fsize, bordered)
                srf = cache.get(key)
                if srf is None:
                    f = self.get_font(fsize, True)
                    main = f.render(text, True, col)
                    ink = f.render(text, True, (10, 8, 16))
                    th = max(2, fsize // 12)
                    srf = pygame.Surface((main.get_width() + th * 2 + 16, main.get_height() + th * 2 + 10), pygame.SRCALPHA)
                    ox, oy = th + 8, th + 5
                    if bordered:
                        bc = m["opts"].get("border_col", (220, 120, 255))
                        br = srf.get_rect().inflate(-2, -2)
                        pygame.draw.rect(srf, (12, 4, 20, 170), br, border_radius=10)
                        pygame.draw.rect(srf, (*bc, 255), br, 3, border_radius=10)
                    for dx in range(-th, th + 1):
                        for dy in range(-th, th + 1):
                            if dx * dx + dy * dy <= th * th + 1 and (dx or dy):
                                srf.blit(ink, (ox + dx, oy + dy))
                    srf.blit(main, (ox, oy))
                    cache[key] = srf
                shake = 4.0 * max(0.0, (m["new"] - 0.85) / 0.15) if m["num"] else 0.0
                x = m["pos"].x + math.sin(self.time * 60.0 + idx) * shake
                y = m["pos"].y - 40 - stack - (1.0 - min(1.0, g_life)) * 26 - srf.get_height() / 2
                stack += srf.get_height() * 0.82 / max(1.0, zoom)
                w2, h2 = srf.get_width() / 2, srf.get_height() / 2
                # 화면(카메라) 밖이면 가장자리에 붙여서 보여줌
                mg = 6
                x = max(cr.x + w2 / zoom + mg, min(cr.right - w2 / zoom - mg, x))
                y = max(cr.y + h2 / zoom + mg, min(cr.bottom - h2 / zoom - mg, y))
                if a < 255:
                    s2 = srf.copy()
                    s2.set_alpha(a)
                else:
                    s2 = srf
                if zoom > 1.05:                 # 확대 화면에선 글자를 줄여 그려야 최종 크기가 맞음
                    s2 = pygame.transform.scale(s2, (max(2, int(srf.get_width() / zoom)), max(2, int(srf.get_height() / zoom))))
                    w2, h2 = s2.get_width() / 2, s2.get_height() / 2
                self.screen.blit(s2, (int(x - w2), int(y - h2)))

"""
i = src.index("    def draw_damage_texts(self):")
j = src.index("    def draw_hud(self):", i)
src = src[:i] + _DT_NEW + src[j:]


# 7) 대사·효과 텍스트는 화면 중앙 아래 자막으로
_SUB_FN = """    def draw_subtitles(self):
        subs = getattr(self, "_subs", None)
        if not subs:
            return
        scr = getattr(self, "_real_screen", None) or self.screen
        W_, H_ = scr.get_size()
        import time as _tm2
        now = _tm2.time()
        for k in [k for k, v in subs.items() if now - v["last"] > 1.9]:
            del subs[k]
        act = sorted(subs.items(), key=lambda kv: kv[1]["last"], reverse=True)[:2]
        cache = self.__dict__.setdefault("_sub_cache", {})
        if len(cache) > 200:
            cache.clear()
        base_y = H_ - int(H_ * 0.13)
        for row, (txt, v) in enumerate(act):
            age = now - v["t0"]
            since = now - v["last"]
            label = txt if v["n"] <= 1 else "%s  ×%d" % (txt, v["n"])
            key = (label, tuple(v["col"]))
            srf = cache.get(key)
            if srf is None:
                f = self.get_font(int(32 * max(0.8, min(1.4, H_ / 1080.0 * 1.15))), True)
                main = f.render(label, True, v["col"])
                ink = f.render(label, True, (8, 6, 14))
                pw, ph = main.get_width() + 36, main.get_height() + 10
                srf = pygame.Surface((pw, ph), pygame.SRCALPHA)
                pygame.draw.rect(srf, (6, 8, 18, 150), srf.get_rect(), border_radius=12)
                pygame.draw.rect(srf, (*v["col"], 255), pygame.Rect(0, ph - 3, pw, 3), border_radius=2)
                for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)):
                    srf.blit(ink, (18 + dx, 5 + dy))
                srf.blit(main, (18, 5))
                cache[key] = srf
            ent = min(1.0, age / 0.18)
            ent = 1 - (1 - ent) ** 3
            fade = 1.0 if since < 1.4 else max(0.0, 1 - (since - 1.4) / 0.5)
            pop = 1.0 + 0.18 * max(0.0, 1 - since / 0.15)            # 반복될 때마다 톡 튀김
            s2 = srf
            if abs(pop - 1.0) > 0.01:
                s2 = pygame.transform.smoothscale(srf, (int(srf.get_width() * pop), int(srf.get_height() * pop)))
            if fade < 1 or ent < 1:
                s2 = s2.copy() if s2 is srf else s2
                s2.set_alpha(int(255 * fade * ent))
            y = base_y - row * (srf.get_height() + 6) + int((1 - ent) * 24)
            scr.blit(s2, (W_ // 2 - s2.get_width() // 2, y - s2.get_height() // 2))

"""
i = src.index("    def draw_hud(self):")
src = src[:i] + _SUB_FN + src[i:]
rep("        try:\n            import netplay as _npp\n            _npp.local_pin_frame(self, self.screen)\n",
    "        try:\n            self.draw_subtitles()\n        except Exception:\n            pass\n        try:\n            import netplay as _npp\n            _npp.local_pin_frame(self, self.screen)\n")


# 8) 온라인 전용 모드 + 듀얼 하이스트
rep('            duel_mode = random.choice(["gemgrab", "knockout", "hotzone"])',
    '            duel_mode = random.choice(["gemgrab", "knockout", "hotzone", "heist"])')
rep('            mode = ("competitive" if online_sess.comp else "duel") if online_sess.n == 2 else "online3p"',
    '            mode = ("competitive" if online_sess.comp == 1 else "duel") if online_sess.n == 2 else "online3p"')
rep("            competitive_lineups = (team0_selected, team1_selected)\n",
    "            competitive_lineups = (team0_selected, team1_selected)\n")
rep("        online_sess = None\n        if mode == \"online_duel\":\n",
    "        online_sess = None\n        if NETPLAY is not None:\n            NETPLAY.ONLINE_MOD[0] = 0\n        if mode == \"online_duel\":\n")
rep("            mode = (\"competitive\" if online_sess.comp == 1 else \"duel\") if online_sess.n == 2 else \"online3p\"\n",
    "            mode = (\"competitive\" if online_sess.comp == 1 else \"duel\") if online_sess.n == 2 else \"online3p\"\n            NETPLAY.ONLINE_MOD[0] = online_sess.comp if online_sess.n == 2 else 0\n")
rep("        self.last_real_dt = dt\n        dt *= getattr(self, \"time_scale\", 1.0)\n        self.time += dt\n",
    "        self.last_real_dt = dt\n        dt *= getattr(self, \"time_scale\", 1.0)\n        self.time += dt\n        if NETPLAY is not None and NETPLAY.ONLINE_MOD[0] >= 2:\n            NETPLAY.mod_apply(self)\n")
rep("    def take_damage(self, dmg, attacker):\n        if self.archetype != \"death_creator\"",
    "    def take_damage(self, dmg, attacker):\n        _md = getattr(self.world, 'mod_dmg', 1.0)\n        if _md != 1.0 and attacker is not None and attacker is not self:\n            dmg = dmg * _md\n        if self.archetype != \"death_creator\"")


# 9) 온라인 팀전 (3~6명, 릴레이 분담)
rep('            mode = ("competitive" if online_sess.comp == 1 else "duel") if online_sess.n == 2 else "online3p"\n            NETPLAY.ONLINE_MOD[0] = online_sess.comp if online_sess.n == 2 else 0\n',
    '            mode = "competitive" if online_sess.comp == 1 else "duel"\n            NETPLAY.ONLINE_MOD[0] = online_sess.comp\n            NETPLAY.TEAM_N[0] = online_sess.n if online_sess.n >= 3 else 0\n')
rep("        if NETPLAY is not None:\n            NETPLAY.ONLINE_MOD[0] = 0\n",
    "        if NETPLAY is not None:\n            NETPLAY.ONLINE_MOD[0] = 0\n            NETPLAY.TEAM_N[0] = 0\n")
rep("        if NETPLAY is not None and NETPLAY.ONLINE_MOD[0] >= 2:\n            NETPLAY.mod_apply(self)\n",
    "        if NETPLAY is not None and NETPLAY.ONLINE_MOD[0] >= 2:\n            NETPLAY.mod_apply(self)\n        if NETPLAY is not None and NETPLAY.TEAM_N[0]:\n            NETPLAY.team_flags(self)\n")
rep("            if not (p.is_human and p in self.humans):\n                p.update_ai(dt)\n",
    "            if not (p.is_human and p in self.humans) or getattr(p, 'net_ai', False):\n                p.update_ai(dt)\n")
rep("        if not self.alive or self.is_human:\n",
    "        if not self.alive or (self.is_human and not getattr(self, 'net_ai', False)):\n")
rep("            h.respawn_if_needed()\n            if not h.alive:\n                continue\n",
    "            h.respawn_if_needed()\n            if not h.alive or getattr(h, 'net_ai', False):\n                continue\n")
rep("            if _cn is not None and not _remote:\n                _cn.send_pick(arch)\n",
    "            if _cn is not None and not _remote:\n                if _cn.send_pick(arch) is False:\n                    temp_select_idx = None\n                    return\n")
rep("            for _ra in _cn.pop_picks():\n",
    "            if _cn.s.host and getattr(_cn, 'multi', False):\n                for _tm, _rq in _cn.pop_requests():\n                    if _cn.team_turn(phase, current_picker, _tm) and _rq in archetypes and _rq not in (p1_bans + p2_bans + p1_picks + p2_picks):\n                        _cn.send_pick(_rq)\n                        _cn.picks.append(_rq)\n            for _ra in _cn.pop_picks():\n")
rep("            competitive_loadouts = {_t: [random_loadout_for_brawler(_a) for _a in competitive_lineups[_t]] for _t in (0, 1)}\n            if competitive_loadouts is not None and online_sess is not None:\n",
    "            if online_sess is not None and online_sess.n >= 3:\n                random.seed(online_sess.seed ^ 0x7171)\n            competitive_loadouts = {_t: [random_loadout_for_brawler(_a) for _a in competitive_lineups[_t]] for _t in (0, 1)}\n            if competitive_loadouts is not None and online_sess is not None and online_sess.n == 2:\n")


# 10) 독가스 체력비례 · 화면 흔들림/섬광 완화 · HUD 숫자 정리 · 자막 위치
rep("                if d > self.gas_radius:\n                    p.take_damage(90*dt, None)\n",
    "                if d > self.gas_radius:\n                    p.take_damage(max(60.0, p.max_hp * 0.08) * dt, None)      # 최대 체력의 8%/초\n")
rep("    def trigger_shake(self, magnitude=12, duration=0.25):\n        self.screen_shake_until = max(self.screen_shake_until, self.time + max(0.0, duration))\n        self.screen_shake_mag = max(self.screen_shake_mag, int(magnitude))\n",
    "    def trigger_shake(self, magnitude=12, duration=0.25):\n        magnitude = min(9.0, magnitude * 0.45)                     # 흔들림 약하게\n        duration = min(0.3, duration)\n        if self.time - getattr(self, '_last_shake_t', -9) < 0.4 and magnitude <= self.screen_shake_mag:\n            return                                                    # 너무 자주 흔들지 않기\n        self._last_shake_t = self.time\n        self.screen_shake_until = max(self.screen_shake_until, self.time + max(0.0, duration))\n        self.screen_shake_mag = max(self.screen_shake_mag, int(magnitude))\n")
rep("    def trigger_flash(self, color=(255,255,255), duration=0.15):\n        self.screen_flash_until = max(self.screen_flash_until, self.time + max(0.0, duration))\n",
    "    def trigger_flash(self, color=(255,255,255), duration=0.15):\n        if self.time - getattr(self, '_last_flash_t', -9) < 0.6:\n            return                                                    # 깜빡임 연속 방지\n        self._last_flash_t = self.time\n        duration = min(0.12, duration)\n        self.screen_flash_until = max(self.screen_flash_until, self.time + max(0.0, duration))\n")
rep("            flash_a = int(min(180, 240 * max(0.0, ft / 0.25)))\n",
    "            flash_a = int(min(70, 140 * max(0.0, ft / 0.25)))\n")
rep('        if gas_info > 0:\n            g_str = f"자기장: {gas_info:.1f}s"\n',
    '        if 0 < gas_info < 600:\n            g_str = f"자기장 {int(gas_info)}초"\n')
rep('            hp_str = f"{int(p.hp)} / {p.max_hp}"', '            hp_str = f"{int(p.hp)} / {int(p.max_hp)}"')
rep("        base_y = H_ - int(H_ * 0.13)\n", "        base_y = int(H_ * 0.2)\n")
rep("            y = base_y - row * (srf.get_height() + 6) + int((1 - ent) * 24)\n", "            y = base_y + row * (srf.get_height() + 6) - int((1 - ent) * 24)\n")
