# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "midorini nebulloid psyker reaper sans shironi shockworld zeropang",
    "S": "aoni bad_idol bunnyhop hakari marionettist mogger nebula obsidian saber toxic trapper trickster yokai yoon_suk_yeol",
    "A": "aizo alphamale chaos_rand charger death_deal frost full_rage greek_gifter guardian lane_devil oblivion perfect_face reinhard slasher spiderman tokyo_madness vanguard warden",
    "B": "akani alea artillery avantgarde bibimmyeon bruiser claude denji excusemesir gojo gojo_shibuya indominus leesin leesin_corrupted magma makima marcus medic memory_patcher naoya ragdoller red_dragon_apocalypse saitama saptipus scout storm sukuna tank void_worm voltrix warigari",
    "C": "assassin baldwin_iv cheater chunram coco corrupted_toxic crashno dragunov eclipse ember erceus grabber grenadier inferno jogo mahoraga nonbreath nytrom rainbowking ranger rewinder reze sacrifice sheep_eat_human shield_counter soul_master subaru toji villain yoru",
    "D": "aizen death_creator despair gundevil higuruma hitman infinity_detector mocobomb okinawa reguard shadow yoin yuta",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol death_deal greek_gifter guardian midorini nebulloid obsidian reaper saber sans shockworld spiderman tank tokyo_madness toxic trickster warden zeropang",
        "S": "chaos_rand charger cheater claude frost hakari lane_devil marionettist mogger ragdoller shironi yokai yoon_suk_yeol",
        "A": "alphamale aoni bibimmyeon bunnyhop gojo grenadier indominus jogo mahoraga makima psyker reinhard sacrifice slasher vanguard void_worm warigari",
        "B": "aizo ember excusemesir full_rage gojo_shibuya marcus memory_patcher naoya nebula nonbreath oblivion rainbowking red_dragon_apocalypse saitama saptipus storm sukuna toji trapper",
        "C": "alea artillery avantgarde baldwin_iv denji dragunov erceus grabber higuruma inferno leesin leesin_corrupted magma medic mocobomb perfect_face reguard rewinder soul_master voltrix yoru yuta",
        "D": "aizen akani assassin bruiser chunram coco corrupted_toxic crashno death_creator despair eclipse gundevil hitman infinity_detector nytrom okinawa ranger reze scout shadow sheep_eat_human shield_counter subaru villain yoin",
    },
    "gemgrab": {
        "S+": "bad_idol chaos_rand death_deal greek_gifter hakari lane_devil nebulloid obsidian perfect_face psyker reaper sans shockworld tokyo_madness toxic trapper trickster yoon_suk_yeol zeropang",
        "S": "frost gojo_shibuya marionettist midorini mogger naoya shironi spiderman warigari yokai",
        "A": "alphamale aoni bibimmyeon bunnyhop cheater excusemesir indominus marcus nebula saber saptipus void_worm warden",
        "B": "aizo alea artillery avantgarde bruiser charger claude full_rage gojo grabber grenadier guardian leesin_corrupted makima memory_patcher nonbreath oblivion ragdoller red_dragon_apocalypse reinhard saitama slasher storm tank toji vanguard",
        "C": "akani coco crashno denji ember erceus inferno jogo leesin magma mahoraga medic mocobomb rainbowking rewinder reze sacrifice scout soul_master sukuna voltrix yuta",
        "D": "aizen assassin baldwin_iv chunram corrupted_toxic death_creator despair dragunov eclipse gundevil higuruma hitman infinity_detector nytrom okinawa ranger reguard shadow sheep_eat_human shield_counter subaru villain yoin yoru",
    },
    "hotzone": {
        "S+": "bad_idol chaos_rand frost greek_gifter lane_devil midorini mogger nebula obsidian psyker reaper saber sans shironi shockworld tokyo_madness toxic trapper trickster yokai yoon_suk_yeol zeropang",
        "S": "death_deal ember hakari leesin_corrupted nebulloid perfect_face spiderman void_worm",
        "A": "alphamale aoni artillery bruiser bunnyhop charger excusemesir guardian marcus naoya saptipus storm warden",
        "B": "aizo akani avantgarde bibimmyeon corrupted_toxic denji full_rage gojo_shibuya grabber indominus magma mahoraga makima marionettist memory_patcher nonbreath oblivion red_dragon_apocalypse reinhard rewinder saitama slasher toji vanguard warigari",
        "C": "aizen alea baldwin_iv chunram claude coco gojo grenadier inferno jogo leesin medic reze sacrifice shadow shield_counter subaru sukuna tank",
        "D": "assassin cheater crashno death_creator despair dragunov eclipse erceus gundevil higuruma hitman infinity_detector mocobomb nytrom okinawa ragdoller rainbowking ranger reguard scout sheep_eat_human soul_master villain voltrix yoin yoru yuta",
    },
    "heist": {
        "S+": "aizo akani alea aoni bruiser bunnyhop charger eclipse full_rage guardian leesin leesin_corrupted marionettist midorini nebula nebulloid nytrom perfect_face psyker ranger reaper reinhard saber saitama sans scout shironi slasher sukuna toxic trapper vanguard villain voltrix yokai zeropang",
        "S": "avantgarde hakari magma medic shockworld",
        "A": "alphamale assassin chunram denji gojo gojo_shibuya mogger naoya oblivion reze sheep_eat_human subaru trickster",
        "B": "artillery bad_idol chaos_rand crashno erceus inferno makima obsidian red_dragon_apocalypse shield_counter yoon_suk_yeol yoru",
        "C": "baldwin_iv claude corrupted_toxic despair dragunov frost okinawa ragdoller soul_master warden",
        "D": "aizen bibimmyeon cheater coco death_creator death_deal ember excusemesir grabber greek_gifter grenadier gundevil higuruma hitman indominus infinity_detector jogo lane_devil mahoraga marcus memory_patcher mocobomb nonbreath rainbowking reguard rewinder sacrifice saptipus shadow spiderman storm tank toji tokyo_madness void_worm warigari yoin yuta",
    },
    "boss": {
        "S+": "alphamale aoni bad_idol full_rage midorini mogger nebula reaper sans shockworld slasher warigari zeropang",
        "S": "bruiser bunnyhop hakari lane_devil marionettist nebulloid obsidian psyker shironi",
        "A": "aizo alea denji dragunov erceus frost oblivion perfect_face scout sukuna trickster vanguard voltrix warden yokai yoon_suk_yeol",
        "B": "assassin avantgarde bibimmyeon chunram claude death_deal despair excusemesir gojo grabber greek_gifter infinity_detector magma marcus nytrom red_dragon_apocalypse reinhard saber saitama sheep_eat_human shield_counter spiderman storm trapper yoru",
        "C": "akani artillery baldwin_iv chaos_rand charger corrupted_toxic crashno eclipse gojo_shibuya grenadier guardian gundevil higuruma hitman indominus inferno leesin leesin_corrupted makima medic memory_patcher nonbreath okinawa ragdoller rainbowking reguard rewinder reze saptipus shadow soul_master subaru tank tokyo_madness villain void_worm yuta",
        "D": "aizen cheater coco death_creator ember jogo mahoraga mocobomb naoya ranger sacrifice toji toxic yoin",
    },
}
_TL_STATS = {"aizen":[16,18,17,22,4,16],"aizo":[64,48,59,45,95,72],"akani":[43,15,31,49,92,26],"alea":[54,37,41,34,87,70],"alphamale":[73,71,72,62,72,90],"aoni":[77,72,62,64,99,88],"artillery":[48,39,53,72,44,32],"assassin":[28,5,17,5,72,41],"avantgarde":[51,37,42,48,79,47],"bad_idol":[85,92,93,96,58,85],"baldwin_iv":[27,37,12,30,35,23],"bibimmyeon":[53,73,65,59,10,56],"bruiser":[58,18,40,64,92,75],"bunnyhop":[74,61,74,68,90,78],"chaos_rand":[68,82,89,94,40,36],"charger":[65,74,50,73,96,31],"cheater":[34,82,61,15,0,12],"chunram":[36,18,13,31,74,43],"claude":[48,75,54,37,28,45],"coco":[24,20,28,39,19,14],"corrupted_toxic":[28,1,11,49,38,40],"crashno":[24,22,25,1,41,33],"death_creator":[11,15,8,8,4,19],"death_deal":[61,96,87,82,0,42],"denji":[49,28,28,48,73,69],"despair":[20,9,10,9,28,45],"dragunov":[30,33,10,10,25,74],"eclipse":[30,11,18,11,88,24],"ember":[34,41,26,80,2,19],"erceus":[39,27,34,15,52,70],"excusemesir":[48,56,67,62,12,43],"frost":[69,78,77,88,33,71],"full_rage":[68,44,56,56,94,92],"gojo":[55,64,57,37,68,48],"gojo_shibuya":[52,55,75,44,64,24],"grabber":[34,39,43,41,6,43],"greek_gifter":[65,90,87,88,1,58],"grenadier":[38,65,46,30,12,36],"guardian":[68,89,59,65,94,36],"gundevil":[11,1,2,1,18,32],"hakari":[83,82,85,85,82,79],"higuruma":[15,23,20,5,1,22],"hitman":[11,1,5,3,17,27],"indominus":[48,70,67,42,22,38],"inferno":[35,36,33,28,49,31],"infinity_detector":[22,14,8,21,13,52],"jogo":[30,60,36,32,3,17],"lane_devil":[67,79,85,96,2,75],"leesin":[46,29,30,36,97,39],"leesin_corrupted":[58,27,44,82,99,37],"magma":[52,39,27,54,83,58],"mahoraga":[33,64,34,46,0,21],"makima":[49,63,53,44,59,28],"marcus":[48,53,63,71,10,44],"marionettist":[77,75,76,57,92,84],"medic":[45,36,33,34,84,38],"memory_patcher":[41,55,53,57,10,33],"midorini":[90,94,78,88,98,93],"mocobomb":[19,36,31,13,5,12],"mogger":[83,81,85,93,68,86],"naoya":[55,51,83,65,61,14],"nebula":[82,59,73,96,94,87],"nebulloid":[89,91,95,84,94,79],"nonbreath":[36,57,42,51,1,29],"nytrom":[39,11,16,17,91,60],"oblivion":[63,57,56,59,73,71],"obsidian":[79,91,91,93,41,78],"okinawa":[19,16,19,11,26,22],"perfect_face":[71,26,87,81,94,65],"psyker":[85,73,91,95,90,78],"ragdoller":[41,80,57,7,27,32],"rainbowking":[26,58,33,1,6,31],"ranger":[23,2,4,2,88,19],"reaper":[91,91,93,89,91,91],"red_dragon_apocalypse":[51,40,55,55,56,49],"reguard":[18,28,5,8,17,30],"reinhard":[63,63,52,59,86,54],"rewinder":[31,33,40,43,2,37],"reze":[34,13,29,29,63,38],"saber":[79,88,65,94,95,52],"sacrifice":[26,61,26,23,1,17],"saitama":[59,40,47,58,94,54],"sans":[95,94,90,93,100,99],"saptipus":[45,56,72,66,5,27],"scout":[41,14,23,9,97,62],"shadow":[18,9,11,27,18,24],"sheep_eat_human":[26,8,6,5,69,44],"shield_counter":[34,18,19,25,54,53],"shironi":[87,82,85,95,98,77],"shockworld":[86,89,90,89,78,85],"slasher":[72,69,55,58,88,88],"soul_master":[28,27,25,21,29,39],"spiderman":[61,87,85,85,3,43],"storm":[50,52,59,73,18,47],"subaru":[29,9,13,29,65,26],"sukuna":[57,56,38,27,95,71],"tank":[41,87,43,34,9,30],"toji":[34,48,54,49,0,21],"tokyo_madness":[63,87,86,91,14,36],"toxic":[78,86,94,97,95,19],"trapper":[77,51,94,97,98,45],"trickster":[85,96,97,98,65,68],"vanguard":[64,62,52,47,98,62],"villain":[32,13,14,7,89,36],"void_worm":[49,68,69,76,2,32],"voltrix":[47,36,23,20,92,66],"warden":[66,88,72,67,34,69],"warigari":[60,72,80,48,14,85],"yoin":[9,18,12,3,7,3],"yokai":[83,74,82,93,97,70],"yoon_suk_yeol":[80,82,93,96,55,71],"yoru":[33,29,17,7,54,59],"yuta":[19,23,23,16,8,27],"zeropang":[98,99,98,99,95,98]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":1473,"aizo":1472,"akani":1473,"alea":1474,"alphamale":1476,"aoni":1472,"artillery":1463,"assassin":1476,"avantgarde":1480,"bad_idol":1472,"baldwin_iv":1461,"bibimmyeon":1482,"bruiser":1475,"bunnyhop":1474,"chaos_rand":1469,"charger":1481,"cheater":1475,"chunram":1475,"claude":1466,"coco":1481,"corrupted_toxic":1480,"crashno":1483,"death_creator":1482,"death_deal":1479,"denji":1479,"despair":1473,"dragunov":1466,"eclipse":1478,"ember":1481,"erceus":1473,"excusemesir":1473,"frost":1478,"full_rage":1475,"gojo":1473,"gojo_shibuya":1472,"grabber":1482,"greek_gifter":1473,"grenadier":1471,"guardian":1471,"gundevil":1475,"hakari":1471,"higuruma":1469,"hitman":1480,"indominus":1475,"inferno":1478,"infinity_detector":1480,"jogo":1474,"lane_devil":1471,"leesin":1470,"leesin_corrupted":1477,"magma":1483,"mahoraga":1466,"makima":1459,"marcus":1475,"marionettist":1489,"medic":1474,"memory_patcher":1478,"midorini":1469,"mocobomb":1465,"mogger":1480,"naoya":1470,"nebula":1479,"nebulloid":1482,"nonbreath":1471,"nytrom":1474,"oblivion":1485,"obsidian":1467,"okinawa":1482,"perfect_face":1483,"psyker":1480,"ragdoller":1482,"rainbowking":1484,"ranger":1481,"reaper":1472,"red_dragon_apocalypse":1478,"reguard":1475,"reinhard":1471,"rewinder":1471,"reze":1482,"saber":1477,"sacrifice":1470,"saitama":1484,"sans":1478,"saptipus":1478,"scout":1476,"shadow":1489,"sheep_eat_human":1466,"shield_counter":1474,"shironi":1475,"shockworld":1480,"slasher":1466,"soul_master":1486,"spiderman":1469,"storm":1480,"subaru":1478,"sukuna":1483,"tank":1458,"toji":1476,"tokyo_madness":1476,"toxic":1481,"trapper":1467,"trickster":1472,"vanguard":1474,"villain":1464,"void_worm":1474,"voltrix":1469,"warden":1470,"warigari":1478,"yoin":1470,"yokai":1482,"yoon_suk_yeol":1473,"yoru":1475,"yuta":1482,"zeropang":1475}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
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


