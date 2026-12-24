# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "hakari midorini nebulloid reaper sans shironi zeropang",
    "S": "aoni bad_idol marionettist mogger nebula obsidian psyker saber shockworld toxic trapper trickster yokai yoon_suk_yeol",
    "A": "aizo alphamale bunnyhop chaos_rand charger death_deal frost full_rage greek_gifter guardian lane_devil oblivion perfect_face reinhard slasher tokyo_madness vanguard warden",
    "B": "akani alea artillery avantgarde bibimmyeon bruiser claude denji excusemesir gojo gojo_shibuya hitman hunter indominus kimoi leesin leesin_corrupted magma makima marcus medic memory_patcher naoya ragdoller red_dragon_apocalypse saitama saptipus spiderman storm sukuna tank void_worm voltrix warigari worms",
    "C": "aizen assassin baldwin_iv cheater chunram coco corrupted_toxic crashno death_creator dragunov eclipse ember erceus grabber grenadier gundevil higuruma inferno infinity_detector jogo mahoraga nonbreath nytrom rainbowking ranger rewinder reze sacrifice scout sheep_eat_human shield_counter soul_master subaru toji villain yoru",
    "D": "despair mocobomb okinawa reguard shadow yoin yuta",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol chaos_rand death_deal greek_gifter guardian midorini nebulloid obsidian reaper saber sans shockworld tank tokyo_madness trickster zeropang",
        "S": "cheater claude frost hakari kimoi lane_devil marionettist mogger ragdoller shironi spiderman toxic warden worms yoon_suk_yeol",
        "A": "alphamale aoni bibimmyeon charger hitman indominus makima psyker reinhard slasher vanguard void_worm warigari yokai",
        "B": "aizo bunnyhop excusemesir full_rage gojo gojo_shibuya grenadier hunter jogo magma mahoraga marcus memory_patcher mocobomb naoya nebula nonbreath oblivion rainbowking sacrifice saptipus storm sukuna toji trapper",
        "C": "alea artillery avantgarde baldwin_iv death_creator denji dragunov ember erceus grabber higuruma inferno leesin leesin_corrupted medic perfect_face red_dragon_apocalypse reguard rewinder saitama soul_master voltrix yoru yuta",
        "D": "aizen akani assassin bruiser chunram coco corrupted_toxic crashno despair eclipse gundevil infinity_detector nytrom okinawa ranger reze scout shadow sheep_eat_human shield_counter subaru villain yoin",
    },
    "gemgrab": {
        "S+": "bad_idol death_deal hakari nebulloid obsidian psyker reaper sans shockworld tokyo_madness toxic trapper trickster yoon_suk_yeol zeropang",
        "S": "bunnyhop chaos_rand frost gojo_shibuya greek_gifter kimoi lane_devil midorini mogger naoya perfect_face shironi spiderman warigari yokai",
        "A": "alphamale bibimmyeon excusemesir hitman indominus marcus marionettist nebula oblivion saber void_worm warden worms",
        "B": "aizo alea aoni artillery charger cheater claude full_rage gojo guardian higuruma hunter leesin_corrupted makima memory_patcher nonbreath ragdoller red_dragon_apocalypse reinhard sacrifice saitama saptipus slasher storm tank toji vanguard",
        "C": "aizen akani avantgarde bruiser coco crashno death_creator denji ember erceus grabber grenadier inferno jogo leesin magma mahoraga medic mocobomb rainbowking rewinder reze soul_master sukuna yuta",
        "D": "assassin baldwin_iv chunram corrupted_toxic despair dragunov eclipse gundevil infinity_detector nytrom okinawa ranger reguard scout shadow sheep_eat_human shield_counter subaru villain voltrix yoin yoru",
    },
    "hotzone": {
        "S+": "bad_idol chaos_rand hakari lane_devil midorini mogger nebula nebulloid obsidian psyker reaper saber sans shironi shockworld spiderman tokyo_madness toxic trapper trickster yokai yoon_suk_yeol zeropang",
        "S": "artillery ember frost greek_gifter kimoi leesin_corrupted perfect_face storm worms",
        "A": "alphamale aoni bibimmyeon bruiser bunnyhop death_deal excusemesir guardian marcus naoya saptipus slasher void_worm warden",
        "B": "aizen aizo akani avantgarde charger corrupted_toxic full_rage grabber hunter indominus magma makima marionettist memory_patcher nonbreath oblivion red_dragon_apocalypse reinhard sacrifice saitama toji warigari",
        "C": "alea baldwin_iv chunram claude coco denji gojo gojo_shibuya grenadier higuruma hitman inferno infinity_detector jogo leesin mahoraga medic reze shadow subaru tank vanguard",
        "D": "assassin cheater crashno death_creator despair dragunov eclipse erceus gundevil mocobomb nytrom okinawa ragdoller rainbowking ranger reguard rewinder scout sheep_eat_human shield_counter soul_master sukuna villain voltrix yoin yoru yuta",
    },
    "heist": {
        "S+": "aizo akani alea aoni bruiser bunnyhop charger full_rage guardian hakari leesin leesin_corrupted marionettist midorini nebula nebulloid nytrom perfect_face psyker ranger reaper reinhard saber saitama sans scout shironi slasher sukuna toxic trapper vanguard villain voltrix yokai zeropang",
        "S": "avantgarde eclipse gundevil magma medic oblivion shockworld",
        "A": "alphamale assassin chunram denji erceus gojo gojo_shibuya makima mogger reze sheep_eat_human subaru trickster",
        "B": "artillery bad_idol baldwin_iv chaos_rand corrupted_toxic crashno inferno naoya obsidian red_dragon_apocalypse shield_counter yoon_suk_yeol yoru",
        "C": "claude coco despair dragunov frost hitman indominus okinawa ragdoller soul_master storm warden",
        "D": "aizen bibimmyeon cheater death_creator death_deal ember excusemesir grabber greek_gifter grenadier higuruma hunter infinity_detector jogo kimoi lane_devil mahoraga marcus memory_patcher mocobomb nonbreath rainbowking reguard rewinder sacrifice saptipus shadow spiderman tank toji tokyo_madness void_worm warigari worms yoin yuta",
    },
    "boss": {
        "S+": "alphamale aoni bad_idol full_rage midorini mogger nebula reaper sans slasher warigari zeropang",
        "S": "bruiser bunnyhop dragunov hakari marionettist nebulloid obsidian shironi shockworld yoon_suk_yeol",
        "A": "aizo alea denji erceus frost gundevil lane_devil nytrom oblivion perfect_face psyker scout sukuna trickster vanguard voltrix warden yokai",
        "B": "assassin avantgarde bibimmyeon chaos_rand chunram claude corrupted_toxic death_deal despair excusemesir gojo grabber greek_gifter guardian hitman infinity_detector magma marcus medic red_dragon_apocalypse reinhard saber saitama shield_counter spiderman storm tokyo_madness trapper yoru",
        "C": "akani artillery charger crashno death_creator eclipse ember gojo_shibuya grenadier hunter indominus inferno kimoi leesin leesin_corrupted makima memory_patcher nonbreath okinawa ragdoller rainbowking ranger reguard rewinder reze sacrifice saptipus sheep_eat_human soul_master subaru tank toji toxic villain void_worm yuta",
        "D": "aizen baldwin_iv cheater coco higuruma jogo mahoraga mocobomb naoya shadow worms yoin",
    },
}
_TL_STATS = {"aizen":[22,8,30,55,6,12],"aizo":[62,45,56,45,95,70],"akani":[41,12,27,46,94,24],"alea":[51,30,44,29,86,65],"alphamale":[73,69,67,67,71,88],"aoni":[75,73,51,65,99,87],"artillery":[48,38,53,82,41,27],"assassin":[28,3,9,6,73,49],"avantgarde":[48,30,31,47,83,50],"bad_idol":[84,92,94,93,54,86],"baldwin_iv":[26,30,8,28,48,18],"bibimmyeon":[53,68,70,61,11,54],"bruiser":[57,17,34,62,93,80],"bunnyhop":[72,54,77,62,92,75],"chaos_rand":[71,85,84,95,43,48],"charger":[62,73,49,57,96,35],"cheater":[32,79,54,15,0,10],"chunram":[35,20,10,28,71,47],"claude":[46,74,52,33,29,42],"coco":[25,19,29,36,29,12],"corrupted_toxic":[30,1,12,50,44,46],"crashno":[24,20,25,3,45,27],"death_creator":[22,30,26,13,15,28],"death_deal":[61,95,87,73,0,47],"denji":[47,26,27,39,70,71],"despair":[18,8,8,5,26,44],"dragunov":[32,36,11,6,30,76],"eclipse":[29,13,15,10,77,29],"ember":[31,24,28,76,2,22],"erceus":[40,29,31,16,60,63],"excusemesir":[48,55,61,62,18,43],"frost":[69,78,77,83,36,74],"full_rage":[68,50,50,54,94,91],"gojo":[56,57,59,35,72,54],"gojo_shibuya":[50,47,76,39,64,25],"grabber":[31,32,36,40,7,43],"greek_gifter":[63,90,84,85,1,57],"grenadier":[33,52,36,32,14,33],"guardian":[69,89,56,61,94,47],"gundevil":[37,21,10,7,81,68],"hakari":[85,81,86,87,90,81],"higuruma":[28,35,55,33,0,16],"hitman":[48,64,63,23,35,53],"hunter":[43,58,59,58,3,39],"indominus":[49,74,64,44,30,36],"inferno":[31,27,26,26,46,31],"infinity_detector":[23,11,11,24,18,53],"jogo":[27,54,30,30,3,18],"kimoi":[54,75,75,77,4,38],"lane_devil":[66,75,84,96,2,72],"leesin":[45,24,29,34,97,38],"leesin_corrupted":[59,28,48,84,99,34],"magma":[50,41,26,49,83,53],"mahoraga":[31,56,39,39,1,20],"makima":[48,61,43,47,62,27],"marcus":[48,54,63,63,11,48],"marionettist":[76,77,72,57,91,82],"medic":[42,27,33,30,78,42],"memory_patcher":[41,56,56,53,12,30],"midorini":[91,89,82,88,98,97],"mocobomb":[19,41,28,10,6,12],"mogger":[82,84,80,94,63,87],"naoya":[52,49,85,64,50,14],"nebula":[79,53,69,94,93,85],"nebulloid":[89,92,95,86,92,77],"nonbreath":[35,54,49,45,3,27],"nytrom":[37,7,14,13,92,60],"oblivion":[63,55,62,59,75,65],"obsidian":[78,92,88,92,40,78],"okinawa":[18,12,12,10,29,26],"perfect_face":[70,24,83,79,95,68],"psyker":[83,71,88,93,91,73],"ragdoller":[42,76,58,8,36,31],"rainbowking":[24,54,25,1,10,29],"ranger":[24,3,4,2,87,22],"reaper":[90,92,91,90,87,92],"red_dragon_apocalypse":[51,37,52,56,59,50],"reguard":[15,23,5,4,17,28],"reinhard":[62,68,50,55,86,54],"rewinder":[24,40,26,17,3,33],"reze":[33,11,23,29,61,39],"saber":[81,88,72,93,96,58],"sacrifice":[40,55,59,58,1,25],"saitama":[57,38,51,48,94,55],"sans":[96,96,92,94,100,98],"saptipus":[41,54,57,60,7,29],"scout":[39,11,17,11,94,63],"shadow":[18,10,9,27,22,22],"sheep_eat_human":[24,7,3,4,69,39],"shield_counter":[31,22,18,20,52,44],"shironi":[86,79,84,92,98,75],"shockworld":[85,87,85,92,77,82],"slasher":[71,62,54,67,86,86],"soul_master":[25,26,23,15,31,29],"spiderman":[59,84,80,86,3,45],"storm":[50,46,53,74,23,51],"subaru":[28,8,14,34,62,23],"sukuna":[53,50,33,20,94,68],"tank":[43,93,41,39,11,30],"toji":[35,50,50,50,0,22],"tokyo_madness":[66,86,85,92,16,48],"toxic":[79,84,92,96,95,26],"trapper":[76,47,94,98,97,45],"trickster":[84,96,96,97,71,62],"vanguard":[61,61,46,40,98,61],"villain":[33,14,16,6,89,38],"void_worm":[47,67,67,70,4,27],"voltrix":[47,34,22,19,93,68],"warden":[63,84,68,60,40,63],"warigari":[60,69,76,50,16,88],"worms":[49,76,70,82,2,15],"yoin":[5,10,7,1,5,4],"yokai":[82,70,80,92,97,73],"yoon_suk_yeol":[78,75,92,93,54,77],"yoru":[31,22,18,5,54,53],"yuta":[20,23,25,12,15,27],"zeropang":[98,98,98,99,95,97]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":1201,"aizo":1200,"akani":1202,"alea":1202,"alphamale":1200,"aoni":1201,"artillery":1201,"assassin":1203,"avantgarde":1202,"bad_idol":1205,"baldwin_iv":1202,"bibimmyeon":1202,"bruiser":1201,"bunnyhop":1203,"chaos_rand":1200,"charger":1202,"cheater":1201,"chunram":1200,"claude":1200,"coco":1200,"corrupted_toxic":1202,"crashno":1201,"death_creator":1200,"death_deal":1200,"denji":1200,"despair":1201,"dragunov":1201,"eclipse":1202,"ember":1203,"erceus":1201,"excusemesir":1201,"frost":1200,"full_rage":1200,"gojo":1200,"gojo_shibuya":1200,"grabber":1201,"greek_gifter":1202,"grenadier":1200,"guardian":1200,"gundevil":1200,"hakari":1200,"higuruma":1205,"hitman":1201,"hunter":1201,"indominus":1201,"inferno":1202,"infinity_detector":1200,"jogo":1202,"kimoi":1203,"lane_devil":1201,"leesin":1202,"leesin_corrupted":1200,"magma":1201,"mahoraga":1201,"makima":1200,"marcus":1202,"marionettist":1203,"medic":1202,"memory_patcher":1200,"midorini":1200,"mocobomb":1201,"mogger":1200,"naoya":1200,"nebula":1201,"nebulloid":1201,"nonbreath":1201,"nytrom":1202,"oblivion":1201,"obsidian":1201,"okinawa":1201,"perfect_face":1201,"psyker":1203,"ragdoller":1200,"rainbowking":1201,"ranger":1200,"reaper":1200,"red_dragon_apocalypse":1203,"reguard":1203,"reinhard":1201,"rewinder":1202,"reze":1200,"saber":1200,"sacrifice":1200,"saitama":1201,"sans":1201,"saptipus":1200,"scout":1201,"shadow":1201,"sheep_eat_human":1200,"shield_counter":1202,"shironi":1202,"shockworld":1201,"slasher":1203,"soul_master":1200,"spiderman":1200,"storm":1200,"subaru":1202,"sukuna":1201,"tank":1200,"toji":1200,"tokyo_madness":1202,"toxic":1202,"trapper":1201,"trickster":1200,"vanguard":1200,"villain":1200,"void_worm":1201,"voltrix":1202,"warden":1200,"warigari":1201,"worms":1200,"yoin":1201,"yokai":1201,"yoon_suk_yeol":1202,"yoru":1201,"yuta":1202,"zeropang":1200}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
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


