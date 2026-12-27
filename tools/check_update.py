"""덮어 설치 검사: 새 APK 가 옛 APK 위에서 실제로 새 게임을 푸는지 확인.
사용: python3 tools/check_update.py <aapt2> <옛 APK> <새 APK> <apksigner>"""
import sys, re, zipfile, subprocess, hashlib
aapt, old, new, signer = sys.argv[1:5]


def info(p):
    z = zipfile.ZipFile(p)
    b = subprocess.run([aapt, "dump", "badging", p], capture_output=True, text=True, check=True).stdout
    r = subprocess.run([aapt, "dump", "resources", p], capture_output=True, text=True, check=True).stdout
    mk = re.search(r"string/private_version\s+\(\) \"([0-9a-f]+)\"", r).group(1)
    name, code, ver = re.search(r"name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", b).groups()
    c = subprocess.run([signer, "verify", "--print-certs", p], capture_output=True, text=True, check=True).stdout
    cert = re.search(r"certificate SHA-256 digest: ([0-9a-f]{64})", c).group(1)
    return dict(cert=cert, pkg=name, code=int(code), ver=ver, mark=mk, tar=hashlib.sha1(z.read("assets/private.tar")).hexdigest())


a, b = info(old), info(new)
print(a); print(b)
assert a["pkg"] == b["pkg"], "패키지 이름이 다름"
assert a["cert"] == b["cert"], "서명 키가 다름: 덮어 설치가 안 됨"
assert b["code"] > a["code"], "버전 번호가 안 올라감"
assert b["mark"] != a["mark"] and b["mark"] == b["tar"], "버전 표식이 안 바뀜: 덮어 설치해도 옛 게임이 실행됨"
print("update-ok")
