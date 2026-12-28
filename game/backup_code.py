# ======================= 기록 백업: 앱을 지워도 코드로 되살림 =======================
_BK_FILES = ("rating.json", "pick_prefs.json", "sound_settings.json", "tutorial.json", "progress.json")
_BK_HEAD = "YJBS1-"


def _bk_make():
    """티어·전적·핀·설정을 글자 코드 하나로"""
    import base64, struct, zlib
    d = {}
    for n in _BK_FILES:
        try:
            with open(os.path.join(BASE_DIR, n), encoding="utf-8") as f:
                d[n] = _sj.load(f)
        except Exception:
            pass
    raw = _sj.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    z = zlib.compress(raw, 9)
    return _BK_HEAD + base64.urlsafe_b64encode(struct.pack("<I", zlib.crc32(z)) + z).decode("ascii").rstrip("=")


def _bk_int(v, lo, hi, df):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or abs(v) > 1e12:
        return df
    return int(max(lo, min(hi, v)))


def _bk_clean(d):
    """코드 안의 값을 하나하나 확인해서 게임이 쓰는 모양으로 다시 만듦 (손으로 만든 코드가 저장 파일을 망가뜨리지 않게)"""
    import rating as _r
    out = {}
    if not isinstance(d, dict):
        return out
    s = d.get("rating.json")
    if isinstance(s, dict):
        o = {"season": _bk_int(s.get("season"), 0, 99999, _r.SEASON), "rating": _bk_int(s.get("rating"), 100, 99999, None), "games": _bk_int(s.get("games"), 0, 10 ** 7, 0)}
        if o["rating"] is None:
            return {}
        for k in ("w", "l", "d"):
            o[k] = _bk_int(s.get(k), 0, 10 ** 7, 0)
        o["streak"] = _bk_int(s.get("streak"), -10 ** 6, 10 ** 6, 0)
        o["best_streak"] = _bk_int(s.get("best_streak"), 0, 10 ** 6, 0)
        o["best_ti"] = _bk_int(s.get("best_ti"), 0, 99, 0)
        o["protect"] = _bk_int(s.get("protect"), 0, 2, 0)
        o["peak"] = _bk_int(s.get("peak"), 100, 99999, o["rating"])
        h = s.get("hist") if isinstance(s.get("hist"), list) else []
        o["hist"] = [x for x in (_bk_int(v, 100, 99999, None) for v in h[-30:]) if x is not None] or [o["rating"]]
        o["log"] = []
        for e in (s.get("log") if isinstance(s.get("log"), list) else [])[-30:]:
            if isinstance(e, dict) and e.get("r") in (0, 1, 0.5):
                o["log"].append({"r": e["r"], "d": _bk_int(e.get("d"), -9999, 9999, 0), "opp": _bk_int(e.get("opp"), 0, 99999, 0), "t": _bk_int(e.get("t"), 0, 10 ** 11, 0),
                                 "m": "".join(c for c in str(e.get("m") or "")[:24] if c.isprintable()), "why": "".join(c for c in str(e.get("why") or "")[:24] if c.isprintable())})
        for k in ("pins", "slots"):
            if isinstance(s.get(k), list):
                o[k] = [x for x in s[k][:200] if isinstance(x, int) and not isinstance(x, bool) and -1 <= x < 1000]
        if len(o.get("slots", [])) != 7:
            o.pop("slots", None)
        p = s.get("pid")
        if isinstance(p, str) and 1 <= len(p) <= 8 and p.isalnum() and p.isascii():
            o["pid"] = p
        out["rating.json"] = o
    s = d.get("sound_settings.json")
    if isinstance(s, dict):
        opts = {r[0]: [v for v, _t in r[2]] for r in _SET_ROWS}
        out["sound_settings.json"] = {k: v for k, v in s.items() if k in opts and any(v == x and type(v) in (type(x), int, float) for x in opts[k])}
    s = d.get("pick_prefs.json")
    if isinstance(s, dict):
        f = s.get("favs") if isinstance(s.get("favs"), list) else []
        out["pick_prefs.json"] = {"sort": _bk_int(s.get("sort"), 0, 1, 0), "favs": [x for x in f if isinstance(x, str) and x in BRAWLER_KO_NAME]}
    s = d.get("tutorial.json")
    if isinstance(s, dict):
        out["tutorial.json"] = {k: bool(s.get(k)) for k in ("done", "seen")}
    s = d.get("progress.json")
    if isinstance(s, dict):
        out["progress.json"] = _pg_clean(s)
    return out


def _bk_read(text):
    """코드 → 파일 내용. 잘렸거나 틀린 코드면 None (메신저가 끼워 넣은 줄바꿈·앞뒤 말은 무시)"""
    import base64, struct, zlib, re as _re
    try:
        text = text or ""
        i = text.index(_BK_HEAD) + len(_BK_HEAD)
        b = _re.match(r"[A-Za-z0-9_\-\s]*", text[i:]).group(0)
        for s in ("".join(b.split()), b.split()[0]):
            try:
                r = base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
                if len(r) < 8 or struct.unpack("<I", r[:4])[0] != zlib.crc32(r[4:]):
                    continue
                dz = zlib.decompressobj()
                raw = dz.decompress(r[4:], 2000000)
                if dz.unconsumed_tail:
                    return None
                d = _sj.loads(raw.decode("utf-8"))
                d = _bk_clean(d)
                return d or None
            except Exception:
                continue
    except Exception:
        pass
    return None


def _bk_apply(d):
    """지금 기록을 .bak 으로 남긴 뒤 바꿔 씀"""
    for n, v in d.items():
        p = os.path.join(BASE_DIR, n)
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            _sj.dump(v, f, ensure_ascii=False)
        if os.path.exists(p):
            os.replace(p, p + ".bak")
        os.replace(p + ".tmp", p)
    if "progress.json" in d:
        _PG[0] = None
    s = d.get("sound_settings.json")
    if s:
        for k in _BS_SET:
            if k in s and type(s[k]) in (type(_BS_SET[k]), int, float):
                _BS_SET[k] = s[k]
        for fn in ("_bs_apply_fps", "_bs_apply_touch", "_bs_apply_bgm"):
            try:
                globals()[fn]()
            except Exception:
                pass


def _bk_clip(put=None):
    """클립보드 쓰기/읽기. 폰은 SDL 을 직접 부름"""
    if TOUCHUI.ANDROID:
        import ctypes
        lib = ctypes.CDLL("libSDL2.so")
        if put is not None:
            lib.SDL_SetClipboardText.argtypes = [ctypes.c_char_p]
            return lib.SDL_SetClipboardText(put.encode("utf-8")) == 0
        lib.SDL_GetClipboardText.restype = ctypes.c_void_p
        q = lib.SDL_GetClipboardText()
        if not q:
            return ""
        t = ctypes.string_at(q).decode("utf-8", "ignore")
        lib.SDL_free.argtypes = [ctypes.c_void_p]
        lib.SDL_free(q)
        return t
    sc = pygame.scrap
    if hasattr(sc, "put_text"):
        if put is not None:
            sc.put_text(put)
            return True
        return sc.get_text()
    if not sc.get_init():
        sc.init()
    if put is not None:
        sc.put(pygame.SCRAP_TEXT, put.encode("utf-8"))
        return True
    return (sc.get("text/plain;charset=utf-8") or sc.get(pygame.SCRAP_TEXT) or b"").decode("utf-8", "ignore").rstrip("\0")


def _bk_screen(screen, font):
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    cx = WIDTH // 2
    back = pygame.Rect(60, 40, 170, 70)
    b1, b2 = pygame.Rect(cx - 620, 560, 590, 130), pygame.Rect(cx + 30, 560, 590, 130)
    msg, col, found = "", (150, 230, 180), None
    while True:
        clk.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                return
            if ev.type != pygame.MOUSEBUTTONDOWN or getattr(ev, "button", 1) != 1:
                continue
            if back.collidepoint(ev.pos):
                return
            if b1.collidepoint(ev.pos):
                if found:                                         # 되살리기 확인 중에는 '취소'
                    found, msg = None, ""
                    continue
                try:
                    ok = _bk_clip(_bk_make())
                    msg, col = ("복사했어요! 메모장이나 메신저에 붙여 넣어 보관하세요", (150, 230, 180)) if ok else ("복사하지 못했어요", (255, 150, 130))
                except Exception:
                    msg, col = "이 기기에서는 복사가 안 돼요", (255, 150, 130)
            elif b2.collidepoint(ev.pos):
                try:
                    if found:
                        _bk_apply(found)
                        found, msg, col = None, "되살렸어요! 지금부터 이 기록으로 이어져요", (150, 230, 180)
                        _sfx("step_ok", 1.0)
                    else:
                        found = _bk_read(_bk_clip())
                        if not found:
                            msg, col = "복사된 백업 코드가 없거나 일부가 잘렸어요", (255, 150, 130)
                except Exception:
                    found, msg, col = None, "되살리지 못했어요. 지금 기록은 그대로예요", (255, 150, 130)
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "기록 백업", (cx, 48), 52, (255, 255, 255), center=True, shadow=False)
        ui.button(screen, back, "← 뒤로", "bk_back", (52, 54, 66), size=30)
        ui.text(screen, "업데이트는 앱을 지우지 않고 덮어 설치하면 기록이 그대로 남아요", (cx, 210), 32, (235, 240, 255), center=True, shadow=False)
        ui.text(screen, "앱을 지우거나 폰을 바꿀 때만 백업 코드를 쓰세요 (티어 · 전적 · 핀 · 설정)", (cx, 262), 28, (176, 188, 214), center=True, bold=False, shadow=False)
        if found:
            rt = found.get("rating.json") or {}
            import rating as _r
            nm = _r.tier_label(rt["rating"]) if "rating" in rt and rt.get("games", 0) >= _r.PLACEMENT else "배치 전"
            ui.text(screen, "찾은 기록:  %s  ·  %d판 %d승" % (nm, rt.get("games", 0), rt.get("w", 0)), (cx, 380), 44, (255, 222, 120), center=True, shadow=False)
            ui.text(screen, "지금 기록을 이 기록으로 바꿀까요?", (cx, 452), 32, (255, 255, 255), center=True, shadow=False)
        elif msg:
            ui.text(screen, msg, (cx, 420), 38, col, center=True, shadow=False)
        ui.button(screen, b1, "취소" if found else "백업 코드 복사", "bk_1", (52, 54, 66) if found else (49, 130, 246), size=40)
        ui.button(screen, b2, "바꾸기" if found else "복사한 코드로 되살리기", "bk_2", (200, 90, 60) if found else (0, 150, 100), size=40)
        pygame.display.flip()
