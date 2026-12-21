# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "nebulloid reaper saitama sans shironi zeropang",
    "S": "full_rage hakari midorini mogger psyker reinhard saber shockworld warigari yokai yoon_suk_yeol",
    "A": "aizo alea alphamale aoni artillery bruiser bunnyhop charger erceus frost guardian lane_devil marionettist nebula perfect_face slasher tokyo_madness toxic trapper vanguard voltrix",
    "B": "akani bibimmyeon cheater denji excusemesir gojo gojo_shibuya indominus leesin leesin_corrupted magma makima medic memory_patcher naoya nonbreath oblivion red_dragon_apocalypse saptipus scout spiderman storm sukuna void_worm warden yoru",
    "C": "assassin avantgarde baldwin_iv chunram coco corrupted_toxic crashno eclipse grabber grenadier hitman inferno infinity_detector jogo mahoraga marcus mocobomb nytrom okinawa ragdoller rainbowking reguard rewinder reze sacrifice sheep_eat_human shield_counter soul_master subaru tank villain yoin yuta",
    "D": "aizen claude death_creator despair ember gundevil higuruma ranger shadow toji trickster",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "charger cheater guardian lane_devil nebulloid psyker reaper saber saitama sans shockworld tokyo_madness warden warigari zeropang",
        "S": "artillery bibimmyeon frost hakari midorini mogger shironi spiderman storm tank toxic yokai yoon_suk_yeol",
        "A": "alphamale aoni excusemesir full_rage gojo_shibuya indominus jogo mahoraga memory_patcher nonbreath ragdoller reinhard saptipus slasher sukuna vanguard void_worm",
        "B": "aizo alea bunnyhop denji erceus gojo grabber grenadier leesin_corrupted makima marionettist medic mocobomb naoya nebula rainbowking red_dragon_apocalypse reguard sacrifice soul_master trapper voltrix yoru",
        "C": "baldwin_iv bruiser coco death_creator ember inferno leesin magma marcus oblivion toji villain yoin yuta",
        "D": "aizen akani assassin avantgarde chunram claude corrupted_toxic crashno despair eclipse gundevil higuruma hitman infinity_detector nytrom okinawa perfect_face ranger rewinder reze scout shadow sheep_eat_human shield_counter subaru trickster",
    },
    "gemgrab": {
        "S+": "artillery hakari lane_devil nebulloid psyker reaper sans shironi shockworld warigari yoon_suk_yeol zeropang",
        "S": "frost gojo_shibuya marionettist memory_patcher mogger perfect_face reinhard saitama spiderman tokyo_madness toxic trapper",
        "A": "aizo alea alphamale bibimmyeon bunnyhop charger cheater erceus excusemesir full_rage guardian indominus midorini nebula nonbreath saber saptipus storm yokai",
        "B": "aoni bruiser denji gojo grabber grenadier jogo leesin leesin_corrupted mahoraga makima mocobomb naoya oblivion ragdoller red_dragon_apocalypse slasher vanguard void_worm warden yoru yuta",
        "C": "akani avantgarde claude coco corrupted_toxic crashno hitman inferno infinity_detector magma marcus medic okinawa rainbowking rewinder sacrifice soul_master sukuna toji voltrix",
        "D": "aizen assassin baldwin_iv chunram death_creator despair eclipse ember gundevil higuruma nytrom ranger reguard reze scout shadow sheep_eat_human shield_counter subaru tank trickster villain yoin",
    },
    "hotzone": {
        "S+": "frost lane_devil mogger psyker reaper reinhard saber saitama sans shironi shockworld trapper warigari yoon_suk_yeol zeropang",
        "S": "artillery bibimmyeon memory_patcher midorini nebulloid perfect_face slasher spiderman tokyo_madness toxic yokai",
        "A": "aizo alphamale bruiser bunnyhop denji erceus excusemesir full_rage gojo_shibuya hakari marionettist naoya nebula nonbreath red_dragon_apocalypse saptipus",
        "B": "aizen akani alea aoni charger gojo guardian leesin_corrupted magma mahoraga marcus oblivion storm vanguard void_worm voltrix warden",
        "C": "avantgarde cheater coco corrupted_toxic eclipse ember grabber grenadier gundevil indominus infinity_detector jogo leesin makima medic mocobomb okinawa rewinder shadow soul_master subaru sukuna tank toji yoru yuta",
        "D": "assassin baldwin_iv chunram claude crashno death_creator despair higuruma hitman inferno nytrom ragdoller rainbowking ranger reguard reze sacrifice scout sheep_eat_human shield_counter trickster villain yoin",
    },
    "heist": {
        "S+": "aizo akani aoni bruiser charger full_rage guardian leesin leesin_corrupted midorini nebulloid reaper reinhard saber saitama sans scout shironi sukuna toxic trapper vanguard yokai zeropang",
        "S": "alea assassin bunnyhop chunram hakari marionettist medic nebula nytrom perfect_face psyker slasher voltrix",
        "A": "alphamale erceus gojo oblivion reze shockworld villain yoon_suk_yeol yoru",
        "B": "artillery avantgarde baldwin_iv crashno denji eclipse gojo_shibuya inferno magma makima mogger naoya ranger red_dragon_apocalypse sheep_eat_human shield_counter soul_master subaru warigari yoin",
        "C": "despair excusemesir frost hitman okinawa ragdoller reguard storm tokyo_madness trickster warden",
        "D": "aizen bibimmyeon cheater claude coco corrupted_toxic death_creator ember grabber grenadier gundevil higuruma indominus infinity_detector jogo lane_devil mahoraga marcus memory_patcher mocobomb nonbreath rainbowking rewinder sacrifice saptipus shadow spiderman tank toji void_worm yuta",
    },
    "boss": {
        "S+": "alphamale full_rage hakari midorini nebula reaper sans zeropang",
        "S": "alea aoni bruiser frost marionettist mogger saitama shockworld slasher voltrix warigari yokai yoru",
        "A": "aizo bunnyhop denji erceus lane_devil nebulloid nytrom oblivion perfect_face psyker scout shironi sukuna warden yoon_suk_yeol",
        "B": "assassin avantgarde bibimmyeon chunram excusemesir gojo guardian infinity_detector leesin magma medic red_dragon_apocalypse reinhard saber sheep_eat_human shield_counter spiderman storm vanguard villain",
        "C": "akani artillery baldwin_iv charger claude corrupted_toxic crashno death_creator despair eclipse gojo_shibuya grabber grenadier gundevil hitman indominus inferno leesin_corrupted mahoraga makima marcus memory_patcher nonbreath okinawa ragdoller rainbowking ranger reguard rewinder reze saptipus soul_master tank tokyo_madness toxic trapper trickster void_worm yuta",
        "D": "aizen cheater coco ember higuruma jogo mocobomb naoya sacrifice shadow subaru toji yoin",
    },
}
_TL_STATS = {"aizen":[22,15,22,48,4,21],"aizo":[70,59,69,71,85,66],"akani":[42,14,29,55,88,26],"alea":[68,51,74,56,80,81],"alphamale":[72,70,66,65,67,91],"aoni":[72,67,53,58,98,84],"artillery":[66,76,91,85,51,28],"assassin":[29,7,9,5,81,43],"avantgarde":[38,21,34,35,56,43],"baldwin_iv":[28,33,8,16,56,28],"bibimmyeon":[56,74,70,76,9,50],"bruiser":[66,40,51,70,86,83],"bunnyhop":[67,56,66,61,78,72],"charger":[67,86,69,53,93,34],"cheater":[42,85,69,35,1,20],"chunram":[34,7,18,18,82,45],"claude":[19,22,22,15,8,31],"coco":[23,26,23,38,15,15],"corrupted_toxic":[23,10,29,29,16,32],"crashno":[25,15,27,5,47,28],"death_creator":[19,29,14,21,9,22],"denji":[59,51,50,70,59,62],"despair":[19,10,21,9,24,30],"eclipse":[31,12,21,34,59,27],"ember":[21,25,17,36,5,22],"erceus":[63,49,68,60,67,70],"excusemesir":[57,64,69,72,36,45],"frost":[72,85,77,85,36,76],"full_rage":[80,72,70,64,96,98],"gojo":[56,57,56,48,72,48],"gojo_shibuya":[60,70,83,64,53,28],"grabber":[33,51,45,33,5,31],"grenadier":[37,54,41,33,22,37],"guardian":[69,88,68,55,94,41],"gundevil":[20,1,10,35,16,37],"hakari":[83,83,88,72,83,88],"higuruma":[9,9,7,6,3,20],"hitman":[22,4,28,14,29,36],"indominus":[43,69,65,33,15,35],"inferno":[34,35,30,21,56,27],"infinity_detector":[29,15,29,34,12,56],"jogo":[34,67,41,33,7,21],"lane_devil":[69,89,87,94,5,68],"leesin":[46,24,43,24,94,46],"leesin_corrupted":[59,58,60,43,97,38],"magma":[48,40,36,57,58,52],"mahoraga":[36,63,43,44,3,28],"makima":[40,58,46,26,45,28],"marcus":[31,27,31,40,19,39],"marionettist":[74,59,78,71,80,81],"medic":[45,41,26,31,80,47],"memory_patcher":[53,65,75,80,15,32],"midorini":[84,83,74,78,94,90],"mocobomb":[31,52,40,39,7,16],"mogger":[78,79,83,92,55,78],"naoya":[46,46,59,62,49,13],"nebula":[69,43,67,63,83,87],"nebulloid":[86,94,95,83,89,71],"nonbreath":[45,61,69,69,3,23],"nytrom":[38,9,13,20,83,64],"oblivion":[57,35,55,57,71,69],"okinawa":[25,14,30,35,23,22],"perfect_face":[65,19,83,78,82,63],"psyker":[85,87,90,90,81,74],"ragdoller":[38,66,43,17,34,29],"rainbowking":[24,43,32,5,11,26],"ranger":[20,11,6,6,53,24],"reaper":[93,93,92,95,90,97],"red_dragon_apocalypse":[55,51,50,65,50,57],"reguard":[29,47,19,22,26,34],"reinhard":[76,68,81,89,85,57],"rewinder":[24,21,36,31,2,28],"reze":[26,12,10,14,64,30],"saber":[77,86,64,93,92,51],"sacrifice":[24,54,28,18,2,17],"saitama":[88,93,82,88,92,84],"sans":[93,92,89,90,99,96],"saptipus":[50,65,67,73,17,29],"scout":[40,11,17,15,92,67],"shadow":[21,12,10,38,22,21],"sheep_eat_human":[28,20,12,12,48,47],"shield_counter":[30,17,18,15,41,59],"shironi":[86,85,86,93,93,71],"shockworld":[83,91,89,95,60,82],"slasher":[73,71,53,75,85,82],"soul_master":[39,50,29,33,52,34],"spiderman":[57,79,79,76,4,45],"storm":[55,75,66,59,25,49],"subaru":[25,7,14,30,54,20],"sukuna":[59,65,35,40,88,69],"tank":[34,82,12,34,12,30],"toji":[17,23,22,28,1,11],"tokyo_madness":[65,90,84,85,26,38],"toxic":[74,85,82,75,93,34],"trapper":[71,49,82,89,94,40],"trickster":[19,7,18,6,32,35],"vanguard":[63,71,53,51,96,43],"villain":[36,28,20,12,72,47],"void_worm":[40,73,45,46,7,30],"voltrix":[61,56,39,40,83,85],"warden":[56,90,49,46,33,63],"warigari":[78,92,91,87,42,81],"yoin":[25,30,22,16,41,15],"yokai":[78,75,71,83,85,77],"yoon_suk_yeol":[81,82,95,97,62,71],"yoru":[54,47,48,39,60,77],"yuta":[27,23,44,24,16,28],"zeropang":[97,97,95,97,96,99]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":407,"aizo":400,"akani":408,"alea":407,"alphamale":407,"aoni":410,"artillery":411,"assassin":400,"avantgarde":407,"baldwin_iv":409,"bibimmyeon":406,"bruiser":407,"bunnyhop":402,"charger":406,"cheater":406,"chunram":404,"claude":410,"coco":409,"corrupted_toxic":403,"crashno":404,"death_creator":412,"denji":410,"despair":405,"eclipse":400,"ember":404,"erceus":408,"excusemesir":400,"frost":403,"full_rage":410,"gojo":414,"gojo_shibuya":403,"grabber":411,"grenadier":408,"guardian":408,"gundevil":404,"hakari":402,"higuruma":404,"hitman":407,"indominus":411,"inferno":406,"infinity_detector":407,"jogo":403,"lane_devil":400,"leesin":403,"leesin_corrupted":406,"magma":404,"mahoraga":410,"makima":408,"marcus":400,"marionettist":406,"medic":403,"memory_patcher":409,"midorini":408,"mocobomb":409,"mogger":405,"naoya":406,"nebula":409,"nebulloid":417,"nonbreath":409,"nytrom":409,"oblivion":410,"okinawa":407,"perfect_face":406,"psyker":404,"ragdoller":404,"rainbowking":406,"ranger":406,"reaper":405,"red_dragon_apocalypse":407,"reguard":408,"reinhard":410,"rewinder":410,"reze":405,"saber":405,"sacrifice":408,"saitama":406,"sans":404,"saptipus":402,"scout":408,"shadow":406,"sheep_eat_human":413,"shield_counter":408,"shironi":412,"shockworld":407,"slasher":407,"soul_master":406,"spiderman":412,"storm":408,"subaru":407,"sukuna":407,"tank":407,"toji":405,"tokyo_madness":408,"toxic":406,"trapper":407,"trickster":412,"vanguard":407,"villain":406,"void_worm":400,"voltrix":406,"warden":410,"warigari":401,"yoin":410,"yokai":408,"yoon_suk_yeol":410,"yoru":407,"yuta":405,"zeropang":407}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (75, "V75 1대1 AI 시뮬 21,960판 실측 (보스사냥 포함 5개 모드)", {"aizen": "C", "excusemesir": None, "lane_devil": None, "marcus": None, "sukuna": "A", "void_worm": None}),
    (74, "V74 1대1 AI 시뮬 21,141판 실측 (보스사냥 포함 5개 모드)", {"aoni": "S", "avantgarde": "B", "cheater": "D", "chunram": "D", "claude": "C", "death_creator": "C", "denji": "A", "gojo_shibuya": "A", "grenadier": "B", "guardian": "D", "hitman": "D", "leesin_corrupted": "A", "mahoraga": "B", "makima": "D", "marionettist": "S", "midorini": "S+", "oblivion": "A", "psyker": "S+", "ragdoller": "B", "reguard": "D", "saptipus": None, "shadow": "C", "slasher": "S", "soul_master": "B", "tank": "D", "toxic": "S"}),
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


