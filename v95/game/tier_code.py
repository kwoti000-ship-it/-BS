# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "bad_idol mogger nebulloid psyker reaper sans yokai zeropang",
    "S": "bunnyhop hakari midorini obsidian saber shironi shockworld toxic yoon_suk_yeol",
    "A": "aizo alphamale aoni bibimmyeon chaos_rand charger frost full_rage greek_gifter indominus kimoi lane_devil marionettist naoya perfect_face reinhard saitama slasher tokyo_madness warden",
    "B": "akani artillery avantgarde bruiser claude death_deal denji excusemesir gojo gojo_shibuya guardian higuruma hitman hunter leesin leesin_corrupted magma makima marcus medic memory_patcher nebula oblivion owl ragdoller red_dragon_apocalypse saptipus scout spiderman storm sukuna tank toji trapper trickster vanguard void_worm voltrix warigari worms",
    "C": "aizen alea assassin baldwin_iv cheater chunram coco corrupted_toxic crashno death_creator despair eclipse ember erceus grabber grenadier gundevil inferno jogo mahoraga nonbreath nytrom okinawa rainbowking rewinder reze sacrifice sheep_eat_human shield_counter soul_master subaru villain yoin yoru yuta",
    "D": "dragunov infinity_detector mocobomb ranger reguard shadow",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol death_deal greek_gifter guardian midorini nebulloid obsidian ragdoller reaper sans tank warden zeropang",
        "S": "bibimmyeon chaos_rand charger claude hakari hitman indominus lane_devil mogger saber shockworld tokyo_madness toxic worms yokai yoon_suk_yeol",
        "A": "alphamale cheater excusemesir frost gojo kimoi mahoraga makima marionettist psyker reinhard sacrifice shironi slasher spiderman sukuna trickster void_worm",
        "B": "aoni bunnyhop death_creator full_rage gojo_shibuya grabber grenadier hunter jogo magma marcus medic memory_patcher mocobomb naoya nonbreath oblivion owl rainbowking reguard saitama saptipus toji vanguard warigari yoin yuta",
        "C": "aizo artillery avantgarde baldwin_iv bruiser crashno denji dragunov ember higuruma inferno leesin perfect_face red_dragon_apocalypse rewinder soul_master storm voltrix",
        "D": "aizen akani alea assassin chunram coco corrupted_toxic despair eclipse erceus gundevil infinity_detector leesin_corrupted nebula nytrom okinawa ranger reze scout shadow sheep_eat_human shield_counter subaru trapper villain yoru",
    },
    "gemgrab": {
        "S+": "bad_idol greek_gifter hakari mogger nebulloid obsidian perfect_face psyker reaper shockworld tokyo_madness toxic trickster yoon_suk_yeol zeropang",
        "S": "bibimmyeon chaos_rand death_deal gojo_shibuya indominus kimoi lane_devil marionettist naoya sans shironi spiderman yokai",
        "A": "artillery bunnyhop frost higuruma hitman hunter marcus owl ragdoller saber saptipus slasher warden worms",
        "B": "aizo alphamale bruiser charger cheater claude death_creator excusemesir full_rage gojo grenadier guardian mahoraga makima memory_patcher midorini nebula nonbreath oblivion rainbowking red_dragon_apocalypse reinhard sacrifice saitama storm tank toji trapper void_worm warigari yoin yuta",
        "C": "akani alea aoni avantgarde coco crashno denji ember grabber inferno jogo leesin magma medic mocobomb okinawa rewinder reze shadow soul_master sukuna vanguard voltrix yoru",
        "D": "aizen assassin baldwin_iv chunram corrupted_toxic despair dragunov eclipse erceus gundevil infinity_detector leesin_corrupted nytrom ranger reguard scout sheep_eat_human shield_counter subaru villain",
    },
    "hotzone": {
        "S+": "bad_idol chaos_rand greek_gifter lane_devil mogger obsidian psyker reaper saber shironi shockworld tokyo_madness toxic yokai yoon_suk_yeol zeropang",
        "S": "bibimmyeon death_deal frost hakari kimoi marcus naoya nebula nebulloid perfect_face sans trapper void_worm worms",
        "A": "alphamale artillery bruiser charger ember excusemesir hunter leesin_corrupted midorini saitama saptipus spiderman warden",
        "B": "aizo akani aoni avantgarde bunnyhop corrupted_toxic denji full_rage gojo gojo_shibuya grabber guardian higuruma indominus magma mahoraga makima marionettist memory_patcher nonbreath oblivion red_dragon_apocalypse reinhard sacrifice slasher storm subaru toji trickster vanguard",
        "C": "aizen alea baldwin_iv chunram claude coco death_creator grenadier hitman jogo leesin medic owl rewinder reze soul_master sukuna tank warigari yoin yuta",
        "D": "assassin cheater crashno despair dragunov eclipse erceus gundevil inferno infinity_detector mocobomb nytrom okinawa ragdoller rainbowking ranger reguard scout shadow sheep_eat_human shield_counter villain voltrix yoru",
    },
    "heist": {
        "S+": "aizo akani aoni bruiser bunnyhop charger full_rage guardian hakari leesin leesin_corrupted marionettist midorini nebula nebulloid nytrom perfect_face psyker reinhard saber saitama sans scout shironi sukuna toxic vanguard voltrix yokai",
        "S": "magma medic oblivion ranger reaper sheep_eat_human slasher trapper villain zeropang",
        "A": "alea alphamale assassin avantgarde bad_idol denji eclipse gojo gojo_shibuya gundevil red_dragon_apocalypse reze shockworld yoon_suk_yeol",
        "B": "artillery baldwin_iv chaos_rand chunram corrupted_toxic crashno erceus inferno makima mogger naoya obsidian okinawa ragdoller shield_counter soul_master subaru warden yoru",
        "C": "claude coco despair frost hitman indominus shadow storm tokyo_madness yoin",
        "D": "aizen bibimmyeon cheater death_creator death_deal dragunov ember excusemesir grabber greek_gifter grenadier higuruma hunter infinity_detector jogo kimoi lane_devil mahoraga marcus memory_patcher mocobomb nonbreath owl rainbowking reguard rewinder sacrifice saptipus spiderman tank toji trickster void_worm warigari worms yuta",
    },
    "boss": {
        "S+": "alphamale aoni bad_idol full_rage midorini reaper sans shockworld slasher zeropang",
        "S": "aizo bruiser bunnyhop denji lane_devil marionettist mogger nebula obsidian psyker shironi sukuna voltrix warigari yokai",
        "A": "bibimmyeon erceus frost hakari nebulloid nytrom oblivion perfect_face scout vanguard warden yoon_suk_yeol yoru",
        "B": "alea avantgarde chunram claude despair dragunov excusemesir gojo grabber greek_gifter gundevil hitman indominus infinity_detector kimoi leesin magma marcus red_dragon_apocalypse reinhard rewinder saber saitama sheep_eat_human shield_counter",
        "C": "akani artillery assassin chaos_rand charger corrupted_toxic crashno death_creator death_deal eclipse gojo_shibuya grenadier guardian hunter inferno mahoraga makima medic memory_patcher nonbreath okinawa owl ragdoller rainbowking ranger reguard reze sacrifice saptipus shadow soul_master spiderman storm subaru tank toji tokyo_madness toxic trapper trickster villain void_worm yuta",
        "D": "aizen baldwin_iv cheater coco ember higuruma jogo leesin_corrupted mocobomb naoya worms yoin",
    },
    "yujunball": {
        "S+": "bad_idol bunnyhop chaos_rand excusemesir frost greek_gifter hakari lane_devil midorini mogger naoya nebulloid obsidian psyker reaper sans saptipus shironi shockworld spiderman tokyo_madness trickster void_worm yokai zeropang",
        "S": "aizo akani charger coco full_rage gojo_shibuya kimoi marcus saber saitama yoon_suk_yeol",
        "A": "aoni bibimmyeon gojo higuruma indominus marionettist oblivion owl perfect_face red_dragon_apocalypse subaru toxic vanguard",
        "B": "alphamale baldwin_iv bruiser chunram death_deal denji hunter leesin memory_patcher ragdoller reinhard scout storm toji worms",
        "C": "aizen alea avantgarde crashno death_creator ember grabber inferno leesin_corrupted makima medic nonbreath nytrom okinawa reze shield_counter slasher tank trapper warden warigari yuta",
        "D": "artillery assassin cheater claude corrupted_toxic despair dragunov eclipse erceus grenadier guardian gundevil hitman infinity_detector jogo magma mahoraga mocobomb nebula rainbowking ranger reguard rewinder sacrifice shadow sheep_eat_human soul_master sukuna villain voltrix yoin yoru",
    },
}
_TL_STATS = {"aizen":[24,19,19,27,16,21,39],"aizo":[66,40,50,56,89,81,83],"akani":[45,7,24,48,88,25,80],"alea":[37,18,24,25,63,57,34],"alphamale":[68,69,53,69,68,90,56],"aoni":[64,49,29,50,97,90,68],"artillery":[45,39,61,72,49,28,20],"assassin":[24,7,17,7,68,36,11],"avantgarde":[42,36,36,44,69,47,23],"bad_idol":[89,91,96,95,63,93,97],"baldwin_iv":[31,33,13,30,46,22,44],"bibimmyeon":[62,75,77,80,15,62,66],"bruiser":[58,23,43,70,87,78,45],"bunnyhop":[74,59,68,58,88,78,94],"chaos_rand":[72,81,80,95,42,36,95],"charger":[66,79,44,66,95,31,79],"cheater":[26,72,46,17,1,10,10],"chunram":[36,21,22,26,45,41,60],"claude":[43,76,53,36,30,48,13],"coco":[35,20,27,33,24,19,84],"corrupted_toxic":[26,2,14,45,47,39,11],"crashno":[31,31,38,2,52,38,26],"death_creator":[35,59,45,33,21,29,23],"death_deal":[56,89,83,79,2,40,44],"denji":[49,25,32,44,74,74,46],"despair":[24,18,21,7,30,50,16],"dragunov":[18,33,3,2,8,56,4],"eclipse":[24,14,18,11,69,22,8],"ember":[29,27,29,62,7,19,33],"erceus":[30,16,18,14,46,70,13],"excusemesir":[57,63,54,67,20,49,89],"frost":[70,73,68,83,37,71,88],"full_rage":[70,48,53,58,90,92,83],"gojo":[56,64,47,42,69,52,64],"gojo_shibuya":[55,46,79,41,61,24,76],"grabber":[33,43,35,42,14,41,24],"greek_gifter":[69,90,85,85,4,57,90],"grenadier":[31,51,44,27,21,37,5],"guardian":[57,89,53,57,90,37,19],"gundevil":[26,8,8,9,70,59,2],"hakari":[85,84,92,83,87,73,90],"higuruma":[41,39,66,48,1,19,74],"hitman":[43,74,63,27,28,49,15],"hunter":[45,51,61,66,8,28,56],"indominus":[60,75,76,46,36,55,74],"inferno":[27,23,30,12,41,30,28],"infinity_detector":[19,9,11,20,16,52,7],"jogo":[26,60,35,25,6,20,9],"kimoi":[62,72,83,79,7,48,85],"lane_devil":[72,84,83,94,7,75,91],"leesin":[47,27,29,38,97,40,52],"leesin_corrupted":[42,14,21,64,98,15,39],"magma":[46,49,30,50,78,51,20],"mahoraga":[35,71,42,50,5,29,13],"makima":[46,71,46,49,52,36,24],"marcus":[57,52,62,77,17,52,81],"marionettist":[73,68,75,60,86,81,70],"medic":[44,41,39,37,75,36,37],"memory_patcher":[43,43,47,54,20,35,58],"midorini":[82,91,56,74,92,89,91],"mocobomb":[22,43,37,15,15,18,2],"mogger":[85,81,91,99,59,84,98],"naoya":[64,56,83,80,56,16,95],"nebula":[53,18,43,76,87,77,18],"nebulloid":[88,96,89,85,90,72,94],"nonbreath":[37,57,51,49,4,28,33],"nytrom":[34,8,11,13,90,63,23],"oblivion":[57,40,52,47,75,66,60],"obsidian":[81,89,88,93,53,76,90],"okinawa":[26,15,26,20,44,25,26],"owl":[43,51,61,39,7,39,61],"perfect_face":[69,22,89,78,88,72,66],"psyker":[85,67,90,88,92,78,97],"ragdoller":[50,85,61,21,47,35,53],"rainbowking":[25,49,47,3,18,26,6],"ranger":[19,4,4,2,78,24,1],"reaper":[89,89,86,90,82,90,95],"red_dragon_apocalypse":[55,35,49,53,62,59,72],"reguard":[22,48,7,12,17,39,6],"reinhard":[62,71,56,56,85,52,50],"rewinder":[28,33,30,36,8,40,18],"reze":[36,20,23,38,69,34,34],"saber":[78,83,63,93,94,58,79],"sacrifice":[36,62,56,47,4,28,19],"saitama":[67,50,56,69,89,54,85],"sans":[90,92,85,76,95,93,96],"saptipus":[51,50,61,68,11,28,90],"scout":[43,13,12,11,94,68,58],"shadow":[19,9,28,7,35,28,8],"sheep_eat_human":[32,20,10,9,78,56,21],"shield_counter":[31,20,19,16,45,48,37],"shironi":[82,61,81,88,97,75,91],"shockworld":[84,82,85,91,68,85,90],"slasher":[64,73,63,57,77,86,28],"soul_master":[30,27,26,24,46,39,18],"spiderman":[59,65,81,74,11,36,88],"storm":[43,33,54,54,26,37,51],"subaru":[36,11,15,41,56,24,70],"sukuna":[49,61,26,30,92,74,9],"tank":[43,92,51,34,21,36,26],"toji":[40,52,56,59,1,28,45],"tokyo_madness":[70,79,88,91,32,36,92],"toxic":[74,80,87,90,95,30,61],"trapper":[49,18,56,78,79,31,31],"trickster":[57,65,87,54,10,34,90],"vanguard":[58,47,28,43,98,63,71],"villain":[25,12,13,6,74,36,6],"void_worm":[54,67,58,77,6,33,86],"voltrix":[43,26,24,21,92,77,16],"warden":[63,93,68,73,45,72,26],"warigari":[43,53,58,33,15,74,24],"worms":[49,77,64,75,4,16,57],"yoin":[31,59,57,22,25,8,12],"yokai":[85,80,76,93,94,75,95],"yoon_suk_yeol":[80,76,93,96,65,69,80],"yoru":[29,21,28,8,53,63,4],"yuta":[35,45,50,28,13,36,39],"zeropang":[93,95,95,98,78,96,96]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":620,"aizo":621,"akani":621,"alea":621,"alphamale":624,"aoni":622,"artillery":621,"assassin":620,"avantgarde":621,"bad_idol":621,"baldwin_iv":621,"bibimmyeon":622,"bruiser":622,"bunnyhop":621,"chaos_rand":621,"charger":620,"cheater":621,"chunram":622,"claude":621,"coco":621,"corrupted_toxic":622,"crashno":622,"death_creator":621,"death_deal":621,"denji":621,"despair":621,"dragunov":624,"eclipse":622,"ember":622,"erceus":622,"excusemesir":620,"frost":621,"full_rage":620,"gojo":621,"gojo_shibuya":620,"grabber":622,"greek_gifter":623,"grenadier":624,"guardian":622,"gundevil":621,"hakari":622,"higuruma":620,"hitman":621,"hunter":621,"indominus":623,"inferno":620,"infinity_detector":623,"jogo":620,"kimoi":622,"lane_devil":621,"leesin":622,"leesin_corrupted":620,"magma":622,"mahoraga":620,"makima":621,"marcus":621,"marionettist":621,"medic":620,"memory_patcher":620,"midorini":624,"mocobomb":621,"mogger":620,"naoya":622,"nebula":622,"nebulloid":620,"nonbreath":622,"nytrom":622,"oblivion":620,"obsidian":620,"okinawa":620,"owl":621,"perfect_face":620,"psyker":621,"ragdoller":622,"rainbowking":622,"ranger":620,"reaper":622,"red_dragon_apocalypse":622,"reguard":622,"reinhard":620,"rewinder":623,"reze":624,"saber":622,"sacrifice":622,"saitama":622,"sans":621,"saptipus":622,"scout":621,"shadow":623,"sheep_eat_human":620,"shield_counter":621,"shironi":622,"shockworld":623,"slasher":620,"soul_master":620,"spiderman":621,"storm":621,"subaru":620,"sukuna":620,"tank":622,"toji":621,"tokyo_madness":620,"toxic":623,"trapper":620,"trickster":622,"vanguard":620,"villain":620,"void_worm":620,"voltrix":622,"warden":621,"warigari":621,"worms":619,"yoin":619,"yokai":623,"yoon_suk_yeol":622,"yoru":621,"yuta":621,"zeropang":620}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (95, "V95 AI로 다시 잰 1대1 시뮬 36,653판 실측 (유준볼 포함 6개 모드 · 모드마다 맵 3개)", {"aizen": "D", "alea": "B", "alphamale": "S", "bibimmyeon": "B", "bunnyhop": "A", "death_deal": "A", "dragunov": "C", "guardian": "A", "hakari": "S+", "higuruma": "C", "indominus": "B", "infinity_detector": "C", "kimoi": "B", "marionettist": "S", "mogger": "S", "naoya": "B", "nebula": "S", "oblivion": "A", "owl": "C", "psyker": "S", "ranger": "C", "saitama": "B", "shockworld": "S+", "spiderman": "A", "toji": "C", "vanguard": "A", "warigari": "A", "yokai": "S"}),
    (94, "V94 1대1 AI 시뮬 90,311판 실측 (바뀐 25명+부엉이 다시 잼, 5개 모드)", {"akani": "C", "alphamale": "A", "bad_idol": "S", "despair": "D", "midorini": "S+", "reguard": "C", "scout": "C", "shironi": "S+", "trapper": "S", "yoin": "D"}),
    (93, "V93 1대1 AI 시뮬 70,855판 실측 (보스사냥 포함 5개 모드)", {"aizen": "C", "akani": "B", "aoni": "S", "erceus": "B", "okinawa": "D", "reguard": "D", "shockworld": "S", "spiderman": "B", "trickster": "S", "yuta": "D"}),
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


