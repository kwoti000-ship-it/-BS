# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S": "bad_idol full_rage hakari reaper sans zeropang",
    "A": "aizo bunnyhop chaos_rand frost greek_gifter lane_devil marionettist midorini mogger naoya nebulloid obsidian psyker saber shironi shockworld slasher tokyo_madness toxic void_worm warden yokai yoon_suk_yeol",
    "B": "alea alphamale aoni artillery avantgarde baldwin_iv bibimmyeon bruiser charger chunram claude coco death_deal denji ember excusemesir gojo gojo_shibuya grenadier guardian higuruma hitman hunter indominus kimoi leesin leesin_corrupted magma makima marcus memory_patcher nebula nonbreath oblivion owl perfect_face ragdoller red_dragon_apocalypse reinhard rewinder reze sacrifice saitama saptipus shield_counter spiderman storm subaru tank toji trapper trickster vanguard voltrix warigari worms",
    "C": "aizen akani assassin cheater corrupted_toxic crashno death_creator despair dragunov eclipse erceus grabber gundevil inferno infinity_detector jogo mahoraga medic mocobomb nytrom okinawa rainbowking ranger reguard scout shadow sheep_eat_human soul_master sukuna villain yoin yoru yuta",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "tank",
        "S": "bad_idol death_deal frost greek_gifter guardian indominus lane_devil midorini nebulloid obsidian ragdoller saber sans warden yoon_suk_yeol zeropang",
        "A": "alphamale baldwin_iv bibimmyeon chaos_rand charger claude full_rage hakari jogo kimoi mahoraga mogger nonbreath psyker rainbowking reaper reguard reinhard sacrifice shockworld slasher spiderman tokyo_madness toxic trickster void_worm worms yokai",
        "B": "aizo aoni artillery bunnyhop cheater chunram death_creator dragunov ember excusemesir gojo gojo_shibuya grenadier hitman hunter magma makima marcus marionettist memory_patcher mocobomb naoya oblivion owl saptipus shironi toji vanguard yoin yuta",
        "C": "aizen alea avantgarde coco crashno denji eclipse erceus grabber gundevil higuruma inferno infinity_detector leesin leesin_corrupted medic okinawa red_dragon_apocalypse rewinder reze saitama shadow sheep_eat_human shield_counter soul_master storm subaru sukuna villain voltrix warigari yoru",
        "D": "akani assassin bruiser corrupted_toxic despair nebula nytrom perfect_face ranger scout trapper",
    },
    "gemgrab": {
        "S+": "zeropang",
        "S": "bad_idol death_deal gojo_shibuya greek_gifter hakari lane_devil mogger naoya obsidian perfect_face psyker reaper sans spiderman tokyo_madness trickster void_worm yoon_suk_yeol",
        "A": "artillery bunnyhop chaos_rand frost guardian higuruma hunter indominus kimoi marionettist nebulloid rainbowking sacrifice saptipus shironi shockworld toxic warden worms yokai",
        "B": "aizo alphamale bibimmyeon bruiser cheater claude coco ember excusemesir full_rage grenadier hitman jogo marcus memory_patcher midorini mocobomb nonbreath oblivion okinawa owl ragdoller reinhard rewinder saber saitama shadow slasher storm tank toji trapper warigari yoin yuta",
        "C": "aizen alea aoni assassin avantgarde baldwin_iv charger chunram crashno death_creator denji despair eclipse erceus gojo grabber inferno infinity_detector leesin leesin_corrupted magma mahoraga makima medic nebula red_dragon_apocalypse reguard reze shield_counter soul_master subaru sukuna vanguard villain voltrix yoru",
        "D": "akani corrupted_toxic dragunov gundevil nytrom ranger scout sheep_eat_human",
    },
    "hotzone": {
        "S+": "bad_idol lane_devil mogger yoon_suk_yeol zeropang",
        "S": "chaos_rand frost full_rage greek_gifter hakari naoya obsidian reaper saber sans shockworld tokyo_madness toxic void_worm yokai",
        "A": "artillery bruiser bunnyhop charger death_deal guardian hunter kimoi leesin_corrupted marcus midorini nebula nebulloid perfect_face psyker sacrifice saptipus shironi slasher spiderman toji trapper warden worms",
        "B": "aizen aizo alphamale aoni avantgarde baldwin_iv bibimmyeon coco corrupted_toxic ember excusemesir gojo_shibuya grabber grenadier higuruma indominus infinity_detector leesin mahoraga makima marionettist memory_patcher mocobomb nonbreath oblivion red_dragon_apocalypse reinhard rewinder saitama storm subaru trickster",
        "C": "akani alea chunram claude death_creator denji eclipse erceus gojo gundevil hitman inferno jogo magma medic okinawa owl reguard reze shadow sheep_eat_human shield_counter soul_master tank vanguard warigari yoin yuta",
        "D": "assassin cheater crashno despair dragunov nytrom ragdoller rainbowking ranger scout sukuna villain voltrix yoru",
    },
    "heist": {
        "S+": "aoni full_rage gundevil leesin leesin_corrupted shironi vanguard",
        "S": "akani bruiser bunnyhop charger corrupted_toxic guardian magma perfect_face ranger saber saitama sans scout toxic villain yokai",
        "A": "aizo alea assassin avantgarde crashno eclipse gojo gojo_shibuya hakari marionettist medic midorini nebula nebulloid nytrom oblivion psyker reinhard reze sheep_eat_human shield_counter slasher subaru sukuna trapper voltrix",
        "B": "alphamale artillery bad_idol baldwin_iv chunram coco denji erceus frost inferno makima mogger naoya okinawa reaper red_dragon_apocalypse reguard shadow shockworld soul_master warden yoon_suk_yeol yoru zeropang",
        "C": "aizen bibimmyeon chaos_rand claude death_creator despair dragunov ember excusemesir grabber grenadier hitman infinity_detector kimoi marcus memory_patcher mocobomb obsidian ragdoller rainbowking storm tokyo_madness trickster warigari yoin yuta",
        "D": "cheater death_deal greek_gifter higuruma hunter indominus jogo lane_devil mahoraga nonbreath owl rewinder sacrifice saptipus spiderman tank toji void_worm worms",
    },
    "boss": {
        "S+": "alphamale full_rage midorini sans zeropang",
        "S": "bad_idol dragunov frost hakari lane_devil mogger reaper shockworld slasher warden yoon_suk_yeol",
        "A": "aizo alea aoni bruiser bunnyhop denji erceus greek_gifter gundevil infinity_detector marionettist nebula nebulloid nytrom oblivion obsidian perfect_face shield_counter shironi sukuna vanguard voltrix warigari yokai yoru",
        "B": "artillery assassin avantgarde baldwin_iv bibimmyeon chaos_rand charger chunram claude corrupted_toxic despair gojo grabber grenadier guardian hitman hunter indominus magma marcus psyker rainbowking red_dragon_apocalypse reguard reinhard rewinder reze saber saitama scout sheep_eat_human storm toji villain void_worm",
        "C": "coco crashno death_creator death_deal eclipse ember excusemesir gojo_shibuya inferno jogo kimoi leesin mahoraga makima medic memory_patcher naoya nonbreath okinawa owl ragdoller ranger saptipus shadow soul_master spiderman subaru tank tokyo_madness toxic trapper trickster yuta",
        "D": "aizen akani cheater higuruma leesin_corrupted mocobomb sacrifice worms yoin",
    },
    "yujunball": {
        "S+": "bad_idol naoya psyker reaper sans saptipus trickster void_worm zeropang",
        "S": "aizo bibimmyeon bunnyhop chaos_rand coco excusemesir frost full_rage hakari higuruma lane_devil midorini mogger nebulloid obsidian shironi shockworld spiderman yokai",
        "A": "akani gojo_shibuya greek_gifter hunter indominus kimoi leesin_corrupted marionettist owl red_dragon_apocalypse saber tokyo_madness yoon_suk_yeol",
        "B": "aizen alea aoni baldwin_iv bruiser charger chunram death_deal gojo inferno leesin marcus medic memory_patcher oblivion okinawa perfect_face reinhard rewinder reze saitama scout shield_counter slasher storm subaru toji toxic worms yoin yuta",
        "C": "artillery assassin cheater claude corrupted_toxic crashno denji despair eclipse ember erceus grabber grenadier hitman infinity_detector makima mocobomb nonbreath nytrom ragdoller sacrifice shadow sheep_eat_human soul_master tank trapper vanguard voltrix warigari",
        "D": "alphamale avantgarde death_creator dragunov guardian gundevil jogo magma mahoraga nebula rainbowking ranger reguard sukuna villain warden yoru",
    },
}
_TL_STATS = {"aizen":[34,28,25,49,27,19,59],"aizo":[62,52,57,51,72,62,77],"akani":[37,9,19,35,77,20,64],"alea":[45,26,36,26,65,62,52],"alphamale":[54,60,48,53,55,88,21],"aoni":[59,48,39,53,86,74,54],"artillery":[48,43,64,61,51,49,22],"assassin":[36,18,31,14,73,58,24],"avantgarde":[41,34,33,41,64,56,18],"bad_idol":[80,84,83,88,52,80,90],"baldwin_iv":[54,68,39,58,56,52,51],"bibimmyeon":[53,61,47,55,22,55,74],"bruiser":[53,19,41,62,83,73,43],"bunnyhop":[68,46,70,62,81,67,83],"chaos_rand":[63,64,71,83,34,46,83],"charger":[58,71,38,68,84,41,43],"cheater":[31,60,52,19,6,12,38],"chunram":[44,41,34,30,53,46,58],"claude":[41,61,49,34,33,43,29],"coco":[45,36,40,50,40,24,78],"corrupted_toxic":[39,6,20,50,84,52,24],"crashno":[34,30,37,10,61,33,31],"death_creator":[30,41,33,30,28,31,21],"death_deal":[53,83,76,62,7,37,51],"denji":[40,33,29,35,54,62,29],"despair":[30,21,22,20,35,49,34],"dragunov":[34,54,17,22,33,75,5],"eclipse":[35,23,33,27,63,32,29],"ember":[41,53,46,51,29,31,39],"erceus":[40,24,37,29,55,61,31],"excusemesir":[48,48,51,52,24,39,76],"frost":[71,76,72,79,46,76,79],"full_rage":[77,67,58,75,90,95,76],"gojo":[50,56,39,36,60,53,52],"gojo_shibuya":[59,53,85,42,65,35,71],"grabber":[39,39,38,42,34,43,39],"greek_gifter":[63,83,77,81,8,61,65],"grenadier":[45,57,49,49,37,46,34],"guardian":[58,84,62,61,79,43,17],"gundevil":[39,30,17,23,87,71,5],"hakari":[77,71,82,79,70,74,85],"higuruma":[44,39,69,55,5,17,79],"hitman":[41,51,51,30,32,44,38],"hunter":[52,58,66,60,16,46,66],"indominus":[56,83,71,56,16,47,65],"inferno":[37,34,37,24,47,39,43],"infinity_detector":[39,26,26,41,32,74,34],"jogo":[38,67,52,39,19,33,19],"kimoi":[56,72,68,64,28,35,70],"lane_devil":[69,75,78,87,14,78,82],"leesin":[51,35,39,47,87,37,60],"leesin_corrupted":[52,27,40,66,93,19,69],"magma":[42,40,22,39,76,56,15],"mahoraga":[35,60,40,59,7,27,14],"makima":[40,52,39,42,46,29,33],"marcus":[48,49,50,63,22,44,57],"marionettist":[62,55,62,44,67,72,72],"medic":[40,28,29,33,66,38,45],"memory_patcher":[44,45,53,51,24,34,55],"midorini":[73,75,49,69,72,88,84],"mocobomb":[33,45,48,42,26,16,23],"mogger":[73,69,76,90,40,83,82],"naoya":[65,58,83,77,51,28,89],"nebula":[44,9,34,62,70,69,17],"nebulloid":[70,76,72,68,66,61,77],"nonbreath":[42,66,46,55,21,32,34],"nytrom":[35,11,15,20,73,62,28],"oblivion":[59,56,54,53,68,73,49],"obsidian":[71,83,77,81,40,67,75],"okinawa":[39,33,40,36,43,31,50],"owl":[42,42,55,35,17,34,67],"perfect_face":[60,15,76,67,84,70,46],"psyker":[72,70,81,72,62,57,90],"ragdoller":[41,77,58,9,35,37,28],"rainbowking":[35,64,62,7,27,41,11],"ranger":[29,10,12,12,80,40,22],"reaper":[76,73,76,83,55,83,87],"red_dragon_apocalypse":[51,39,40,56,59,47,68],"reguard":[37,61,30,24,41,44,21],"reinhard":[54,62,46,52,74,48,42],"rewinder":[41,38,46,45,12,59,45],"reze":[48,38,37,40,67,58,50],"saber":[71,81,58,81,84,50,71],"sacrifice":[43,69,66,68,10,21,23],"saitama":[51,35,41,50,74,49,57],"sans":[83,83,79,75,84,89,88],"saptipus":[52,56,67,66,17,22,85],"scout":[36,11,16,9,78,52,53],"shadow":[38,32,47,37,53,32,27],"sheep_eat_human":[40,33,21,22,72,56,34],"shield_counter":[43,30,25,27,65,65,43],"shironi":[68,48,64,68,88,62,76],"shockworld":[69,66,66,78,57,75,76],"slasher":[65,68,54,62,69,79,56],"soul_master":[35,28,32,28,50,34,36],"spiderman":[59,66,78,73,16,40,78],"storm":[43,29,49,52,34,42,51],"subaru":[40,23,24,47,62,29,55],"sukuna":[38,38,24,17,72,63,11],"tank":[40,85,47,30,20,37,24],"toji":[42,54,47,63,4,42,43],"tokyo_madness":[61,70,77,81,32,38,70],"toxic":[62,69,72,76,81,25,48],"trapper":[42,21,42,62,72,28,24],"trickster":[59,69,78,57,30,32,89],"vanguard":[52,51,34,34,90,70,35],"villain":[35,33,28,9,78,49,15],"void_worm":[61,69,74,78,15,43,86],"voltrix":[41,26,32,21,72,65,29],"warden":[62,79,71,73,53,77,22],"warigari":[41,35,59,27,33,68,26],"worms":[47,67,63,67,14,14,57],"yoin":[35,52,52,35,26,6,41],"yokai":[73,64,65,78,82,64,84],"yoon_suk_yeol":[73,83,82,88,42,76,68],"yoru":[35,27,32,19,49,62,21],"yuta":[40,42,42,39,26,34,56],"zeropang":[81,78,87,94,52,90,86]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":646,"aizo":644,"akani":648,"alea":648,"alphamale":640,"aoni":643,"artillery":649,"assassin":1243,"avantgarde":658,"bad_idol":647,"baldwin_iv":652,"bibimmyeon":641,"bruiser":655,"bunnyhop":642,"chaos_rand":648,"charger":657,"cheater":651,"chunram":653,"claude":649,"coco":648,"corrupted_toxic":651,"crashno":645,"death_creator":642,"death_deal":646,"denji":653,"despair":648,"dragunov":652,"eclipse":645,"ember":639,"erceus":651,"excusemesir":648,"frost":644,"full_rage":654,"gojo":647,"gojo_shibuya":642,"grabber":644,"greek_gifter":655,"grenadier":645,"guardian":647,"gundevil":650,"hakari":641,"higuruma":657,"hitman":648,"hunter":649,"indominus":652,"inferno":642,"infinity_detector":655,"jogo":651,"kimoi":650,"lane_devil":649,"leesin":646,"leesin_corrupted":655,"magma":647,"mahoraga":654,"makima":646,"marcus":657,"marionettist":647,"medic":645,"memory_patcher":644,"midorini":648,"mocobomb":646,"mogger":639,"naoya":650,"nebula":647,"nebulloid":650,"nonbreath":642,"nytrom":644,"oblivion":653,"obsidian":644,"okinawa":665,"owl":650,"perfect_face":648,"psyker":653,"ragdoller":646,"rainbowking":650,"ranger":1240,"reaper":647,"red_dragon_apocalypse":646,"reguard":645,"reinhard":652,"rewinder":645,"reze":640,"saber":648,"sacrifice":645,"saitama":650,"sans":649,"saptipus":646,"scout":650,"shadow":656,"sheep_eat_human":644,"shield_counter":652,"shironi":647,"shockworld":655,"slasher":1243,"soul_master":642,"spiderman":643,"storm":650,"subaru":642,"sukuna":640,"tank":1243,"toji":639,"tokyo_madness":647,"toxic":1242,"trapper":656,"trickster":650,"vanguard":651,"villain":644,"void_worm":650,"voltrix":644,"warden":653,"warigari":648,"worms":650,"yoin":646,"yokai":642,"yoon_suk_yeol":640,"yoru":646,"yuta":644,"zeropang":646}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
    (121, "V113 뒤 다시 잰 1대1 시뮬 39,709판 실측 (6개 모드)", {"avantgarde": "C", "chunram": "C", "denji": "C", "erceus": "B", "full_rage": "A", "higuruma": "C", "hitman": "C", "medic": "B", "mogger": "S", "oblivion": "A", "perfect_face": "A", "sheep_eat_human": "B", "shield_counter": "C", "subaru": "C", "sukuna": "B", "tank": "C", "yokai": "S", "yoru": "B"}),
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


