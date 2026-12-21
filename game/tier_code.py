# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "nebulloid reaper sans zeropang",
    "S": "aoni bad_idol full_rage hakari midorini mogger obsidian psyker saber saitama shironi shockworld trapper trickster warigari yoon_suk_yeol",
    "A": "aizo alphamale artillery bruiser bunnyhop chaos_rand charger death_deal frost greek_gifter guardian lane_devil marionettist nebula perfect_face slasher tokyo_madness toxic yokai",
    "B": "alea avantgarde bibimmyeon cheater denji erceus excusemesir gojo gojo_shibuya indominus leesin leesin_corrupted magma marcus memory_patcher naoya nonbreath oblivion red_dragon_apocalypse reinhard saptipus spiderman storm sukuna tank vanguard void_worm voltrix warden yoru",
    "C": "aizen akani assassin baldwin_iv chunram claude corrupted_toxic crashno dragunov eclipse ember grabber grenadier inferno infinity_detector jogo mahoraga makima medic mocobomb nytrom okinawa ragdoller rainbowking ranger reguard rewinder reze sacrifice scout sheep_eat_human shield_counter soul_master subaru toji villain yoin yuta",
    "D": "coco death_creator despair gundevil higuruma hitman shadow",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol cheater death_deal greek_gifter guardian nebulloid obsidian psyker reaper saber shockworld tokyo_madness trickster warden warigari zeropang",
        "S": "artillery bibimmyeon chaos_rand charger frost hakari midorini mogger reinhard saitama sans shironi spiderman tank toxic yoon_suk_yeol",
        "A": "aoni full_rage gojo_shibuya indominus jogo lane_devil memory_patcher ragdoller slasher storm sukuna void_worm yokai",
        "B": "aizo alea alphamale bunnyhop claude denji ember excusemesir gojo grabber grenadier leesin_corrupted magma mahoraga makima marcus marionettist mocobomb nonbreath rainbowking red_dragon_apocalypse reguard sacrifice saptipus soul_master toji trapper vanguard voltrix",
        "C": "avantgarde baldwin_iv bruiser erceus inferno medic naoya nebula oblivion villain yoin yoru",
        "D": "aizen akani assassin chunram coco corrupted_toxic crashno death_creator despair dragunov eclipse gundevil higuruma hitman infinity_detector leesin nytrom okinawa perfect_face ranger rewinder reze scout shadow sheep_eat_human shield_counter subaru yuta",
    },
    "gemgrab": {
        "S+": "artillery bad_idol death_deal greek_gifter lane_devil nebulloid psyker shockworld trapper trickster warigari yoon_suk_yeol zeropang",
        "S": "chaos_rand frost gojo_shibuya hakari marionettist mogger obsidian perfect_face reaper saitama sans shironi spiderman tokyo_madness toxic",
        "A": "aizo alea bibimmyeon bunnyhop charger cheater erceus excusemesir leesin_corrupted memory_patcher midorini nonbreath saber saptipus storm",
        "B": "alphamale aoni avantgarde bruiser denji full_rage gojo grabber guardian indominus jogo marcus naoya nebula ragdoller rainbowking red_dragon_apocalypse reinhard slasher void_worm warden yokai yoru",
        "C": "aizen akani claude death_creator dragunov ember grenadier infinity_detector leesin magma mahoraga makima mocobomb oblivion okinawa reguard rewinder sacrifice shield_counter soul_master sukuna toji vanguard voltrix yoin yuta",
        "D": "assassin baldwin_iv chunram coco corrupted_toxic crashno despair eclipse gundevil higuruma hitman inferno medic nytrom ranger reze scout shadow sheep_eat_human subaru tank villain",
    },
    "hotzone": {
        "S+": "bad_idol chaos_rand frost greek_gifter lane_devil mogger obsidian psyker reaper saber shironi shockworld trapper trickster yoon_suk_yeol zeropang",
        "S": "artillery death_deal memory_patcher nebulloid perfect_face saitama sans spiderman tokyo_madness yokai",
        "A": "aizo alphamale aoni bibimmyeon bruiser bunnyhop denji ember excusemesir guardian hakari marionettist midorini nebula saptipus storm toxic warigari",
        "B": "aizen charger corrupted_toxic erceus full_rage gojo gojo_shibuya leesin_corrupted marcus naoya nonbreath oblivion red_dragon_apocalypse reinhard rewinder slasher void_worm",
        "C": "akani alea avantgarde cheater coco dragunov grabber grenadier gundevil inferno infinity_detector jogo leesin magma mahoraga medic mocobomb okinawa shadow soul_master sukuna tank toji vanguard voltrix warden yoin yoru",
        "D": "assassin baldwin_iv chunram claude crashno death_creator despair eclipse higuruma hitman indominus makima nytrom ragdoller rainbowking ranger reguard reze sacrifice scout sheep_eat_human shield_counter subaru villain yuta",
    },
    "heist": {
        "S+": "aoni bruiser charger full_rage leesin leesin_corrupted midorini nebula nebulloid nytrom reaper saber saitama sans scout shironi slasher sukuna toxic trapper vanguard yokai zeropang",
        "S": "aizo akani alea bunnyhop guardian hakari magma marionettist medic perfect_face psyker ranger villain voltrix",
        "A": "alphamale assassin avantgarde chunram eclipse gojo mogger oblivion reinhard reze shockworld trickster",
        "B": "artillery bad_idol baldwin_iv chaos_rand crashno denji erceus gojo_shibuya inferno naoya obsidian ragdoller red_dragon_apocalypse sheep_eat_human soul_master subaru warigari yoin yoon_suk_yeol yoru",
        "C": "corrupted_toxic despair dragunov excusemesir frost gundevil hitman makima marcus okinawa shield_counter tank warden",
        "D": "aizen bibimmyeon cheater claude coco death_creator death_deal ember grabber greek_gifter grenadier higuruma indominus infinity_detector jogo lane_devil mahoraga memory_patcher mocobomb nonbreath rainbowking reguard rewinder sacrifice saptipus shadow spiderman storm toji tokyo_madness void_worm yuta",
    },
    "boss": {
        "S+": "alphamale full_rage midorini reaper sans zeropang",
        "S": "aoni bad_idol bruiser frost hakari lane_devil marionettist mogger nebula nebulloid obsidian psyker saitama shockworld slasher voltrix warigari",
        "A": "aizo alea bunnyhop denji dragunov erceus greek_gifter infinity_detector nytrom oblivion perfect_face scout shironi sukuna warden yokai yoon_suk_yeol yoru",
        "B": "assassin avantgarde bibimmyeon chaos_rand chunram corrupted_toxic death_deal despair gojo magma marcus medic red_dragon_apocalypse reinhard rewinder saber sheep_eat_human shield_counter spiderman storm trapper trickster vanguard",
        "C": "artillery baldwin_iv charger cheater claude crashno death_creator ember excusemesir gojo_shibuya grabber grenadier guardian gundevil higuruma hitman indominus inferno leesin leesin_corrupted makima memory_patcher nonbreath okinawa ragdoller rainbowking ranger reguard reze saptipus shadow soul_master tank tokyo_madness toxic villain void_worm yoin yuta",
        "D": "aizen akani coco eclipse jogo mahoraga mocobomb naoya sacrifice subaru toji",
    },
}
_TL_STATS = {"aizen":[26,19,24,57,14,17],"aizo":[66,53,69,62,82,66],"akani":[39,22,32,39,83,18],"alea":[59,43,63,38,77,74],"alphamale":[69,57,60,65,70,91],"aoni":[75,73,52,72,98,79],"artillery":[62,76,87,75,44,28],"assassin":[27,4,10,8,69,42],"avantgarde":[47,24,52,39,73,47],"bad_idol":[84,93,95,91,57,82],"baldwin_iv":[25,27,6,13,55,24],"bibimmyeon":[54,76,62,74,12,46],"bruiser":[65,32,50,71,92,78],"bunnyhop":[68,56,64,62,84,72],"chaos_rand":[69,83,81,86,55,41],"charger":[64,83,64,42,93,38],"cheater":[43,88,69,30,1,27],"chunram":[32,13,12,18,72,44],"claude":[29,43,39,13,14,35],"coco":[19,20,14,37,13,12],"corrupted_toxic":[30,2,18,52,32,48],"crashno":[24,14,19,4,52,31],"death_creator":[21,21,22,16,12,32],"death_deal":[62,95,88,82,4,42],"denji":[55,43,46,65,58,60],"despair":[19,6,6,10,31,43],"dragunov":[37,19,25,31,39,72],"eclipse":[25,8,14,16,67,21],"ember":[37,58,25,67,11,26],"erceus":[54,33,65,49,55,68],"excusemesir":[47,53,63,61,23,36],"frost":[72,80,81,87,32,81],"full_rage":[75,69,57,57,96,96],"gojo":[52,58,52,41,71,40],"gojo_shibuya":[54,61,75,59,49,25],"grabber":[31,45,40,31,6,33],"greek_gifter":[68,94,93,91,1,61],"grenadier":[34,45,38,34,18,33],"guardian":[67,93,57,62,83,38],"gundevil":[20,1,9,31,26,35],"hakari":[79,82,84,69,83,76],"higuruma":[12,14,13,6,4,23],"hitman":[16,5,9,8,25,31],"indominus":[40,64,58,21,20,39],"inferno":[31,29,21,22,47,34],"infinity_detector":[31,15,31,36,11,60],"jogo":[32,61,43,29,6,19],"lane_devil":[67,72,89,92,7,74],"leesin":[43,19,36,26,92,40],"leesin_corrupted":[59,48,62,54,97,34],"magma":[46,50,22,36,77,44],"mahoraga":[30,55,37,36,2,22],"makima":[37,59,34,21,40,29],"marcus":[45,51,49,58,23,44],"marionettist":[71,55,77,64,80,78],"medic":[39,33,16,29,77,41],"memory_patcher":[50,61,63,75,15,34],"midorini":[83,84,74,73,94,91],"mocobomb":[29,51,38,31,6,18],"mogger":[78,78,77,89,70,76],"naoya":[42,39,55,58,44,15],"nebula":[67,40,59,63,87,84],"nebulloid":[86,94,91,79,89,76],"nonbreath":[41,57,61,58,3,24],"nytrom":[38,6,14,15,89,65],"oblivion":[50,28,38,49,66,69],"obsidian":[78,88,84,91,50,77],"okinawa":[27,10,31,31,36,25],"perfect_face":[63,19,78,77,80,63],"psyker":[84,85,88,87,80,81],"ragdoller":[39,61,41,11,51,29],"rainbowking":[29,54,42,6,11,30],"ranger":[26,10,6,3,75,37],"reaper":[89,91,82,90,87,92],"red_dragon_apocalypse":[50,45,42,55,60,48],"reguard":[29,53,22,16,21,35],"reinhard":[60,78,55,53,68,45],"rewinder":[30,14,36,56,4,40],"reze":[25,8,10,14,64,29],"saber":[77,86,61,92,93,53],"sacrifice":[24,52,33,16,2,17],"saitama":[82,78,76,81,93,79],"sans":[87,80,81,84,98,93],"saptipus":[46,52,71,69,12,27],"scout":[38,9,13,11,90,67],"shadow":[20,7,11,37,18,24],"sheep_eat_human":[23,10,11,10,41,43],"shield_counter":[27,10,28,15,39,45],"shironi":[83,80,78,92,98,65],"shockworld":[83,87,87,96,69,78],"slasher":[71,73,53,56,87,84],"soul_master":[38,48,28,28,56,32],"spiderman":[58,74,78,84,9,44],"storm":[52,70,64,62,17,45],"subaru":[23,13,18,19,45,21],"sukuna":[57,74,39,22,90,62],"tank":[41,84,20,39,28,35],"toji":[26,44,32,36,0,18],"tokyo_madness":[62,89,80,84,20,36],"toxic":[74,82,82,73,96,35],"trapper":[76,44,96,96,95,46],"trickster":[82,94,95,97,65,58],"vanguard":[55,51,31,38,97,59],"villain":[34,22,22,9,79,38],"void_worm":[47,73,59,60,8,36],"voltrix":[56,55,33,30,84,79],"warden":[52,85,44,32,34,65],"warigari":[75,87,90,74,42,82],"yoin":[30,30,24,24,44,30],"yokai":[72,67,59,78,87,67],"yoon_suk_yeol":[80,78,96,97,56,73],"yoru":[48,39,42,36,51,71],"yuta":[23,17,34,19,15,31],"zeropang":[96,97,96,99,92,94]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":401,"aizo":400,"akani":402,"alea":402,"alphamale":402,"aoni":400,"artillery":402,"assassin":404,"avantgarde":402,"bad_idol":400,"baldwin_iv":401,"bibimmyeon":401,"bruiser":402,"bunnyhop":402,"chaos_rand":403,"charger":400,"cheater":401,"chunram":401,"claude":401,"coco":400,"corrupted_toxic":402,"crashno":402,"death_creator":400,"death_deal":402,"denji":400,"despair":402,"dragunov":401,"eclipse":400,"ember":401,"erceus":400,"excusemesir":400,"frost":400,"full_rage":402,"gojo":403,"gojo_shibuya":402,"grabber":402,"greek_gifter":402,"grenadier":402,"guardian":401,"gundevil":401,"hakari":400,"higuruma":402,"hitman":400,"indominus":400,"inferno":402,"infinity_detector":400,"jogo":401,"lane_devil":400,"leesin":403,"leesin_corrupted":401,"magma":400,"mahoraga":402,"makima":399,"marcus":404,"marionettist":400,"medic":400,"memory_patcher":403,"midorini":403,"mocobomb":402,"mogger":400,"naoya":402,"nebula":404,"nebulloid":402,"nonbreath":401,"nytrom":400,"oblivion":400,"obsidian":400,"okinawa":401,"perfect_face":401,"psyker":400,"ragdoller":403,"rainbowking":401,"ranger":401,"reaper":401,"red_dragon_apocalypse":400,"reguard":400,"reinhard":400,"rewinder":402,"reze":403,"saber":400,"sacrifice":402,"saitama":403,"sans":400,"saptipus":402,"scout":401,"shadow":402,"sheep_eat_human":400,"shield_counter":401,"shironi":403,"shockworld":402,"slasher":400,"soul_master":402,"spiderman":400,"storm":401,"subaru":401,"sukuna":400,"tank":402,"toji":400,"tokyo_madness":402,"toxic":401,"trapper":402,"trickster":400,"vanguard":400,"villain":405,"void_worm":400,"voltrix":400,"warden":401,"warigari":401,"yoin":401,"yokai":400,"yoon_suk_yeol":400,"yoru":400,"yuta":400,"zeropang":401}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (81, "V81 1대1 AI 시뮬 22,866판 실측 (보스사냥 포함 5개 모드)", {"alea": "A", "aoni": "A", "bad_idol": "S+", "death_creator": "C", "dragunov": "B", "gundevil": "C", "indominus": "C", "naoya": "C", "reinhard": "A", "saitama": "S+", "trapper": "A"}),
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


