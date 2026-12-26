import base64, zlib, sys
G = "/home/claude/bsapk/game/"
mods = {n: open(G + n + ".py", "rb").read() for n in ("touchui", "dynui", "tierart", "rating", "netplay", "brawl")}
seed = open("/home/claude/bsapk/pc/assets/game_stats.seed.db", "rb").read()
def enc(b): return base64.b85encode(zlib.compress(b, 9)).decode()
out = ['# -*- coding: utf-8 -*-',
'"""유준스타즈 BS (PC 단일 파일 버전).',
'이 파일 하나만 있으면 됨:  pip install pygame==2.6.1 paho-mqtt  ->  python yujun_stars_BS.py',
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
out.append('''
def _load(name):
    src = zlib.decompress(base64.b85decode(_P[name])).decode("utf-8")
    m = types.ModuleType(name)
    m.__file__ = os.path.join(HERE, name + ".py")
    sys.modules[name] = m
    exec(compile(src, name + ".py", "exec"), m.__dict__)
    return m

db = os.path.join(HERE, "game_stats.db")
if not os.path.exists(db):
    try:
        open(db, "wb").write(zlib.decompress(base64.b85decode(_SEED)))
    except Exception:
        pass
touchui = _load("touchui")
touchui.install_early()
_load("dynui")
_load("tierart")
_load("rating")
_load("netplay")
brawl = _load("brawl")
brawl.main()
''')
open("/mnt/user-data/outputs/yujun_stars_BS.py", "w", encoding="utf-8").write("\n".join(out))
