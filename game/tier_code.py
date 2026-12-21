# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "bad_idol nebulloid reaper saitama sans zeropang",
    "S": "full_rage hakari midorini mogger obsidian psyker saber shironi shockworld trickster warigari yokai yoon_suk_yeol",
    "A": "aizo alea alphamale aoni artillery bruiser bunnyhop chaos_rand charger death_deal frost greek_gifter guardian lane_devil marionettist nebula perfect_face reinhard slasher tokyo_madness toxic trapper vanguard",
    "B": "avantgarde bibimmyeon cheater denji dragunov erceus excusemesir gojo gojo_shibuya leesin leesin_corrupted magma marcus medic memory_patcher naoya nonbreath oblivion red_dragon_apocalypse saptipus spiderman storm sukuna tank void_worm voltrix warden yoru",
    "C": "akani assassin baldwin_iv chunram claude coco crashno eclipse grabber grenadier indominus inferno infinity_detector jogo mahoraga makima mocobomb nytrom ragdoller rainbowking ranger reguard reze sacrifice scout shadow sheep_eat_human shield_counter soul_master villain yuta",
    "D": "aizen corrupted_toxic death_creator despair ember gundevil higuruma hitman okinawa rewinder subaru toji yoin",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol cheater death_deal greek_gifter guardian nebulloid obsidian reaper saitama sans shockworld tokyo_madness trickster warden warigari zeropang",
        "S": "artillery chaos_rand charger frost hakari lane_devil midorini mogger psyker saber shironi spiderman tank toxic void_worm yoon_suk_yeol",
        "A": "alphamale aoni bibimmyeon full_rage gojo_shibuya jogo mahoraga memory_patcher ragdoller reinhard slasher storm sukuna vanguard yokai",
        "B": "aizo alea bunnyhop claude denji erceus excusemesir gojo grabber grenadier indominus leesin_corrupted makima marcus marionettist mocobomb nonbreath rainbowking red_dragon_apocalypse reguard sacrifice saptipus soul_master trapper voltrix yoru",
        "C": "avantgarde baldwin_iv bruiser coco death_creator inferno magma medic naoya nebula oblivion toji villain yoin",
        "D": "aizen akani assassin chunram corrupted_toxic crashno despair dragunov eclipse ember gundevil higuruma hitman infinity_detector leesin nytrom okinawa perfect_face ranger rewinder reze scout shadow sheep_eat_human shield_counter subaru yuta",
    },
    "gemgrab": {
        "S+": "artillery bad_idol death_deal greek_gifter hakari lane_devil nebulloid obsidian psyker reaper saitama sans shockworld trickster warigari yoon_suk_yeol zeropang",
        "S": "chaos_rand frost gojo_shibuya marionettist mogger perfect_face reinhard shironi tokyo_madness toxic trapper",
        "A": "aizo alea alphamale avantgarde bibimmyeon bunnyhop charger cheater erceus full_rage guardian memory_patcher midorini nebula nonbreath saber saptipus spiderman storm void_worm yokai",
        "B": "aoni bruiser denji excusemesir gojo grabber indominus jogo leesin_corrupted marcus naoya oblivion rainbowking red_dragon_apocalypse slasher vanguard",
        "C": "akani claude dragunov grenadier hitman infinity_detector leesin magma mahoraga makima mocobomb okinawa ragdoller reguard sacrifice soul_master sukuna tank toji voltrix warden yoru yuta",
        "D": "aizen assassin baldwin_iv chunram coco corrupted_toxic crashno death_creator despair eclipse ember gundevil higuruma inferno medic nytrom ranger rewinder reze scout shadow sheep_eat_human shield_counter subaru villain yoin",
    },
    "hotzone": {
        "S+": "bad_idol greek_gifter lane_devil mogger obsidian psyker reaper reinhard saber saitama sans shironi shockworld tokyo_madness trapper trickster yoon_suk_yeol zeropang",
        "S": "artillery chaos_rand death_deal frost memory_patcher nebulloid perfect_face warigari yokai",
        "A": "aizo alphamale bibimmyeon bruiser denji erceus excusemesir full_rage hakari marionettist midorini nonbreath saptipus slasher spiderman toxic void_worm",
        "B": "akani alea aoni bunnyhop charger dragunov gojo_shibuya guardian leesin_corrupted magma marcus mocobomb naoya nebula oblivion red_dragon_apocalypse shadow storm tank vanguard warden",
        "C": "aizen avantgarde cheater coco corrupted_toxic ember gojo grabber grenadier gundevil indominus infinity_detector jogo leesin mahoraga medic okinawa soul_master subaru sukuna toji voltrix yoru",
        "D": "assassin baldwin_iv chunram claude crashno death_creator despair eclipse higuruma hitman inferno makima nytrom ragdoller rainbowking ranger reguard rewinder reze sacrifice scout sheep_eat_human shield_counter villain yoin yuta",
    },
    "heist": {
        "S+": "akani aoni charger full_rage guardian leesin leesin_corrupted midorini nebulloid reaper reinhard saber saitama sans scout shironi sukuna toxic trapper vanguard yokai zeropang",
        "S": "aizo alea avantgarde bruiser bunnyhop hakari marionettist medic nebula nytrom perfect_face psyker slasher voltrix",
        "A": "alphamale assassin bad_idol chunram eclipse gojo mogger oblivion ranger reze shockworld trickster villain yoon_suk_yeol",
        "B": "artillery baldwin_iv chaos_rand crashno denji dragunov erceus gojo_shibuya inferno magma naoya obsidian ragdoller red_dragon_apocalypse sheep_eat_human soul_master subaru warigari yoru",
        "C": "despair excusemesir frost hitman makima marcus reguard shield_counter storm tank tokyo_madness warden yoin",
        "D": "aizen bibimmyeon cheater claude coco corrupted_toxic death_creator death_deal ember grabber greek_gifter grenadier gundevil higuruma indominus infinity_detector jogo lane_devil mahoraga memory_patcher mocobomb nonbreath okinawa rainbowking rewinder sacrifice saptipus shadow spiderman toji void_worm yuta",
    },
    "boss": {
        "S+": "alphamale bad_idol full_rage midorini nebula reaper sans zeropang",
        "S": "alea aoni bruiser frost hakari marionettist mogger obsidian psyker saitama shockworld slasher voltrix warigari yoru",
        "A": "aizo bunnyhop dragunov erceus lane_devil nebulloid nytrom oblivion perfect_face scout shironi sukuna warden yokai yoon_suk_yeol",
        "B": "avantgarde bibimmyeon chaos_rand chunram death_deal denji despair gojo greek_gifter hitman infinity_detector leesin magma marcus medic red_dragon_apocalypse reinhard saber sheep_eat_human shield_counter spiderman storm trickster vanguard villain",
        "C": "akani artillery assassin charger claude corrupted_toxic crashno eclipse excusemesir gojo_shibuya grabber grenadier guardian gundevil indominus inferno leesin_corrupted mahoraga makima memory_patcher nonbreath ragdoller rainbowking ranger reguard reze saptipus shadow soul_master tank tokyo_madness toxic trapper void_worm yuta",
        "D": "aizen baldwin_iv cheater coco death_creator ember higuruma jogo mocobomb naoya okinawa rewinder sacrifice subaru toji yoin",
    },
}
_TL_STATS = {"aizen":[17,8,14,36,6,20],"aizo":[67,55,65,66,84,66],"akani":[39,9,27,48,87,25],"alea":[62,43,67,50,76,76],"alphamale":[72,66,67,67,69,91],"aoni":[69,65,45,56,98,82],"artillery":[65,75,89,84,47,30],"assassin":[27,8,14,8,67,38],"avantgarde":[52,32,60,38,82,48],"bad_idol":[88,92,94,95,71,86],"baldwin_iv":[24,24,6,13,55,21],"bibimmyeon":[54,72,64,74,13,48],"bruiser":[61,35,46,61,82,82],"bunnyhop":[64,51,60,58,81,71],"chaos_rand":[69,84,82,80,58,42],"charger":[65,85,62,49,93,37],"cheater":[42,87,69,31,2,21],"chunram":[32,9,12,16,72,48],"claude":[27,45,26,18,13,32],"coco":[22,24,19,37,17,14],"corrupted_toxic":[22,8,21,31,19,29],"crashno":[25,14,21,4,53,31],"death_creator":[17,25,14,16,10,21],"death_deal":[63,96,89,83,8,42],"denji":[55,44,50,69,57,59],"despair":[19,4,14,8,24,45],"dragunov":[40,17,22,45,48,69],"eclipse":[28,10,16,19,65,27],"ember":[18,22,16,36,3,15],"erceus":[58,41,67,60,56,66],"excusemesir":[46,52,58,61,27,34],"frost":[70,79,79,82,36,75],"full_rage":[78,69,62,63,96,97],"gojo":[53,59,52,40,73,43],"gojo_shibuya":[55,66,77,59,48,24],"grabber":[31,47,44,30,5,30],"greek_gifter":[68,96,92,91,1,59],"grenadier":[33,45,39,32,21,30],"guardian":[67,89,68,45,93,40],"gundevil":[18,1,9,35,13,32],"hakari":[81,83,86,69,84,82],"higuruma":[11,13,13,9,2,16],"hitman":[21,7,24,8,25,42],"indominus":[39,60,57,25,18,33],"inferno":[30,30,21,17,53,27],"infinity_detector":[29,13,23,36,15,57],"jogo":[32,63,43,27,6,20],"lane_devil":[67,76,86,90,9,73],"leesin":[44,18,36,25,94,45],"leesin_corrupted":[58,54,59,42,96,38],"magma":[45,31,31,52,59,50],"mahoraga":[33,60,35,39,4,27],"makima":[36,55,34,22,39,32],"marcus":[48,49,58,60,29,45],"marionettist":[71,54,75,67,80,79],"medic":[41,32,18,24,80,49],"memory_patcher":[51,61,72,77,15,31],"midorini":[82,81,73,73,94,89],"mocobomb":[31,53,33,43,10,16],"mogger":[77,77,80,89,64,78],"naoya":[43,38,56,59,47,14],"nebula":[65,38,61,57,84,86],"nebulloid":[85,91,94,81,89,71],"nonbreath":[42,53,62,64,4,26],"nytrom":[36,8,12,16,84,62],"oblivion":[53,28,48,49,70,68],"obsidian":[80,91,90,89,53,79],"okinawa":[20,8,23,29,20,20],"perfect_face":[63,18,78,77,81,62],"psyker":[84,85,88,89,81,75],"ragdoller":[39,66,36,8,56,28],"rainbowking":[29,56,41,4,13,30],"ranger":[27,14,8,4,72,37],"reaper":[92,90,90,96,89,97],"red_dragon_apocalypse":[51,44,43,59,54,53],"reguard":[31,51,25,17,23,38],"reinhard":[74,63,78,87,85,56],"rewinder":[12,5,16,17,2,20],"reze":[24,10,11,9,63,28],"saber":[76,85,63,91,91,49],"sacrifice":[24,57,23,17,2,19],"saitama":[87,91,85,86,93,82],"sans":[93,92,85,91,99,96],"saptipus":[47,59,63,68,17,28],"scout":[39,8,13,14,91,67],"shadow":[24,10,12,50,21,26],"sheep_eat_human":[25,16,12,9,44,47],"shield_counter":[29,12,20,15,37,59],"shironi":[84,83,85,92,93,68],"shockworld":[83,90,88,95,62,79],"slasher":[69,67,42,70,84,82],"soul_master":[38,47,24,29,55,34],"spiderman":[57,79,74,74,10,47],"storm":[52,71,65,54,22,49],"subaru":[21,3,9,23,54,17],"sukuna":[57,61,33,31,89,71],"tank":[41,82,23,40,26,31],"toji":[19,30,25,25,1,12],"tokyo_madness":[64,90,83,86,25,36],"toxic":[72,80,79,73,94,35],"trapper":[68,43,78,86,93,40],"trickster":[81,96,95,97,62,55],"vanguard":[60,69,46,47,95,43],"villain":[34,22,18,11,73,45],"void_worm":[50,74,66,63,9,36],"voltrix":[57,50,38,35,83,78],"warden":[53,87,40,42,37,62],"warigari":[77,88,90,84,48,78],"yoin":[21,23,19,12,36,16],"yokai":[75,73,64,80,86,70],"yoon_suk_yeol":[81,77,95,96,64,74],"yoru":[50,43,38,34,57,77],"yuta":[23,18,35,21,14,28],"zeropang":[97,99,98,98,92,97]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":402,"aizo":401,"akani":401,"alea":401,"alphamale":400,"aoni":400,"artillery":402,"assassin":400,"avantgarde":400,"bad_idol":400,"baldwin_iv":400,"bibimmyeon":402,"bruiser":402,"bunnyhop":407,"chaos_rand":400,"charger":401,"cheater":403,"chunram":402,"claude":400,"coco":402,"corrupted_toxic":401,"crashno":403,"death_creator":401,"death_deal":401,"denji":400,"despair":401,"dragunov":401,"eclipse":401,"ember":402,"erceus":400,"excusemesir":401,"frost":401,"full_rage":401,"gojo":402,"gojo_shibuya":401,"grabber":400,"greek_gifter":401,"grenadier":400,"guardian":400,"gundevil":401,"hakari":401,"higuruma":401,"hitman":400,"indominus":402,"inferno":402,"infinity_detector":402,"jogo":401,"lane_devil":400,"leesin":403,"leesin_corrupted":401,"magma":402,"mahoraga":402,"makima":402,"marcus":400,"marionettist":403,"medic":401,"memory_patcher":401,"midorini":401,"mocobomb":400,"mogger":400,"naoya":400,"nebula":400,"nebulloid":401,"nonbreath":400,"nytrom":400,"oblivion":400,"obsidian":402,"okinawa":400,"perfect_face":401,"psyker":402,"ragdoller":400,"rainbowking":401,"ranger":402,"reaper":400,"red_dragon_apocalypse":402,"reguard":402,"reinhard":405,"rewinder":402,"reze":403,"saber":401,"sacrifice":400,"saitama":403,"sans":403,"saptipus":401,"scout":400,"shadow":402,"sheep_eat_human":401,"shield_counter":403,"shironi":401,"shockworld":400,"slasher":401,"soul_master":400,"spiderman":400,"storm":400,"subaru":401,"sukuna":400,"tank":401,"toji":401,"tokyo_madness":400,"toxic":401,"trapper":402,"trickster":401,"vanguard":402,"villain":402,"void_worm":401,"voltrix":403,"warden":403,"warigari":405,"yoin":402,"yokai":400,"yoon_suk_yeol":401,"yoru":400,"yuta":401,"zeropang":402}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (78, "V78 1대1 AI 시뮬 22,869판 실측 (보스사냥 포함 5개 모드)", {"akani": "B", "avantgarde": "C", "bad_idol": None, "chaos_rand": None, "corrupted_toxic": "C", "death_deal": None, "dragunov": None, "erceus": "A", "indominus": "B", "marcus": "C", "okinawa": "C", "reinhard": "S", "rewinder": "C", "subaru": "C", "tank": "C", "toji": "C", "void_worm": "C", "yoin": "C"}),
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


