# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S": "bad_idol hakari mogger reaper sans yokai zeropang",
    "A": "aizo bunnyhop chaos_rand frost full_rage greek_gifter lane_devil marionettist midorini naoya nebulloid oblivion obsidian perfect_face psyker saber shironi shockworld slasher tokyo_madness toxic void_worm warden yoon_suk_yeol",
    "B": "alea alphamale aoni artillery baldwin_iv bibimmyeon bruiser charger claude coco death_deal ember erceus excusemesir gojo gojo_shibuya grenadier guardian hunter indominus kimoi leesin leesin_corrupted magma makima marcus medic memory_patcher nebula nonbreath owl ragdoller red_dragon_apocalypse reinhard rewinder reze sacrifice saitama saptipus sheep_eat_human spiderman storm sukuna toji trapper trickster vanguard voltrix warigari worms yoru",
    "C": "aizen akani assassin avantgarde cheater chunram corrupted_toxic crashno death_creator denji despair dragunov eclipse grabber gundevil higuruma hitman inferno infinity_detector jogo mahoraga mocobomb nytrom okinawa rainbowking ranger reguard scout shadow shield_counter soul_master subaru tank villain yoin yuta",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "death_deal tank",
        "S": "bad_idol frost greek_gifter guardian indominus midorini mogger nebulloid obsidian ragdoller saber sans toxic warden yoon_suk_yeol zeropang",
        "A": "baldwin_iv bibimmyeon chaos_rand charger cheater claude gojo hakari jogo kimoi lane_devil psyker rainbowking reaper reguard sacrifice shockworld slasher spiderman tokyo_madness trickster void_worm worms yokai",
        "B": "aizo alphamale aoni artillery bunnyhop death_creator dragunov ember excusemesir full_rage gojo_shibuya grenadier hitman hunter magma mahoraga makima marcus marionettist memory_patcher mocobomb naoya nonbreath oblivion owl red_dragon_apocalypse reinhard saptipus shironi sukuna toji vanguard yoin yuta",
        "C": "aizen alea avantgarde chunram coco crashno denji erceus grabber gundevil higuruma inferno infinity_detector leesin leesin_corrupted medic okinawa rewinder reze saitama shadow sheep_eat_human shield_counter soul_master storm villain voltrix warigari yoru",
        "D": "akani assassin bruiser corrupted_toxic despair eclipse nebula nytrom perfect_face ranger scout subaru trapper",
    },
    "gemgrab": {
        "S+": "gojo_shibuya zeropang",
        "S": "bad_idol death_deal greek_gifter hakari lane_devil mogger naoya perfect_face psyker reaper sans spiderman tokyo_madness toxic trickster void_worm",
        "A": "artillery bunnyhop chaos_rand frost higuruma hunter indominus kimoi marionettist nebulloid oblivion obsidian rainbowking sacrifice saptipus shironi shockworld warden yokai yoon_suk_yeol",
        "B": "aizo alphamale baldwin_iv bibimmyeon cheater claude ember erceus excusemesir full_rage gojo grenadier guardian hitman jogo leesin mahoraga marcus memory_patcher midorini mocobomb nonbreath okinawa owl ragdoller red_dragon_apocalypse reinhard rewinder saber shadow slasher storm tank toji trapper warigari worms yoin yoru yuta",
        "C": "aizen alea aoni assassin avantgarde bruiser charger chunram coco crashno death_creator denji despair eclipse grabber inferno infinity_detector leesin_corrupted magma makima medic nebula reguard reze saitama sheep_eat_human soul_master subaru sukuna vanguard villain voltrix",
        "D": "akani corrupted_toxic dragunov gundevil nytrom ranger scout shield_counter",
    },
    "hotzone": {
        "S+": "bad_idol lane_devil mogger yokai zeropang",
        "S": "chaos_rand frost greek_gifter hakari naoya obsidian reaper saber sans shockworld tokyo_madness toxic void_worm warden yoon_suk_yeol",
        "A": "bruiser bunnyhop charger death_deal hunter kimoi leesin_corrupted marcus midorini nebula nebulloid perfect_face psyker sacrifice saptipus shironi spiderman toji trapper worms",
        "B": "aizen aizo alphamale aoni artillery avantgarde baldwin_iv bibimmyeon coco corrupted_toxic ember excusemesir full_rage gojo_shibuya grabber grenadier guardian higuruma indominus infinity_detector leesin mahoraga makima marionettist memory_patcher mocobomb nonbreath oblivion red_dragon_apocalypse reinhard rewinder saitama slasher storm subaru trickster",
        "C": "akani alea cheater chunram claude death_creator denji eclipse erceus gojo hitman jogo magma medic nytrom okinawa owl reguard reze shadow sheep_eat_human shield_counter soul_master sukuna tank vanguard warigari yoin yoru yuta",
        "D": "assassin crashno despair dragunov gundevil inferno ragdoller rainbowking ranger scout villain voltrix",
    },
    "heist": {
        "S+": "aoni corrupted_toxic leesin_corrupted shironi vanguard",
        "S": "aizo akani bruiser bunnyhop charger full_rage guardian gundevil leesin nytrom perfect_face ranger saber saitama sans scout sheep_eat_human sukuna toxic villain yokai",
        "A": "alea assassin avantgarde crashno eclipse gojo gojo_shibuya hakari magma marionettist medic midorini nebula nebulloid oblivion psyker reinhard reze slasher trapper voltrix",
        "B": "alphamale artillery bad_idol baldwin_iv chunram denji erceus frost grenadier inferno makima mogger naoya okinawa reaper red_dragon_apocalypse reguard shadow shield_counter shockworld soul_master subaru warden yoru zeropang",
        "C": "aizen bibimmyeon chaos_rand claude coco death_creator despair dragunov ember excusemesir grabber hitman infinity_detector kimoi marcus memory_patcher mocobomb obsidian ragdoller rainbowking storm tank tokyo_madness trickster warigari yoin yoon_suk_yeol yuta",
        "D": "cheater death_deal greek_gifter higuruma hunter indominus jogo lane_devil mahoraga nonbreath owl rewinder sacrifice saptipus spiderman toji void_worm worms",
    },
    "boss": {
        "S+": "alphamale full_rage midorini mogger sans zeropang",
        "S": "aoni bad_idol bruiser frost hakari lane_devil marionettist reaper shockworld slasher warden",
        "A": "aizo bunnyhop dragunov erceus gundevil infinity_detector nebula nebulloid nytrom oblivion obsidian perfect_face psyker rewinder sukuna vanguard voltrix warigari yokai yoon_suk_yeol yoru",
        "B": "alea artillery assassin avantgarde baldwin_iv bibimmyeon charger corrupted_toxic death_deal denji despair excusemesir gojo grabber greek_gifter grenadier hunter indominus magma marcus medic rainbowking ranger red_dragon_apocalypse reinhard reze saber saitama scout sheep_eat_human shield_counter shironi storm villain void_worm",
        "C": "akani chaos_rand chunram claude coco crashno death_creator eclipse ember gojo_shibuya guardian hitman inferno jogo kimoi leesin leesin_corrupted mahoraga makima memory_patcher naoya nonbreath okinawa owl ragdoller reguard shadow soul_master spiderman subaru tank toji tokyo_madness toxic trapper trickster yuta",
        "D": "aizen cheater higuruma mocobomb sacrifice saptipus worms yoin",
    },
    "yujunball": {
        "S+": "bad_idol naoya psyker reaper sans saptipus trickster void_worm zeropang",
        "S": "aizo bibimmyeon bunnyhop chaos_rand coco excusemesir frost hakari lane_devil marionettist midorini mogger nebulloid obsidian shironi shockworld spiderman yokai",
        "A": "akani gojo_shibuya greek_gifter higuruma hunter indominus kimoi leesin_corrupted marcus owl red_dragon_apocalypse saber tokyo_madness",
        "B": "aizen alea aoni baldwin_iv bruiser charger cheater chunram death_deal ember full_rage gojo inferno leesin medic memory_patcher oblivion okinawa perfect_face rewinder reze saitama scout slasher storm subaru toji toxic worms yoon_suk_yeol yuta",
        "C": "alphamale artillery assassin claude crashno denji despair eclipse erceus grabber grenadier hitman infinity_detector makima mocobomb nonbreath nytrom ragdoller reguard reinhard sacrifice shadow sheep_eat_human shield_counter soul_master tank trapper vanguard voltrix warden warigari yoin yoru",
        "D": "avantgarde corrupted_toxic death_creator dragunov guardian gundevil jogo magma mahoraga nebula rainbowking ranger sukuna villain",
    },
}
_TL_STATS = {"aizen":[34,29,23,45,27,19,58],"aizo":[64,55,57,56,79,60,77],"akani":[40,12,19,38,80,25,66],"alea":[44,28,34,25,65,56,54],"alphamale":[54,60,45,50,55,88,25],"aoni":[56,45,33,47,86,77,49],"artillery":[49,43,66,59,53,52,23],"assassin":[35,18,28,13,70,58,22],"avantgarde":[39,32,26,42,63,55,18],"bad_idol":[78,82,84,85,50,80,88],"baldwin_iv":[52,65,41,53,52,51,49],"bibimmyeon":[55,65,50,60,25,55,75],"bruiser":[56,19,40,67,82,79,48],"bunnyhop":[67,46,69,61,80,67,82],"chaos_rand":[62,64,70,84,35,40,81],"charger":[59,72,37,70,84,45,45],"cheater":[36,66,60,25,8,19,41],"chunram":[40,36,31,28,49,38,56],"claude":[40,62,50,32,32,40,27],"coco":[44,35,38,47,40,24,80],"corrupted_toxic":[40,6,21,49,87,52,21],"crashno":[36,34,36,9,63,35,38],"death_creator":[33,46,33,33,29,33,22],"death_deal":[56,86,77,66,8,44,53],"denji":[39,34,26,33,53,58,27],"despair":[33,20,28,20,37,57,37],"dragunov":[33,54,18,19,30,73,4],"eclipse":[32,19,31,26,62,26,25],"ember":[42,53,48,49,29,32,41],"erceus":[44,28,44,32,57,67,34],"excusemesir":[52,51,57,55,26,46,76],"frost":[71,75,68,80,45,80,77],"full_rage":[61,49,41,56,76,88,59],"gojo":[53,61,42,40,63,58,56],"gojo_shibuya":[60,58,85,44,66,32,72],"grabber":[39,39,38,40,33,43,38],"greek_gifter":[62,83,77,82,9,59,64],"grenadier":[47,55,53,51,42,47,34],"guardian":[54,81,58,55,76,39,17],"gundevil":[36,25,18,20,84,67,6],"hakari":[77,67,83,79,72,75,83],"higuruma":[38,34,62,44,4,14,73],"hitman":[37,48,44,26,31,37,33],"hunter":[51,57,63,63,14,42,67],"indominus":[59,84,73,59,15,56,65],"inferno":[35,34,35,19,45,37,40],"infinity_detector":[38,29,23,42,33,69,33],"jogo":[40,69,54,38,20,38,21],"kimoi":[57,71,67,66,28,36,73],"lane_devil":[69,72,76,88,14,80,83],"leesin":[50,34,41,49,85,36,55],"leesin_corrupted":[51,26,33,64,92,22,67],"magma":[40,41,23,36,73,55,14],"mahoraga":[35,59,40,60,7,27,14],"makima":[40,50,40,48,48,25,30],"marcus":[51,51,54,63,23,53,61],"marionettist":[66,57,69,48,70,74,76],"medic":[42,31,33,32,66,43,45],"memory_patcher":[44,46,52,55,25,31,57],"midorini":[74,77,50,71,69,90,85],"mocobomb":[34,49,44,42,27,17,25],"mogger":[77,74,81,91,41,88,84],"naoya":[61,50,81,74,48,26,87],"nebula":[43,9,34,66,74,66,13],"nebulloid":[72,78,74,70,66,67,76],"nonbreath":[42,59,47,56,20,35,33],"nytrom":[38,14,16,25,77,65,29],"oblivion":[61,56,61,57,68,72,51],"obsidian":[71,82,73,83,39,72,78],"okinawa":[39,32,46,36,41,31,49],"owl":[40,42,50,37,16,29,68],"perfect_face":[61,14,77,68,85,69,52],"psyker":[74,73,81,73,67,61,88],"ragdoller":[42,81,60,8,38,38,25],"rainbowking":[35,63,61,7,26,41,12],"ranger":[30,9,13,14,78,45,20],"reaper":[77,73,80,82,59,81,87],"red_dragon_apocalypse":[55,47,45,56,59,53,68],"reguard":[37,60,31,26,45,39,23],"reinhard":[54,60,47,55,71,51,38],"rewinder":[41,38,46,42,11,64,46],"reze":[46,37,37,40,64,53,48],"saber":[68,77,54,79,82,49,68],"sacrifice":[44,70,68,71,10,22,25],"saitama":[50,30,39,50,76,52,54],"sans":[84,85,82,76,84,88,88],"saptipus":[53,59,69,67,17,21,87],"scout":[38,12,17,12,80,52,54],"shadow":[37,33,47,37,53,25,29],"sheep_eat_human":[40,30,28,24,76,53,32],"shield_counter":[37,32,22,23,59,50,40],"shironi":[66,46,61,71,87,56,77],"shockworld":[70,67,69,77,56,75,76],"slasher":[64,70,55,58,70,77,56],"soul_master":[35,29,33,30,48,33,34],"spiderman":[57,61,77,71,17,38,78],"storm":[44,34,44,54,34,45,54],"subaru":[38,19,23,45,58,29,53],"sukuna":[41,41,25,23,77,68,14],"tank":[39,86,45,28,24,29,22],"toji":[41,53,44,62,4,38,42],"tokyo_madness":[60,69,78,83,27,35,71],"toxic":[68,78,81,83,82,25,56],"trapper":[42,20,41,62,73,29,28],"trickster":[55,60,78,53,27,23,87],"vanguard":[52,52,37,33,89,69,35],"villain":[35,30,26,9,80,49,18],"void_worm":[62,73,77,75,19,42,87],"voltrix":[40,27,29,22,71,62,29],"warden":[65,84,73,76,55,77,25],"warigari":[41,34,57,26,29,70,28],"worms":[44,60,58,64,13,13,57],"yoin":[33,50,46,36,27,6,36],"yokai":[77,68,73,87,84,69,84],"yoon_suk_yeol":[66,79,73,80,38,70,59],"yoru":[40,31,41,22,51,70,28],"yuta":[39,45,45,33,27,30,56],"zeropang":[84,84,89,96,53,92,90]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":376,"aizo":336,"akani":374,"alea":327,"alphamale":369,"aoni":354,"artillery":347,"assassin":331,"avantgarde":332,"bad_idol":382,"baldwin_iv":347,"bibimmyeon":350,"bruiser":351,"bunnyhop":367,"chaos_rand":350,"charger":360,"cheater":322,"chunram":338,"claude":349,"coco":351,"corrupted_toxic":322,"crashno":344,"death_creator":356,"death_deal":376,"denji":344,"despair":334,"dragunov":335,"eclipse":316,"ember":340,"erceus":366,"excusemesir":358,"frost":374,"full_rage":373,"gojo":347,"gojo_shibuya":343,"grabber":335,"greek_gifter":357,"grenadier":379,"guardian":344,"gundevil":312,"hakari":341,"higuruma":354,"hitman":384,"hunter":365,"indominus":352,"inferno":344,"infinity_detector":321,"jogo":323,"kimoi":333,"lane_devil":340,"leesin":324,"leesin_corrupted":364,"magma":332,"mahoraga":374,"makima":349,"marcus":390,"marionettist":355,"medic":339,"memory_patcher":337,"midorini":359,"mocobomb":344,"mogger":332,"naoya":364,"nebula":354,"nebulloid":366,"nonbreath":325,"nytrom":371,"oblivion":334,"obsidian":368,"okinawa":345,"owl":331,"perfect_face":346,"psyker":349,"ragdoller":359,"rainbowking":356,"ranger":357,"reaper":325,"red_dragon_apocalypse":379,"reguard":349,"reinhard":338,"rewinder":331,"reze":355,"saber":338,"sacrifice":375,"saitama":357,"sans":344,"saptipus":339,"scout":385,"shadow":350,"sheep_eat_human":334,"shield_counter":326,"shironi":337,"shockworld":350,"slasher":341,"soul_master":342,"spiderman":339,"storm":358,"subaru":371,"sukuna":353,"tank":327,"toji":335,"tokyo_madness":392,"toxic":355,"trapper":334,"trickster":357,"vanguard":342,"villain":361,"void_worm":325,"voltrix":390,"warden":366,"warigari":325,"worms":325,"yoin":347,"yokai":351,"yoon_suk_yeol":337,"yoru":342,"yuta":327,"zeropang":399}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (107, "V107 밸런스 2차 뒤 다시 잰 1대1 시뮬 20,601판", {"akani": "B", "aoni": "A", "bunnyhop": "S", "chunram": "B", "denji": "B", "erceus": "C", "frost": "S", "higuruma": "B", "hitman": "B", "magma": "C", "makima": "C", "medic": "C", "midorini": "S", "nebulloid": "S", "nonbreath": "C", "oblivion": "B", "owl": "C", "psyker": "S", "rewinder": "C", "sukuna": "C", "void_worm": "B", "voltrix": "C", "yoon_suk_yeol": "S", "yoru": "C", "yuta": "B"}),
    (102, "V101 상향평준화 뒤 다시 잰 1대1 시뮬 35,660판 실측 (6개 모드)", {"avantgarde": "B", "bad_idol": "S+", "baldwin_iv": "C", "bunnyhop": "A", "gojo_shibuya": "A", "grabber": "B", "grenadier": "C", "higuruma": "C", "hitman": "C", "jogo": "B", "kimoi": "A", "magma": "B", "makima": "B", "medic": "B", "nonbreath": "B", "oblivion": "A", "obsidian": "S", "owl": "B", "ranger": "D", "sans": "S+", "scout": "B", "shadow": "D", "sheep_eat_human": "C", "shield_counter": "B", "shockworld": "S", "spiderman": "A", "sukuna": "B", "trickster": "A", "yuta": "C", "zeropang": "S+"}),
    (100, "V99로 다시 잰 1대1 시뮬 49,607판 실측 (6개 모드)", {"alea": "C", "alphamale": "A", "bibimmyeon": "A", "bunnyhop": "S", "charger": "A", "chunram": "C", "coco": "C", "dragunov": "D", "ember": "C", "frost": "A", "gojo_shibuya": "B", "grabber": "C", "higuruma": "B", "hitman": "B", "indominus": "A", "infinity_detector": "D", "jogo": "C", "mocobomb": "D", "mogger": "S+", "nebulloid": "S+", "nonbreath": "C", "oblivion": "B", "psyker": "S+", "reaper": "S+", "reguard": "D", "reinhard": "A", "reze": "C", "saber": "S", "sacrifice": "C", "saitama": "A", "shield_counter": "C", "shironi": "S", "spiderman": "B", "tank": "B", "toxic": "S", "trickster": "B", "voltrix": "B", "yokai": "S+"}),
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


