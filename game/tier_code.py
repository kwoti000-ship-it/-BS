# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "bad_idol sans zeropang",
    "S": "frost hakari midorini mogger nebulloid obsidian psyker reaper shockworld yokai yoon_suk_yeol",
    "A": "aizo aoni bunnyhop chaos_rand full_rage gojo_shibuya greek_gifter kimoi lane_devil marionettist naoya oblivion perfect_face saber shironi slasher spiderman tokyo_madness toxic trickster warden",
    "B": "akani alea alphamale artillery avantgarde bibimmyeon bruiser charger chunram claude coco death_deal denji ember excusemesir gojo grabber guardian hunter indominus jogo leesin leesin_corrupted magma makima marcus medic memory_patcher nebula nonbreath owl ragdoller red_dragon_apocalypse reinhard reze sacrifice saitama saptipus scout shield_counter storm sukuna toji trapper vanguard void_worm warigari worms",
    "C": "aizen assassin baldwin_iv cheater corrupted_toxic crashno death_creator despair dragunov eclipse erceus grenadier gundevil higuruma hitman inferno infinity_detector mahoraga mocobomb nytrom okinawa rainbowking reguard rewinder sheep_eat_human soul_master subaru tank villain voltrix yoin yoru yuta",
    "D": "ranger shadow",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol midorini nebulloid obsidian sans yoon_suk_yeol zeropang",
        "S": "death_deal frost greek_gifter guardian indominus kimoi lane_devil mogger psyker ragdoller reaper saber shockworld tank trickster warden",
        "A": "alphamale bibimmyeon chaos_rand charger claude hakari jogo marionettist reinhard sacrifice slasher spiderman tokyo_madness toxic void_worm worms yokai",
        "B": "aizo aoni artillery baldwin_iv bunnyhop cheater chunram death_creator dragunov ember excusemesir full_rage gojo gojo_shibuya grabber grenadier hitman hunter leesin magma mahoraga makima marcus memory_patcher naoya nonbreath oblivion owl rainbowking red_dragon_apocalypse reguard saptipus shironi sukuna toji vanguard warigari yoin",
        "C": "alea avantgarde coco crashno denji despair higuruma inferno leesin_corrupted medic mocobomb rewinder reze saitama sheep_eat_human shield_counter soul_master storm trapper voltrix yoru yuta",
        "D": "aizen akani assassin bruiser corrupted_toxic eclipse erceus gundevil infinity_detector nebula nytrom okinawa perfect_face ranger scout shadow subaru villain",
    },
    "gemgrab": {
        "S+": "bad_idol gojo_shibuya hakari mogger psyker reaper yoon_suk_yeol zeropang",
        "S": "frost greek_gifter indominus naoya nebulloid obsidian perfect_face sans shockworld spiderman tokyo_madness toxic trickster yokai",
        "A": "aizo artillery bunnyhop chaos_rand death_deal guardian kimoi lane_devil marionettist sacrifice saptipus shironi void_worm warden worms",
        "B": "alphamale bibimmyeon bruiser charger claude coco death_creator ember excusemesir full_rage gojo grabber higuruma hitman hunter inferno jogo leesin leesin_corrupted makima marcus memory_patcher midorini nonbreath oblivion owl ragdoller rainbowking red_dragon_apocalypse reinhard rewinder reze saber saitama slasher storm toji trapper warigari yoin",
        "C": "akani alea aoni assassin avantgarde cheater chunram corrupted_toxic crashno denji despair eclipse erceus grenadier magma mahoraga medic mocobomb nebula okinawa scout shadow shield_counter soul_master sukuna tank vanguard voltrix yoru yuta",
        "D": "aizen baldwin_iv dragunov gundevil infinity_detector nytrom ranger reguard sheep_eat_human subaru villain",
    },
    "hotzone": {
        "S+": "bad_idol chaos_rand mogger obsidian reaper yoon_suk_yeol zeropang",
        "S": "frost greek_gifter hakari lane_devil midorini nebulloid psyker saber sans shironi shockworld spiderman tokyo_madness toxic void_worm warden yokai",
        "A": "artillery bruiser bunnyhop charger death_deal guardian hunter kimoi leesin_corrupted marcus naoya oblivion perfect_face sacrifice saptipus toji trapper trickster worms",
        "B": "aizo akani alphamale aoni avantgarde bibimmyeon coco corrupted_toxic death_creator ember excusemesir full_rage gojo gojo_shibuya grabber indominus leesin mahoraga makima marionettist memory_patcher nebula nonbreath owl red_dragon_apocalypse reinhard rewinder reze saitama slasher storm vanguard",
        "C": "aizen alea baldwin_iv chunram claude denji despair grenadier higuruma hitman inferno infinity_detector jogo magma medic mocobomb okinawa shield_counter soul_master subaru sukuna tank voltrix warigari yoin yuta",
        "D": "assassin cheater crashno dragunov eclipse erceus gundevil nytrom ragdoller rainbowking ranger reguard scout shadow sheep_eat_human villain yoru",
    },
    "heist": {
        "S+": "aoni bunnyhop charger leesin leesin_corrupted midorini perfect_face shironi toxic vanguard yokai",
        "S": "aizo akani bruiser corrupted_toxic full_rage guardian gundevil nebulloid psyker saber saitama sans scout sukuna",
        "A": "alea assassin avantgarde bad_idol gojo_shibuya hakari magma marionettist medic nebula nytrom oblivion ranger reaper reinhard reze sheep_eat_human shield_counter shockworld slasher trapper villain voltrix zeropang",
        "B": "alphamale artillery baldwin_iv chaos_rand chunram crashno denji eclipse erceus frost gojo inferno makima mogger naoya obsidian red_dragon_apocalypse soul_master subaru warden yoon_suk_yeol yoru",
        "C": "bibimmyeon claude coco death_creator despair dragunov ember excusemesir grabber grenadier hitman infinity_detector jogo kimoi okinawa ragdoller rainbowking reguard shadow storm tokyo_madness trickster warigari yoin yuta",
        "D": "aizen cheater death_deal greek_gifter higuruma hunter indominus lane_devil mahoraga marcus memory_patcher mocobomb nonbreath owl rewinder sacrifice saptipus spiderman tank toji void_worm worms",
    },
    "boss": {
        "S+": "alphamale bad_idol midorini mogger reaper sans yoon_suk_yeol zeropang",
        "S": "aoni bruiser bunnyhop frost full_rage hakari lane_devil marionettist nebulloid oblivion shockworld slasher warden yokai",
        "A": "aizo denji dragunov erceus greek_gifter infinity_detector nebula obsidian perfect_face psyker scout shironi sukuna vanguard warigari",
        "B": "alea artillery avantgarde bibimmyeon charger claude corrupted_toxic death_deal despair ember excusemesir gojo grabber gundevil hitman hunter indominus jogo kimoi leesin magma marcus medic nonbreath nytrom ragdoller red_dragon_apocalypse reinhard rewinder reze saber saitama sheep_eat_human shield_counter spiderman storm toji villain void_worm voltrix yoru",
        "C": "akani assassin baldwin_iv chaos_rand chunram coco crashno death_creator eclipse gojo_shibuya grenadier guardian inferno leesin_corrupted mahoraga makima memory_patcher naoya owl rainbowking ranger reguard sacrifice saptipus soul_master tank tokyo_madness toxic trapper trickster yuta",
        "D": "aizen cheater higuruma mocobomb okinawa shadow subaru worms yoin",
    },
    "yujunball": {
        "S+": "bad_idol bunnyhop hakari midorini mogger naoya psyker reaper sans trickster yokai zeropang",
        "S": "aizo chaos_rand coco excusemesir frost lane_devil nebulloid obsidian saptipus shironi shockworld spiderman tokyo_madness void_worm yoon_suk_yeol",
        "A": "akani bibimmyeon full_rage gojo_shibuya greek_gifter higuruma hunter indominus kimoi leesin_corrupted marcus marionettist memory_patcher owl perfect_face red_dragon_apocalypse saber slasher",
        "B": "aizen alea aoni bruiser charger chunram death_deal ember gojo grabber inferno leesin medic oblivion okinawa reinhard rewinder reze saitama scout shield_counter storm subaru toji toxic vanguard worms yuta",
        "C": "alphamale artillery avantgarde baldwin_iv cheater claude corrupted_toxic crashno death_creator denji despair guardian hitman jogo makima nonbreath nytrom ragdoller sacrifice soul_master tank trapper voltrix warden warigari yoin",
        "D": "assassin dragunov eclipse erceus grenadier gundevil infinity_detector magma mahoraga mocobomb nebula rainbowking ranger reguard shadow sheep_eat_human sukuna villain yoru",
    },
}
_TL_STATS = {"aizen":[24,19,18,29,21,13,45],"aizo":[67,50,61,56,79,74,80],"akani":[43,16,22,43,82,28,65],"alea":[47,31,39,29,70,60,52],"alphamale":[55,64,46,51,54,87,30],"aoni":[61,49,39,59,88,76,55],"artillery":[52,46,71,64,50,51,29],"assassin":[28,16,22,10,65,38,20],"avantgarde":[44,37,35,46,63,54,28],"bad_idol":[87,87,93,93,66,90,93],"baldwin_iv":[33,40,16,34,46,37,23],"bibimmyeon":[54,64,56,53,24,52,72],"bruiser":[57,21,50,69,80,77,43],"bunnyhop":[73,49,72,71,85,75,85],"chaos_rand":[65,69,72,85,43,40,84],"charger":[59,67,44,69,86,41,49],"cheater":[23,49,37,13,3,11,22],"chunram":[41,40,38,28,49,40,54],"claude":[45,62,56,39,38,44,31],"coco":[46,36,48,50,39,24,77],"corrupted_toxic":[37,4,26,46,76,44,28],"crashno":[29,24,33,12,45,25,34],"death_creator":[38,49,43,43,26,34,31],"death_deal":[53,82,74,65,6,41,52],"denji":[41,33,35,36,54,61,30],"despair":[33,28,27,24,37,51,32],"dragunov":[29,51,13,14,29,61,7],"eclipse":[28,15,26,19,58,28,20],"ember":[45,45,53,53,31,41,49],"erceus":[32,22,27,17,49,63,14],"excusemesir":[53,56,58,50,27,49,75],"frost":[77,83,78,85,53,81,82],"full_rage":[63,49,46,57,77,84,65],"gojo":[52,60,46,41,59,51,56],"gojo_shibuya":[60,57,85,51,63,34,71],"grabber":[44,48,45,46,32,46,45],"greek_gifter":[65,85,80,81,10,65,68],"grenadier":[30,40,35,27,31,36,13],"guardian":[60,85,63,66,80,40,26],"gundevil":[30,15,9,17,78,56,4],"hakari":[79,74,86,81,72,79,85],"higuruma":[32,34,42,36,3,18,62],"hitman":[37,46,49,27,35,40,25],"hunter":[50,59,60,62,16,42,62],"indominus":[58,82,75,55,19,51,64],"inferno":[39,37,41,26,49,38,45],"infinity_detector":[29,17,17,29,33,62,17],"jogo":[42,65,54,39,26,42,26],"kimoi":[60,76,72,71,30,44,68],"lane_devil":[67,75,74,82,12,80,82],"leesin":[55,42,45,54,86,44,58],"leesin_corrupted":[54,31,42,67,93,22,70],"magma":[41,45,24,38,68,56,14],"mahoraga":[34,56,37,57,5,30,16],"makima":[44,57,43,53,49,26,35],"marcus":[51,51,54,65,21,50,62],"marionettist":[68,62,72,55,70,77,72],"medic":[43,36,31,38,67,40,47],"memory_patcher":[44,46,54,54,20,32,60],"midorini":[81,86,59,77,86,92,89],"mocobomb":[23,29,37,28,16,15,13],"mogger":[81,82,86,93,49,87,90],"naoya":[62,56,80,71,54,26,87],"nebula":[43,10,37,59,70,65,19],"nebulloid":[82,90,84,76,79,78,82],"nonbreath":[41,51,45,54,20,42,32],"nytrom":[34,15,16,15,70,57,29],"oblivion":[62,54,54,60,71,77,54],"obsidian":[75,85,78,87,48,71,78],"okinawa":[29,19,32,28,33,19,44],"owl":[42,44,51,41,18,33,66],"perfect_face":[63,21,75,67,85,65,66],"psyker":[83,79,90,84,82,71,93],"ragdoller":[44,78,60,13,38,46,33],"rainbowking":[27,48,48,5,23,29,11],"ranger":[17,4,6,3,62,24,2],"reaper":[85,82,89,89,70,89,91],"red_dragon_apocalypse":[55,46,46,60,58,54,66],"reguard":[24,43,13,17,29,33,10],"reinhard":[56,62,55,54,69,50,48],"rewinder":[37,31,41,45,12,55,40],"reze":[48,37,42,41,64,51,51],"saber":[71,83,56,80,83,55,71],"sacrifice":[47,73,66,69,13,27,34],"saitama":[56,38,46,60,80,57,58],"sans":[87,91,83,80,83,95,91],"saptipus":[51,58,68,61,16,23,82],"scout":[42,15,26,14,82,61,55],"shadow":[20,13,27,16,29,19,15],"sheep_eat_human":[30,24,11,18,63,44,22],"shield_counter":[44,33,32,35,63,57,45],"shironi":[71,50,63,76,92,68,78],"shockworld":[75,74,77,78,65,78,80],"slasher":[66,66,54,58,73,84,61],"soul_master":[32,28,25,26,41,34,36],"spiderman":[63,69,84,76,19,47,80],"storm":[44,31,47,53,33,43,55],"subaru":[28,13,12,33,54,17,41],"sukuna":[44,44,32,26,79,63,18],"tank":[36,76,39,27,19,28,24],"toji":[45,54,51,63,5,49,49],"tokyo_madness":[62,72,74,80,29,37,77],"toxic":[68,74,76,79,89,30,58],"trapper":[46,27,46,62,74,35,32],"trickster":[63,77,79,63,36,36,89],"vanguard":[56,60,35,41,92,68,41],"villain":[29,20,18,11,70,40,12],"void_worm":[59,71,69,75,15,41,81],"voltrix":[40,25,30,25,70,55,32],"warden":[65,83,64,75,56,75,38],"warigari":[45,41,53,34,38,72,31],"worms":[47,69,62,63,16,17,57],"yoin":[33,49,48,34,23,6,35],"yokai":[80,71,74,83,88,76,89],"yoon_suk_yeol":[81,87,92,91,55,86,78],"yoru":[28,23,26,12,40,51,14],"yuta":[32,38,31,29,23,26,46],"zeropang":[89,89,93,97,63,95,95]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":878,"aizo":876,"akani":886,"alea":831,"alphamale":842,"aoni":847,"artillery":833,"assassin":809,"avantgarde":850,"bad_idol":853,"baldwin_iv":834,"bibimmyeon":851,"bruiser":834,"bunnyhop":810,"chaos_rand":821,"charger":828,"cheater":850,"chunram":866,"claude":828,"coco":859,"corrupted_toxic":840,"crashno":794,"death_creator":846,"death_deal":837,"denji":848,"despair":847,"dragunov":814,"eclipse":825,"ember":867,"erceus":863,"excusemesir":846,"frost":828,"full_rage":838,"gojo":836,"gojo_shibuya":871,"grabber":837,"greek_gifter":802,"grenadier":862,"guardian":819,"gundevil":835,"hakari":831,"higuruma":853,"hitman":809,"hunter":790,"indominus":850,"inferno":823,"infinity_detector":807,"jogo":885,"kimoi":845,"lane_devil":864,"leesin":838,"leesin_corrupted":855,"magma":839,"mahoraga":858,"makima":829,"marcus":901,"marionettist":817,"medic":836,"memory_patcher":837,"midorini":867,"mocobomb":833,"mogger":858,"naoya":882,"nebula":826,"nebulloid":835,"nonbreath":841,"nytrom":836,"oblivion":826,"obsidian":850,"okinawa":868,"owl":861,"perfect_face":861,"psyker":844,"ragdoller":877,"rainbowking":822,"ranger":825,"reaper":854,"red_dragon_apocalypse":838,"reguard":857,"reinhard":839,"rewinder":868,"reze":836,"saber":880,"sacrifice":823,"saitama":834,"sans":818,"saptipus":827,"scout":869,"shadow":827,"sheep_eat_human":802,"shield_counter":834,"shironi":849,"shockworld":811,"slasher":855,"soul_master":853,"spiderman":845,"storm":863,"subaru":854,"sukuna":847,"tank":829,"toji":794,"tokyo_madness":825,"toxic":855,"trapper":846,"trickster":834,"vanguard":814,"villain":826,"void_worm":853,"voltrix":820,"warden":811,"warigari":819,"worms":839,"yoin":843,"yokai":823,"yoon_suk_yeol":843,"yoru":818,"yuta":877,"zeropang":842}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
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


