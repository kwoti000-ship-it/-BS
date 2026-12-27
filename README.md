# BS 유준스타즈

pygame 기반 브롤스타즈풍 게임. PC는 `.py` 한 개, 안드로이드는 APK.

PC 조작: WASD 이동 · 마우스 조준/왼쪽 클릭 공격 · 스페이스 자동 공격 · Q/E 스킬 · F 이동기 · ESC 일시정지 · F11 전체 화면

## 다운로드
**최신 APK 바로받기:** https://github.com/kwoti000-ship-it/-BS/raw/refs/heads/main/apk/yujun-stars-BS-latest.apk

> **V98 이상은 지우지 말고 덮어 설치하세요.** 티어·전적·설정이 그대로 남아요. V96 이하는 서명 키가 달라서 삭제한 뒤 새로 설치해야 해요.
>
> 폰을 바꾸거나 앱을 지워야 하면 먼저 `설정 → 기록 백업`에서 코드를 복사해 두세요 (V104부터).

(APK는 빌드할 때마다 `apk/yujun-stars-BS-latest.apk` 로 덮어써 올라와요)

## 구조
- `game/brawl_orig.py` — 원본 게임 (패치 전)
- `game/apply_patches.py` — `brawl_orig.py` → `brawl.py` 패치 (hud_patch → dc_patch → fix_patch → extra_patch 순으로 exec)
- `game/netplay.py` — 온라인 (MQTT 방코드 + UDP P2P, 락스텝, 호스트 보정). `BUILD` = 빌드 번호
- `game/touchui.py` / `dynui.py` / `rating.py` — 안드로이드 UI, 동적 UI, 레이팅
- `tools/make_pc_single.py` — PC용 단일 `.py` 생성
- `tools/buildloop.sh`, `tools/seedgh.py` — buildozer APK 빌드 (github 403 우회)
- `probe/` — buildozer 설정 (`buildozer.spec`, `main.py`, 아이콘)
- `tools/make_test_apk.py` — 공식 APK의 게임 파일만 바꿔 새 APK 생성 (버전 표식·버전 번호 자동 갱신)
- `tools/check_update.py` — 덮어 설치했을 때 새 게임이 실행되는지 검사. **통과하지 못하면 릴리스하지 말 것**
- `latest.json` — 게임이 시작할 때 읽는 최신 빌드 번호 (구버전 업데이트 팝업)

## 빌드
```bash
cd game && python3 apply_patches.py          # brawl.py 생성
cp brawl.py netplay.py touchui.py dynui.py rating.py ../probe/ && cp -r assets ../probe/
# PC 단일 파일
python3 tools/make_pc_single.py
# APK (buildozer 필요, 첫 빌드는 수십 분)
cd probe && bash ../tools/buildloop.sh .
```

## 새 버전 낼 때
1. `game/netplay.py`의 `BUILD` 올리기, `game/extra_patch.py`의 `PATCH_NOTES` 맨 위에 항목 추가
2. APK 빌드 후 `apk/yujun-stars-BS-latest.apk` 로 교체해서 커밋
3. `latest.json`의 `build` 를 같은 번호로 수정 → 구버전 실행 시 업데이트 팝업
