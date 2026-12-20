# evo — 유준스타즈 AI 자동 진화·티어·릴리스 파이프라인

신규 브롤러가 들어오거나 밸런스 패치가 돼도 **티어표 · 밴픽 AI 실력표 · 릴리스**가 데이터로 자동으로 맞춰지게 하는 도구 모음이야.
1대1과 경쟁전은 평지 맵이라 모든 시뮬은 평지 + 모드(녹아웃·젬그랩·핫존·하이스트) 기준으로 돌아.

## 한 번에 쓰는 순서

```bash
python3 evo/run.py auto --version 72 --minutes 60   # ← 이거 하나면 아래 전부 + 채택 판정 + 공식 릴리스까지
python3 evo/run.py status                        # 신규·변경 브롤러, 모드별 데이터 충분한지
python3 evo/run.py update --version 72 --minutes 60
#  → 지문 비교로 신규·변경 브롤러 찾기 → 그 브롤러 우선으로 1대1 병렬 시뮬 → 모드별 실력(BT) 재계산
#  → game/ai_tables.json(밴픽 AI 실력표) + tier_code.py(티어표) 재생성
python3 evo/ab.py draft --new v71 --base v70 --seeds 10 --seed0 7000   # 밴픽 A/B (전 모드, 경기 끝까지)
python3 evo/release.py --version 72 --title "제목" --item "개선|내용" --notes "latest.json 한 줄"
#  → BUILD·패치노트 → 동기화 2P/3P·메뉴·크래시(전 모드) 검사 → APK 빌드·크기·BUILD 확인 → PC용 PY
#  → v72/ 보관 + 공개 최신 APK + latest.json → 커밋·푸시. 검사 하나라도 실패하면 공개 파일은 안 건드림
```

## 파일

| 파일 | 하는 일 |
|---|---|
| `fingerprint.py` | 브롤러별 지문(그 id가 나오는 코드 줄 전부의 해시). 바뀐 브롤러의 옛 데이터는 자동 무효, 신규는 0판에서 시작 |
| `sweep.py` | 모드별 1대1 라운드 병렬 시뮬. 브롤러×모드마다 `target_per_mode`판이 될 때까지 모자란 곳부터 채움. `--shard i --nshards n`으로 여러 대에 나눠 돌림 |
| `fit.py` | 모드별 Bradley–Terry 실력 + 쌍별 상성(표본 수만큼만 믿는 보정) → `evo/data/tables.json`, `game/ai_tables.json` |
| `tier.py` | 실력표로 티어표 생성 (전체 = 4개 모드 평균, 모드별 티어, 예상 승률, 버전별 변동 기록) |
| `ab.py` | A/B 판정. 평지·경기 끝까지·같은 시드에서 진영과 선픽만 바꿈. `v71@경로.json`으로 실력표끼리도 비교 가능 |
| `crash.py` | 전 모드 크래시 검사 |
| `release.py` | 검사 → 빌드 → 공개 릴리스 |
| `run.py` | 위 단계를 묶은 명령 (`auto` = 변경 감지 → 시뮬 → 후보 실력표 A/B → 채택 시 교체 → 티어표 → 릴리스) |
| `report.py` | 분석 대시보드(analytics/) 재생성 |
| `data/config.json` | AI 태그(전투 AI가 바뀌면 올려서 옛 데이터 무효화), 목표 판 수, 티어 구간 |
| `data/duels/*.jsonl` | 원본 경기 기록 (지우지 말 것, 통계는 전부 여기서 다시 계산 가능) |

## 깃허브에서 돌리기 (여러 대 병렬)

`.github/workflows/evo-sweep.yml`: Actions 탭에서 **evo-sweep → Run workflow**를 누르면 16대가 나눠서 시뮬하고, 실력표를 다시 계산해서 저장소에 커밋해.
`game/brawl.py`가 바뀌어 푸시되면 자동으로 돌아. (APK 빌드는 로컬 `release.py`)

## 신규 브롤러·패치가 들어오면

- 지문이 바뀐 브롤러(스탯·스킬·판정 코드가 바뀜)와 신규 브롤러는 데이터가 0판에서 다시 시작해서 수집이 그쪽부터 몰림 (브롤러 1명당 모드별 40판, 총 160판 · 로컬 2코어 약 2~3분).
- 게임 안에서는 표에 없는 브롤러를 평균 실력으로 취급해서, 데이터가 쌓이기 전에도 밴픽·티어가 깨지지 않음 (티어표 기본 B).
- `auto` 한 번이면 새 브롤러가 실력표·티어표·밴픽에 반영된 버전이 공식 릴리스까지 나감.

## 규칙

- 전투 AI 코드를 바꾸면 `data/config.json`의 `ai_tag`를 올린다. 옛 시뮬은 전부 무효가 되고 새로 쌓는다.
- 새 버전 채택은 A/B로만: 탐색 + 새 시드 재검증 둘 다 이기고, 합친 95% 신뢰구간 하한이 50%를 넘을 때.
- 모든 결과는 AI 대 AI. 사람 상대 승률이 아니다.
