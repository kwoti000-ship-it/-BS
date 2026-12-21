# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "bad_idol nebulloid reaper saitama sans zeropang",
    "S": "full_rage hakari midorini mogger obsidian psyker saber shironi shockworld trickster warigari yoon_suk_yeol",
    "A": "aizo alea alphamale aoni artillery bruiser bunnyhop chaos_rand charger death_deal frost greek_gifter guardian lane_devil marionettist nebula perfect_face reinhard slasher tokyo_madness toxic trapper yokai",
    "B": "avantgarde bibimmyeon cheater denji dragunov erceus excusemesir gojo gojo_shibuya leesin leesin_corrupted magma marcus memory_patcher nonbreath oblivion red_dragon_apocalypse saptipus spiderman storm sukuna tank vanguard void_worm voltrix warden yoru",
    "C": "aizen akani assassin baldwin_iv chunram claude corrupted_toxic crashno death_creator eclipse ember grabber grenadier gundevil indominus inferno infinity_detector jogo mahoraga makima medic mocobomb naoya nytrom okinawa ragdoller rainbowking ranger reguard rewinder reze sacrifice scout sheep_eat_human shield_counter soul_master subaru toji villain yoin yuta",
    "D": "coco despair higuruma hitman shadow",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol cheater death_deal greek_gifter guardian nebulloid obsidian reaper shockworld tokyo_madness trickster warden warigari zeropang",
        "S": "artillery bibimmyeon chaos_rand charger frost hakari midorini mogger psyker saber saitama sans shironi spiderman tank toxic yoon_suk_yeol",
        "A": "alphamale aoni full_rage gojo_shibuya indominus jogo lane_devil ragdoller reinhard slasher storm vanguard void_worm yokai",
        "B": "aizo alea bruiser bunnyhop claude denji ember excusemesir gojo grabber grenadier leesin_corrupted mahoraga makima marcus marionettist memory_patcher mocobomb nonbreath rainbowking red_dragon_apocalypse reguard sacrifice saptipus soul_master sukuna toji trapper voltrix yoru",
        "C": "avantgarde baldwin_iv coco death_creator erceus inferno leesin magma medic naoya nebula oblivion yoin",
        "D": "aizen akani assassin chunram corrupted_toxic crashno despair dragunov eclipse gundevil higuruma hitman infinity_detector nytrom okinawa perfect_face ranger rewinder reze scout shadow sheep_eat_human shield_counter subaru villain yuta",
    },
    "gemgrab": {
        "S+": "artillery bad_idol death_deal greek_gifter lane_devil nebulloid psyker shockworld trickster warigari yoon_suk_yeol zeropang",
        "S": "chaos_rand frost gojo_shibuya hakari mogger obsidian perfect_face reaper reinhard saitama sans shironi tokyo_madness toxic trapper",
        "A": "aizo alea alphamale bibimmyeon cheater erceus full_rage guardian leesin_corrupted marionettist memory_patcher midorini nonbreath saber saptipus spiderman storm yokai",
        "B": "aoni avantgarde bruiser bunnyhop charger denji excusemesir gojo grabber indominus jogo marcus naoya nebula oblivion rainbowking red_dragon_apocalypse vanguard void_worm warden yoru",
        "C": "aizen claude corrupted_toxic death_creator dragunov ember grenadier inferno infinity_detector leesin magma mahoraga makima mocobomb okinawa ragdoller reguard rewinder sacrifice slasher soul_master sukuna tank toji voltrix yoin yuta",
        "D": "akani assassin baldwin_iv chunram coco crashno despair eclipse gundevil higuruma hitman medic nytrom ranger reze scout shadow sheep_eat_human shield_counter subaru villain",
    },
    "hotzone": {
        "S+": "bad_idol greek_gifter lane_devil mogger obsidian psyker reaper reinhard saber saitama shironi shockworld trickster yoon_suk_yeol zeropang",
        "S": "artillery bibimmyeon chaos_rand death_deal frost memory_patcher nebulloid perfect_face sans tokyo_madness trapper warigari yokai",
        "A": "aizen aizo alphamale denji ember excusemesir full_rage hakari marionettist midorini saptipus slasher spiderman toxic void_worm",
        "B": "akani alea aoni bruiser bunnyhop charger erceus gojo_shibuya guardian gundevil leesin_corrupted magma marcus naoya nebula nonbreath oblivion red_dragon_apocalypse rewinder shadow storm tank vanguard",
        "C": "avantgarde cheater coco corrupted_toxic dragunov gojo grabber grenadier indominus infinity_detector jogo leesin mahoraga medic mocobomb okinawa soul_master subaru sukuna toji voltrix warden yoin yoru",
        "D": "assassin baldwin_iv chunram claude crashno death_creator despair eclipse higuruma hitman inferno makima nytrom ragdoller rainbowking ranger reguard reze sacrifice scout sheep_eat_human shield_counter villain yuta",
    },
    "heist": {
        "S+": "akani aoni charger full_rage guardian leesin leesin_corrupted midorini nebulloid nytrom reaper reinhard saber saitama sans scout shironi sukuna toxic trapper vanguard yokai zeropang",
        "S": "aizo alea avantgarde bruiser bunnyhop hakari marionettist medic nebula perfect_face psyker slasher villain voltrix",
        "A": "alphamale assassin bad_idol baldwin_iv chaos_rand chunram eclipse gojo magma mogger oblivion ranger reze shockworld subaru trickster yoon_suk_yeol",
        "B": "artillery crashno denji dragunov erceus gojo_shibuya inferno makima naoya obsidian ragdoller red_dragon_apocalypse sheep_eat_human soul_master warigari yoin yoru",
        "C": "corrupted_toxic despair frost gundevil hitman marcus okinawa shield_counter tank tokyo_madness warden",
        "D": "aizen bibimmyeon cheater claude coco death_creator death_deal ember excusemesir grabber greek_gifter grenadier higuruma indominus infinity_detector jogo lane_devil mahoraga memory_patcher mocobomb nonbreath rainbowking reguard rewinder sacrifice saptipus shadow spiderman storm toji void_worm yuta",
    },
    "boss": {
        "S+": "alphamale full_rage midorini reaper sans zeropang",
        "S": "alea aoni bad_idol bruiser frost hakari lane_devil marionettist mogger nebula nebulloid obsidian psyker saitama shockworld slasher voltrix warigari yoon_suk_yeol yoru",
        "A": "aizo bunnyhop denji dragunov erceus nytrom oblivion perfect_face scout shironi sukuna warden yokai",
        "B": "assassin avantgarde bibimmyeon chaos_rand chunram death_deal despair greek_gifter infinity_detector leesin magma marcus medic red_dragon_apocalypse reinhard rewinder saber sheep_eat_human shield_counter spiderman storm trickster vanguard",
        "C": "artillery baldwin_iv charger cheater claude corrupted_toxic crashno death_creator ember excusemesir gojo gojo_shibuya grabber grenadier guardian gundevil hitman indominus inferno leesin_corrupted mahoraga makima memory_patcher nonbreath okinawa ragdoller rainbowking ranger reguard reze saptipus shadow soul_master subaru tank tokyo_madness toxic trapper villain void_worm yoin yuta",
        "D": "aizen akani coco eclipse higuruma jogo mocobomb naoya sacrifice toji",
    },
}
_TL_STATS = {"aizen":[29,22,23,63,15,20],"aizo":[66,54,66,64,82,66],"akani":[38,12,20,47,88,21],"alea":[61,43,65,44,79,75],"alphamale":[71,65,63,65,71,90],"aoni":[68,65,43,54,98,82],"artillery":[64,77,88,80,44,31],"assassin":[26,4,12,8,66,40],"avantgarde":[47,25,52,35,75,47],"bad_idol":[86,94,96,91,63,85],"baldwin_iv":[26,24,6,12,60,26],"bibimmyeon":[54,74,63,75,12,47],"bruiser":[61,41,46,59,81,80],"bunnyhop":[64,51,60,59,79,73],"chaos_rand":[70,81,83,85,61,41],"charger":[62,84,60,42,91,35],"cheater":[42,88,67,32,1,24],"chunram":[31,10,12,15,71,46],"claude":[28,40,37,15,13,33],"coco":[19,22,16,32,14,13],"corrupted_toxic":[24,10,24,27,25,34],"crashno":[25,17,20,4,57,27],"death_creator":[23,27,26,18,12,31],"death_deal":[62,94,88,83,4,41],"denji":[54,42,46,66,55,61],"despair":[20,7,7,9,31,43],"dragunov":[40,21,27,35,44,74],"eclipse":[25,7,14,17,68,21],"ember":[38,58,26,67,11,27],"erceus":[56,38,69,56,50,66],"excusemesir":[46,53,60,62,22,36],"frost":[70,81,79,81,31,79],"full_rage":[77,68,62,63,96,96],"gojo":[52,59,53,37,73,39],"gojo_shibuya":[54,63,77,59,46,24],"grabber":[31,42,44,31,6,30],"greek_gifter":[67,94,91,91,1,60],"grenadier":[32,46,36,31,17,28],"guardian":[65,89,64,44,92,38],"gundevil":[23,1,10,40,29,33],"hakari":[80,84,84,68,84,80],"higuruma":[12,12,14,8,4,21],"hitman":[16,6,11,8,23,31],"indominus":[39,61,58,23,17,36],"inferno":[31,32,23,18,52,31],"infinity_detector":[28,13,28,33,10,56],"jogo":[31,61,42,26,6,20],"lane_devil":[66,72,86,91,7,74],"leesin":[44,23,36,24,93,43],"leesin_corrupted":[59,52,63,46,97,35],"magma":[43,31,25,53,61,46],"mahoraga":[31,57,36,38,2,24],"makima":[35,55,33,18,40,28],"marcus":[44,50,50,56,24,42],"marionettist":[69,50,74,64,80,78],"medic":[39,30,15,28,79,43],"memory_patcher":[50,60,67,78,16,32],"midorini":[82,81,73,73,93,89],"mocobomb":[29,49,39,32,7,17],"mogger":[77,76,76,90,67,76],"naoya":[40,36,51,58,41,13],"nebula":[64,36,59,56,85,83],"nebulloid":[86,94,93,81,88,76],"nonbreath":[40,52,63,59,4,23],"nytrom":[37,5,12,15,86,66],"oblivion":[52,30,45,48,66,69],"obsidian":[79,88,83,92,50,80],"okinawa":[29,10,33,36,40,24],"perfect_face":[64,19,78,80,80,64],"psyker":[83,82,88,88,79,78],"ragdoller":[38,64,39,12,47,26],"rainbowking":[28,55,42,6,10,28],"ranger":[27,12,8,4,73,37],"reaper":[89,92,84,90,88,92],"red_dragon_apocalypse":[50,44,46,56,56,49],"reguard":[30,51,23,15,22,38],"reinhard":[73,62,78,85,85,56],"rewinder":[31,15,39,58,4,41],"reze":[25,11,12,10,63,28],"saber":[76,85,61,91,92,52],"sacrifice":[24,55,29,17,2,16],"saitama":[85,82,81,86,95,83],"sans":[88,83,82,82,98,95],"saptipus":[47,56,66,71,13,27],"scout":[37,9,10,10,89,68],"shadow":[21,7,11,44,18,24],"sheep_eat_human":[25,13,10,11,45,45],"shield_counter":[27,10,21,14,38,54],"shironi":[85,83,84,91,95,69],"shockworld":[82,89,86,95,64,78],"slasher":[67,63,39,69,83,83],"soul_master":[38,46,30,28,57,31],"spiderman":[55,76,74,72,9,45],"storm":[51,69,65,57,19,44],"subaru":[32,11,18,36,66,29],"sukuna":[56,58,32,27,89,73],"tank":[42,82,23,42,30,32],"toji":[25,42,31,34,0,19],"tokyo_madness":[63,92,82,81,23,37],"toxic":[72,80,80,68,96,35],"trapper":[67,42,80,83,93,37],"trickster":[81,95,96,97,62,57],"vanguard":[59,69,44,44,95,45],"villain":[33,21,20,10,74,38],"void_worm":[47,72,60,62,8,36],"voltrix":[56,51,35,34,83,78],"warden":[51,86,42,31,32,62],"warigari":[76,87,91,83,42,77],"yoin":[33,29,24,27,51,31],"yokai":[74,71,65,79,88,66],"yoon_suk_yeol":[81,76,95,96,64,74],"yoru":[52,41,44,38,57,78],"yuta":[23,20,32,18,16,31],"zeropang":[96,96,97,98,92,94]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":400,"aizo":400,"akani":402,"alea":401,"alphamale":403,"aoni":400,"artillery":401,"assassin":403,"avantgarde":400,"bad_idol":401,"baldwin_iv":400,"bibimmyeon":400,"bruiser":401,"bunnyhop":400,"chaos_rand":400,"charger":401,"cheater":401,"chunram":401,"claude":400,"coco":401,"corrupted_toxic":401,"crashno":400,"death_creator":400,"death_deal":400,"denji":403,"despair":402,"dragunov":401,"eclipse":400,"ember":401,"erceus":400,"excusemesir":400,"frost":401,"full_rage":402,"gojo":401,"gojo_shibuya":400,"grabber":400,"greek_gifter":400,"grenadier":404,"guardian":400,"gundevil":401,"hakari":402,"higuruma":401,"hitman":400,"indominus":403,"inferno":401,"infinity_detector":400,"jogo":402,"lane_devil":402,"leesin":401,"leesin_corrupted":401,"magma":400,"mahoraga":402,"makima":402,"marcus":401,"marionettist":401,"medic":401,"memory_patcher":401,"midorini":401,"mocobomb":402,"mogger":400,"naoya":402,"nebula":401,"nebulloid":400,"nonbreath":401,"nytrom":400,"oblivion":400,"obsidian":402,"okinawa":400,"perfect_face":400,"psyker":400,"ragdoller":401,"rainbowking":401,"ranger":400,"reaper":401,"red_dragon_apocalypse":400,"reguard":402,"reinhard":401,"rewinder":401,"reze":400,"saber":401,"sacrifice":400,"saitama":400,"sans":400,"saptipus":404,"scout":402,"shadow":401,"sheep_eat_human":401,"shield_counter":401,"shironi":402,"shockworld":400,"slasher":401,"soul_master":404,"spiderman":401,"storm":401,"subaru":400,"sukuna":403,"tank":400,"toji":401,"tokyo_madness":400,"toxic":404,"trapper":401,"trickster":402,"vanguard":400,"villain":401,"void_worm":402,"voltrix":402,"warden":402,"warigari":401,"yoin":402,"yokai":400,"yoon_suk_yeol":400,"yoru":401,"yuta":402,"zeropang":403}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (79, "V79 1대1 AI 시뮬 22,858판 실측 (보스사냥 포함 5개 모드)", {"aizen": "D", "coco": "C", "corrupted_toxic": "D", "death_creator": "D", "ember": "D", "gundevil": "D", "medic": "B", "naoya": "B", "okinawa": "D", "rewinder": "D", "shadow": "C", "subaru": "D", "toji": "D", "vanguard": "A", "yoin": "D", "yokai": "S"}),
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


