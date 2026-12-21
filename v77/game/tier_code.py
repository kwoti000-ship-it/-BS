# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "nebulloid reaper saitama sans zeropang",
    "S": "full_rage hakari midorini mogger obsidian psyker reinhard saber shironi shockworld trickster warigari yokai yoon_suk_yeol",
    "A": "aizo alea alphamale aoni artillery bruiser bunnyhop charger erceus frost greek_gifter guardian lane_devil marionettist nebula perfect_face slasher tokyo_madness toxic trapper vanguard",
    "B": "akani bibimmyeon cheater denji excusemesir gojo gojo_shibuya indominus leesin leesin_corrupted magma medic memory_patcher naoya nonbreath oblivion red_dragon_apocalypse saptipus spiderman storm sukuna voltrix warden yoru",
    "C": "assassin avantgarde baldwin_iv chunram claude coco corrupted_toxic crashno eclipse grabber grenadier inferno infinity_detector jogo mahoraga makima marcus mocobomb nytrom okinawa ragdoller rainbowking ranger reguard rewinder reze sacrifice scout shadow sheep_eat_human shield_counter soul_master subaru tank toji villain void_worm yoin yuta",
    "D": "aizen death_creator despair ember gundevil higuruma hitman",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "greek_gifter guardian nebulloid obsidian psyker reaper saber saitama sans shockworld tokyo_madness trickster warden warigari zeropang",
        "S": "artillery bibimmyeon charger cheater frost hakari lane_devil midorini mogger shironi spiderman toxic yoon_suk_yeol",
        "A": "alphamale aoni excusemesir full_rage gojo_shibuya indominus jogo memory_patcher ragdoller reinhard saptipus slasher storm sukuna tank vanguard yokai",
        "B": "aizo alea bunnyhop claude denji erceus gojo grabber grenadier leesin_corrupted mahoraga makima marionettist mocobomb naoya nebula nonbreath rainbowking red_dragon_apocalypse reguard sacrifice soul_master trapper void_worm voltrix yoru",
        "C": "baldwin_iv bruiser coco death_creator ember inferno magma medic oblivion rewinder toji villain yoin",
        "D": "aizen akani assassin avantgarde chunram corrupted_toxic crashno despair eclipse gundevil higuruma hitman infinity_detector leesin marcus nytrom okinawa perfect_face ranger reze scout shadow sheep_eat_human shield_counter subaru yuta",
    },
    "gemgrab": {
        "S+": "artillery greek_gifter hakari lane_devil nebulloid obsidian psyker reaper sans shironi shockworld trickster warigari yoon_suk_yeol zeropang",
        "S": "excusemesir frost gojo_shibuya marionettist mogger perfect_face reinhard saitama spiderman tokyo_madness toxic trapper",
        "A": "aizo alea alphamale bibimmyeon bunnyhop charger cheater erceus full_rage guardian indominus memory_patcher midorini nebula nonbreath saber saptipus storm yokai",
        "B": "aoni bruiser claude denji gojo grabber jogo leesin_corrupted naoya oblivion ragdoller red_dragon_apocalypse slasher vanguard void_worm warden yoru",
        "C": "akani avantgarde coco corrupted_toxic crashno grenadier hitman inferno infinity_detector leesin magma mahoraga makima marcus mocobomb okinawa rainbowking rewinder sacrifice soul_master sukuna toji voltrix yuta",
        "D": "aizen assassin baldwin_iv chunram death_creator despair eclipse ember gundevil higuruma medic nytrom ranger reguard reze scout shadow sheep_eat_human shield_counter subaru tank villain yoin",
    },
    "hotzone": {
        "S+": "greek_gifter lane_devil mogger obsidian psyker reaper reinhard saber saitama sans shironi shockworld tokyo_madness trapper trickster warigari yoon_suk_yeol zeropang",
        "S": "artillery bibimmyeon frost memory_patcher midorini nebulloid perfect_face slasher spiderman toxic yokai",
        "A": "aizo alphamale bruiser denji erceus excusemesir full_rage gojo_shibuya hakari marionettist naoya nonbreath red_dragon_apocalypse saptipus",
        "B": "aizen akani alea aoni bunnyhop charger gojo guardian leesin_corrupted magma mahoraga nebula oblivion shadow storm vanguard void_worm warden",
        "C": "avantgarde cheater coco corrupted_toxic eclipse ember grabber grenadier gundevil indominus infinity_detector jogo leesin marcus medic mocobomb okinawa rewinder soul_master subaru sukuna tank toji voltrix yoru yuta",
        "D": "assassin baldwin_iv chunram claude crashno death_creator despair higuruma hitman inferno makima nytrom ragdoller rainbowking ranger reguard reze sacrifice scout sheep_eat_human shield_counter villain yoin",
    },
    "heist": {
        "S+": "akani aoni bruiser charger full_rage guardian leesin leesin_corrupted midorini nebula nebulloid reaper reinhard saber saitama sans scout shironi sukuna toxic trapper vanguard yokai zeropang",
        "S": "aizo alea bunnyhop chunram hakari marionettist medic nytrom perfect_face psyker slasher voltrix",
        "A": "alphamale assassin erceus gojo mogger oblivion ranger reze shockworld villain yoon_suk_yeol yoru",
        "B": "artillery avantgarde baldwin_iv crashno denji eclipse gojo_shibuya inferno magma makima naoya obsidian red_dragon_apocalypse sheep_eat_human soul_master subaru trickster warigari yoin",
        "C": "excusemesir frost hitman marcus ragdoller reguard shield_counter storm tokyo_madness warden",
        "D": "aizen bibimmyeon cheater claude coco corrupted_toxic death_creator despair ember grabber greek_gifter grenadier gundevil higuruma indominus infinity_detector jogo lane_devil mahoraga memory_patcher mocobomb nonbreath okinawa rainbowking rewinder sacrifice saptipus shadow spiderman tank toji void_worm yuta",
    },
    "boss": {
        "S+": "alphamale full_rage hakari midorini nebula reaper sans zeropang",
        "S": "alea aoni bruiser bunnyhop frost marionettist mogger obsidian saitama shockworld slasher voltrix warigari yokai yoru",
        "A": "aizo denji erceus lane_devil nebulloid nytrom oblivion perfect_face psyker scout shironi sukuna warden yoon_suk_yeol",
        "B": "avantgarde bibimmyeon chunram gojo greek_gifter guardian infinity_detector leesin magma medic red_dragon_apocalypse reinhard saber sheep_eat_human shield_counter spiderman storm trickster vanguard villain",
        "C": "akani artillery assassin baldwin_iv charger claude corrupted_toxic crashno despair eclipse excusemesir gojo_shibuya grabber grenadier gundevil hitman indominus inferno leesin_corrupted mahoraga makima marcus memory_patcher nonbreath ragdoller rainbowking ranger reguard rewinder reze saptipus shadow soul_master tank tokyo_madness toxic trapper void_worm yuta",
        "D": "aizen cheater coco death_creator ember higuruma jogo mocobomb naoya okinawa sacrifice subaru toji yoin",
    },
}
_TL_STATS = {"aizen":[20,11,20,44,5,19],"aizo":[68,56,65,70,85,64],"akani":[41,10,26,52,88,28],"alea":[65,44,70,57,78,78],"alphamale":[71,68,64,64,69,91],"aoni":[68,65,44,53,98,82],"artillery":[65,74,90,82,50,29],"assassin":[26,4,13,5,70,37],"avantgarde":[36,18,31,32,56,43],"baldwin_iv":[26,30,6,16,55,24],"bibimmyeon":[55,74,68,74,12,48],"bruiser":[64,38,48,63,86,83],"bunnyhop":[65,54,62,57,80,74],"charger":[65,84,61,51,93,36],"cheater":[41,83,66,34,2,20],"chunram":[33,8,13,14,75,52],"claude":[32,54,43,21,15,28],"coco":[23,25,23,34,18,15],"corrupted_toxic":[23,11,26,30,17,30],"crashno":[24,13,23,5,54,27],"death_creator":[17,27,21,13,6,19],"denji":[58,46,50,71,59,63],"despair":[17,5,14,5,20,40],"eclipse":[29,12,18,32,57,26],"ember":[20,33,12,39,2,16],"erceus":[62,44,68,63,63,70],"excusemesir":[54,63,76,63,34,33],"frost":[70,82,75,82,36,77],"full_rage":[79,70,66,63,97,98],"gojo":[54,57,52,43,73,45],"gojo_shibuya":[56,66,80,61,50,25],"grabber":[32,49,41,34,8,28],"greek_gifter":[68,98,96,93,1,50],"grenadier":[34,48,38,29,22,35],"guardian":[66,87,68,42,94,40],"gundevil":[19,1,9,32,15,35],"hakari":[83,83,87,72,84,87],"higuruma":[9,10,7,5,3,18],"hitman":[21,5,22,15,26,36],"indominus":[42,63,62,30,19,35],"inferno":[31,30,27,18,54,27],"infinity_detector":[29,14,26,34,13,56],"jogo":[32,64,42,30,6,19],"lane_devil":[67,84,91,93,4,63],"leesin":[45,20,38,23,94,46],"leesin_corrupted":[58,56,60,42,97,36],"magma":[46,35,32,54,59,52],"mahoraga":[34,60,40,41,3,29],"makima":[38,54,37,19,44,33],"marcus":[28,20,31,30,29,30],"marionettist":[73,57,76,68,81,82],"medic":[43,34,22,29,83,47],"memory_patcher":[53,61,73,78,18,34],"midorini":[83,82,73,77,94,89],"mocobomb":[28,48,32,37,7,15],"mogger":[78,77,80,90,61,82],"naoya":[44,42,55,62,46,15],"nebula":[68,41,65,60,86,87],"nebulloid":[85,90,94,81,90,71],"nonbreath":[44,57,64,68,3,26],"nytrom":[37,9,10,19,84,63],"oblivion":[55,31,51,53,71,69],"obsidian":[81,89,90,89,55,79],"okinawa":[23,12,28,33,21,21],"perfect_face":[65,19,81,76,83,65],"psyker":[84,87,88,90,83,73],"ragdoller":[37,65,41,14,37,26],"rainbowking":[24,44,32,6,12,25],"ranger":[28,15,7,6,74,38],"reaper":[93,91,91,95,90,98],"red_dragon_apocalypse":[52,44,46,62,54,56],"reguard":[29,48,19,19,23,38],"reinhard":[75,67,78,87,86,57],"rewinder":[25,27,33,34,2,29],"reze":[25,12,11,13,63,26],"saber":[76,85,64,92,92,49],"sacrifice":[25,57,28,18,2,20],"saitama":[87,92,82,86,93,84],"sans":[93,92,86,91,99,97],"saptipus":[49,62,64,70,16,31],"scout":[39,8,17,13,92,66],"shadow":[25,8,14,52,19,31],"sheep_eat_human":[27,18,11,10,48,49],"shield_counter":[28,15,19,11,36,59],"shironi":[85,83,85,93,93,69],"shockworld":[84,91,88,95,65,81],"slasher":[71,70,45,75,84,82],"soul_master":[39,50,26,29,53,35],"spiderman":[56,78,74,75,8,48],"storm":[53,72,65,54,24,49],"subaru":[23,5,11,28,53,18],"sukuna":[59,65,36,34,89,73],"tank":[32,71,15,34,16,24],"toji":[24,33,35,35,0,17],"tokyo_madness":[65,90,84,85,27,37],"toxic":[73,83,81,74,94,32],"trapper":[68,44,79,87,93,37],"trickster":[80,95,94,96,60,53],"vanguard":[60,65,47,48,96,44],"villain":[35,24,21,10,74,46],"void_worm":[35,54,50,41,7,22],"voltrix":[58,54,36,35,84,82],"warden":[56,89,48,43,37,64],"warigari":[78,89,90,85,48,80],"yoin":[24,30,19,13,42,17],"yokai":[76,73,65,81,86,75],"yoon_suk_yeol":[80,77,95,96,61,73],"yoru":[53,47,40,36,61,80],"yuta":[25,20,39,22,13,28],"zeropang":[97,98,97,98,94,96]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":404,"aizo":400,"akani":402,"alea":401,"alphamale":401,"aoni":401,"artillery":402,"assassin":400,"avantgarde":400,"baldwin_iv":400,"bibimmyeon":402,"bruiser":401,"bunnyhop":402,"charger":401,"cheater":400,"chunram":402,"claude":402,"coco":400,"corrupted_toxic":400,"crashno":400,"death_creator":402,"denji":400,"despair":400,"eclipse":402,"ember":401,"erceus":402,"excusemesir":402,"frost":400,"full_rage":401,"gojo":401,"gojo_shibuya":400,"grabber":405,"greek_gifter":402,"grenadier":403,"guardian":401,"gundevil":400,"hakari":400,"higuruma":400,"hitman":401,"indominus":400,"inferno":404,"infinity_detector":401,"jogo":403,"lane_devil":403,"leesin":401,"leesin_corrupted":401,"magma":401,"mahoraga":402,"makima":402,"marcus":401,"marionettist":403,"medic":402,"memory_patcher":403,"midorini":400,"mocobomb":401,"mogger":401,"naoya":401,"nebula":400,"nebulloid":403,"nonbreath":401,"nytrom":401,"oblivion":406,"obsidian":400,"okinawa":402,"perfect_face":401,"psyker":403,"ragdoller":401,"rainbowking":400,"ranger":400,"reaper":403,"red_dragon_apocalypse":401,"reguard":400,"reinhard":405,"rewinder":400,"reze":402,"saber":400,"sacrifice":400,"saitama":400,"sans":400,"saptipus":400,"scout":402,"shadow":400,"sheep_eat_human":402,"shield_counter":401,"shironi":401,"shockworld":401,"slasher":401,"soul_master":400,"spiderman":400,"storm":402,"subaru":401,"sukuna":400,"tank":401,"toji":400,"tokyo_madness":400,"toxic":404,"trapper":401,"trickster":401,"vanguard":402,"villain":401,"void_worm":403,"voltrix":400,"warden":404,"warigari":400,"yoin":400,"yokai":401,"yoon_suk_yeol":400,"yoru":403,"yuta":402,"zeropang":401}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (77, "V77 1대1 AI 시뮬 22,069판 실측 (보스사냥 포함 5개 모드)", {"claude": "D", "hitman": "C", "makima": "B", "obsidian": None, "ranger": "D", "scout": "B", "shadow": "D", "shironi": "S+", "sukuna": "A", "toji": "D", "trickster": "D", "voltrix": "A"}),
    (76, "V76 1대1 AI 시뮬 22,196판 실측 (보스사냥 포함 5개 모드)", {"greek_gifter": None, "sukuna": "B", "void_worm": "B"}),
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


