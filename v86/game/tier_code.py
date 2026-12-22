# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "bad_idol midorini nebulloid psyker reaper sans shironi shockworld trickster zeropang",
    "S": "aoni hakari marionettist mogger nebula obsidian saber toxic trapper yokai yoon_suk_yeol",
    "A": "aizo alphamale bunnyhop chaos_rand charger death_deal frost full_rage greek_gifter guardian lane_devil oblivion perfect_face reinhard slasher spiderman tokyo_madness vanguard warden warigari",
    "B": "akani alea artillery avantgarde bibimmyeon bruiser claude denji erceus excusemesir gojo gojo_shibuya indominus leesin leesin_corrupted magma makima marcus medic memory_patcher naoya red_dragon_apocalypse saitama saptipus scout storm sukuna tank void_worm voltrix",
    "C": "assassin baldwin_iv cheater chunram coco corrupted_toxic dragunov eclipse ember grabber grenadier inferno infinity_detector jogo mahoraga mocobomb nonbreath nytrom ragdoller rainbowking ranger rewinder reze sheep_eat_human shield_counter soul_master subaru toji villain yoru",
    "D": "aizen crashno death_creator despair gundevil higuruma hitman okinawa reguard sacrifice shadow yoin yuta",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol chaos_rand death_deal greek_gifter guardian midorini nebulloid obsidian reaper saber sans shockworld spiderman tank tokyo_madness trickster warden zeropang",
        "S": "alphamale aoni charger cheater claude frost hakari lane_devil marionettist mogger psyker ragdoller shironi toxic warigari yokai yoon_suk_yeol",
        "A": "bibimmyeon gojo indominus makima nonbreath oblivion reinhard slasher vanguard void_worm",
        "B": "aizo bunnyhop dragunov excusemesir full_rage gojo_shibuya grenadier jogo magma mahoraga marcus memory_patcher mocobomb naoya nebula rainbowking red_dragon_apocalypse saitama saptipus storm sukuna toji trapper",
        "C": "alea artillery avantgarde baldwin_iv denji ember erceus grabber inferno leesin leesin_corrupted medic perfect_face reguard rewinder shield_counter soul_master voltrix yoru",
        "D": "aizen akani assassin bruiser chunram coco corrupted_toxic crashno death_creator despair eclipse gundevil higuruma hitman infinity_detector nytrom okinawa ranger reze sacrifice scout shadow sheep_eat_human subaru villain yoin yuta",
    },
    "gemgrab": {
        "S+": "bad_idol chaos_rand death_deal hakari lane_devil nebulloid obsidian perfect_face psyker reaper sans shironi shockworld toxic trapper trickster yoon_suk_yeol zeropang",
        "S": "bunnyhop frost gojo_shibuya greek_gifter midorini mogger naoya spiderman tokyo_madness warigari yokai",
        "A": "alphamale bibimmyeon cheater excusemesir gojo guardian indominus marcus marionettist nebula oblivion saber saptipus storm void_worm warden",
        "B": "aizo alea aoni artillery charger claude full_rage grenadier leesin_corrupted makima memory_patcher nonbreath ragdoller red_dragon_apocalypse reinhard rewinder saitama slasher tank toji vanguard",
        "C": "akani avantgarde bruiser coco crashno denji ember erceus grabber inferno jogo leesin magma mahoraga medic mocobomb rainbowking reze soul_master sukuna voltrix yuta",
        "D": "aizen assassin baldwin_iv chunram corrupted_toxic death_creator despair dragunov eclipse gundevil higuruma hitman infinity_detector nytrom okinawa ranger reguard sacrifice scout shadow sheep_eat_human shield_counter subaru villain yoin yoru",
    },
    "hotzone": {
        "S+": "bad_idol chaos_rand frost greek_gifter lane_devil leesin_corrupted midorini mogger nebula obsidian psyker reaper saber sans shironi shockworld spiderman tokyo_madness toxic trapper trickster yokai yoon_suk_yeol zeropang",
        "S": "artillery death_deal ember hakari nebulloid perfect_face storm void_worm",
        "A": "alphamale aoni bibimmyeon bruiser bunnyhop charger excusemesir guardian marcus naoya oblivion saptipus slasher warden",
        "B": "aizo akani avantgarde corrupted_toxic denji full_rage gojo gojo_shibuya grabber indominus magma mahoraga makima marionettist memory_patcher nonbreath red_dragon_apocalypse reinhard rewinder saitama toji vanguard warigari",
        "C": "aizen alea baldwin_iv chunram claude coco grenadier inferno jogo leesin medic reze shadow shield_counter subaru sukuna tank",
        "D": "assassin cheater crashno death_creator despair dragunov eclipse erceus gundevil higuruma hitman infinity_detector mocobomb nytrom okinawa ragdoller rainbowking ranger reguard sacrifice scout sheep_eat_human soul_master villain voltrix yoin yoru yuta",
    },
    "heist": {
        "S+": "aizo akani alea aoni bruiser bunnyhop charger full_rage guardian hakari leesin leesin_corrupted marionettist midorini nebula nebulloid nytrom perfect_face psyker ranger reaper reinhard saber saitama sans scout shironi slasher sukuna toxic trapper vanguard villain voltrix yokai zeropang",
        "S": "avantgarde eclipse magma medic shockworld",
        "A": "alphamale assassin chunram denji gojo gojo_shibuya oblivion sheep_eat_human subaru trickster",
        "B": "bad_idol baldwin_iv erceus inferno makima mogger naoya red_dragon_apocalypse reze shield_counter yoon_suk_yeol yoru",
        "C": "artillery chaos_rand claude coco corrupted_toxic crashno despair frost indominus obsidian okinawa ragdoller soul_master warden",
        "D": "aizen bibimmyeon cheater death_creator death_deal dragunov ember excusemesir grabber greek_gifter grenadier gundevil higuruma hitman infinity_detector jogo lane_devil mahoraga marcus memory_patcher mocobomb nonbreath rainbowking reguard rewinder sacrifice saptipus shadow spiderman storm tank toji tokyo_madness void_worm warigari yoin yuta",
    },
    "boss": {
        "S+": "alphamale aoni bad_idol full_rage midorini mogger nebula reaper sans warigari zeropang",
        "S": "bruiser bunnyhop hakari lane_devil marionettist nebulloid obsidian psyker shironi shockworld slasher",
        "A": "aizo alea denji dragunov erceus frost nytrom oblivion perfect_face scout sukuna trickster vanguard voltrix warden yokai yoon_suk_yeol",
        "B": "avantgarde bibimmyeon chaos_rand chunram claude corrupted_toxic death_deal despair excusemesir gojo grabber greek_gifter guardian infinity_detector magma marcus red_dragon_apocalypse reinhard rewinder saber saitama shield_counter storm tokyo_madness trapper yoru",
        "C": "akani artillery assassin charger crashno eclipse ember gojo_shibuya grenadier gundevil hitman indominus inferno leesin leesin_corrupted makima medic memory_patcher nonbreath okinawa ragdoller rainbowking ranger reguard reze saptipus sheep_eat_human soul_master spiderman subaru tank toxic villain void_worm yuta",
        "D": "aizen baldwin_iv cheater coco death_creator higuruma jogo mahoraga mocobomb naoya sacrifice shadow toji yoin",
    },
}
_TL_STATS = {"aizen":[19,18,16,37,8,16],"aizo":[64,48,57,47,96,71],"akani":[42,12,27,49,94,27],"alea":[52,37,44,28,87,67],"alphamale":[74,75,68,67,71,89],"aoni":[78,77,59,67,99,88],"artillery":[47,39,52,79,39,26],"assassin":[26,6,13,4,73,37],"avantgarde":[49,34,38,44,79,48],"bad_idol":[86,93,95,96,58,86],"baldwin_iv":[27,33,12,27,45,20],"bibimmyeon":[55,70,71,66,9,58],"bruiser":[58,17,37,65,94,76],"bunnyhop":[73,54,75,63,93,78],"chaos_rand":[71,87,87,96,39,46],"charger":[64,74,57,64,95,30],"cheater":[34,81,63,16,0,11],"chunram":[34,20,13,25,68,43],"claude":[47,74,57,36,24,44],"coco":[25,20,31,37,23,13],"corrupted_toxic":[29,1,13,51,36,44],"crashno":[22,20,24,2,38,25],"death_creator":[11,14,7,7,6,20],"death_deal":[63,95,92,81,0,44],"denji":[50,34,31,46,68,70],"despair":[18,8,11,6,23,43],"dragunov":[31,40,14,7,22,72],"eclipse":[29,12,20,12,77,26],"ember":[33,27,29,82,2,26],"erceus":[41,28,34,17,59,67],"excusemesir":[48,56,66,65,12,43],"frost":[70,80,81,88,27,73],"full_rage":[71,54,57,57,94,92],"gojo":[58,65,63,43,71,49],"gojo_shibuya":[52,52,78,44,64,23],"grabber":[33,37,38,42,6,43],"greek_gifter":[65,91,85,87,1,59],"grenadier":[36,58,44,31,16,31],"guardian":[71,90,61,68,95,43],"gundevil":[10,2,2,2,19,27],"hakari":[85,84,86,84,90,79],"higuruma":[13,21,19,4,2,19],"hitman":[13,2,4,3,22,35],"indominus":[50,74,69,46,24,36],"inferno":[34,29,30,28,51,31],"infinity_detector":[22,12,14,20,14,53],"jogo":[27,59,29,30,3,15],"lane_devil":[68,79,86,96,2,74],"leesin":[45,25,30,35,97,37],"leesin_corrupted":[59,30,49,87,99,32],"magma":[53,47,27,53,80,58],"mahoraga":[32,59,39,42,1,20],"makima":[48,64,46,49,57,28],"marcus":[48,55,62,64,10,46],"marionettist":[76,77,72,55,92,85],"medic":[43,33,33,34,78,36],"memory_patcher":[43,57,56,59,8,33],"midorini":[92,94,82,89,98,96],"mocobomb":[22,44,31,14,6,15],"mogger":[81,82,83,94,57,88],"naoya":[55,54,85,66,57,15],"nebula":[81,54,73,97,92,88],"nebulloid":[89,93,95,85,92,80],"nonbreath":[37,61,47,49,2,28],"nytrom":[39,10,17,16,93,62],"oblivion":[64,62,60,61,70,69],"obsidian":[79,92,90,94,39,81],"okinawa":[19,13,16,13,27,26],"perfect_face":[71,28,88,79,94,68],"psyker":[85,76,90,94,92,75],"ragdoller":[40,78,57,7,29,28],"rainbowking":[25,56,30,1,7,31],"ranger":[23,3,3,2,86,23],"reaper":[91,91,91,92,89,94],"red_dragon_apocalypse":[53,42,53,57,59,51],"reguard":[16,26,6,6,15,29],"reinhard":[63,68,53,57,86,52],"rewinder":[33,33,43,42,2,44],"reze":[32,12,24,29,58,39],"saber":[81,86,72,94,96,55],"sacrifice":[5,9,5,1,0,11],"saitama":[59,42,50,55,94,54],"sans":[97,96,94,96,100,98],"saptipus":[43,56,66,66,5,25],"scout":[40,10,20,11,95,66],"shadow":[17,11,9,25,17,21],"sheep_eat_human":[25,7,5,4,67,40],"shield_counter":[33,22,19,23,48,51],"shironi":[88,84,85,95,99,76],"shockworld":[86,90,87,93,78,83],"slasher":[73,65,58,70,87,83],"soul_master":[26,26,27,19,28,32],"spiderman":[61,88,84,89,3,40],"storm":[51,51,60,74,19,49],"subaru":[29,9,15,35,61,26],"sukuna":[55,57,34,22,94,66],"tank":[41,91,41,36,10,29],"toji":[34,50,51,47,0,22],"tokyo_madness":[65,86,85,93,16,44],"toxic":[79,85,94,97,95,23],"trapper":[78,51,95,98,97,48],"trickster":[85,96,97,98,69,66],"vanguard":[63,63,47,43,98,62],"villain":[33,17,16,6,88,39],"void_worm":[48,68,70,76,2,26],"voltrix":[49,38,26,20,93,69],"warden":[64,87,71,62,36,66],"warigari":[61,74,78,51,14,86],"yoin":[8,19,9,3,6,3],"yokai":[85,75,84,94,98,74],"yoon_suk_yeol":[79,79,94,95,54,72],"yoru":[32,27,19,6,52,56],"yuta":[18,19,25,11,11,26],"zeropang":[98,99,99,100,95,98]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":1909,"aizo":1859,"akani":1907,"alea":1869,"alphamale":1900,"aoni":1868,"artillery":1865,"assassin":1906,"avantgarde":1898,"bad_idol":1884,"baldwin_iv":1881,"bibimmyeon":1874,"bruiser":1877,"bunnyhop":1897,"chaos_rand":1915,"charger":1875,"cheater":1884,"chunram":1926,"claude":1885,"coco":1941,"corrupted_toxic":1890,"crashno":1915,"death_creator":1943,"death_deal":1875,"denji":1920,"despair":1878,"dragunov":1884,"eclipse":1865,"ember":1889,"erceus":1898,"excusemesir":1875,"frost":1899,"full_rage":1885,"gojo":1894,"gojo_shibuya":1881,"grabber":1924,"greek_gifter":1907,"grenadier":1884,"guardian":1898,"gundevil":1916,"hakari":1882,"higuruma":1896,"hitman":1914,"indominus":1887,"inferno":1912,"infinity_detector":1951,"jogo":1874,"lane_devil":1860,"leesin":1897,"leesin_corrupted":1886,"magma":1891,"mahoraga":1901,"makima":1897,"marcus":1861,"marionettist":1914,"medic":1858,"memory_patcher":1870,"midorini":1880,"mocobomb":1911,"mogger":1905,"naoya":1898,"nebula":1895,"nebulloid":1909,"nonbreath":1894,"nytrom":1831,"oblivion":1839,"obsidian":1881,"okinawa":1876,"perfect_face":1865,"psyker":1865,"ragdoller":1864,"rainbowking":1898,"ranger":1884,"reaper":1909,"red_dragon_apocalypse":1903,"reguard":1867,"reinhard":1865,"rewinder":1883,"reze":1934,"saber":1902,"sacrifice":1914,"saitama":1926,"sans":1872,"saptipus":1865,"scout":1888,"shadow":1934,"sheep_eat_human":1925,"shield_counter":1834,"shironi":1933,"shockworld":1852,"slasher":1889,"soul_master":1842,"spiderman":1898,"storm":1901,"subaru":1903,"sukuna":1891,"tank":1903,"toji":1895,"tokyo_madness":1881,"toxic":1913,"trapper":1879,"trickster":1900,"vanguard":1903,"villain":1886,"void_worm":1875,"voltrix":1869,"warden":1926,"warigari":1891,"yoin":1910,"yokai":1871,"yoon_suk_yeol":1896,"yoru":1915,"yuta":1901,"zeropang":1868}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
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


