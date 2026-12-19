# -*- coding: utf-8 -*-
"""엔트리. 튕김 진단용: 단계 기록 + 네이티브 크래시 기록 + 다음 실행 때 화면에 리포트 표시."""
import os
import sys
import time
import shutil
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("SDL_IME_SHOW_UI", "1")


def _data_dir():
    for k in ("ANDROID_PRIVATE", "ANDROID_ARGUMENT"):
        v = os.environ.get(k)
        if v and os.path.isdir(v) and os.access(v, os.W_OK):
            return v
    return HERE


DD = _data_dir()
P_STAGE = os.path.join(DD, "stage.txt")
P_PY = os.path.join(DD, "crash_report.txt")
P_NATIVE = os.path.join(DD, "native_crash.txt")


def _read(p):
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except Exception:
        return ""


def _write(p, s, mode="w"):
    try:
        with open(p, mode, encoding="utf-8") as f:
            f.write(s)
    except Exception:
        pass


# 지난 실행의 흔적 읽고 비우기
_prev_stage, _prev_py, _prev_native = _read(P_STAGE), _read(P_PY), _read(P_NATIVE)
for _p in (P_STAGE, P_PY, P_NATIVE):
    _write(_p, "")


def stage(s):
    _write(P_STAGE, "%.1f %s\n" % (time.time() % 100000, s), "a")


try:
    import faulthandler
    _fh = open(P_NATIVE, "w")
    faulthandler.enable(_fh, all_threads=True)
except Exception:
    pass


def show_report(text, wait=90.0):
    """화면에 텍스트 표시 (터치하면 닫힘). 디스플레이 문제로 실패해도 앱은 계속."""
    try:
        import pygame
        if not pygame.get_init():
            pygame.init()
        surf = pygame.display.get_surface()
        if surf is None:
            surf = pygame.display.set_mode((1980, 1080))
        W, H = surf.get_size()
        try:
            f = pygame.font.Font(os.path.join(HERE, "assets", "kfont.ttf"), 26)
        except Exception:
            f = pygame.font.Font(None, 30)
        lines = []
        for raw in text.splitlines():
            while len(raw) > 110:
                lines.append(raw[:110])
                raw = raw[110:]
            lines.append(raw)
        lines = lines[-34:]
        t0 = time.time()
        clk = pygame.time.Clock()
        while time.time() - t0 < wait:
            for e in pygame.event.get():
                if e.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN, pygame.KEYDOWN):
                    if time.time() - t0 > 0.8:
                        return
            surf.fill((30, 0, 0))
            y = 10
            for ln in lines:
                surf.blit(f.render(ln, True, (255, 230, 200)), (20, y))
                y += 30
            surf.blit(f.render("▶ 화면을 터치하면 계속 (이 화면을 캡처해서 보내주세요)", True, (255, 255, 120)), (20, H - 44))
            pygame.display.flip()
            clk.tick(20)
    except Exception:
        pass


stage("start")


def native_dialog(text, wait=12.0):
    """pygame 없이 SDL 메시지박스(ctypes)로 표시 - pygame이 죽어도 확인 가능."""
    try:
        import ctypes
        lib = ctypes.CDLL("libSDL2.so")
        lib.SDL_ShowSimpleMessageBox.argtypes = [ctypes.c_uint32, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p]
        rc = lib.SDL_ShowSimpleMessageBox(0x10, "지난 실행 기록 (캡처해서 보내줘)".encode("utf-8"),
                                         text.encode("utf-8", "replace"), None)
        stage("dialog rc=%s" % rc)
    except Exception as e:
        stage("dialog fail %r" % (e,))


if False and (_prev_stage or _prev_py or _prev_native) and "exit ok" not in _prev_stage:   # 이전 실행 로그 팝업 끔 (기록 파일은 계속 남김)
    _ln = [l for l in _prev_py.splitlines() if l.strip()]
    _tail = " ".join(_ln[-1:])[-420:] if _ln else ""
    _msg = _tail
    if "symbol" in _prev_py:
        import re as _re
        _m = _re.findall(r'symbol "([^"]+)"[^"]*"([^"]*)"', _prev_py)
        _msg = "SYMBOL=%s\nBY=%s\n\n%s" % (_m[0][0], _m[0][1][-80:], _tail[-200:]) if _m else _tail
    native_dialog("%s\n\n[%s]" % (_msg, _prev_stage.replace("\n", " | ")[-160:]), 25.0)
    _prev_stage = _prev_py = _prev_native = ""
elif not (_prev_stage or _prev_py or _prev_native):
    pass

def _want_120hz():
    """안드로이드 창에 고주사율(120Hz) 요청 — 기기가 지원하면 화면이 120프레임으로 그려진다."""
    try:
        from jnius import autoclass, PythonJavaClass, java_method
        act = autoclass("org.kivy.android.PythonActivity").mActivity
        class _R(PythonJavaClass):
            __javainterfaces__ = ["java/lang/Runnable"]
            @java_method("()V")
            def run(self):
                try:
                    win = act.getWindow()
                    lp = win.getAttributes()
                    best = None
                    try:
                        disp = act.getWindowManager().getDefaultDisplay()
                        cur = disp.getMode()
                        for m in disp.getSupportedModes():
                            if m.getPhysicalWidth() == cur.getPhysicalWidth() and m.getPhysicalHeight() == cur.getPhysicalHeight():
                                if best is None or m.getRefreshRate() > best.getRefreshRate():
                                    best = m
                    except Exception:
                        pass
                    if best is not None:
                        lp.preferredDisplayModeId = best.getModeId()
                        lp.preferredRefreshRate = best.getRefreshRate()
                    else:
                        lp.preferredRefreshRate = 120.0
                    win.setAttributes(lp)
                    stage("refresh req %s" % (best.getRefreshRate() if best is not None else 120))
                except Exception as e:
                    stage("refresh fail %r" % (e,))
        _want_120hz._r = _R()
        act.runOnUiThread(_want_120hz._r)
    except Exception as e:
        stage("120hz skip %r" % (e,))


stage("importing pygame")
try:
    import pygame
    stage("pygame imported %s" % pygame.version.ver)
except BaseException:
    _write(P_PY, traceback.format_exc())
    raise
try:
    import touchui
    stage("touchui imported")
    touchui.install_early()
    stage("install_early done")

    try:
        dst = os.path.join(touchui.data_dir(), "game_stats.db")
        seed = os.path.join(HERE, "assets", "game_stats.seed.db")
        if not os.path.exists(dst) and os.path.exists(seed) and not os.path.exists(os.path.join(touchui.data_dir(), "reset.flag")):
            shutil.copy(seed, dst)
    except Exception:
        pass

    if False:
        rep = "[지난 실행 기록]\n마지막 단계:\n%s\n\n파이썬 에러:\n%s\n\n네이티브 크래시:\n%s" % (
            _prev_stage[-600:], _prev_py[-2500:], _prev_native[-2500:])
        if "exit ok" not in _prev_stage:
            stage("showing prev report")
            show_report(rep)

    pass
    stage("import brawl")
    import brawl
    stage("brawl imported")
    stage("brawl.main")
    brawl.main()
    stage("exit ok")
except SystemExit:
    stage("exit ok")
    raise
except BaseException:
    tb = traceback.format_exc()
    _write(P_PY, tb)
    stage("EXCEPTION")
    show_report("[이번 실행 에러]\n" + tb, wait=120.0)
    raise
