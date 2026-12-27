# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S": "bad_idol bunnyhop frost hakari midorini mogger nebulloid psyker reaper sans yokai yoon_suk_yeol zeropang",
    "A": "aizo aoni chaos_rand full_rage greek_gifter lane_devil marionettist naoya obsidian perfect_face saber shironi shockworld slasher tokyo_madness toxic warden",
    "B": "akani alea alphamale artillery baldwin_iv bibimmyeon bruiser charger chunram claude coco death_deal denji ember excusemesir gojo gojo_shibuya grenadier guardian higuruma hitman hunter indominus kimoi leesin leesin_corrupted marcus memory_patcher nebula oblivion ragdoller red_dragon_apocalypse reinhard reze sacrifice saitama saptipus sheep_eat_human spiderman storm toji trapper trickster vanguard void_worm warigari worms yuta",
    "C": "aizen assassin avantgarde cheater corrupted_toxic crashno death_creator despair dragunov eclipse erceus grabber gundevil inferno infinity_detector jogo magma mahoraga makima medic mocobomb nonbreath nytrom okinawa owl rainbowking ranger reguard rewinder scout shadow shield_counter soul_master subaru sukuna tank villain voltrix yoin yoru",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "death_deal nebulloid sans",
        "S": "bad_idol frost greek_gifter guardian indominus midorini mogger obsidian psyker ragdoller reaper saber sacrifice tank toxic warden yokai yoon_suk_yeol zeropang",
        "A": "baldwin_iv bibimmyeon chaos_rand charger claude hakari jogo kimoi lane_devil marionettist reinhard shockworld slasher spiderman tokyo_madness trickster void_worm worms",
        "B": "aizo alphamale aoni artillery bunnyhop cheater death_creator dragunov ember excusemesir full_rage gojo gojo_shibuya grenadier hitman hunter mahoraga makima marcus memory_patcher mocobomb naoya nonbreath oblivion owl rainbowking red_dragon_apocalypse reguard saptipus shironi toji vanguard yoin yuta",
        "C": "aizen alea avantgarde chunram coco crashno denji erceus grabber gundevil higuruma inferno infinity_detector leesin leesin_corrupted magma medic okinawa rewinder reze saitama shadow sheep_eat_human shield_counter soul_master storm subaru sukuna trapper villain voltrix warigari yoru",
        "D": "akani assassin bruiser corrupted_toxic despair eclipse nebula nytrom perfect_face ranger scout",
    },
    "gemgrab": {
        "S+": "bad_idol zeropang",
        "S": "bunnyhop death_deal frost gojo_shibuya greek_gifter hakari lane_devil mogger naoya nebulloid obsidian perfect_face psyker reaper sans spiderman tokyo_madness toxic trickster yokai yoon_suk_yeol",
        "A": "artillery chaos_rand guardian higuruma indominus kimoi marionettist saber sacrifice saptipus shironi shockworld void_worm warden worms",
        "B": "aizo alphamale aoni bibimmyeon cheater claude ember excusemesir full_rage gojo grenadier hitman hunter jogo leesin mahoraga marcus memory_patcher midorini mocobomb nebula oblivion owl ragdoller rainbowking reinhard rewinder saitama shadow slasher storm tank toji vanguard warigari yoin yuta",
        "C": "aizen alea assassin avantgarde baldwin_iv bruiser charger chunram coco crashno death_creator denji despair eclipse erceus grabber inferno leesin_corrupted makima medic nonbreath okinawa red_dragon_apocalypse reguard reze sheep_eat_human shield_counter soul_master subaru trapper villain voltrix yoru",
        "D": "akani corrupted_toxic dragunov gundevil infinity_detector magma nytrom ranger scout sukuna",
    },
    "hotzone": {
        "S+": "bad_idol lane_devil mogger yokai yoon_suk_yeol zeropang",
        "S": "chaos_rand frost greek_gifter hakari midorini naoya obsidian psyker reaper saber sans shironi shockworld tokyo_madness toxic warden",
        "A": "bruiser bunnyhop charger death_deal full_rage hunter kimoi leesin_corrupted nebula nebulloid perfect_face sacrifice saptipus slasher spiderman toji trapper void_worm worms",
        "B": "aizen aizo alphamale aoni artillery baldwin_iv bibimmyeon coco corrupted_toxic ember excusemesir gojo gojo_shibuya grenadier guardian higuruma indominus leesin mahoraga makima marcus marionettist memory_patcher nonbreath oblivion red_dragon_apocalypse reinhard rewinder saitama storm subaru trickster",
        "C": "akani alea avantgarde chunram claude death_creator denji eclipse erceus grabber hitman inferno infinity_detector jogo magma medic mocobomb nytrom okinawa owl reguard reze shadow sheep_eat_human shield_counter soul_master tank vanguard warigari yoin yuta",
        "D": "assassin cheater crashno despair dragunov gundevil ragdoller rainbowking ranger scout sukuna villain voltrix yoru",
    },
    "heist": {
        "S+": "aoni bunnyhop gundevil leesin_corrupted shironi vanguard yokai",
        "S": "aizo akani bruiser charger corrupted_toxic full_rage guardian leesin midorini nytrom perfect_face saber saitama sans scout toxic trapper villain",
        "A": "alea assassin avantgarde eclipse gojo_shibuya hakari magma marionettist medic nebula nebulloid oblivion psyker ranger reaper reinhard reze sheep_eat_human shockworld slasher subaru sukuna voltrix",
        "B": "alphamale artillery bad_idol baldwin_iv chaos_rand chunram crashno denji erceus frost gojo grenadier inferno makima mogger naoya obsidian red_dragon_apocalypse shadow shield_counter soul_master warden yoon_suk_yeol yoru zeropang",
        "C": "aizen bibimmyeon claude coco death_creator despair dragunov ember excusemesir grabber hitman infinity_detector kimoi marcus memory_patcher mocobomb okinawa ragdoller reguard storm tokyo_madness trickster warigari yoin yuta",
        "D": "cheater death_deal greek_gifter higuruma hunter indominus jogo lane_devil mahoraga nonbreath owl rainbowking rewinder sacrifice saptipus spiderman tank toji void_worm worms",
    },
    "boss": {
        "S+": "alphamale full_rage midorini mogger reaper sans zeropang",
        "S": "aoni bad_idol bunnyhop frost hakari lane_devil marionettist nebulloid obsidian shockworld slasher warden yoon_suk_yeol",
        "A": "aizo assassin bruiser denji dragunov erceus greek_gifter gundevil infinity_detector nebula nytrom oblivion perfect_face psyker shironi vanguard warigari yokai yoru",
        "B": "alea artillery avantgarde baldwin_iv bibimmyeon chaos_rand charger chunram claude corrupted_toxic death_deal despair excusemesir gojo grabber grenadier guardian hitman hunter indominus magma marcus red_dragon_apocalypse reinhard rewinder reze saber saitama scout sheep_eat_human shield_counter storm sukuna toji villain voltrix",
        "C": "akani coco crashno death_creator eclipse ember gojo_shibuya inferno jogo kimoi leesin leesin_corrupted mahoraga makima medic memory_patcher naoya nonbreath okinawa owl ragdoller rainbowking ranger reguard saptipus shadow soul_master spiderman subaru tank tokyo_madness toxic trapper trickster void_worm yuta",
        "D": "aizen cheater higuruma mocobomb sacrifice worms yoin",
    },
    "yujunball": {
        "S+": "bad_idol bunnyhop midorini mogger naoya psyker reaper sans saptipus trickster yokai zeropang",
        "S": "aizo chaos_rand coco excusemesir frost hakari lane_devil marionettist nebulloid obsidian shironi shockworld spiderman void_worm",
        "A": "akani bibimmyeon full_rage gojo_shibuya greek_gifter higuruma hunter kimoi leesin_corrupted owl red_dragon_apocalypse saber slasher tokyo_madness yoon_suk_yeol",
        "B": "aizen alea aoni baldwin_iv bruiser charger chunram death_deal ember gojo indominus inferno leesin marcus medic memory_patcher oblivion okinawa perfect_face reinhard rewinder reze saitama scout shield_counter storm subaru toji toxic worms yoin yuta",
        "C": "alphamale artillery assassin cheater claude crashno denji despair eclipse erceus grabber grenadier hitman infinity_detector makima nonbreath nytrom ragdoller sacrifice shadow sheep_eat_human soul_master tank trapper vanguard voltrix warden warigari",
        "D": "avantgarde corrupted_toxic death_creator dragunov guardian gundevil jogo magma mahoraga mocobomb nebula rainbowking ranger reguard sukuna villain yoru",
    },
}
_TL_STATS = {"aizen":[31,26,22,43,23,19,55],"aizo":[66,56,58,56,80,66,79],"akani":[41,12,21,39,79,26,65],"alea":[45,28,39,28,66,59,53],"alphamale":[55,59,49,54,53,88,26],"aoni":[61,54,42,51,87,77,57],"artillery":[47,42,64,57,51,47,23],"assassin":[35,17,29,16,68,60,23],"avantgarde":[39,33,28,40,62,52,20],"bad_idol":[83,85,87,91,58,85,92],"baldwin_iv":[52,61,38,56,53,56,49],"bibimmyeon":[53,62,49,60,23,54,72],"bruiser":[53,19,39,64,81,72,43],"bunnyhop":[76,58,78,70,87,76,85],"chaos_rand":[66,68,74,85,40,49,82],"charger":[58,70,36,67,81,49,46],"cheater":[28,53,50,18,5,11,30],"chunram":[41,37,31,27,49,44,54],"claude":[42,64,49,35,33,45,29],"coco":[42,30,36,46,39,23,78],"corrupted_toxic":[36,5,18,45,82,46,20],"crashno":[28,25,28,7,56,24,31],"death_creator":[30,42,32,28,28,30,21],"death_deal":[55,86,74,66,8,44,54],"denji":[42,37,29,38,57,60,29],"despair":[32,20,26,21,34,55,36],"dragunov":[31,50,17,17,31,70,4],"eclipse":[33,20,33,26,63,27,27],"ember":[42,54,48,48,26,31,42],"erceus":[40,25,39,27,56,63,27],"excusemesir":[51,52,51,55,27,43,78],"frost":[77,80,80,84,54,85,80],"full_rage":[66,54,43,64,80,90,66],"gojo":[51,55,44,40,58,56,52],"gojo_shibuya":[57,53,80,42,63,32,72],"grabber":[35,31,34,38,30,43,36],"greek_gifter":[64,82,79,83,9,64,66],"grenadier":[45,53,52,46,41,43,36],"guardian":[57,83,63,58,78,43,18],"gundevil":[37,29,18,22,86,64,6],"hakari":[77,70,83,77,72,75,84],"higuruma":[41,39,61,50,4,17,73],"hitman":[40,48,48,30,32,41,40],"hunter":[48,52,57,60,15,40,63],"indominus":[54,80,64,53,16,48,60],"inferno":[37,36,37,24,44,38,43],"infinity_detector":[34,24,21,34,29,66,30],"jogo":[39,64,55,39,20,36,20],"kimoi":[55,68,67,64,28,34,70],"lane_devil":[68,72,76,86,14,79,80],"leesin":[49,35,42,49,84,31,53],"leesin_corrupted":[53,29,38,63,93,23,69],"magma":[37,37,22,33,69,48,14],"mahoraga":[34,57,42,55,7,30,14],"makima":[36,47,31,42,46,24,28],"marcus":[49,53,51,60,24,45,59],"marionettist":[69,65,72,53,72,77,77],"medic":[36,24,25,31,60,33,40],"memory_patcher":[40,41,51,50,23,27,51],"midorini":[78,83,55,76,78,92,87],"mocobomb":[31,43,42,37,25,15,20],"mogger":[81,80,84,94,49,90,87],"naoya":[63,53,81,76,50,29,87],"nebula":[47,10,41,72,73,69,17],"nebulloid":[78,85,78,73,73,78,82],"nonbreath":[37,56,39,51,18,28,29],"nytrom":[38,13,18,25,78,66,28],"oblivion":[59,54,58,54,69,72,46],"obsidian":[74,85,75,83,44,75,80],"okinawa":[36,30,40,33,37,26,49],"owl":[38,41,46,35,14,27,67],"perfect_face":[61,15,76,68,84,69,54],"psyker":[78,78,83,77,74,68,90],"ragdoller":[40,75,58,7,37,37,27],"rainbowking":[30,54,54,5,21,38,10],"ranger":[25,7,10,10,71,36,15],"reaper":[81,78,82,85,66,86,90],"red_dragon_apocalypse":[49,41,40,53,57,42,62],"reguard":[34,56,30,23,39,37,19],"reinhard":[56,62,51,56,73,52,42],"rewinder":[40,35,46,45,11,56,44],"reze":[44,35,34,34,61,51,45],"saber":[71,79,61,79,84,50,70],"sacrifice":[43,75,62,64,9,21,25],"saitama":[55,38,48,53,77,53,58],"sans":[84,85,82,78,84,89,88],"saptipus":[54,60,71,68,16,23,87],"scout":[38,12,15,11,81,51,55],"shadow":[32,25,43,32,46,22,24],"sheep_eat_human":[41,32,27,26,73,56,32],"shield_counter":[39,33,23,24,59,52,42],"shironi":[73,54,70,75,89,69,79],"shockworld":[73,70,72,79,61,78,80],"slasher":[67,70,58,63,70,78,60],"soul_master":[33,27,29,30,45,30,35],"spiderman":[60,67,82,73,19,39,79],"storm":[43,31,44,52,34,47,53],"subaru":[39,24,22,42,60,33,54],"sukuna":[36,36,22,17,71,58,10],"tank":[39,83,44,30,21,35,23],"toji":[45,57,47,65,5,48,46],"tokyo_madness":[61,71,75,81,31,40,71],"toxic":[70,79,84,84,83,30,59],"trapper":[44,23,40,64,74,29,32],"trickster":[60,66,80,60,33,32,88],"vanguard":[55,55,41,36,91,71,38],"villain":[33,29,22,8,76,45,16],"void_worm":[56,62,71,71,15,36,82],"voltrix":[40,26,31,22,71,58,30],"warden":[62,79,71,74,49,75,24],"warigari":[41,38,60,25,30,70,25],"worms":[48,65,66,66,16,17,57],"yoin":[35,52,46,36,27,7,41],"yokai":[82,76,76,88,89,74,88],"yoon_suk_yeol":[74,83,81,87,47,79,70],"yoru":[34,27,29,20,45,61,22],"yuta":[40,43,46,38,26,31,58],"zeropang":[82,83,87,94,53,91,87]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":976,"aizo":338,"akani":348,"alea":368,"alphamale":361,"aoni":368,"artillery":359,"assassin":996,"avantgarde":351,"bad_idol":929,"baldwin_iv":1029,"bibimmyeon":347,"bruiser":363,"bunnyhop":364,"chaos_rand":396,"charger":381,"cheater":977,"chunram":990,"claude":364,"coco":351,"corrupted_toxic":1019,"crashno":1015,"death_creator":974,"death_deal":324,"denji":953,"despair":1017,"dragunov":946,"eclipse":954,"ember":343,"erceus":981,"excusemesir":330,"frost":365,"full_rage":348,"gojo":384,"gojo_shibuya":343,"grabber":366,"greek_gifter":348,"grenadier":933,"guardian":336,"gundevil":1039,"hakari":359,"higuruma":1034,"hitman":962,"hunter":392,"indominus":354,"inferno":971,"infinity_detector":982,"jogo":337,"kimoi":356,"lane_devil":345,"leesin":380,"leesin_corrupted":351,"magma":929,"mahoraga":967,"makima":354,"marcus":350,"marionettist":358,"medic":357,"memory_patcher":384,"midorini":963,"mocobomb":975,"mogger":957,"naoya":358,"nebula":359,"nebulloid":939,"nonbreath":973,"nytrom":935,"oblivion":346,"obsidian":371,"okinawa":994,"owl":361,"perfect_face":342,"psyker":942,"ragdoller":382,"rainbowking":927,"ranger":995,"reaper":984,"red_dragon_apocalypse":339,"reguard":959,"reinhard":366,"rewinder":949,"reze":350,"saber":369,"sacrifice":368,"saitama":324,"sans":724,"saptipus":335,"scout":328,"shadow":954,"sheep_eat_human":973,"shield_counter":334,"shironi":365,"shockworld":330,"slasher":336,"soul_master":989,"spiderman":349,"storm":375,"subaru":1013,"sukuna":392,"tank":981,"toji":358,"tokyo_madness":364,"toxic":352,"trapper":376,"trickster":339,"vanguard":362,"villain":964,"void_worm":351,"voltrix":932,"warden":339,"warigari":325,"worms":371,"yoin":953,"yokai":363,"yoon_suk_yeol":968,"yoru":974,"yuta":977,"zeropang":951}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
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


