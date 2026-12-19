#!/bin/bash
# usage: buildloop.sh <projdir> ; github archive 403 이 나면 git으로 대체하고 재시도
cd "$1"
for i in $(seq 1 25); do
  buildozer -v android debug > build.log 2>&1
  rc=$?
  if ls bin/*.apk >/dev/null 2>&1 && [ $rc -eq 0 ]; then echo BUILD_OK; exit 0; fi
  if grep -q "Download failed: HTTP Error 403" build.log; then
    python3 /home/claude/bsapk/tools/seedgh.py . || { echo SEED_FAIL; exit 2; }
  else
    echo BUILD_FAIL_OTHER; exit 1
  fi
done
