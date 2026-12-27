"""공식 APK를 바탕으로 '테스트 APK'(별도 패키지, 따로 설치됨)를 만든다. 공식 파일은 건드리지 않음.
사용: python3.14 tools/make_test_apk.py <zipalign> <apksigner> <keystore>   (암호 android, 별칭 androiddebugkey)"""
import sys, os, io, re, hashlib, gzip, tarfile, zipfile, marshal, importlib.util, struct, subprocess, time
assert sys.version_info[:2] == (3, 14), "APK의 파이썬 버전(3.14)으로 실행해야 함"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "apk", "yujun-stars-BS-latest.apk")
RELEASE = os.environ.get("RELEASE") == "1"      # 공식 릴리스: 패키지 이름 그대로, apk/ 에 씀 (사용자가 말할 때만)
FINAL = SRC if RELEASE else os.path.join(ROOT, "test", "yujun-stars-BS-test.apk")
OUT = FINAL + ".new"       # 서명 검사까지 끝난 뒤에만 원래 파일과 바꿈
MODS = ("brawl", "netplay", "rating", "tierart", "cheatclient", "glassui", "dynui", "touchui")
ZIPALIGN, APKSIGNER, KEYSTORE = sys.argv[1:4]

def pyc(name):
    path = os.path.join(ROOT, "game", name + ".py")
    src = open(path, "rb").read()
    code = compile(src, "/home/claude/bsapk/probe/.buildozer/android/app/%s.py" % name, "exec", dont_inherit=True, optimize=2)
    head = importlib.util.MAGIC_NUMBER + struct.pack("<III", 0, int(time.time()), len(src))
    return head + marshal.dumps(code)

def private_tar(data):
    old = tarfile.open(fileobj=io.BytesIO(data))
    out = io.BytesIO()
    new = tarfile.open(fileobj=out, mode="w:gz", format=old.format)
    todo = {m + ".pyc": pyc(m) for m in MODS}
    for sub in ("tier", "card", "bg", "pin", "hero", "bgm", "sfx"):
        art = os.path.join(ROOT, "game", "assets", sub)
        for f in sorted(os.listdir(art)):
            todo["assets/%s/%s" % (sub, f)] = open(os.path.join(art, f), "rb").read()
    names = {i.name.rstrip("/") for i in old.getmembers()}
    for info in old.getmembers():
        body = old.extractfile(info).read() if info.isfile() else None
        if info.name in todo:
            body = todo.pop(info.name); info.size = len(body)
        new.addfile(info, io.BytesIO(body) if body is not None else None)
    for sub in ("assets/tier", "assets/card", "assets/bg", "assets/pin", "assets/hero", "assets/bgm", "assets/sfx"):
        if sub not in names:
            d = tarfile.TarInfo(sub); d.type = tarfile.DIRTYPE; d.mode = 0o755
            new.addfile(d)
    for name, body in todo.items():
        info = tarfile.TarInfo(name); info.size = len(body); info.mode = 0o644
        new.addfile(info, io.BytesIO(body))
    new.close()
    return out.getvalue()

def swap(data, old, new, enc):
    a, b = old.encode(enc), new.encode(enc)
    assert len(a) == len(b) and data.count(a) == 1, (old, data.count(a))
    return data.replace(a, b)

BUILD = int(re.search(r"^BUILD = (\d+)", open(os.path.join(ROOT, "game", "netplay.py"), encoding="utf-8").read(), re.M).group(1))


def set_marker(arsc, tar):
    """앱은 private_version 이 바뀔 때만 새 게임 파일을 푼다. 내용이 바뀌면 표식도 반드시 바꾼다
    (V96~V102 는 표식이 같아서, 덮어 설치해도 예전 버전이 계속 실행됐다)."""
    i = arsc.index(b"private_version")
    old = set(re.findall(rb"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])", arsc))
    assert len(old) == 1, old
    old = old.pop()
    assert arsc.count(old) == 1
    return arsc.replace(old, hashlib.sha1(tar).hexdigest().encode())


def set_version(man):
    """versionCode / versionName 도 빌드 번호를 따라간다 (이진 매니페스트를 길이 그대로 고침)."""
    # versionCode 는 매니페스트 첫 태그의 정수 속성: 자료형 0x10 바로 뒤 4바이트
    base = 1024000
    m = [x for x in re.finditer(rb"\x08\x00\x00\x10(....)", man, re.S) if base <= struct.unpack("<I", x.group(1))[0] < base + 100000]
    assert len(m) == 1, len(m)
    man = man[:m[0].start(1)] + struct.pack("<I", base + 100 + BUILD) + man[m[0].end(1):]
    m = [x for x in re.finditer(rb"\x03\x00((?:[0-9.]\x00){3})\x00\x00", man)]
    assert len(m) == 1 and 100 <= BUILD <= 999, len(m)
    return man[:m[0].start(1)] + str(BUILD).encode("utf-16le") + man[m[0].end(1):]


tmp = OUT + ".unaligned"
with zipfile.ZipFile(SRC) as z0:
    TAR = private_tar(z0.read("assets/private.tar"))
with zipfile.ZipFile(SRC) as zin, zipfile.ZipFile(tmp, "w") as zout:
    for info in zin.infolist():
        n = info.filename
        if n.startswith("META-INF/") and n.rsplit(".", 1)[-1] in ("SF", "RSA", "MF"):
            continue
        data = zin.read(n)
        if n == "assets/private.tar":
            data = TAR
        if n == "AndroidManifest.xml":
            data = set_version(data)
        if n == "resources.arsc":
            data = set_marker(data, TAR)
        if n in ("AndroidManifest.xml", "resources.arsc") and not RELEASE:
            data = swap(data, "org.yujunstars.yujunbs", "org.yujunstars.yujunbt", "utf-16le")
            if n == "resources.arsc":
                data = swap(data, "유준스타즈 BS", "유준스타즈 TS", "utf-8")
        zout.writestr(info, data, compress_type=info.compress_type)
if "KS_PASSFILE" in os.environ:          # apksigner 는 file: 를 두 번 읽지 못해서 환경변수로 넘김
    os.environ["KS_PW"] = open(os.environ["KS_PASSFILE"]).read().strip()
    PASS = "env:KS_PW"
else:
    PASS = "pass:android"
subprocess.run([ZIPALIGN, "-f", "-p", "4", tmp, OUT], check=True)
os.remove(tmp)
subprocess.run([APKSIGNER, "sign", "--ks", KEYSTORE, "--ks-pass", PASS, "--key-pass", PASS,
                "--ks-key-alias", os.environ.get("KS_ALIAS", "androiddebugkey"), "--v4-signing-enabled", "false", OUT], check=True)
subprocess.run([APKSIGNER, "verify", "--print-certs", OUT], check=True)
os.replace(OUT, FINAL)
print(FINAL, os.path.getsize(FINAL))
