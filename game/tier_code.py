# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "hakari midorini nebulloid reaper sans shironi zeropang",
    "S": "aoni bad_idol marionettist mogger nebula obsidian psyker saber shockworld toxic trapper trickster yokai yoon_suk_yeol",
    "A": "aizo alphamale bunnyhop chaos_rand charger death_deal frost full_rage greek_gifter guardian lane_devil oblivion perfect_face reinhard slasher tokyo_madness vanguard warden warigari",
    "B": "akani alea artillery avantgarde bibimmyeon bruiser claude denji erceus excusemesir gojo gojo_shibuya hitman hunter indominus kimoi leesin leesin_corrupted magma makima marcus medic memory_patcher naoya ragdoller red_dragon_apocalypse saitama saptipus spiderman storm sukuna tank void_worm voltrix worms",
    "C": "aizen assassin baldwin_iv cheater chunram coco corrupted_toxic crashno death_creator dragunov eclipse ember grabber grenadier gundevil higuruma inferno infinity_detector jogo mahoraga nonbreath nytrom owl rainbowking ranger rewinder reze sacrifice scout sheep_eat_human shield_counter soul_master subaru toji villain yoru",
    "D": "despair mocobomb okinawa reguard shadow yoin yuta",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol death_deal greek_gifter guardian midorini nebulloid obsidian reaper saber sans shockworld tank tokyo_madness trickster worms zeropang",
        "S": "chaos_rand cheater claude frost hakari indominus kimoi lane_devil marionettist mogger ragdoller shironi spiderman toxic warden yoon_suk_yeol",
        "A": "alphamale aoni bibimmyeon charger hitman makima psyker reinhard slasher vanguard void_worm warigari yokai",
        "B": "aizo bunnyhop excusemesir full_rage gojo gojo_shibuya grenadier hunter jogo magma mahoraga marcus memory_patcher mocobomb naoya nebula nonbreath oblivion owl rainbowking sacrifice saptipus storm sukuna toji trapper",
        "C": "alea artillery avantgarde baldwin_iv death_creator denji dragunov ember erceus grabber higuruma inferno leesin leesin_corrupted medic perfect_face red_dragon_apocalypse reguard rewinder saitama soul_master voltrix yuta",
        "D": "aizen akani assassin bruiser chunram coco corrupted_toxic crashno despair eclipse gundevil infinity_detector nytrom okinawa ranger reze scout shadow sheep_eat_human shield_counter subaru villain yoin yoru",
    },
    "gemgrab": {
        "S+": "bad_idol death_deal hakari nebulloid obsidian psyker reaper sans shockworld tokyo_madness toxic trapper trickster yoon_suk_yeol zeropang",
        "S": "bunnyhop chaos_rand frost gojo_shibuya greek_gifter kimoi lane_devil midorini mogger naoya perfect_face shironi spiderman warigari worms yokai",
        "A": "alphamale bibimmyeon excusemesir hitman indominus marcus marionettist nebula oblivion saber void_worm warden",
        "B": "aizo alea aoni artillery charger cheater claude full_rage gojo guardian higuruma hunter leesin_corrupted makima memory_patcher nonbreath owl ragdoller red_dragon_apocalypse reinhard sacrifice saitama saptipus slasher storm tank toji vanguard",
        "C": "aizen akani avantgarde bruiser coco crashno death_creator denji ember erceus grabber grenadier inferno jogo leesin magma mahoraga medic mocobomb rainbowking rewinder reze soul_master sukuna voltrix yuta",
        "D": "assassin baldwin_iv chunram corrupted_toxic despair dragunov eclipse gundevil infinity_detector nytrom okinawa ranger reguard scout shadow sheep_eat_human shield_counter subaru villain yoin yoru",
    },
    "hotzone": {
        "S+": "bad_idol chaos_rand hakari lane_devil midorini mogger nebula nebulloid obsidian psyker reaper saber sans shironi shockworld spiderman tokyo_madness toxic trapper trickster yokai yoon_suk_yeol zeropang",
        "S": "artillery ember frost greek_gifter kimoi leesin_corrupted perfect_face storm worms",
        "A": "alphamale aoni bibimmyeon bruiser bunnyhop death_deal excusemesir guardian marcus naoya saptipus slasher void_worm warden",
        "B": "aizen aizo akani avantgarde charger corrupted_toxic full_rage grabber hunter indominus magma makima marionettist memory_patcher nonbreath oblivion red_dragon_apocalypse reinhard sacrifice saitama toji vanguard warigari",
        "C": "alea baldwin_iv chunram claude coco denji gojo gojo_shibuya grenadier higuruma hitman inferno infinity_detector jogo leesin mahoraga medic owl reze shadow subaru tank",
        "D": "assassin cheater crashno death_creator despair dragunov eclipse erceus gundevil mocobomb nytrom okinawa ragdoller rainbowking ranger reguard rewinder scout sheep_eat_human shield_counter soul_master sukuna villain voltrix yoin yoru yuta",
    },
    "heist": {
        "S+": "aizo akani alea aoni bruiser bunnyhop charger full_rage guardian hakari leesin leesin_corrupted marionettist midorini nebula nebulloid nytrom perfect_face psyker ranger reaper reinhard saber saitama sans scout shironi slasher sukuna toxic trapper vanguard villain voltrix yokai zeropang",
        "S": "assassin avantgarde eclipse gojo gundevil magma medic oblivion shockworld",
        "A": "alphamale chunram denji erceus gojo_shibuya makima mogger reze sheep_eat_human subaru trickster",
        "B": "artillery bad_idol baldwin_iv chaos_rand corrupted_toxic crashno inferno naoya obsidian red_dragon_apocalypse shield_counter warden yoon_suk_yeol yoru",
        "C": "claude coco despair dragunov frost hitman indominus okinawa ragdoller soul_master storm",
        "D": "aizen bibimmyeon cheater death_creator death_deal ember excusemesir grabber greek_gifter grenadier higuruma hunter infinity_detector jogo kimoi lane_devil mahoraga marcus memory_patcher mocobomb nonbreath owl rainbowking reguard rewinder sacrifice saptipus shadow spiderman tank toji tokyo_madness void_worm warigari worms yoin yuta",
    },
    "boss": {
        "S+": "alphamale aoni bad_idol full_rage midorini mogger nebula reaper sans slasher warigari zeropang",
        "S": "bruiser bunnyhop dragunov hakari marionettist nebulloid obsidian shironi shockworld yoon_suk_yeol",
        "A": "aizo alea denji erceus frost gundevil lane_devil nytrom oblivion perfect_face psyker scout sukuna trickster vanguard voltrix warden yokai",
        "B": "assassin avantgarde bibimmyeon chaos_rand chunram claude corrupted_toxic death_deal despair excusemesir gojo grabber greek_gifter guardian hitman infinity_detector magma marcus medic red_dragon_apocalypse reinhard saber saitama shield_counter spiderman storm tokyo_madness trapper yoru",
        "C": "akani artillery charger crashno death_creator eclipse ember gojo_shibuya grenadier hunter indominus inferno kimoi leesin leesin_corrupted makima memory_patcher nonbreath okinawa owl ragdoller rainbowking ranger reguard rewinder reze sacrifice saptipus shadow sheep_eat_human soul_master subaru tank toji toxic villain void_worm yuta",
        "D": "aizen baldwin_iv cheater coco higuruma jogo mahoraga mocobomb naoya worms yoin",
    },
}
_TL_STATS = {"aizen":[22,8,30,55,6,12],"aizo":[62,44,56,46,95,70],"akani":[41,12,27,46,95,24],"alea":[51,30,44,29,86,66],"alphamale":[73,70,68,67,71,89],"aoni":[75,73,51,65,99,87],"artillery":[48,38,53,82,42,27],"assassin":[28,4,9,2,80,46],"avantgarde":[48,30,30,48,84,50],"bad_idol":[84,92,94,93,55,86],"baldwin_iv":[27,30,8,28,48,19],"bibimmyeon":[53,68,70,61,11,55],"bruiser":[57,17,33,62,93,79],"bunnyhop":[72,54,77,62,93,76],"chaos_rand":[71,85,84,95,45,48],"charger":[62,73,49,57,96,35],"cheater":[32,79,54,15,0,10],"chunram":[35,20,10,28,70,46],"claude":[47,74,52,33,30,43],"coco":[25,19,29,35,29,11],"corrupted_toxic":[31,1,11,51,44,46],"crashno":[24,20,26,2,46,27],"death_creator":[22,30,26,14,15,28],"death_deal":[61,95,87,74,0,47],"denji":[47,25,27,39,71,71],"despair":[18,7,8,5,26,44],"dragunov":[32,36,11,6,30,76],"eclipse":[29,12,15,10,78,29],"ember":[31,24,28,77,2,23],"erceus":[40,29,31,16,61,63],"excusemesir":[48,55,61,62,18,43],"frost":[70,78,77,83,37,74],"full_rage":[68,49,50,54,94,91],"gojo":[56,57,60,35,74,54],"gojo_shibuya":[50,47,76,39,65,25],"grabber":[32,32,37,41,7,44],"greek_gifter":[63,90,84,85,1,57],"grenadier":[34,52,36,33,15,33],"guardian":[70,89,56,61,95,47],"gundevil":[37,20,10,7,82,68],"hakari":[85,81,86,87,90,82],"higuruma":[28,35,54,33,0,16],"hitman":[48,64,63,23,35,52],"hunter":[43,57,59,59,3,39],"indominus":[49,74,64,44,30,36],"inferno":[31,27,26,26,47,32],"infinity_detector":[23,11,11,25,18,52],"jogo":[27,54,30,30,3,18],"kimoi":[54,75,75,77,4,38],"lane_devil":[66,75,84,96,2,73],"leesin":[45,24,29,34,97,39],"leesin_corrupted":[59,28,48,84,99,34],"magma":[50,41,26,49,83,53],"mahoraga":[31,56,39,40,1,20],"makima":[49,61,43,48,63,27],"marcus":[48,54,63,65,12,48],"marionettist":[76,76,72,57,91,83],"medic":[42,26,33,31,79,42],"memory_patcher":[42,56,57,53,12,30],"midorini":[91,89,82,88,98,97],"mocobomb":[19,41,27,10,6,12],"mogger":[82,84,80,94,64,87],"naoya":[53,49,85,64,51,14],"nebula":[79,53,68,94,93,86],"nebulloid":[89,92,95,87,92,77],"nonbreath":[35,54,48,45,3,27],"nytrom":[37,7,14,13,92,60],"oblivion":[64,56,62,60,76,66],"obsidian":[78,92,89,92,41,78],"okinawa":[18,12,12,10,29,25],"owl":[35,49,51,34,9,33],"perfect_face":[70,24,84,79,95,68],"psyker":[83,70,88,93,91,73],"ragdoller":[42,76,58,8,37,32],"rainbowking":[24,54,24,1,10,30],"ranger":[23,3,4,2,87,22],"reaper":[90,92,91,90,87,92],"red_dragon_apocalypse":[51,37,52,57,60,51],"reguard":[15,22,5,4,17,28],"reinhard":[63,68,50,56,86,53],"rewinder":[24,39,26,17,3,33],"reze":[32,11,23,29,61,39],"saber":[81,88,72,94,96,58],"sacrifice":[40,55,59,59,1,24],"saitama":[57,38,51,48,94,55],"sans":[96,96,92,94,100,98],"saptipus":[41,53,57,61,7,30],"scout":[40,11,17,11,95,64],"shadow":[18,10,9,27,22,22],"sheep_eat_human":[25,7,3,4,70,39],"shield_counter":[31,21,17,20,52,44],"shironi":[86,79,84,92,98,76],"shockworld":[85,87,85,92,77,82],"slasher":[72,63,55,67,87,86],"soul_master":[25,26,23,16,32,29],"spiderman":[60,84,80,86,3,45],"storm":[50,46,53,75,23,51],"subaru":[28,8,14,34,62,24],"sukuna":[53,50,33,20,94,68],"tank":[43,93,41,39,11,30],"toji":[35,51,50,51,0,22],"tokyo_madness":[66,86,85,92,17,49],"toxic":[78,84,91,96,95,26],"trapper":[76,46,94,98,97,45],"trickster":[85,96,96,98,72,62],"vanguard":[61,61,46,40,98,61],"villain":[33,14,16,6,90,39],"void_worm":[47,67,67,71,4,27],"voltrix":[47,34,22,19,93,68],"warden":[63,84,69,61,41,63],"warigari":[60,69,76,50,17,88],"worms":[53,86,80,84,1,14],"yoin":[5,10,7,1,5,4],"yokai":[82,70,80,92,97,73],"yoon_suk_yeol":[79,75,92,94,55,78],"yoru":[31,22,18,5,56,54],"yuta":[20,22,25,11,15,27],"zeropang":[98,98,98,99,96,97]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":1205,"aizo":1208,"akani":1207,"alea":1206,"alphamale":1208,"aoni":1203,"artillery":1211,"assassin":1200,"avantgarde":1207,"bad_idol":1206,"baldwin_iv":1204,"bibimmyeon":1208,"bruiser":1203,"bunnyhop":1207,"chaos_rand":1208,"charger":1207,"cheater":1207,"chunram":1204,"claude":1204,"coco":1205,"corrupted_toxic":1210,"crashno":1207,"death_creator":1203,"death_deal":1202,"denji":1209,"despair":1208,"dragunov":1208,"eclipse":1211,"ember":1210,"erceus":1203,"excusemesir":1205,"frost":1205,"full_rage":1207,"gojo":1206,"gojo_shibuya":1208,"grabber":1211,"greek_gifter":1206,"grenadier":1208,"guardian":1205,"gundevil":1209,"hakari":1208,"higuruma":1208,"hitman":1206,"hunter":1208,"indominus":1203,"inferno":1206,"infinity_detector":1203,"jogo":1205,"kimoi":1208,"lane_devil":1206,"leesin":1204,"leesin_corrupted":1202,"magma":1205,"mahoraga":1209,"makima":1209,"marcus":1213,"marionettist":1209,"medic":1206,"memory_patcher":1206,"midorini":1203,"mocobomb":1203,"mogger":1210,"naoya":1205,"nebula":1206,"nebulloid":1205,"nonbreath":1205,"nytrom":1212,"oblivion":1205,"obsidian":1206,"okinawa":1206,"owl":1200,"perfect_face":1202,"psyker":1208,"ragdoller":1206,"rainbowking":1207,"ranger":1207,"reaper":1206,"red_dragon_apocalypse":1212,"reguard":1207,"reinhard":1213,"rewinder":1208,"reze":1203,"saber":1206,"sacrifice":1202,"saitama":1204,"sans":1206,"saptipus":1203,"scout":1208,"shadow":1204,"sheep_eat_human":1205,"shield_counter":1207,"shironi":1202,"shockworld":1208,"slasher":1210,"soul_master":1204,"spiderman":1204,"storm":1206,"subaru":1205,"sukuna":1203,"tank":1205,"toji":1204,"tokyo_madness":1210,"toxic":1205,"trapper":1208,"trickster":1202,"vanguard":1206,"villain":1205,"void_worm":1205,"voltrix":1208,"warden":1207,"warigari":1207,"worms":1200,"yoin":1207,"yokai":1204,"yoon_suk_yeol":1211,"yoru":1207,"yuta":1211,"zeropang":1207}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (92, "V92 1대1 AI 시뮬 71,167판 실측 (보스사냥 포함 5개 모드)", {"erceus": "C", "owl": None, "warigari": "B"}),
    (91, "V91 1대1 AI 시뮬 70,262판 실측 (보스사냥 포함 5개 모드)", {"death_creator": "D", "erceus": "B", "gundevil": "D", "higuruma": "D", "hitman": "D", "hunter": "C", "sacrifice": "D", "shockworld": "S+", "spiderman": "A", "warigari": "A"}),
    (89, "V89 1대1 AI 시뮬 70,725판 실측 (보스사냥 포함 5개 모드)", {"aizen": "D", "bad_idol": "S+", "crashno": "D", "hakari": "S", "hunter": None, "kimoi": None, "mocobomb": "C", "psyker": "S+", "ragdoller": "C", "scout": "B", "trickster": "S+", "worms": None}),
    (86, "전 브롤러 상성 다시 측정", {"bad_idol": "S", "bunnyhop": "S", "crashno": "C", "erceus": "C", "infinity_detector": "D", "mocobomb": "D", "ragdoller": "B", "sacrifice": "C", "trickster": "S", "warigari": "B"}),
    (82, "V82 1대1 AI 시뮬 84,082판 실측 (보스사냥 포함 5개 모드)", {"aizen": "C", "akani": "C", "artillery": "A", "bruiser": "A", "bunnyhop": "A", "cheater": "B", "claude": "C", "coco": "D", "erceus": "B", "full_rage": "S", "infinity_detector": "C", "makima": "C", "marionettist": "A", "medic": "C", "midorini": "S", "mocobomb": "C", "nebula": "A", "nonbreath": "B", "oblivion": "B", "okinawa": "C", "psyker": "S", "ragdoller": "C", "reguard": "C", "reinhard": "B", "saitama": "S", "scout": "C", "shironi": "S", "shockworld": "S", "spiderman": "B", "toxic": "A", "vanguard": "B", "warden": "B", "warigari": "S", "yoin": "C", "yokai": "A", "yoru": "B", "yuta": "C"}),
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


