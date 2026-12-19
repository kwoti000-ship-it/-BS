#!/usr/bin/env python3
"""build.log에서 막힌 github archive URL을 찾아 git clone + git archive로 대신 채워 넣는다."""
import re, subprocess, sys, os, glob, shutil
proj = os.path.abspath(sys.argv[1])
log = open(os.path.join(proj, "build.log"), errors="ignore").read()
log = re.sub(r"\x1b\[[0-9;]*m", "", log)
urls = re.findall(r"Downloading (\w[\w\-]*) from (https://[^\s]+)", log)
if not urls and len(sys.argv) <= 3:
    print("no url"); sys.exit(1)
if not urls: urls=[("x","x")]
name, url = urls[-1]
if len(sys.argv) > 3:
    name, url = sys.argv[2], sys.argv[3]
# openssl.org -> github release asset
mo = re.match(r"https://www\.openssl\.org/source/(openssl-([\d.]+[a-z]?)\.tar\.gz)$", url)
if mo:
    base = mo.group(1)
    pk = glob.glob(os.path.join(proj, ".buildozer/android/platform/build-*/packages", name))[0]
    os.makedirs(pk, exist_ok=True)
    subprocess.check_call(["curl","-sSfL","-o",os.path.join(pk,base),f"https://github.com/openssl/openssl/releases/download/openssl-{mo.group(2)}/{base}"])
    open(os.path.join(pk, ".mark-"+base), "w").close()
    print("seeded", name, base); sys.exit(0)
if not url.startswith("https://github.com/"):
    print("unsupported host", url); sys.exit(2)
m = re.match(r"https://github\.com/([^/]+)/([^/]+)/archive/(?:refs/tags/|refs/heads/)?(.+?)(?:\.tar\.gz|\.zip)$", url)
if not m:
    print("unsupported", url); sys.exit(2)
owner, repo, ref = m.groups()
base = os.path.basename(url)
pk = glob.glob(os.path.join(proj, ".buildozer/android/platform/build-*/packages", name))[0]
os.makedirs(pk, exist_ok=True)
tmp = "/tmp/gh_" + f"{owner}_{repo}_{ref}".replace("/", "_")
shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run(["git","clone","-q","--depth","1","--branch",ref,f"https://github.com/{owner}/{repo}",tmp])
if r.returncode:
    r = subprocess.run(["bash","-c",f"git init -q {tmp} && cd {tmp} && git remote add o https://github.com/{owner}/{repo} && git fetch -q --depth 1 o {ref} && git checkout -q FETCH_HEAD"])
    if r.returncode: print("clone failed", url); sys.exit(3)
ver = ref.lstrip("v")
prefix = f"{repo}-{ver}"
out = os.path.join(pk, base)
fmt = "zip" if base.endswith(".zip") else "tar.gz"
subprocess.check_call(["git","-C",tmp,"archive","--format="+fmt,f"--prefix={prefix}/","-o",out,"HEAD"])
open(os.path.join(pk, ".mark-"+base), "w").close()
print("seeded", name, base, prefix)
