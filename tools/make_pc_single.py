import base64, zlib, sys, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "test", "yujun_stars_BS_test.py")   # 테스트 빌드 (공식 파일 아님)
MODS = ("touchui", "glassui", "dynui", "tierart", "rating", "cheatclient", "netplay", "brawl")
mods = {n: open(os.path.join(ROOT, "game", n + ".py"), "rb").read() for n in MODS}
# 시드 DB는 기존 단일 파일에 들어 있는 것을 그대로 씀
_old = open(OUT, encoding="utf-8").read()
_sd = re.search(r'^_SEED = "(.*)"$', _old, re.M).group(1)
seed = zlib.decompress((base64.b64decode if "_STAMP = " in _old else base64.b85decode)(_sd))
def enc(b): return base64.b64encode(zlib.compress(b, 9)).decode()
out = ['# -*- coding: utf-8 -*-',
'"""유준스타즈 BS (PC 단일 파일 버전).',
'이 파일 하나만 있으면 됨:  pip install pygame==2.6.1 paho-mqtt  ->  python yujun_stars_BS_test.py',
'온라인: 첫 화면에서 O 키(또는 로비의 [O] 온라인) / 방화벽 허용 필요할 수 있음.',
'"""',
'import os, sys, types, zlib, base64',
'HERE = os.path.dirname(os.path.abspath(__file__))',
'os.chdir(HERE)',
'_P = {']
for n, b in mods.items():
    out.append('    %r: "%s",' % (n, enc(b)))
out.append('}')
out.append('_SEED = "%s"' % enc(seed))
for name, sub in (("_EMB", "tier"), ("_BG", "card")):
    art = os.path.join(ROOT, "game", "assets", sub)
    out.append('%s = {' % name)
    for f in sorted(os.listdir(art)):
        out.append('    %d: "%s",' % (int(f[1:-4]), base64.b64encode(open(os.path.join(art, f), "rb").read()).decode()))
    out.append('}')
out.append('_BGI = "%s"' % base64.b64encode(open(os.path.join(ROOT, "game", "assets", "bg", "b0.jpg"), "rb").read()).decode())
out.append('_PIN = {%s}' % ",".join('%d: "%s"' % (int(f[1:-4]), base64.b64encode(open(os.path.join(ROOT, "game", "assets", "pin", f), "rb").read()).decode()) for f in sorted(os.listdir(os.path.join(ROOT, "game", "assets", "pin")))))
out.append('_ASSETS = {%s}' % ",".join('"%s/%s": "%s"' % (d, f, base64.b64encode(open(os.path.join(ROOT, "game", "assets", d, f), "rb").read()).decode()) for d in ("hero", "bgm", "sfx", "bg") for f in sorted(os.listdir(os.path.join(ROOT, "game", "assets", d))) if d != "bg" or f.startswith("f_")))
out.append('''
_stamp = os.path.join(HERE, "assets", ".stamp")
try:
    _fresh = open(_stamp).read() == _STAMP and all(os.path.exists(os.path.join(HERE, "assets", *_n.split("/"))) for _n in _ASSETS)
except OSError:
    _fresh = False
if not _fresh:          # 처음 실행이거나 새 버전일 때만 그림·소리를 풂
    for _n, _v in _ASSETS.items():
        _p = os.path.join(HERE, "assets", *_n.split("/"))
        os.makedirs(os.path.dirname(_p), exist_ok=True)
        open(_p, "wb").write(base64.b64decode(_v))
    open(_stamp, "w").write(_STAMP)
del _ASSETS
''')
out.append('''
def _load(name):
    src = zlib.decompress(base64.b64decode(_P[name])).decode("utf-8")
    m = types.ModuleType(name)
    m.__file__ = os.path.join(HERE, name + ".py")
    sys.modules[name] = m
    exec(compile(src, name + ".py", "exec"), m.__dict__)
    return m

db = os.path.join(HERE, "game_stats.db")
if not os.path.exists(db):
    try:
        open(db, "wb").write(zlib.decompress(base64.b64decode(_SEED)))
    except Exception:
        pass
touchui = _load("touchui")
touchui.install_early()
_load("glassui").BG_BYTES[0] = base64.b64decode(_BGI)
_load("dynui")
_load("tierart").EM_BYTES.update({k: base64.b64decode(v) for k, v in _EMB.items()})
sys.modules["tierart"].CARD_BYTES.update({k: base64.b64decode(v) for k, v in _BG.items()})
sys.modules["tierart"].PIN_BYTES.update({k: base64.b64decode(v) for k, v in _PIN.items()})
_load("rating")
_load("cheatclient")
_load("netplay")
brawl = _load("brawl")
brawl.main()
''')
import hashlib
_k = next(i for i, l in enumerate(out) if l.startswith("_ASSETS = "))
out.insert(_k + 1, '_STAMP = "%s"' % hashlib.sha1(out[_k].encode()).hexdigest())
open(OUT, "w", encoding="utf-8").write("\n".join(out))
