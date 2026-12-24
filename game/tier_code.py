# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "bad_idol hakari nebulloid reaper sans shockworld zeropang",
    "S": "alphamale marionettist midorini mogger nebula obsidian psyker saber shironi toxic yokai yoon_suk_yeol",
    "A": "aizo aoni bunnyhop chaos_rand charger death_deal frost full_rage greek_gifter guardian lane_devil oblivion perfect_face reinhard slasher spiderman tokyo_madness vanguard warden warigari",
    "B": "akani alea artillery avantgarde bibimmyeon bruiser claude denji excusemesir gojo gojo_shibuya hitman hunter indominus kimoi leesin leesin_corrupted magma makima marcus medic memory_patcher naoya ragdoller red_dragon_apocalypse saitama saptipus scout storm sukuna tank trapper trickster void_worm voltrix worms",
    "C": "assassin baldwin_iv cheater chunram coco corrupted_toxic crashno death_creator despair dragunov eclipse ember erceus grabber grenadier gundevil higuruma inferno infinity_detector jogo mahoraga nonbreath nytrom okinawa owl rainbowking ranger rewinder reze sacrifice sheep_eat_human shield_counter soul_master subaru toji villain yoin yoru yuta",
    "D": "aizen mocobomb reguard shadow",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "bad_idol chaos_rand death_deal greek_gifter guardian hakari nebulloid obsidian reaper saber sans shockworld tank tokyo_madness warden zeropang",
        "S": "cheater claude frost hitman kimoi lane_devil marionettist midorini mogger shironi spiderman toxic trickster worms yoon_suk_yeol",
        "A": "alphamale bibimmyeon charger gojo hunter indominus psyker ragdoller reinhard slasher vanguard void_worm warigari yokai",
        "B": "aizo aoni bunnyhop excusemesir full_rage gojo_shibuya grenadier higuruma jogo mahoraga makima marcus memory_patcher naoya nebula nonbreath oblivion owl rainbowking sacrifice saptipus storm sukuna toji yoin yuta",
        "C": "aizen alea artillery avantgarde baldwin_iv crashno death_creator denji dragunov ember erceus grabber inferno leesin magma medic mocobomb perfect_face red_dragon_apocalypse reguard rewinder saitama soul_master voltrix",
        "D": "akani assassin bruiser chunram coco corrupted_toxic despair eclipse gundevil infinity_detector leesin_corrupted nytrom okinawa ranger reze scout shadow sheep_eat_human shield_counter subaru trapper villain yoru",
    },
    "gemgrab": {
        "S+": "bad_idol death_deal greek_gifter hakari lane_devil nebulloid obsidian psyker reaper sans shockworld tokyo_madness toxic yoon_suk_yeol zeropang",
        "S": "bunnyhop chaos_rand frost gojo_shibuya kimoi mogger naoya perfect_face shironi spiderman warigari yokai",
        "A": "alphamale bibimmyeon excusemesir higuruma hitman hunter indominus marcus marionettist midorini nebula owl saber saptipus trapper trickster void_worm warden worms",
        "B": "aizo alea aoni artillery charger cheater claude full_rage gojo guardian makima memory_patcher nonbreath oblivion ragdoller red_dragon_apocalypse reinhard sacrifice saitama slasher storm toji vanguard yuta",
        "C": "akani avantgarde bruiser coco crashno death_creator denji ember erceus grabber grenadier inferno jogo leesin leesin_corrupted mahoraga medic okinawa rainbowking rewinder soul_master sukuna tank voltrix yoin",
        "D": "aizen assassin baldwin_iv chunram corrupted_toxic despair dragunov eclipse gundevil infinity_detector magma mocobomb nytrom ranger reguard reze scout shadow sheep_eat_human shield_counter subaru villain yoru",
    },
    "hotzone": {
        "S+": "bad_idol chaos_rand frost greek_gifter hakari lane_devil mogger nebula obsidian psyker reaper saber sans shironi shockworld spiderman tokyo_madness toxic trapper yokai yoon_suk_yeol zeropang",
        "S": "artillery death_deal ember kimoi midorini nebulloid perfect_face worms",
        "A": "alphamale bibimmyeon bruiser bunnyhop charger excusemesir guardian hunter leesin_corrupted marcus naoya saptipus slasher storm void_worm warden",
        "B": "aizo akani aoni avantgarde corrupted_toxic full_rage higuruma indominus magma mahoraga makima marionettist memory_patcher nonbreath oblivion red_dragon_apocalypse reinhard sacrifice saitama toji trickster vanguard warigari",
        "C": "aizen alea baldwin_iv chunram claude coco death_creator denji gojo gojo_shibuya grabber grenadier inferno infinity_detector jogo leesin medic owl rewinder reze subaru tank yuta",
        "D": "assassin cheater crashno despair dragunov eclipse erceus gundevil hitman mocobomb nytrom okinawa ragdoller rainbowking ranger reguard scout shadow sheep_eat_human shield_counter soul_master sukuna villain voltrix yoin yoru",
    },
    "heist": {
        "S+": "aizo akani alea aoni bruiser bunnyhop charger full_rage guardian hakari leesin leesin_corrupted magma marionettist midorini nebula nebulloid nytrom perfect_face psyker ranger reaper reinhard saber saitama sans scout shironi slasher sukuna toxic vanguard villain voltrix yokai",
        "S": "assassin avantgarde eclipse gundevil medic shockworld trapper zeropang",
        "A": "alphamale bad_idol chunram denji gojo gojo_shibuya makima mogger oblivion reze sheep_eat_human subaru",
        "B": "baldwin_iv corrupted_toxic crashno erceus inferno naoya obsidian red_dragon_apocalypse shield_counter warden yoon_suk_yeol yoru",
        "C": "artillery chaos_rand claude coco despair dragunov frost hitman indominus okinawa ragdoller soul_master yoin",
        "D": "aizen bibimmyeon cheater death_creator death_deal ember excusemesir grabber greek_gifter grenadier higuruma hunter infinity_detector jogo kimoi lane_devil mahoraga marcus memory_patcher mocobomb nonbreath owl rainbowking reguard rewinder sacrifice saptipus shadow spiderman storm tank toji tokyo_madness trickster void_worm warigari worms yuta",
    },
    "boss": {
        "S+": "alphamale bad_idol full_rage midorini mogger nebula reaper sans slasher warigari zeropang",
        "S": "aoni bruiser bunnyhop dragunov hakari lane_devil marionettist nebulloid obsidian psyker shockworld yoon_suk_yeol",
        "A": "aizo alea denji erceus frost greek_gifter nytrom oblivion perfect_face scout shironi sukuna vanguard voltrix warden yokai",
        "B": "assassin avantgarde bibimmyeon chaos_rand chunram claude corrupted_toxic death_deal despair excusemesir gojo grabber guardian gundevil hitman indominus infinity_detector kimoi magma marcus medic red_dragon_apocalypse reinhard rewinder saber saitama sheep_eat_human shield_counter spiderman storm tokyo_madness yoru",
        "C": "akani artillery baldwin_iv charger crashno death_creator eclipse gojo_shibuya grenadier hunter inferno leesin makima memory_patcher nonbreath owl ragdoller rainbowking ranger reguard reze sacrifice saptipus shadow soul_master subaru tank toji toxic trapper trickster villain void_worm yuta",
        "D": "aizen cheater coco ember higuruma jogo leesin_corrupted mahoraga mocobomb naoya okinawa worms yoin",
    },
}
_TL_STATS = {"aizen":[20,24,20,26,10,18],"aizo":[64,46,57,48,97,71],"akani":[41,11,27,47,95,25],"alea":[51,31,43,28,87,65],"alphamale":[75,72,70,72,72,90],"aoni":[64,56,42,43,99,80],"artillery":[49,38,56,82,39,30],"assassin":[30,7,16,8,75,44],"avantgarde":[47,31,30,42,84,50],"bad_idol":[86,94,94,95,61,87],"baldwin_iv":[27,27,10,27,49,22],"bibimmyeon":[54,70,70,65,11,54],"bruiser":[57,16,33,62,94,80],"bunnyhop":[74,52,76,68,94,78],"chaos_rand":[71,86,85,96,39,50],"charger":[63,72,51,62,96,33],"cheater":[32,75,54,20,0,11],"chunram":[34,20,11,23,69,49],"claude":[47,74,53,37,28,41],"coco":[23,16,25,37,24,11],"corrupted_toxic":[30,1,12,50,41,46],"crashno":[30,25,37,3,54,32],"death_creator":[31,39,34,32,16,32],"death_deal":[62,95,90,80,1,44],"denji":[46,27,24,36,72,72],"despair":[25,18,20,11,33,43],"dragunov":[31,36,9,5,29,77],"eclipse":[29,13,14,9,79,30],"ember":[31,28,27,78,3,21],"erceus":[40,25,34,14,58,67],"excusemesir":[48,52,63,63,16,45],"frost":[69,78,78,86,31,73],"full_rage":[69,50,51,56,95,92],"gojo":[56,60,58,34,72,54],"gojo_shibuya":[51,47,76,38,65,27],"grabber":[31,35,33,37,8,43],"greek_gifter":[65,91,85,86,1,63],"grenadier":[35,54,38,32,14,38],"guardian":[69,90,51,63,96,43],"gundevil":[33,11,10,7,82,55],"hakari":[87,86,88,86,90,84],"higuruma":[33,42,61,44,0,17],"hitman":[46,76,61,20,30,43],"hunter":[48,61,74,65,9,30],"indominus":[51,71,64,49,28,41],"inferno":[32,28,26,24,48,34],"infinity_detector":[23,13,8,22,18,53],"jogo":[27,58,30,28,4,17],"kimoi":[56,78,75,81,4,41],"lane_devil":[67,77,87,96,2,75],"leesin":[46,26,30,40,97,39],"leesin_corrupted":[48,22,34,71,99,15],"magma":[50,38,21,49,86,57],"mahoraga":[32,57,39,42,0,21],"makima":[49,60,45,47,63,32],"marcus":[48,55,62,65,12,49],"marionettist":[76,76,73,56,90,84],"medic":[42,26,33,29,82,41],"memory_patcher":[41,53,54,52,12,32],"midorini":[82,79,69,78,95,91],"mocobomb":[20,29,21,20,9,18],"mogger":[83,84,82,95,69,88],"naoya":[54,54,84,66,53,13],"nebula":[79,49,73,95,94,87],"nebulloid":[89,93,94,84,95,80],"nonbreath":[35,56,45,41,3,29],"nytrom":[37,6,14,12,93,62],"oblivion":[63,54,60,60,74,68],"obsidian":[80,94,89,93,46,80],"okinawa":[23,15,22,15,39,22],"owl":[39,55,63,38,7,33],"perfect_face":[71,24,84,82,95,72],"psyker":[85,74,88,94,92,77],"ragdoller":[42,73,57,10,33,36],"rainbowking":[25,54,26,1,11,31],"ranger":[24,3,4,1,88,25],"reaper":[91,90,92,91,86,93],"red_dragon_apocalypse":[51,35,50,56,56,56],"reguard":[20,31,7,8,21,33],"reinhard":[63,66,49,55,87,57],"rewinder":[30,30,39,37,2,42],"reze":[33,10,20,32,64,40],"saber":[81,87,69,93,97,60],"sacrifice":[37,58,48,55,1,23],"saitama":[57,40,49,50,94,52],"sans":[94,95,89,93,97,96],"saptipus":[43,54,61,65,7,27],"scout":[40,10,18,12,95,67],"shadow":[14,8,9,12,18,22],"sheep_eat_human":[25,6,3,3,72,42],"shield_counter":[31,17,17,20,55,44],"shironi":[84,76,84,90,97,71],"shockworld":[86,87,87,91,79,84],"slasher":[73,63,54,69,89,88],"soul_master":[27,24,23,19,38,32],"spiderman":[60,83,83,86,4,45],"storm":[50,50,57,72,21,51],"subaru":[28,5,12,34,63,25],"sukuna":[54,53,35,21,94,69],"tank":[42,92,39,34,15,32],"toji":[35,49,50,53,0,24],"tokyo_madness":[64,85,86,89,18,43],"toxic":[77,78,92,96,96,26],"trapper":[58,21,69,88,82,29],"trickster":[49,75,73,55,9,34],"vanguard":[63,66,45,42,98,65],"villain":[31,11,15,4,89,37],"void_worm":[48,69,68,71,3,28],"voltrix":[47,33,23,16,94,70],"warden":[65,87,67,63,41,69],"warigari":[61,70,79,50,18,89],"worms":[48,77,70,77,2,15],"yoin":[26,49,35,20,22,4],"yokai":[82,67,79,93,97,73],"yoon_suk_yeol":[78,77,93,94,52,76],"yoru":[31,21,19,4,52,56],"yuta":[35,52,52,27,12,30],"zeropang":[93,97,94,98,84,92]}  # 전체 + 모드별(녹아웃·젬그랩·핫존·하이스트·보스사냥) 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":705,"aizo":1775,"akani":1748,"alea":1761,"alphamale":1741,"aoni":748,"artillery":1767,"assassin":736,"avantgarde":1752,"bad_idol":1760,"baldwin_iv":1769,"bibimmyeon":1766,"bruiser":1757,"bunnyhop":1790,"chaos_rand":1756,"charger":1749,"cheater":1769,"chunram":1764,"claude":1765,"coco":1817,"corrupted_toxic":1789,"crashno":753,"death_creator":712,"death_deal":1790,"denji":1737,"despair":717,"dragunov":1763,"eclipse":1784,"ember":1782,"erceus":1726,"excusemesir":1748,"frost":1769,"full_rage":1744,"gojo":1774,"gojo_shibuya":1777,"grabber":1769,"greek_gifter":1727,"grenadier":1784,"guardian":1767,"gundevil":719,"hakari":1767,"higuruma":715,"hitman":739,"hunter":714,"indominus":1749,"inferno":1753,"infinity_detector":1776,"jogo":1775,"kimoi":1746,"lane_devil":1756,"leesin":1765,"leesin_corrupted":753,"magma":1753,"mahoraga":1827,"makima":1754,"marcus":1768,"marionettist":1746,"medic":1738,"memory_patcher":1798,"midorini":740,"mocobomb":731,"mogger":1752,"naoya":1761,"nebula":1781,"nebulloid":1788,"nonbreath":1757,"nytrom":1775,"oblivion":1774,"obsidian":1761,"okinawa":725,"owl":771,"perfect_face":1732,"psyker":1780,"ragdoller":1754,"rainbowking":1786,"ranger":1783,"reaper":1759,"red_dragon_apocalypse":1775,"reguard":716,"reinhard":1777,"rewinder":1473,"reze":1774,"saber":1781,"sacrifice":706,"saitama":1727,"sans":716,"saptipus":1787,"scout":1768,"shadow":721,"sheep_eat_human":1767,"shield_counter":1780,"shironi":747,"shockworld":1754,"slasher":1823,"soul_master":1741,"spiderman":1751,"storm":1799,"subaru":1744,"sukuna":1779,"tank":1760,"toji":1798,"tokyo_madness":1796,"toxic":749,"trapper":715,"trickster":733,"vanguard":1751,"villain":1772,"void_worm":1763,"voltrix":1756,"warden":1801,"warigari":1757,"worms":1180,"yoin":761,"yokai":1744,"yoon_suk_yeol":1739,"yoru":1731,"yuta":741,"zeropang":741}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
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


