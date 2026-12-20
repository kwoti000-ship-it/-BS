# ---- 1대1 티어표 (패치별 변동) ----
_TL_ORDER = ["S+", "S", "A", "B", "C", "D"]
_TL_COL = {"S+": (255, 77, 109), "S": (255, 159, 67), "A": (255, 217, 61), "B": (123, 237, 159), "C": (116, 185, 255), "D": (178, 190, 195)}
_TL_DESC = {"S+": "사기", "S": "강캐", "A": "쓸만함", "B": "무난", "C": "애매함", "D": "눈물"}
_TL_NOW = {
    "S+": "mogger nebulloid psyker reaper saitama sans warigari zeropang",
    "S": "artillery frost full_rage hakari midorini reinhard saber shironi shockworld storm toxic trapper yoon_suk_yeol",
    "A": "aoni bibimmyeon bruiser bunnyhop charger indominus leesin_corrupted naoya nonbreath perfect_face red_dragon_apocalypse slasher sukuna tokyo_madness vanguard yokai",
    "B": "aizo akani alea alphamale avantgarde denji gojo gojo_shibuya grabber grenadier infinity_detector jogo leesin magma mahoraga marionettist medic mocobomb nebula oblivion okinawa ragdoller soul_master spiderman voltrix warden yoru yuta",
    "C": "aizen baldwin_iv claude coco corrupted_toxic crashno death_creator eclipse erceus inferno nytrom rainbowking reguard rewinder reze sacrifice scout shadow sheep_eat_human subaru toji villain yoin",
    "D": "assassin cheater chunram despair ember guardian gundevil higuruma hitman makima ranger shield_counter tank trickster",
}
# evo:begin (evo/tier.py 가 자동 생성)
_TL_MODE = {
    "knockout": {
        "S+": "charger frost hakari mogger nebulloid psyker reaper saber saitama sans shockworld toxic warden warigari yoon_suk_yeol zeropang",
        "S": "aoni artillery bibimmyeon full_rage midorini nonbreath ragdoller reinhard storm sukuna tokyo_madness",
        "A": "bunnyhop grabber grenadier indominus leesin_corrupted mahoraga mocobomb red_dragon_apocalypse shironi slasher spiderman vanguard voltrix yokai",
        "B": "alphamale baldwin_iv bruiser gojo gojo_shibuya inferno jogo leesin magma medic naoya oblivion perfect_face rainbowking sacrifice sheep_eat_human soul_master toji trapper villain yoin yoru yuta",
        "C": "aizo akani alea avantgarde claude coco crashno death_creator denji eclipse infinity_detector marionettist nebula ranger shield_counter",
        "D": "aizen assassin cheater chunram corrupted_toxic despair ember erceus guardian gundevil higuruma hitman makima nytrom okinawa reguard rewinder reze scout shadow subaru tank trickster",
    },
    "gemgrab": {
        "S+": "mogger nebulloid psyker yoon_suk_yeol zeropang",
        "S": "artillery bunnyhop frost full_rage hakari midorini naoya perfect_face reaper reinhard saber saitama sans shockworld spiderman storm tokyo_madness trapper warigari yokai",
        "A": "bibimmyeon bruiser charger gojo gojo_shibuya grenadier indominus leesin leesin_corrupted nonbreath red_dragon_apocalypse shironi slasher sukuna toxic",
        "B": "aizo alea aoni corrupted_toxic denji grabber infinity_detector jogo mahoraga medic nebula oblivion okinawa reguard soul_master toji vanguard voltrix warden yoin yoru yuta",
        "C": "aizen akani alphamale assassin avantgarde claude coco crashno death_creator eclipse erceus magma marionettist mocobomb nytrom ragdoller rainbowking ranger rewinder scout shadow sheep_eat_human subaru trickster villain",
        "D": "baldwin_iv cheater chunram despair ember guardian gundevil higuruma hitman inferno makima reze sacrifice shield_counter tank",
    },
    "hotzone": {
        "S+": "artillery frost midorini mogger nebulloid psyker reaper reinhard saber saitama shockworld toxic trapper warigari yoon_suk_yeol zeropang",
        "S": "aoni bibimmyeon bunnyhop naoya nonbreath perfect_face sans shironi storm yokai",
        "A": "aizen akani bruiser charger denji hakari leesin_corrupted magma nebula okinawa red_dragon_apocalypse slasher",
        "B": "aizo alea avantgarde corrupted_toxic full_rage gojo gojo_shibuya grabber grenadier indominus infinity_detector jogo leesin mahoraga medic mocobomb oblivion rewinder shadow soul_master spiderman subaru sukuna tokyo_madness vanguard voltrix yoru",
        "C": "alphamale baldwin_iv claude coco death_creator eclipse erceus gundevil inferno marionettist nytrom scout sheep_eat_human toji warden yoin yuta",
        "D": "assassin cheater chunram crashno despair ember guardian higuruma hitman makima ragdoller rainbowking ranger reguard reze sacrifice shield_counter tank trickster villain",
    },
    "heist": {
        "S+": "full_rage leesin_corrupted nebulloid reaper saitama sans shironi sukuna toxic warigari zeropang",
        "S": "aoni charger hakari indominus midorini mogger psyker saber trapper vanguard",
        "A": "artillery bruiser bunnyhop denji frost gojo gojo_shibuya medic perfect_face ragdoller red_dragon_apocalypse reinhard shockworld slasher storm tokyo_madness voltrix yokai",
        "B": "aizo akani alea alphamale avantgarde baldwin_iv bibimmyeon coco corrupted_toxic crashno grenadier inferno leesin magma marionettist naoya nebula nonbreath oblivion okinawa rainbowking reze scout sheep_eat_human villain warden yoon_suk_yeol yoru yuta",
        "C": "assassin eclipse erceus grabber gundevil infinity_detector mahoraga mocobomb nytrom reguard rewinder shield_counter soul_master spiderman subaru toji trickster yoin",
        "D": "aizen cheater chunram claude death_creator despair ember guardian higuruma hitman jogo makima ranger sacrifice shadow tank",
    },
}
_TL_STATS = {"aizen":[35,20,33,65,21],"aizo":[47,36,58,42,50],"akani":[42,31,29,60,49],"alea":[50,37,60,55,45],"alphamale":[41,43,36,36,48],"aoni":[72,77,59,77,77],"artillery":[80,81,79,87,73],"assassin":[21,13,29,15,26],"avantgarde":[43,40,38,46,46],"baldwin_iv":[38,57,21,29,45],"bibimmyeon":[71,84,70,76,55],"bruiser":[60,47,61,72,62],"bunnyhop":[74,73,79,74,69],"charger":[73,86,66,61,77],"cheater":[9,10,11,5,8],"chunram":[9,3,10,12,9],"claude":[27,31,37,26,15],"coco":[31,30,23,31,42],"corrupted_toxic":[37,14,49,42,44],"crashno":[29,30,26,12,49],"death_creator":[28,40,29,24,19],"denji":[56,34,56,72,61],"despair":[11,8,8,9,20],"eclipse":[34,30,30,40,35],"ember":[14,11,21,20,5],"erceus":[25,11,33,31,26],"frost":[82,89,80,85,74],"full_rage":[78,78,82,58,92],"gojo":[59,57,66,51,62],"gojo_shibuya":[59,56,67,48,64],"grabber":[48,62,56,48,27],"grenadier":[56,63,60,51,48],"guardian":[8,13,6,3,11],"gundevil":[19,4,12,35,26],"hakari":[77,89,79,65,75],"higuruma":[17,20,19,12,15],"hitman":[12,6,13,10,18],"indominus":[62,68,63,40,78],"inferno":[35,41,21,31,47],"infinity_detector":[42,38,50,51,28],"jogo":[41,57,43,57,5],"leesin":[55,46,64,53,58],"leesin_corrupted":[73,73,67,63,86],"magma":[52,48,36,73,50],"mahoraga":[47,66,43,45,32],"makima":[11,9,10,10,16],"marionettist":[42,40,39,40,48],"medic":[49,51,41,44,62],"midorini":[84,84,80,91,83],"mocobomb":[43,63,38,40,31],"mogger":[86,87,88,91,80],"naoya":[64,46,76,77,56],"nebula":[47,24,50,66,49],"nebulloid":[89,94,91,85,85],"nonbreath":[67,77,66,82,44],"nytrom":[22,12,22,28,26],"oblivion":[55,45,56,60,57],"okinawa":[40,16,40,62,43],"perfect_face":[69,42,81,82,72],"psyker":[88,88,92,93,78],"ragdoller":[49,77,39,15,63],"rainbowking":[34,53,34,6,44],"ranger":[21,23,28,14,21],"reaper":[87,91,80,89,86],"red_dragon_apocalypse":[68,62,69,73,69],"reguard":[25,14,45,17,23],"reinhard":[77,76,81,90,61],"rewinder":[36,20,36,50,38],"reze":[26,11,16,18,60],"saber":[82,87,77,88,76],"sacrifice":[26,50,17,14,21],"saitama":[89,92,84,89,92],"sans":[87,94,78,85,90],"scout":[29,13,27,23,52],"shadow":[28,13,28,56,13],"sheep_eat_human":[32,41,26,22,40],"shield_counter":[20,26,19,9,26],"shironi":[76,72,61,83,87],"shockworld":[83,90,82,90,68],"slasher":[70,74,67,72,65],"soul_master":[43,49,49,47,27],"spiderman":[54,67,75,48,25],"storm":[77,82,74,82,69],"subaru":[29,14,28,41,34],"sukuna":[70,80,65,42,92],"tank":[7,8,3,8,9],"toji":[40,42,49,38,30],"tokyo_madness":[70,83,76,58,63],"toxic":[81,86,64,86,87],"trapper":[75,56,76,89,80],"trickster":[18,5,29,7,32],"vanguard":[61,72,45,48,78],"villain":[35,47,33,13,47],"voltrix":[59,63,57,47,67],"warden":[58,90,56,30,56],"warigari":[87,86,84,89,89],"yoin":[38,46,42,38,27],"yokai":[74,69,84,79,64],"yoon_suk_yeol":[80,86,92,96,47],"yoru":[49,50,47,45,55],"yuta":[43,49,52,29,44],"zeropang":[93,95,95,94,88]}  # 전체·녹아웃·젬그랩·핫존·하이스트 평균 상대 예상 승률(%)
_TL_GAMES = {"aizen":151,"aizo":145,"akani":152,"alea":142,"alphamale":140,"aoni":139,"artillery":181,"assassin":150,"avantgarde":166,"baldwin_iv":161,"bibimmyeon":151,"bruiser":134,"bunnyhop":150,"charger":145,"cheater":151,"chunram":147,"claude":135,"coco":167,"corrupted_toxic":139,"crashno":140,"death_creator":130,"denji":145,"despair":167,"eclipse":152,"ember":146,"erceus":142,"frost":166,"full_rage":158,"gojo":155,"gojo_shibuya":152,"grabber":152,"grenadier":154,"guardian":159,"gundevil":151,"hakari":144,"higuruma":143,"hitman":139,"indominus":150,"inferno":184,"infinity_detector":180,"jogo":144,"leesin":158,"leesin_corrupted":145,"magma":122,"mahoraga":130,"makima":138,"marionettist":148,"medic":144,"midorini":177,"mocobomb":139,"mogger":134,"naoya":134,"nebula":145,"nebulloid":152,"nonbreath":144,"nytrom":155,"oblivion":163,"okinawa":149,"perfect_face":145,"psyker":150,"ragdoller":161,"rainbowking":159,"ranger":144,"reaper":154,"red_dragon_apocalypse":157,"reguard":153,"reinhard":159,"rewinder":123,"reze":145,"saber":148,"sacrifice":146,"saitama":164,"sans":144,"scout":136,"shadow":149,"sheep_eat_human":152,"shield_counter":124,"shironi":132,"shockworld":155,"slasher":147,"soul_master":135,"spiderman":149,"storm":169,"subaru":160,"sukuna":177,"tank":137,"toji":134,"tokyo_madness":158,"toxic":135,"trapper":163,"trickster":137,"vanguard":172,"villain":137,"voltrix":154,"warden":175,"warigari":163,"yoin":147,"yokai":146,"yoon_suk_yeol":164,"yoru":157,"yuta":146,"zeropang":152}
# evo:end
# 패치마다 맨 앞에 추가: (버전, 라벨, {브롤러: 그 패치 직전 티어})  — 현재 티어(_TL_NOW)도 같이 고치면 ▲▼ 가 자동 표시됨
_TL_DELTAS = [   # 티어가 실제로 바뀐 버전만 기록 (변동 없는 버전은 넣지 않음)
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
    _modes = [("all", "전체"), ("knockout", "녹아웃"), ("gemgrab", "젬그랩"), ("hotzone", "핫존"), ("heist", "하이스트")]
    _tm = globals().get("_TL_MODE") or {}
    _mode_snaps = {}
    for _mk, _md in _tm.items():
        _d = {}
        for _tk, _ts in _md.items():
            for _a in _ts.split():
                _d[_a] = _tk
        _mode_snaps[_mk] = _d
    if not _mode_snaps:
        _modes = _modes[:1]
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
        ui.title(screen, "1대1 티어표", (WIDTH // 2, 50), 80)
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
                path += "   ·  예상 승률 전체 %d%%  녹아웃 %d  젬그랩 %d  핫존 %d  하이스트 %d" % tuple(_st)
            s = f_info.render("%s :  %s" % (_tl_name(sel_b), path), True, (255, 240, 200))
            if s.get_width() > info.w - 40:
                s = pygame.transform.smoothscale(s, (info.w - 40, max(10, int(s.get_height() * (info.w - 40) / s.get_width()))))
        screen.blit(s, (info.x + 24, info.centery - s.get_height() // 2))
        ui.button(screen, back, "돌아가기", "tl_back", (60, 140, 170), size=38)
        ui.draw_toasts(screen)
        pygame.display.flip()


