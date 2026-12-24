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
    '            mode = "online3p" if online_sess.comp == 3 else ("competitive" if online_sess.comp == 1 else "duel")\n            NETPLAY.ONLINE_MOD[0] = 0 if online_sess.comp == 3 else online_sess.comp\n            NETPLAY.TEAM_N[0] = online_sess.n if (online_sess.n >= 3 and online_sess.comp != 3) else 0\n')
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


# 11) v45 밸런스 패치
rep("            self.sans_dodge_chance = 0.99\n", "            self.sans_dodge_chance = 1.0 - 0.01 / 1.75      # 맞을 확률 1.75배 낮춤 (99% → 99.43%)\n")
rep("            if random.random() < 0.35 or self.world.time < getattr(self, \"full_rage_hidden_invincible_until\", 0.0):",
    "            if random.random() < 0.25 or self.world.time < getattr(self, \"full_rage_hidden_invincible_until\", 0.0):")
rep("            self.full_rage_hidden_invincible_until = self.world.time + 1.5", "            self.full_rage_hidden_invincible_until = self.world.time + 0.8")
rep("            self.damage = 180 # 기본 공격력 너프 (220 -> 180)\n            self.fire_rate = 1\n            self.range = 1000\n            self.bullet_speed = 520\n",
    "            self.damage = 234 # v45: +30%\n            self.fire_rate = 1\n            self.range = 1000\n            self.bullet_speed = 470\n")
rep("            self.damage = 105\n            self.fire_rate = 0.78\n            self.range = 400\n            self.bullet_speed = 370\n",
    "            self.damage = 140\n            self.fire_rate = 0.78\n            self.range = 400\n            self.bullet_speed = 370\n")
rep("            self.max_hp = 920\n            self.speed = 225\n            self.damage = 132\n",
    "            self.max_hp = 980\n            self.speed = 225\n            self.damage = 150\n")
# 개관철위산 리메이크
rep("                user.jogo_domain_until = time + 6.0 # 6초간 지속\n",
    "                user.jogo_domain_until = time + 7.0\n                user.jogo_next_meteor = time + 0.5\n                for _e in world.players:\n                    if _e.alive and _e.team != user.team and (_e.pos - user.pos).length() < 520.0:\n                        _e.take_damage(user.damage * 1.5, user)          # 전개 순간 분화\n                        _e.knockback_dir = (_e.pos - user.pos).normalize() if (_e.pos - user.pos).length() > 0 else vec2(1, 0)\n                        _e.knockback_speed = 420.0\n                        _e.knockback_until = time + 0.3\n                world.trigger_shake(14, 0.3)\n")
rep("                    radius = 450.0\n                    dps = 180.0 # 초당 180 데미지 (매우 강력)\n",
    "                    radius = 520.0\n                    dps = 260.0\n                    if self.time >= getattr(p, 'jogo_next_meteor', 0.0):      # 화산탄 낙하\n                        p.jogo_next_meteor = self.time + 0.75\n                        _tg = [e for e in self.players if e.alive and e.team != p.team and (e.pos - p.pos).length() < radius]\n                        if _tg:\n                            _t0 = _tg[int(self.time * 10) % len(_tg)]\n                            _mp = _t0.pos.copy()\n                            for _e in _tg:\n                                if (_e.pos - _mp).length() < 120:\n                                    _e.take_damage(p.damage * 0.9, p)\n                            if hasattr(self, 'skill_fx'):\n                                self.skill_fx.append([_mp, 0.0, 120.0, (255, 120, 0), 0.45])\n                                self.skill_fx.append([_mp, 0.0, 60.0, (255, 230, 120), 0.3])\n                            if hasattr(self, 'hazards'):\n                                self.hazards.append([_mp, 90.0, p.damage * 0.12, p.team, 2.0, (255, 60, 0), 0])\n")
rep("                            target.vel *= 0.6\n", "                            target.vel *= 0.5\n")
# 죠고 평타: 파이어볼
rep("    def _spawn_bullets(self, aim, dmg, bs):\n        is_hyper = self.hyper_charge_active and self.world.time < self.hyper_charge_until\n",
    "    def _spawn_bullets(self, aim, dmg, bs):\n        is_hyper = self.hyper_charge_active and self.world.time < self.hyper_charge_until\n"
    "        if self.archetype == 'jogo':\n            b = Bullet(self, self.pos + aim * 24, aim * bs, dmg * (1.3 if is_hyper else 1.0), radius=16 if not is_hyper else 22, max_dist=self.range, life=2.4)\n"
    "            b.color_override = (255, 120, 30)\n            b.jogo_fireball = True\n            b.jogo_hyper = is_hyper\n            self.world.bullets.append(b)\n            self.shots_fired += 1\n"
    "            if hasattr(self.world, 'skill_fx'):\n                self.world.skill_fx.append([self.pos + aim * 28, 0.0, 34.0, (255, 160, 40), 0.2])\n            return\n")
# 광란의 노래: 평타 2번 맞출 때마다 탄 +1
rep("            b.color_override = (0, 255, 210)\n            b.madness_crescendo = True\n            if is_hyper:\n                b.damage *= 1.3\n                b.radius = int(b.radius * 1.5)\n            self.world.bullets.append(b)\n            self.shots_fired += 1\n",
    "            b.color_override = (0, 255, 210)\n            b.madness_crescendo = True\n            if is_hyper:\n                b.damage *= 1.3\n                b.radius = int(b.radius * 1.5)\n            self.world.bullets.append(b)\n            self.shots_fired += 1\n"
    "            _extra = min(6, getattr(self, 'tm_hits', 0) // 2)\n            _base = math.atan2(aim.y, aim.x)\n"
    "            for _k in range(_extra):\n                _a = _base + (0.16 * ((_k // 2) + 1)) * (1 if _k % 2 == 0 else -1)\n                _d = vec2(math.cos(_a), math.sin(_a))\n"
    "                _b2 = Bullet(self, self.pos + _d * 26, _d * bs, b.damage * 0.7, radius=max(10, b.radius - 4), max_dist=self.range * 1.1)\n                _b2.color_override = (0, 220, 255)\n                _b2.madness_crescendo = True\n                self.world.bullets.append(_b2)\n")
# 코코: 지뢰처럼 오래 남는 초콜릿 볼
rep("            b.cc_choco_ball = True\n            b.cc_slow_on_hit = 1\n",
    "            b.cc_choco_ball = True\n            b.cc_slow_on_hit = 1\n            b.coco_mine = True\n            b.life = 7.0\n            b.max_dist = None\n            _mines = [x for x in self.world.bullets if getattr(x, 'coco_mine', False) and x.owner is self and x.alive]\n            for _old in _mines[:-5]:\n                _old.alive = False\n")
# 탄환-플레이어 충돌 지점: 덴지 반사 · 광란 적중 카운트 · 트릭스터 흡혈
rep("                # 빌런 패시브 '안티 에임': 15% 확률로 투사체 충돌 판정 무시 (회피 또는 궤적 굴절)\n                if getattr(p, \"archetype\", None) == \"villain\" and random.random() < 0.15:",
    "                if getattr(p, 'archetype', None) == 'denji' and not getattr(self, '_dj_rolled', False) and not getattr(self, 'pierce', False):\n"
    "                    self._dj_rolled = True\n"
    "                    if random.random() < 0.25:\n"
    "                        self.vel = self.vel * -1.0\n                        self.owner = p\n                        if getattr(p, 'archetype', None) == 'erceus':\n                            _tn = p.world.time + 3.0\n                            p.attack_boost_until = max(getattr(p, 'attack_boost_until', 0.0), _tn)\n                            p.speed_boost_until = max(getattr(p, 'speed_boost_until', 0.0), _tn)\n                        self.origin = self.pos.copy()\n                        self.hit_targets = set()\n"
    "                        _wd = getattr(p, 'world', None)\n"
    "                        if _wd is not None and hasattr(_wd, 'skill_fx'):\n                            _wd.skill_fx.append([self.pos.copy(), 0.0, 40.0, (255, 170, 60), 0.25])\n                            _wd.damage_texts.append([p.pos.copy(), '반사!', (255, 190, 80), 0.8])\n"
    "                        return\n"
    "                if getattr(self, 'madness_crescendo', False):\n                    self.owner.tm_hits = getattr(self.owner, 'tm_hits', 0) + 1\n"
    "                if getattr(self, 'trickster_focus', False) and self.owner.alive:\n                    self.owner.hp = min(self.owner.max_hp, self.owner.hp + self.owner.max_hp * 0.05)\n"
    "                # 빌런 패시브 '안티 에임': 15% 확률로 투사체 충돌 판정 무시 (회피 또는 궤적 굴절)\n                if getattr(p, \"archetype\", None) == \"villain\" and random.random() < 0.15:")
# 탄환 업데이트 전후: 저격수 유도 · 코코 지뢰 감속 · 죠고 파이어볼 폭발/불꼬리
rep("            for b in list(self.bullets):\n                b.update(dt, self.grid, self.players)\n                if not b.alive:\n                    self.bullets.remove(b)\n",
    "            for b in list(self.bullets):\n                _ow = getattr(b, 'owner', None)\n                _oa = getattr(_ow, 'archetype', None)\n"
    "                if _oa == 'ranger' and b.alive:\n                    _en = [e for e in self.players if e.alive and e.team != _ow.team and (e.pos - b.pos).length() < 380]\n"
    "                    if _en and b.vel.length_squared() > 1:\n                        _tg = min(_en, key=lambda e: (e.pos - b.pos).length_squared())\n                        _want = (_tg.pos - b.pos)\n"
    "                        if _want.length_squared() > 1 and _want.normalize().dot(b.vel.normalize()) > 0.3:\n                            _sp = b.vel.length()\n                            _nv = b.vel.normalize() * (1 - 2.4 * dt) + _want.normalize() * (2.4 * dt)\n                            if _nv.length_squared() > 0:\n                                b.vel = _nv.normalize() * _sp\n"
    "                if getattr(b, 'coco_mine', False) and b.alive:\n                    if (b.pos - b.origin).length() > _ow.range * 0.75 or b.vel.length() < 200:\n                        b.vel = b.vel * max(0.0, 1 - 6.0 * dt)\n                        if b.vel.length() < 12:\n                            b.vel = vec2(0, 0)\n"
    "                if getattr(b, 'jogo_fireball', False) and b.alive and hasattr(self, 'skill_fx') and int(self.time * 40) % 2 == 0:\n                    self.skill_fx.append([b.pos.copy(), 0.0, b.radius * 1.4, (255, 90, 20), 0.22])\n"
    "                b.update(dt, self.grid, self.players)\n"
    "                if not b.alive and getattr(b, 'jogo_fireball', False) and not getattr(b, '_boomed', False):\n                    b._boomed = True\n                    _r = 125.0 if not getattr(b, 'jogo_hyper', False) else 170.0\n"
    "                    for _e in self.players:\n                        if _e.alive and _ow is not None and _e.team != _ow.team and (_e.pos - b.pos).length() < _r + _e.radius and _e not in getattr(b, 'hit_targets', set()):\n                            _e.take_damage(b.damage * 0.55, _ow)\n"
    "                    if hasattr(self, 'skill_fx'):\n                        self.skill_fx.append([b.pos.copy(), 0.0, _r, (255, 110, 20), 0.45])\n                        self.skill_fx.append([b.pos.copy(), 0.0, _r * 0.55, (255, 230, 140), 0.3])\n"
    "                    if hasattr(self, 'hazards') and _ow is not None:\n                        self.hazards.append([b.pos.copy(), _r * 0.6, _ow.damage * 0.08, _ow.team, 1.6, (255, 70, 0), 0])\n"
    "                if not b.alive:\n                    self.bullets.remove(b)\n")
# 트릭스터: 대쉬하면 체력 회복
rep("    def blink(self, t):\n        if not self.alive:\n            return\n",
    "    def blink(self, t):\n        _p0 = self.pos.copy() if self.alive else None\n        self._blink_orig(t)\n"
    "        if _p0 is not None and self.archetype == 'trickster' and self.alive and (self.pos - _p0).length() > 40:\n"
    "            self.hp = min(self.max_hp, self.hp + self.max_hp * 0.12)\n            if hasattr(self.world, 'skill_fx'):\n                self.world.skill_fx.append([self.pos.copy(), 0.0, 50.0, (120, 255, 170), 0.3])\n\n"
    "    def _blink_orig(self, t):\n        if not self.alive:\n            return\n")
# 정찰병 새 로직: 표적 각인 (같은 적 연속 적중 → 4스택에 폭발 사격)
rep("    def take_damage(self, dmg, attacker):\n        _md = getattr(self.world, 'mod_dmg', 1.0)\n",
    "    def take_damage(self, dmg, attacker):\n"
    "        if attacker is not None and attacker is not self and getattr(attacker, 'archetype', None) == 'scout' and dmg > 0:\n"
    "            _now = self.world.time\n            if getattr(attacker, 'sc_mark_t', None) is self and _now - getattr(attacker, 'sc_mark_last', 0) < 2.5:\n                attacker.sc_mark_n = getattr(attacker, 'sc_mark_n', 0) + 1\n            else:\n                attacker.sc_mark_t = self\n                attacker.sc_mark_n = 1\n            attacker.sc_mark_last = _now\n"
    "            dmg *= 1.0 + 0.08 * min(3, attacker.sc_mark_n - 1)\n"
    "            if attacker.sc_mark_n >= 4:\n                attacker.sc_mark_n = 0\n                dmg *= 1.6\n                attacker.speed_boost_until = max(getattr(attacker, 'speed_boost_until', 0.0), _now + 1.5)\n"
    "                if hasattr(self.world, 'damage_texts'):\n                    self.world.damage_texts.append([self.pos.copy(), '각인 폭발!', (180, 255, 210), 0.9])\n"
    "        _md = getattr(self.world, 'mod_dmg', 1.0)\n")
# 무적쉴드 카운터: 대미지 기록 누락 버그
rep("            if getattr(self.world, \"is_training\", False) and self.archetype == \"sandbag\" and actual_dmg > 0:\n",
    "            if attacker is not None and attacker is not self and hasattr(attacker, 'damage_dealt'):\n                attacker.damage_dealt += actual_dmg\n"
    "            if getattr(self.world, \"is_training\", False) and self.archetype == \"sandbag\" and actual_dmg > 0:\n")

# 12) AI 길찾기 크래시 (tgt_cell 미정의)
rep("                    t_center = best_t or (sgx, sgy)\n                self.path = self.world.grid.find_path((sgx, sgy), t_center)\n",
    "                    t_center = best_t or (sgx, sgy)\n                tgt_cell = t_center\n                self.path = self.world.grid.find_path((sgx, sgy), t_center)\n")

# 13) 밸런스 패치 2 (테스트 빌드)
rep("self.damage = 234 # v45: +30%", "self.damage = 216 # +20%")
rep('        elif self.archetype == "bruiser":\n            self.max_hp = 1000\n            self.speed = 175\n            self.damage = 130\n',
    '        elif self.archetype == "bruiser":\n            self.max_hp = 1500\n            self.speed = 175\n            self.damage = 170\n')
# 나오야: 급회전 정지 패널티 제거 + 투영 궤적(지나온 길에 잔상 폭발)
rep("                        if cur_dir.dot(last_dir) < 0.2: # 약 78도 이상 급회전 시 위반",
    "                        if False:")
rep("                    self.naoya_frames -= 1\n",
    "                    self.naoya_frames -= 1\n"
    "                    _tr = getattr(self, 'naoya_trail', None)\n"
    "                    if _tr is None or self.naoya_frames >= 23:\n                        _tr = self.naoya_trail = []\n"
    "                    _tr.append(self.pos.copy())\n"
    "                    if self.naoya_frames <= 0 and _tr:\n"
    "                        _hit = set()\n"
    "                        for _pt in _tr[::2]:\n"
    "                            self.world.skill_fx.append([_pt.copy(), 0.0, 45.0, (255, 240, 120), 0.35])\n"
    "                            for _e in self.world.players:\n"
    "                                if _e.alive and _e.team != self.team and id(_e) not in _hit and (_e.pos - _pt).length() < 70 + _e.radius:\n"
    "                                    _hit.add(id(_e))\n"
    "                                    _e.take_damage(self.damage * 1.1, self)\n"
    "                                    self.world.damage_texts.append([_e.pos.copy(), '투영 궤적!', (255, 240, 120), 0.9])\n"
    "                        self.naoya_trail = []\n")
rep("user.speed_boost_until = world.time + 1.2\n                if hasattr(world, \"damage_texts\"):\n                    world.damage_texts.append([user.pos.copy(), \"투영주법(投影呪法)\"",
    "user.speed_boost_until = world.time + 1.2\n                user.naoya_trail = []\n                if hasattr(world, \"damage_texts\"):\n                    world.damage_texts.append([user.pos.copy(), \"투영주법(投影呪法)\"")
rep('f"속도 위반 (-{int(actual_dmg)})"', 'f"초고속 -{int(actual_dmg)}"')
# 레제: Q 4회 · 더 빠르고 치명적
rep("            self.reze_q_charges = 3\n", "            self.reze_q_charges = 4\n")
rep("                    user.reze_q_charges = 3\n", "                    user.reze_q_charges = 4\n")
rep("                    self.ready_at = t + 0.25 # 연속 사용 간 짧은 딜레이", "                    self.ready_at = t + 0.14 # 연속 사용 간 짧은 딜레이")
rep("                dash_speed = 1180.0\n                dash_duration = 0.26\n", "                dash_speed = 1400.0\n                dash_duration = 0.2\n")
rep("                blast_radius = 230.0\n                dmg = user.damage * 1.3\n", "                blast_radius = 250.0\n                dmg = user.damage * 1.65\n")
rep('        if self.archetype == "reze":\n            self.skill_q = Skill(7.8)', '        if self.archetype == "reze":\n            self.skill_q = Skill(6.6)')
# 볼드윈: 평타 범위 강화
rep('(125.0 if self.archetype == "baldwin_iv"', '(170.0 if self.archetype == "baldwin_iv"')
# 토우지 근접 사거리
rep('(28.0 if self.archetype == "toji"', '(48.0 if self.archetype == "toji"')

# 탄환 적중 보너스: 레제(출혈·시한폭탄·피흡), 스톰(방어막)
rep("                if getattr(self, 'trickster_focus', False) and self.owner.alive:\n",
    "                _oa2 = getattr(self.owner, 'archetype', None)\n"
    "                _w2 = getattr(self.owner, 'world', None)\n"
    "                if _oa2 == 'reze' and _w2 is not None:\n"
    "                    p.reaper_bleed_dmg = self.owner.damage * 0.05\n                    p.reaper_bleed_until = _w2.time + 3.0\n                    p.reaper_bleed_owner = self.owner\n"
    "                    if getattr(p, 'rz_tb_until', 0.0) < _w2.time:\n                        p.rz_tb_until = _w2.time + 1.6\n                        p.rz_tb_owner = self.owner\n"
    "                    self.owner.hp = min(self.owner.max_hp, self.owner.hp + self.damage * 0.18)\n"
    "                elif _oa2 == 'storm' and _w2 is not None:\n"
    "                    self.owner.shield = min(self.owner.max_hp * 0.3, getattr(self.owner, 'shield', 0.0) + self.owner.max_hp * 0.04)\n"
    "                if getattr(self, 'trickster_focus', False) and self.owner.alive:\n")

# 월드 틱: 특수 장판(프로스트 · 메딕 오브) + 모거 분열 + 프로스트 평타 장판
rep("            for b in list(self.bullets):\n                _ow = getattr(b, 'owner', None)\n                _oa = getattr(_ow, 'archetype', None)\n",
    "            self._bs_zone_tick(dt)\n"
    "            for b in list(self.bullets):\n                _ow = getattr(b, 'owner', None)\n                _oa = getattr(_ow, 'archetype', None)\n"
    "                if _oa == 'mogger' and b.alive and not getattr(b, 'mg_split', False) and (b.pos - b.origin).length() > 150:\n"
    "                    b.mg_split = True\n"
    "                    _sp = b.vel.length()\n                    if _sp > 1:\n"
    "                        _bd = b.vel.normalize()\n"
    "                        for _sg in (-0.42, 0.42):\n"
    "                            _ca, _sa = math.cos(_sg), math.sin(_sg)\n"
    "                            _nd = vec2(_bd.x * _ca - _bd.y * _sa, _bd.x * _sa + _bd.y * _ca)\n"
    "                            _nb = Bullet(_ow, b.pos.copy(), _nd * _sp, b.damage * 0.55, radius=max(5, b.radius - 2), max_dist=_ow.range * 0.6)\n"
    "                            _nb.mg_split = True\n                            _nb.color_override = (200, 150, 90)\n"
    "                            self.bullets.append(_nb)\n"
    "                if _oa == 'frost' and not b.alive and not getattr(b, 'fr_zone', False) and not getattr(b, 'is_zone_src', False):\n"
    "                    b.fr_zone = True\n"
    "                    self.bs_zones.append(['frost', b.pos.copy(), 85.0, _ow.damage * 0.28, self.time + 2.4, _ow])\n")
rep("class Player:\n",
    "class Player:\n"
    "    def _bs_tick(self, dt):\n"
    "        w = self.world\n"
    "        if getattr(self, 'slide_until', 0.0) > w.time:\n            self._slide_step(dt)\n            return\n"
    "        now = w.time\n"
    "        a = self.archetype\n"
    "        if a == 'baldwin_iv' and self.vel.length_squared() > 400:\n"
    "            if now >= getattr(self, '_bw_trail_t', 0.0):\n"
    "                self._bw_trail_t = now + 0.11\n"
    "                w.hazards.append([self.pos.copy(), 30.0, self.damage * 0.55, self.team, 1.5, (255, 215, 90), 0])\n"
    "        tb = getattr(self, 'rz_tb_until', 0.0)\n"
    "        if tb and now >= tb:\n"
    "            self.rz_tb_until = 0.0\n"
    "            _o = getattr(self, 'rz_tb_owner', None)\n"
    "            if _o is not None:\n"
    "                for _e in w.players:\n"
    "                    if _e.alive and _e.team != _o.team and (_e.pos - self.pos).length() < 110 + _e.radius:\n"
    "                        _e.take_damage(_o.damage * 1.2, _o)\n"
    "                w.skill_fx.append([self.pos.copy(), 0.0, 110.0, (255, 120, 40), 0.4])\n"
    "                w.damage_texts.append([self.pos.copy(), '시한폭탄!', (255, 150, 60), 0.8])\n"
    "        if a == 'bruiser' and not getattr(self, 'is_human', True) and not getattr(self, 'net_ai', False) is False:\n"
    "            pass\n"
    "        if a == 'bruiser' and (not getattr(self, 'is_human', False) or getattr(self, 'net_ai', False)) and now >= getattr(self, 'slide_ready', 0.0):\n"
    "            _en = [e for e in w.players if e.alive and e.team != self.team and (e.pos - self.pos).length() < 330]\n"
    "            if _en:\n"
    "                _t = min(_en, key=lambda e: (e.pos - self.pos).length_squared())\n"
    "                self.slide(now, _t.pos - self.pos)\n"
    "\n"
    "    def slide(self, t, dirv):\n"
    "        if self.archetype != 'bruiser' or not self.alive or t < getattr(self, 'slide_ready', 0.0):\n"
    "            return\n"
    "        if dirv is None or dirv.length_squared() < 1:\n"
    "            dirv = self.vel if self.vel.length_squared() > 1 else vec2(1, 0)\n"
    "        d = dirv.normalize()\n"
    "        w = self.world\n"
    "        self.slide_ready = t + (1.8 if (self.archetype == 'corrupted_toxic' and t < getattr(self, 'corrupted_aura_until', 0.0)) else 3.6)\n"
    "        _a = self.archetype\n"
    "        self.slide_end_done = False\n        self.slide_traps = 0\n"
    "        if _a == 'subaru':\n            self.attack_boost_until = max(getattr(self, 'attack_boost_until', 0.0), t + 3.0)\n            self.speed_boost_until = max(getattr(self, 'speed_boost_until', 0.0), t + 3.0)\n"
    "        if _a == 'shironi':\n            self.invulnerable_until = max(getattr(self, 'invulnerable_until', 0.0), t + 0.6)\n"
    "        if _a == 'vanguard':\n            self.vg_next_buff = True\n"
    "        self.slide_dir = d\n        self.slide_start = t\n        self.slide_until = t + 0.55\n        self.slide_hit = set()\n"
    "        self.vel = vec2(0, 0)\n"
    "        self.invulnerable_until = max(getattr(self, 'invulnerable_until', 0.0), t + 0.12)\n"
    "        w.skill_fx.append([self.pos.copy(), 0.0, 46.0, (255, 190, 110), 0.3])\n"
    "\n"
    "    def _slide_step(self, dt):\n"
    "        w = self.world\n        now = w.time\n"
    "        u = (now - self.slide_start) / 0.55\n"
    "        sp = 860.0 * max(0.0, 1.0 - u) ** 1.3 + 60.0\n"
    "        d = self.slide_dir\n"
    "        for ax in (vec2(d.x, 0), vec2(0, d.y)):\n"
    "            if ax.length_squared() == 0:\n                continue\n"
    "            np_ = self.pos + ax * sp * dt\n"
    "            ahead = np_ + ax.normalize() * self.radius\n"
    "            if not w.grid.blocked(int(ahead.x // TILE), int(ahead.y // TILE)) and TILE < ahead.x < WIDTH - TILE and TILE < ahead.y < HEIGHT - TILE:\n"
    "                self.pos = np_\n"
    "        self.vel = d * sp\n"
    "        if int(now * 60) % 2 == 0:\n"
    "            w.skill_fx.append([self.pos - d * 14, 0.0, 22.0, (255, 200, 130), 0.25])\n"
    "        _a = self.archetype\n"
    "        if _a == 'guardian' and int(now * 60) % 5 == 0:\n"
    "            w.bs_zones.append(['gshield', self.pos.copy(), 70.0, 0.0, now + 3.0, self])\n"
    "        if _a == 'trapper' and self.slide_traps < 3 and (now - self.slide_start) > self.slide_traps * 0.16:\n"
    "            self.slide_traps += 1\n            w.bs_zones.append(['trap', self.pos.copy(), 55.0, self.damage * 0.9, now + 9.0, self])\n"
    "        if _a == 'akani':\n"
    "            if now >= self.slide_until:\n                self.vel = vec2(0, 0)\n            return\n"
    "        if not self.slide_end_done and now + dt >= self.slide_until:\n"
    "            self.slide_end_done = True\n"
    "            if _a == 'reinhard':\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != self.team and (e.pos - self.pos).length() < 150 + e.radius:\n"
    "                        e.take_damage(self.damage * 0.9, self)\n"
    "                        _k = (e.pos - self.pos)\n"
    "                        if _k.length_squared() > 0:\n                            e.vel += _k.normalize() * 480\n"
    "                        e.knockback_until = max(getattr(e, 'knockback_until', 0.0), now + 0.3)\n"
    "                        e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 1.2)\n"
    "                w.skill_fx.append([self.pos + d * 40, 0.0, 150.0, (255, 230, 150), 0.35])\n"
    "            elif _a == 'sukuna':\n"
    "                for _sg in (-0.12, 0.12):\n"
    "                    _ca, _sa = math.cos(_sg), math.sin(_sg)\n"
    "                    _nd = vec2(d.x * _ca - d.y * _sa, d.x * _sa + d.y * _ca)\n"
    "                    _b = Bullet(self, self.pos + _nd * 30, _nd * 950, self.damage * 1.5, radius=16, life=0.55, pierce=True, max_dist=520)\n"
    "                    _b.color_override = (255, 60, 70)\n                    w.bullets.append(_b)\n"
    "        for e in w.players:\n"
    "            if not e.alive or e.team == self.team or id(e) in self.slide_hit:\n                continue\n"
    "            if (e.pos - self.pos).length() < self.radius + e.radius + 14:\n"
    "                self.slide_hit.add(id(e))\n"
    "                e.take_damage(self.damage * 1.1, self)\n"
    "                e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 1.4)\n"
    "                e.vel += d * 220\n"
    "                if _a == 'aoni':\n                    e.reaper_bleed_dmg = self.damage * 0.07\n                    e.reaper_bleed_until = now + 3.5\n                    e.reaper_bleed_owner = self\n"
    "                w.damage_texts.append([e.pos.copy(), '슬라이딩!', (255, 200, 120), 0.8])\n"
    "                w.skill_fx.append([e.pos.copy(), 0.0, 55.0, (255, 220, 150), 0.3])\n"
    "        if now >= self.slide_until:\n            self.vel = vec2(0, 0)\n"
    "\n"
    "    def fire(self, t, aim_dir):\n"
    "        _ok = self.can_fire(t) and aim_dir.length_squared() > 0\n"
    "        _nf = self.next_fire\n"
    "        _nb0 = len(self.world.bullets)\n"
    "        self._fire_orig(t, aim_dir)\n"
    "        if _ok and self.next_fire != _nf:\n"
    "            if self.archetype == 'vanguard' and getattr(self, 'vg_next_buff', False):\n"
    "                self.vg_next_buff = False\n"
    "                for _b in self.world.bullets[_nb0:]:\n                    _b.damage *= 1.7\n                    _b.radius = _b.radius * 1.3\n"
    "            elif self.archetype == 'death_creator':\n"
    "                _n = int((1.0 - self.hp / max(1.0, self.max_hp)) * 4.0)\n"
    "                _d0 = aim_dir.normalize()\n"
    "                for _i in range(_n):\n"
    "                    _off = (0.16 * ((_i // 2) + 1)) * (1 if _i % 2 == 0 else -1)\n"
    "                    _ca, _sa = math.cos(_off), math.sin(_off)\n"
    "                    _nd = vec2(_d0.x * _ca - _d0.y * _sa, _d0.x * _sa + _d0.y * _ca)\n"
    "                    _b = Bullet(self, self.pos + _nd * 26, _nd * max(300.0, getattr(self, 'bullet_speed', 400.0)), self.damage * 0.6, radius=8, max_dist=self.range)\n"
    "                    _b.color_override = (190, 60, 200)\n                    self.world.bullets.append(_b)\n"
    "        _ok = _ok\n"
    "        if not _ok or self.next_fire == _nf and self.archetype not in ('mahoraga', 'sukuna'):\n"
    "            return\n"
    "        a = self.archetype\n        w = self.world\n        d = aim_dir.normalize()\n"
    "        if a in ('mahoraga', 'sukuna') and t >= getattr(self, '_sl_next', 0.0):\n"
    "            self._sl_next = t + (0.5 if a == 'mahoraga' else 0.45)\n"
    "            _b = Bullet(self, self.pos + d * 30, d * 950, self.damage * (1.6 if a == 'mahoraga' else 0.9), radius=15, life=0.5, pierce=True, max_dist=460)\n"
    "            _b.color_override = (255, 60, 70)\n            w.bullets.append(_b)\n"
    "            w.skill_fx.append([self.pos + d * 50, 0.0, 26.0, (255, 90, 90), 0.2])\n"
    "        elif a == 'toji':\n"
    "            for e in w.players:\n"
    "                if not e.alive or e.team == self.team:\n                    continue\n"
    "                rel = e.pos - self.pos\n"
    "                if 0 < rel.length() < 150 + e.radius and rel.normalize().dot(d) > 0.35:\n"
    "                    e.take_damage(self.damage * 0.45, self)\n"
    "                    e.slow_until = max(getattr(e, 'slow_until', 0.0), t + 1.6)\n"
    "            w.skill_fx.append([self.pos + d * 70, 0.0, 70.0, (220, 220, 255), 0.22])\n"
    "\n"
    "    def fire_unused(self):\n        pass\n\n")
rep("    def fire(self, t, aim_dir):\n        if not self.can_fire(t):\n",
    "    def _fire_orig(self, t, aim_dir):\n        if not self.can_fire(t):\n")
rep("    def move(self, dt, grid, input_vec):\n        if not self.alive:\n            return\n",
    "    def move(self, dt, grid, input_vec):\n        if not self.alive:\n            return\n        try:\n            self._bs_tick(dt)\n        except Exception:\n            pass\n        if getattr(self, 'slide_until', 0.0) > self.world.time:\n            return\n")
# 월드 장판 틱
rep("class World:\n",
    "class World:\n"
    "    def _bs_zone_tick(self, dt):\n"
    "        zs = getattr(self, 'bs_zones', None)\n"
    "        if zs is None:\n            zs = self.bs_zones = []\n"
    "        now = self.time\n"
    "        for z in list(zs):\n"
    "            if now >= z[4]:\n                zs.remove(z)\n                continue\n"
    "            kind, pos, r, v, _u, ow = z[:6]\n"
    "            if kind == 'frost':\n"
    "                if int(now * 30) % 6 == 0:\n                    self.skill_fx.append([pos.copy(), 0.0, r * 0.9, (170, 230, 255), 0.18])\n"
    "                for e in self.players:\n"
    "                    if e.alive and e.team != ow.team and (e.pos - pos).length() < r + e.radius:\n"
    "                        e.take_damage(v * dt, ow)\n"
    "                        e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 0.5)\n"
    "            elif kind == 'gshield':\n"
    "                for m in self.players:\n"
    "                    if m.alive and m.team == ow.team and (m.pos - pos).length() < r + m.radius:\n"
    "                        m.shield = min(m.max_hp * 0.25, getattr(m, 'shield', 0.0) + m.max_hp * 0.06 * dt)\n"
    "                if int(now * 20) % 4 == 0:\n                    self.skill_fx.append([pos.copy(), 0.0, r * 0.6, (190, 220, 255), 0.15])\n"
    "            elif kind == 'trap':\n"
    "                self.skill_fx.append([pos.copy(), 0.0, 14.0, (255, 210, 90), 0.1])\n"
    "                for e in self.players:\n"
    "                    if e.alive and e.team != ow.team and (e.pos - pos).length() < r + e.radius:\n"
    "                        e.take_damage(v, ow)\n"
    "                        e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 1.5)\n"
    "                        self.skill_fx.append([pos.copy(), 0.0, 90.0, (255, 210, 90), 0.3])\n"
    "                        self.damage_texts.append([e.pos.copy(), '함정!', (255, 220, 120), 0.8])\n"
    "                        z[4] = 0.0\n                        break\n"
    "            elif kind == 'medic':\n"
    "                for m in self.players:\n"
    "                    if not (m.alive and m.team == ow.team and (m.pos - pos).length() < r):\n                        continue\n"
    "                    for k in range(3):\n"
    "                        ang = now * 4.0 + k * 2.094 + id(m) % 7\n"
    "                        self.skill_fx.append([m.pos + vec2(math.cos(ang), math.sin(ang)) * 46, 0.0, 9.0, (130, 255, 190), 0.1])\n"
    "                    nx = getattr(m, '_md_orb_t', 0.0)\n"
    "                    if now >= nx:\n"
    "                        m._md_orb_t = now + 0.6\n"
    "                        m.hp = min(m.max_hp, m.hp + m.max_hp * 0.012)\n"
    "                        _en = [e for e in self.players if e.alive and e.team != ow.team and (e.pos - m.pos).length() < 220]\n"
    "                        if _en:\n"
    "                            _t = min(_en, key=lambda e: (e.pos - m.pos).length_squared())\n"
    "                            _t.take_damage(ow.damage * 0.4, ow)\n"
    "                            self.skill_fx.append([_t.pos.copy(), 0.0, 28.0, (130, 255, 190), 0.2])\n"
    "\n")

# 스킬 리메이크: 요인 / 토우지 / 메딕 장판 오브
rep("    def _use_internal(self, user, t, bullets, aim_dir):\n        mode = getattr(self, \"mode\", \"q\")\n",
'''    def _use_internal(self, user, t, bullets, aim_dir):
        a = user.archetype
        mode = getattr(self, "mode", "q")
        w = user.world
        if a in ("yoin", "toji"):
            if not self.can_use(t):
                return
            self.ready_at = t + self.cooldown
            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (user.vel.normalize() if user.vel.length_squared() > 1 else vec2(1, 0))
            if a == "yoin" and mode == "q":
                self._bs_dash_slash(user, d, 300.0, 1.7, 1.2, (150, 150, 190), "그림자 베기!")
            elif a == "yoin":
                for off in (-0.28, 0.0, 0.28):
                    ca, sa = math.cos(off), math.sin(off)
                    nd = vec2(d.x * ca - d.y * sa, d.x * sa + d.y * ca)
                    b = Bullet(user, user.pos + nd * 24, nd * 820, user.damage * 1.1, radius=13, life=1.1, pierce=True)
                    b.color_override = (60, 60, 80)
                    bullets.append(b)
                w.damage_texts.append([user.pos.copy(), "그림자 난사!", (170, 170, 200), 0.8])
            elif mode == "q":
                self._bs_dash_slash(user, d, 320.0, 1.5, 2.0, (230, 230, 255), "사냥 돌진!")
            else:
                en = [e for e in w.players if e.alive and e.team != user.team]
                if not en:
                    self.ready_at = t
                    return
                tg = min(en, key=lambda e: (e.hp, (e.pos - user.pos).length()))
                rel = tg.pos - user.pos
                dn = rel.normalize() if rel.length_squared() > 0 else vec2(1, 0)
                user.pos = tg.pos + dn * (tg.radius + user.radius - 2.0)
                for i in range(4):
                    tg.take_damage(user.damage * 0.7, user)
                    w.skill_fx.append([tg.pos + vec2(random.uniform(-26, 26), random.uniform(-26, 26)), 0.0, 38.0, (255, 240, 150), 0.25 + 0.05 * i])
                tg.slow_until = max(getattr(tg, "slow_until", 0.0), t + 1.8)
                w.damage_texts.append([tg.pos.copy(), "초고속 난도질!", (255, 230, 120), 1.0])
            return
        self._use_internal_orig(user, t, bullets, aim_dir)
        if a == "medic" and mode == "e":
            if not hasattr(w, "bs_zones"):
                w.bs_zones = []
            w.bs_zones.append(["medic", user.pos.copy(), 260.0, 0.0, w.time + 5.5, user])

    def _bs_dash_slash(self, user, d, length, mult, slow, col, txt):
        w = user.world
        t = w.time
        start = user.pos.copy()
        for e in w.players:
            if not e.alive or e.team == user.team:
                continue
            rel = e.pos - start
            al = rel.dot(d)
            if -20 <= al <= length + 30 and abs(rel.dot(vec2(-d.y, d.x))) < 52 + e.radius:
                e.take_damage(user.damage * mult, user)
                e.slow_until = max(getattr(e, "slow_until", 0.0), t + slow)
                w.damage_texts.append([e.pos.copy(), txt, col, 0.9])
        user.knockback_dir = d
        user.knockback_speed = length / 0.22
        user.knockback_until = t + 0.22
        user.invulnerable_until = max(getattr(user, "invulnerable_until", 0.0), t + 0.15)
        for i in range(5):
            w.skill_fx.append([start + d * (length * i / 4.0), 0.0, 38.0, col, 0.3])

    def _use_internal_orig(self, user, t, bullets, aim_dir):
        mode = getattr(self, "mode", "q")
''')

# 슬라이딩 키/버튼
rep("            h.move(dt, self.grid, mv)\n            if blink_key is not None and keys[blink_key]:\n                h.blink(self.time)\n",
    "            h.move(dt, self.grid, mv)\n            if blink_key is not None and keys[blink_key]:\n                h.blink(self.time)\n"
    "            _sk = {'wasd': pygame.K_x, 'arrows': pygame.K_RSHIFT, 'gvbn': pygame.K_o}.get(getattr(h, 'control', None))\n"
    "            if _sk is not None and h.archetype == 'bruiser' and keys[_sk]:\n                h.slide(self.time, mv)\n")
rep("        rem = max(0.0, getattr(me, \"blink_ready_at\", 0.0) - t)\n        tot = max(rem,",
    "        if me.archetype == 'bruiser':\n            _r = max(0.0, getattr(me, 'slide_ready', 0.0) - t)\n            cd['s'] = (_r, 3.6, _r <= 0.0)\n        else:\n            cd['s'] = None\n"
    "        rem = max(0.0, getattr(me, \"blink_ready_at\", 0.0) - t)\n        tot = max(rem,")
rep("(255, 70, 0), 0])\n                if not b.alive:\n                    self.bullets.remove(b)\n",
    "(255, 70, 0), 0])\n"
    "                if not b.alive and _oa == 'frost' and not getattr(b, 'fr_zone', False):\n"
    "                    b.fr_zone = True\n"
    "                    self.bs_zones.append(['frost', b.pos.copy(), 85.0, _ow.damage * 0.28, self.time + 2.4, _ow])\n"
    "                if not b.alive:\n                    self.bullets.remove(b)\n")

# 14) v46: 슬라이딩 확대 · 에르세우스 반사 · 요루 소환수 · 수류탄 · 창시자 체력
rep("        if self.archetype != 'bruiser' or not self.alive or t < getattr(self, 'slide_ready', 0.0):",
    "        if self.archetype not in ('bruiser', 'vanguard', 'corrupted_toxic', 'trapper', 'guardian', 'reinhard', 'akani', 'subaru', 'shironi', 'aoni', 'sukuna') or not self.alive or t < getattr(self, 'slide_ready', 0.0):")
rep("        if a == 'bruiser' and (not getattr(self, 'is_human', False) or getattr(self, 'net_ai', False)) and now >= getattr(self, 'slide_ready', 0.0):",
    "        if a in ('bruiser', 'vanguard', 'corrupted_toxic', 'trapper', 'guardian', 'reinhard', 'akani', 'subaru', 'shironi', 'aoni', 'sukuna') and (not getattr(self, 'is_human', False) or getattr(self, 'net_ai', False)) and now >= getattr(self, 'slide_ready', 0.0):")
rep("h.archetype == 'bruiser' and keys[_sk]", "h.archetype in ('bruiser', 'vanguard', 'corrupted_toxic', 'trapper', 'guardian', 'reinhard', 'akani', 'subaru', 'shironi', 'aoni', 'sukuna') and keys[_sk]")
rep("        if me.archetype == 'bruiser':\n            _r = max(0.0, getattr(me, 'slide_ready', 0.0) - t)",
    "        if me.archetype in ('bruiser', 'vanguard', 'corrupted_toxic', 'trapper', 'guardian', 'reinhard', 'akani', 'subaru', 'shironi', 'aoni', 'sukuna'):\n            _r = max(0.0, getattr(me, 'slide_ready', 0.0) - t)")
rep("if getattr(p, 'archetype', None) == 'denji' and not getattr(self, '_dj_rolled', False)",
    "if getattr(p, 'archetype', None) in ('denji', 'erceus') and not getattr(self, '_dj_rolled', False)")
rep("            self.max_hp = 3200          # 머리 900 + 몸통 1500 + 꼬리 800", "            self.max_hp = 4300          # v46: 3200 -> 4300")
rep('"expire_at": world.time + (13.0 if is_hyper else 10.0),', '"expire_at": world.time + (21.0 if is_hyper else 16.0),')
rep("                for sp in (-0.30, -0.15, 0.0, 0.15, 0.30):\n                    d_sp = vec2(dirn.x * math.cos(sp)",
    "                for sp in (-0.45, -0.32, -0.19, -0.06, 0.06, 0.19, 0.32, 0.45):\n                    d_sp = vec2(dirn.x * math.cos(sp)")
rep('"수류탄 5발 투척!"', '"수류탄 8발 투척!"')
rep("            self.grenadier_q_bounces = 4              # 바운스 횟수", "            self.grenadier_q_bounces = 4              # 바운스 횟수 (3회 이상)")

# 15) 수류탄: 사거리 제한 없이 마지막 바운스까지
rep('"max_dist": getattr(user, "grenadier_q_max_range", 900.0),', '"max_dist": 1e9,')
rep('                        "life": 4.0,\n                        "exploded": False,\n                        "origin": user.pos.copy(),\n                        "total_damage": 0.0,',
    '                        "life": 20.0,\n                        "exploded": False,\n                        "origin": user.pos.copy(),\n                        "total_damage": 0.0,')

# 16) v49: 요루 악마 사망 폭발
rep('            if m.get("hp", 0) <= 0:\n                if hasattr(self, "skill_fx"):\n                    self.skill_fx.append([m["pos"].copy(), 0.0, m.get("radius", 22.0) * 1.8, (255, 90, 40), 0.5])',
    '            if m.get("hp", 0) <= 0:\n                for _e in self.players:\n                    if _e.alive and _e.team != owner.team and (_e.pos - m["pos"]).length() < 130 + _e.radius:\n                        _e.take_damage(owner.damage * 0.6, owner)\n                if hasattr(self, "skill_fx"):\n                    self.skill_fx.append([m["pos"].copy(), 0.0, 130.0, (255, 120, 40), 0.4])\n                    self.skill_fx.append([m["pos"].copy(), 0.0, m.get("radius", 22.0) * 1.8, (255, 90, 40), 0.5])')

# 17) v52
rep("            self.sans_dodge_chance = 1.0 - 0.01 / 1.75      # 맞을 확률 1.75배 낮춤 (99% → 99.43%)\n",
    "            self.sans_dodge_chance = 0.90\n")
rep("                infinity_radius = 60.0\n", "                infinity_radius = 54.0\n")
rep("                    drain = 22.0 if not awakened else 6.0\n", "                    drain = 24.5 if not awakened else 6.5\n")
# 요인 / 토우지: 원래 스킬 복구 + 기본 성능 강화
rep('        if a in ("yoin", "toji"):\n            if not self.can_use(t):', '        if False:\n            if not self.can_use(t):')
rep("            self.max_hp = 1555\n            self.speed = 210\n            self.damage = 52\n", "            self.max_hp = 1700\n            self.speed = 215\n            self.damage = 62\n")
rep("            self.max_hp = 880\n            self.speed = 196\n            self.damage = 145\n", "            self.max_hp = 1000\n            self.speed = 200\n            self.damage = 170\n")
# 메딕 오버힐: Q 힐이 최대 체력을 넘으면 보호막으로 (최대 35%)
rep("                amount = target.max_hp * 0.55\n                before = target.hp\n",
    "                amount = target.max_hp * 0.55\n                _ov = max(0.0, target.hp + amount - target.max_hp)\n"
    "                if _ov > 0:\n                    target.shield = min(target.max_hp * 0.35, getattr(target, 'shield', 0.0) + _ov)\n"
    "                    world.damage_texts.append([target.pos.copy() + vec2(0, -30), '오버힐 +%d' % int(_ov), (180, 255, 220), 0.9])\n"
    "                before = target.hp\n")
# 마키마 · 메딕 머신건 해제 (take_damage 앞)
rep("    def take_damage(self, dmg, attacker):\n",
    "    def take_damage(self, dmg, attacker):\n"
    "        if dmg > 0 and attacker is not None and attacker is not self and getattr(attacker, 'team', None) != self.team:\n"
    "            self._bs_hit_t = self.world.time\n"
    "            if self.archetype == 'medic' and getattr(self, 'medic_mg', False):\n"
    "                self.medic_mg = False\n                self.world.damage_texts.append([self.pos.copy(), '머신건 해제', (200, 200, 200), 0.7])\n"
    "            if self.archetype == 'makima' and self.world.time >= getattr(self, '_mk_push_t', 0.0):\n"
    "                self._mk_push_t = self.world.time + 0.45\n"
    "                for _e in self.world.players:\n"
    "                    if _e.alive and _e.team != self.team and (_e.pos - self.pos).length() < 230:\n"
    "                        _k = _e.pos - self.pos\n                        _k = _k.normalize() if _k.length_squared() > 0 else vec2(1, 0)\n"
    "                        _e.knockback_dir = _k\n                        _e.knockback_speed = 900.0\n                        _e.knockback_until = self.world.time + 0.32\n"
    "                self.world.skill_fx.append([self.pos.copy(), 0.0, 230.0, (255, 80, 90), 0.3])\n", 1)
# 아이젠: 평타 적중 10% 경화수월 + 오브 / 계엄군 방패병 탄환 막기
rep("                _oa2 = getattr(self.owner, 'archetype', None)\n",
    "                _oa2 = getattr(self.owner, 'archetype', None)\n"
    "                if getattr(p, 'yoon_shield', False):\n"
    "                    self.alive = False\n                    p.take_damage(self.damage * 0.15, self.owner)\n"
    "                    if hasattr(p.world, 'skill_fx'):\n                        p.world.skill_fx.append([self.pos.copy(), 0.0, 20.0, (200, 200, 220), 0.15])\n"
    "                    return\n"
    "                if getattr(self, 'hm_exec', False) and p.hp - self.damage * 0.7 <= p.max_hp * 0.25 and p.alive and p.team != self.owner.team:\n"
    "                    p.take_damage(p.hp + 1, self.owner)\n"
    "                    if getattr(self.owner, 'world', None) is not None:\n                        self.owner.world.damage_texts.append([p.pos.copy() + vec2(0, -30), '처형', (255, 60, 60), 1.2])\n"
    "                if _oa2 == 'aizen' and random.random() < 0.10 and getattr(self.owner, 'world', None) is not None:\n"
    "                    _wa = self.owner.world\n"
    "                    p.take_damage(self.owner.damage * 1.6, self.owner)\n"
    "                    _wa.damage_texts.append([p.pos.copy() + vec2(0, -24), '경화수월', (190, 150, 255), 1.0])\n"
    "                    _wa.skill_fx.append([p.pos.copy(), 0.0, 80.0, (180, 140, 255), 0.4])\n"
    "                    _op = p.pos + vec2(random.uniform(-90, 90), random.uniform(-90, 90))\n"
    "                    if not _wa.grid.blocked(int(_op.x // TILE), int(_op.y // TILE)):\n"
    "                        _wa.powerups.append([_op, random.choice(['speed', 'firespeed', 'heal', 'damage', 'shield'])])\n")
# 메딕 머신건 (fire 래퍼)
rep("        if _ok and self.next_fire != _nf:\n            if self.archetype == 'vanguard'",
    "        if _ok and self.next_fire != _nf and self.archetype == 'medic' and getattr(self, 'medic_mg', False):\n"
    "            self.next_fire = t + 0.045\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.damage *= 0.42\n                _b.color_override = (255, 240, 120)\n"
    "            self.world.skill_fx.append([self.pos + aim_dir.normalize() * 26, 0.0, 14.0, (255, 250, 170), 0.08])\n"
    "        if _ok and self.next_fire != _nf:\n            if self.archetype == 'vanguard'")
# 메딕 머신건 충전 / 계엄군 수명 (플레이어 틱)
rep("    def _bs_tick(self, dt):\n        w = self.world\n",
    "    def _bs_tick(self, dt):\n        w = self.world\n"
    "        if getattr(self, 'yoon_exp', 0.0) and w.time >= self.yoon_exp:\n            self.hp = 0\n            self.alive = False\n            w.skill_fx.append([self.pos.copy(), 0.0, 40.0, (120, 140, 120), 0.3])\n            return\n"
    "        if self.archetype == 'medic':\n"
    "            _idle = w.time - getattr(self, '_bs_hit_t', 0.0)\n"
    "            if not getattr(self, 'medic_mg', False) and _idle >= 15.0:\n"
    "                self.medic_mg = True\n"
    "                w.damage_texts.append([self.pos.copy() + vec2(0, -40), '머신건 장전!!', (255, 235, 90), 1.4])\n"
    "                w.skill_fx.append([self.pos.copy(), 0.0, 120.0, (255, 230, 90), 0.5])\n"
    "            if getattr(self, 'medic_mg', False):\n"
    "                for _k in range(3):\n"
    "                    _an = w.time * 9.0 + _k * 2.094\n"
    "                    w.skill_fx.append([self.pos + vec2(math.cos(_an), math.sin(_an)) * (self.radius + 14), 0.0, 7.0, (255, 235, 90), 0.06])\n"
    "            elif _idle > 3.0 and int(w.time * 4) % 2 == 0:\n"
    "                _fr = min(1.0, _idle / 15.0)\n"
    "                w.skill_fx.append([self.pos.copy(), 0.0, self.radius + 6 + 18 * _fr, (120, 255, 180), 0.05])\n")
# 풀레이지 무적 표시 (월드 장판 틱 시작)
rep("        now = self.time\n        for z in list(zs):\n",
    "        now = self.time\n"
    "        for _p in self.players:\n"
    "            if _p.alive and _p.archetype == 'full_rage' and now < getattr(_p, 'full_rage_hidden_invincible_until', 0.0):\n"
    "                self.skill_fx.append([_p.pos.copy(), 0.0, _p.radius + 16 + 6 * math.sin(now * 30), (255, 255, 120), 0.06])\n"
    "                if int(now * 10) % 3 == 0:\n                    self.damage_texts.append([_p.pos.copy() + vec2(0, -34), '무적', (255, 255, 140), 0.12])\n"
    "            if _p.alive and now < getattr(_p, 'yoon_jail_until', 0.0):\n"
    "                _p.frozen_until = max(getattr(_p, 'frozen_until', 0.0), now + 0.05)\n"
    "                _p.vel = vec2(0, 0)\n"
    "                for _k in range(4):\n"
    "                    _o = vec2(-_p.radius - 6 + _k * (_p.radius * 2 + 12) / 3.0, 0)\n"
    "                    self.skill_fx.append([_p.pos + _o, 0.0, 5.0, (160, 160, 170), 0.06])\n"
    "        for z in list(zs):\n")
# 윤석열 계엄: 브롤러형 계엄군 소환 + 주변 원 감옥
rep('        self._use_internal_orig(user, t, bullets, aim_dir)\n        if a == "medic" and mode == "e":\n',
    '        _r0 = self.ready_at\n'
    '        self._use_internal_orig(user, t, bullets, aim_dir)\n'
    '        if a == "yoon_suk_yeol" and mode == "e" and self.ready_at != _r0:\n'
    '            self._yoon_martial(user)\n'
    '        if a == "medic" and mode == "e":\n')
rep("    def _bs_dash_slash(self, user, d, length, mult, slow, col, txt):\n",
    "    def _yoon_martial(self, user):\n"
    "        w = user.world\n        now = w.time\n"
    "        w.yoon_soldiers = [s for s in getattr(w, 'yoon_soldiers', []) if s.get('owner') is not user]\n"
    "        for p in list(w.players):\n"
    "            if getattr(p, 'yoon_owner', None) is user:\n                p.alive = False\n"
    "        specs = [('tank', '방패 계엄군', 0), ('tank', '방패 계엄군', 1), ('scout', '정찰 계엄군', 2), ('scout', '정찰 계엄군', 3)]\n"
    "        for base, nm, i in specs:\n"
    "            ang = i * 1.5708 + 0.785\n"
    "            sp = user.pos + vec2(math.cos(ang), math.sin(ang)) * 70\n"
    "            if w.grid.blocked(int(sp.x // TILE), int(sp.y // TILE)):\n                sp = user.pos.copy()\n"
    "            m = Player(w, nm, user.team, sp, base, is_human=False)\n"
    "            if base == 'tank':\n                m.max_hp = m.hp = 900\n                m.damage = user.damage * 0.35\n                m.speed = int(m.speed * 0.9)\n                m.yoon_shield = True\n"
    "            else:\n                m.max_hp = m.hp = 420\n                m.damage = user.damage * 0.55\n                m.speed = int(m.speed * 1.2)\n"
    "            m.control = 'ai'\n            m.ai_mode = 'aggressive'\n            m.archetype = 'zeropang_summon'\n"
    "            m.yoon_owner = user\n            m.yoon_exp = now + 16.0\n"
    "            w.players.append(m)\n"
    "        R = 260.0\n"
    "        for e in w.players:\n"
    "            if e.alive and e.team != user.team and (e.pos - user.pos).length() < R + e.radius:\n"
    "                e.yoon_jail_until = now + 4.5\n"
    "                w.damage_texts.append([e.pos.copy() + vec2(0, -30), '감옥!', (220, 220, 230), 1.2])\n"
    "        for k in range(28):\n"
    "            an = math.tau * k / 28.0\n"
    "            w.skill_fx.append([user.pos + vec2(math.cos(an), math.sin(an)) * R, 0.0, 16.0, (200, 40, 40), 0.9])\n"
    "        w.skill_fx.append([user.pos.copy(), 0.0, R, (255, 60, 60), 0.6])\n"
    "\n"
    "    def _bs_dash_slash(self, user, d, length, mult, slow, col, txt):\n")
rep("    def can_use(self, t):\n", "    def ready(self, t):\n        return self.can_use(t)\n\n    def can_use(self, t):\n", 1)

# 18) 계엄군 리워크: 소총 · 역할(방패/호위/정찰) · 외형
rep('    def draw(self, surf):\n        if not self.alive:\n            return\n        now = self.world.time\n        base_surf = surf\n        if self.archetype == "death_creator":',
    '    def draw(self, surf):\n        self._draw_orig(surf)\n        if self.alive and getattr(self, "yoon_role", None):\n            self._bs_draw_soldier(surf)\n\n'
    '    def _bs_draw_soldier(self, surf):\n'
    '        x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '        role = self.yoon_role\n'
    '        pygame.draw.circle(surf, (78, 92, 58), (x, y), r)\n'
    '        for ox, oy, cr in ((-r // 3, -r // 4, r // 3), (r // 4, r // 5, r // 4), (-r // 5, r // 3, r // 4)):\n'
    '            pygame.draw.circle(surf, (52, 64, 40), (x + ox, y + oy), max(2, cr))\n'
    '        pygame.draw.circle(surf, (30, 34, 26), (x, y), r, 2)\n'
    '        pygame.draw.ellipse(surf, (60, 72, 46), (x - r + 2, y - r - 4, 2 * r - 4, r + 2))\n'
    '        pygame.draw.ellipse(surf, (25, 28, 22), (x - r + 2, y - r - 4, 2 * r - 4, r + 2), 2)\n'
    '        pygame.draw.rect(surf, (230, 230, 230), (x - r + 3, y + 2, 2 * r - 6, 4))\n'
    '        a = getattr(self, "_aim_d", vec2(1, 0))\n'
    '        tip = (x + int(a.x * (r + 14)), y + int(a.y * (r + 14)))\n'
    '        pygame.draw.line(surf, (20, 20, 20), (x, y), tip, 4)\n'
    '        if role == "shield":\n'
    '            px, py = -a.y, a.x\n'
    '            c = (x + int(a.x * (r + 8)), y + int(a.y * (r + 8)))\n'
    '            pygame.draw.line(surf, (170, 180, 195), (c[0] - int(px * r * 1.3), c[1] - int(py * r * 1.3)), (c[0] + int(px * r * 1.3), c[1] + int(py * r * 1.3)), 9)\n'
    '            pygame.draw.line(surf, (230, 235, 245), (c[0] - int(px * r * 1.1), c[1] - int(py * r * 1.1)), (c[0] + int(px * r * 1.1), c[1] + int(py * r * 1.1)), 3)\n'
    '        elif role == "escort":\n'
    '            pygame.draw.circle(surf, (255, 60, 60), (x, y - r - 2), 4)\n'
    '        elif role == "scout":\n'
    '            pygame.draw.line(surf, (200, 220, 120), (x - r, y - r + 2), (x + r, y - r + 2), 2)\n\n'
    '    def _draw_orig(self, surf):\n        if not self.alive:\n            return\n        now = self.world.time\n        base_surf = surf\n        if self.archetype == "death_creator":')
# 소환 구성 변경
rep("        specs = [('tank', '방패 계엄군', 0), ('tank', '방패 계엄군', 1), ('scout', '정찰 계엄군', 2), ('scout', '정찰 계엄군', 3)]\n",
    "        specs = [('tank', '방패 계엄군', 0, 'shield'), ('tank', '방패 계엄군', 1, 'shield'), ('tank', '호위 계엄군', 2, 'escort'), ('tank', '호위 계엄군', 3, 'escort'), ('scout', '정찰 계엄군', 4, 'scout'), ('scout', '정찰 계엄군', 5, 'scout')]\n")
rep("        for base, nm, i in specs:\n            ang = i * 1.5708 + 0.785\n",
    "        for base, nm, i, role in specs:\n            ang = i * 1.047 + 0.5\n")
rep("            if base == 'tank':\n                m.max_hp = m.hp = 900\n                m.damage = user.damage * 0.35\n                m.speed = int(m.speed * 0.9)\n                m.yoon_shield = True\n"
    "            else:\n                m.max_hp = m.hp = 420\n                m.damage = user.damage * 0.55\n                m.speed = int(m.speed * 1.2)\n",
    "            m.yoon_role = role\n            m.yoon_idx = i\n            m.fire_rate = 0.16\n            m.damage = user.damage * 0.16\n            m.range = 560\n"
    "            if role == 'shield':\n                m.max_hp = m.hp = 1100\n                m.yoon_shield = True\n"
    "            elif role == 'escort':\n                m.max_hp = m.hp = 800\n"
    "            else:\n                m.max_hp = m.hp = 450\n                m.speed = int(m.speed * 1.25)\n")
# 역할별 이동 (플레이어 틱 맨 앞)
rep("        if getattr(self, 'yoon_exp', 0.0) and w.time >= self.yoon_exp:\n",
    "        self._bs_skipmove = False\n"
    "        _role = getattr(self, 'yoon_role', None)\n"
    "        if _role and getattr(self, 'yoon_owner', None) is not None and self.yoon_owner.alive and w.time < self.yoon_exp:\n"
    "            _o = self.yoon_owner\n"
    "            _en = [e for e in w.players if e.alive and e.team != self.team and not getattr(e, 'yoon_role', None)]\n"
    "            _t = min(_en, key=lambda e: (e.pos - _o.pos).length_squared()) if _en else None\n"
    "            _fd = (_t.pos - _o.pos) if _t is not None else vec2(1, 0)\n"
    "            _fd = _fd.normalize() if _fd.length_squared() > 1 else vec2(1, 0)\n"
    "            if _t is not None:\n                _ad = _t.pos - self.pos\n                if _ad.length_squared() > 1:\n                    self._aim_d = _ad.normalize()\n"
    "            _sd = vec2(-_fd.y, _fd.x)\n"
    "            if _role == 'shield':\n                _goal = _o.pos + _fd * 105 + _sd * (48 if self.yoon_idx % 2 == 0 else -48)\n"
    "            elif _role == 'escort':\n                _goal = _o.pos + _sd * (78 if self.yoon_idx % 2 == 0 else -78) - _fd * 20\n"
    "            else:\n                _goal = None\n"
    "            if _goal is not None:\n"
    "                _dv = _goal - self.pos\n                _dl = _dv.length()\n"
    "                if _dl > 2:\n"
    "                    _np = self.pos + _dv / _dl * min(_dl, max(self.speed, _o.speed * 1.3) * dt)\n"
    "                    if not w.grid.blocked(int(_np.x // TILE), int(_np.y // TILE)):\n                        self.pos = _np\n"
    "                self.vel = vec2(0, 0)\n                self._bs_skipmove = True\n"
    "                if _t is not None and (_t.pos - self.pos).length() < self.range:\n                    self.fire(w.time, _t.pos - self.pos)\n"
    "            else:\n"
    "                _st = vec2(-self._aim_d.y, self._aim_d.x) if hasattr(self, '_aim_d') else vec2(0, 1)\n"
    "                _np = self.pos + _st * math.sin(w.time * 5.0 + self.yoon_idx * 2) * self.speed * 0.9 * dt\n"
    "                if not w.grid.blocked(int(_np.x // TILE), int(_np.y // TILE)):\n                    self.pos = _np\n"
    "        if getattr(self, 'yoon_exp', 0.0) and w.time >= self.yoon_exp:\n")
rep("        if getattr(self, 'slide_until', 0.0) > self.world.time:\n            return\n",
    "        if getattr(self, 'slide_until', 0.0) > self.world.time or getattr(self, '_bs_skipmove', False):\n            return\n")
# 소총탄: 얇고 빠르고 약하게
rep("        if _ok and self.next_fire != _nf and self.archetype == 'medic' and getattr(self, 'medic_mg', False):\n",
    "        if _ok and self.next_fire != _nf and getattr(self, 'yoon_role', None):\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.alive = False\n"
    "            _d = aim_dir.normalize()\n            _d = vec2(_d.x + random.uniform(-0.04, 0.04), _d.y + random.uniform(-0.04, 0.04)).normalize()\n"
    "            _b = Bullet(self, self.pos + _d * (self.radius + 12), _d * 1250, self.damage, radius=3, max_dist=self.range)\n"
    "            _b.color_override = (255, 230, 150)\n            self.world.bullets.append(_b)\n"
    "            self._aim_d = _d\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'medic' and getattr(self, 'medic_mg', False):\n")
# 호위: 윤석열이 받는 피해의 절반을 대신 맞음
rep("            self._bs_hit_t = self.world.time\n",
    "            self._bs_hit_t = self.world.time\n"
    "            if self.archetype == 'yoon_suk_yeol':\n"
    "                _gd = [m for m in self.world.players if m.alive and getattr(m, 'yoon_owner', None) is self and getattr(m, 'yoon_role', None) == 'escort' and (m.pos - self.pos).length() < 140]\n"
    "                if _gd:\n                    _gd[0].take_damage(dmg * 0.5, attacker)\n                    dmg *= 0.5\n")

# 19) v53: 다시 플레이 버튼 (모바일) · 선택 화면 · 빠른 시작
rep("                screen.fill((0,0,0))\n                world.draw()\n                pygame.display.flip()\n            \n            TOUCHUI.in_match = False\n",
    "                screen.fill((0,0,0))\n                world.draw()\n"
    "                if world.state in ('match_over', 'round_over') and not getattr(world, 'is_duel_mode', False):\n"
    "                    _rb = pygame.Rect(WIDTH // 2 - 330, HEIGHT - 190, 310, 96)\n                    _mb = pygame.Rect(WIDTH // 2 + 20, HEIGHT - 190, 310, 96)\n"
    "                    _ui = _ui_for_screen()\n                    _ui.update_mouse()\n"
    "                    _ui.button(screen, _rb, '다시 플레이' if world.state == 'match_over' else '다음 라운드', 'rp_again', (49, 130, 246), size=38)\n"
    "                    _ui.button(screen, _mb, '메뉴로', 'rp_menu', (52, 54, 66), size=38)\n"
    "                    for _ev in pygame.event.get(pygame.MOUSEBUTTONDOWN):\n"
    "                        if _rb.collidepoint(_ev.pos):\n                            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r, mod=0, unicode='r', scancode=0))\n"
    "                        elif _mb.collidepoint(_ev.pos):\n                            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode='', scancode=0))\n"
    "                pygame.display.flip()\n            \n            TOUCHUI.in_match = False\n")
rep("def select_practice_pair(screen, font):\n", open("/home/claude/bsapk/game/picker_code.py", encoding="utf-8").read())
rep("def select_training_brawler(screen, font):\n    clock = pygame.time.Clock()", "def _select_training_old(screen, font):\n    clock = pygame.time.Clock()")
rep("            if online_sess is None:\n                _loading_screen(screen, [(\"전장 준비\", lambda: None), (\"브롤러 소환\", lambda: None)], 0.7)\n", "")
rep("    _loading_screen(screen, [(\"글꼴 준비\", _warm_fonts), (\"화면 효과 준비\", _warm_ui), (\"온라인 모듈 준비\", _warm_net), (\"거의 다 됐어요\", lambda: None)], 1.6)\n",
    "    _warm_ui()\n    import threading as _th0\n    _th0.Thread(target=_warm_net, daemon=True).start()\n")

# 20) v54: 메뉴 토스 카드 · 경쟁전 픽 카드 · 깨진 문자
rep('    ui.title(screen, "BS 유준스타즈", (WIDTH // 2, 56), 84)\n    ui.text(screen, "모드를 선택하세요", (WIDTH // 2, 150), 34, (170, 190, 235), center=True, bold=False)\n',
    '    import time as _tmm\n    _e = min(1.0, (_tmm.time() - ui.state_t0) / 0.4)\n    _e = 1 - (1 - _e) ** 3\n'
    '    _x0 = _menu_rects()[0].x\n'
    '    ui.text(screen, "유준스타즈", (_x0, 40 + int((1 - _e) * 20)), 76, (255, 255, 255), shadow=False)\n'
    '    ui.text(screen, "오늘은 뭐 하고 놀까요?", (_x0, 158), 30, (139, 149, 161), bold=False, shadow=False)\n')
rep("        ui.button(screen, r, lab, str(k), col, size=44, sub=sub)\n",
    "        ui.card(screen, r, lab, str(k), col, sub=sub, idx=_MENU_CARDS.index((k, lab, sub, col)) if (k, lab, sub, col) in _MENU_CARDS else 0, icon={'온라인 1대1': 'online', '경쟁전': 'trophy', '1대1 듀얼': 'swords', '기본 3v3': 'team', '연습 모드': 'target', '1대1 연습장': 'dumbbell', '3인용': 'three', '훈련장': 'sandbag', '리더보드': 'chart', '2P 토글': 'pad', '설정': 'gear', '패치노트': 'doc', '내 전적': 'card', '티어표': 'tier'}.get(lab))\n")
rep('hint = hint_f.render("再클릭 = 확定", True, (255, 220, 90))\n                        if hint.get_width() > cell_w - 10:\n                            hint = hint_f.render("再클릭", True, (255, 220, 90))',
    'hint = hint_f.render("한 번 더 누르면 확정", True, (255, 255, 255))\n                        if hint.get_width() > cell_w - 10:\n                            hint = hint_f.render("한 번 더!", True, (255, 255, 255))')
rep("""                base_col = (28, 28, 36)
                border_col = (55, 55, 70)
                if is_banned:
                    base_col = (40, 24, 26)
                    border_col = (140, 50, 55)
                elif is_picked:
                    pt = 0 if arch_name in p1_picks else 1
                    base_col = (24, 44, 34) if pt == 0 else (46, 40, 22)
                    border_col = (90, 190, 140) if pt == 0 else (210, 185, 85)
                elif is_temp:
                    pulse_bright = int(130 + math.sin(fx_pulse * 6) * 50)
                    base_col = (50, 46, 24)
                    border_col = (pulse_bright, 220, 100)
                elif is_hover:
                    base_col = (40, 40, 55)
                    border_col = (190, 190, 210)

                pygame.draw.rect(screen, base_col, card_rect, border_radius=6)
                bw = 2 if (is_hover or is_temp or is_picked or is_banned) else 1
                pygame.draw.rect(screen, border_col, card_rect, bw, border_radius=6)
""", """                base_col = (38, 40, 49)
                if is_banned:
                    base_col = (60, 30, 34)
                elif is_picked:
                    pt = 0 if arch_name in p1_picks else 1
                    base_col = (28, 70, 130) if pt == 0 else (120, 90, 30)
                elif is_temp:
                    base_col = (49, 130, 246)
                    card_rect = card_rect.inflate(int(6 + 4 * math.sin(fx_pulse * 8)), int(6 + 4 * math.sin(fx_pulse * 8)))
                elif is_hover:
                    base_col = (52, 55, 66)
                pygame.draw.rect(screen, base_col, card_rect, border_radius=18)
""")
rep("def _cp_name(nm, f, w, col):\n", "def _cp_name(nm, f, w, col):\n    nm = _short_name(nm)\n    s = f.render(nm, True, col)\n    if s.get_width() > w:\n        s = pygame.transform.smoothscale(s, (w, max(1, int(s.get_height() * w / s.get_width()))))\n    return s\n\n\ndef _short_name(nm):\n    return nm\n\n\ndef _cp_name_old(nm, f, w, col):\n")

# 21) 공통 스크롤 · 모바일 리더보드 · 픽 추천 개선
rep("def _run_leaderboard(screen, font):\n    \"\"\"글래스모피즘 단일 리더보드 실행\"\"\"\n", "def _run_leaderboard_old(screen, font):\n")
rep("def _dr_recommend(rec_mode, phase, bans, picks, my_picks, enemy_picks):\n", open("/home/claude/bsapk/game/ui2_code.py", encoding="utf-8").read())
# 경쟁전 카드 글씨: 과하게 큰 글씨 → 적당히 굵게, 역할 표시
for _o, _n in (('tf = pygame.font.SysFont("malgungothic", max(16, cell_h // 5))\n                    tdisp', 'tf = pygame.font.SysFont("malgungothic", 26)\n                    tdisp'),
               ('tf = pygame.font.SysFont("malgungothic", max(20, cell_h // 4), bold=True)\n                        tdisp', 'tf = pygame.font.SysFont("malgungothic", 34, bold=True)\n                        tdisp'),
               ('tf = pygame.font.SysFont("malgungothic", max(20, cell_h // 4))\n                        tdisp = _cp_name(nm, tf, cell_w - 14, name_col)\n                        screen.blit(tdisp, (card_rect.centerx - tdisp.get_width()//2, card_rect.centery - tdisp.get_height()//2))',
                'tf = pygame.font.SysFont("malgungothic", 34, bold=True)\n                        tdisp = _cp_name(nm, tf, cell_w - 28, name_col)\n                        screen.blit(tdisp, (card_rect.x + 20, card_rect.centery - tdisp.get_height() + 4))\n'
                '                        _rl0 = _PK_ROLE.get(ARCHETYPE_ROLE.get(arch_name, ""), "rng")\n'
                '                        _rs0 = pygame.font.SysFont("malgungothic", 22).render({"rng": "원거리", "mel": "근접", "sup": "탱/서폿"}[_rl0], True, (139, 149, 161))\n'
                '                        screen.blit(_rs0, (card_rect.x + 20, card_rect.centery + 10))\n'
                '                        pygame.draw.circle(screen, {"rng": (49, 130, 246), "mel": (240, 82, 82), "sup": (0, 196, 113)}[_rl0], (card_rect.right - 22, card_rect.y + 22), 7)'),
               ('hint = hint_f.render("임시선택", True, (170, 170, 190))\n                            screen.blit(hint, (card_rect.centerx - hint.get_width()//2, card_rect.bottom - 12))',
                'hint = hint_f.render("한 번 더 누르면 선택", True, (176, 184, 193))\n                            screen.blit(hint, (card_rect.x + 20, card_rect.bottom - hint.get_height() - 14))'),
               ('screen.blit(hint, (card_rect.centerx - hint.get_width()//2, card_rect.bottom - 14))', 'screen.blit(hint, (card_rect.centerx - hint.get_width()//2, card_rect.bottom - hint.get_height() - 14))')):
    rep(_o, _n, src.count(_o) if src.count(_o) > 1 else 1)
rep("                hint_f = pygame.font.SysFont(\"malgungothic\", max(13, cell_h // 7))\n                            hint = hint_f.render(\"한 번 더 누르면 선택\"",
    "                hint_f = pygame.font.SysFont(\"malgungothic\", 20)\n                            hint = hint_f.render(\"한 번 더 누르면 선택\"") if False else None
rep('hint_f = pygame.font.SysFont("malgungothic", max(13, cell_h // 7))', 'hint_f = pygame.font.SysFont("malgungothic", 20)', 2)

# 22) v54: 추천 패널 · 모드 추첨 · 코인 · 키보드 버그 · 결과 화면 블러
rep("def _draw_drafter_fairy(screen, rec, phase, picker, fx_pulse):\n", open("/home/claude/bsapk/game/ui3_code.py", encoding="utf-8").read())
rep("def play_roulette_animation(screen, font):\n", open("/home/claude/bsapk/game/ui4_code.py", encoding="utf-8").read())
rep("    # 브롤러 검색 (슬래시 '/' 키로 토글 / 검색바 클릭)\n    try:\n        pygame.key.start_text_input()\n",
    "    # 브롤러 검색 (슬래시 '/' 키로 토글 / 검색바 클릭) — 모바일에서 키보드가 저절로 열리지 않게 처음엔 끔\n    try:\n        pygame.key.stop_text_input()\n")
# 코인: 토스 스타일 (깔끔한 동전 + 결과 카드)
rep("""            overlay_bg.fill((0, 0, 0, 180))
            screen.blit(overlay_bg, (0, 0))
""", """            overlay_bg.fill((23, 23, 28, 245))
            screen.blit(overlay_bg, (0, 0))
            try:
                pygame.key.stop_text_input()
            except Exception:
                pass
""")
rep("""                coin_col = (100, 160, 255) if side == 0 else (255, 150, 150)""", """                coin_col = (49, 130, 246) if side == 0 else (255, 150, 60)""")
rep("""                pygame.draw.ellipse(coin_surf, (80, 60, 20), (0, 0, max(coin_w, 1), max(coin_h, 1)))""", """                pygame.draw.ellipse(coin_surf, (255, 255, 255), (0, 0, max(coin_w, 1), max(coin_h, 1)))""")
rep("""                clabel = cfont.render(txt, True, (30, 20, 10))""", """                clabel = cfont.render(txt, True, (255, 255, 255))""")
rep("""                title = font.render("선픽자를 결정 중...", True, (255, 220, 120))
                screen.blit(title, (WIDTH//2 - title.get_width()//2, cy - 180))""", """                title = _ui_font_big(56).render("누가 먼저 고를까요?", True, (255, 255, 255))
                screen.blit(title, (WIDTH//2 - title.get_width()//2, cy - 230))""")
rep("""                winner_col = (100, 200, 255) if first_picker == 0 else (255, 150, 150)""", """                winner_col = (49, 130, 246) if first_picker == 0 else (255, 150, 60)""")
rep("""                pygame.draw.circle(screen, winner_col, (WIDTH//2, HEIGHT//2), int(160 * pop_scale), 6)
                pygame.draw.circle(screen, (255, 255, 255), (WIDTH//2, HEIGHT//2), int(130 * pop_scale), 3)""", """                pygame.draw.circle(screen, winner_col, (WIDTH//2, HEIGHT//2), int(150 * pop_scale))""")
rep("""                biglabel = bfont.render(winner_txt, True, winner_col)""", """                biglabel = bfont.render(winner_txt, True, (255, 255, 255))""")
rep("""                subfont = pygame.font.SysFont("malgungothic", 28)
                sub = subfont.render(f"{winner_txt} 이(가) 먼저 픽합니다!", True, (255, 255, 255))
                screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 130))""", """                subfont = _ui_font_big(40)
                sub = subfont.render(f"{winner_txt}가 먼저 골라요", True, (255, 255, 255))
                screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 190))""")
# 경기 끝 버튼: 뒤를 흐리게 + 결과 카드
rep("                if world.state in ('match_over', 'round_over') and not getattr(world, 'is_duel_mode', False):\n",
    "                if world.state in ('match_over', 'round_over') and not getattr(world, 'is_duel_mode', False):\n"
    "                    _sm = pygame.transform.smoothscale(screen, (WIDTH // 10, HEIGHT // 10))\n"
    "                    _sm = pygame.transform.smoothscale(_sm, (WIDTH // 5, HEIGHT // 5))\n"
    "                    screen.blit(pygame.transform.smoothscale(_sm, (WIDTH, HEIGHT)), (0, 0))\n"
    "                    _dm = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)\n                    _dm.fill((16, 16, 20, 150))\n                    screen.blit(_dm, (0, 0))\n"
    "                    _mw = getattr(world, 'match_winner', None) if world.state == 'match_over' else getattr(world, 'round_winner', None)\n"
    "                    _tt = '무승부' if _mw in (None, -1) else ('승리!' if _mw == 0 else '패배')\n"
    "                    _ts = _ui_font_big(120).render(_tt, True, (255, 255, 255))\n"
    "                    screen.blit(_ts, (WIDTH // 2 - _ts.get_width() // 2, HEIGHT // 2 - 220))\n"
    "                    _ss = _ui_font_big(34).render('경기 종료' if world.state == 'match_over' else '라운드 종료', True, (176, 184, 193))\n"
    "                    screen.blit(_ss, (WIDTH // 2 - _ss.get_width() // 2, HEIGHT // 2 - 70))\n")
rep("                    _rb = pygame.Rect(WIDTH // 2 - 330, HEIGHT - 190, 310, 96)\n                    _mb = pygame.Rect(WIDTH // 2 + 20, HEIGHT - 190, 310, 96)\n",
    "                    _rb = pygame.Rect(WIDTH // 2 - 330, HEIGHT // 2 + 40, 310, 100)\n                    _mb = pygame.Rect(WIDTH // 2 + 20, HEIGHT // 2 + 40, 310, 100)\n")

# 23) 신규 브롤러: 히트맨
rep('    "shield_counter",\n    "death_creator",\n]\nBRAWLER_SKILL_NAMES', '    "shield_counter",\n    "death_creator",\n    "hitman",\n]\nBRAWLER_SKILL_NAMES')
rep('    "death_creator": {"Q": "해골 군단 소환"', '    "hitman": {"Q": "헤드샷", "E": "잠입", "DASH": "회피 구르기"},\n    "death_creator": {"Q": "해골 군단 소환"')
rep('    "death_creator": "죽음의 창시자 (Death Creator)",', '    "death_creator": "죽음의 창시자 (Death Creator)",\n    "hitman": "히트맨 (Hitman)",')
rep('    "death_creator": "special",\n', '    "death_creator": "special",\n    "hitman": "assassin",\n')
rep('    "death_creator": "marksman",\n', '    "death_creator": "marksman",\n    "hitman": "marksman",\n')
rep('    "death_creator": (1100, 150, 0.65, 520, 165),', '    "death_creator": (1100, 150, 0.65, 520, 165),\n    "hitman": (1050, 160, 0.75, 700, 200),')
rep('        elif self.archetype == "death_creator":\n            self.radius = 22\n',
    '        elif self.archetype == "hitman":\n            self.max_hp = 1050\n            self.speed = 200\n            self.damage = 160\n            self.fire_rate = 0.75\n            self.range = 700\n            self.bullet_speed = 1400\n'
    '        elif self.archetype == "death_creator":\n            self.radius = 22\n')
rep('        if self.archetype == "death_creator":\n            self.skill_q = Skill(13.0)',
    '        if self.archetype == "hitman":\n            self.skill_q = Skill(7.5)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(12.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "death_creator":\n            self.skill_q = Skill(13.0)')
# 스킬
rep("        if False:\n            if not self.can_use(t):",
    "        if a == 'hitman':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else vec2(1, 0)\n"
    "            if mode == 'q':\n"
    "                user.hm_aim_until = w.time + 0.45\n                user.hm_aim_dir = d\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -34), '조준...', (255, 90, 90), 0.5])\n"
    "            else:\n"
    "                user.hm_stealth_until = w.time + 1.4\n                user.hm_ambush = True\n"
    "                user.knockback_dir = vec2(-d.y, d.x)\n                user.knockback_speed = 820.0\n                user.knockback_until = w.time + 0.2\n"
    "                user.invulnerable_until = max(getattr(user, 'invulnerable_until', 0.0), w.time + 0.25)\n"
    "                user.speed_boost_until = max(getattr(user, 'speed_boost_until', 0.0), w.time + 1.4)\n"
    "                w.skill_fx.append([user.pos.copy(), 0.0, 70.0, (120, 120, 140), 0.4])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -34), '잠입', (170, 170, 190), 0.7])\n"
    "            return\n"
    "        if False:\n            if not self.can_use(t):")
# 틱: 계약 표적 · 3점사 · 헤드샷 발사
rep("        self._bs_skipmove = False\n",
    "        self._bs_skipmove = False\n"
    "        if self.archetype == 'hitman':\n            self._hm_tick(dt)\n")
rep("    def slide(self, t, dirv):\n",
    "    def _hm_tick(self, dt):\n"
    "        w = self.world\n        now = w.time\n"
    "        mk = getattr(self, 'hm_mark', None)\n"
    "        if mk is not None and not mk.alive:\n"
    "            self.hm_mark = None\n"
    "            self.hm_stack = 0\n"
    "        if now >= getattr(self, '_hm_pick_t', 0.0):\n"
    "            self._hm_pick_t = now + 1.0\n"
    "            en = [e for e in w.players if e.alive and e.team != self.team and not getattr(e, 'yoon_role', None) and e.archetype not in ('heist_safe', 'sandbag', 'bruiser_turret', 'zeropang_summon')]\n"
    "            if en and (mk is None or not mk.alive):\n                self.hm_mark = min(en, key=lambda e: (e.pos - self.pos).length_squared())\n"
    "        mk = getattr(self, 'hm_mark', None)\n"
    "        if mk is not None and mk.alive and int(now * 30) % 3 == 0:\n"
    "            for _k in range(getattr(self, 'hm_stack', 0)):\n"
    "                w.skill_fx.append([mk.pos + vec2((_k - 2) * 12, -mk.radius - 26), 0.0, 5.0, (255, 60, 60), 0.12])\n"
    "        q = getattr(self, 'hm_burst', None)\n"
    "        if q:\n"
    "            while q and now >= q[0][0]:\n"
    "                _t0, d0 = q.pop(0)\n"
    "                b = Bullet(self, self.pos + d0 * (self.radius + 10), d0 * self.bullet_speed, self.damage * 0.45 * (2.0 if getattr(self, '_hm_amb_now', False) else 1.0), radius=4, max_dist=self.range)\n"
    "                b.color_override = (255, 235, 160)\n                w.bullets.append(b)\n"
    "        au = getattr(self, 'hm_aim_until', 0.0)\n"
    "        if au:\n"
    "            d = self.hm_aim_dir\n"
    "            for k in range(1, 9):\n                w.skill_fx.append([self.pos + d * (k * 110), 0.0, 3.0, (255, 60, 60), 0.05])\n"
    "            if now >= au:\n"
    "                self.hm_aim_until = 0.0\n"
    "                _full = getattr(self, 'hm_stack', 0) >= 5\n"
    "                b = Bullet(self, self.pos + d * (self.radius + 12), d * 2100, self.damage * (5.0 if _full else 2.6), radius=7, max_dist=1150, pierce=True)\n"
    "                b.hm_exec = _full\n                self.hm_stack = 0\n"
    "                b.color_override = (255, 70, 70)\n                b.hm_headshot = True\n                w.bullets.append(b)\n"
    "                w.skill_fx.append([self.pos + d * 30, 0.0, 34.0, (255, 220, 150), 0.25])\n"
    "                w.damage_texts.append([self.pos.copy() + vec2(0, -34), '헤드샷!', (255, 80, 80), 0.8])\n"
    "        if now >= getattr(self, 'hm_stealth_until', 0.0):\n            self.hm_ambush = False\n"
    "\n"
    "    def slide(self, t, dirv):\n")
# 평타: 3점사 (첫 발 즉시 + 2발 예약), 잠입 중 첫 공격 2배
rep("        if _ok and self.next_fire != _nf and getattr(self, 'yoon_role', None):\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'hitman':\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.alive = False\n"
    "            _d = aim_dir.normalize()\n"
    "            self._hm_amb_now = bool(getattr(self, 'hm_ambush', False))\n"
    "            if self._hm_amb_now:\n                self.hm_ambush = False\n                self.hm_stealth_until = 0.0\n                self.world.damage_texts.append([self.pos.copy() + vec2(0, -34), '기습!', (255, 230, 120), 0.7])\n"
    "            self.hm_burst = [(self.world.time + 0.0, _d), (self.world.time + 0.07, _d), (self.world.time + 0.14, _d)]\n"
    "            self._aim_d = _d\n"
    "        if _ok and self.next_fire != _nf and getattr(self, 'yoon_role', None):\n")
# 계약 표적 추가 피해
rep("            self._bs_hit_t = self.world.time\n",
    "            self._bs_hit_t = self.world.time\n"
    "            if getattr(attacker, 'archetype', None) == 'hitman':\n"
    "                attacker.hm_mark = self\n"
    "                _st = getattr(attacker, 'hm_stack', 0)\n"
    "                dmg *= 1.0 + 0.06 * _st\n"
    "                if not getattr(self, '_hm_counted', False) and self.world.time - getattr(attacker, '_hm_last_stack', 0.0) > 0.25:\n"
    "                    attacker._hm_last_stack = self.world.time\n"
    "                    attacker.hm_stack = min(5, _st + 1)\n"
    "                    if attacker.hm_stack == 5 and _st < 5:\n"
    "                        self.world.damage_texts.append([attacker.pos.copy() + vec2(0, -40), '계약 완성 · 헤드샷 강화', (255, 220, 120), 1.0])\n")
# 외형: 정장 · 중절모 · 빨간 넥타이, 잠입 중엔 흐릿하게
rep('    def draw(self, surf):\n        self._draw_orig(surf)\n',
    '    def draw(self, surf):\n'
    '        if self.archetype == "hitman" and self.alive and self.world.time < getattr(self, "hm_stealth_until", 0.0):\n'
    '            _s = pygame.Surface((int(self.radius * 2 + 12),) * 2, pygame.SRCALPHA)\n'
    '            pygame.draw.circle(_s, (200, 200, 220, 60), (_s.get_width() // 2,) * 2, int(self.radius + 4), 2)\n'
    '            surf.blit(_s, (self.pos.x - _s.get_width() / 2, self.pos.y - _s.get_height() / 2))\n'
    '            return\n'
    '        self._draw_orig(surf)\n'
    '        if self.alive and self.archetype == "hitman":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            pygame.draw.circle(surf, (30, 30, 36), (x, y), r)\n'
    '            pygame.draw.polygon(surf, (240, 240, 240), [(x - 5, y - 2), (x + 5, y - 2), (x, y + r - 3)])\n'
    '            pygame.draw.polygon(surf, (200, 30, 40), [(x - 2, y + 1), (x + 2, y + 1), (x + 3, y + r - 6), (x, y + r - 2), (x - 3, y + r - 6)])\n'
    '            pygame.draw.circle(surf, (14, 14, 18), (x, y), r, 2)\n'
    '            pygame.draw.ellipse(surf, (18, 18, 22), (x - r - 6, y - r - 2, 2 * r + 12, 10))\n'
    '            pygame.draw.rect(surf, (18, 18, 22), (x - r + 4, y - r - 14, 2 * r - 8, 14), border_radius=4)\n'
    '            pygame.draw.rect(surf, (170, 30, 40), (x - r + 4, y - r - 5, 2 * r - 8, 4))\n'
    '            a = getattr(self, "_aim_d", vec2(1, 0))\n'
    '            pygame.draw.line(surf, (60, 60, 70), (x, y), (x + int(a.x * (r + 12)), y + int(a.y * (r + 12))), 4)\n')

# 24) 공식 이름 통일: 모든 픽·검색·추천·티어표·리더보드에서 같은 이름
rep("\nARCHETYPE_ROLE = {\n", """
def _bs_official(nm):
    import re as _re
    nm = _re.sub(r"\\s*\\((?=[A-Za-z0-9])[^)]*\\)\\s*$", "", nm).strip()
    return nm


for _k in list(BRAWLER_KO_NAME):
    BRAWLER_KO_NAME[_k] = _bs_official(BRAWLER_KO_NAME[_k])

ARCHETYPE_ROLE = {
""")

# 25) 암살자 은신 · 사이커/아이조 투사체 잡아 던지기 · 춘람/절망 평타 콤보
rep("                _oa2 = getattr(self.owner, 'archetype', None)\n",
    "                _oa2 = getattr(self.owner, 'archetype', None)\n"
    "                if _oa2 == 'assassin' and getattr(self.owner, 'world', None) is not None and p.team != self.owner.team:\n"
    "                    self.owner.bs_stealth_until = self.owner.world.time + 0.9\n")
rep('        if self.archetype == "hitman" and self.alive and self.world.time < getattr(self, "hm_stealth_until", 0.0):\n',
    '        if self.alive and (self.world.time < getattr(self, "bs_stealth_until", 0.0) or (self.archetype == "hitman" and self.world.time < getattr(self, "hm_stealth_until", 0.0))):\n')
rep("            self._bs_zone_tick(dt)\n            for b in list(self.bullets):\n",
    "            self._bs_zone_tick(dt)\n"
    "            for b in list(self.bullets):\n"
    "                _cb = getattr(b, 'caught_by', None)\n"
    "                if _cb is not None:\n"
    "                    b.life += dt\n"
    "                    if not _cb.alive:\n                        b.alive = False\n                        continue\n"
    "                    _an = self.time * 12.0\n                    b.pos = _cb.pos + vec2(math.cos(_an), math.sin(_an)) * (_cb.radius + 16)\n                    b.vel = vec2(0, 0)\n"
    "                    if self.time >= b.catch_t:\n"
    "                        _en = [e for e in self.players if e.alive and e.team != _cb.team]\n"
    "                        _tg = min(_en, key=lambda e: (e.pos - _cb.pos).length_squared()) if _en else None\n"
    "                        _dv = (_tg.pos - b.pos) if _tg is not None else vec2(1, 0)\n"
    "                        _dv = _dv.normalize() if _dv.length_squared() > 0 else vec2(1, 0)\n"
    "                        b.vel = _dv * 950\n                        b.damage *= 1.3\n                        b.caught_by = None\n                        b.hit_targets = set()\n                        b.origin = b.pos.copy()\n"
    "                        self.skill_fx.append([b.pos.copy(), 0.0, 30.0, (200, 140, 255), 0.25])\n"
    "                        self.damage_texts.append([_cb.pos.copy() + vec2(0, -30), '되던지기!', (210, 160, 255), 0.7])\n"
    "                    continue\n"
    "                if b.alive and getattr(b, 'owner', None) is not None:\n"
    "                    for _ps in self.players:\n"
    "                        if _ps.alive and _ps.archetype in ('psyker', 'aizo') and _ps.team != b.owner.team and self.time >= getattr(_ps, '_catch_cd', 0.0) and (b.pos - _ps.pos).length() < _ps.radius + 70:\n"
    "                            _ps._catch_cd = self.time + 1.3\n"
    "                            b.caught_by = _ps\n                            b.catch_t = self.time + 0.35\n                            b.owner = _ps\n"
    "                            self.skill_fx.append([b.pos.copy(), 0.0, 26.0, (180, 120, 255), 0.2])\n"
    "                            break\n"
    "                    if getattr(b, 'caught_by', None) is not None:\n                        continue\n")
rep("            self._bs_hit_t = self.world.time\n",
    "            self._bs_hit_t = self.world.time\n"
    "            _aa = getattr(attacker, 'archetype', None)\n"
    "            if _aa in ('chunram', 'despair') and self.world.time - getattr(attacker, '_cb_last', 0.0) > 0.18:\n"
    "                attacker._cb_last = self.world.time\n"
    "                if self.world.time - getattr(attacker, '_cb_first', 0.0) > 2.5:\n                    attacker._cb_n = 0\n"
    "                attacker._cb_n = getattr(attacker, '_cb_n', 0) + 1\n"
    "                if attacker._cb_n == 1:\n                    attacker._cb_first = self.world.time\n"
    "                if attacker._cb_n >= 3:\n"
    "                    attacker._cb_n = 0\n"
    "                    if _aa == 'chunram':\n"
    "                        dmg *= 1.9\n"
    "                        _k = self.pos - attacker.pos\n"
    "                        if _k.length_squared() > 0:\n                            self.knockback_dir = _k.normalize()\n                            self.knockback_speed = 700.0\n                            self.knockback_until = self.world.time + 0.25\n"
    "                        self.world.damage_texts.append([self.pos.copy() + vec2(0, -30), '삼연격!', (120, 220, 255), 0.8])\n"
    "                        self.world.skill_fx.append([self.pos.copy(), 0.0, 60.0, (120, 220, 255), 0.3])\n"
    "                    elif not getattr(attacker, 'ds_ready', False):\n"
    "                        attacker.ds_ready = True\n"
    "                        self.world.damage_texts.append([attacker.pos.copy() + vec2(0, -34), '절망 준비', (180, 100, 230), 0.7])\n")

# 26) 강제 업데이트: '나중에' 없음, 다운로드 → 기본 브라우저로 공식 사이트
rep("def _open_release():\n    url = (_UPD[\"info\"] or {}).get(\"url\") or RELEASE_URL\n",
    "def _open_release():\n    url = 'https://yujunstars.edgeone.dev/'\n"
    "    try:\n        import ctypes as _ct\n        _l = _ct.CDLL('libSDL2.so') if TOUCHUI.ANDROID else None\n"
    "        if _l is not None:\n            _l.SDL_OpenURL.argtypes = [_ct.c_char_p]\n            if _l.SDL_OpenURL(url.encode()) == 0:\n                return\n"
    "    except Exception:\n        pass\n"
    "    try:\n        import pygame as _pg\n        if hasattr(_pg, 'system') and hasattr(_pg.system, 'open_url'):\n            _pg.system.open_url(url)\n    except Exception:\n        pass\n")
rep('    if not _outdated() or _UPD["dismissed"]:\n        return\n    import time as _t\n', '    if not _outdated():\n        return\n    import time as _t\n')
rep('    ui.button(screen, b1, "다운로드", "upd_dl", (60, 150, 110), size=38)\n    ui.button(screen, b2, "나중에", "upd_later", (90, 90, 110), size=38)\n',
    '    _bd = pygame.Rect(p.x + 60, b1.y, p.w - 120, b1.h)\n    ui.button(screen, _bd, "업데이트 다운로드", "upd_dl", (49, 130, 246), size=40)\n')
rep('    if _outdated() and not _UPD["dismissed"]:\n        _p, _b1, _b2 = _upd_rects()\n        if _b1.collidepoint(pos):\n            _open_release()\n        elif _b2.collidepoint(pos):\n            _UPD["dismissed"] = True\n',
    '    if _outdated():\n        _p, _b1, _b2 = _upd_rects()\n        if pygame.Rect(_p.x + 60, _b1.y, _p.w - 120, _b1.h).collidepoint(pos):\n            _open_release()\n')
rep("                if event.type == pygame.MOUSEBUTTONDOWN and getattr(event, 'button', 1) == 1:\n                    _lk = _lobby_hit(event.pos)\n",
    "                if event.type == pygame.KEYDOWN and _outdated() and event.key not in (pygame.K_ESCAPE, -1):\n                    continue\n"
    "                if event.type == pygame.MOUSEBUTTONDOWN and getattr(event, 'button', 1) == 1:\n                    _lk = _lobby_hit(event.pos)\n")

# 27) 절망의 일격: 보라 유령탄 (S자 · 필중 · 짧은 사거리) / 사거리 밖이면 작은 유령 소환
rep("        if _ok and self.next_fire != _nf and self.archetype == 'hitman':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'despair' and getattr(self, 'ds_ready', False):\n"
    "            self.ds_ready = False\n"
    "            _w = self.world\n"
    "            _en = [e for e in _w.players if e.alive and e.team != self.team and (e.pos - self.pos).length() < 400]\n"
    "            if _en:\n"
    "                _tg = min(_en, key=lambda e: (e.pos - self.pos).length_squared())\n"
    "                _b = Bullet(self, self.pos.copy(), vec2(0, 0), self.damage * 1.5, radius=12, life=4.0)\n"
    "                _b.ds_ghost = _tg\n                _b.ds_t0 = _w.time\n                _b.color_override = (170, 90, 230)\n"
    "                _w.bullets.append(_b)\n"
    "                _w.damage_texts.append([self.pos.copy() + vec2(0, -34), '절망의 일격', (190, 110, 240), 0.8])\n"
    "            else:\n"
    "                _w.bs_zones.append(['ghost', self.pos.copy(), 0.0, self.damage * 0.9, _w.time + 6.0, self])\n"
    "                _w.damage_texts.append([self.pos.copy() + vec2(0, -34), '작은 유령', (190, 110, 240), 0.7])\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'hitman':\n")
rep("                _cb = getattr(b, 'caught_by', None)\n",
    "                _gt = getattr(b, 'ds_ghost', None)\n"
    "                if _gt is not None:\n"
    "                    if not _gt.alive or not b.alive or self.time - b.ds_t0 > 4.0:\n                        b.alive = False\n                        self.bullets.remove(b)\n                        continue\n"
    "                    _dv = _gt.pos - b.pos\n                    _dl = _dv.length()\n"
    "                    if _dl < _gt.radius + 10:\n"
    "                        _gt.take_damage(b.damage, b.owner)\n"
    "                        _gt.slow_until = max(getattr(_gt, 'slow_until', 0.0), self.time + 1.8)\n"
    "                        b.owner.hp = min(b.owner.max_hp, b.owner.hp + b.damage * 0.5)\n"
    "                        self.skill_fx.append([_gt.pos.copy(), 0.0, 70.0, (160, 80, 220), 0.4])\n"
    "                        b.alive = False\n                        self.bullets.remove(b)\n                        continue\n"
    "                    _f = _dv / max(1.0, _dl)\n                    _sd = vec2(-_f.y, _f.x) * math.sin((self.time - b.ds_t0) * 9.0) * min(1.0, _dl / 160.0) * 1.1\n"
    "                    _mv = (_f + _sd)\n                    _mv = _mv.normalize() if _mv.length_squared() > 0 else _f\n"
    "                    b.pos = b.pos + _mv * 560.0 * dt\n                    b.vel = _mv * 560.0\n"
    "                    continue\n"
    "                _cb = getattr(b, 'caught_by', None)\n")
rep("            elif kind == 'gshield':\n",
    "            elif kind == 'ghost':\n"
    "                _en = [e for e in self.players if e.alive and e.team != ow.team]\n"
    "                if _en:\n"
    "                    _tg = min(_en, key=lambda e: (e.pos - pos).length_squared())\n"
    "                    _dv = _tg.pos - pos\n"
    "                    if _dv.length() < _tg.radius + 10:\n"
    "                        _tg.take_damage(v, ow)\n                        _tg.slow_until = max(getattr(_tg, 'slow_until', 0.0), now + 1.0)\n"
    "                        self.skill_fx.append([pos.copy(), 0.0, 50.0, (160, 80, 220), 0.3])\n"
    "                        z[4] = 0.0\n"
    "                    elif _dv.length_squared() > 0:\n"
    "                        z[1] = pos + _dv.normalize() * 230.0 * dt + vec2(0, math.sin(now * 6) * 30 * dt)\n"
    "            elif kind == 'gshield':\n")
rep("        self.draw_dc_fx()\n", "        self.draw_dc_fx()\n        self._bs_draw_ghosts()\n")
rep("    def _bs_zone_tick(self, dt):\n",
    "    def _bs_draw_ghosts(self):\n"
    "        s = self.screen\n        t = self.time\n"
    "        items = [(b.pos, 1.0) for b in self.bullets if getattr(b, 'ds_ghost', None) is not None and b.alive]\n"
    "        items += [(z[1], 0.6) for z in getattr(self, 'bs_zones', []) if z[0] == 'ghost']\n"
    "        for p, k in items:\n"
    "            r = int(16 * k)\n            x, y = int(p.x), int(p.y + math.sin(t * 8) * 3)\n"
    "            g = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)\n            c = r * 2\n"
    "            pygame.draw.circle(g, (150, 70, 220, 70), (c, c), int(r * 1.6))\n"
    "            pygame.draw.circle(g, (185, 120, 245, 235), (c, c - r // 3), r)\n"
    "            pts = [(c - r, c - r // 3)]\n"
    "            for i in range(7):\n                pts.append((c - r + i * r * 2 / 6.0, c + r + (4 if (i + int(t * 10)) % 2 else -2) * k))\n"
    "            pts.append((c + r, c - r // 3))\n"
    "            pygame.draw.polygon(g, (185, 120, 245, 235), pts)\n"
    "            pygame.draw.circle(g, (255, 255, 255), (c - r // 3, c - r // 3), max(2, r // 4))\n"
    "            pygame.draw.circle(g, (255, 255, 255), (c + r // 3, c - r // 3), max(2, r // 4))\n"
    "            pygame.draw.circle(g, (40, 10, 60), (c - r // 3, c - r // 3 + 1), max(1, r // 8))\n"
    "            pygame.draw.circle(g, (40, 10, 60), (c + r // 3, c - r // 3 + 1), max(1, r // 8))\n"
    "            s.blit(g, (x - c, y - c))\n"
    "\n"
    "    def _bs_zone_tick(self, dt):\n")

# 28) 네뷸라 거리 감쇠 · 킬캠 · 신규 아방가르드 / 인도미누스 렉스
rep("                _oa2 = getattr(self.owner, 'archetype', None)\n",
    "                _oa2 = getattr(self.owner, 'archetype', None)\n"
    "                if _oa2 == 'nebula':\n"
    "                    if not hasattr(self, '_nb_base'):\n                        self._nb_base = self.damage\n"
    "                    self.damage = self._nb_base * max(0.45, 1.0 - (self.pos - self.origin).length() / 1300.0)\n")
# 킬캠: 마지막 3초를 가볍게 기록 (시뮬레이션에 영향 없음) → 내가 죽으면 화면 위쪽 작은 창에 슬로모션 재생
rep("    def _bs_zone_tick(self, dt):\n",
    "    def _bs_kc_record(self):\n"
    "        buf = getattr(self, '_kc_buf', None)\n"
    "        if buf is None:\n            buf = self._kc_buf = []\n"
    "        buf.append((self.time, [(p.pos.x, p.pos.y, p.team, p.radius, p.alive, id(p)) for p in self.players], [(b.pos.x, b.pos.y, getattr(b.owner, 'team', 0)) for b in self.bullets[:160]]))\n"
    "        if len(buf) > 200:\n            del buf[:len(buf) - 200]\n"
    "        me = self._find_me() if hasattr(self, '_find_me') else None\n"
    "        if me is None:\n"
    "            for p in self.players:\n                if getattr(p, 'control', None) == 'wasd':\n                    me = p\n"
    "        prev = getattr(self, '_kc_me', None)\n"
    "        if prev is not None and not prev.alive and getattr(self, '_kc_prev_alive', False) and not getattr(self, 'is_training', False):\n"
    "            killer = getattr(prev, '_bs_last_attacker', None)\n"
    "            self._kc = {'frames': list(buf), 't0': None, 'me': id(prev), 'killer': id(killer) if killer is not None else None,\n"
    "                        'kname': BRAWLER_KO_NAME.get(getattr(killer, 'archetype', ''), '')}\n"
    "        if prev is not None:\n            self._kc_prev_alive = prev.alive\n"
    "        if me is not None and me.alive and me is not prev:\n            self._kc_me = me\n            self._kc_prev_alive = True\n"
    "\n"
    "    def _bs_killcam_draw(self):\n"
    "        kc = getattr(self, '_kc', None)\n"
    "        if not kc or not kc['frames']:\n            return\n"
    "        import time as _t\n"
    "        if kc['t0'] is None:\n            kc['t0'] = _t.time()\n"
    "        el = _t.time() - kc['t0']\n"
    "        fr = kc['frames']\n"
    "        span = fr[-1][0] - fr[0][0]\n"
    "        dur = max(1.0, span * 2.0)\n"
    "        if el > dur + 0.8:\n            self._kc = None\n            return\n"
    "        tt = fr[0][0] + min(span, el * 0.5)\n"
    "        f = fr[-1]\n"
    "        for x in fr:\n"
    "            if x[0] >= tt:\n                f = x\n                break\n"
    "        W2, H2 = 560, 330\n"
    "        box = pygame.Rect(WIDTH // 2 - W2 // 2, 90, W2, H2)\n"
    "        a = min(1.0, el * 4.0, (dur + 0.8 - el) * 4.0)\n"
    "        s = pygame.Surface((W2, H2), pygame.SRCALPHA)\n"
    "        pygame.draw.rect(s, (20, 21, 27, int(235 * a)), s.get_rect(), border_radius=24)\n"
    "        kp = None\n"
    "        for (x, y, tm, r, al, pid) in f[1]:\n"
    "            if pid == kc['killer']:\n                kp = (x, y)\n"
    "        cx, cy = kp if kp else (WIDTH / 2, HEIGHT / 2)\n"
    "        sc = 0.3\n"
    "        def tr(x, y):\n            return int(W2 / 2 + (x - cx) * sc), int(H2 / 2 + 12 + (y - cy) * sc)\n"
    "        for (x, y, tm) in f[2]:\n"
    "            pygame.draw.circle(s, (255, 230, 150) if tm == 1 else (150, 210, 255), tr(x, y), 3)\n"
    "        for (x, y, tm, r, al, pid) in f[1]:\n"
    "            if not al:\n                continue\n"
    "            col = (49, 130, 246) if tm == 0 else ((240, 82, 82) if tm == 1 else (0, 196, 113))\n"
    "            pygame.draw.circle(s, col, tr(x, y), max(4, int(r * sc)))\n"
    "            if pid == kc['me']:\n                pygame.draw.circle(s, (255, 255, 255), tr(x, y), max(6, int(r * sc)) + 3, 2)\n"
    "            if pid == kc['killer']:\n                pygame.draw.circle(s, (255, 200, 60), tr(x, y), max(6, int(r * sc)) + 4, 3)\n"
    "        f1 = _ui_font_big(26)\n"
    "        s.blit(f1.render('킬캠 · ' + (kc['kname'] or '상대'), True, (255, 255, 255)), (22, 14))\n"
    "        s.blit(pygame.font.SysFont('malgungothic', 20).render('슬로모션 x0.5', True, (139, 149, 161)), (W2 - 150, 18))\n"
    "        s.set_alpha(int(255 * a))\n"
    "        self.screen.blit(s, box.topleft)\n"
    "\n"
    "    def _bs_zone_tick(self, dt):\n")
rep("            self._bs_zone_tick(dt)\n            for b in list(self.bullets):\n                _gt",
    "            self._bs_zone_tick(dt)\n            try:\n                self._bs_kc_record()\n            except Exception:\n                pass\n            for b in list(self.bullets):\n                _gt")
rep("        self.draw_dc_top()\n        if _camT is not None:\n            self._cam_apply(_camT)\n            try:\n                self._touch_sync()\n",
    "        self.draw_dc_top()\n        if _camT is not None:\n            self._cam_apply(_camT)\n            try:\n                self._touch_sync()\n")
rep("        try:\n            self.draw_subtitles()\n        except Exception:\n            pass\n", "        try:\n            self._bs_killcam_draw()\n        except Exception:\n            pass\n        try:\n            self.draw_subtitles()\n        except Exception:\n            pass\n")
rep("            self._bs_hit_t = self.world.time\n", "            self._bs_hit_t = self.world.time\n            self._bs_last_attacker = attacker\n"
    "            if self.archetype == 'indominus' and self.world.time < getattr(self, 'in_armor_until', 0.0):\n                dmg *= 0.6\n"
    "            if getattr(attacker, 'archetype', None) == 'indominus' and self.hp < self.max_hp * 0.5:\n"
    "                attacker.hp = min(attacker.max_hp, attacker.hp + dmg * 0.25)\n"
    "                attacker.speed_boost_until = max(getattr(attacker, 'speed_boost_until', 0.0), self.world.time + 0.6)\n")

# ---- 신규 브롤러 등록 ----
rep('    "death_creator",\n    "hitman",\n]\nBRAWLER_SKILL_NAMES', '    "death_creator",\n    "hitman",\n    "avantgarde",\n    "indominus",\n]\nBRAWLER_SKILL_NAMES')
rep('    "hitman": {"Q": "헤드샷", "E": "잠입", "DASH": "회피 구르기"},',
    '    "hitman": {"Q": "헤드샷", "E": "잠입", "DASH": "회피 구르기"},\n    "avantgarde": {"Q": "캔버스", "E": "추상화", "DASH": "붓놀림"},\n    "indominus": {"Q": "포효", "E": "돌진 물기", "DASH": "도약"},')
rep('    "hitman": "히트맨 (Hitman)",', '    "hitman": "히트맨 (Hitman)",\n    "avantgarde": "아방가르드",\n    "indominus": "인도미누스 렉스",')
rep('    "hitman": "assassin",\n', '    "hitman": "assassin",\n    "avantgarde": "controller",\n    "indominus": "fighter",\n')
rep('    "hitman": "marksman",\n', '    "hitman": "marksman",\n    "avantgarde": "zone",\n    "indominus": "tank",\n')
rep('    "hitman": (1050, 160, 0.75, 700, 200),', '    "hitman": (1050, 160, 0.75, 700, 200),\n    "avantgarde": (1150, 140, 0.6, 560, 190),\n    "indominus": (2600, 230, 0.7, 210, 185),')
rep('        elif self.archetype == "hitman":\n            self.max_hp = 1050\n',
    '        elif self.archetype == "avantgarde":\n            self.max_hp = 1400\n            self.speed = 195\n            self.damage = 175\n            self.fire_rate = 0.6\n            self.range = 560\n            self.bullet_speed = 620\n'
    '        elif self.archetype == "indominus":\n            self.max_hp = 3300\n            self.speed = 195\n            self.damage = 270\n            self.fire_rate = 0.7\n            self.range = 210\n            self.bullet_speed = 900\n            self.radius = 27\n'
    '        elif self.archetype == "hitman":\n            self.max_hp = 1050\n')
rep('        if self.archetype == "hitman":\n            self.skill_q = Skill(7.5)',
    '        if self.archetype == "avantgarde":\n            self.skill_q = Skill(8.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(12.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "indominus":\n            self.skill_q = Skill(10.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(7.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "hitman":\n            self.skill_q = Skill(7.5)')
# ---- 스킬 ----
rep("        if a == 'hitman':\n            if not self.can_use(t):\n",
    "        if a in ('avantgarde', 'indominus'):\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else vec2(1, 0)\n"
    "            if a == 'avantgarde' and mode == 'q':\n"
    "                _ps = [z for z in w.bs_zones if z[0] == 'paint' and z[5] is user]\n"
    "                if not _ps:\n                    w.bs_zones.append(['paint', user.pos.copy(), 90.0, 0.0, w.time + 4.0, user, (255, 80, 120)])\n                    _ps = [w.bs_zones[-1]]\n"
    "                _hit = {}\n"
    "                for z in _ps:\n"
    "                    for k, cl in enumerate(((255, 80, 120), (80, 200, 255), (255, 220, 60))):\n                        w.skill_fx.append([z[1].copy(), 0.0, 60.0 + 30 * k, cl, 0.35])\n"
    "                    for e in w.players:\n"
    "                        if e.alive and e.team != user.team and (e.pos - z[1]).length() < 105 + e.radius:\n                            _hit[id(e)] = (e, _hit.get(id(e), (e, 0))[1] + 1)\n"
    "                    z[4] = 0.0\n"
    "                for e, n in _hit.values():\n"
    "                    e.take_damage(user.damage * (1.3 + 0.6 * (n - 1)), user)\n"
    "                    w.damage_texts.append([e.pos.copy() + vec2(0, -30), '추상 폭발 x%d' % n, (255, 150, 220), 0.9])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '전시회 개막!', (255, 200, 230), 0.9])\n"
    "            elif a == 'avantgarde':\n"
    "                user.av_dash_until = w.time + 0.28\n                user.av_dash_t = 0.0\n"
    "                user.knockback_dir = d\n                user.knockback_speed = 1250.0\n                user.knockback_until = w.time + 0.28\n"
    "                user.invulnerable_until = max(getattr(user, 'invulnerable_until', 0.0), w.time + 0.3)\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -34), '붓질!', (120, 220, 255), 0.7])\n"
    "            elif mode == 'q':\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != user.team and (e.pos - user.pos).length() < 320 + e.radius:\n"
    "                        e.slow_until = max(getattr(e, 'slow_until', 0.0), w.time + 2.5)\n"
    "                        e.skill_silence_until = max(getattr(e, 'skill_silence_until', 0.0), w.time + 1.5)\n"
    "                        _k = e.pos - user.pos\n"
    "                        if _k.length_squared() > 0:\n                            e.knockback_dir = _k.normalize()\n                            e.knockback_speed = 950.0\n                            e.knockback_until = w.time + 0.45\n"
    "                        e.take_damage(user.damage * 0.6, user)\n"
    "                for k in range(3):\n                    w.skill_fx.append([user.pos.copy(), 0.0, 120.0 + k * 100, (230, 230, 220), 0.4 + k * 0.1])\n"
    "                user.in_armor_until = w.time + 3.5\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '크아아앙!! (장갑 3.5초)', (255, 240, 220), 1.0])\n"
    "                if hasattr(w, 'shake'):\n                    w.shake.append(('indom', 8, 0.25))\n"
    "            else:\n"
    "                user.in_charge_until = w.time + 0.38\n                user.in_charge_hit = set()\n"
    "                user.knockback_dir = d\n                user.knockback_speed = 1350.0\n                user.knockback_until = w.time + 0.38\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '돌진!', (255, 120, 120), 0.7])\n"
    "            return\n"
    "        if a == 'hitman':\n            if not self.can_use(t):\n")
# ---- 패시브 / 평타 ----
rep("        if self.archetype == 'hitman':\n            self._hm_tick(dt)\n",
    "        if self.archetype == 'hitman':\n            self._hm_tick(dt)\n"
    "        elif self.archetype == 'indominus':\n"
    "            _now = w.time\n"
    "            if _now < getattr(self, 'in_charge_until', 0.0):\n"
    "                w.skill_fx.append([self.pos.copy(), 0.0, 30.0, (255, 140, 140), 0.15])\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != self.team and id(e) not in self.in_charge_hit and (e.pos - self.pos).length() < self.radius + e.radius + 12:\n"
    "                        self.in_charge_hit.add(id(e))\n"
    "                        e.take_damage(self.damage * 2.2, self)\n"
    "                        e.frozen_until = max(getattr(e, 'frozen_until', 0.0), _now + 0.6)\n"
    "                        e.reaper_bleed_dmg = self.damage * 0.12\n                        e.reaper_bleed_until = _now + 3.0\n                        e.reaper_bleed_owner = self\n"
    "                        w.skill_fx.append([e.pos.copy(), 0.0, 80.0, (220, 40, 40), 0.35])\n"
    "                        w.damage_texts.append([e.pos.copy() + vec2(0, -30), '물어뜯기!', (255, 80, 80), 0.9])\n"
    "            if _now - getattr(self, '_bs_hit_t', 0.0) > 3.0 and _now - getattr(self, '_in_atk_t', 0.0) > 3.0:\n"
    "                if not getattr(self, '_in_camo', False):\n                    self._in_camo = True\n                    w.damage_texts.append([self.pos.copy() + vec2(0, -40), '위장', (160, 200, 160), 0.7])\n"
    "                self.bs_stealth_until = _now + 0.1\n"
    "            else:\n                self._in_camo = False\n"
    "            if self.hp < self.max_hp * 0.3 and not getattr(self, '_in_rage', False):\n"
    "                self._in_rage = True\n                self.speed = int(self.speed * 1.3)\n                self.damage *= 1.25\n"
    "                w.damage_texts.append([self.pos.copy() + vec2(0, -44), '광폭화!', (255, 60, 60), 1.0])\n"
    "        elif self.archetype == 'avantgarde' and w.time < getattr(self, 'av_dash_until', 0.0):\n"
    "            if w.time >= getattr(self, 'av_dash_t', 0.0):\n"
    "                self.av_dash_t = w.time + 0.05\n"
    "                w.bs_zones.append(['paint', self.pos.copy(), 60.0, 0.0, w.time + 4.0, self, ((255, 80, 120), (80, 200, 255), (255, 220, 60))[int(w.time * 20) % 3]])\n"
    "        elif self.archetype == 'avantgarde' and False:\n"
    "            for k in range(3):\n"
    "                _an = w.time * 3.5 + k * 2.094\n"
    "                _op = self.pos + vec2(math.cos(_an), math.sin(_an)) * 80\n"
    "                _cl = ((255, 80, 120), (80, 200, 255), (255, 220, 60))[k]\n"
    "                w.skill_fx.append([_op, 0.0, 14.0, _cl, 0.06])\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != self.team and (e.pos - _op).length() < e.radius + 16 and w.time >= getattr(e, '_av_hit_t', 0.0):\n"
    "                        e._av_hit_t = w.time + 0.4\n                        e.take_damage(self.damage * 0.5, self)\n"
    "                        if k == 1:\n                            e.slow_until = max(getattr(e, 'slow_until', 0.0), w.time + 0.8)\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'despair' and getattr(self, 'ds_ready', False):\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'indominus':\n"
    "            self._in_atk_t = self.world.time\n"
    "            _amb = getattr(self, '_in_camo', False)\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.radius = 24\n                _b.color_override = (240, 240, 230)\n                _b.max_dist = self.range\n                _b.in_stun = _amb\n"
    "            if _amb:\n                self.world.damage_texts.append([self.pos.copy() + vec2(0, -40), '매복!', (200, 255, 200), 0.8])\n                self._in_camo = False\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'avantgarde':\n"
    "            self.av_n = getattr(self, 'av_n', 0) + 1\n"
    "            _cl = ((255, 80, 120), (80, 200, 255), (255, 220, 60), (160, 255, 120))[self.av_n % 4]\n"
    "            for _b in self.world.bullets[_nb0:]:\n"
    "                _b.color_override = _cl\n                _b.av_paint = True\n"
    "            if self.av_n % 4 == 0:\n"
    "                _d0 = aim_dir.normalize()\n"
    "                for _sg, _cl2 in ((-0.25, (255, 80, 120)), (0.25, (80, 200, 255))):\n"
    "                    _ca, _sa = math.cos(_sg), math.sin(_sg)\n                    _nd = vec2(_d0.x * _ca - _d0.y * _sa, _d0.x * _sa + _d0.y * _ca)\n"
    "                    _nb = Bullet(self, self.pos + _nd * 24, _nd * self.bullet_speed, self.damage * 0.9, radius=10, max_dist=self.range)\n"
    "                    _nb.color_override = _cl2\n                    _nb.av_paint = True\n                    self.world.bullets.append(_nb)\n"
    "                self.world.damage_texts.append([self.pos.copy() + vec2(0, -34), '걸작!', (255, 200, 120), 0.7])\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'despair' and getattr(self, 'ds_ready', False):\n")
rep("                if _oa2 == 'nebula':\n",
    "                if getattr(self, 'in_stun', False) and p.team != self.owner.team:\n"
    "                    p.frozen_until = max(getattr(p, 'frozen_until', 0.0), self.owner.world.time + 0.9)\n"
    "                if getattr(self, 'av_paint', False) and getattr(self.owner, 'world', None) is not None:\n"
    "                    self.owner.world.bs_zones.append(['paint', self.pos.copy(), 55.0, 0.0, self.owner.world.time + 4.0, self.owner, self.color_override])\n"
    "                if _oa2 == 'nebula':\n")
rep("            elif kind == 'ghost':\n",
    "            elif kind == 'paint':\n"
    "                if int(now * 20) % 3 == 0:\n                    self.skill_fx.append([pos.copy(), 0.0, r * 0.8, z[6] if len(z) > 6 and z[6] else (255, 120, 200), 0.12])\n"
    "                for e in self.players:\n"
    "                    if not e.alive or (e.pos - pos).length() >= r + e.radius:\n                        continue\n"
    "                    if e.team != ow.team:\n                        e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 0.3)\n                        e.take_damage(ow.damage * 0.3 * dt, ow)\n"
    "                    elif e is ow:\n                        e.speed_boost_until = max(getattr(e, 'speed_boost_until', 0.0), now + 0.2)\n                        e.hp = min(e.max_hp, e.hp + e.max_hp * 0.03 * dt)\n"
    "            elif kind == 'canvas':\n"
    "                _left = z[4] - now\n"
    "                self.skill_fx.append([pos.copy(), 0.0, r * (1.0 - _left / 1.2 * 0.5), (255, 120, 200), 0.06])\n"
    "                if _left <= dt * 1.5:\n"
    "                    for e in self.players:\n"
    "                        if e.alive and e.team != ow.team and (e.pos - pos).length() < r + e.radius:\n                            e.take_damage(v, ow)\n"
    "                    for k, cl in enumerate(((255, 80, 120), (80, 200, 255), (255, 220, 60))):\n                        self.skill_fx.append([pos.copy(), 0.0, r * (0.6 + 0.3 * k), cl, 0.4])\n"
    "                    self.damage_texts.append([pos.copy(), '작품 완성!', (255, 200, 230), 0.9])\n"
    "                    z[4] = 0.0\n"
    "            elif kind == 'ghost':\n")
# ---- 외형 ----
rep('        if self.alive and self.archetype == "hitman":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n',
    '        if self.alive and self.archetype == "indominus":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            a = getattr(self, "_aim_d", None) or (self.vel.normalize() if self.vel.length_squared() > 1 else vec2(1, 0))\n'
    '            px, py = -a.y, a.x\n'
    '            pygame.draw.circle(surf, (220, 222, 215), (x, y), r)\n'
    '            for k in range(-2, 3):\n'
    '                bx, by = x - a.x * (k * 7), y - a.y * (k * 7)\n'
    '                pygame.draw.polygon(surf, (150, 150, 145), [(bx + px * r * 0.2, by + py * r * 0.2), (bx - px * r * 0.2, by - py * r * 0.2), (bx - a.x * 4 + px * 0, by - a.y * 4)])\n'
    '            hx, hy = x + a.x * r * 0.9, y + a.y * r * 0.9\n'
    '            pygame.draw.circle(surf, (200, 202, 195), (int(hx), int(hy)), int(r * 0.62))\n'
    '            pygame.draw.circle(surf, (230, 30, 30), (int(hx + px * 6 + a.x * 6), int(hy + py * 6 + a.y * 6)), 3)\n'
    '            pygame.draw.circle(surf, (230, 30, 30), (int(hx - px * 6 + a.x * 6), int(hy - py * 6 + a.y * 6)), 3)\n'
    '            for k in (-1, 0, 1):\n'
    '                tx, ty = hx + a.x * r * 0.55 + px * k * 5, hy + a.y * r * 0.55 + py * k * 5\n'
    '                pygame.draw.line(surf, (255, 255, 255), (tx, ty), (tx + a.x * 5, ty + a.y * 5), 2)\n'
    '            pygame.draw.circle(surf, (60, 60, 60), (x, y), r, 2)\n'
    '            if getattr(self, "_in_rage", False):\n                pygame.draw.circle(surf, (255, 60, 60), (x, y), r + 5, 2)\n'
    '        if self.alive and self.archetype == "avantgarde":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            for k, cl in enumerate(((255, 80, 120), (80, 200, 255), (255, 220, 60), (160, 255, 120))):\n'
    '                pygame.draw.arc(surf, cl, (x - r, y - r, 2 * r, 2 * r), k * 1.5708, (k + 1) * 1.5708, r)\n'
    '            pygame.draw.circle(surf, (30, 30, 30), (x, y), r, 2)\n'
    '            pygame.draw.ellipse(surf, (40, 40, 48), (x - r, y - r - 8, 2 * r, 14))\n'
    '            pygame.draw.circle(surf, (40, 40, 48), (x + r // 3, y - r - 8), 4)\n'
    '        if self.alive and self.archetype == "hitman":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n')
rep("        if _ok and self.next_fire != _nf and self.archetype == 'indominus':\n            self._in_atk_t = self.world.time\n",
    "        if _ok and self.next_fire != _nf and self.archetype in ('indominus', 'avantgarde'):\n            self._aim_d = aim_dir.normalize()\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'indominus':\n            self._in_atk_t = self.world.time\n")

# ================= 29. 세이버 (검사 · 3연참 / 받아치기 / 일섬) =================
rep('    "avantgarde",\n    "indominus",\n]\nBRAWLER_SKILL_NAMES', '    "avantgarde",\n    "indominus",\n    "saber",\n]\nBRAWLER_SKILL_NAMES')
rep('    "indominus": {"Q": "포효", "E": "돌진 물기", "DASH": "도약"},', '    "indominus": {"Q": "포효", "E": "돌진 물기", "DASH": "도약"},\n    "saber": {"Q": "받아치기", "E": "일섬", "DASH": "발검"},')
rep('    "indominus": "인도미누스 렉스",', '    "indominus": "인도미누스 렉스",\n    "saber": "세이버",')
rep('    "indominus": "fighter",\n', '    "indominus": "fighter",\n    "saber": "fighter",\n')
rep('    "indominus": "tank",\n', '    "indominus": "tank",\n    "saber": "assassin",\n')
rep('    "indominus": (2600, 230, 0.7, 210, 185),', '    "indominus": (2600, 230, 0.7, 210, 185),\n    "saber": (2200, 230, 0.36, 200, 205),')
rep('        elif self.archetype == "indominus":\n            self.max_hp = 3300\n',
    '        elif self.archetype == "saber":\n            self.max_hp = 2200\n            self.speed = 205\n            self.damage = 230\n            self.fire_rate = 0.36\n            self.range = 200\n            self.bullet_speed = 900\n'
    '        elif self.archetype == "indominus":\n            self.max_hp = 3300\n')
rep('        if self.archetype == "indominus":\n            self.skill_q = Skill(10.0)',
    '        if self.archetype == "saber":\n            self.skill_q = Skill(7.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(6.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "indominus":\n            self.skill_q = Skill(10.0)')
# 스킬
rep("        if a in ('avantgarde', 'indominus'):\n",
    "        if a == 'saber':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "            if mode == 'q':\n"
    "                user.sb_parry_until = w.time + 0.5\n"
    "                for k in range(2):\n                    w.skill_fx.append([user.pos.copy(), 0.0, 70.0 + k * 30, (150, 220, 255), 0.5])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '받아치기!', (170, 230, 255), 0.7])\n"
    "            else:\n"
    "                user.sb_dash_until = w.time + 0.2\n                user.sb_dash_hit = set()\n                user._aim_d = d\n"
    "                user.knockback_dir = d\n                user.knockback_speed = 1650.0\n                user.knockback_until = w.time + 0.2\n"
    "                user.invulnerable_until = max(getattr(user, 'invulnerable_until', 0.0), w.time + 0.22)\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -34), '일섬!', (210, 240, 255), 0.6])\n"
    "            return\n"
    "        if a in ('avantgarde', 'indominus'):\n")
# 메서드
rep("    def fire_unused(self):\n        pass\n\n", r'''    def _sb_tick(self, dt):
        w = self.world
        now = w.time
        if now < getattr(self, 'sb_dash_until', 0.0):
            w.skill_fx.append([self.pos.copy(), 0.0, 26.0, (150, 220, 255), 0.18])
            for e in w.players:
                if e.alive and e.team != self.team and id(e) not in self.sb_dash_hit and (e.pos - self.pos).length() < self.radius + e.radius + 18:
                    self.sb_dash_hit.add(id(e))
                    e.take_damage(self.damage * 1.4, self)
                    e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 1.2)
                    w.skill_fx.append([e.pos.copy(), 0.0, 70.0, (200, 240, 255), 0.3])
                    w.damage_texts.append([e.pos.copy() + vec2(0, -30), '베었다!', (170, 230, 255), 0.8])
                    self.next_fire = 0.0
                    self.sb_n = 2
                    self.sb_t = now
                    w.damage_texts.append([self.pos.copy() + vec2(0, -46), '마무리 준비', (255, 240, 160), 0.7])

    def _sb_slash(self, t, aim_dir):
        w = self.world
        d = aim_dir.normalize()
        now = w.time
        if now - getattr(self, 'sb_t', -9.0) > 1.3:
            self.sb_n = 0
        n = getattr(self, 'sb_n', 0) % 3
        self.sb_t = now
        self._aim_d = d
        self._sb_fx = (now, d, n)
        if n == 2:
            reach, cosv, mul, lunge = 250.0, 0.8, 1.7, 900.0
            self.next_fire = t + 0.55
        else:
            reach, cosv, mul, lunge = 175.0, 0.45, 1.0, 560.0
            self.next_fire = t + 0.36
        self.knockback_dir = d
        self.knockback_speed = lunge
        self.knockback_until = now + 0.12
        reach += lunge * 0.06
        hit = 0
        for e in w.players:
            if not e.alive or e.team == self.team:
                continue
            rel = e.pos - self.pos
            L = rel.length()
            if L < reach + e.radius and (L < e.radius + 40 or rel.normalize().dot(d) > cosv):
                e.take_damage(self.damage * mul, self)
                hit += 1
                w.skill_fx.append([e.pos.copy(), 0.0, 46.0 + n * 16, (200, 235, 255), 0.25])
                if n == 2:
                    e.knockback_dir = d
                    e.knockback_speed = 700.0
                    e.knockback_until = now + 0.18
        if n == 2:
            _b = Bullet(self, self.pos + d * 40, d * 1000, self.damage * 0.6, radius=20, life=0.5, pierce=True, max_dist=430)
            _b.color_override = (120, 220, 255)
            w.bullets.append(_b)
            w.damage_texts.append([self.pos.copy() + vec2(0, -40), '참!', (200, 240, 255), 0.7])
            if hasattr(w, 'shake'):
                w.shake.append(('saber', 7, 0.18))
        self.sb_n = (n + 1) % 3

    def _sb_counter(self, atk):
        w = self.world
        now = w.time
        rel = atk.pos - self.pos
        L = rel.length()
        dn = rel.normalize() if L > 0 else vec2(1, 0)
        self._aim_d = dn
        self._sb_fx = (now, dn, 2)
        if L > self.radius + atk.radius + 30:
            self.knockback_dir = dn
            self.knockback_speed = min(3600.0, (L - self.radius - atk.radius) / 0.12)
            self.knockback_until = now + 0.12
        atk.take_damage(self.damage * 2.0, self)
        atk.frozen_until = max(getattr(atk, 'frozen_until', 0.0), now + 0.55)
        self.invulnerable_until = max(getattr(self, 'invulnerable_until', 0.0), now + 0.35)
        self.next_fire = 0.0
        self.sb_n = 2
        self.sb_t = now
        if self.skill_q.ready_at > now + 2.0:
            self.skill_q.ready_at = now + 2.0
        for k in range(3):
            w.skill_fx.append([atk.pos.copy(), 0.0, 50.0 + k * 35, (170, 230, 255), 0.3 + k * 0.08])
        w.damage_texts.append([self.pos.copy() + vec2(0, -46), '패링 성공!', (255, 250, 170), 1.0])
        if hasattr(w, 'shake'):
            w.shake.append(('saber', 10, 0.25))

    def fire_unused(self):
        pass

''')
rep("        elif self.archetype == 'indominus':\n            _now = w.time\n",
    "        elif self.archetype == 'saber':\n            self._sb_tick(dt)\n        elif self.archetype == 'indominus':\n            _now = w.time\n")
rep("        if _ok and self.next_fire != _nf and getattr(self, 'yoon_role', None):\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'saber':\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.alive = False\n"
    "            self._sb_slash(t, aim_dir)\n"
    "        if _ok and self.next_fire != _nf and getattr(self, 'yoon_role', None):\n")
rep("            self._bs_last_attacker = attacker\n",
    "            self._bs_last_attacker = attacker\n"
    "            if self.archetype == 'saber' and self.world.time < getattr(self, 'sb_parry_until', 0.0):\n"
    "                if dmg >= 30:\n                    self.sb_parry_until = 0.0\n                    try:\n                        self._sb_counter(attacker)\n                    except Exception:\n                        pass\n"
    "                return 0.0\n")
rep('        if self.alive and self.archetype == "avantgarde":\n',
    '        if self.alive and self.archetype == "saber":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            a = getattr(self, "_aim_d", None) or (self.vel.normalize() if self.vel.length_squared() > 1 else vec2(1, 0))\n'
    '            pygame.draw.line(surf, (220, 60, 70), (x - a.x * r * 0.5, y - a.y * r * 0.5), (x - a.x * r * 1.8, y - a.y * r * 1.8 + 5 * math.sin(_now * 9)), 6)\n'
    '            pygame.draw.circle(surf, (60, 100, 190), (x, y), r)\n'
    '            pygame.draw.circle(surf, (235, 240, 255), (x, y), int(r * 0.55))\n'
    '            pygame.draw.line(surf, (235, 245, 255), (x + a.x * r * 0.5, y + a.y * r * 0.5), (x + a.x * (r + 40), y + a.y * (r + 40)), 4)\n'
    '            pygame.draw.line(surf, (255, 210, 90), (x + a.x * (r + 4) - a.y * 9, y + a.y * (r + 4) + a.x * 9), (x + a.x * (r + 4) + a.y * 9, y + a.y * (r + 4) - a.x * 9), 4)\n'
    '            pygame.draw.circle(surf, (20, 30, 60), (x, y), r, 2)\n'
    '            _fx = getattr(self, "_sb_fx", None)\n'
    '            if _fx and _now - _fx[0] < 0.18:\n'
    '                _p = min(1.0, (_now - _fx[0]) / 0.12)\n'
    '                _b0 = math.atan2(_fx[1].y, _fx[1].x)\n'
    '                if _fx[2] == 2:\n'
    '                    pygame.draw.line(surf, (200, 240, 255), (x, y), (x + _fx[1].x * (r + 230) * _p, y + _fx[1].y * (r + 230) * _p), 7)\n'
    '                else:\n'
    '                    _a0, _a1 = (_b0 - 1.1, _b0 + 1.1) if _fx[2] == 0 else (_b0 + 1.1, _b0 - 1.1)\n'
    '                    _pts = [(x + math.cos(_a0 + (_a1 - _a0) * _p * i / 10) * (r + 75), y + math.sin(_a0 + (_a1 - _a0) * _p * i / 10) * (r + 75)) for i in range(11)]\n'
    '                    pygame.draw.lines(surf, (200, 240, 255), False, _pts, 7)\n'
    '            if _now < getattr(self, "sb_parry_until", 0.0):\n'
    '                pygame.draw.circle(surf, (150, 220, 255), (x, y), r + 12 + int(3 * math.sin(_now * 40)), 3)\n'
    '                pygame.draw.circle(surf, (255, 255, 255), (x, y), r + 20, 1)\n'
    '        if self.alive and self.archetype == "avantgarde":\n')

# ================= 30. 클로드 (맥락을 쌓는 AI 사수) =================
rep('    "indominus",\n    "saber",\n]\nBRAWLER_SKILL_NAMES', '    "indominus",\n    "saber",\n    "claude",\n]\nBRAWLER_SKILL_NAMES')
rep('    "saber": {"Q": "받아치기", "E": "일섬", "DASH": "발검"},', '    "saber": {"Q": "받아치기", "E": "일섬", "DASH": "발검"},\n    "claude": {"Q": "신중하게", "E": "검색", "DASH": "순간 이동"},')
rep('    "saber": "세이버",', '    "saber": "세이버",\n    "claude": "클로드",')
rep('    "saber": "fighter",\n', '    "saber": "fighter",\n    "claude": "marksman",\n')
rep('    "saber": "assassin",\n', '    "saber": "assassin",\n    "claude": "marksman",\n')
rep('    "saber": (2200, 230, 0.36, 200, 205),', '    "saber": (2200, 230, 0.36, 200, 205),\n    "claude": (1500, 150, 0.45, 600, 200),')
rep('        elif self.archetype == "saber":\n            self.max_hp = 2200\n',
    '        elif self.archetype == "claude":\n            self.max_hp = 1500\n            self.speed = 200\n            self.damage = 150\n            self.fire_rate = 0.45\n            self.range = 600\n            self.bullet_speed = 800\n'
    '        elif self.archetype == "saber":\n            self.max_hp = 2200\n')
rep('        if self.archetype == "saber":\n            self.skill_q = Skill(7.0)',
    '        if self.archetype == "claude":\n            self.skill_q = Skill(9.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(6.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "saber":\n            self.skill_q = Skill(7.0)')
rep("        if a == 'saber':\n            if not self.can_use(t):\n",
    "        if a == 'claude':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else vec2(1, 0)\n"
    "            if mode == 'q':\n"
    "                user.cl_guard_until = w.time + 2.0\n"
    "                user.hp = min(user.max_hp, user.hp + user.max_hp * 0.15)\n"
    "                for k in range(2):\n                    w.skill_fx.append([user.pos.copy(), 0.0, 60.0 + k * 30, (217, 119, 87), 0.5])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '신중하게 생각해볼게요', (255, 200, 170), 0.9])\n"
    "            else:\n"
    "                _end = user.pos + d * 720\n"
    "                for e in w.players:\n"
    "                    if not e.alive or e.team == user.team:\n                        continue\n"
    "                    _rel = e.pos - user.pos\n                    _along = _rel.dot(d)\n"
    "                    if 0 < _along < 720 and abs(_rel.x * d.y - _rel.y * d.x) < 55 + e.radius:\n"
    "                        e.take_damage(user.damage * 1.5, user)\n"
    "                        e.slow_until = max(getattr(e, 'slow_until', 0.0), w.time + 1.5)\n"
    "                        e.cl_mark_until = w.time + 4.0\n"
    "                        w.damage_texts.append([e.pos.copy() + vec2(0, -30), '출처 확인 (+15%)', (255, 210, 180), 0.9])\n"
    "                for k in range(9):\n                    w.skill_fx.append([user.pos + d * (40 + k * 80), 0.0, 26.0, (217, 119, 87), 0.3])\n"
    "                user.dash_cd_fix = 0\n"
    "            return\n"
    "        if a == 'saber':\n            if not self.can_use(t):\n")
rep("        elif self.archetype == 'saber':\n            self._sb_tick(dt)\n",
    "        elif self.archetype == 'claude':\n"
    "            if w.time - getattr(self, 'cl_t', 0.0) > 4.0:\n                self.cl_ctx = 0\n"
    "        elif self.archetype == 'saber':\n            self._sb_tick(dt)\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'saber':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'claude':\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.color_override = (217, 119, 87)\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'saber':\n")
rep("            if self.archetype == 'saber' and self.world.time < getattr(self, 'sb_parry_until', 0.0):\n",
    "            if self.archetype == 'claude' and self.world.time < getattr(self, 'cl_guard_until', 0.0):\n                dmg *= 0.4\n"
    "            if getattr(self, 'cl_mark_until', 0.0) > self.world.time:\n                dmg *= 1.15\n"
    "            if getattr(attacker, 'archetype', None) == 'claude' and dmg >= 30:\n"
    "                _st = getattr(attacker, 'cl_ctx', 0)\n"
    "                attacker.cl_t = self.world.time\n"
    "                if _st >= 5:\n                    dmg *= 1.8\n                    attacker.cl_ctx = 0\n"
    "                    self.world.damage_texts.append([self.pos.copy() + vec2(0, -34), '긴 컨텍스트!', (255, 200, 150), 1.0])\n"
    "                else:\n                    dmg *= 1.0 + 0.06 * _st\n                    attacker.cl_ctx = _st + 1\n"
    "            if self.archetype == 'saber' and self.world.time < getattr(self, 'sb_parry_until', 0.0):\n")
rep('        if self.alive and self.archetype == "saber":\n',
    '        if self.alive and self.archetype == "claude":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            pygame.draw.circle(surf, (217, 119, 87), (x, y), r)\n'
    '            for k in range(8):\n'
    '                _an = k * 0.7854 + 0.3\n'
    '                pygame.draw.line(surf, (250, 235, 220), (x + math.cos(_an) * r * 0.2, y + math.sin(_an) * r * 0.2), (x + math.cos(_an) * r * 0.8, y + math.sin(_an) * r * 0.8), 3)\n'
    '            pygame.draw.circle(surf, (90, 45, 30), (x, y), r, 2)\n'
    '            for k in range(getattr(self, "cl_ctx", 0)):\n'
    '                pygame.draw.circle(surf, (255, 235, 200), (x - 20 + k * 10, y - r - 12), 3)\n'
    '            if _now < getattr(self, "cl_guard_until", 0.0):\n'
    '                pygame.draw.circle(surf, (255, 200, 160), (x, y), r + 10, 3)\n'
    '        if self.alive and self.archetype == "saber":\n')

# ================= 31. 타격감 (클로드 · 아방가르드 · 인도미누스 렉스) =================
rep("    def draw_skill_fx(self):\n        for fx in self.skill_fx[-26:]:\n", r'''    def _bs_burst(self, pos, color, n=8, speed=420.0, size=6.0, life=0.35, seed=0):
        ps = getattr(self, 'bs_parts', None)
        if ps is None:
            ps = self.bs_parts = []
        cols = color if isinstance(color, list) else [color]
        for i in range(n):
            an = (i / float(n)) * 6.2832 + seed * 0.7
            sp = speed * (0.55 + 0.45 * (((i * 7 + seed) % 5) / 4.0))
            ps.append([pos.copy(), vec2(math.cos(an), math.sin(an)) * sp, life, life, cols[i % len(cols)], size])
        if len(ps) > 260:
            del ps[:len(ps) - 260]

    def draw_bs_parts(self):
        ps = getattr(self, 'bs_parts', None)
        if not ps:
            return
        dt = 1.0 / 60.0
        for p in list(ps):
            p[2] -= dt
            if p[2] <= 0:
                ps.remove(p)
                continue
            p[0] += p[1] * dt
            p[1] *= 0.92
            k = p[2] / p[3]
            rr = max(1, int(p[5] * (0.35 + 0.65 * k)))
            pygame.draw.circle(self.screen, p[4], (int(p[0].x), int(p[0].y)), rr)
            if k > 0.5:
                pygame.draw.circle(self.screen, (255, 255, 255), (int(p[0].x), int(p[0].y)), max(1, rr // 3))

    def draw_skill_fx(self):
        for fx in self.skill_fx[-26:]:
''')
rep("        self.draw_skill_fx()\n", "        self.draw_skill_fx()\n        try:\n            self.draw_bs_parts()\n        except Exception:\n            pass\n")
rep("    def fire_unused(self):\n        pass\n\n", r'''    def _bs_juice(self, tgt, dmg):
        w = self.world
        now = w.time
        if now - getattr(self, '_jt', 0.0) < 0.05:
            return
        self._jt = now
        a = self.archetype
        sd = int(now * 60)
        rel = tgt.pos - self.pos
        dn = rel.normalize() if rel.length_squared() > 0 else vec2(1, 0)
        heavy = dmg >= self.damage * 1.5
        if a == 'claude':
            w._bs_burst(tgt.pos, [(217, 119, 87), (255, 225, 200)], 7, 380, 5, 0.3, sd)
            w.trigger_shake(3.0 if not heavy else 6.0, 0.08)
        elif a == 'avantgarde':
            w._bs_burst(tgt.pos, [(255, 80, 120), (80, 200, 255), (255, 220, 60), (160, 255, 120)], 10 if not heavy else 18, 470, 7, 0.45, sd)
            w.trigger_shake(3.0 if not heavy else 8.0, 0.1)
        elif a == 'indominus':
            w._bs_burst(tgt.pos, [(210, 20, 20), (120, 0, 0), (240, 240, 230)], 12 if not heavy else 22, 540, 7, 0.4, sd)
            w.trigger_shake(5.0 if not heavy else 11.0, 0.12)
            tgt.frozen_until = max(getattr(tgt, 'frozen_until', 0.0), now + (0.07 if not heavy else 0.14))
            tgt.knockback_dir = dn
            tgt.knockback_speed = 420.0 if not heavy else 700.0
            tgt.knockback_until = now + 0.09
        w.skill_fx.append([tgt.pos.copy(), 0.0, 34.0 + (24.0 if heavy else 0.0), (255, 255, 255), 0.14])

    def fire_unused(self):
        pass

''')
rep("            if self.archetype == 'claude' and self.world.time < getattr(self, 'cl_guard_until', 0.0):\n                dmg *= 0.4\n",
    "            if self.archetype == 'claude' and self.world.time < getattr(self, 'cl_guard_until', 0.0):\n                dmg *= 0.4\n"
    "            if getattr(attacker, 'archetype', None) in ('claude', 'avantgarde', 'indominus') and dmg >= 20:\n"
    "                try:\n                    attacker._bs_juice(self, dmg)\n                except Exception:\n                    pass\n")
# 클로드
rep("                    self.world.damage_texts.append([self.pos.copy() + vec2(0, -34), '긴 컨텍스트!', (255, 200, 150), 1.0])\n",
    "                    self.world.damage_texts.append([self.pos.copy() + vec2(0, -34), '긴 컨텍스트!', (255, 200, 150), 1.0])\n"
    "                    self.world._bs_burst(self.pos, [(217, 119, 87), (255, 235, 210), (255, 255, 255)], 24, 700, 8, 0.5, int(self.world.time * 60))\n"
    "                    self.world.skill_fx.append([self.pos.copy(), 0.0, 150.0, (217, 119, 87), 0.4])\n"
    "                    self.world.trigger_shake(11.0, 0.22)\n"
    "                    self.frozen_until = max(getattr(self, 'frozen_until', 0.0), self.world.time + 0.12)\n"
    "                    _kd = self.pos - attacker.pos\n"
    "                    if _kd.length_squared() > 0:\n                        self.knockback_dir = _kd.normalize()\n                        self.knockback_speed = 700.0\n                        self.knockback_until = self.world.time + 0.15\n")
rep("                user.dash_cd_fix = 0\n",
    "                user.dash_cd_fix = 0\n"
    "                w.trigger_shake(5.0, 0.12)\n"
    "                for k in range(6):\n                    w._bs_burst(user.pos + d * (60 + k * 120), (217, 119, 87), 3, 200, 5, 0.25, k)\n"
    "                user.knockback_dir = -d\n                user.knockback_speed = 380.0\n                user.knockback_until = w.time + 0.08\n")
rep("                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '신중하게 생각해볼게요', (255, 200, 170), 0.9])\n",
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '신중하게 생각해볼게요', (255, 200, 170), 0.9])\n"
    "                w._bs_burst(user.pos, [(217, 119, 87), (255, 235, 210)], 16, 420, 6, 0.45, int(w.time * 60))\n"
    "                w.trigger_shake(4.0, 0.1)\n")
# 아방가르드
rep("                    z[4] = 0.0\n                for e, n in _hit.values():\n",
    "                    w._bs_burst(z[1], [(255, 80, 120), (80, 200, 255), (255, 220, 60)], 8, 380, 6, 0.4, int(z[1].x))\n"
    "                    z[4] = 0.0\n                for e, n in _hit.values():\n")
rep("                    e.take_damage(user.damage * (1.3 + 0.6 * (n - 1)), user)\n",
    "                    e.take_damage(user.damage * (1.3 + 0.6 * (n - 1)), user)\n"
    "                    w._bs_burst(e.pos, [(255, 80, 120), (80, 200, 255), (255, 220, 60), (160, 255, 120)], 14 + 6 * n, 560, 8, 0.55, n)\n"
    "                    e.frozen_until = max(getattr(e, 'frozen_until', 0.0), w.time + 0.15)\n"
    "                    w.trigger_shake(8.0 + 3.0 * n, 0.2)\n")
rep("                user.av_dash_until = w.time + 0.28\n",
    "                user.av_dash_until = w.time + 0.28\n                w._bs_burst(user.pos, [(255, 80, 120), (80, 200, 255), (255, 220, 60)], 12, 500, 7, 0.4, int(w.time * 60))\n                w.trigger_shake(4.0, 0.1)\n")
rep("                self.world.damage_texts.append([self.pos.copy() + vec2(0, -34), '걸작!', (255, 200, 120), 0.7])\n",
    "                self.world.damage_texts.append([self.pos.copy() + vec2(0, -34), '걸작!', (255, 200, 120), 0.7])\n"
    "                self.world._bs_burst(self.pos + _d0 * 30, [(255, 80, 120), (80, 200, 255), (255, 220, 60)], 14, 480, 6, 0.4, self.av_n)\n"
    "                self.world.trigger_shake(5.0, 0.12)\n")
rep("                if getattr(self, 'av_paint', False) and getattr(self.owner, 'world', None) is not None:\n",
    "                if getattr(self, 'av_paint', False) and getattr(self.owner, 'world', None) is not None:\n"
    "                    self.owner.world._bs_burst(self.pos, self.color_override or (255, 120, 200), 6, 300, 6, 0.4, int(self.pos.x))\n")
# 렉스
rep("                user.in_armor_until = w.time + 3.5\n",
    "                user.in_armor_until = w.time + 3.5\n"
    "                w._bs_burst(user.pos, [(240, 240, 230), (180, 180, 170), (120, 160, 120)], 30, 820, 9, 0.6, int(w.time * 60))\n"
    "                w.trigger_shake(14.0, 0.35)\n")
rep("                user.in_charge_until = w.time + 0.38\n",
    "                user.in_charge_until = w.time + 0.38\n                w._bs_burst(user.pos, [(150, 130, 100), (200, 190, 170)], 10, 420, 8, 0.4, int(w.time * 60))\n                w.trigger_shake(5.0, 0.15)\n")
rep("                w.skill_fx.append([self.pos.copy(), 0.0, 30.0, (255, 140, 140), 0.15])\n",
    "                w.skill_fx.append([self.pos.copy(), 0.0, 30.0, (255, 140, 140), 0.15])\n                w._bs_burst(self.pos - self.knockback_dir * 20, (160, 140, 110), 2, 160, 7, 0.3, int(_now * 60)) if getattr(self, 'knockback_dir', None) else None\n")
rep("                        w.damage_texts.append([e.pos.copy() + vec2(0, -30), '물어뜯기!', (255, 80, 80), 0.9])\n",
    "                        w.damage_texts.append([e.pos.copy() + vec2(0, -30), '물어뜯기!', (255, 80, 80), 0.9])\n"
    "                        w._bs_burst(e.pos, [(210, 20, 20), (240, 240, 230)], 26, 720, 9, 0.55, int(_now * 60))\n                        w.trigger_shake(13.0, 0.25)\n                        e.frozen_until = max(e.frozen_until, _now + 0.12)\n")
rep("                    p.frozen_until = max(getattr(p, 'frozen_until', 0.0), self.owner.world.time + 0.9)\n",
    "                    p.frozen_until = max(getattr(p, 'frozen_until', 0.0), self.owner.world.time + 0.9)\n"
    "                    self.owner.world._bs_burst(p.pos, [(200, 255, 200), (240, 240, 230)], 18, 600, 8, 0.5, int(self.owner.world.time * 60))\n                    self.owner.world.trigger_shake(10.0, 0.22)\n")
rep("                w.damage_texts.append([self.pos.copy() + vec2(0, -44), '광폭화!', (255, 60, 60), 1.0])\n",
    "                w.damage_texts.append([self.pos.copy() + vec2(0, -44), '광폭화!', (255, 60, 60), 1.0])\n"
    "                w._bs_burst(self.pos, [(255, 60, 60), (160, 0, 0)], 26, 760, 9, 0.6, int(w.time * 60))\n                w.trigger_shake(10.0, 0.3)\n")

# ================= 32. 모거 처형 · 톡식 가시 · 마그마 · 코코 =================
rep("'aoni', 'sukuna')", "'aoni', 'sukuna', 'magma')", count=4)
rep("        _nb0 = len(self.world.bullets)\n        self._fire_orig(t, aim_dir)\n",
    "        _nb0 = len(self.world.bullets)\n"
    "        _mm = [x for x in self.world.bullets if getattr(x, 'coco_mine', False) and x.alive] if self.archetype == 'coco' else []\n"
    "        self._fire_orig(t, aim_dir)\n"
    "        for _x in _mm:\n            if not _x.alive and not _x.hit_targets:\n                _x._nopop = True\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'claude':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'coco':\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.life = 30.0\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'magma':\n"
    "            _d = aim_dir.normalize()\n"
    "            _pp = vec2(-_d.y, _d.x)\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.mg_trail = True\n"
    "            _cx = self.pos + _d * 340\n"
    "            for _sg in (-1, 1):\n"
    "                _sp = self.pos + _d * 22 + _pp * (48 * _sg)\n"
    "                _vv = (_cx - _sp).normalize() * self.bullet_speed\n"
    "                _nb = Bullet(self, _sp, _vv, self.damage * 0.55, radius=12, explosive=True, max_dist=640)\n"
    "                _nb.color_override = (255, 160, 40)\n                _nb.explosion_radius = 70.0\n                _nb.explosion_damage = self.damage * 0.3\n                _nb.mg_trail = True\n"
    "                self.world.bullets.append(_nb)\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'claude':\n")
# 총알 사망 훅 (불길 · 초코 장판)
rep("                if not b.alive and _oa == 'frost' and not getattr(b, 'fr_zone', False):\n",
    "                if getattr(b, 'mg_trail', False):\n"
    "                    if b.alive:\n"
    "                        if self.time >= getattr(b, '_mg_t', 0.0):\n"
    "                            b._mg_t = self.time + 0.06\n"
    "                            if sum(1 for _z in self.bs_zones if _z[0] == 'fire') < 70:\n                                self.bs_zones.append(['fire', b.pos.copy(), 30.0, 0.0, self.time + 1.4, _ow])\n"
    "                    elif not getattr(b, '_mg_end', False):\n"
    "                        b._mg_end = True\n"
    "                        self.bs_zones.append(['fire', b.pos.copy(), 62.0, 0.0, self.time + 2.4, _ow])\n"
    "                        self._bs_burst(b.pos, [(255, 120, 0), (255, 200, 60)], 8, 320, 6, 0.35, int(b.pos.x))\n"
    "                if getattr(b, 'coco_mine', False) and not b.alive and not getattr(b, '_cz', False):\n"
    "                    b._cz = True\n"
    "                    if not getattr(b, '_nopop', False):\n"
    "                        self.bs_zones.append(['choco', b.pos.copy(), 105.0, 0.0, self.time + 3.5, _ow, self.time])\n"
    "                        self._bs_burst(b.pos, [(110, 60, 30), (170, 100, 55), (230, 190, 140)], 20, 560, 8, 0.5, int(b.pos.x))\n"
    "                        self.skill_fx.append([b.pos.copy(), 0.0, 110.0, (120, 70, 35), 0.35])\n"
    "                        self.trigger_shake(5.0, 0.12)\n"
    "                if not b.alive and _oa == 'frost' and not getattr(b, 'fr_zone', False):\n")
rep("            elif kind == 'paint':\n",
    "            elif kind == 'fire':\n"
    "                for e in self.players:\n"
    "                    if e.alive and e.team != ow.team and (e.pos - pos).length() < r + e.radius:\n"
    "                        e.take_damage(ow.damage * 0.15 * dt, ow)\n"
    "            elif kind == 'choco':\n"
    "                _re = r * min(1.0, (now - z[6]) / 0.25)\n"
    "                for e in self.players:\n"
    "                    if e.alive and e.team != ow.team and (e.pos - pos).length() < _re + e.radius:\n"
    "                        _dn = e.vel.normalize() if e.vel.length_squared() > 25 else None\n"
    "                        if _dn is None:\n"
    "                            _kk = e.pos - pos\n                            _dn = _kk.normalize() if _kk.length_squared() > 0 else vec2(1, 0)\n"
    "                        e.knockback_dir = _dn\n                        e.knockback_speed = 330.0\n                        e.knockback_until = now + 0.12\n"
    "            elif kind == 'spike':\n"
    "                if z[4] - now <= dt * 1.5:\n"
    "                    for e in self.players:\n"
    "                        if e.alive and e.team != ow.team and (e.pos - pos).length() < r + e.radius:\n"
    "                            e.take_damage(v, ow)\n"
    "                            e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 1.0)\n"
    "                    zs.append(['spikefx', pos.copy(), r, 0.0, now + 0.4, ow])\n"
    "                    self._bs_burst(pos, [(160, 70, 230), (220, 150, 255)], 10, 420, 6, 0.4, int(pos.x))\n"
    "                    self.trigger_shake(3.0, 0.08)\n"
    "                    z[4] = 0.0\n"
    "            elif kind == 'worm':\n"
    "                _tg = z[6]\n"
    "                if not _tg.alive:\n                    z[4] = 0.0\n                    continue\n"
    "                z[1] = _tg.pos.copy()\n"
    "                if int(now * 30) % 4 == 0:\n                    self._bs_burst(pos, [(110, 80, 50), (150, 110, 70)], 3, 180, 6, 0.3, int(now * 60))\n"
    "                if z[4] - now <= dt * 1.5:\n"
    "                    _tg.shield_until = 0.0\n                    _tg.invulnerable_until = 0.0\n"
    "                    _tg._bs_exec = False\n"
    "                    _tg.take_damage(max(1.0, _tg.max_hp * 10.0), ow)\n"
    "                    self.damage_texts.append([pos.copy() + vec2(0, -40), '즉사!', (255, 120, 140), 1.2])\n"
    "                    self._bs_burst(pos, [(110, 80, 50), (225, 150, 150), (170, 40, 60)], 28, 640, 9, 0.6, int(now * 60))\n"
    "                    self.trigger_shake(12.0, 0.3)\n"
    "                    z[4] = 0.0\n"
    "            elif kind == 'paint':\n")
# 모거 처형
rep("                    attacker._bs_juice(self, dmg)\n                except Exception:\n                    pass\n",
    "                    attacker._bs_juice(self, dmg)\n                except Exception:\n                    pass\n"
    "            if getattr(attacker, 'archetype', None) == 'mogger' and dmg >= 20 and not getattr(self, '_bs_exec', False) and 0 < self.hp - dmg <= self.max_hp * 0.15:\n"
    "                self._bs_exec = True\n"
    "                _w = self.world\n"
    "                self.frozen_until = max(getattr(self, 'frozen_until', 0.0), _w.time + 0.85)\n"
    "                _w.bs_zones.append(['worm', self.pos.copy(), 60.0, 0.0, _w.time + 0.8, attacker, self])\n"
    "                _w.damage_texts.append([self.pos.copy() + vec2(0, -40), '땅지렁이 등장!', (230, 150, 150), 1.0])\n")
# 마그마 슬라이딩 폭발
rep("            elif _a == 'sukuna':\n                for _sg in (-0.12, 0.12):\n",
    "            elif _a == 'magma':\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != self.team and (e.pos - self.pos).length() < 215 + e.radius:\n"
    "                        e.take_damage(self.damage * 1.9, self)\n"
    "                        _k = e.pos - self.pos\n"
    "                        if _k.length_squared() > 0:\n                            e.knockback_dir = _k.normalize()\n                            e.knockback_speed = 680.0\n                            e.knockback_until = now + 0.35\n"
    "                w.bs_zones.append(['fire', self.pos.copy(), 120.0, 0.0, now + 3.0, self])\n"
    "                w._bs_burst(self.pos, [(110, 90, 70), (255, 120, 0), (255, 210, 80)], 32, 780, 9, 0.6, int(now * 60))\n"
    "                for _k2 in range(3):\n                    w.skill_fx.append([self.pos.copy(), 0.0, 90.0 + 60 * _k2, (255, 110 + 40 * _k2, 20), 0.4 + 0.1 * _k2])\n"
    "                w.trigger_shake(13.0, 0.3)\n"
    "                w.damage_texts.append([self.pos.copy() + vec2(0, -50), '파이어볼!', (255, 170, 60), 1.0])\n"
    "                self.magma_heat = min(100.0, getattr(self, 'magma_heat', 0.0) + 25.0)\n"
    "            elif _a == 'sukuna':\n                for _sg in (-0.12, 0.12):\n")
rep("        if _a == 'guardian' and int(now * 60) % 5 == 0:\n",
    "        if _a == 'magma' and int(now * 60) % 3 == 0:\n"
    "            w._bs_burst(self.pos - d * 8, (120, 95, 70), 2, 140, 7, 0.3, int(now * 60))\n"
    "        if _a == 'guardian' and int(now * 60) % 5 == 0:\n")
# 그리기: 마그마 슬라이딩(암석+불덩이) 오버레이
rep('        if self.alive and self.archetype == "claude":\n',
    '        if self.alive and self.archetype == "magma" and getattr(self, "slide_until", 0.0) > self.world.time and not getattr(self, "slide_end_done", True):\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            _u = max(0.0, min(1.0, (_now - self.slide_start) / 0.55))\n'
    '            for k in range(8):\n'
    '                _an = _now * 14 + k * 0.7854\n'
    '                _rr = (r + 85) * (1.0 - _u * 0.85) + r * 0.3\n'
    '                _rx, _ry = x + math.cos(_an) * _rr, y + math.sin(_an) * _rr\n'
    '                _sz = 7 + int(4 * math.sin(k * 1.7 + _now * 6))\n'
    '                pygame.draw.polygon(surf, (105, 85, 68), [(_rx - _sz, _ry), (_rx - _sz * 0.3, _ry - _sz), (_rx + _sz, _ry - _sz * 0.4), (_rx + _sz * 0.6, _ry + _sz)])\n'
    '                pygame.draw.polygon(surf, (255, 120, 20), [(_rx - _sz, _ry), (_rx - _sz * 0.3, _ry - _sz), (_rx + _sz, _ry - _sz * 0.4), (_rx + _sz * 0.6, _ry + _sz)], 1)\n'
    '            pygame.draw.circle(surf, (255, 90, 10), (x, y), int(r * (0.5 + _u * 0.9)))\n'
    '            pygame.draw.circle(surf, (255, 220, 90), (x, y), int(r * (0.25 + _u * 0.5)))\n'
    '        if self.alive and self.archetype == "claude":\n')
# 장판 · 가시 · 지렁이 그리기
rep("    def draw_bs_parts(self):\n        ps = getattr(self, 'bs_parts', None)\n        if not ps:\n            return\n", r'''    def _bs_draw_extra(self):
        now = self.time
        sc = self.screen
        for z in getattr(self, 'bs_zones', []):
            k = z[0]
            if k == 'fire':
                p = z[1]
                rr = int(z[2] * (0.75 + 0.25 * math.sin(now * 22 + p.x * 0.05)))
                pygame.draw.circle(sc, (255, 110, 20), (int(p.x), int(p.y)), rr, 3)
                pygame.draw.circle(sc, (255, 200, 60), (int(p.x), int(p.y - 3 * math.sin(now * 17 + p.y))), max(3, int(rr * 0.4)))
            elif k == 'choco':
                p = z[1]
                _re = int(z[2] * min(1.0, (now - z[6]) / 0.25))
                if _re < 4:
                    continue
                _s = pygame.Surface((_re * 2 + 6, _re * 2 + 6), pygame.SRCALPHA)
                c = (_re + 3, _re + 3)
                pygame.draw.circle(_s, (85, 45, 22, 190), c, _re)
                pygame.draw.circle(_s, (150, 95, 50, 230), c, _re, 4)
                pygame.draw.ellipse(_s, (210, 160, 110, 150), (c[0] - _re * 0.55, c[1] - _re * 0.6, _re * 0.7, _re * 0.35))
                for j in range(4):
                    _a = now * 1.5 + j * 1.57
                    pygame.draw.circle(_s, (190, 130, 80, 200), (int(c[0] + math.cos(_a) * _re * 0.5), int(c[1] + math.sin(_a) * _re * 0.5)), 5, 2)
                sc.blit(_s, (int(p.x) - _re - 3, int(p.y) - _re - 3))
            elif k == 'spike':
                p = z[1]
                _g = max(0.0, min(1.0, 1.0 - (z[4] - now) / 0.45))
                pygame.draw.circle(sc, (170, 80, 240), (int(p.x), int(p.y)), int(z[2]), 3)
                pygame.draw.circle(sc, (210, 140, 255), (int(p.x), int(p.y)), max(3, int(z[2] * _g)), 2)
            elif k == 'spikefx':
                p = z[1]
                _pr = 1.0 - (z[4] - now) / 0.4
                _h = 90.0 * math.sin(math.pi * max(0.0, min(1.0, _pr)))
                for j in range(7):
                    _a = j * 0.8976 + 0.4
                    bx = p.x + math.cos(_a) * z[2] * 0.6 * (0 if j == 6 else 1)
                    by = p.y + math.sin(_a) * z[2] * 0.6 * (0 if j == 6 else 1)
                    hh = _h * (1.0 if j == 6 else 0.75)
                    pygame.draw.polygon(sc, (150, 60, 220), [(bx - 8, by), (bx + 8, by), (bx, by - hh)])
                    pygame.draw.polygon(sc, (225, 170, 255), [(bx - 8, by), (bx + 8, by), (bx, by - hh)], 2)
            elif k == 'worm':
                p = z[1]
                _left = z[4] - now
                _t = 0.8 - _left
                _sh = math.sin(now * 55) * (3 + 4 * min(1.0, _t / 0.5))
                pygame.draw.circle(sc, (70, 50, 35), (int(p.x + _sh), int(p.y + 8)), int(46 + 6 * math.sin(now * 20)), 4)
                pygame.draw.circle(sc, (40, 28, 20), (int(p.x), int(p.y + 8)), 28)
                if _t > 0.5:
                    _h = 150.0 * min(1.0, (_t - 0.5) / 0.12)
                    n = 9
                    for j in range(n):
                        yy = p.y + 8 - _h * j / (n - 1)
                        xx = p.x + math.sin(now * 12 + j * 0.7) * 7
                        rr = 22 - j * 0.9 if j < n - 1 else 25
                        pygame.draw.circle(sc, (228, 150, 150) if j % 2 == 0 else (200, 118, 125), (int(xx), int(yy)), int(rr))
                    hx, hy = p.x + math.sin(now * 12 + 8 * 0.7) * 7, p.y + 8 - _h
                    pygame.draw.circle(sc, (110, 25, 45), (int(hx), int(hy)), 16)
                    for j in range(6):
                        _a = j * 1.0472
                        pygame.draw.polygon(sc, (255, 255, 255), [(hx + math.cos(_a) * 16, hy + math.sin(_a) * 16), (hx + math.cos(_a + 0.3) * 16, hy + math.sin(_a + 0.3) * 16), (hx + math.cos(_a + 0.15) * 8, hy + math.sin(_a + 0.15) * 8)])

    def draw_bs_parts(self):
        try:
            self._bs_draw_extra()
        except Exception:
            pass
        ps = getattr(self, 'bs_parts', None)
        if not ps:
            return
''')
# 톡식 가시 스포너
rep("            self._bs_zone_tick(dt)\n            try:\n                self._bs_kc_record()\n",
    "            self._bs_zone_tick(dt)\n            self._bs_spikes()\n            try:\n                self._bs_kc_record()\n")
rep("    def _bs_draw_extra(self):\n", r'''    def _bs_spikes(self):
        now = self.time
        zs = self.bs_zones
        for _p in self.players:
            if _p.alive and _p.archetype == 'corrupted_toxic' and now < getattr(_p, 'corrupted_aura_until', 0.0):
                for _e in self.players:
                    if _e.alive and _e.team != _p.team and (_e.pos - _p.pos).length() <= 230 + _e.radius and now >= getattr(_e, '_sp_until', 0.0):
                        _e._sp_until = now + 0.85
                        _low = 1.0 + (1.0 - _p.hp / max(1, _p.max_hp)) * 1.2
                        zs.append(['spike', _e.pos.copy(), 46.0, _p.damage * 0.9 * _low, now + 0.45, _p])

    def _bs_draw_extra(self):
''')

# ================= 33. 이클립스 (월식 게이지 · 일식 · 달그림자) =================
rep('    "saber",\n    "claude",\n]\nBRAWLER_SKILL_NAMES', '    "saber",\n    "claude",\n    "eclipse",\n]\nBRAWLER_SKILL_NAMES')
rep('    "claude": {"Q": "신중하게", "E": "검색", "DASH": "순간 이동"},', '    "claude": {"Q": "신중하게", "E": "검색", "DASH": "순간 이동"},\n    "eclipse": {"Q": "일식", "E": "달그림자", "DASH": "월보"},')
rep('    "claude": "클로드",', '    "claude": "클로드",\n    "eclipse": "이클립스",')
rep('    "claude": "marksman",\n', '    "claude": "marksman",\n    "eclipse": "assassin",\n', count=2)
rep('    "claude": (1500, 150, 0.45, 600, 200),', '    "claude": (1500, 150, 0.45, 600, 200),\n    "eclipse": (1400, 130, 0.5, 520, 215),')
rep('        elif self.archetype == "claude":\n            self.max_hp = 1500\n',
    '        elif self.archetype == "eclipse":\n            self.max_hp = 1400\n            self.speed = 215\n            self.damage = 130\n            self.fire_rate = 0.5\n            self.range = 520\n            self.bullet_speed = 760\n'
    '        elif self.archetype == "claude":\n            self.max_hp = 1500\n')
rep('        if self.archetype == "claude":\n            self.skill_q = Skill(9.0)',
    '        if self.archetype == "eclipse":\n            self.skill_q = Skill(11.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(6.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "claude":\n            self.skill_q = Skill(9.0)')
rep("        if a == 'claude':\n            if not self.can_use(t):\n",
    "        if a == 'eclipse':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else vec2(1, 0)\n"
    "            if mode == 'q':\n"
    "                w.ec_dark_until = w.time + 2.0\n                w.ec_dark_owner = user\n"
    "                user.bs_stealth_until = w.time + 2.0\n                user.ec_boost_until = w.time + 2.0\n"
    "                for k in range(3):\n                    w.skill_fx.append([user.pos.copy(), 0.0, 150.0 + k * 110, (120, 90, 200), 0.7])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '일식', (190, 160, 255), 1.0])\n"
    "                w.trigger_shake(8, 0.3)\n"
    "            else:\n"
    "                _tg, _bd = None, 480.0\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != user.team:\n"
    "                        _dd = (e.pos - user.pos).length()\n"
    "                        if _dd < _bd:\n                            _tg, _bd = e, _dd\n"
    "                if _tg is None:\n                    self.ready_at = t\n                    return\n"
    "                _dir = (_tg.pos - user.pos)\n                _dir = _dir.normalize() if _dir.length_squared() > 0 else d\n"
    "                w.skill_fx.append([user.pos.copy(), 0.0, 60.0, (120, 90, 200), 0.3])\n"
    "                user.pos = _tg.pos + _dir * (_tg.radius + user.radius + 8)\n"
    "                _tg.take_damage(user.damage * 1.6, user)\n"
    "                _tg.slow_until = max(getattr(_tg, 'slow_until', 0.0), w.time + 1.2)\n"
    "                user.ec_g = min(5, getattr(user, 'ec_g', 0) + 2)\n"
    "                if user.ec_g >= 5:\n                    user.ec_full = True\n"
    "                w.skill_fx.append([user.pos.copy(), 0.0, 90.0, (190, 160, 255), 0.35])\n"
    "                w.damage_texts.append([_tg.pos.copy() + vec2(0, -34), '달그림자', (190, 160, 255), 0.8])\n"
    "                w.trigger_shake(6, 0.2)\n"
    "            return\n"
    "        if a == 'claude':\n            if not self.can_use(t):\n")
rep("        elif self.archetype == 'claude':\n            if w.time - getattr(self, 'cl_t', 0.0) > 4.0:\n",
    "        elif self.archetype == 'eclipse':\n"
    "            self.speed = 215 * (1.3 if w.time < getattr(self, 'ec_boost_until', 0.0) else 1.0)\n"
    "        elif self.archetype == 'claude':\n            if w.time - getattr(self, 'cl_t', 0.0) > 4.0:\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'claude':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'eclipse':\n"
    "            _d = aim_dir.normalize()\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.color_override = (190, 160, 255)\n"
    "            _b2 = Bullet(self, self.pos + _d * 8, _d * self.bullet_speed, self.damage * 0.75, radius=10, max_dist=self.range)\n"
    "            _b2.color_override = (150, 120, 235)\n"
    "            _b2.mg_delay = 0\n"
    "            self.world.bullets.append(_b2)\n"
    "            _b2.pos = self.pos - _d * 34\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'claude':\n")
rep("            if self.archetype == 'claude' and self.world.time < getattr(self, 'cl_guard_until', 0.0):\n                dmg *= 0.4\n            if getattr(attacker, 'archetype', None) in",
    "            if getattr(attacker, 'archetype', None) == 'eclipse' and dmg >= 20:\n"
    "                if getattr(attacker, 'ec_full', False):\n"
    "                    attacker.ec_full = False\n                    attacker.ec_g = 0\n"
    "                    self.ec_blind_until = self.world.time + 3.0\n"
    "                    dmg *= 1.3\n"
    "                    self.world.skill_fx.append([self.pos.copy(), 0.0, 130.0, (120, 90, 200), 0.5])\n"
    "                    self.world.damage_texts.append([self.pos.copy() + vec2(0, -34), '월식!', (190, 160, 255), 1.0])\n"
    "                else:\n"
    "                    attacker.ec_g = min(5, getattr(attacker, 'ec_g', 0) + 1)\n"
    "                    if attacker.ec_g >= 5:\n                        attacker.ec_full = True\n"
    "            if self.archetype == 'claude' and self.world.time < getattr(self, 'cl_guard_until', 0.0):\n                dmg *= 0.4\n            if getattr(attacker, 'archetype', None) in")
rep('        if self.alive and self.archetype == "claude":\n',
    '        if self.alive and self.archetype == "eclipse":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            pygame.draw.circle(surf, (36, 28, 70), (x, y), r)\n'
    '            pygame.draw.circle(surf, (190, 160, 255), (x, y), r, 3)\n'
    '            pygame.draw.circle(surf, (14, 10, 30), (x + 5, y - 3), int(r * 0.78))\n'
    '            for k in range(5):\n'
    '                _c = (255, 235, 150) if k < getattr(self, "ec_g", 0) else (70, 60, 110)\n'
    '                pygame.draw.circle(surf, _c, (x - 20 + k * 10, y - r - 12), 4)\n'
    '            if getattr(self, "ec_full", False):\n'
    '                pygame.draw.circle(surf, (255, 235, 150), (x, y), r + 8, 2)\n'
    '        if self.alive and self.archetype == "claude":\n')
# 어둠 / 실명 연출
rep("    def _bs_draw_extra(self):\n        now = self.time\n        sc = self.screen\n",
    "    def _bs_draw_extra(self):\n        now = self.time\n        sc = self.screen\n"
    "        _hu = getattr(self, 'human', None)\n"
    "        if _hu is not None and _hu.alive:\n"
    "            _dk = now < getattr(self, 'ec_dark_until', 0.0) and getattr(self, 'ec_dark_owner', None) is not _hu\n"
    "            _bl = now < getattr(_hu, 'ec_blind_until', 0.0)\n"
    "            if _dk or _bl:\n"
    "                _ov = pygame.Surface(sc.get_size(), pygame.SRCALPHA)\n"
    "                _ov.fill((6, 4, 20, 150 if _dk and not _bl else 215))\n"
    "                pygame.draw.circle(_ov, (0, 0, 0, 0), (int(_hu.pos.x), int(_hu.pos.y)), 190 if _dk and not _bl else 110)\n"
    "                sc.blit(_ov, (0, 0))\n")


# ================= 35. 보스 사냥 (핫 존 틀 위에 중립 보스) =================
rep("MODE_NAMES_KR = {\n", "_BOSS_NEXT = False\nMODE_NAMES_KR = {\n    \"boss\": \"보스 사냥\",\n")
rep("        self.mode = mode\n        self.two_players = two_players\n        self.is_3p = is_3p\n",
    "        self.mode = mode\n        self.boss_hunt = bool(globals().get('_BOSS_NEXT')) and mode == 'hotzone' and not is_training and not is_3p\n"
    "        globals()['_BOSS_NEXT'] = False\n        self.boss_next_spawn = 3.0\n        self.boss_kills = 0\n"
    "        self.two_players = two_players\n        self.is_3p = is_3p\n")
rep("        if len(nonzero_teams) == 1:\n            t = nonzero_teams[0]\n", "        if len(nonzero_teams) == 1 and not getattr(self, 'boss_hunt', False):\n            t = nonzero_teams[0]\n")
rep("        # 핫존 그리기\n        if self.mode == \"hotzone\":\n", "        # 핫존 그리기\n        if self.mode == \"hotzone\" and not getattr(self, 'boss_hunt', False):\n")
rep('            duel_mode = random.choice(["gemgrab", "knockout", "hotzone", "heist"])\n',
    '            duel_mode = random.choice(["gemgrab", "knockout", "hotzone", "heist", "boss"])\n'
    '            if duel_mode == "boss":\n                duel_mode = "hotzone"\n                globals()["_BOSS_NEXT"] = True\n')
rep("            self._bs_spikes()\n", "            self._bs_spikes()\n            self._bs_boss_tick(dt)\n")
rep("    def _bs_spikes(self):\n", r"""    def _bs_boss_tick(self, dt):
        if not getattr(self, 'boss_hunt', False) or self.state != 'playing':
            return
        now = self.time
        _rk = sum(self.rounds_won.values())
        if _rk != getattr(self, '_boss_rk', 0):
            self._boss_rk = _rk
            self.boss_kills = 0
            self.boss_next_spawn = now + 3.0
            for _p in list(self.players):
                if getattr(_p, 'is_boss', False):
                    self.players.remove(_p)
        boss = None
        for p in self.players:
            if getattr(p, 'is_boss', False):
                boss = p
                break
        if boss is not None and not boss.alive:
            who = getattr(boss, 'boss_last', None)
            who = getattr(who, 'owner', who)
            try:
                self.players.remove(boss)
            except ValueError:
                pass
            self.boss_kills += 1
            self.boss_next_spawn = now + 9.0
            if who is not None and getattr(who, 'team', None) in (0, 1):
                self.hotzone_progress[who.team] = min(100.0, self.hotzone_progress.get(who.team, 0.0) + 34.0)
                who.boss_buff_until = now + 20.0
                who.hp = min(who.max_hp, who.hp + who.max_hp * 0.35)
                self.damage_texts.append([who.pos.copy() + vec2(0, -50), '막타! 보스 강화 +25%', (255, 220, 90), 1.6])
                self.skill_fx.append([who.pos.copy(), 0.0, 170.0, (255, 210, 80), 0.6])
            self.skill_fx.append([boss.pos.copy(), 0.0, 260.0, (255, 120, 60), 0.7])
            self.trigger_shake(14, 0.5)
            return
        if boss is None:
            if now >= self.boss_next_spawn and any(p.alive and p.team in (0, 1) for p in self.players):
                b = self.create_player('보스', 2, self.hotzone_center.copy(), 'sandbag', is_human=False)
                b.is_boss = True
                b.lane = 0
                b.control = None
                b.max_hp = int(9000 * (1.0 + 0.25 * self.boss_kills))
                b.hp = b.max_hp
                b.radius = 44
                b.boss_n = 0
                b.boss_ring = now + 2.5
                b.boss_fan = now + 5.0
                self.players.append(b)
                self.skill_fx.append([b.pos.copy(), 0.0, 200.0, (255, 80, 60), 0.6])
                self.damage_texts.append([b.pos.copy() + vec2(0, -70), '보스 등장!', (255, 110, 80), 1.6])
            return
        _lh = getattr(boss, 'boss_lasthp', boss.hp)
        if boss.hp > _lh:
            boss.hp = _lh
        boss.boss_lasthp = boss.hp
        rage = boss.hp < boss.max_hp * 0.5
        tg = [p for p in self.players if p.alive and p.team in (0, 1)]
        if now >= boss.boss_ring - 0.5 and not getattr(boss, 'boss_tele', False):
            boss.boss_tele = True
            self.skill_fx.append([boss.pos.copy(), 0.0, 110.0, (255, 90, 60), 0.5])
        if now >= boss.boss_ring:
            boss.boss_tele = False
            n = 18 if rage else 14
            boss.boss_n += 1
            a0 = boss.boss_n * 0.41
            for k in range(n):
                an = a0 + k * 6.2832 / n
                d = vec2(math.cos(an), math.sin(an))
                bl = Bullet(boss, boss.pos + d * 50, d * 340, 105.0, radius=13, max_dist=620)
                bl.color_override = (255, 110, 70)
                self.bullets.append(bl)
            boss.boss_ring = now + (1.9 if rage else 2.7)
            self.trigger_shake(5, 0.2)
        if now >= boss.boss_fan and tg:
            tt = min(tg, key=lambda p: (p.pos - boss.pos).length_squared())
            dd = tt.pos - boss.pos
            dd = dd.normalize() if dd.length_squared() > 0 else vec2(1, 0)
            base = math.atan2(dd.y, dd.x)
            for k in range(-2, 3):
                an = base + k * 0.17
                d = vec2(math.cos(an), math.sin(an))
                bl = Bullet(boss, boss.pos + d * 50, d * 560, 130.0, radius=11, max_dist=760)
                bl.color_override = (255, 190, 70)
                self.bullets.append(bl)
            boss.boss_fan = now + (3.2 if rage else 4.6)

    def _bs_spikes(self):
""")
# 막타 추적 + 강화 데미지
rep("            if getattr(attacker, 'archetype', None) == 'eclipse' and dmg >= 20:\n",
    "            if getattr(self, 'is_boss', False):\n                self.boss_last = attacker\n"
    "            if getattr(attacker, 'boss_buff_until', 0.0) > self.world.time:\n                dmg *= 1.25\n"
    "            if getattr(attacker, 'archetype', None) == 'eclipse' and dmg >= 20:\n")
# 보스 몸 + 체력바
rep('        if self.alive and self.archetype == "eclipse":\n',
    '        if self.alive and getattr(self, "is_boss", False):\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _rg = self.hp < self.max_hp * 0.5\n'
    '            pygame.draw.circle(surf, (90, 20, 20) if not _rg else (140, 20, 20), (x, y), r + 6)\n'
    '            pygame.draw.circle(surf, (200, 60, 50), (x, y), r)\n'
    '            for k in range(6):\n'
    '                _an = k * 1.0472 + self.world.time * (1.6 if _rg else 0.8)\n'
    '                pygame.draw.polygon(surf, (255, 200, 90), [(x + math.cos(_an) * (r + 16), y + math.sin(_an) * (r + 16)), (x + math.cos(_an + 0.2) * (r - 2), y + math.sin(_an + 0.2) * (r - 2)), (x + math.cos(_an - 0.2) * (r - 2), y + math.sin(_an - 0.2) * (r - 2))])\n'
    '            pygame.draw.circle(surf, (255, 240, 200), (x - 12, y - 8), 8)\n'
    '            pygame.draw.circle(surf, (255, 240, 200), (x + 12, y - 8), 8)\n'
    '            pygame.draw.circle(surf, (30, 0, 0), (x - 12, y - 8), 3)\n'
    '            pygame.draw.circle(surf, (30, 0, 0), (x + 12, y - 8), 3)\n'
    '            pygame.draw.rect(surf, (40, 10, 10), (x - 60, y - r - 24, 120, 10))\n'
    '            pygame.draw.rect(surf, (255, 90, 60), (x - 60, y - r - 24, int(120 * max(0.0, self.hp / max(1, self.max_hp))), 10))\n'
    '        if self.alive and getattr(self, "boss_buff_until", 0.0) > self.world.time:\n'
    '            pygame.draw.circle(surf, (255, 210, 80), (int(self.pos.x), int(self.pos.y)), int(self.radius) + 7, 3)\n'
    '        if self.alive and self.archetype == "eclipse":\n')
# 점수 HUD 안내
rep("        _hu = getattr(self, 'human', None)\n        if _hu is not None and _hu.alive:\n            _dk",
    "        if getattr(self, 'boss_hunt', False):\n"
    "            _f = self.get_font(22, True)\n"
    "            _t = _f.render('보스 사냥 · 막타를 치면 +34점 · 100점이면 승리', True, (255, 220, 160))\n"
    "            sc.blit(_t, (sc.get_width() // 2 - _t.get_width() // 2, 100))\n"
    "        _hu = getattr(self, 'human', None)\n        if _hu is not None and _hu.alive:\n            _dk")

rep("            self.score.get(attacker.team, 0)\n            self.score[attacker.team] += 1\n", "            self.score[attacker.team] = self.score.get(attacker.team, 0) + 1\n")


# 10) 모바일 3팀 난전: 라인업 패널을 왼쪽 위에 세로로 (조작 버튼 안 가림)
rep("                elif not self.is_3p:\n                    x = 20 if team == 0 else WIDTH - _pw - 20\n                    y = HEIGHT - 70\n",
    "                elif TOUCHUI.ANDROID and self.is_3p:\n                    x = 12\n                    y = 66 + team * (_ph + 6)\n                elif not self.is_3p:\n                    x = 20 if team == 0 else WIDTH - _pw - 20\n                    y = HEIGHT - 70\n")


# ================= 34. 슬래셔 (상처 누적 · 갈고리 사슬 · 그림자 걸음 · 불사 살인마) =================
rep('    "eclipse",\n]\nBRAWLER_SKILL_NAMES', '    "eclipse",\n    "slasher",\n]\nBRAWLER_SKILL_NAMES')
rep('    "eclipse": {"Q": "일식", "E": "달그림자", "DASH": "월보"},', '    "eclipse": {"Q": "일식", "E": "달그림자", "DASH": "월보"},\n    "slasher": {"Q": "갈고리 사슬", "E": "그림자 걸음", "DASH": "도살 질주"},')
rep('    "eclipse": "이클립스",\n', '    "eclipse": "이클립스",\n    "slasher": "슬래셔",\n')
rep('    "eclipse": "assassin",\n', '    "eclipse": "assassin",\n    "slasher": "assassin",\n', count=2)
rep('    "eclipse": (1400, 130, 0.5, 520, 215),', '    "eclipse": (1400, 130, 0.5, 520, 215),\n    "slasher": (2000, 140, 0.5, 190, 210),')
rep('        elif self.archetype == "eclipse":\n            self.max_hp = 1400\n',
    '        elif self.archetype == "slasher":\n            self.max_hp = 2000\n            self.speed = 210\n            self.damage = 140\n            self.fire_rate = 0.5\n            self.range = 190\n            self.bullet_speed = 800\n'
    '        elif self.archetype == "eclipse":\n            self.max_hp = 1400\n')
rep('        if self.archetype == "eclipse":\n            self.skill_q = Skill(11.0)',
    '        if self.archetype == "slasher":\n            self.skill_q = Skill(8.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(9.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "eclipse":\n            self.skill_q = Skill(11.0)')
# 스킬
rep("        if a == 'eclipse':\n            if not self.can_use(t):\n",
    "        if a == 'slasher':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "            if mode == 'q':\n"
    "                _tg, _bs = None, -9.0\n"
    "                for e in w.players:\n"
    "                    if not e.alive or e.team == user.team:\n                        continue\n"
    "                    rel = e.pos - user.pos\n                    L = rel.length()\n"
    "                    if L > 560.0 or L < 1:\n                        continue\n"
    "                    dt_ = rel.normalize().dot(d)\n"
    "                    if dt_ < 0.8:\n                        continue\n"
    "                    sc = dt_ * 2.0 - L / 560.0\n"
    "                    if sc > _bs:\n                        _tg, _bs = e, sc\n"
    "                if _tg is None:\n"
    "                    self.ready_at = t + self.cooldown * 0.35\n"
    "                    user._sl_chain = (w.time, user.pos + d * 520.0, None)\n"
    "                    w.damage_texts.append([user.pos.copy() + vec2(0, -34), '허공...', (200, 120, 120), 0.6])\n"
    "                else:\n"
    "                    _pd = user.pos - _tg.pos\n                    _pd = _pd.normalize() if _pd.length_squared() > 0 else d * -1\n"
    "                    _tg.knockback_dir = _pd\n                    _tg.knockback_speed = 1700.0\n                    _tg.knockback_until = w.time + 0.26\n"
    "                    _tg.take_damage(user.damage * 0.8, user)\n"
    "                    _tg.frozen_until = max(getattr(_tg, 'frozen_until', 0.0), w.time + 0.45)\n"
    "                    user._sl_wound(_tg, 2)\n"
    "                    user.next_fire = 0.0\n                    user.sl_n = 2\n                    user.sl_t = w.time\n"
    "                    user._sl_chain = (w.time, _tg.pos.copy(), _tg)\n"
    "                    w.damage_texts.append([_tg.pos.copy() + vec2(0, -34), '이리 와', (255, 110, 110), 0.9])\n"
    "                    w.trigger_shake(6, 0.2)\n"
    "            elif w.time < getattr(user, 'sl_ambush_until', 0.0) and getattr(user, 'sl_e_phase', 0) == 1:\n"
    "                self.ready_at = t + self.cooldown\n                user.sl_e_phase = 0\n"
    "                _sd = getattr(user, 'sl_mdir', None)\n"
    "                if _sd is None or _sd.length_squared() < 0.01 or not getattr(user, 'is_human', False) or getattr(user, 'net_ai', False):\n                    _sd = d\n"
    "                user.sl_n = 2\n                user.sl_t = w.time\n"
    "                user.bs_inv_until = max(getattr(user, 'bs_inv_until', 0.0), w.time + 0.25)\n"
    "                user._sl_swing(t, _sd)\n"
    "                user.knockback_dir = _sd\n                user.knockback_speed = 1500.0\n                user.knockback_until = w.time + 0.15\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '기습!', (255, 70, 80), 0.9])\n"
    "            else:\n"
    "                self.ready_at = t + 0.7\n                user.sl_e_phase = 1\n"
    "                user.bs_stealth_until = w.time + 2.4\n                user.sl_ambush_until = w.time + 2.4\n"
    "                for k in range(2):\n                    w.skill_fx.append([user.pos.copy(), 0.0, 90.0 + k * 60, (60, 20, 30), 0.6])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '...', (150, 150, 160), 0.9])\n"
    "            return\n"
    "        if a == 'eclipse':\n            if not self.can_use(t):\n")
# 메서드
rep("    def fire_unused(self):\n        pass\n\n", r'''    def _sl_wound(self, e, n):
        w = self.world
        now = w.time
        c0 = getattr(e, 'sl_wd', 0)
        c = min(5, c0 + n)
        e.sl_wd = c
        e.sl_wd_t = now
        e.sl_wd_by = self
        e.sl_bleed_at = max(getattr(e, 'sl_bleed_at', 0.0), now + 0.5)
        if c >= 5:
            e.sl_wd = 0
            e.sl_prey_until = now + 6.0
            e.take_damage(self.damage * 1.2, self)
            for k in range(3):
                w.skill_fx.append([e.pos.copy(), 0.0, 60.0 + k * 40, (220, 30, 40), 0.4 + k * 0.1])
            w.damage_texts.append([e.pos.copy() + vec2(0, -44), '사냥 개시!', (255, 70, 80), 1.1])
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(8, 0.25)
        else:
            w.damage_texts.append([e.pos.copy() + vec2(0, -30 - 6 * c), '상처 %d' % c, (255, 120, 120), 0.6])

    def _sl_swing(self, t, aim_dir):
        w = self.world
        now = w.time
        d = aim_dir.normalize()
        _md = getattr(self, 'sl_mdir', None)
        if _md is not None and _md.length_squared() > 0.01 and getattr(self, 'is_human', False) and not getattr(self, 'net_ai', False):
            d = _md
        if now - getattr(self, 'sl_t', -9.0) > 1.5:
            self.sl_n = 0
        n = getattr(self, 'sl_n', 0) % 3
        self.sl_t = now
        self._aim_d = d
        self._sl_fx = (now, d, n)
        amb = now < getattr(self, 'sl_ambush_until', 0.0)
        if n == 2:
            reach, cosv, mul, lunge, wd = 235.0, 0.7, 1.7, 820.0, 2
            self.next_fire = t + 0.7
        else:
            reach, cosv, mul, lunge, wd = 190.0, 0.3, 1.0, 520.0, 1
            self.next_fire = t + 0.5
        if amb:
            mul *= 2.2
            wd += 2
            self.sl_ambush_until = 0.0
            self.bs_stealth_until = 0.0
        self.knockback_dir = d
        self.knockback_speed = lunge
        self.knockback_until = now + 0.12
        reach += lunge * 0.06
        for e in w.players:
            if not e.alive or e.team == self.team:
                continue
            rel = e.pos - self.pos
            L = rel.length()
            if L < reach + e.radius and (L < e.radius + 40 or rel.normalize().dot(d) > cosv):
                st = getattr(e, 'sl_wd', 0)
                m = mul * (1.2 if now < getattr(e, 'sl_prey_until', 0.0) else 1.0)
                if e.hp <= e.max_hp * 0.22 and (st >= 3 or now < getattr(e, 'sl_prey_until', 0.0)):
                    e.take_damage(e.max_hp * 10.0, self)
                    if not e.alive:
                        self.skill_q.ready_at = now
                        self.skill_e.ready_at = min(self.skill_e.ready_at, now + 2.0)
                        self.hp = min(self.max_hp, self.hp + self.max_hp * 0.12)
                        for k in range(3):
                            w.skill_fx.append([e.pos.copy(), 0.0, 70.0 + k * 45, (230, 20, 30), 0.45 + k * 0.1])
                        w.damage_texts.append([e.pos.copy() + vec2(0, -46), '처형!', (255, 40, 50), 1.2])
                        if hasattr(w, 'trigger_shake'):
                            w.trigger_shake(10, 0.3)
                        continue
                e.take_damage(self.damage * m, self)
                self.hp = min(self.max_hp, self.hp + 14.0 * st)
                self._sl_wound(e, wd)
                w.skill_fx.append([e.pos.copy(), 0.0, 44.0 + n * 18, (230, 70, 80), 0.25])
                if n == 2:
                    e.knockback_dir = d
                    e.knockback_speed = 650.0
                    e.knockback_until = now + 0.16
        if n == 2:
            w.damage_texts.append([self.pos.copy() + vec2(0, -40), '쪼개기', (255, 90, 100), 0.7])
        self.sl_n = (n + 1) % 3

    def _sl_tick(self, dt):
        w = self.world
        now = w.time
        prey = False
        for e in w.players:
            if not e.alive or e.team == self.team:
                continue
            if now < getattr(e, 'sl_prey_until', 0.0) and getattr(e, 'sl_wd_by', None) is self:
                prey = True
                if int(now * 4) != int((now - dt) * 4):
                    w.skill_fx.append([e.pos.copy(), 0.0, e.radius + 22, (255, 40, 50), 0.22])
            c = getattr(e, 'sl_wd', 0)
            if c and getattr(e, 'sl_wd_by', None) is self:
                if now - getattr(e, 'sl_wd_t', 0.0) > 6.0:
                    e.sl_wd = 0
                    continue
                if now >= getattr(e, 'sl_bleed_at', 0.0):
                    e.sl_bleed_at = now + 0.5
                    e.take_damage(self.damage * 0.03 * c, self)
                    w.skill_fx.append([e.pos.copy(), 0.0, 14.0 + c * 5, (190, 20, 30), 0.3])
        if self.vel.length_squared() > 900 and now >= getattr(self, 'knockback_until', 0.0) and now >= getattr(self, 'slide_until', 0.0):
            self.sl_mdir = self.vel.normalize()
        if getattr(self, 'sl_e_phase', 0) == 1 and now >= getattr(self, 'sl_ambush_until', 0.0):
            self.sl_e_phase = 0
            self.skill_e.ready_at = max(self.skill_e.ready_at, now + self.skill_e.cooldown * 0.6)
        m = 1.0
        if now < getattr(self, 'sl_ambush_until', 0.0):
            m *= 1.3
        if prey:
            m *= 1.2
        if now < getattr(self, 'sl_rage_until', 0.0):
            m *= 1.25
        self.speed = 210.0 * m

    def fire_unused(self):
        pass

''')
rep("        elif self.archetype == 'eclipse':\n            self.speed = 215",
    "        elif self.archetype == 'slasher':\n            self._sl_tick(dt)\n        elif self.archetype == 'eclipse':\n            self.speed = 215")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'eclipse':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'slasher':\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.alive = False\n"
    "            self._sl_swing(t, aim_dir)\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'eclipse':\n")
rep("        if self.hp <= 0:\n            # 샌즈: 마지막 회피",
    "        if self.hp <= 0:\n"
    "            if self.archetype == 'ragdoller' and not getattr(self, 'rg_faked', False):\n"
    "                self.rg_faked = True\n                self.hp = self.max_hp * 0.3\n                self.alive = True\n"
    "                self.bs_inv_until = max(getattr(self, 'bs_inv_until', 0.0), self.world.time + 1.7)\n"
    "                self.rg_spin_until = self.world.time + 1.6\n                self.rg_boom_at = self.world.time + 1.6\n"
    "                self.world.damage_texts.append([self.pos.copy() + vec2(0, -40), '...죽은 척', (230, 220, 210), 1.6])\n"
    "                return 0.0\n"
    "            if self.archetype == 'slasher' and not getattr(self, 'sl_revived', False):\n"
    "                self.sl_revived = True\n"
    "                self.hp = self.max_hp * 0.4\n"
    "                self.alive = True\n"
    "                self.bs_inv_until = max(getattr(self, 'bs_inv_until', 0.0), self.world.time + 1.2)\n"
    "                self.sl_rage_until = self.world.time + 5.0\n"
    "                for _e in self.world.players:\n"
    "                    if _e.alive and _e.team != self.team:\n"
    "                        self._sl_wound(_e, 3)\n"
    "                self.world.damage_texts.append([self.pos.copy() + vec2(0, -40), '아직 안 끝났어...', (255, 60, 70), 1.8])\n"
    "                for _k in range(3):\n                    self.world.skill_fx.append([self.pos.copy(), 0.0, 100.0 + _k * 70, (200, 20, 30), 0.6])\n"
    "                return 0.0\n"
    "            # 샌즈: 마지막 회피")
rep('        if self.alive and self.archetype == "eclipse":\n',
    '        if self.alive and self.archetype == "slasher":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            a = getattr(self, "_aim_d", None) or (self.vel.normalize() if self.vel.length_squared() > 1 else vec2(1, 0))\n'
    '            pp = vec2(-a.y, a.x)\n'
    '            pygame.draw.circle(surf, (26, 24, 30), (x, y), r)\n'
    '            pygame.draw.circle(surf, (110, 20, 28), (x, y), r, 3)\n'
    '            pygame.draw.circle(surf, (226, 226, 214), (x, y - 1), int(r * 0.62))\n'
    '            for sx in (-1, 1):\n'
    '                pygame.draw.circle(surf, (14, 12, 16), (x + sx * int(r * 0.24), y - int(r * 0.1)), max(2, int(r * 0.12)))\n'
    '            for k in range(3):\n'
    '                pygame.draw.line(surf, (190, 20, 30), (x - int(r * 0.4) + k * int(r * 0.2), y - int(r * 0.55)), (x - int(r * 0.2) + k * int(r * 0.2), y + int(r * 0.3)), 2)\n'
    '            _bx, _by = x + a.x * (r + 18), y + a.y * (r + 18)\n'
    '            pygame.draw.line(surf, (90, 60, 40), (x + a.x * r * 0.3, y + a.y * r * 0.3), (_bx, _by), 6)\n'
    '            _bl = [(_bx - pp.x * 7, _by - pp.y * 7), (_bx + pp.x * 7, _by + pp.y * 7), (_bx + a.x * 46 + pp.x * 14, _by + a.y * 46 + pp.y * 14), (_bx + a.x * 46 - pp.x * 7, _by + a.y * 46 - pp.y * 7)]\n'
    '            pygame.draw.polygon(surf, (190, 196, 204), _bl)\n'
    '            pygame.draw.polygon(surf, (120, 10, 20), _bl, 2)\n'
    '            _fx = getattr(self, "_sl_fx", None)\n'
    '            if _fx and _now - _fx[0] < 0.2:\n'
    '                _p = min(1.0, (_now - _fx[0]) / 0.14)\n'
    '                _b0 = math.atan2(_fx[1].y, _fx[1].x)\n'
    '                _a0, _a1 = (_b0 - 1.2, _b0 + 1.2) if _fx[2] != 1 else (_b0 + 1.2, _b0 - 1.2)\n'
    '                _R = r + (95 if _fx[2] == 2 else 70)\n'
    '                _pts = [(x + math.cos(_a0 + (_a1 - _a0) * _p * i / 10) * _R, y + math.sin(_a0 + (_a1 - _a0) * _p * i / 10) * _R) for i in range(11)]\n'
    '                pygame.draw.lines(surf, (240, 60, 70), False, _pts, 9 if _fx[2] == 2 else 6)\n'
    '            _ch = getattr(self, "_sl_chain", None)\n'
    '            if _ch and _now - _ch[0] < 0.35:\n'
    '                _tp = _ch[2].pos if _ch[2] is not None and _ch[2].alive else _ch[1]\n'
    '                pygame.draw.line(surf, (150, 150, 160), (x, y), (int(_tp.x), int(_tp.y)), 4)\n'
    '                for k in range(1, 8):\n'
    '                    pygame.draw.circle(surf, (210, 210, 220), (int(x + (_tp.x - x) * k / 8), int(y + (_tp.y - y) * k / 8)), 4)\n'
    '            if _now < getattr(self, "sl_rage_until", 0.0):\n'
    '                pygame.draw.circle(surf, (230, 30, 40), (x, y), r + 10 + int(3 * math.sin(_now * 20)), 3)\n'
    '        if self.alive and self.archetype == "eclipse":\n')


# ---- 슬래셔 추가: 도살 질주(대시) · 은신 중 자동 평타 금지 · 적 시점 완전 은신 ----
_n_t = src.count("'sukuna', 'magma')")
assert _n_t == 4, _n_t
src = src.replace("'sukuna', 'magma')", "'sukuna', 'magma', 'slasher')")
rep("        if _a == 'guardian' and int(now * 60) % 5 == 0:\n",
    "        if _a == 'slasher':\n"
    "            for e in w.players:\n"
    "                if e.alive and e.team != self.team and id(e) not in self.slide_hit and (e.pos - self.pos).length() < self.radius + e.radius + 34:\n"
    "                    self.slide_hit.add(id(e))\n"
    "                    e.take_damage(self.damage * 0.7, self)\n"
    "                    e.slow_until = max(getattr(e, 'slow_until', 0.0), now + 1.5)\n"
    "                    self._sl_wound(e, 1)\n"
    "                    w.skill_fx.append([e.pos.copy(), 0.0, 50.0, (230, 40, 50), 0.3])\n"
    "        if _a == 'guardian' and int(now * 60) % 5 == 0:\n")
rep("class World:\n",
    "def _bs_view_team(world):\n"
    "    cc = getattr(world, 'cam_control', None)\n"
    "    if cc is not None:\n"
    "        for p in world.players:\n"
    "            if getattr(p, 'control', None) == cc and getattr(p, 'is_human', False):\n"
    "                return p.team\n"
    "    h = getattr(world, 'human', None)\n"
    "    return getattr(h, 'team', 0)\n\n\nclass World:\n")
rep("    def draw(self, surf):\n        if self.alive and (self.world.time < getattr(self, \"bs_stealth_until\", 0.0) or (self.archetype == \"hitman\"",
    "    def draw(self, surf):\n"
    "        if self.alive and self.archetype == 'slasher' and self.world.time < getattr(self, 'bs_stealth_until', 0.0) and _bs_view_team(self.world) != self.team:\n"
    "            return\n"
    "        if self.alive and (self.world.time < getattr(self, \"bs_stealth_until\", 0.0) or (self.archetype == \"hitman\"")

# 방어: 첫 프레임에 아방가르드 Q 를 쓰면 bs_zones 가 아직 없어 터지던 문제
rep("            if a == 'avantgarde' and mode == 'q':\n                _ps = [z for z in w.bs_zones",
    "            if not hasattr(w, 'bs_zones'):\n                w.bs_zones = []\n            if a == 'avantgarde' and mode == 'q':\n                _ps = [z for z in w.bs_zones")


# ================= 35. 래그돌러 (날려 보내고 · 벽에 쾅 · 볼링 연쇄) =================
rep('    "slasher",\n]\nBRAWLER_SKILL_NAMES', '    "slasher",\n    "ragdoller",\n]\nBRAWLER_SKILL_NAMES')
rep('    "slasher": {"Q": "갈고리 사슬", "E": "그림자 걸음", "DASH": "도살 질주"},', '    "slasher": {"Q": "갈고리 사슬", "E": "그림자 걸음", "DASH": "도살 질주"},\n    "ragdoller": {"Q": "인간 포탄", "E": "인형 지뢰", "DASH": "털썩 구르기"},')
rep('    "slasher": "슬래셔",\n', '    "slasher": "슬래셔",\n    "ragdoller": "래그돌러",\n')
rep('    "slasher": "assassin",\n', '    "slasher": "assassin",\n    "ragdoller": "fighter",\n', count=2)
rep('    "slasher": (2000, 140, 0.5, 190, 210),', '    "slasher": (2000, 140, 0.5, 190, 210),\n    "ragdoller": (2400, 220, 0.5, 420, 215),')
rep('        elif self.archetype == "slasher":\n            self.max_hp = 2000\n',
    '        elif self.archetype == "ragdoller":\n            self.max_hp = 2400\n            self.speed = 215\n            self.damage = 220\n            self.fire_rate = 0.5\n            self.range = 420\n            self.bullet_speed = 900\n'
    '        elif self.archetype == "slasher":\n            self.max_hp = 2000\n')
rep('        if self.archetype == "slasher":\n            self.skill_q = Skill(8.0)',
    '        if self.archetype == "ragdoller":\n            self.skill_q = Skill(9.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(7.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "slasher":\n            self.skill_q = Skill(8.0)')
rep("        if a == 'slasher':\n            if not self.can_use(t):\n",
    "        if a == 'ragdoller':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "            user._aim_d = d\n"
    "            if mode == 'q':\n"
    "                user.rg_q_until = w.time + 1.15\n                user.rg_q_dir = d\n                user.rg_q_bounces = 0\n                user.rg_q_last = user.pos.copy()\n                user.rg_q_t0 = w.time\n                user.rg_q_hit = set()\n"
    "                user.bs_inv_until = max(getattr(user, 'bs_inv_until', 0.0), w.time + 1.2)\n"
    "                user.rg_spin_until = w.time + 1.15\n"
    "                w.skill_fx.append([user.pos.copy(), 0.0, 60.0, (240, 200, 170), 0.3])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '인간 포탄!', (255, 220, 190), 0.9])\n"
    "            else:\n"
    "                _dl = getattr(user, 'rg_dolls', None)\n"
    "                if _dl is None:\n                    _dl = user.rg_dolls = []\n"
    "                while len(_dl) >= 3:\n                    _dl.pop(0)\n"
    "                _pp = user.pos + d * 170.0\n"
    "                if w.grid.blocked(int(_pp.x // TILE), int(_pp.y // TILE)):\n                    _pp = user.pos.copy()\n"
    "                _dl.append([_pp, w.time])\n"
    "                self.ready_at = t + (self.cooldown if len(_dl) >= 3 else 1.6)\n"
    "                w.skill_fx.append([_pp.copy(), 0.0, 40.0, (255, 210, 170), 0.3])\n"
    "                w.damage_texts.append([_pp.copy() + vec2(0, -30), '인형 지뢰', (255, 190, 200), 0.8])\n"
    "            return\n"
    "        if a == 'slasher':\n            if not self.can_use(t):\n")
rep("    def _sl_wound(self, e, n):\n", r'''    def _rg_launch(self, e, d, speed, dur):
        w = self.world
        now = w.time
        e.knockback_dir = d
        e.knockback_speed = speed
        e.knockback_until = now + dur
        e.rg_by = self
        e.rg_until = now + dur
        e.rg_start = now
        e.rg_speed = speed
        e.rg_dir = d
        e.rg_last = e.pos.copy()
        e.rg_slammed = False
        e.rg_hit = set()

    def _rg_tick(self, dt):
        w = self.world
        now = w.time
        if getattr(self, 'rg_land_at', 0.0) and now >= self.rg_land_at:
            self.rg_land_at = 0.0
            for k in range(3):
                w.skill_fx.append([self.pos.copy(), 0.0, 70.0 + k * 55, (255, 210, 170), 0.35 + k * 0.08])
            w.damage_texts.append([self.pos.copy() + vec2(0, -44), '쿵!', (255, 230, 190), 0.8])
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(9, 0.25)
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                    rel = e.pos - self.pos
                    L = rel.length()
                    if L < 200 + e.radius:
                        e.take_damage(self.damage * 2.0, self)
                        self._rg_launch(e, rel.normalize() if L > 1 else vec2(1, 0), 950.0, 0.3)
        if now < getattr(self, 'rg_q_until', 0.0):
            _qd = self.rg_q_dir
            self.knockback_dir = _qd
            self.knockback_speed = 1400.0
            self.knockback_until = now + 0.1
            _mv = (self.pos - self.rg_q_last).length()
            self.rg_q_last = self.pos.copy()
            if int(now * 40) != int((now - dt) * 40):
                w.skill_fx.append([self.pos.copy(), 0.0, self.radius * 0.9, (255, 220, 190), 0.2])
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe' and id(e) not in self.rg_q_hit and (e.pos - self.pos).length() < self.radius + e.radius + 10:
                    self.rg_q_hit.add(id(e))
                    e.take_damage(self.damage * 0.9, self)
                    _sd = vec2(-_qd.y, _qd.x)
                    if _sd.dot(e.pos - self.pos) < 0:
                        _sd = _sd * -1
                    self._rg_launch(e, (_sd * 0.8 + _qd * 0.5).normalize(), 900.0, 0.3)
                    w.damage_texts.append([e.pos.copy() + vec2(0, -34), '쿵!', (255, 220, 160), 0.7])
            if now - self.rg_q_t0 > 0.06 and _mv < 1400.0 * dt * 0.3:
                _px, _py = self.pos.x, self.pos.y
                _rr = self.radius + 14
                _nx = w.grid.blocked(int((_px + (_rr if _qd.x > 0 else -_rr)) // TILE), int(_py // TILE))
                _ny = w.grid.blocked(int(_px // TILE), int((_py + (_rr if _qd.y > 0 else -_rr)) // TILE))
                if _nx or not _ny:
                    _qd = vec2(-_qd.x, _qd.y)
                if _ny or (not _nx and not _ny):
                    _qd = vec2(_qd.x, -_qd.y)
                self.rg_q_dir = _qd.normalize() if _qd.length_squared() > 0 else vec2(1, 0)
                self.rg_q_bounces += 1
                self.rg_q_t0 = now
                self.rg_q_hit = set()
                for k in range(2):
                    w.skill_fx.append([self.pos.copy(), 0.0, 60.0 + k * 40, (255, 235, 200), 0.3])
                w.damage_texts.append([self.pos.copy() + vec2(0, -40), '통통!', (255, 230, 170), 0.6])
                if hasattr(w, 'trigger_shake'):
                    w.trigger_shake(5, 0.15)
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                        rel = e.pos - self.pos
                        L = rel.length()
                        if L < 140 + e.radius:
                            e.take_damage(self.damage * 0.8, self)
                            self._rg_launch(e, rel.normalize() if L > 1 else vec2(1, 0), 900.0, 0.28)
                if self.rg_q_bounces >= 3:
                    self.rg_q_until = now
                    self.rg_land_at = now
            if now >= self.rg_q_until and getattr(self, 'rg_q_until', 0.0) > 0.0:
                self.rg_q_until = 0.0
                self.rg_land_at = now
        _dl = getattr(self, 'rg_dolls', None)
        if _dl:
            for _d in list(_dl):
                _boom = now - _d[1] > 12.0
                if not _boom:
                    for e in w.players:
                        if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - _d[0]).length() < 55 + e.radius:
                            _boom = True
                            break
                if _boom:
                    _dl.remove(_d)
                    for k in range(3):
                        w.skill_fx.append([_d[0].copy(), 0.0, 60.0 + k * 45, (255, 200, 200), 0.35 + k * 0.08])
                    w.damage_texts.append([_d[0].copy() + vec2(0, -34), '펑!', (255, 170, 190), 0.8])
                    if hasattr(w, 'trigger_shake'):
                        w.trigger_shake(6, 0.2)
                    for e in w.players:
                        if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                            rel = e.pos - _d[0]
                            L = rel.length()
                            if L < 170 + e.radius:
                                e.take_damage(self.damage * 1.2, self)
                                self._rg_launch(e, rel.normalize() if L > 1 else vec2(1, 0), 1150.0, 0.34)
        if getattr(self, 'rg_boom_at', 0.0) and now >= self.rg_boom_at:
            self.rg_boom_at = 0.0
            for k in range(4):
                w.skill_fx.append([self.pos.copy(), 0.0, 80.0 + k * 55, (255, 230, 200), 0.4 + k * 0.08])
            w.damage_texts.append([self.pos.copy() + vec2(0, -46), '짜잔!', (255, 240, 170), 1.2])
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(12, 0.35)
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                    rel = e.pos - self.pos
                    L = rel.length()
                    if L < 330 + e.radius:
                        e.take_damage(self.damage * 1.8, self)
                        self._rg_launch(e, rel.normalize() if L > 1 else vec2(1, 0), 1400.0, 0.4)
        for e in w.players:
            if not e.alive or e.team == self.team:
                continue
            if now < getattr(e, 'rg_until', 0.0) and getattr(e, 'rg_by', None) is self:
                moved = (e.pos - e.rg_last).length()
                e.rg_last = e.pos.copy()
                if int(now * 30) != int((now - dt) * 30):
                    w.skill_fx.append([e.pos.copy(), 0.0, e.radius * 0.8, (255, 220, 190), 0.18])
                if not e.rg_slammed and now - e.rg_start > 0.06 and moved < e.rg_speed * dt * 0.25:
                    e.rg_slammed = True
                    e.rg_until = 0.0
                    e.take_damage(self.damage * 2.0, self)
                    e.frozen_until = max(getattr(e, 'frozen_until', 0.0), now + 0.6)
                    e.knockback_dir = e.rg_dir * -1
                    e.knockback_speed = 450.0
                    e.knockback_until = now + 0.14
                    for k in range(2):
                        w.skill_fx.append([e.pos.copy(), 0.0, 50.0 + k * 35, (255, 240, 200), 0.3])
                    w.damage_texts.append([e.pos.copy() + vec2(0, -40), '쾅!', (255, 230, 120), 0.9])
                    if hasattr(w, 'trigger_shake'):
                        w.trigger_shake(7, 0.2)
                    continue
                for f in w.players:
                    if f is e or not f.alive or f.team == self.team or f.archetype == 'heist_safe' or id(f) in e.rg_hit:
                        continue
                    if (f.pos - e.pos).length() < e.radius + f.radius + 6:
                        e.rg_hit.add(id(f))
                        f.take_damage(self.damage * 0.7, self)
                        self._rg_launch(f, e.rg_dir, 1000.0, 0.26)
                        f.rg_hit.add(id(e))
                        w.skill_fx.append([f.pos.copy(), 0.0, 60.0, (255, 200, 150), 0.3])
                        w.damage_texts.append([f.pos.copy() + vec2(0, -36), '볼링!', (255, 200, 120), 0.8])

    def _sl_wound(self, e, n):
''')
rep("        elif self.archetype == 'slasher':\n            self._sl_tick(dt)\n",
    "        elif self.archetype == 'ragdoller':\n            self._rg_tick(dt)\n        elif self.archetype == 'slasher':\n            self._sl_tick(dt)\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'slasher':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'ragdoller':\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.color_override = (236, 196, 160)\n                _b.rg_doll = True\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'slasher':\n")
rep("                # === 스파이더맨 거미줄 적중 효과 ===\n",
    "                if getattr(self, 'rg_doll', False) and self.owner is not None and self.owner.alive and hasattr(self.owner, '_rg_launch'):\n"
    "                    _rd = self.vel.normalize() if self.vel.length_squared() > 0 else vec2(1, 0)\n"
    "                    self.owner._rg_launch(p, _rd, 380.0, 0.14)\n"
    "                # === 스파이더맨 거미줄 적중 효과 ===\n")
rep('        if self.alive and self.archetype == "slasher":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n',
    '        if self.alive and self.archetype == "ragdoller":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            _v = self.vel if self.vel.length_squared() > 1 else vec2(0, 0)\n'
    '            _sp = _now < getattr(self, "rg_spin_until", 0.0)\n'
    '            for _dd in getattr(self, "rg_dolls", []):\n'
    '                _dx, _dy = int(_dd[0].x), int(_dd[0].y)\n'
    '                pygame.draw.circle(surf, (255, 150, 170), (_dx, _dy), 55 + int(4 * math.sin(_now * 6)), 1)\n'
    '                pygame.draw.circle(surf, (214, 170, 132), (_dx, _dy), 13)\n'
    '                pygame.draw.circle(surf, (214, 170, 132), (_dx - 9, _dy - 11), 6)\n'
    '                pygame.draw.circle(surf, (214, 170, 132), (_dx + 9, _dy - 11), 6)\n'
    '                pygame.draw.line(surf, (40, 30, 30), (_dx - 6, _dy - 4), (_dx - 2, _dy), 2)\n'
    '                pygame.draw.line(surf, (40, 30, 30), (_dx - 2, _dy - 4), (_dx - 6, _dy), 2)\n'
    '                pygame.draw.line(surf, (40, 30, 30), (_dx + 2, _dy - 4), (_dx + 6, _dy), 2)\n'
    '                pygame.draw.line(surf, (40, 30, 30), (_dx + 6, _dy - 4), (_dx + 2, _dy), 2)\n'
    '            for k in range(4):\n'
    '                _ang = (k * 1.57 + 0.78) + (_now * 18 if _sp else 0.0) + 0.5 * math.sin(_now * 6 + k * 1.7)\n'
    '                _ex = x + math.cos(_ang) * (r + 14) - _v.x * 0.05\n'
    '                _ey = y + math.sin(_ang) * (r + 14) - _v.y * 0.05\n'
    '                pygame.draw.line(surf, (200, 150, 120), (x, y), (int(_ex), int(_ey)), 7)\n'
    '                pygame.draw.circle(surf, (225, 175, 140), (int(_ex), int(_ey)), 6)\n'
    '            pygame.draw.circle(surf, (214, 170, 132), (x, y), r)\n'
    '            pygame.draw.circle(surf, (120, 80, 60), (x, y), r, 3)\n'
    '            pygame.draw.rect(surf, (200, 90, 110), (x - int(r * 0.7), y + int(r * 0.15), int(r * 0.55), int(r * 0.5)))\n'
    '            pygame.draw.line(surf, (90, 60, 50), (x, y - r), (x, y + r), 2)\n'
    '            for sx in (-1, 1):\n'
    '                _cx, _cy = x + sx * int(r * 0.34), y - int(r * 0.2)\n'
    '                pygame.draw.line(surf, (40, 30, 30), (_cx - 4, _cy - 4), (_cx + 4, _cy + 4), 3)\n'
    '                pygame.draw.line(surf, (40, 30, 30), (_cx - 4, _cy + 4), (_cx + 4, _cy - 4), 3)\n'
    '            _mp = [(x - int(r * 0.4) + i * int(r * 0.2), y + int(r * 0.32) + (3 if i % 2 else -3)) for i in range(5)]\n'
    '            pygame.draw.lines(surf, (60, 40, 40), False, _mp, 2)\n'
    '        if self.alive and self.archetype == "slasher":\n            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n')


# 슬래셔·래그돌러 무적: 게임 기본의 invulnerable_until 은 어디서도 읽히지 않아서 따로 만든 bs_inv_until 을 피해 처리 맨 앞에서 확인
rep("    def take_damage(self, dmg, attacker):\n        if dmg > 0 and attacker is not None and attacker is not self and getattr(attacker, 'team', None) != self.team:\n            self._bs_hit_t",
    "    def take_damage(self, dmg, attacker):\n        if self.world.time < getattr(self, 'bs_inv_until', 0.0):\n            return 0.0\n        if dmg > 0 and attacker is not None and attacker is not self and getattr(attacker, 'team', None) != self.team:\n            self._bs_hit_t")


# ================= 36. 논브레스 (숨 게이지 · 오블리주 희생 · 고음 샤우트) =================
rep('    "ragdoller",\n]\nBRAWLER_SKILL_NAMES', '    "ragdoller",\n    "nonbreath",\n]\nBRAWLER_SKILL_NAMES')
rep('    "ragdoller": {"Q": "인간 포탄", "E": "인형 지뢰", "DASH": "털썩 구르기"},', '    "ragdoller": {"Q": "인간 포탄", "E": "인형 지뢰", "DASH": "털썩 구르기"},\n    "nonbreath": {"Q": "오블리주", "E": "고음 샤우트", "DASH": "숨 고르기"},')
rep('    "ragdoller": "래그돌러",\n', '    "ragdoller": "래그돌러",\n    "nonbreath": "논브레스",\n')
rep('    "ragdoller": "fighter",\n', '    "ragdoller": "fighter",\n    "nonbreath": "fighter",\n', count=2)
rep('    "ragdoller": (2400, 220, 0.5, 420, 215),', '    "ragdoller": (2400, 220, 0.5, 420, 215),\n    "nonbreath": (2200, 110, 0.3, 400, 230),')
rep('        elif self.archetype == "ragdoller":\n            self.max_hp = 2400\n',
    '        elif self.archetype == "nonbreath":\n            self.max_hp = 2200\n            self.speed = 230\n            self.damage = 110\n            self.fire_rate = 0.3\n            self.range = 400\n            self.bullet_speed = 950\n'
    '        elif self.archetype == "ragdoller":\n            self.max_hp = 2400\n')
rep('        if self.archetype == "ragdoller":\n            self.skill_q = Skill(9.0)',
    '        if self.archetype == "nonbreath":\n            self.skill_q = Skill(10.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(7.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "ragdoller":\n            self.skill_q = Skill(9.0)')
rep("        if a == 'ragdoller':\n            if not self.can_use(t):\n",
    "        if a == 'nonbreath':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "            user._aim_d = d\n"
    "            if not hasattr(user, 'nb_breath'):\n                user.nb_breath = 100.0\n"
    "            if mode == 'q':\n"
    "                _cost = max(0.0, min(user.max_hp * 0.15, user.hp - 1.0))\n"
    "                user.hp -= _cost\n"
    "                user.nb_breath = 100.0\n                user.nb_suf_until = 0.0\n                user.nb_hi_until = w.time + 3.5\n"
    "                for e in w.players:\n"
    "                    if not e.alive or e.archetype == 'heist_safe':\n                        continue\n"
    "                    rel = e.pos - user.pos\n                    L = rel.length()\n"
    "                    if e.team != user.team:\n"
    "                        if L < 360 + e.radius:\n"
    "                            e.take_damage(user.damage * 2.2 + _cost * 1.5, user)\n"
    "                            e.knockback_dir = rel.normalize() if L > 1 else vec2(1, 0)\n                            e.knockback_speed = 800.0\n                            e.knockback_until = w.time + 0.25\n"
    "                    elif e is not user and L < 420:\n"
    "                        e.hp = min(e.max_hp, e.hp + _cost * 1.2)\n"
    "                        w.damage_texts.append([e.pos.copy() + vec2(0, -34), '+%d' % int(_cost * 1.2), (150, 255, 190), 0.8])\n"
    "                for k in range(4):\n                    w.skill_fx.append([user.pos.copy(), 0.0, 90.0 + k * 70, (190, 235, 255), 0.4 + k * 0.08])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -46), '오블리주...', (200, 235, 255), 1.0])\n"
    "                if hasattr(w, 'trigger_shake'):\n                    w.trigger_shake(8, 0.25)\n"
    "            else:\n"
    "                user.nb_chg_until = w.time + 0.9\n                user.nb_chg_dir = d\n                user.nb_chg_breath = user.nb_breath\n                user.nb_chg_done = False\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -40), '...(숨 참는 중)', (200, 220, 255), 0.9])\n"
    "            return\n"
    "        if a == 'ragdoller':\n            if not self.can_use(t):\n")
rep("    def _sl_wound(self, e, n):\n", r'''    def _nb_tick(self, dt):
        w = self.world
        now = w.time
        if not hasattr(self, 'nb_breath'):
            self.nb_breath = 100.0
        if not hasattr(self, 'nb_base_speed'):
            self.nb_base_speed = self.speed
            self.nb_suf_until = 0.0
            self.nb_hi_until = 0.0
            self.nb_chg_until = 0.0
            self.nb_chg_done = True
            self.nb_last_fire = -9.0
            self.nb_suf_flag = False
        suf = now < self.nb_suf_until
        chg = now < self.nb_chg_until
        if self.nb_suf_flag and not suf:
            self.nb_suf_flag = False
            self.nb_breath = 40.0
            w.damage_texts.append([self.pos.copy() + vec2(0, -40), '후...', (200, 235, 255), 0.7])
        if not suf and not chg and now - self.nb_last_fire > 0.5:
            self.nb_breath = min(100.0, self.nb_breath + 30.0 * dt)
        self.speed = self.nb_base_speed * (0.5 if suf else (0.3 if chg else 1.0))
        if not self.nb_chg_done and not chg:
            self.nb_chg_done = True
            d = self.nb_chg_dir
            pw = 0.6 + self.nb_chg_breath / 100.0 * 0.8
            dm = self.damage * 6.0 * pw * (1.3 if self.hp < self.max_hp * 0.35 else 1.0)
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                    rel = e.pos - self.pos
                    al = rel.dot(d)
                    pr = abs(rel.x * d.y - rel.y * d.x)
                    if 0 < al < 760 and pr < 80 + e.radius:
                        e.take_damage(dm, self)
                        e.knockback_dir = d
                        e.knockback_speed = 950.0
                        e.knockback_until = now + 0.25
            for k in range(9):
                w.skill_fx.append([self.pos + d * (k * 85 + 40), 0.0, 45.0 + k * 7, (190, 240, 255), 0.35])
            w.damage_texts.append([self.pos.copy() + vec2(0, -44), '아————!', (220, 245, 255), 1.0])
            if hasattr(w, 'trigger_shake'):
                w.trigger_shake(11, 0.3)
            self.nb_breath = 0.0
            self.nb_suf_until = now + 1.0
            self.nb_suf_flag = True

    def _sl_wound(self, e, n):
''')
rep("        elif self.archetype == 'ragdoller':\n            self._rg_tick(dt)\n",
    "        elif self.archetype == 'nonbreath':\n            self._nb_tick(dt)\n        elif self.archetype == 'ragdoller':\n            self._rg_tick(dt)\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'ragdoller':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'nonbreath' and hasattr(self, 'nb_breath'):\n"
    "            _now = self.world.time\n"
    "            if _now < self.nb_suf_until or _now < self.nb_chg_until:\n"
    "                for _b in self.world.bullets[_nb0:]:\n                    _b.alive = False\n"
    "            else:\n"
    "                _hi = _now < self.nb_hi_until\n"
    "                for _b in self.world.bullets[_nb0:]:\n"
    "                    if self.nb_breath >= 60 or _hi:\n                        _b.damage *= 1.35\n                        _b.color_override = (255, 240, 170)\n"
    "                    else:\n                        _b.color_override = (170, 230, 255)\n"
    "                    if self.hp < self.max_hp * 0.35:\n                        _b.damage *= 1.25\n"
    "                    _b.pierce = bool(self.nb_breath >= 60 or _hi)\n"
    "                    _b.radius = 9\n"
    "                _bl = list(self.world.bullets[_nb0:])\n"
    "                for _b in _bl[:1]:\n"
    "                    for _sg in (-0.2, 0.2):\n"
    "                        _c, _s = math.cos(_sg), math.sin(_sg)\n"
    "                        _v2 = vec2(_b.vel.x * _c - _b.vel.y * _s, _b.vel.x * _s + _b.vel.y * _c)\n"
    "                        _nbu = Bullet(self, _b.pos.copy(), _v2, _b.damage * 0.4, radius=6, life=_b.life, max_dist=_b.max_dist)\n"
    "                        _nbu.color_override = _b.color_override\n"
    "                        _nbu.pierce = _b.pierce\n"
    "                        self.world.bullets.append(_nbu)\n"
    "                self.nb_last_fire = _now\n"
    "                if not _hi:\n                    self.nb_breath -= 4.0\n"
    "                if self.nb_breath <= 0:\n"
    "                    self.nb_breath = 0.0\n                    self.nb_suf_until = _now + 1.5\n                    self.nb_suf_flag = True\n"
    "                    self.world.damage_texts.append([self.pos.copy() + vec2(0, -40), '헉... 숨이...', (160, 190, 255), 0.9])\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'ragdoller':\n")
rep('        if self.alive and self.archetype == "ragdoller":\n',
    '        if self.alive and self.archetype == "nonbreath":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            _br = getattr(self, "nb_breath", 100.0)\n'
    '            _suf = _now < getattr(self, "nb_suf_until", 0.0)\n'
    '            _chg = _now < getattr(self, "nb_chg_until", 0.0)\n'
    '            _hi = _now < getattr(self, "nb_hi_until", 0.0)\n'
    '            for sx in (-1, 1):\n'
    '                _tx = x + sx * (r + 6)\n'
    '                _pts = [(x + sx * int(r * 0.6), y - int(r * 0.4))]\n'
    '                for k in range(1, 6):\n'
    '                    _pts.append((_tx + sx * k * 3 + int(5 * math.sin(_now * 4 + k + sx)), y - int(r * 0.4) + k * int(r * 0.45)))\n'
    '                pygame.draw.lines(surf, (150, 120, 230) if not _suf else (110, 120, 190), False, _pts, 6)\n'
    '            pygame.draw.circle(surf, (236, 238, 250) if not _suf else (170, 190, 235), (x, y), r)\n'
    '            pygame.draw.circle(surf, (110, 90, 190), (x, y), r, 3)\n'
    '            pygame.draw.arc(surf, (60, 60, 90), (x - r - 9, y - r - 9, 2 * r + 18, 2 * r + 18), 0, 6.283, 4)\n'
    '            if _br > 0:\n'
    '                pygame.draw.arc(surf, (255, 235, 140) if (_hi or _br >= 60) else (140, 220, 255), (x - r - 9, y - r - 9, 2 * r + 18, 2 * r + 18), 1.5708, 1.5708 + 6.283 * _br / 100.0, 4)\n'
    '            pygame.draw.line(surf, (90, 80, 160), (x - r, y - int(r * 0.15)), (x + r, y - int(r * 0.15)), 4)\n'
    '            pygame.draw.circle(surf, (90, 80, 160), (x - r, y - int(r * 0.15)), 7)\n'
    '            pygame.draw.circle(surf, (90, 80, 160), (x + r, y - int(r * 0.15)), 7)\n'
    '            for sx in (-1, 1):\n'
    '                _cx, _cy = x + sx * int(r * 0.34), y + int(r * 0.1)\n'
    '                if _suf:\n'
    '                    pygame.draw.line(surf, (50, 40, 90), (_cx - 4, _cy - 4), (_cx + 4, _cy + 4), 3)\n'
    '                    pygame.draw.line(surf, (50, 40, 90), (_cx - 4, _cy + 4), (_cx + 4, _cy - 4), 3)\n'
    '                else:\n'
    '                    pygame.draw.line(surf, (50, 40, 90), (_cx - 5, _cy), (_cx + 5, _cy), 3)\n'
    '            if _chg:\n'
    '                pygame.draw.circle(surf, (255, 255, 255), (x, y + int(r * 0.45)), 6)\n'
    '                _ch = 1.0 - max(0.0, (self.nb_chg_until - _now)) / 0.9\n'
    '                pygame.draw.circle(surf, (190, 240, 255), (x, y), int(r + 20 + 50 * (1.0 - _ch)), 2)\n'
    '            elif _suf:\n'
    '                pygame.draw.line(surf, (80, 60, 120), (x - 8, y + int(r * 0.45)), (x + 8, y + int(r * 0.45)), 3)\n'
    '            else:\n'
    '                pygame.draw.circle(surf, (210, 90, 130), (x, y + int(r * 0.45)), 4)\n'
    '        if self.alive and self.archetype == "ragdoller":\n')


# ================= 37. 비빔면 (매운맛 누적 · 비벼비벼 소스 장판 · 후루룩 끌어당기기) =================
rep('    "nonbreath",\n]\nBRAWLER_SKILL_NAMES', '    "nonbreath",\n    "bibimmyeon",\n]\nBRAWLER_SKILL_NAMES')
rep('    "nonbreath": {"Q": "오블리주", "E": "고음 샤우트", "DASH": "숨 고르기"},', '    "nonbreath": {"Q": "오블리주", "E": "고음 샤우트", "DASH": "숨 고르기"},\n    "bibimmyeon": {"Q": "비벼비벼", "E": "후루룩", "DASH": "찬물 헹굼"},')
rep('    "nonbreath": "논브레스",\n', '    "nonbreath": "논브레스",\n    "bibimmyeon": "비빔면",\n')
rep('    "nonbreath": "fighter",\n', '    "nonbreath": "fighter",\n    "bibimmyeon": "fighter",\n', count=2)
rep('    "nonbreath": (2200, 110, 0.3, 400, 230),', '    "nonbreath": (2200, 110, 0.3, 400, 230),\n    "bibimmyeon": (2300, 130, 0.4, 340, 225),')
rep('        elif self.archetype == "nonbreath":\n            self.max_hp = 2200\n',
    '        elif self.archetype == "bibimmyeon":\n            self.max_hp = 2300\n            self.speed = 225\n            self.damage = 130\n            self.fire_rate = 0.4\n            self.range = 340\n            self.bullet_speed = 800\n'
    '        elif self.archetype == "nonbreath":\n            self.max_hp = 2200\n')
rep('        if self.archetype == "nonbreath":\n            self.skill_q = Skill(10.0)',
    '        if self.archetype == "bibimmyeon":\n            self.skill_q = Skill(9.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(6.5)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "nonbreath":\n            self.skill_q = Skill(10.0)')
rep("        if a == 'nonbreath':\n            if not self.can_use(t):\n",
    "        if a == 'bibimmyeon':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "            user._aim_d = d\n"
    "            if mode == 'q':\n"
    "                _pp = user.pos + d * 260.0\n"
    "                if w.grid.blocked(int(_pp.x // TILE), int(_pp.y // TILE)):\n                    _pp = user.pos.copy()\n"
    "                _zl = getattr(user, 'bm_zones', None)\n"
    "                if _zl is None:\n                    _zl = user.bm_zones = []\n"
    "                _zl.append([_pp, w.time + 4.0, w.time])\n"
    "                for k in range(3):\n                    w.skill_fx.append([_pp.copy(), 0.0, 70.0 + k * 50, (230, 70, 40), 0.4])\n"
    "                w.damage_texts.append([_pp.copy() + vec2(0, -40), '비벼비벼!', (255, 140, 90), 0.9])\n"
    "            else:\n"
    "                _best = None\n"
    "                for e in w.players:\n"
    "                    if e.alive and e.team != user.team and e.archetype != 'heist_safe':\n"
    "                        rel = e.pos - user.pos\n                        al = rel.dot(d)\n                        pr = abs(rel.x * d.y - rel.y * d.x)\n"
    "                        if 0 < al < 540 and pr < 60 + e.radius and (_best is None or al < _best[0]):\n                            _best = (al, e)\n"
    "                for k in range(7):\n                    w.skill_fx.append([user.pos + d * (k * 75 + 30), 0.0, 22.0, (255, 225, 150), 0.25])\n"
    "                if _best is not None:\n"
    "                    e = _best[1]\n"
    "                    e.take_damage(user.damage * 1.5, user)\n"
    "                    _tw = user.pos - e.pos\n"
    "                    e.knockback_dir = _tw.normalize() if _tw.length_squared() > 1 else vec2(1, 0)\n                    e.knockback_speed = 1100.0\n                    e.knockback_until = w.time + 0.25\n"
    "                    user._bm_spice(e, 2)\n"
    "                    _rc = getattr(user, 'bm_sp', {}).get(id(e))\n"
    "                    if _rc and _rc[1] >= 3:\n"
    "                        e.take_damage(user.damage * 0.5 * _rc[1], user)\n                        _rc[1] = 0\n"
    "                        w.skill_fx.append([e.pos.copy(), 0.0, 80.0, (255, 120, 60), 0.35])\n"
    "                        w.damage_texts.append([e.pos.copy() + vec2(0, -50), '면치기!!', (255, 200, 90), 0.9])\n"
    "                    user.hp = min(user.max_hp, user.hp + user.max_hp * 0.06)\n"
    "                    w.damage_texts.append([user.pos.copy() + vec2(0, -44), '후루룩!', (255, 235, 170), 0.9])\n"
    "                else:\n"
    "                    self.ready_at = t + self.cooldown * 0.4\n"
    "            return\n"
    "        if a == 'nonbreath':\n            if not self.can_use(t):\n")
rep("    def _sl_wound(self, e, n):\n", r'''    def _bm_spice(self, e, n):
        w = self.world
        sp = getattr(self, 'bm_sp', None)
        if sp is None:
            sp = self.bm_sp = {}
        rec = sp.get(id(e))
        if rec is None:
            rec = sp[id(e)] = [e, 0, 0.0, w.time + 0.5]
        rec[1] = min(5, rec[1] + n)
        rec[2] = w.time + 4.0
        w.damage_texts.append([e.pos.copy() + vec2(0, -30), '매워 x%d' % rec[1], (255, 110, 70), 0.6])

    def _bm_tick(self, dt):
        w = self.world
        now = w.time
        if not hasattr(self, 'bm_base'):
            self.bm_base = self.speed
        _inz = any((z[0] - self.pos).length() < 190 for z in getattr(self, 'bm_zones', []))
        _rage = self.hp < self.max_hp * 0.35
        self.speed = self.bm_base * (1.25 if _inz else 1.0) * (1.2 if _rage else 1.0)
        if _inz:
            self.hp = min(self.max_hp, self.hp + self.max_hp * 0.03 * dt)
        for z in list(getattr(self, 'bm_zones', [])):
            if now >= z[1]:
                self.bm_zones.remove(z)
                for k in range(3):
                    w.skill_fx.append([z[0].copy(), 0.0, 80.0 + k * 45, (255, 235, 150), 0.4])
                w.damage_texts.append([z[0].copy() + vec2(0, -40), '달걀 폭발!', (255, 235, 150), 0.9])
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                        rel = e.pos - z[0]
                        L = rel.length()
                        if L < 200 + e.radius:
                            e.take_damage(self.damage * 1.2, self)
                            e.knockback_dir = rel.normalize() if L > 1 else vec2(1, 0)
                            e.knockback_speed = 900.0
                            e.knockback_until = now + 0.25
                continue
            if int(now * 2) != int((now - dt) * 2):
                for e in w.players:
                    if e.alive and e.team != self.team and e.archetype != 'heist_safe' and (e.pos - z[0]).length() < 190 + e.radius:
                        e.take_damage(self.damage * 0.3, self)
                        self._bm_spice(e, 1)
        sp = getattr(self, 'bm_sp', None)
        if sp:
            for k, rec in list(sp.items()):
                e = rec[0]
                if not e.alive or now >= rec[2]:
                    del sp[k]
                    continue
                if now >= rec[3]:
                    rec[3] = now + 0.5
                    e.take_damage(self.damage * 0.08 * rec[1], self)
                if rec[1] >= 5:
                    rec[1] = 0
                    e.take_damage(self.damage * 1.6, self)
                    for kk in range(2):
                        w.skill_fx.append([e.pos.copy(), 0.0, 70.0 + kk * 40, (255, 90, 40), 0.35])
                    w.damage_texts.append([e.pos.copy() + vec2(0, -44), '으악 매워!!', (255, 80, 50), 1.0])
                    for f in w.players:
                        if f.alive and f.team != self.team and f is not e and f.archetype != 'heist_safe' and (f.pos - e.pos).length() < 160:
                            f.take_damage(self.damage * 0.8, self)
                    if hasattr(w, 'trigger_shake'):
                        w.trigger_shake(6, 0.2)

    def _sl_wound(self, e, n):
''')
rep("        elif self.archetype == 'nonbreath':\n            self._nb_tick(dt)\n",
    "        elif self.archetype == 'bibimmyeon':\n            self._bm_tick(dt)\n        elif self.archetype == 'nonbreath':\n            self._nb_tick(dt)\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'nonbreath' and hasattr(self, 'nb_breath'):\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'bibimmyeon':\n"
    "            for _b in self.world.bullets[_nb0:]:\n                _b.color_override = (230, 70, 40)\n                _b.radius = 10\n                _b.bm_glob = True\n"
    "            self.bm_shots = getattr(self, 'bm_shots', 0) + 1\n"
    "            if self.bm_shots % 5 == 0:\n"
    "                for _b in self.world.bullets[_nb0:]:\n                    _b.color_override = (140, 230, 90)\n                    _b.radius = 16\n                    _b.damage *= 1.6\n                    _b.pierce = True\n                    _b.bm_n = 2\n"
    "                self.world.damage_texts.append([self.pos.copy() + vec2(0, -40), '와사비 한 방!', (150, 240, 100), 0.7])\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'nonbreath' and hasattr(self, 'nb_breath'):\n")
rep("                # === 스파이더맨 거미줄 적중 효과 ===\n",
    "                if getattr(self, 'bm_glob', False) and self.owner is not None and self.owner.alive and hasattr(self.owner, '_bm_spice'):\n"
    "                    self.owner._bm_spice(p, getattr(self, 'bm_n', 1))\n"
    "                # === 스파이더맨 거미줄 적중 효과 ===\n")
rep('        if self.alive and self.archetype == "nonbreath":\n',
    '        if self.alive and self.archetype == "bibimmyeon":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            for _z in getattr(self, "bm_zones", []):\n'
    '                _zx, _zy = int(_z[0].x), int(_z[0].y)\n'
    '                pygame.draw.circle(surf, (200, 50, 30), (_zx, _zy), 190, 3)\n'
    '                for k in range(6):\n'
    '                    _a = k * 1.047 + _now * 1.5\n'
    '                    pygame.draw.circle(surf, (225, 80, 45), (_zx + int(math.cos(_a) * 110), _zy + int(math.sin(_a) * 110)), 16)\n'
    '                pygame.draw.circle(surf, (235, 100, 55), (_zx, _zy), 40)\n'
    '            pygame.draw.circle(surf, (244, 242, 234), (x, y), r)\n'
    '            pygame.draw.circle(surf, (120, 120, 130), (x, y), r, 3)\n'
    '            pygame.draw.circle(surf, (215, 65, 40), (x, y), int(r * 0.75))\n'
    '            if self.hp < self.max_hp * 0.35:\n'
    '                pygame.draw.circle(surf, (255, 60, 30), (x, y), r + 5, 4)\n'
    '            for k in range(3):\n'
    '                _sx = x - 14 + k * 14\n'
    '                pygame.draw.lines(surf, (235, 235, 240), False, [(_sx + int(4 * math.sin(_now * 3 + k + j)), y - r - 4 - j * 6) for j in range(4)], 2)\n'
    '            for k in range(5):\n'
    '                _a = k * 1.26 + _now * 1.2\n'
    '                pygame.draw.arc(surf, (255, 200, 120), (x - int(r * 0.6) + k * 2, y - int(r * 0.6), int(r * 1.2), int(r * 1.2)), _a, _a + 1.6, 3)\n'
    '            pygame.draw.circle(surf, (255, 250, 230), (x - int(r * 0.25), y - int(r * 0.2)), int(r * 0.28))\n'
    '            pygame.draw.circle(surf, (255, 190, 40), (x - int(r * 0.25), y - int(r * 0.2)), int(r * 0.13))\n'
    '            pygame.draw.circle(surf, (110, 190, 90), (x + int(r * 0.3), y + int(r * 0.15)), int(r * 0.16))\n'
    '            pygame.draw.circle(surf, (110, 190, 90), (x + int(r * 0.12), y + int(r * 0.35)), int(r * 0.13))\n'
    '            pygame.draw.line(surf, (170, 120, 70), (x + int(r * 0.5), y - r - 6), (x + int(r * 0.1), y - int(r * 0.2)), 3)\n'
    '            pygame.draw.line(surf, (170, 120, 70), (x + int(r * 0.7), y - r - 3), (x + int(r * 0.3), y - int(r * 0.2)), 3)\n'
    '            for rec in getattr(self, "bm_sp", {}).values():\n'
    '                _e = rec[0]\n'
    '                if _e.alive:\n'
    '                    for k in range(rec[1]):\n'
    '                        pygame.draw.circle(surf, (255, 90, 40), (int(_e.pos.x) - 20 + k * 10, int(_e.pos.y) - int(_e.radius) - 14), 4)\n'
    '        if self.alive and self.archetype == "nonbreath":\n')


# ================= 38. 명명백백한 동성애의 왕 (무지개 6색 평타 · 무지개 행차 · 왕의 포고) =================
rep('    "bibimmyeon",\n]\nBRAWLER_SKILL_NAMES', '    "bibimmyeon",\n    "rainbowking",\n]\nBRAWLER_SKILL_NAMES')
rep('    "bibimmyeon": {"Q": "비벼비벼", "E": "후루룩", "DASH": "찬물 헹굼"},', '    "bibimmyeon": {"Q": "비벼비벼", "E": "후루룩", "DASH": "찬물 헹굼"},\n    "rainbowking": {"Q": "무지개 행차", "E": "왕의 포고", "DASH": "런웨이 워킹"},')
rep('    "bibimmyeon": "비빔면",\n', '    "bibimmyeon": "비빔면",\n    "rainbowking": "명명백백한 동성애의 왕",\n')
rep('    "bibimmyeon": "fighter",\n', '    "bibimmyeon": "fighter",\n    "rainbowking": "fighter",\n', count=2)
rep('    "bibimmyeon": (2300, 130, 0.4, 340, 225),', '    "bibimmyeon": (2300, 130, 0.4, 340, 225),\n    "rainbowking": (2400, 120, 0.38, 360, 225),')
rep('        elif self.archetype == "bibimmyeon":\n            self.max_hp = 2300\n',
    '        elif self.archetype == "rainbowking":\n            self.max_hp = 2400\n            self.speed = 225\n            self.damage = 120\n            self.fire_rate = 0.38\n            self.range = 360\n            self.bullet_speed = 850\n'
    '        elif self.archetype == "bibimmyeon":\n            self.max_hp = 2300\n')
rep('        if self.archetype == "bibimmyeon":\n            self.skill_q = Skill(9.0)',
    '        if self.archetype == "rainbowking":\n            self.skill_q = Skill(9.0)\n            self.skill_q.mode = "q"\n            self.skill_e = Skill(7.0)\n            self.skill_e.mode = "e"\n            self.skill = self.skill_q\n'
    '        if self.archetype == "bibimmyeon":\n            self.skill_q = Skill(9.0)')
rep("        if a == 'bibimmyeon':\n            if not self.can_use(t):\n",
    "        if a == 'rainbowking':\n"
    "            if not self.can_use(t):\n                return\n"
    "            self.ready_at = t + self.cooldown\n"
    "            d = aim_dir.normalize() if aim_dir.length_squared() > 0 else (getattr(user, '_aim_d', None) or vec2(1, 0))\n"
    "            user._aim_d = d\n"
    "            if mode == 'q':\n"
    "                user.rk_q_until = w.time + 0.9\n                user.rk_fin = True\n                user.rk_dir = d\n                user.rk_hit = set()\n"
    "                user.bs_inv_until = max(getattr(user, 'bs_inv_until', 0.0), w.time + 0.9)\n"
    "                if not hasattr(user, 'rk_trail'):\n                    user.rk_trail = []\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -44), '무지개 행차!', (255, 220, 120), 0.9])\n"
    "            else:\n"
    "                for k in range(6):\n                    w.skill_fx.append([user.pos.copy(), 0.0, 70.0 + k * 55, ((255, 70, 70), (255, 160, 60), (255, 230, 70), (90, 220, 110), (80, 160, 255), (180, 100, 255))[k], 0.35 + k * 0.05])\n"
    "                w.damage_texts.append([user.pos.copy() + vec2(0, -46), '짐이 곧 법이니라!', (255, 235, 150), 1.0])\n"
    "                _hl = 0\n"
    "                for e in w.players:\n"
    "                    if not e.alive or e.archetype == 'heist_safe':\n                        continue\n"
    "                    rel = e.pos - user.pos\n                    L = rel.length()\n"
    "                    if e.team != user.team:\n"
    "                        if L < 400 + e.radius:\n"
    "                            e.take_damage(user.damage * 1.6, user)\n"
    "                            e.knockback_dir = (user.pos - e.pos).normalize() if L > 1 else vec2(1, 0)\n                            e.knockback_speed = 900.0\n                            e.knockback_until = w.time + 0.3\n"
    "                    elif e is not user and L < 450:\n"
    "                        e.hp = min(e.max_hp, e.hp + e.max_hp * 0.08)\n                        _hl += 1\n"
    "                user.hp = min(user.max_hp, user.hp + user.max_hp * (0.05 + 0.03 * _hl))\n"
    "                if hasattr(w, 'trigger_shake'):\n                    w.trigger_shake(7, 0.2)\n"
    "            return\n"
    "        if a == 'bibimmyeon':\n            if not self.can_use(t):\n")
rep("    def _sl_wound(self, e, n):\n", r'''    def _rk_tick(self, dt):
        w = self.world
        now = w.time
        tr = getattr(self, 'rk_trail', None)
        if tr is None:
            tr = self.rk_trail = []
        if now < getattr(self, 'rk_q_until', 0.0):
            d = self.rk_dir
            self.knockback_dir = d
            self.knockback_speed = 1100.0
            self.knockback_until = now + 0.1
            if int(now * 16) != int((now - dt) * 16):
                tr.append([self.pos.copy(), now + 3.0, int(now * 16) % 6])
                if len(tr) > 70:
                    tr.pop(0)
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe' and id(e) not in self.rk_hit and (e.pos - self.pos).length() < self.radius + e.radius + 10:
                    self.rk_hit.add(id(e))
                    e.take_damage(self.damage * 0.8, self)
                    _sd = vec2(-d.y, d.x)
                    if _sd.dot(e.pos - self.pos) < 0:
                        _sd = _sd * -1
                    e.knockback_dir = _sd
                    e.knockback_speed = 800.0
                    e.knockback_until = now + 0.25
                    w.damage_texts.append([e.pos.copy() + vec2(0, -34), '길을 비켜라!', (255, 230, 150), 0.7])
        if getattr(self, 'rk_fin', False) and now >= getattr(self, 'rk_q_until', 0.0):
            self.rk_fin = False
            for k in range(6):
                w.skill_fx.append([self.pos.copy(), 0.0, 60.0 + k * 38, ((255, 70, 70), (255, 160, 60), (255, 230, 70), (90, 220, 110), (80, 160, 255), (180, 100, 255))[k], 0.4])
            w.damage_texts.append([self.pos.copy() + vec2(0, -46), '팡파르!', (255, 235, 150), 0.9])
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                    rel = e.pos - self.pos
                    L = rel.length()
                    if L < 230 + e.radius:
                        e.take_damage(self.damage * 1.2, self)
                        e.knockback_dir = rel.normalize() if L > 1 else vec2(1, 0)
                        e.knockback_speed = 850.0
                        e.knockback_until = now + 0.25
        for p in list(tr):
            if now >= p[1]:
                tr.remove(p)
        if tr and int(now * 3) != int((now - dt) * 3):
            for e in w.players:
                if e.alive and e.team != self.team and e.archetype != 'heist_safe':
                    for p in tr:
                        if (e.pos - p[0]).length() < 70 + e.radius:
                            e.take_damage(self.damage * 0.35, self)
                            break

    def _sl_wound(self, e, n):
''')
rep("        elif self.archetype == 'bibimmyeon':\n            self._bm_tick(dt)\n",
    "        elif self.archetype == 'rainbowking':\n            self._rk_tick(dt)\n        elif self.archetype == 'bibimmyeon':\n            self._bm_tick(dt)\n")
rep("        if _ok and self.next_fire != _nf and self.archetype == 'bibimmyeon':\n",
    "        if _ok and self.next_fire != _nf and self.archetype == 'rainbowking':\n"
    "            self.rk_i = getattr(self, 'rk_i', 0) + 1\n"
    "            _ci = self.rk_i % 6\n"
    "            _cols = ((255, 70, 70), (255, 160, 60), (255, 230, 70), (90, 220, 110), (80, 160, 255), (180, 100, 255))\n"
    "            for _b in self.world.bullets[_nb0:]:\n"
    "                _b.color_override = _cols[_ci]\n                _b.radius = 10\n"
    "                if _ci == 0:\n                    _b.damage *= 1.3\n"
    "                elif _ci == 1:\n                    _b.knockback_amt = 350\n"
    "                elif _ci == 2:\n                    _b.damage *= 1.1\n                    _b.radius = 13\n"
    "                elif _ci == 3:\n                    _b.rk_heal = True\n"
    "                elif _ci == 4:\n                    _b.pierce = True\n"
    "                else:\n                    _b.damage *= 1.15\n"
    "            if _ci == 5 and len(self.world.bullets) > _nb0:\n"
    "                _b0 = self.world.bullets[_nb0]\n"
    "                for _k in range(6):\n"
    "                    _sg = (_k - 2.5) * 0.22\n                    _c, _s = math.cos(_sg), math.sin(_sg)\n"
    "                    _v2 = vec2(_b0.vel.x * _c - _b0.vel.y * _s, _b0.vel.x * _s + _b0.vel.y * _c)\n"
    "                    _nbu = Bullet(self, _b0.pos.copy(), _v2, self.damage * 0.45, radius=8, life=_b0.life, max_dist=_b0.max_dist)\n"
    "                    _nbu.color_override = _cols[_k]\n"
    "                    self.world.bullets.append(_nbu)\n"
    "                self.world.damage_texts.append([self.pos.copy() + vec2(0, -40), '레인보우 피날레!', (255, 235, 150), 0.8])\n"
    "        if _ok and self.next_fire != _nf and self.archetype == 'bibimmyeon':\n")
rep("                # === 스파이더맨 거미줄 적중 효과 ===\n",
    "                if getattr(self, 'rk_heal', False) and self.owner is not None and self.owner.alive:\n"
    "                    self.owner.hp = min(self.owner.max_hp, self.owner.hp + self.owner.max_hp * 0.025)\n"
    "                # === 스파이더맨 거미줄 적중 효과 ===\n")
rep('        if self.alive and self.archetype == "bibimmyeon":\n',
    '        if self.alive and self.archetype == "rainbowking":\n'
    '            x, y, r = int(self.pos.x), int(self.pos.y), int(self.radius)\n'
    '            _now = self.world.time\n'
    '            _cols = ((255, 70, 70), (255, 160, 60), (255, 230, 70), (90, 220, 110), (80, 160, 255), (180, 100, 255))\n'
    '            for _p in getattr(self, "rk_trail", []):\n'
    '                pygame.draw.circle(surf, _cols[_p[2]], (int(_p[0].x), int(_p[0].y)), 40, 0)\n'
    '            pygame.draw.polygon(surf, (190, 40, 60), [(x - r, y - 2), (x + r, y - 2), (x + r + 6, y + r + 3), (x - r - 6, y + r + 3)])\n'
    '            pygame.draw.circle(surf, (250, 235, 215), (x, y), r)\n'
    '            for k in range(6):\n'
    '                pygame.draw.arc(surf, _cols[k], (x - r - 3, y - r - 3, 2 * r + 6, 2 * r + 6), k * 1.047 + _now, k * 1.047 + _now + 1.0, 5)\n'
    '            pygame.draw.polygon(surf, (255, 205, 60), [(x - int(r * 0.6), y - r + 4), (x - int(r * 0.6), y - r - 14), (x - int(r * 0.3), y - r - 4), (x, y - r - 18), (x + int(r * 0.3), y - r - 4), (x + int(r * 0.6), y - r - 14), (x + int(r * 0.6), y - r + 4)])\n'
    '            for _k in range(3):\n'
    '                pygame.draw.circle(surf, _cols[(_k * 2 + int(_now * 3)) % 6], (x - int(r * 0.4) + _k * int(r * 0.4), y - r - 8), 3)\n'
    '            for sx in (-1, 1):\n'
    '                pygame.draw.circle(surf, (40, 30, 50), (x + sx * int(r * 0.32), y - int(r * 0.05)), 3)\n'
    '            pygame.draw.arc(surf, (200, 60, 90), (x - int(r * 0.35), y + int(r * 0.05), int(r * 0.7), int(r * 0.45)), 3.4, 6.0, 3)\n'
    '            _sp = int(_now * 5) % 4\n'
    '            pygame.draw.line(surf, (255, 255, 255), (x + r + 6, y - r + _sp * 6), (x + r + 14, y - r + _sp * 6), 2)\n'
    '        if self.alive and self.archetype == "bibimmyeon":\n')


# 긴 이름표 (예: 명명백백한 동성애의 왕 (P1)) 가 잘리거나 너무 넓지 않게 폭에 맞춰 줄임
rep("            self.text_surface_cache[key] = font.render(text, True, color)\n        return self.text_surface_cache[key]\n",
    "            _sf = font.render(text, True, color)\n"
    "            if isinstance(text, str) and text.endswith(')') and ' (P' in text and _sf.get_width() > 150:\n"
    "                _sf = pygame.transform.smoothscale(_sf, (150, max(8, int(_sf.get_height() * 150 / _sf.get_width()))))\n"
    "            self.text_surface_cache[key] = _sf\n        return self.text_surface_cache[key]\n")
