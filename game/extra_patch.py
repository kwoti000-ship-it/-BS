# -*- coding: utf-8 -*-
# 패치노트 탭 / 동적 로딩 화면 / FPS (fix_patch 다음에 exec)

# ---- FPS: 한 프레임에 그리는 스킬 이펙트 수 상한 (최신 것 우선) ----
rep("    def draw_skill_fx(self):\n        for fx in self.skill_fx:\n",
    "    def draw_skill_fx(self):\n        for fx in self.skill_fx[-26:]:\n")

# ---- 메뉴 카드: 패치노트 ----
rep('    (pygame.K_6, "설정", "점멸 키 배치", (90, 90, 110)),\n]',
    '    (pygame.K_6, "설정", "점멸 키 배치", (90, 90, 110)),\n    (pygame.K_p, "패치노트", "최신 업데이트", (60, 140, 170)),\n    (pygame.K_t, "내 전적", "티어 · 플레이어 카드", (150, 110, 230)),\n]')
rep("    cw, ch, gap = 440, 210, 24\n    x0 = (WIDTH - (cw * 4 + gap * 3)) // 2\n", "    cw, ch, gap = 340, 200, 20\n    x0 = (WIDTH - (cw * 5 + gap * 4)) // 2\n")
rep("        r, c = divmod(i, 4)\n        out.append(pygame.Rect(x0 + c * (cw + gap), 215 + r * (ch + gap), cw, ch))", "        r, c = divmod(i, 5)\n        out.append(pygame.Rect(x0 + c * (cw + gap), 225 + r * (ch + gap), cw, ch))")
rep("                    elif event.key == pygame.K_o and NETPLAY is not None:\n",
    "                    elif event.key == pygame.K_p:\n                        _patchnotes_screen(screen, font)\n"
    "                    elif event.key == pygame.K_t:\n                        import rating as _rt\n                        _rt.stats_screen(screen)\n"
    "                    elif event.key == pygame.K_o and NETPLAY is not None:\n")

rep("_REMATCH = [None]\n\n\ndef main():\n", '''_REMATCH = [None]

PATCH_NOTES = [      # 최신이 맨 위. 새 빌드마다 맨 앞에 한 덩어리 추가
    {"ver": 85, "date": "2026-12-22", "title": "밴픽 AI: 실제 경기 방식으로 승률 계산 · 사람 출전 순서 카운터", "items": [
        ("AI", "밴픽이 실제 경기 규칙대로 승률 계산 — 녹아웃은 경기 전체 릴레이, 젬그랩·핫존은 라운드마다 1번부터 죽으면 다음 선수로 순환·3판 2선승, 보스 사냥은 라운드마다 시작 선수가 바뀜. 경쟁전 7,978경기 로그로 맞춤 (핫존 예측 오차 0.648→0.604)"),
        ("AI", "사람 상대: 네 출전 순서(고른 순서 그대로)를 보고 AI가 픽·출전 순서를 맞춤 — 순서가 고정된 상대에게 V84보다 +4.0%p (같은 판 1,200경기 비교)"),
        ("AI", "AI끼리 경쟁전 V84 상대 55.6% (1,200경기 · 탐색 55.4% / 재검증 55.8%)"),
        ("변경", "전투 판단 수치 23종(싸울지·뺄지 체력 기준, 엄폐 자리 고르기, 벽에 막힐 탄 무시, 스킬 사거리·대기, 목표 비중 등) 16,800판 시험 → 전부 50±1.5%로 효과 없어 넣지 않음"),
    ]},
    {"ver": 84, "date": "2026-12-22", "title": "밴픽 AI 강화(끝까지 내다보기·출전 순서) · 정밀 상성표 · 티어표 새 디자인", "items": [
        ("AI", "밴픽 새 방식: 남은 밴·픽까지 끝까지 내다보고 3명 릴레이 승률로 고름 + 상대 조합을 보고 출전 순서 최적화. V83 상대 경쟁전 63.1% (1,200경기)"),
        ("AI", "상성표 정밀 측정: 모드마다 상위 28명끼리 1대1 31,059판 (쌍 1,889개) — 강함 순위만으로는 안 보이던 상성까지 반영"),
        ("화면", "티어표 새 디자인 — 버전 ◀▶ 한 칸(버전 칩이 화면 밖으로 넘치던 문제), 칩마다 예상 승률 + 같은 티어 안 승률 순, 역할 필터(원거리·근접·서포트), 티어별 인원 수, 브롤러 누르면 모드별 티어·승률 칸과 변동 기록"),
    ]},
    {"ver": 83, "date": "2026-12-22", "title": "AI 전투 판단 강화(세크리파이스 대응) · 사람 상대 밴픽 · 멈춤 버그 수정", "items": [
        ("AI", "때리면 손해인 상대 상태를 시뮬 94만 판에서 자동으로 찾아 그동안 평타·스킬을 멈춤 — 세크리파이스 '통치자'(맞으면 회복+최대체력 증가), 차저 비상탈출, 아이젠 보호막, 고죠 각성 연출, 풀레이지 숨은 무적. 세크리파이스 상대 승률 59.5% (800판)"),
        ("AI", "밴픽: 이 기기 전적에서 네가 자주 이기는 캐릭(2판 이상·승률 높음)은 AI가 먼저 밴"),
        ("AI", "밴픽 실력표를 V81 AI 84,082판 기준으로 다시 계산 (V82 표 상대 경쟁전 52.8%)"),
        ("수정", "아이조 '애증의 앙코르' 배경음 정리 코드가 라운드 끝날 때마다 오디오 장치를 건드려 게임이 멈출 수 있던 문제"),
    ]},
    {"ver": 82, "date": "2026-12-22", "title": "경쟁전 밴픽 AI 강화 · 티어표 갱신 · 멈춤 버그 수정", "items": [
        ("AI", "경쟁전 밴픽 AI 강화 — 지금 밸런스로 V81 AI가 직접 1대1 41,293판을 시뮬해서 모드별 실력·상성표를 새로 계산 (예전 표: 7,645판·옛 밸런스). 같은 전투 AI끼리 밴픽만 바꿔도 경쟁전 71% 승"),
        ("AI", "V80 대비 경쟁전 통째(밴픽+전투) 85.4% 승 (클라우드 1,200경기) · 같은 캐릭터끼리 순수 전투 77% (1,200판)"),
        ("티어", "티어표 갱신 — V81 AI 84,082판 실측 기준 (37명 티어 변동)"),
        ("수정", "보두앵 '왕의 고통' 반사와 아이조 '시공 쉴드' 반사가 서로 끝없이 되돌아가 게임이 멈출 수 있던 문제"),
        ("수정", "절망 '영혼 연결' 피해 공유가 끝없이 반복될 수 있던 문제"),
    ]},
    {"ver": 81, "date": "2026-12-22", "title": "AI 대폭 강화(V80 대비 66.5%) + 새 오브 3종 · 오브 드랍 · 설정 6종", "items": [
        ("AI", "이동 계획: 날아오는 탄 궤적을 미리 계산해 피함, 피할 수 없는 탄은 점멸(F)·슬라이딩으로 회피"),
        ("AI", "조준: 상대 움직임을 실시간 학습해 예측 사격, 스킬도 예측 위치로"),
        ("AI", "핫존 구역 끝까지 유지, 쿨 짧은 스킬 연타, 하이스트 금고 보호막 땐 적 공격"),
        ("신규", "오브 3종: 체력(최대 체력 +6%) · 쿨감(스킬 쿨 -6%) · 관통(평타 관통)"),
        ("신규", "처치하면 상대가 먹은 오브 절반이 떨어짐"),
        ("설정", "화면 흔들림 세기 · 이펙트 품질(저사양) · FPS 제한/표시 · 조이스틱 크기/투명도/위치 · 왼손 모드"),
    ]},
    {"ver": 80, "date": "2026-12-22", "title": "경쟁전 튕김 수정 · 오브 영구 누적 · 새 시작 화면", "items": [
        ("수정", "경쟁전 밴픽 화면 튕김 (KeyError controller)"),
        ("수정", "앱 켤 때 '지난 실행 기록' 팝업이 다시 뜨던 문제 (APK가 옛 시작 파일을 쓰고 있었음)"),
        ("변경", "오브(공격력·공속·이속·사거리)가 그 판 내내 영구 누적"),
        ("개선", "앱 시작 로딩 화면: 로고 · 별빛 · 랜덤 팁"),
    ]},
    {"ver": 79, "date": "2026-12-22", "title": "밸런스 패치 19명", "items": [
        ("너프", "제로팽 체력·균열 쿨 · 샌즈 체력·피해 · 사신 피해·낫 쿨 · 사이타마 피해 · 네뷸로이드 블랙홀 쿨 · BAD 체력·Perfect 판정"),
        ("버프", "히구루마 체력·피해 · 폭렬술사 피해·역행 회복 · 아이젠 피해·경화수월 혼란 · 데스 크리에이터 · 건데빌 체력·피해"),
        ("버프", "불꽃병 · 절망 · 토지(주구 전환 쿨) · 오키나와 · 히트맨 · 스바루 · 요인 · 타락한 독병"),
    ]},
    {"ver": 78, "date": "2026-12-22", "title": "신캐 4종(BAD·혼돈 광대·데스데일건·드라고노프) + 하이퍼차지 15종", "items": [
        ("신캐", "BAD — 리듬 박자 Perfect 콤보, 춤추는 음표, 스포트라이트, 암전 킬링 파트"),
        ("신캐", "나는무작위적공격으로너를당황케하니까 — 랜덤 평타 11종, 혼돈의 룰렛, 랜덤 기분, 당황"),
        ("신캐", "데스데일건 — 6연발 리볼버 DEATH SHOT, 패닝, 죽음의 거래, 예측 조준"),
        ("신캐", "드라고노프 — 호흡 조절 저격, 거치 사격, 연막탄"),
        ("신규", "하이퍼차지 15종: 불꽃병·히구루마·절망·히트맨·저격수·탱커·모코밤·폭렬술사·아방가르드·클로드·이클립스·래그돌러·레인보우킹·마르쿠스·보이드 벌레"),
    ]},
    {"ver": 77, "date": "2026-12-21", "title": "신캐 옵디시언 + 밸런스 패치 14명", "items": [
        ("신캐", "옵디시언 — 열기 게이지, 3갈래 평타·용암탄, 급랭 결정, 용암 균열, 열 흡수, 용암 발자국"),
        ("버프", "마르쿠스 게이지 충전↑ · 보이드 벌레 똬리 틀기 · EXCUSEMESIR 반사 시 Pardon 충전"),
        ("버프", "절망 처형 피해·심연 확대 · 불꽃병 화상 2배·번짐 · 토지 체력↑·처치 시 사냥"),
        ("버프", "히구루마 유죄 시 스킬 봉인 · 레인저 원거리 피해↑ · 섀도우 피해·쿨 · 트릭스터 스왑 혼란"),
        ("버프", "데스 크리에이터 처치 스택 · 클로드 체력·쿨"),
        ("너프", "제로팡 체력 -10% · 리퍼 흡혈 감소"),
    ]},
    {"ver": 76, "date": "2026-12-21", "title": "신캐 그릭기프터 — 트로이 목마와 진짜 스파르타 병사", "items": [
        ("신캐", "그릭기프터 — 선물 투척 포장, 수상한 선물(무한 유지) 폭탄/병사/저주, 트로이 목마"),
        ("신규", "스파르타 병사 소환: 직접 달려가 창으로 싸우고 총알에 맞으면 쓰러짐"),
    ]},
    {"ver": 75, "date": "2026-12-21", "title": "신캐 4종: 마르쿠스·EXCUSEMESIR·보이드 벌레·라인전의 악마와 폭딜의 악마 + 상태이상 시각화", "items": [
        ("신캐", "마르쿠스 — 혁명가: 바리케이드, 호외 돌진, 혁명 게이지 단두대"),
        ("신캐", "EXCUSEMESIR — 영국 신사: 잠시만요 기절, 우산 반사, 티타임, 장갑 따귀"),
        ("신캐", "보이드 벌레 — 몸통 마디, 공허 잠행, 집어삼키기"),
        ("신캐", "라인전의 악마와 폭딜의 악마 — 폼 교대, 가로 벽, 3연 베기, 악마의 손"),
        ("화면", "신캐 전용 큰 스킬 이펙트, 기절·둔화·표적 등 상태이상 표시"),
        ("개선", "시작 시 지난 경기 결과 팝업 제거, 신캐 경기 시작 기술 안내"),
    ]},
    {"ver": 74, "date": "2026-12-21", "title": "신캐 삽티푸쓰·메모리패쳐 + 밸패 9명 + 티어표 자동 갱신", "items": [
        ("신규", "삽티푸쓰 — 흙 3발 삽질(맞으면 둔화·Q 쿨 감소) · 구덩이 파기(빠지면 기절) · 생매장(돌진해서 파묻기, 구덩이 콤보 시 2배) · 흙 갑옷 패시브"),
        ("신규", "메모리패쳐 — 헥스 패킷 3발 · 정수 오버플로(4타째 폭발+조작 반전) · 변수 고정(속박+쿨 +3초) · 값 덮어쓰기(최근 피해 되돌림)"),
        ("개선", "치터: 평타 약한 유도 · 체력 1300 · 6초마다 핵 회피"),
        ("개선", "탱커: 무한 장갑 스택 · 도발 상대 피해 30% 반사 · 체력 2400 · 쿨 9/11초"),
        ("개선", "불꽃병: 폭죽 불씨 7발 난사 · 번지는 불길 · 운석 화상 유도 · 체력 2000"),
        ("개선", "리기어드: 척력 방패로 탄 반사 · 트랩에 반사 탄 수만큼 폭발 · 체력 1600 · 평타 140"),
        ("개선", "히트맨: 연속 계약(헤드샷 연속 적중 시 쿨 절반·피해 증가) · 체력 25% 이하 처형 · 공속 0.55초"),
        ("개선", "수호자: 성역(회복·적 탄 감속·강타 사거리 2배) · 체력 2600 · 이속 190"),
        ("개선", "춘람: 평타 5타 회오리 · 천상강림 회오리 장판 · 체력 1500 · 평타 120"),
        ("개선", "절망: 심연 피해 흡수 · 그림자 회복 감소 · 이속 210"),
        ("개선", "마키마: 복종 계약(피해 절반 대신 받기) · 복종 상대 빵! 2배 + 사슬 쿨 초기화 · 이속 190"),
        ("변경", "티어표: 공식 빌드마다 깃허브 서버 1대1 실측으로 자동 갱신"),
    ]},
    {"ver": 73, "date": "2026-12-21", "title": "AI 업데이트(조준·하이스트·보스 사냥) + 티어표 보스사냥", "items": [
        ("개선", "보스 사냥 AI: 보스 체력과 상대 거리를 보고 보스 막타 노리기/상대 견제를 전환 (같은 캐릭터 미러 280판 165승 35무 80패)"),
        ("개선", "보스 사냥 밴픽: 보스 사냥 전용 1대1 실측표로 밴·픽 (기존 핫존 기준 밴픽 대비 160경기 112승 2무 46패)"),
        ("개선", "하이스트 AI: 금고 공격·수비 전환 기준 개선 (미러 297판 180승 3무 117패)"),
        ("개선", "전 모드 조준: 상대 이동을 0.08초 평균으로 읽어 지그재그 무빙에 덜 속음 (깃허브 서버 미러 1,200판 53%)"),
        ("변경", "티어표에 보스사냥 탭 추가, 전체 티어 = 5개 모드 평균, V73 AI로 1대1 시뮬 20,462판 다시 측정"),
        ("수정", "티어표 제목이 아래 설명 줄과 겹쳐 보이던 문제"),
    ]},
    {"ver": 71, "date": "2026-12-21", "title": "밴픽 AI 모드별 실측 · 티어표 전면 갱신", "items": [
        ("개선", "경쟁전 밴픽 AI가 모드별 1대1 시뮬 7,645판으로 계산한 실력·상성표를 씀 (V70 대비 256판 170승 86패, 핫존·젬그랩·하이스트에서 크게 우세)"),
        ("변경", "티어표를 모드별 실측으로 전면 갱신, 모드별(녹아웃·젬그랩·핫존·하이스트) 티어 보기 추가, 브롤러를 누르면 모드별 예상 승률 표시"),
        ("수정", "맵이 있는 모드에서 첫 스폰이 벽 안에 끼어 못 움직이던 문제"),
    ]},
    {"ver": 70, "date": "2026-12-21", "title": "경쟁전 밴픽 AI 개선", "items": [
        ("개선", "경쟁전 AI 밴픽이 데이터 표본 수만큼만 믿도록 보정하고, 선픽·후픽을 구분해서 상대에게 카운터당할 위험까지 계산 (공개된 밴·픽 정보만 사용)"),
        ("변경", "효과가 확인되지 않은 실험(상대 라인업 기반 출전 순서, 조준 예측 비율 변경, 회피·스킬 대기 수치)은 넣지 않음"),
    ]},
    {"ver": 69, "date": "2026-12-21", "title": "AI 기어·출전 순서 최적화 · 벽 크래시 수정", "items": [
        ("개선", "로컬 AI 기어를 생존 의지+체력으로 고정 (AI끼리 1대1 미러에서 랜덤 기어 대비 승률 우세 확인)"),
        ("개선", "경쟁전 AI 출전 순서를 모드 실측 강한 순으로 (릴레이 녹아웃에서 기존 순서 대비 우세 확인)"),
        ("수정", "AI가 벽 앞에서 우회 방향을 고르다 게임이 멈추던 크래시 수정"),
    ]},
    {"ver": 68, "date": "2026-12-21", "title": "승리 집중 AI · 모드별 픽", "items": [
        ("개선", "로컬 AI가 회피만 하지 않고 목표(핫존·젬·금고)와 승리에 집중 — 유리하면 몰아붙이고 불리할 때만 물러남"),
        ("개선", "밴픽 AI가 3대3 모드별 실측(2700판) 승률로 지금 모드에서 이기는 브롤러를 고름"),
        ("수정", "AI가 탄 회피·견제 이동 때문에 목표를 놓치던 문제 수정"),
    ]},
    {"ver": 67, "date": "2026-12-20", "title": "AI 강화 · 로컬 고수 AI · 스턴 인식", "items": [
        ("개선", "로컬 AI는 상대 스킬 준비 상태를 보고 사거리 밖으로 물러나고, 쿨타임 중에 틈을 노림 (온라인은 숨은 정보를 쓰지 않음)"),
        ("개선", "밴픽 AI가 실측 1대1 승률 행렬로 상대 조합 기준 기대 승률이 가장 높은 브롤러를 고름"),
        ("개선", "AI 탄 회피를 탄 궤적 기준으로 더 정확하게, 응급 대시 추가"),
        ("수정", "AI가 스킬 준비 상태를 잘못 읽어 엉뚱하게 움직이던 문제 수정"),
    ]},
    {"ver": 66, "date": "2026-12-20", "title": "신캐 비빔면·동성애의 왕 · 고수 AI · 밴픽 AI", "items": [
        ("신규", "비빔면 — 매운맛 누적 · 비벼비벼(소스 장판 + 달걀 폭발) · 후루룩(끌어당기기) · 와사비 샷"),
        ("신규", "명명백백한 동성애의 왕 — 무지개 6색 평타 · 무지개 행차 · 왕의 포고 · 레인보우 피날레"),
        ("개선", "사람 상대 AI 강화 — 집중 사격, 스킬 묵히지 않기, 탄 궤적 회피, 응급 대시, 스트레이핑, 거의 완벽한 예측 조준"),
        ("개선", "밴픽 AI가 실측 승률·상성·역할을 보고 고르고 가장 센 브롤러를 밴"),
        ("개선", "긴 이름표(예: 명명백백한 동성애의 왕)가 잘리지 않게 폭에 맞춤"),
        ("변경", "티어표에 비빔면(A)·동성애의 왕(B) 추가"),
    ]},
    {"ver": 65, "date": "2026-12-20", "title": "신캐 3종 · AI 강화 · 무적 버그 수정", "items": [
        ("신규", "슬래셔 — 상처 누적 · 갈고리 사슬 · 그림자 걸음(은신 중 평타 불가, 상대에게 안 보임)"),
        ("신규", "래그돌러 — 인간 포탄 · 인형 지뢰 · 죽은 척 패시브, 벽 쾅 + 볼링 연쇄"),
        ("신규", "논브레스 — 숨 게이지 · 오블리주(체력 희생 충격파) · 고음 샤우트, 평타는 음표 3발"),
        ("개선", "AI가 모드 목표(핫존·젬그랩·하이스트)에 맞게 움직이고 탄 회피도 좋아짐"),
        ("수정", "슬래셔·래그돌러 무적이 실제로 적용되도록 수정"),
        ("변경", "티어표에 신캐 3종 추가"),
    ]},
    {"ver": 64, "date": "2026-12-20", "title": "3팀 난전 · 샌즈 너프 · 티어표 갱신", "items": [
        ("신규", "온라인 3팀 난전 — 방장 포함 3명이 각자 한 팀으로 싸우는 모드 (랜덤 모드·평지 맵)"),
        ("너프", "샌즈 — 회피 확률 99.2% → 90%"),
        ("변경", "1대1 티어표 갱신 (AI 시뮬 승률 반영, 한 번에 한 단계까지만 이동)"),
        ("수정", "핀 저장이 안 되던 버그, 핀을 바꿔도 저장이 안 되던 버그"),
    ]},
    {"ver": 63, "date": "2026-12-20", "title": "킬로그 · 모드 HUD · 스킬 아이콘 · AI 드래프트", "items": [
        ("신규", "킬로그 — 화면 왼쪽 위에 누가 누구를 어떻게 잡았는지(평타·스킬·하이퍼·자기장·자멸) 아이콘으로 표시"),
        ("개선", "핫존·젬그랩·하이스트 상단 HUD — 시간/스코어/게이지/젬 수가 겹치지 않게 정리, 알약형 패널"),
        ("신규", "스킬 버튼 아이콘 — 모든 브롤러 스킬마다 종류(공격·사격·폭발·회복·방어·돌진·순간이동·강화·설치·소환·속박·기절·끌기·은신·궁극) 아이콘+이름"),
        ("개선", "황금 뱃지(x1.3)·적응 표시를 읽기 쉬운 알약형으로 교체"),
        ("신규", "경쟁전 로컬 — AI 가 밴/픽도 직접 함 (P2 차례 자동)"),
        ("개선", "평타 자동샷 — 항상 발사, 표적 선정(가깝고 약한 적·금고 포함)과 이동 예측을 똑똑하게"),
        ("수정", "핫존·젬그랩·하이스트에서 상대가 죽은 뒤 다음 브롤러가 안 나오던 버그"),
        ("수정", "아이젠이 만든 오브를 못 먹던 버그 (훈련장·젬그랩)"),
        ("변경", "소리 전부 제거 (효과음·배경음)"),
        ("수정", "진동 — 더 자연스럽게(피해 비율만큼 부드럽게), 안 되던 버그 수정, 설정에 '진동 테스트' 추가"),
    ]},
    {"ver": 62, "date": "2026-12-20", "title": "효과음 · 진동 · AI 개선 · 라인하르트", "items": [
        ("신규", "효과음 — 평타·피격·쓰러짐·스킬·대시·하이퍼·폭발·라운드/승패·버튼 소리 (코드로 합성, PC·폰 모두)"),
        ("신규", "폰 진동 — 내가 맞힐 때 톡, 맞을 때 세기에 따라, 쓰러질 때 길게 (설정에서 끄기 가능)"),
        ("변경", "설정 — 키 배치 화면 대신 효과음/배경음 크기 · 데미지 숫자 표시 · 진동 설정"),
        ("변경", "2P 토글 삭제 — 온라인을 뺀 모든 모드에서 나 말고는 전부 AI (경쟁전·3인용 상대도 AI)"),
        ("개선", "AI — 날아오는 탄 회피, 교전 중 좌우 이동, 저체력 후퇴, 놀고 있는 스킬 즉시 사용"),
        ("개선", "라인하르트 — 검성의 가호 스택(최대 3, 스택당 받는 피해 -8%), 삼연격(부채꼴), 가호 일격(관통), 용검 레이드 베기"),
        ("변경", "훈련장·1대1 연습장 — 선택에서 랜덤을 고르면 라운드마다 새로 뽑음"),
        ("개선", "온라인 — 판이 끝나면 6초 뒤 방으로 복귀 · ESC는 닷지(패배+벌점) 후 같이 방으로 복귀"),
        ("개선", "게임 시작 직후 FPS 한 자릿수 완화"),
    ]},
    {"ver": 61, "date": "2026-12-20", "title": "게임 시작 FPS 개선", "items": [
        ("개선", "게임 시작 직후 FPS가 한 자릿수로 나오던 문제 — 가벼운 확대 방식으로 시작하고 여유가 있으면 부드러운 확대로 올림"),
        ("개선", "시작 VS 연출 중 뒤 배경을 2프레임에 1번만 다시 그려 초반 렉 완화"),
    ]},
    {"ver": 60, "date": "2026-12-20", "title": "나오야·아방가르드 · 하이퍼 불꽃 · 맵 이탈 방지 · 티어 갱신", "items": [
        ("신규", "하이퍼차지 — 보라 불꽃 오라 + 평타가 속력에 맞춰 보라 불꽃 꼬리를 끎"),
        ("신캐", "나오야 — 투영주법 중 손이 닿은 적에게 규칙 부여(급회전하면 1초 동결) · 끝날 때 프레임 파쇄 + 평타 수만큼 프레임 카운터 · E 뒤 0.6초 되감기 재격 · 하이퍼엔 영역 「시포월궁전」"),
        ("신규", "아방가르드 슬라이딩 — 빙글 돌며 사방에 물감 자국을 뿌림"),
        ("신규", "1대1 연습장·훈련장 브롤러 선택에 검색 추가"),
        ("삭제", "킬캠 삭제"),
        ("수정", "대시·순간이동·넉백·벽 파괴로 맵 테두리 밖으로 나가던 버그 전부 차단 (벽 속에 낀 채 0.6초 넘으면 복귀)"),
        ("수정", "도트딜·장판딜 숫자가 0으로 뜨던 것 — 소수점을 모아서 표시"),
        ("수정", "핑이 낮은데 입력 지연이 450ms로 널뛰던 문제 수정 · 시작할 때 FPS 0 표시 수정 · 시작 VS 화면 가볍게"),
        ("티어", "1대1 AI 시뮬 승률을 반영해 티어표 갱신 (38명 변동)"),
    ]},
    {"ver": 59, "date": "2026-12-20", "title": "입력 지연 고착 수정", "items": [
        ("수정", "핑이 낮은데도 입력 지연이 450ms 넘게 고정되던 문제 수정 (폰 실기 미검증)"),
        ("온라인", "지연은 최근 핑 기준으로만 계산하고, 목표보다 높게 남아 있으면 멈춤 기록이 있어도 빠르게 내림"),
    ]},
    {"ver": 58, "date": "2026-12-20", "title": "렉 대폭 감소 (폰 프레임 · 온라인)", "items": [
        ("성능", "모바일 카메라 확대를 폰에 내장된 고속 스케일러(NEON)로 교체 — 화질은 그대로 부드럽고 훨씬 가벼움. 프레임이 빠듯한 폰은 자동으로 더 가벼운 확대로 전환"),
        ("성능", "스킬 이펙트·장판·대미지 숫자·체력/이름 글자·핀 아이콘 그리기 최적화 (이펙트 많은 판에서 2배 가까이 빨라짐)"),
        ("성능", "판 도중 메모리 정리(GC) 때문에 생기던 순간 끊김 감소"),
        ("온라인", "시간 맞추기 추가 — 내가 상대보다 앞서면 살짝만 늦춰 맞춤 → 딱딱 멈추는 렉 크게 감소"),
        ("온라인", "입력 지연을 핑 + 흔들림 + 상대 폰 프레임까지 보고 정함 (멈춤이 반복되면 바로 늘리고, 안정되면 다시 줄임)"),
        ("온라인", "IPv6 직접연결 추가 — LTE/5G 데이터끼리 릴레이 없이 바로 이어질 확률 ↑ (핑 감소)"),
        ("온라인", "새로 진행된 게 없으면 같은 화면을 다시 그리지 않음 → 발열·배터리 ↓, 오래 해도 덜 느려짐"),
        ("수정", "모바일에서 화면 흔들림이 안 보이던 문제 · 보스 사냥 안내 문구가 확대 화면에서 잘리던 문제"),
    ]},
    {"ver": 57, "date": "2026-12-20", "title": "보스 사냥 · 이클립스 · 동기화 복구", "items": [
        ("신규 모드", "보스 사냥 — 맵 가운데 중립 보스가 나오고, 막타를 친 쪽이 +34점과 20초간 공격력 +25%를 가져가요. 100점이면 라운드 승리 (경쟁전 룰렛 · 1대1 듀얼에 추가)"),
        ("신캐", "이클립스 — 월식 게이지로 상대 시야를 가리고, 일식으로 투명화, 달그림자로 뒤를 잡아요"),
        ("수정", "온라인에서 기기마다 계산이 달라 어긋나면 방장 상태로 자동 복구 (동기화 오류로 끊기지 않게)"),
        ("변경", "온라인 입력 지연 여유를 줄여 지연을 더 낮춤"),
    ]},
    {"ver": 56, "date": "2026-12-20", "title": "온라인 동기화 안정화", "items": [
        ("수정", "상대와 멀거나 통신사가 달라 지연이 클 때 10초쯤 뒤 '동기화 오류'가 뜨던 문제 — 게임 난수열을 네트워크·화면·UI와 완전히 분리"),
        ("수정", "지연이 클 때 입력 재전송이 빈 값으로 채워져 어긋나던 문제 (입력 기록 보관 15초로 확대)"),
        ("변경", "동기화 오류 판정을 더 신중하게 (일시적인 보정 지연으로는 경고가 뜨지 않음)"),
        ("신캐", "세이버·클로드 추가 · 모거 처형 · 톡식 가시 · 마그마 · 코코 장판 개편 · 클로드/아방가르드/렉스 타격감"),
    ]},
    {"ver": 55, "date": "2026-12-20", "title": "신규 세이버 · 클로드 · 킬캠", "items": [
        ("신캐", "세이버 — 3연참 콤보(횡베기→역베기→찌르기+검기 발사) · Q 받아치기: 0.5초 안에 맞으면 피해 무효 + 상대에게 순간 반격 · E 일섬: 무적 돌진 베기, 적중하면 바로 마무리 일격"),
        ("신캐", "클로드 — 맞출수록 쌓이는 맥락(+6%, 5스택에 긴 컨텍스트 1.8배) · Q 신중하게: 2초간 받는 피해 -60% + 회복 · E 검색: 직선 관통 + 출처 확인(받는 피해 +15%)"),
        ("신캐", "아방가르드 — 물감탄이 맵을 칠함 (내 물감 위: 이속·회복 / 적: 둔화·지속피해) · 4번째 평타 걸작 3갈래 · Q 전시회: 맵의 내 물감 전부 폭발(겹칠수록 강함) · E 붓질 대시로 물감 길"),
        ("신캐", "인도미누스 렉스 — 체력 3300 근접 포식자 · 위장 후 첫 공격 매복 기절 · 체력 50% 이하 적 물면 흡혈(사냥 본능) · 30% 이하 광폭화 · Q 포효(멀리 밀치기·침묵 + 3.5초 장갑) · E 직선 돌진 물기(기절·출혈)"),
        ("너프", "네뷸라 — 탄이 멀리 날아갈수록 피해 감소 (최대 -55%)"),
        ("신규", "킬캠 — 내가 쓰러지면 마지막 순간을 화면 위 작은 창에 슬로모션으로 (부활·진행엔 영향 없음)"),
        ("화면", "구버전은 강제 업데이트 안내창 — 다운로드 버튼으로 바로 이동"),
    ]},
    {"ver": 54, "date": "2026-12-20", "title": "신규 히트맨 · 티어 개편 · 토스 UI 2", "items": [
        ("버프", "암살자 — 적중하면 0.9초 은신"),
        ("신규", "사이커·아이조 — 날아오는 투사체를 잡아서 되던지기 (피해 1.3배, 1.3초마다)"),
        ("신규", "춘람 — 3번째 평타 삼연격 (1.9배 + 밀쳐내기) / 절망 — 3번 적중하면 다음 평타가 절망의 일격: S자로 날아가는 필중 보라 유령탄 (짧은 사거리, 1.5배 + 둔화 + 흡혈), 사거리 밖이면 작은 유령 소환"),
        ("신캐", "히트맨 (1대1 특화) — 3점사로 계약 스택(최대 5) · Q 헤드샷: 5스택이면 강화 + 체력 25% 이하 처형 · E 회피 구르기 + 짧은 잠입 기습"),
        ("변경", "티어를 12단계로 정리 (브론즈~유준스타) — 단계마다 엠블럼·매치업 카드·핀 장식이 확실히 달라짐"),
        ("변경", "티어 초기화 → 데이터 초기화: 티어·전적·핀·리더보드 기록까지 전부 삭제"),
        ("화면", "메인 메뉴 카드 · 경쟁전 픽창 · 추천 패널 · 모드 추첨 · 선픽 코인을 토스 스타일로 통일"),
        ("신규", "리더보드 모바일 전용 화면 (큰 카드, 상세 · 상성)"),
        ("신규", "경기 끝 화면: 배경 흐림 + 승패 카드 + 다시 플레이/메뉴 버튼"),
        ("변경", "픽 추천 — 티어표 + 실전 전적 + 상성 + 조합을 함께 계산"),
        ("화면", "관성 스크롤 · 깨지던 글자/이모지 수정 · 긴 이름 생략"),
        ("화면", "모바일 버튼 정리 (ESC · 검색 · 맵만)"),
        ("수정", "경쟁전 선픽 결정 때 키보드가 저절로 열리던 문제"),
        ("화면", "티어표는 티어가 바뀐 버전만 기록 · 추정이던 옛 기록 삭제"),
    ]},
    {"ver": 53, "date": "2026-12-20", "title": "토스 스타일 UI · 빠른 시작", "items": [
        ("화면", "UI 전체를 깔끔한 토스 스타일로 통일 (플랫 버튼 · 카드 · 부드러운 등장)"),
        ("신규", "1대1 연습장·훈련장 브롤러 선택 — 큰 카드 + 역할 탭 + 드래그 스크롤 + 랜덤"),
        ("신규", "경기 끝나면 화면에 '다시 플레이 / 메뉴로' 버튼 (모바일 OK)"),
        ("성능", "시작 로딩 화면 · 경기 전 로딩 제거 — 바로 시작"),
        ("변경", "윤석열 계엄군 — 역할별 대형(방패 앞, 호위 양옆, 정찰 회피), 얇고 빠른 소총, 군복 외형 · 윤석열이 잘 보이게 간격 확대"),
        ("수정", "메딕 머신건이 맞아도 풀리지 않던 문제"),
    ]},
    {"ver": 52, "date": "2026-12-20", "title": "윤석열 리메이크 · 메딕 머신건", "items": [
        ("변경", "윤석열 계엄 — 방패 계엄군(탄환 막음)·정찰 계엄군이 브롤러처럼 싸움 + 주변 원 안의 적 4.5초 감옥"),
        ("떡상", "메딕 — 15초간 안 맞으면 초고속 머신건 장전 (맞으면 해제), Q 오버힐은 보호막으로"),
        ("신규", "마키마 — 피해 받을 때마다 주변 적을 멀리 날림"),
        ("신규", "아이젠 — 평타 적중 시 10% 확률 경화수월 추가 피해 + 필드에 오브 생성"),
        ("변경", "요인·토우지 — 원래 스킬로 복구 + 체력·대미지 상향"),
        ("너프", "샌즈 회피 소폭 하향 · 고죠 무하한 범위/지속 아주 살짝 하향"),
        ("화면", "풀레이지 무적 상태가 잘 보이게 표시"),
        ("수정", "메딕 AI가 체력이 낮을 때 게임이 멈추던 오류"),
    ]},
    {"ver": 51, "date": "2026-12-20", "title": "온라인 안정화 · 120Hz", "items": [
        ("온라인", "입력 지연을 상위 10% 핑 + 흔들림 여유로 잡아 핑이 튀어도 멈춤 감소"),
        ("온라인", "밀렸을 때 한 번에 순간이동하지 않고 부드럽게 따라잡기"),
        ("온라인", "프레임 중간에도 패킷을 받아 반응 속도 향상"),
        ("성능", "온라인 입력 대기 시간 단축으로 FPS 향상 (프레임 제한 없음)"),
    ]},
    {"ver": 50, "date": "2026-12-20", "title": "1대1 티어표 탭", "items": [
        ("신규", "티어표 탭 — 1대1 기준 S+~D, 버전 칩을 눌러 패치별 티어 변동 확인"),
        ("신규", "패치마다 ▲ 상승 / ▼ 하락 표시, 브롤러를 누르면 버전별 변동 기록"),
    ]},
    {"ver": 49, "date": "2026-12-20", "title": "슬라이딩 확대 · 서브 스킬", "items": [
        ("신규", "슬라이딩 — 샤이닝 가디언(지나간 길에 방어막 장판) · 레인하르트(끝에 방패 밀치기) · 아카니(이동만) · 스바루(공속·이속 버프) · 시로니(슬라이딩 중 회피) · 아오니(출혈) · 스쿠나(끝에 참격 2발)"),
        ("신규", "트래퍼 — 슬라이딩하며 함정 3개 설치 / 뱅가드 — 슬라이딩 직후 첫 평타 강화"),
        ("신규", "타락한 톡식 — 독 오라 중엔 슬라이딩 쿨타임 절반"),
        ("버프", "죽음의 창시자 — 체력이 낮을수록 평타 탄이 늘어남 (최대 +3)"),
        ("버프", "에르세우스 — 반사 성공 시 3초간 공속·이속 증가"),
        ("버프", "요루 — 소환된 악마가 죽을 때 폭발"),
    ]},
    {"ver": 48, "date": "2026-12-20", "title": "슬라이딩 버튼 입력 수정", "items": [
        ("수정", "슬라이딩 버튼을 눌러도 반응하지 않던 문제 (오프라인/로컬 입력 연결)"),
    ]},
    {"ver": 47, "date": "2026-12-20", "title": "슬라이딩 수정 · 수류탄", "items": [
        ("수정", "슬라이딩 — 이동 방향으로 일자로 스르륵 미끄러지다 서서히 멈춤 (적을 스치면 대미지+슬로우)"),
        ("변경", "그레네이더 수류탄 — 사거리 제한 없이 4번 튕길 때까지 날아감"),
    ]},
    {"ver": 46, "date": "2026-12-20", "title": "슬라이딩 · 브롤러 대규모 밸런스", "items": [
        ("신규", "슬라이딩 버튼 — 브루저·뱅가드·타락한 톡식·트래퍼 (경로상 적에게 대미지+슬로우)"),
        ("떡상", "브루저 — 체력 1000→1500, 대미지 130→170"),
        ("버프", "나오야 — 스킬 패널티 제거, 투영주법 끝에 지나온 궤적이 잔상 폭발"),
        ("버프", "마허라·스쿠나 — 평타와 별개로 관통 참격 발사"),
        ("버프", "레제 — Q 4회·더 빠르고 강하게, 평타에 출혈·시한폭탄·피흡"),
        ("버프", "볼드윈 4세 — 평타 범위 강화, 이동 트레일 대미지"),
        ("버프", "몽거 — 평타가 날다가 두 갈래로 분열"),
        ("변경", "요인 — 스킬 리메이크 (Q 그림자 베기 / E 그림자 난사)"),
        ("버프", "토우지 — 평타 초고속 슬래시+슬로우, 스킬 리메이크"),
        ("버프", "스톰 — 적중 시 방어막 / 프로스트 — 평타 얼음 장판 / 메딕 — E 장판 위 오브"),
        ("버프", "죽음의 창시자 — 체력 3200→4300"),
        ("버프", "에르세우스 — 25% 확률로 투사체 반사"),
        ("버프", "요루 — 소환된 전쟁 악마 지속시간 10초→16초"),
        ("버프", "그레네이더 — Q 수류탄 5발→8발, 3회 이상 튕김"),
        ("너프", "죠고 — 대미지 +30% → +20%"),
        ("수정", "AI 길찾기 크래시 / 지난 실행 기록 팝업 완전 제거"),
    ]},
    {"ver": 45, "date": "2026-12-20", "title": "밸런스 패치 · 화면 안정화 · 새 로딩", "items": [
        ("버프", "죠고 — 대미지 +30%, 평타가 폭발하는 파이어볼로 리메이크 (스플래시 + 용암)"),
        ("버프", "죠고 개관철위산 리메이크 — 범위·지속·DPS 강화, 전개 순간 분화, 화산탄 낙하"),
        ("버프", "광란의 노래 — 평타 2번 맞출 때마다 평타 탄이 1개씩 늘어남 (최대 +6)"),
        ("버프", "덴지 — 25% 확률로 상대 투사체를 반사"),
        ("버프", "저격수 — 평타에 약한 유도 기능"),
        ("버프", "트릭스터 — 대쉬 시 체력 12% 회복, 평타 적중 시 5% 회복"),
        ("버프", "히구루마 — 평타 대미지 105 → 140"),
        ("버프", "정찰병 — 새 패시브 '표적 각인': 같은 적 연속 적중 시 피해 증가, 4번째에 폭발 사격 + 가속"),
        ("버프", "코코 — 초콜릿 볼이 멈춰서 7초간 지뢰처럼 남음 (최대 6개)"),
        ("변경", "샌즈 — 회피 확률 상향 (맞을 확률 1.75배 감소)"),
        ("너프", "풀레이지 — 안티에임 회피 35% → 25%, 숨은 무적 1.5초 → 0.8초"),
        ("수정", "무적쉴드 카운터의 대미지가 기록되지 않던 버그"),
        ("변경", "독가스 대미지가 최대 체력 비례(초당 8%)로"),
        ("개선", "화면 흔들림·섬광 대폭 완화, 대사 자막 위치 이동, HUD 숫자 정리"),
        ("개선", "새 로딩 화면 (내 티어 엠블럼 · 물결 로고 · 별가루), 이전 실행 로그 팝업 제거"),
    ]},
    {"ver": 44, "date": "2026-12-20", "title": "온라인 팀전 · 핀 슬롯 · 텍스트 대개편", "items": [
        ("신규", "온라인 팀전 — 방장이 2~6명 인원 조절, 홀수면 AI가 채움, 라인업을 팀원끼리 릴레이로 나눠 조종"),
        ("신규", "경쟁전 팀 픽 — 팀원 누구나 밴/픽, 먼저 누른 사람으로 확정"),
        ("신규", "온라인 전용 모드 '원샷' (대미지 4배)"),
        ("신규", "핀 16종 추가 + 매판 랜덤 획득 + 티어 전용 핀 · 내 전적에서 핀 슬롯 지정"),
        ("신규", "티어 27단계로 촘촘하게 · 전적에서 티어 누르면 매치업 카드 체험"),
        ("개선", "매치업 카드 티어별로 훨씬 화려하게 (광채·불꽃·빛줄기·보석)"),
        ("개선", "대미지 숫자 누적 합계로 크게 · 짧은 효과는 캐릭터 위 · 대사는 중앙 아래 자막"),
        ("개선", "모바일 굵은 폰트(Black) · 이동 중 핀 동시 터치 · 핀 단축키 제거"),
        ("개선", "Q/E/F 쿨타임 게이지 · E 꾹 누르면 연타 · 이동 방향 표시 · 모든 모드 카메라 줌"),
        ("개선", "오브 한국어 이름 + 새 구슬 그래픽 + 버프 표시"),
        ("개선", "P2P 대폭 강화 — 중복 전송, 빠른 재전송, 상위 핑 기준 지연, NAT 유지, 끊김 감지 단축"),
        ("수정", "1대1 듀얼에서 하이스트가 안 나오던 버그"),
    ]},
    {"ver": 43, "date": "2026-12-20", "title": "매치업 카드 · 전적 · 티어 대확장", "items": [
        ("신규", "경기/라운드 시작마다 매치업 카드 연출 (브롤러 외형 + 티어 엠블럼)"),
        ("신규", "내 전적 탭 — 플레이어 카드, 레이팅 그래프, 최근 경기, 전체 티어표"),
        ("신규", "티어 17단계로 확장 (천상·은하·우주·유준스타) + 티어마다 I·II·III 디비전"),
        ("개선", "레이팅 개선 — 승급 직후 강등 보호, 연승 보너스, 구간별 K값"),
        ("개선", "상대가 나가면 승리, 내가 중간에 나가거나 앱을 끄면 패배(Elo 감점)"),
        ("개선", "경쟁전 픽창 카드 크게 (한 화면에 적게, 이름 두 줄)"),
        ("개선", "인게임 라인업 표시를 얇은 한 줄로 축소"),
        ("개선", "핀(이모티콘) 새로 그림 + 움직이는 애니메이션"),
        ("성능", "모바일 FPS 60 고정 해제, V싱크 끔 / P2P 전송 지연 추가 단축"),
    ]},
    {"ver": 42, "date": "2026-12-20", "title": "온라인 · 성능 · 화면 업데이트", "items": [
        ("신규", "패치노트 탭 — 최신이 맨 위, 스크롤하면 이전 버전"),
        ("신규", "동적 로딩 화면 (궤도 로더, 진행 바, 랜덤 팁)"),
        ("온라인", "입력 지연을 더 낮게 시작하고, 끊기면 바로 올라가요"),
        ("온라인", "호스트 기준 위치 보정을 초당 6번으로 늘려 동기화 안정"),
        ("성능", "라인업 패널 · 이펙트 그리기 최적화로 FPS 향상"),
        ("신규", "경쟁전 픽창: 정렬(출시순/유형별) + 즐겨찾기 하트 (즐겨찾기는 항상 맨 앞)"),
        ("신규", "구버전이면 시작할 때 업데이트 팝업"),
        ("수정", "죽음의 창시자 해골이 간헐적으로 게임을 멈추게 하던 오류"),
    ]},
    {"ver": 41, "date": "2026-12-20", "title": "버전 확인 · 버그 수정", "items": [
        ("온라인", "빌드 번호가 다르면 방에 못 들어가요 (구버전 차단)"),
        ("수정", "무적쉴드 카운터: 공격으로도 하이퍼차지가 차요"),
        ("수정", "죽음의 창시자 머리 색이 팀 색을 따라가요"),
        ("밸런스", "죽음의 창시자 너프"),
    ]},
    {"ver": 40, "date": "2026-12-19", "title": "동기화 · 모바일 화면", "items": [
        ("온라인", "호스트 기준 상태 보정으로 동기화 어긋남 개선"),
        ("화면", "모바일 스킬 쿨타임 · 체력바 · 라인업 카드 확대"),
    ]},
    {"ver": 38, "date": "2026-12-19", "title": "레이팅", "items": [
        ("신규", "경쟁전 · 온라인 1대1 끝에 체스식 레이팅 결과 화면"),
    ]},
]
_PN_COL = {"신캐": (255, 196, 0), "떡상": (0, 220, 120), "급락": (255, 70, 70), "버프": (90, 200, 255), "너프": (255, 120, 120), "변경": (200, 170, 255), "신규": (110, 220, 140), "온라인": (110, 170, 255), "성능": (255, 200, 90),
           "수정": (255, 140, 140), "밸런스": (200, 150, 255), "화면": (120, 220, 230)}


def _ui_for_screen():
    import dynui as _dy
    ui = _MENU_UI[0]
    if ui is None or ui.W != WIDTH:
        ui = _MENU_UI[0] = _dy.DynUI(WIDTH, HEIGHT)
    return ui


def _patchnotes_screen(screen, font):
    import time as _t
    ui = _ui_for_screen()
    clk = pygame.time.Clock()
    t0 = _t.time()
    back = pygame.Rect(WIDTH // 2 - 130, HEIGHT - 110, 260, 70)
    panel = pygame.Rect(WIDTH // 2 - 560, 170, 1120, HEIGHT - 310)
    HEAD, ROW, GAP = 92, 62, 26
    total = sum(HEAD + len(v["items"]) * ROW + GAP for v in PATCH_NOTES) + 20
    view_h = panel.h - 20
    maxs = max(0, total - view_h)
    tgt = cur = 0.0
    drag = None
    while True:
        dt = clk.tick(60) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_p):
                    return
                if ev.key == pygame.K_DOWN: tgt += 90
                elif ev.key == pygame.K_UP: tgt -= 90
                elif ev.key == pygame.K_PAGEDOWN or ev.key == pygame.K_SPACE: tgt += view_h * 0.8
                elif ev.key == pygame.K_PAGEUP: tgt -= view_h * 0.8
                elif ev.key == pygame.K_HOME: tgt = 0
                elif ev.key == pygame.K_END: tgt = maxs
            elif ev.type == pygame.MOUSEWHEEL:
                tgt -= ev.y * 110
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) in (4, 5):
                tgt += -110 if ev.button == 4 else 110
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    ui.press("pn_back")
                    return
                if panel.collidepoint(ev.pos):
                    drag = (ev.pos[1], tgt)
            elif ev.type == pygame.MOUSEMOTION and drag is not None:
                tgt = drag[1] - (ev.pos[1] - drag[0])
                cur = tgt
            elif ev.type == pygame.MOUSEBUTTONUP:
                drag = None
        tgt = max(0.0, min(float(maxs), tgt))
        cur += (tgt - cur) * min(1.0, dt * 14.0)
        now = _t.time() - t0
        ui.update_mouse()
        ui.background(screen)
        ui.title(screen, "패치노트", (WIDTH // 2, 50), 80)
        ui.text(screen, "최신 업데이트가 맨 위예요 · 아래로 스크롤하면 이전 버전", (WIDTH // 2, 126), 26, (170, 190, 235), center=True, bold=False)
        ui.panel(screen, panel)
        screen.set_clip(panel.inflate(-6, -10))
        y = panel.y + 14 - int(cur)
        for vi, v in enumerate(PATCH_NOTES):
            fade = max(0.0, min(1.0, (now - vi * 0.12) * 3.0))
            if fade > 0 and y + HEAD > panel.y and y < panel.bottom:
                tagc = (255, 220, 120) if vi == 0 else (190, 200, 230)
                ui.text(screen, "v%d   ·   %s" % (v["ver"], v["date"]), (panel.x + 36, y + 4), 42 if vi == 0 else 36, tagc)
                if vi == 0:
                    nb = pygame.Rect(panel.right - 150, y + 8, 110, 40)
                    pygame.draw.rect(screen, (60, 150, 90), nb, border_radius=12)
                    ui.text(screen, "NEW", (nb.centerx, nb.y + 4), 28, (235, 255, 240), center=True, shadow=False)
                ui.text(screen, v["title"], (panel.x + 36, y + 52), 28, (150, 175, 225), bold=False)
            y += HEAD
            for i, (tag, txt) in enumerate(v["items"]):
                if y + ROW > panel.y and y < panel.bottom:
                    k = max(0.0, min(1.0, (now - 0.1 - (vi * 3 + i) * 0.05) * 4.0)) if vi == 0 else 1.0
                    k = 1 - (1 - k) ** 3
                    if k > 0:
                        x = panel.x + 36 + int((1 - k) * 80)
                        col = _PN_COL.get(tag, (200, 200, 200))
                        chip = pygame.Rect(x, y, 112, ROW - 14)
                        pygame.draw.rect(screen, tuple(int(c * 0.35) for c in col), chip, border_radius=14)
                        pygame.draw.rect(screen, col, chip, 2, border_radius=14)
                        ui.text(screen, tag, (chip.centerx, chip.y + (chip.h - 30) // 2), 26, col, center=True, shadow=False)
                        _tx = x + 134
                        if tag == "신캐":
                            _nb = pygame.Rect(_tx, y + 6, 74, ROW - 26)
                            _pl = 0.5 + 0.5 * math.sin(now * 6)
                            pygame.draw.rect(screen, (255, int(170 + 50 * _pl), 0), _nb, border_radius=12)
                            ui.text(screen, "NEW", (_nb.centerx, _nb.y + (_nb.h - 26) // 2), 24, (40, 20, 0), center=True, shadow=False)
                            _tx = _nb.right + 14
                        elif tag in ("떡상", "급락"):
                            _ax, _ay = _tx + 14, y + (ROW - 14) // 2
                            _bb = int(3 * math.sin(now * 7))
                            if tag == "떡상":
                                pygame.draw.polygon(screen, col, [(_ax - 12, _ay + 8 + _bb), (_ax + 12, _ay + 8 + _bb), (_ax, _ay - 12 + _bb)])
                            else:
                                pygame.draw.polygon(screen, col, [(_ax - 12, _ay - 8 - _bb), (_ax + 12, _ay - 8 - _bb), (_ax, _ay + 12 - _bb)])
                            _tx += 40
                        ui.text(screen, txt, (_tx, y + (ROW - 14 - 32) // 2), 30, (235, 240, 255), shadow=False)
                y += ROW
            y += GAP
        screen.set_clip(None)
        if maxs > 0:        # 스크롤바
            bh = max(50, int(view_h * view_h / total))
            by = panel.y + 10 + int((view_h - bh) * (cur / maxs))
            pygame.draw.rect(screen, (60, 72, 130), (panel.right - 14, panel.y + 10, 6, view_h), border_radius=3)
            pygame.draw.rect(screen, (150, 175, 255), (panel.right - 14, by, 6, bh), border_radius=3)
        ui.button(screen, back, "돌아가기", "pn_back", (60, 140, 170), size=38)
        ui.draw_toasts(screen)
        pygame.display.flip()


_LOAD_TIPS = [
    "팁: 핑이 높으면 입력 지연이 자동으로 늘어나요",
    "팁: 하이퍼차지는 공격으로도 충전돼요",
    "팁: 온라인 경기는 레이팅에 반영돼요",
    "팁: 방 안에서 퀵채팅과 핀으로 팀과 소통해요",
    "팁: 부쉬 안에 숨으면 적에게 잘 보이지 않아요",
    "팁: 점멸 키는 설정에서 바꿀 수 있어요",
]


_LF = {}


def _ui_font_big(sz):
    f = _LF.get(sz)
    if f is None:
        f = _LF[sz] = pygame.font.SysFont("malgungothic", sz, bold=True)
    return f


def _loading_screen(screen, steps, min_time=1.5):
    """steps: [(라벨, 함수)] — 실제 준비 작업을 하나씩 하면서 진행 바를 부드럽게 채운다."""
    import time as _t
    ui = _ui_for_screen()
    clk = pygame.time.Clock()
    t0 = _t.time()
    prog, i, n = 0.0, 0, max(1, len(steps))
    cx, cy = WIDTH // 2, HEIGHT // 2 - 20
    bw = 640
    bar = pygame.Rect(cx - bw // 2, cy + 178, bw, 26)
    tip0 = random.randrange(len(_LOAD_TIPS))
    label = steps[0][0] if steps else ""
    last = t0
    while True:
        dt = clk.tick(60) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
        now = _t.time() - t0
        if i < len(steps) and prog >= i / n - 0.02:
            label = steps[i][0]
            try:
                steps[i][1]()
            except Exception:
                pass
            i += 1
        goal = min(i / n, now / min_time)
        prog += (goal - prog) * min(1.0, dt * 9.0)
        ui.background(screen)
        # 떠오르는 별가루
        for k in range(46):
            sp = 0.3 + (k * 37 % 100) / 100.0
            px = (k * 263 + int(math.sin(now * 0.7 + k) * 30)) % WIDTH
            py = HEIGHT - ((now * 90 * sp + k * 151) % (HEIGHT + 40))
            al = 90 + int(120 * (0.5 + 0.5 * math.sin(now * 3 + k)))
            pygame.draw.circle(screen, (min(255, 120 + k * 3), 170, 255), (int(px), int(py)), 1 + k % 3)
        # 로고: 글자마다 물결 + 광채
        _lt = "BS 유준스타즈"
        _lf = _ui_font_big(92)
        _ws = [_lf.render(ch, True, (255, 236, 150)) for ch in _lt]
        _tw = sum(w.get_width() for w in _ws)
        _x = cx - _tw // 2
        for _k, _w in enumerate(_ws):
            _yy = cy - 230 + int(10 * math.sin(now * 4 - _k * 0.5))
            _gl = _lf.render(_lt[_k], True, (255, 150, 60))
            for _dx, _dy in ((-3, 0), (3, 0), (0, -3), (0, 4)):
                screen.blit(_gl, (_x + _dx, _yy + _dy))
            screen.blit(_w, (_x, _yy))
            _x += _w.get_width()
        # 내 티어 엠블럼 + 이중 회전 링
        try:
            import rating as _rt
            _ti = _rt.tier_of(_rt.my_rating())
            _col = _rt.tier_color(_ti, now)
        except Exception:
            _rt, _ti, _col = None, 0, (120, 160, 255)
        for _q, (_rad, _sp, _n) in enumerate(((92, 1.6, 3), (110, -1.1, 5))):
            for _k in range(_n):
                _a0 = now * _sp + _k * 2 * math.pi / _n
                _rc = pygame.Rect(cx - _rad, cy - _rad, _rad * 2, _rad * 2)
                pygame.draw.arc(screen, _col if _q == 0 else (120, 160, 255), _rc, _a0, _a0 + 0.9, 5 - _q * 2)
        if _rt is not None:
            try:
                _rt.draw_emblem(screen, cx, cy - 6, int(58 + 4 * math.sin(now * 3)), _ti, now)
            except Exception:
                pass
        pct = int(prog * 100)
        ui.text(screen, "%d%%" % pct, (cx, cy + 122), 38, (255, 255, 255), center=True)
        # 진행 바 + 흐르는 빛
        pygame.draw.rect(screen, (24, 30, 62), bar, border_radius=13)
        fw = int(bar.w * prog)
        if fw > 8:
            fr = pygame.Rect(bar.x, bar.y, fw, bar.h)
            pygame.draw.rect(screen, (int(90 + 40 * prog), int(150 + 90 * prog), 255), fr, border_radius=13)
            sx = bar.x + int((now * 420) % (fw + 120)) - 60
            sh = pygame.Rect(max(bar.x, sx), bar.y + 3, 38, bar.h - 6).clip(fr)
            if sh.w > 0:
                pygame.draw.rect(screen, (235, 245, 255), sh, border_radius=8)
        pygame.draw.rect(screen, (110, 130, 210), bar, 2, border_radius=13)
        dots = "." * (int(now * 3) % 4)
        ui.text(screen, label + dots, (cx, bar.bottom + 18), 30, (170, 190, 235), center=True, bold=False)
        ui.text(screen, _LOAD_TIPS[(tip0 + int(now / 1.8)) % len(_LOAD_TIPS)], (cx, HEIGHT - 120), 30, (255, 220, 140), center=True, bold=False)
        pygame.display.flip()
        if i >= len(steps) and now >= min_time and prog > 0.995:
            return


def main():
''')

# ---- 시작 로딩 화면 (실제 캐시 준비) ----
rep("    key_config = load_key_config()\n    \n    while True:\n        TOUCHUI.in_match = False\n",
'''    key_config = load_key_config()

    def _warm_fonts():
        for _s in (15, 18, 19, 20, 24, 26, 28, 30, 32, 34, 38, 40, 44, 60, 84):
            _lobby_font(_s)

    def _warm_ui():
        _u = _ui_for_screen()
        _u.update_mouse()

    def _warm_net():
        if NETPLAY is not None:
            try:
                NETPLAY.probe_brokers()
            except Exception:
                pass

    _loading_screen(screen, [("글꼴 준비", _warm_fonts), ("화면 효과 준비", _warm_ui), ("온라인 모듈 준비", _warm_net), ("거의 다 됐어요", lambda: None)], 1.6)
    try:
        import rating as _rt0
        _pr = _rt0.settle_pending()          # 지난번 경기 도중 강제 종료했으면 패배 처리
        if _pr is not None:
            _rt0.show_blocking(screen, _pr, 6.0)
    except Exception:
        pass

    while True:
        TOUCHUI.in_match = False
''')

# ---- 오프라인 매치 진입 로딩 (온라인은 지연 없음) ----
rep("            TOUCHUI.in_match = True\n            while running:\n                if online_sess is not None:\n",
    "            TOUCHUI.in_match = True\n"
    "            if online_sess is None:\n                _loading_screen(screen, [(\"전장 준비\", lambda: None), (\"브롤러 소환\", lambda: None)], 0.7)\n"
    "            while running:\n                if online_sess is not None:\n")

# ---- 구버전 팝업: 시작할 때 최신 빌드 번호(latest.json)를 확인 ----

rep("_REMATCH = [None]\n\nPATCH_NOTES = [", '''_REMATCH = [None]


UPDATE_URL = "https://raw.githubusercontent.com/kwoti000-ship-it/-BS/main/latest.json"
RELEASE_URL = "https://github.com/kwoti000-ship-it/-BS/releases/latest"
_UPD = {"info": None, "shown_t": None, "dismissed": False}


def _my_build():
    return getattr(NETPLAY, "BUILD", 0) if NETPLAY is not None else 0


def _outdated():
    pn = getattr(NETPLAY, "PEER_NEWER", 0) if NETPLAY is not None else 0
    if pn > _my_build():
        _note_peer_build(pn)
    i = _UPD["info"]
    return bool(i) and int(i.get("build", 0)) > _my_build()


def _check_update_async():
    import threading

    def fetch(url):
        import urllib.request, json as _j, ssl, time as _t
        req = urllib.request.Request(url + ("&" if "?" in url else "?") + "t=%d" % int(_t.time()),
                                     headers={"User-Agent": "yujun-bs", "Cache-Control": "no-cache"})
        ctxs = [None]
        try:
            ctxs.append(ssl._create_unverified_context())     # 안드로이드엔 인증서 묶음이 없어서 검증이 실패할 수 있음
        except Exception:
            pass
        for c in ctxs:
            try:
                with urllib.request.urlopen(req, timeout=5, context=c) as r:
                    d = _j.loads(r.read().decode("utf-8"))
                if isinstance(d, dict) and "build" in d:
                    return d
            except Exception:
                continue
        return None

    def run():
        import time as _t
        urls = [UPDATE_URL,
                "https://github.com/kwoti000-ship-it/-BS/raw/refs/heads/main/latest.json",
                "https://cdn.jsdelivr.net/gh/kwoti000-ship-it/-BS@main/latest.json"]
        for _ in range(30):                     # 실패하면 잠깐 쉬고 계속 재시도 (게임 켜둔 동안)
            best = None
            for u in urls:
                d = fetch(u)
                if d and (best is None or int(d.get("build", 0)) > int(best.get("build", 0))):
                    best = d
            if best:
                cur = _UPD.get("info")
                if not cur or int(best.get("build", 0)) >= int(cur.get("build", 0)):
                    _UPD["info"] = best
            _t.sleep(20 if best else 6)
    threading.Thread(target=run, daemon=True).start()


def _note_peer_build(b):
    """온라인에서 만난 상대가 더 높은 빌드면 그것만으로도 구버전 판정"""
    cur = _UPD.get("info") or {}
    if int(b) > int(cur.get("build", 0)):
        _UPD["info"] = {"build": int(b), "url": cur.get("url", "https://github.com/kwoti000-ship-it/-BS/raw/refs/heads/main/apk/yujun-stars-BS-latest.apk"), "notes": "상대가 더 최신 버전이에요"}


def _upd_rects():
    pw, ph = 900, 420
    p = pygame.Rect((WIDTH - pw) // 2, (HEIGHT - ph) // 2, pw, ph)
    return p, pygame.Rect(p.x + 60, p.bottom - 110, 380, 76), pygame.Rect(p.right - 440, p.bottom - 110, 380, 76)


def _open_release():
    url = (_UPD["info"] or {}).get("url") or RELEASE_URL
    try:
        import webbrowser
        webbrowser.open(url)
    except Exception:
        pass


def _draw_update_popup(screen, ui):
    if not _outdated() or _UPD["dismissed"]:
        return
    import time as _t
    if _UPD["shown_t"] is None:
        _UPD["shown_t"] = _t.time()
    k = min(1.0, (_t.time() - _UPD["shown_t"]) * 4.0)
    k = 1 - (1 - k) ** 3
    ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ov.fill((10, 10, 14, int(238 * k)))
    screen.blit(ov, (0, 0))
    p, b1, b2 = _upd_rects()
    p = p.move(0, int((1 - k) * 60))
    b1 = b1.move(0, int((1 - k) * 60)); b2 = b2.move(0, int((1 - k) * 60))
    ui.panel(screen, p)
    i = _UPD["info"]
    ui.text(screen, "새 버전이 나왔어요!", (p.centerx, p.y + 40), 54, (255, 220, 120), center=True)
    ui.text(screen, "내 버전 v%d  →  최신 v%d" % (_my_build(), int(i.get("build", 0))), (p.centerx, p.y + 130), 40, (235, 240, 255), center=True)
    ui.text(screen, "최신 버전으로 업데이트해야 계속 플레이할 수 있어요", (p.centerx, p.y + 200), 28, (170, 190, 235), center=True, bold=False)
    if i.get("notes"):
        ui.text(screen, str(i["notes"])[:40], (p.centerx, p.y + 250), 28, (150, 175, 225), center=True, bold=False)
    ui.button(screen, b1, "다운로드", "upd_dl", (60, 150, 110), size=38)
    ui.button(screen, b2, "나중에", "upd_later", (90, 90, 110), size=38)


''' + "PATCH_NOTES = [")

# 메뉴에서 팝업 그리기 + 클릭 처리
rep("    ui.draw_toasts(screen)\n\n\n_REMATCH = [None]\n", "    _draw_update_popup(screen, ui)\n    ui.draw_toasts(screen)\n\n\n_REMATCH = [None]\n")
rep("def _lobby_hit(pos):\n", """def _lobby_hit(pos):
    if _outdated() and not _UPD["dismissed"]:
        _p, _b1, _b2 = _upd_rects()
        if _b1.collidepoint(pos):
            _open_release()
        elif _b2.collidepoint(pos):
            _UPD["dismissed"] = True
        return -1
""")
# 팝업이 떠 있는 동안 (또는 구버전이면) 온라인 입장 차단
rep("                    elif event.key == pygame.K_o and NETPLAY is not None:\n",
    "                    elif event.key == -1:\n                        pass\n"
    "                    elif event.key == pygame.K_o and _outdated():\n                        _ui_for_screen().toast('새 버전이 필요해요 — 업데이트 후 온라인을 이용하세요', (255, 180, 90))\n"
    "                    elif event.key == pygame.K_o and NETPLAY is not None:\n")
# 시작과 동시에 확인
rep("    _loading_screen(screen, [(\"글꼴 준비\", _warm_fonts)", "    _check_update_async()\n    _loading_screen(screen, [(\"글꼴 준비\", _warm_fonts)")

# =========================================================
# 경쟁전 픽창: 정렬(출시순/유형별) + 즐겨찾기(하트)
# =========================================================
rep("def select_competitive_lineups(screen, font, comp_mode=None, comp_map_name=None, comp_map_data=None):\n    clock = pygame.time.Clock()\n",
'''_CP_ROLE_ORDER = ["tank", "melee", "fighter", "assassin", "marksman", "zone", "support"]
_CP_ROLE_COL = {"tank": (120, 190, 255), "melee": (255, 150, 120), "fighter": (200, 210, 120),
                "assassin": (210, 150, 255), "marksman": (255, 220, 110), "zone": (120, 230, 190), "support": (150, 240, 150)}


def _cp_prefs_path():
    return os.path.join(TOUCHUI.data_dir(), "pick_prefs.json")


def _cp_load():
    try:
        with open(_cp_prefs_path(), "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            return d
    except Exception:
        pass
    return {"sort": 0, "favs": []}


def _cp_save(sort_mode, favs):
    try:
        with open(_cp_prefs_path(), "w", encoding="utf-8") as f:
            json.dump({"sort": int(sort_mode), "favs": sorted(favs)}, f, ensure_ascii=False)
    except Exception:
        pass


def _cp_order(lst, mode, favs, float_favs=True):
    """mode 0 = 출시순(원래 순서), 1 = 유형별. 즐겨찾기는 어떤 정렬이든 맨 앞으로."""
    base = list(lst)
    if mode == 1:
        ro = {r: i for i, r in enumerate(_CP_ROLE_ORDER)}
        base.sort(key=lambda a: ro.get(_drafter_role(a), 99))      # 안정 정렬: 같은 유형 안에서는 출시순
    if float_favs and favs:
        base.sort(key=lambda a: 0 if a in favs else 1)
    return base


def _cp_heart(surf, cx, cy, r, col):
    r2 = max(2, r // 2)
    pygame.draw.circle(surf, col, (cx - r2, cy - r2 // 2), r2 + 1)
    pygame.draw.circle(surf, col, (cx + r2, cy - r2 // 2), r2 + 1)
    pygame.draw.polygon(surf, col, [(cx - r - 1, cy - r2 // 2 + 1), (cx + r + 1, cy - r2 // 2 + 1), (cx, cy + r)])


def select_competitive_lineups(screen, font, comp_mode=None, comp_map_name=None, comp_map_data=None):
    clock = pygame.time.Clock()
''')

rep("    list_area = pygame.Rect(0, 0, 0, 0)\n\n    def commit_selection(arch, cpos=None, fx_t=1.0, _remote=False):\n",
'''    list_area = pygame.Rect(0, 0, 0, 0)
    _pp = _cp_load()
    sort_mode = int(_pp.get("sort", 0)) % 2
    favs = set(a for a in _pp.get("favs", []) if a in archetypes)
    fav_edit = False
    sort_btn = pygame.Rect(0, 0, 0, 0)
    fav_btn = pygame.Rect(0, 0, 0, 0)

    def commit_selection(arch, cpos=None, fx_t=1.0, _remote=False):
''')

rep("        current_list = filtered if search_active else archetypes\n",
    "        current_list = _cp_order(filtered if search_active else archetypes, sort_mode, favs, not fav_edit)\n")

# 키보드: F = 즐겨찾기 지정 토글, G = 정렬 전환
rep("\n                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):\n                    commit_selection(current_list[idx])\n",
'''
                elif event.key == pygame.K_f:
                    fav_edit = not fav_edit
                    temp_select_idx = None
                elif event.key == pygame.K_g:
                    sort_mode = 1 - sort_mode
                    _cp_save(sort_mode, favs)
                    idx = 0
                    scroll_offset = 0
                    temp_select_idx = None
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    commit_selection(current_list[idx])
''')

# 마우스/터치: 버튼 + 지정 모드에서는 카드 탭 = 하트 토글
rep("                hit = False\n                for (orig_idx, rect) in cell_rects:\n",
'''                if sort_btn.collidepoint(mx, my):
                    sort_mode = 1 - sort_mode
                    _cp_save(sort_mode, favs)
                    idx = 0
                    scroll_offset = 0
                    temp_select_idx = None
                    continue
                if fav_btn.collidepoint(mx, my):
                    fav_edit = not fav_edit
                    temp_select_idx = None
                    continue
                hit = False
                for (orig_idx, rect) in cell_rects:
''')
rep("                        arch = current_list[idx]\n                        if arch in unavailable:\n",
'''                        arch = current_list[idx]
                        if fav_edit:
                            if arch in favs:
                                favs.discard(arch)
                            else:
                                favs.add(arch)
                            _cp_save(sort_mode, favs)
                            hit = True
                            break
                        if arch in unavailable:
''')

# 레이아웃: 검색바 옆에 정렬/즐겨찾기 버튼 (모바일은 더 크게)
rep("        SEARCH_H = 40\n", "        SEARCH_H = 58 if TOUCHUI.ANDROID else 40\n")
rep("        search_rect = pygame.Rect(LIST_LEFT, LIST_TOP, LIST_W, SEARCH_H)\n",
'''        _B1, _B2 = (250, 330) if TOUCHUI.ANDROID else (190, 250)
        sort_btn = pygame.Rect(LIST_LEFT + LIST_W - _B1 - _B2 - 12, LIST_TOP, _B1, SEARCH_H)
        fav_btn = pygame.Rect(LIST_LEFT + LIST_W - _B2, LIST_TOP, _B2, SEARCH_H)
        search_rect = pygame.Rect(LIST_LEFT, LIST_TOP, LIST_W - _B1 - _B2 - 24, SEARCH_H)
''')
rep("        cell_rects = []\n        for local_row in range(visible_rows):\n",
'''        _bf = pygame.font.SysFont("malgungothic", 21 if TOUCHUI.ANDROID else 16, bold=True)
        for _bt, _lab, _on, _bc in ((sort_btn, "정렬: " + ("유형별" if sort_mode else "출시순"), True, (110, 160, 255)),
                                    (fav_btn, ("지정 끝내기" if fav_edit else "즐겨찾기 지정"), fav_edit, (255, 110, 150))):
            _bg = pygame.Surface((_bt.w, _bt.h), pygame.SRCALPHA)
            _bg.fill((_bc[0] // 3, _bc[1] // 3, _bc[2] // 3, 235) if _on else (30, 34, 50, 235))
            screen.blit(_bg, _bt.topleft)
            pygame.draw.rect(screen, _bc if _on else (90, 98, 130), _bt, 2, border_radius=8)
            _lx = _bt.x + 14
            if _bt is fav_btn:
                _cp_heart(screen, _bt.x + 24, _bt.centery - 1, 9, (255, 100, 140) if fav_edit else (150, 110, 130))
                _lx = _bt.x + 46
            _tl = truncate_text(_lab, _bf, _bt.right - _lx - 8, (255, 255, 255) if _on else (200, 205, 225))
            screen.blit(_tl, (_lx, _bt.centery - _tl.get_height() // 2))
        if fav_edit:
            pygame.draw.rect(screen, (255, 110, 150), list_area, 2, border_radius=8)
            _ef = pygame.font.SysFont("malgungothic", 17 if not TOUCHUI.ANDROID else 22, bold=True)
            _et = _ef.render("하트로 지정할 브롤러를 누르세요 · 다시 누르면 해제", True, (255, 170, 195))
            screen.blit(_et, (list_area.centerx - _et.get_width() // 2, list_area.bottom - _et.get_height() - 4))

        cell_rects = []
        for local_row in range(visible_rows):
''')

# 카드 위 하트 / 유형 라벨 (카드 그리기가 끝난 뒤)
rep("        if max_scroll > 0:\n            sb_x = LIST_RIGHT - sb_w\n",
'''        _rf = pygame.font.SysFont("malgungothic", 14 if TOUCHUI.ANDROID else 11, bold=True)
        for _oi, _cr in cell_rects:
            _ca = current_list[_oi]
            if sort_mode == 1 and _ca not in all_bans and _ca not in all_picks:
                _rl = _drafter_role(_ca)
                _rt = _rf.render(_DR_ROLE_KO.get(_rl, _rl), True, _CP_ROLE_COL.get(_rl, (200, 200, 200)))
                screen.blit(_rt, (_cr.x + 6, _cr.y + 4))
            if _ca in favs:
                _cp_heart(screen, _cr.right - 16, _cr.y + 15, 8 if not TOUCHUI.ANDROID else 10, (255, 90, 130))
            elif fav_edit:
                _cp_heart(screen, _cr.right - 16, _cr.y + 15, 8 if not TOUCHUI.ANDROID else 10, (62, 68, 92))

        if max_scroll > 0:
            sb_x = LIST_RIGHT - sb_w
''')


# ---- 경쟁전 픽창: 카드를 크게(한 화면에 적게), 이름은 두 줄까지 ----
rep("    visible_rows = 7\n    cols = 8\n",
'''    visible_rows = 3 if TOUCHUI.ANDROID else 4
    cols = 5 if TOUCHUI.ANDROID else 6
''')
rep('tf = pygame.font.SysFont("malgungothic", 13)\n                    tdisp = truncate_text(nm, tf, cell_w - 16, ',
    'tf = pygame.font.SysFont("malgungothic", max(16, cell_h // 5))\n                    tdisp = _cp_name(nm, tf, cell_w - 16, ', 2)
rep('tf = pygame.font.SysFont("malgungothic", 15, bold=True)\n                        tdisp = truncate_text(nm, tf, cell_w - 14, ',
    'tf = pygame.font.SysFont("malgungothic", max(20, cell_h // 4), bold=True)\n                        tdisp = _cp_name(nm, tf, cell_w - 14, ')
rep('tf = pygame.font.SysFont("malgungothic", 15 if cell_h > 52 else 13)\n                        tdisp = truncate_text(nm, tf, cell_w - 14, ',
    'tf = pygame.font.SysFont("malgungothic", max(20, cell_h // 4))\n                        tdisp = _cp_name(nm, tf, cell_w - 14, ')
rep('hint_f = pygame.font.SysFont("malgungothic", 11)', 'hint_f = pygame.font.SysFont("malgungothic", max(13, cell_h // 7))')
rep('hint_f = pygame.font.SysFont("malgungothic", 10)', 'hint_f = pygame.font.SysFont("malgungothic", max(13, cell_h // 7))')
rep("def select_competitive_lineups(", '''def _cp_name(nm, f, w, col):
    s = f.render(nm, True, col)
    if s.get_width() <= w or len(nm) < 4:
        return s
    sp = nm.find(" ")
    k = sp if 0 < sp < len(nm) - 1 else (len(nm) + 1) // 2
    a, b = nm[:k].strip(), nm[k:].strip()
    s1, s2 = f.render(a, True, col), f.render(b, True, col)
    out = pygame.Surface((max(s1.get_width(), s2.get_width()), s1.get_height() + s2.get_height() - 4), pygame.SRCALPHA)
    out.blit(s1, ((out.get_width() - s1.get_width()) // 2, 0))
    out.blit(s2, ((out.get_width() - s2.get_width()) // 2, s1.get_height() - 4))
    if out.get_width() > w:
        out = pygame.transform.smoothscale(out, (w, max(1, int(out.get_height() * w / out.get_width()))))
    return out


def select_competitive_lineups(''')



# v50: 1대1 티어표 탭
rep("_MENU_UI = [None]\n", open("/home/claude/bsapk/game/tier_code.py", encoding="utf-8").read() + "_MENU_UI = [None]\n")
rep('    (pygame.K_t, "내 전적", "티어 · 플레이어 카드", (150, 110, 230)),\n]',
    '    (pygame.K_t, "내 전적", "티어 · 플레이어 카드", (150, 110, 230)),\n    (pygame.K_y, "티어표", "1대1 · 패치별 변동", (230, 150, 60)),\n]')
rep("                    elif event.key == pygame.K_t:\n                        import rating as _rt\n                        _rt.stats_screen(screen)\n",
    "                    elif event.key == pygame.K_t:\n                        import rating as _rt\n                        _rt.stats_screen(screen)\n                    elif event.key == pygame.K_y:\n                        _tier_screen(screen, font)\n")
