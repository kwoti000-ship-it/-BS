# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "midorini nebulloid psyker reaper saitama sans shironi zeropang",
    "S": "aoni full_rage hakari marionettist mogger reinhard saber shockworld slasher toxic warigari yokai yoon_suk_yeol",
    "A": "aizo alea alphamale artillery bruiser bunnyhop charger denji erceus frost gojo_shibuya leesin_corrupted nebula oblivion perfect_face sukuna tokyo_madness trapper vanguard voltrix",
    "B": "akani avantgarde bibimmyeon gojo grenadier indominus leesin magma mahoraga medic memory_patcher naoya nonbreath ragdoller red_dragon_apocalypse scout soul_master spiderman storm warden yoru",
    "C": "aizen assassin baldwin_iv claude coco corrupted_toxic crashno death_creator eclipse grabber inferno infinity_detector jogo mocobomb nytrom okinawa rainbowking rewinder reze sacrifice shadow sheep_eat_human shield_counter subaru villain yoin yuta",
    "D": "cheater chunram despair ember guardian gundevil higuruma hitman makima ranger reguard tank toji trickster",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "charger frost hakari nebulloid psyker reaper saber saitama sans shironi shockworld tokyo_madness toxic warden warigari zeropang",
        "S": "alphamale aoni artillery bibimmyeon full_rage gojo_shibuya indominus midorini mogger slasher spiderman storm yokai yoon_suk_yeol",
        "A": "aizo bunnyhop gojo grabber grenadier jogo mahoraga marionettist memory_patcher nonbreath ragdoller reinhard sukuna vanguard voltrix",
        "B": "alea bruiser denji erceus leesin_corrupted magma medic mocobomb naoya nebula oblivion rainbowking red_dragon_apocalypse sacrifice soul_master trapper yoru",
        "C": "avantgarde baldwin_iv claude coco crashno death_creator inferno infinity_detector leesin rewinder sheep_eat_human shield_counter toji villain yoin yuta",
        "D": "aizen akani assassin cheater chunram corrupted_toxic despair eclipse ember guardian gundevil higuruma hitman makima nytrom okinawa perfect_face ranger reguard reze scout shadow subaru tank trickster",
    },
    "gemgrab": {
        "S+": "artillery gojo_shibuya hakari mogger nebulloid psyker reaper saitama sans shironi shockworld tokyo_madness toxic warigari yoon_suk_yeol zeropang",
        "S": "alea erceus frost full_rage marionettist memory_patcher midorini nebula nonbreath perfect_face reinhard spiderman trapper",
        "A": "aizo alphamale aoni bibimmyeon bunnyhop charger indominus leesin_corrupted naoya oblivion saber storm yokai",
        "B": "bruiser denji gojo grabber grenadier jogo leesin magma mahoraga mocobomb ragdoller red_dragon_apocalypse slasher vanguard voltrix warden yoru yuta",
        "C": "aizen akani assassin avantgarde claude coco corrupted_toxic crashno eclipse inferno infinity_detector medic okinawa rainbowking rewinder sacrifice shield_counter soul_master sukuna toji villain yoin",
        "D": "baldwin_iv cheater chunram death_creator despair ember guardian gundevil higuruma hitman makima nytrom ranger reguard reze scout shadow sheep_eat_human subaru tank trickster",
    },
    "hotzone": {
        "S+": "artillery mogger psyker reaper reinhard saber saitama sans shironi shockworld tokyo_madness trapper warigari yokai yoon_suk_yeol zeropang",
        "S": "bibimmyeon denji frost hakari memory_patcher midorini nebulloid nonbreath perfect_face slasher spiderman toxic",
        "A": "aizo alphamale aoni bruiser bunnyhop erceus full_rage gojo_shibuya marionettist naoya nebula oblivion red_dragon_apocalypse storm",
        "B": "aizen akani alea charger coco gojo grabber jogo leesin_corrupted magma mahoraga mocobomb okinawa shadow sukuna vanguard voltrix warden yoru",
        "C": "avantgarde baldwin_iv corrupted_toxic death_creator eclipse grenadier gundevil indominus inferno infinity_detector leesin medic nytrom rewinder soul_master subaru toji yuta",
        "D": "assassin cheater chunram claude crashno despair ember guardian higuruma hitman makima ragdoller rainbowking ranger reguard reze sacrifice scout sheep_eat_human shield_counter tank trickster villain yoin",
    },
    "heist": {
        "S+": "aizo akani aoni bruiser charger full_rage leesin leesin_corrupted midorini nebulloid reaper saber saitama sans scout shironi slasher sukuna toxic trapper vanguard yokai zeropang",
        "S": "alea bunnyhop hakari marionettist medic nebula nytrom perfect_face psyker reinhard voltrix",
        "A": "alphamale assassin eclipse erceus gojo oblivion reze villain",
        "B": "artillery avantgarde baldwin_iv crashno denji gojo_shibuya inferno magma mogger naoya ranger red_dragon_apocalypse sheep_eat_human shockworld soul_master subaru warigari yoin yoon_suk_yeol yoru",
        "C": "chunram frost guardian makima okinawa ragdoller shield_counter storm tokyo_madness trickster warden",
        "D": "aizen bibimmyeon cheater claude coco corrupted_toxic death_creator despair ember grabber grenadier gundevil higuruma hitman indominus infinity_detector jogo mahoraga memory_patcher mocobomb nonbreath rainbowking reguard rewinder sacrifice shadow spiderman tank toji yuta",
    },
    "boss": {
        "S+": "alphamale full_rage hakari midorini nebula reaper saitama sans voltrix zeropang",
        "S": "alea aoni bruiser erceus frost marionettist mogger shockworld slasher warigari yokai yoru",
        "A": "aizo bunnyhop denji nebulloid nytrom oblivion perfect_face psyker scout shield_counter shironi sukuna warden yoon_suk_yeol",
        "B": "assassin avantgarde bibimmyeon gojo infinity_detector leesin leesin_corrupted magma medic red_dragon_apocalypse reinhard saber sheep_eat_human spiderman storm vanguard villain",
        "C": "akani artillery baldwin_iv charger chunram claude corrupted_toxic crashno death_creator despair eclipse gojo_shibuya grabber grenadier gundevil indominus inferno mahoraga memory_patcher nonbreath okinawa ragdoller rainbowking ranger rewinder reze shadow soul_master subaru tokyo_madness toxic trapper trickster yuta",
        "D": "aizen cheater coco ember guardian higuruma hitman jogo makima mocobomb naoya reguard sacrifice tank toji yoin",
    },
}
_TL_STATS = {"aizen":[23,17,23,52,3,19],"aizo":[72,66,71,73,86,66],"akani":[45,20,33,57,87,27],"alea":[71,59,76,58,80,80],"alphamale":[73,79,68,62,66,91],"aoni":[76,74,61,63,98,84],"artillery":[67,82,92,85,51,26],"assassin":[34,13,24,19,69,44],"avantgarde":[42,26,38,39,58,48],"baldwin_iv":[31,36,10,23,56,28],"bibimmyeon":[58,81,72,80,8,49],"bruiser":[70,52,59,69,86,84],"bunnyhop":[70,65,70,64,78,73],"charger":[69,89,73,57,92,33],"cheater":[8,7,7,8,3,15],"chunram":[13,4,6,6,26,26],"claude":[23,26,27,19,8,35],"coco":[28,33,30,45,14,17],"corrupted_toxic":[24,8,26,35,18,34],"crashno":[26,24,27,5,47,28],"death_creator":[23,38,21,26,9,22],"denji":[62,59,55,76,58,65],"despair":[14,8,7,9,17,29],"eclipse":[34,19,27,36,61,27],"ember":[9,9,4,13,5,15],"erceus":[68,51,78,66,67,75],"frost":[73,86,80,85,35,79],"full_rage":[82,76,75,65,96,98],"gojo":[58,63,58,49,73,49],"gojo_shibuya":[62,78,85,69,47,28],"grabber":[38,61,48,41,7,33],"grenadier":[40,62,45,36,22,35],"guardian":[13,5,4,3,40,12],"gundevil":[21,2,10,39,17,38],"hakari":[84,86,89,79,78,89],"higuruma":[10,13,11,8,3,17],"hitman":[12,6,7,8,19,18],"indominus":[46,75,68,38,17,34],"inferno":[37,39,38,27,54,27],"infinity_detector":[32,23,34,36,11,58],"jogo":[37,69,50,41,7,18],"leesin":[50,29,50,27,94,47],"leesin_corrupted":[62,60,63,49,97,41],"magma":[52,48,40,57,58,58],"mahoraga":[40,71,49,48,2,31],"makima":[14,11,6,7,28,19],"marionettist":[77,67,82,74,81,81],"medic":[47,42,30,38,80,45],"midorini":[85,84,75,82,95,90],"mocobomb":[33,59,45,40,5,18],"mogger":[80,84,85,94,58,79],"naoya":[51,54,66,66,55,14],"nebula":[74,54,75,70,84,87],"nebulloid":[88,96,96,85,90,73],"nonbreath":[50,67,78,77,3,26],"nytrom":[40,12,16,24,83,63],"oblivion":[60,41,61,63,70,67],"okinawa":[28,17,36,42,24,23],"perfect_face":[66,21,85,82,83,62],"psyker":[85,88,91,91,81,74],"ragdoller":[40,72,47,19,33,30],"rainbowking":[25,48,37,5,12,23],"ranger":[21,12,7,7,54,24],"reaper":[94,94,93,95,90,96],"red_dragon_apocalypse":[59,58,58,70,51,59],"reguard":[10,4,12,10,2,20],"reinhard":[78,71,85,91,85,57],"rewinder":[26,27,40,35,2,28],"reze":[27,15,13,15,61,32],"saber":[80,87,71,94,91,54],"sacrifice":[24,58,26,20,1,16],"saitama":[89,95,85,90,93,85],"sans":[94,93,88,91,99,97],"scout":[43,14,20,20,93,69],"shadow":[23,15,11,46,21,24],"sheep_eat_human":[31,26,16,17,50,47],"shield_counter":[33,24,23,20,35,63],"shironi":[86,86,87,94,93,71],"shockworld":[84,92,91,94,60,84],"slasher":[76,74,60,76,86,83],"soul_master":[43,57,35,38,52,34],"spiderman":[60,83,83,78,5,50],"storm":[59,79,72,64,29,50],"subaru":[28,9,19,34,54,23],"sukuna":[63,72,39,46,89,71],"tank":[8,7,5,6,7,17],"toji":[21,30,27,34,1,11],"tokyo_madness":[66,91,87,89,28,36],"toxic":[76,88,87,80,94,34],"trapper":[73,57,84,93,94,38],"trickster":[20,7,21,8,31,35],"vanguard":[64,73,54,52,95,44],"villain":[40,35,26,14,73,49],"voltrix":[65,60,46,46,85,86],"warden":[58,91,57,47,32,64],"warigari":[81,93,92,89,49,82],"yoin":[30,38,29,22,42,19],"yokai":[81,80,73,85,85,80],"yoon_suk_yeol":[81,83,96,97,55,73],"yoru":[59,55,55,45,59,81],"yuta":[30,29,52,26,17,25],"zeropang":[97,97,96,97,96,99],"memory_patcher":[57,69,75,82,20,38]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":402,"aizo":400,"akani":400,"alea":400,"alphamale":401,"aoni":400,"artillery":401,"assassin":401,"avantgarde":400,"baldwin_iv":400,"bibimmyeon":401,"bruiser":402,"bunnyhop":400,"charger":402,"cheater":401,"chunram":402,"claude":401,"coco":401,"corrupted_toxic":402,"crashno":400,"death_creator":401,"denji":402,"despair":403,"eclipse":401,"ember":400,"erceus":402,"frost":400,"full_rage":400,"gojo":401,"gojo_shibuya":401,"grabber":402,"grenadier":400,"guardian":400,"gundevil":401,"hakari":401,"higuruma":402,"hitman":401,"indominus":400,"inferno":400,"infinity_detector":400,"jogo":403,"leesin":402,"leesin_corrupted":403,"magma":400,"mahoraga":402,"makima":401,"marionettist":402,"medic":402,"midorini":402,"mocobomb":402,"mogger":400,"naoya":401,"nebula":401,"nebulloid":402,"nonbreath":402,"nytrom":401,"oblivion":403,"okinawa":401,"perfect_face":400,"psyker":401,"ragdoller":400,"rainbowking":402,"ranger":401,"reaper":400,"red_dragon_apocalypse":400,"reguard":400,"reinhard":401,"rewinder":401,"reze":400,"saber":402,"sacrifice":400,"saitama":401,"sans":403,"scout":402,"shadow":404,"sheep_eat_human":401,"shield_counter":401,"shironi":400,"shockworld":402,"slasher":402,"soul_master":402,"spiderman":400,"storm":401,"subaru":402,"sukuna":401,"tank":402,"toji":403,"tokyo_madness":401,"toxic":401,"trapper":400,"trickster":401,"vanguard":402,"villain":403,"voltrix":403,"warden":400,"warigari":401,"yoin":400,"yokai":403,"yoon_suk_yeol":401,"yoru":404,"yuta":404,"zeropang":400,"memory_patcher":400}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (73, "V73 AI로 다시 잰 모드별 1대1 시뮬 20,462판 (보스사냥 포함 5개 모드, BT 실력) · 신규 메모리패쳐 1대1 시뮬 400판", {"aizo": "B", "alea": "B", "alphamale": "B", "aoni": "A", "artillery": "S", "assassin": "D", "bibimmyeon": "A", "denji": "B", "erceus": "C", "frost": "S", "gojo_shibuya": "B", "grabber": "B", "indominus": "A", "infinity_detector": "B", "jogo": "B", "marionettist": "B", "midorini": "S", "mocobomb": "B", "mogger": "S+", "naoya": "A", "nebula": "B", "nonbreath": "A", "oblivion": "B", "okinawa": "B", "red_dragon_apocalypse": "A", "reguard": "C", "scout": "C", "shield_counter": "D", "shironi": "S", "slasher": "A", "storm": "S", "toji": "C", "trapper": "S", "voltrix": "B", "warigari": "S+", "yokai": "A", "yuta": "B", "memory_patcher": None}),
    (71, "모드별 1대1 AI 시뮬 7,645판 실측 (BT 실력)", {"aizen": "B", "aizo": "C", "akani": "C", "alphamale": "A", "aoni": "B", "assassin": "B", "baldwin_iv": "A", "charger": "S", "cheater": "B", "chunram": "C", "claude": "B", "coco": "B", "corrupted_toxic": "B", "crashno": "B", "death_creator": "B", "despair": "C", "eclipse": "B", "ember": "B", "erceus": "B", "frost": "A", "gojo": "S", "gojo_shibuya": "S", "grabber": "A", "grenadier": "A", "guardian": "C", "gundevil": "A", "hakari": "A", "higuruma": "C", "hitman": "B", "inferno": "A", "jogo": "A", "magma": "A", "mahoraga": "A", "makima": "B", "midorini": "A", "mocobomb": "A", "mogger": "B", "naoya": "B", "nebulloid": "A", "nonbreath": "B", "nytrom": "B", "oblivion": "A", "perfect_face": "C", "psyker": "S", "ragdoller": "A", "rainbowking": "B", "ranger": "B", "reaper": "S", "red_dragon_apocalypse": "B", "reguard": "A", "reinhard": "B", "rewinder": "B", "saber": "A", "sacrifice": "B", "saitama": "S", "sans": "A", "shadow": "B", "shield_counter": "C", "shironi": "B", "spiderman": "A", "storm": "B", "toji": "B", "trapper": "A", "trickster": "A", "villain": "A", "voltrix": "A", "warden": "A", "warigari": "A", "yoin": "A", "yoon_suk_yeol": "A", "zeropang": "S"}),
    (66, "신규 비빔면·동성애의 왕", {"bibimmyeon": None, "rainbowking": None}),
    (65, "신규 슬래셔·래그돌러·논브레스", {"slasher": None, "ragdoller": None, "nonbreath": None}),
    (64, "메타 갱신 (샌즈 너프 + 1대1 AI 시뮬 승률 반영)", {"ranger": "A", "oblivion": "S", "corrupted_toxic": "C", "charger": "A", "gundevil": "S", "warden": "B", "storm": "C", "frost": "B", "reze": "B", "zeropang": "A", "gojo_shibuya": "S+", "erceus": "A", "spiderman": "B", "nytrom": "A", "soul_master": "A", "toji": "A", "marionettist": "A", "nebulloid": "B", "mogger": "C", "higuruma": "B", "baldwin_iv": "B", "gojo": "S+", "eclipse": "A", "midorini": "B", "toxic": "A", "leesin_corrupted": "B", "grenadier": "B", "death_creator": "A", "reguard": "S", "sans": "S", "inferno": "B", "alea": "A", "infinity_detector": "A", "artillery": "A", "villain": "B", "hitman": "A", "nebula": "A", "yokai": "B", "aoni": "C", "aizo": "B", "vanguard": "B", "scout": "B", "trickster": "S", "trapper": "B", "coco": "C", "leesin": "A", "claude": "A", "perfect_face": "B", "alphamale": "S", "yoru": "A", "reaper": "A", "makima": "A", "red_dragon_apocalypse": "A", "aizen": "A", "despair": "B", "rewinder": "C", "jogo": "S", "mocobomb": "B", "chunram": "B", "avantgarde": "A", "psyker": "A", "okinawa": "C", "cheater": "A", "shockworld": "A", "reinhard": "C"}),
    (60, "메타 갱신 (1대1 AI 시뮬 승률 반영)", {"reguard": "S+", "gundevil": "S+", "aizen": "S", "toji": "S", "nebula": "S", "warigari": "S", "infinity_detector": "S", "cheater": "S", "soul_master": "S", "makima": "S", "yuta": "A", "reze": "A", "ember": "A", "spiderman": "A", "perfect_face": "A", "shadow": "A", "yokai": "A", "baldwin_iv": "A", "villain": "A", "yoon_suk_yeol": "B", "alea": "B", "rewinder": "B", "okinawa": "B", "bruiser": "B", "storm": "B", "magma": "B", "psyker": "B", "leesin": "B", "grabber": "B", "toxic": "B", "artillery": "B", "coco": "B", "zeropang": "B", "leesin_corrupted": "C", "shironi": "C", "vanguard": "C", "warden": "C", "shield_counter": "D"}),
    (57, "신규 이클립스", {"eclipse": None}),
    (55, "신규 세이버·클로드", {"saber": None, "claude": None}),
    (54, "신규 히트맨·아방가르드·인도미누스", {"hitman": None, "avantgarde": None, "indominus": None}),
    (52, "윤석열·메딕", {"yoon_suk_yeol": "D", "medic": "C", "sans": "S+", "aizen": "A", "toji": "A", "yoin": "A"}),
]
_TL_NAMES = {"shield_counter": "무적쉴드 카운터", "inferno": "인페르노", "sheep_eat_human": "양먹인", "yoon_suk_yeol": "윤석열",
             "reinhard": "라인하르트", "mahoraga": "마허라", "subaru": "스바루", "shockworld": "SHOCK", "red_dragon_apocalypse": "붉은 용",
             "infinity_detector": "인피니티", "alphamale": "알파메일", "tokyo_madness": "광란의 노래", "corrupted_toxic": "잠식된 독병",
             "leesin_corrupted": "잠식된 리신", "gojo_shibuya": "고죠[시부야]", "naoya": "나오야", "yuta": "유타", "higuruma": "히구루마",
             "baldwin_iv": "볼드윈 4세", "full_rage": "풀레이지", "marionettist": "마리오네티스트"}


def _tl_name(a):
    return BRAWLER_KO_NAME.get(a, a)


def _tl_snapshots():
    now = {}
    for t, s in _TL_NOW.items():
        for a in s.split():
            now[a] = t
    for a in BRAWLER_TYPES:
        now.setdefault(a, "B")
    snaps = [(_TL_DELTAS[0][0], _TL_DELTAS[0][1], dict(now))]
    cur = dict(now)
    for i, (ver, label, old) in enumerate(_TL_DELTAS):
        prev = dict(cur)
        prev.update(old)
        nxt_ver = _TL_DELTAS[i + 1][0] if i + 1 < len(_TL_DELTAS) else 50
        snaps.append((nxt_ver, _TL_DELTAS[i + 1][1] if i + 1 < len(_TL_DELTAS) else "티어표 첫 기록", prev))
        cur = prev
    return snaps          # 최신 -> 과거


def _tier_screen(screen, font):
    import time as _t
    ui = _ui_for_screen()
    clk = pygame.time.Clock()
    t0 = _t.time()
    snaps = _tl_snapshots()
    # 칩 라벨: 최신(현재) / 각 패치 직전 스냅샷
    labels = []
    for i, (ver, label, _s) in enumerate(snaps):
        if i == 0:
            labels.append("v%d~ 현재" % ver)
        else:
            labels.append("v%d" % ver)
    sel_v = 0
    sel_b = None
    sel_m = 0
    _modes = [("all", "전체"), ("knockout", "녹아웃"), ("gemgrab", "젬그랩"), ("hotzone", "핫존"), ("heist", "하이스트"), ("boss", "보스사냥")]
    _tm = globals().get("_TL_MODE") or {}
    _mode_snaps = {}
    for _mk, _md in _tm.items():
        _d = {}
        for _tk, _ts in _md.items():
            for _a in _ts.split():
                _d[_a] = _tk
        _mode_snaps[_mk] = _d
    _modes = [_m for _m in _modes if _m[0] == "all" or _m[0] in _mode_snaps]
    back = pygame.Rect(WIDTH // 2 - 130, HEIGHT - 100, 260, 66)
    panel = pygame.Rect(60, 290, WIDTH - 120, HEIGHT - 290 - 190)
    mrects = []
    _mw = 200
    _mx0 = WIDTH // 2 - (_mw * len(_modes) + 12 * (len(_modes) - 1)) // 2
    for i in range(len(_modes)):
        mrects.append(pygame.Rect(_mx0 + i * (_mw + 12), 140, _mw, 50))
    vrects = []
    cw = max(120, min(210, (WIDTH - 200) // max(1, len(snaps)) - 12))
    x0 = WIDTH // 2 - (cw * len(snaps) + 12 * (len(snaps) - 1)) // 2
    for i in range(len(snaps)):
        vrects.append(pygame.Rect(x0 + i * (cw + 12), 200, cw, 46))
    tgt = cur = 0.0
    drag = None
    chip_rects = []
    total_h = 0
    f_chip = _ui_font_big(26)
    f_tier = _ui_font_big(56)
    f_desc = _ui_font_big(20)
    f_info = _ui_font_big(28)
    order_idx = {t: i for i, t in enumerate(_TL_ORDER)}
    while True:
        dt = clk.tick(60) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_y):
                    return
                if ev.key == pygame.K_LEFT: sel_v = min(len(snaps) - 1, sel_v + 1)
                elif ev.key == pygame.K_RIGHT: sel_v = max(0, sel_v - 1)
                elif ev.key == pygame.K_DOWN: tgt += 110
                elif ev.key == pygame.K_UP: tgt -= 110
            elif ev.type == pygame.MOUSEWHEEL:
                tgt -= ev.y * 110
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) in (4, 5):
                tgt += -110 if ev.button == 4 else 110
            elif ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    ui.press("tl_back")
                    return
                for i, r in enumerate(mrects):
                    if r.collidepoint(ev.pos):
                        sel_m = i
                        tgt = cur = 0.0
                for i, r in enumerate(vrects):
                    if r.collidepoint(ev.pos) and sel_m == 0:
                        sel_v = i
                if panel.collidepoint(ev.pos):
                    drag = [ev.pos[1], tgt, ev.pos, False]
            elif ev.type == pygame.MOUSEMOTION and drag is not None:
                if abs(ev.pos[1] - drag[0]) > 14:
                    drag[3] = True
                if drag[3]:
                    tgt = drag[1] - (ev.pos[1] - drag[0])
                    cur = tgt
            elif ev.type == pygame.MOUSEBUTTONUP:
                if drag is not None and not drag[3]:
                    for r, a in chip_rects:
                        if r.collidepoint(drag[2]):
                            sel_b = a
                            break
                drag = None
        maxs = max(0, total_h - (panel.h - 20))
        tgt = max(0.0, min(float(maxs), tgt))
        cur += (tgt - cur) * min(1.0, dt * 14.0)
        now = _t.time() - t0
        ui.update_mouse()
        ui.background(screen)
        ui.title(screen, "1대1 티어표", (WIDTH // 2, 10), 80)      # 아래 설명 줄과 겹치지 않게 (폰 폰트 줄 높이 큼)
        for i, r in enumerate(mrects):
            on = (i == sel_m)
            pygame.draw.rect(screen, (40, 110, 90) if on else (24, 44, 52), r, border_radius=14)
            pygame.draw.rect(screen, (120, 255, 200) if on else (70, 120, 120), r, 3 if on else 2, border_radius=14)
            ui.text(screen, _modes[i][1], (r.centerx, r.y + 9), 28, (230, 255, 245) if on else (160, 200, 200), center=True, shadow=False)
        ui.text(screen, "모드를 고르면 모드별 티어 · 버전을 눌러 패치별 변동 · ▲ 상승 ▼ 하락 · 브롤러를 누르면 기록·예상 승률", (WIDTH // 2, 104), 22, (170, 190, 235), center=True, bold=False)
        for i, r in enumerate(vrects):
            on = (i == sel_v)
            col = (255, 220, 120) if on else (90, 105, 170)
            pygame.draw.rect(screen, (50, 62, 120) if on else (28, 34, 70), r, border_radius=16)
            pygame.draw.rect(screen, col, r, 3 if on else 2, border_radius=16)
            ui.text(screen, labels[i], (r.centerx, r.y + 8), 26 if cw > 160 else 22, (255, 245, 210) if (on and sel_m == 0) else ((170, 185, 230) if sel_m == 0 else (90, 100, 130)), center=True, shadow=False)
        if sel_m == 0:
            ui.text(screen, "v%d · %s" % (snaps[sel_v][0], snaps[sel_v][1]) + ("  (▲▼는 직전 패치 대비)" if sel_v + 1 < len(snaps) else ""), (WIDTH // 2, 254), 24, (150, 175, 225), center=True, bold=False)
        else:
            ui.text(screen, "%s 티어 · 1대1 AI 시뮬 실측 (평균 상대 예상 승률 기준, 현재 버전)" % _modes[sel_m][1], (WIDTH // 2, 254), 24, (200, 240, 225), center=True, shadow=False)
        ui.panel(screen, panel)
        if sel_m == 0:
            snap = snaps[sel_v][2]
            prev = snaps[sel_v + 1][2] if sel_v + 1 < len(snaps) else None
        else:
            snap = _mode_snaps.get(_modes[sel_m][0], {})
            prev = None
        screen.set_clip(panel.inflate(-6, -10))
        y = panel.y + 12 - int(cur)
        chip_rects = []
        area_x = panel.x + 190
        area_w = panel.w - 190 - 30
        for ti, tier in enumerate(_TL_ORDER):
            members = [a for a in BRAWLER_TYPES if snap.get(a) == tier]
            members.sort(key=lambda a: _tl_name(a))
            lines = []
            line, lw = [], 0
            for a in members:
                w = f_chip.size(_tl_name(a))[0] + 34 + ((50 if (a in prev and prev.get(a) is None) else 18) if prev is not None and prev.get(a) != tier else 0)
                if lw + w > area_w and line:
                    lines.append(line); line, lw = [], 0
                line.append((a, w)); lw += w + 10
            if line:
                lines.append(line)
            rh = max(112, len(lines) * 56 + 16)
            fade = max(0.0, min(1.0, (now - ti * 0.08) * 4.0))
            if y + rh > panel.y and y < panel.bottom and fade > 0:
                col = _TL_COL[tier]
                lab = pygame.Rect(panel.x + 14, y, 164, rh - 10)
                pygame.draw.rect(screen, col, lab, border_radius=16)
                ts = f_tier.render(tier, True, (20, 20, 30))
                screen.blit(ts, (lab.centerx - ts.get_width() // 2, lab.centery - ts.get_height() // 2 - 12))
                ds = f_desc.render(_TL_DESC[tier], True, (40, 40, 55))
                screen.blit(ds, (lab.centerx - ds.get_width() // 2, lab.centery + 22))
                for li, ln in enumerate(lines):
                    cx = area_x
                    for a, w in ln:
                        r = pygame.Rect(cx, y + 6 + li * 56, w, 46)
                        op = prev.get(a) if prev is not None else None
                        _new = prev is not None and a in prev and prev.get(a) is None
                        mv = 0
                        if op is not None and op != tier:
                            mv = 1 if order_idx[tier] < order_idx[op] else -1
                        bg = (44, 52, 98) if a != sel_b else (80, 92, 170)
                        pygame.draw.rect(screen, bg, r, border_radius=12)
                        pygame.draw.rect(screen, (255, 255, 255) if a == sel_b else ((90, 230, 140) if mv > 0 else ((255, 110, 110) if mv < 0 else (70, 82, 150))), r, 2, border_radius=12)
                        txt = f_chip.render(_tl_name(a), True, (240, 244, 255))
                        screen.blit(txt, (r.x + 14, r.centery - txt.get_height() // 2))
                        if _new:
                            _nr = pygame.Rect(r.right - 52, r.y + 8, 44, r.h - 16)
                            pygame.draw.rect(screen, (255, 196, 0), _nr, border_radius=8)
                            _ns = f_desc.render("NEW", True, (40, 20, 0))
                            screen.blit(_ns, (_nr.centerx - _ns.get_width() // 2, _nr.centery - _ns.get_height() // 2))
                        elif mv:
                            bx, by = r.right - 17, r.centery
                            if mv > 0:
                                pts = [(bx - 7, by + 6), (bx + 7, by + 6), (bx, by - 7 - int(2 * (0.5 + 0.5 * __import__("math").sin(now * 6))))]
                                pygame.draw.polygon(screen, (90, 235, 140), pts)
                            else:
                                pts = [(bx - 7, by - 6), (bx + 7, by - 6), (bx, by + 7 + int(2 * (0.5 + 0.5 * __import__("math").sin(now * 6))))]
                                pygame.draw.polygon(screen, (255, 110, 110), pts)
                        chip_rects.append((r, a))
                        cx += w + 10
            y += rh
        total_h = int(y + int(cur) - (panel.y + 12)) + 10
        screen.set_clip(None)
        if maxs > 0:
            view_h = panel.h - 20
            bh = max(50, int(view_h * view_h / max(1, total_h)))
            by2 = panel.y + 10 + int((view_h - bh) * (cur / maxs))
            pygame.draw.rect(screen, (60, 72, 130), (panel.right - 12, panel.y + 10, 6, view_h), border_radius=3)
            pygame.draw.rect(screen, (150, 175, 255), (panel.right - 12, by2, 6, bh), border_radius=3)
        # 선택한 브롤러 변동 기록
        info = pygame.Rect(panel.x, panel.bottom + 10, panel.w, 70)
        pygame.draw.rect(screen, (24, 30, 62), info, border_radius=16)
        pygame.draw.rect(screen, (110, 130, 210), info, 2, border_radius=16)
        if sel_b is None:
            s = f_info.render("브롤러를 눌러보세요", True, (150, 170, 220))
        else:
            hist = []
            for i in range(len(snaps) - 1, -1, -1):
                tv = snaps[i][2].get(sel_b)
                if tv is None:
                    continue
                if not hist or hist[-1][1] != tv:
                    hist.append(("v%d" % snaps[i][0], tv))
            path = "  →  ".join("%s %s" % (a, b) for a, b in hist)
            _st = (globals().get("_TL_STATS") or {}).get(sel_b)
            if _st:
                _nm = [_m[1] for _m in _modes[1:]]
                path += "   ·  예상 승률 전체 %d%%  " % _st[0] + "  ".join("%s %d" % (_a, _b) for _a, _b in zip(_nm, _st[1:]))
            s = f_info.render("%s :  %s" % (_tl_name(sel_b), path), True, (255, 240, 200))
            if s.get_width() > info.w - 40:
                s = pygame.transform.smoothscale(s, (info.w - 40, max(10, int(s.get_height() * (info.w - 40) / s.get_width()))))
        screen.blit(s, (info.x + 24, info.centery - s.get_height() // 2))
        ui.button(screen, back, "돌아가기", "tl_back", (60, 140, 170), size=38)
        ui.draw_toasts(screen)
        pygame.display.flip()


