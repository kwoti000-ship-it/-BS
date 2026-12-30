# ======================= V142: AI 리그 — AI 팀끼리 겨루는 3대3 대회를 중계 화면으로 감상 =======================
_LG_T = [       # (이름, 약칭, 색, 문양 그림, 한 줄 소개, 좋아하는 캐릭터, 선수 셋)
    ("불타는 황소", "BUL", (255, 96, 56), "zb:bull", "일단 들이받고 생각한다", "tank bruiser mogger denji ember inferno magma charger alphamale marcus full_rage saber reze baldwin_iv", ("뜨거운감자", "돌진반장", "매운맛")),
    ("한밤 부엉이단", "OWL", (128, 112, 255), "hero:owl", "소리 없이 뒤를 잡는다", "owl assassin yoin eclipse slasher shadow aoni reaper hitman void_worm nytrom vanguard shironi trickster", ("야행성", "달그림자", "쉿")),
    ("철벽 거인", "WAL", (196, 170, 140), "boss:golem", "한 발도 물러서지 않는다", "guardian warden tank baldwin_iv obsidian shield_counter reguard medic frost indominus mahoraga claude bruiser", ("문지기", "두꺼비등", "벽돌")),
    ("심해 문어단", "OCT", (40, 196, 200), "boss:kraken", "멀리서 천천히 조여 온다", "artillery ranger dragunov hitman charger storm okinawa psyker nebula coco baduk avantgarde hunter", ("먹물", "여덟다리", "깊은바다")),
    ("숲속 버섯회", "MSH", (92, 206, 120), "zb:shroom", "바닥은 전부 우리 땅", "toxic trapper midorini corrupted_toxic saptipus bibimmyeon ember jogo magma avantgarde ragdoller zeropang", ("포자", "이슬비", "나이테")),
    ("로켓 폭탄단", "BOM", (255, 120, 190), "zb:bomb", "터지면 이긴다", "grenadier mocobomb crashno bunnyhop reze shockworld greek_gifter erceus villain ragdoller voltrix zeropang", ("심지", "콰광", "셋둘하나")),
    ("전설의 왕관", "KNG", (255, 206, 70), "zb:king", "이기는 카드만 고른다", "", ("일인자", "숫자박사", "침착")),
    ("바람 놀이패", "NOL", (90, 160, 255), "hero:samul", "신나게 하다 보면 이긴다", "samul kite baduk owl bad_idol nonbreath tokyo_madness chunram alea chaos_rand rainbowking coco", ("덩더쿵", "얼쑤", "연날리기")),
]
_LG_T8 = [set(t[5].split()) for t in _LG_T]
_LG_MORE = '''
FOX|붉은 여우단|238,110,60|hero:scout|한 박자 빠르게 치고 빠진다|0,1|꼬리잡기,번개발,눈치왕
ICE|빙하 펭귄즈|120,205,255|zb:penguin|미끄러져도 웃는다|2,3|얼음땡,뒤뚱,빙수
GHO|한밤중 유령단|190,170,255|zb:ghost|보이면 이미 늦었다|1,4|소름,그림자밟기,자정
CRB|붉은 집게파|255,104,92|zb:crab|옆으로 걸어 앞으로 이긴다|2,0|집게손,갯벌,게걸음
CRY|수정 광산단|120,240,230|zb:crystal|단단하고 반짝이게|2,5|원석,반짝,광맥
COG|톱니 공방|210,160,96|zb:cog|한 치의 오차도 없다|3,5|나사,스패너,태엽
SNO|눈사람 원정대|176,220,250|zb:snowman|녹기 전에 끝낸다|2,4|당근코,눈덩이,털장갑
BAT|박쥐 동굴단|150,96,210|zb:bat|거꾸로 봐도 이긴다|1,3|메아리,거꾸로,동굴
EYE|천리안|96,220,170|zb:eye|다 보고 있다|3,4|망원경,깜빡임,꿰뚫기
SLM|말랑 슬라임즈|120,230,110|zb:slime|때리면 튕긴다|4,2|말랑,쫀득,탱글
QUE|여왕벌 근위대|255,190,60|boss:queen|여왕을 위하여|2,7|꿀단지,벌침,육각형
LRD|검은 성주|140,120,170|boss:lord|성문은 열리지 않는다|0,2|성벽,망루,야간순찰
YET|설산 거인단|150,196,230|boss:yeti|눈사태처럼 밀어붙인다|0,4|눈보라,큰발자국,입김
KIT|하늘 연단|100,190,255|hero:kite|바람이 불면 이긴다|7,3|얼레,꼬리연,높새
BDK|흑백 기원|200,200,214|hero:baduk|세 수 앞을 본다|3,4|천원,묘수,초읽기
STM|폭풍 관측소|110,150,250|hero:storm|오늘의 날씨는 번개|3,5|먹구름,우르릉,기압골
VOL|화산섬|255,90,50|hero:magma|가만있어도 뜨겁다|0,4|용암길,재투성이,끓는점
WOD|새벽 순찰대|90,180,140|hero:ranger|해 뜨기 전에 끝낸다|3,2|새벽별,이슬길,첫차
MED|구급 특공대|255,130,150|hero:medic|아무도 혼자 두지 않는다|2,7|붕대,체온계,응급실
BUN|깡충 토끼굴|255,170,200|hero:bunnyhop|멈추면 진다|1,5|당근도둑,깡충,굴파기
GRD|철문 수비대|130,150,180|hero:guardian|문은 우리가 지킨다|2,0|빗장,자물쇠,경첩
OBS|흑요석단|120,100,150|hero:obsidian|깨져도 날카롭다|0,1|흑요,모서리,단단
NEB|은하 탐사대|140,120,255|hero:nebula|지구는 좁다|3,7|무중력,혜성,착륙
TRK|요술 상자|230,90,220|hero:trickster|속으면 재밌다|7,1|카드한장,짜잔,비둘기
VAN|선봉대|70,170,230|hero:vanguard|늘 맨 앞에 선다|1,0|선두,돌격,깃발
COC|야자수 해변|80,210,190|hero:coco|서두르지 않아도 이긴다|3,7|파라솔,모래성,밀물
WAR|철퇴 기사단|180,130,90|hero:warden|약속은 지킨다|2,0|맹세,철퇴,방패손
SOU|등불 순례단|250,200,120|hero:soul_master|꺼지지 않는다|4,7|등불,순례,심지불
TOX|독안개 연구소|150,220,60|hero:toxic|실험은 계속된다|4,5|비커,삼각플라스크,방독면
VTX|고전압|255,230,70|hero:voltrix|만지지 마시오|5,1|콘센트,찌릿,퓨즈
MAR|인형 극장|220,120,120|hero:marionettist|막이 오른다|7,4|실타래,커튼콜,앙코르
EMB|모닥불 야영단|255,140,70|hero:ember|불멍하다 이긴다|4,0|장작,불씨,군고구마
'''.strip()


def _lg_more():
    """팀 32개 더: 성향 두 가지(처음 8팀의 색깔)를 섞어 좋아하는 캐릭터 12명씩 — 모든 팀이 같은 수"""
    for ln in _LG_MORE.split("\n"):
        tag, nm, col, art, ds, sty, pl = ln.split("|")
        a, b = (sorted(_LG_T8[int(i)]) for i in sty.split(","))
        R = random.Random(tag)
        R.shuffle(a)
        R.shuffle(b)
        L = list(dict.fromkeys(a[:7] + b))[:12]
        _LG_T.append((nm, tag, tuple(int(c) for c in col.split(",")), art, ds, " ".join(L), tuple(pl.split(","))))


_lg_more()
_LG_MODE = {"default": ("섬멸전", (255, 170, 90), "먼저 다 쓰러뜨리면 승리"), "gemgrab": ("젬 그랩", (206, 110, 255), "젬 10개를 모아 지키기"),
            "hotzone": ("핫 존", (60, 220, 150), "가운데를 오래 차지하기"), "yujunball": ("유준볼", (90, 180, 255), "두 골 먼저 넣기")}
_LG_G2W = {"default": 3, "gemgrab": 2, "hotzone": 2, "yujunball": 2}          # 세트를 따는 데 필요한 판 수
_LG_SET = {"man": True, "spd": 1, "cam": "auto", "hud": 2, "cast": True}                   # 보기 설정 (앱을 켜 둔 동안 유지)
_LG_META = {}
import re


def _lg_rec():
    d = _pg_load().get("lg")
    if not isinstance(d, dict):
        d = _pg_load()["lg"] = {}
    for k in ("ok", "n"):
        d[k] = int(d.get(k, 0) or 0)
    for k in ("cup", "elo"):
        if not isinstance(d.get(k), dict):
            d[k] = {}
    return d


# ---------------- 밴픽 판단 ----------------
def _lg_nm(a):
    """괄호 설명을 뺀 짧은 이름"""
    return _tl_name(a).split(" (")[0]


def _lg_ids():
    return [a for a in BRAWLER_TYPES if a not in ("heist_safe", "sandbag", "random")]


def _lg_meta(mode):
    """그 모드에서 모두를 상대로 한 평균 승률"""
    if mode not in _LG_META:
        m = "knockout" if mode == "default" else mode
        I = _lg_ids()
        S = I[::3]                                                                # 3명 중 1명만 상대로 재도 순위는 거의 같음 (폰에서 빠르게)
        _LG_META[mode] = {a: sum(_lg_pw(a, b, m) for b in S) / len(S) for a in I}
    return _LG_META[mode]


def _lg_vs(a, foes, mode):
    m = "knockout" if mode == "default" else mode
    return sum(_lg_pw(a, b, m) for b in foes) / len(foes) if foes else 0.5


# 조합 전략: 세트마다 팀이 하나를 정하고 그에 맞는 역할을 찾음 (역할별 점수)
_LG_PLAN = {
    "rush": ("돌격 조합", "붙어서 한 번에 끝낸다", {"assassin": .07, "melee": .06, "tank": .02, "marksman": -.05, "zone": -.03}),
    "poke": ("원거리 견제", "멀리서 깎아 놓고 싸운다", {"marksman": .08, "zone": .04, "melee": -.05, "tank": -.01}),
    "wall": ("철벽 조합", "버티면서 뒤에서 쏜다", {"tank": .08, "support": .05, "marksman": .03, "assassin": -.04}),
    "area": ("땅따먹기", "자리를 깔고 안 비킨다", {"zone": .08, "tank": .03, "fighter": .02, "assassin": -.03}),
    "mix": ("균형 조합", "뭐가 나와도 받아친다", {}),
    "wild": ("깜짝 조합", "아무도 예상 못 한 픽", {}),
}
_LG_SEEN = {}                                                                     # 최근 경기에 나온 캐릭터 (경기마다 옅어짐)


def _lg_see(pk):
    """이 세트에 나온 캐릭터를 기억: 다음 경기들에서는 다른 얼굴이 나오게"""
    for a in list(_LG_SEEN):
        _LG_SEEN[a] *= 0.86
        if _LG_SEEN[a] < 0.08:
            del _LG_SEEN[a]
    for L in pk:
        for a in L:
            _LG_SEEN[a] = _LG_SEEN.get(a, 0.0) + 1.0


def _lg_pool(R, mode, a, b, used=()):
    """이 세트의 출전 명단: 스타 4명 + 중간층 44명 + 두 팀의 장기 캐릭터. 세트마다 명단이 바뀌어 늘 같은 얼굴이 안 나옴"""
    M = _lg_meta(mode)
    I = sorted((x for x in M if x not in used), key=M.get, reverse=True)
    n = len(I)
    top, mid = I[:max(6, n // 11)], I[max(6, n // 11):int(n * 0.74)]
    w = lambda x: R.random() + 0.45 * min(2.0, _LG_SEEN.get(x, 0.0))                  # 최근에 나온 얼굴은 뒤로
    P = set(sorted(top, key=w)[:4]) | set(sorted(mid, key=w)[:44])
    for t in (a, b):
        P |= set(sorted((x for x in _LG_T[t][5].split() if x in mid), key=w)[:4])
    return P


def _lg_sig(team, seat):
    """그 자리 선수의 장기 캐릭터 (팀 단골을 셋이 나눠 가짐)"""
    return [a for a in _LG_T[team][5].split() if a in BRAWLER_TYPES][seat::3]


def _lg_score_of(mode, a, team, mine, foes, ban, plan="mix", why=None):
    """한 캐릭터의 밴/픽 가치. 강함만 보면 늘 같은 얼굴이라 강함은 눌러서 보고, 상성·전략·선수 장기·최근 등장을 같이 봄"""
    M = _lg_meta(mode)
    md = _LG_META.get((mode, "mid"))
    if md is None:
        md = _LG_META[(mode, "mid")] = sorted(M.values())[len(M) // 2]
    x = M[a] - md
    st = 0.13 * math.tanh(x / 0.13) if x > 0 else x * 1.25                           # 중간보다 강하면 갈수록 덜 쳐주고, 약하면 그대로 깎음
    seen = 0.05 * min(2.5, _LG_SEEN.get(a, 0.0))
    if ban:
        return 1.3 * st + (0.05 if a in _LG_T[team][5].split() else 0.0) + 0.6 * (_lg_vs(a, mine, mode) - 0.5) - 0.5 * seen
    ok = x > -0.07                                                                 # 너무 약하면 장기·전략이라도 안 씀
    sg = 0.0
    if ok:
        sg = 0.10 if a in _lg_sig(team, len(mine)) else 0.045 if a in _LG_T[team][5].split() else 0.0
    ro = _drafter_role(a)
    pl = _LG_PLAN[plan][2].get(ro, 0.0)
    if plan == "wild" and ok:
        pl = 0.09 if _LG_SEEN.get(a, 0.0) < 0.1 and x < 0.10 else -0.03
    dup = 0.05 * sum(1 for y in mine if _drafter_role(y) == ro) * (0.5 if pl > 0.05 else 1.0)
    return st + 0.9 * (_lg_vs(a, foes, mode) - 0.5) + sg + pl - dup - seen


def _lg_choose(R, mode, team, mine, foes, un, ban, foe_team, plan="mix"):
    """밴/픽 고르기: 모든 팀이 같은 계산 + 같은 크기의 변덕"""
    return max((_lg_score_of(mode, a, foe_team if ban else team, mine, foes, ban, plan) + R.gauss(0, 0.018), a) for a in _lg_ids() if a not in un)[1]


def _lg_rank(mode, a):
    k = (mode, "rk")
    if k not in _LG_META:
        M = _lg_meta(mode)
        _LG_META[k] = {x: i + 1 for i, x in enumerate(sorted(M, key=M.get, reverse=True))}
    return _LG_META[k][a], len(_LG_META[k])


def _lg_why(mode, ban, a, t, T, mine, foes, un, plan="mix"):
    """이번 밴/픽의 근거. mine/foes 는 고르기 전 상태. 반환 [(설명, 숫자, 좋은가)], 후보 [(이름, 점수차)]"""
    M = _lg_meta(mode)
    rk, n = _lg_rank(mode, a)
    pc = lambda v: "%d%%" % round(v * 100)
    out = []
    if ban:
        if mine:
            v = _lg_vs(a, mine, mode)
            out.append(("우리 조합을 상대로 한 승률", pc(v), v < 0.5))
        if a in _LG_T[T[1 - t]][5].split():
            out.append(("%s 단골 캐릭터" % _LG_T[T[1 - t]][0], "저격", True))
        out.append(("역할", _DR_ROLE_KO.get(_drafter_role(a), "만능형"), True))
        bt = sorted(_lg_ids(), key=lambda x: -_lg_vs(a, [x], mode))[:1]
        out.append(("살려 두면 %s 상대로" % _lg_nm(bt[0]), pc(_lg_vs(a, bt, mode)), True))
    else:
        for f in foes:
            v = _lg_vs(a, [f], mode)
            out.append(("상대 %s에게" % _lg_nm(f), pc(v), v >= 0.5))
        if foes:
            b, c = _lg_prob(mine, foes, mode) if mine else 0.5, _lg_prob(mine + [a], foes, mode)
            out.append(("우리 팀 예상 승률 %s에서" % pc(b), "%s (%+d)" % (pc(c), round(c * 100) - round(b * 100)), c >= b))
        ro = _drafter_role(a)
        dup = sum(1 for x in mine if _drafter_role(x) == ro)
        out.append(("역할: %s" % _DR_ROLE_KO.get(ro, "만능형"), "%d명째" % (dup + 1) if dup else "새 역할", not dup))
        if a in _lg_sig(T[t], len(mine)):
            out.insert(0, ("%s 선수의 장기 캐릭터" % _LG_T[T[t]][6][len(mine)], "장기", True))
        elif a in _LG_T[T[t]][5].split():
            out.append(("팀이 즐겨 쓰는 캐릭터", "단골", True))
        if _LG_PLAN[plan][2].get(ro, 0.0) > 0.03 or plan == "wild":
            out.insert(1, ("오늘의 작전: %s" % _LG_PLAN[plan][1], _LG_PLAN[plan][0], True))
    who = T[1 - t] if ban else T[t]
    s0 = _lg_score_of(mode, a, who, mine, foes, ban, plan)
    alt = sorted(((_lg_score_of(mode, x, who, mine, foes, ban, plan), x) for x in _lg_ids() if x not in un and x != a), reverse=True)[:3]
    return out[:6], [(x, v - s0) for v, x in alt]


def _lg_prob(la, lb, mode):
    """조합만 보고 낸 왼쪽 팀 예상 승률"""
    m = "knockout" if mode == "default" else mode
    x = 0.0
    for a in la:
        for b in lb:
            p = max(0.04, min(0.96, _lg_pw(a, b, m)))
            x += math.log(p / (1 - p))
    return 1.0 / (1.0 + math.exp(-x * 0.09)) if la and lb else 0.5


# ---------------- 경기장 ----------------
def _lg_world(screen, font, kc, mode, la, lb, mp, T=(0, 1)):
    _BS_OFF[0] = False
    globals()["_BOSS_NEXT"] = False
    _RL[0] = _CO[0] = _RL_ME[0] = None
    w = World(screen, font, mode=mode, two_players=False, practice_pair=None, competitive_lineups=None, competitive_loadouts=None, key_config=kc, is_3p=False, is_training=False, training_brawler=None)
    w.grid = GridMap(mode=mode, map_data=mp)
    _bs_relocate(w)
    old = {t: [p for p in w.players if p.team == t] for t in (0, 1)}
    P = []
    for i in range(3):                                                            # 번갈아 세워 어느 쪽도 먼저 움직이는 이득이 없게
        for t, L in ((0, la), (1, lb)):
            o = old[t][i]
            p = w.create_player(_LG_T[T[t]][6][i], t, vec2(o.pos.x, o.pos.y), L[i], is_human=False, loadout=random_loadout_for_brawler(L[i]))
            p.lane, p.control = o.lane, None
            p._lg = (t, i)
            p.name = _LG_T[T[t]][6][i]
            p._bs_force_pro = True
            P.append(p)
    w.players[:] = P
    w.humans, w.human = [], None
    w._stats_recorded_for_this_match = True
    w._lg = {"kills": [], "ev": [], "gems": 0, "cd": False, "goal": [0, 0], "zone": 0, "low": 0.0, "first": False, "col": (_LG_T[T[0]][2], _LG_T[T[1]][2])}
    w.draw_subtitles = lambda *a, **k: None
    w.draw_hud = lambda: None
    w.cam_control = "none"
    return w


_lg_kill_prev = World.on_kill


def _lg_on_kill(self, attacker, victim):
    r = _lg_kill_prev(self, attacker, victim)
    g = self.__dict__.get("_lg")
    if g is not None and victim.__dict__.get("_lg"):
        o = attacker
        if o is not None and not o.__dict__.get("_lg"):                            # 소환수가 쓰러뜨리면 주인을 찾음
            o = getattr(attacker, "owner", None) or getattr(attacker, "summoner", None)
        a = o.__dict__.get("_lg") if o is not None and hasattr(o, "__dict__") else None
        if a is not None and a[0] == victim._lg[0]:
            a = None
        if a is None:                                                              # 독·장판·폭발처럼 때린 사람이 비어 있으면 6초 안에 마지막으로 때린 상대 선수
            h = victim.__dict__.get("_lg_hit")
            if h is not None and self.time - h[0] < 6.0:
                a = h[1]
        g["kills"].append((self.time, a, victim._lg, vec2(victim.pos)))
        n = sum(1 for k in g["kills"] if k[1] == a and self.time - k[0] < 4.5) if a else 0
        g["ev"].append(("kill", self.time, a, victim._lg, n))
    return r


World.on_kill = _lg_on_kill


def _lg_k(p):
    """상대 선수를 쓰러뜨린 수 (소환수를 잡은 건 안 셈)"""
    g = p.__dict__.get("_lg")
    return sum(1 for k in p.world._lg["kills"] if k[1] == g) if g else 0


def _lg_score(w):
    """화면에 보일 모드 점수 (왼쪽, 오른쪽)"""
    if w.mode == "gemgrab":
        return tuple(sum(getattr(p, "gems_count", 0) for p in w.players if p.team == t and p.alive) for t in (0, 1))
    if w.mode == "hotzone":
        return tuple(int(w.hotzone_progress.get(t, 0)) for t in (0, 1))
    if w.mode == "yujunball" and w.yb is not None:
        return tuple(w.yb["score"][t] for t in (0, 1))
    return tuple(sum(1 for p in w.players if p.team == t and p.alive and p.__dict__.get("_lg")) for t in (0, 1))


def _lg_live(w, base):
    """지금 왼쪽 팀이 이길 확률"""
    x = math.log(base / (1 - base)) * (0.9 if w.time_in_round < 10 else 0.5)
    H = [sum(max(0.0, p.hp) / max(1.0, p.max_hp) for p in w.players if p.team == t and p.alive and p.__dict__.get("_lg")) for t in (0, 1)]
    a, b = _lg_score(w)
    if w.mode == "default":
        x += (H[0] - H[1]) * 1.15
    else:
        x += (H[0] - H[1]) * 0.35
        if w.mode == "gemgrab":
            x += (a - b) * 0.24
            if w.gem_countdown_active:
                x += (2.4 if w.gem_countdown_team == 0 else -2.4) * (1.6 - w.gem_countdown_timer / 15.0)
        elif w.mode == "hotzone":
            x += (a - b) / 26.0 * (1 + max(a, b) / 90.0)
        else:
            x += (a - b) * 1.7
    return max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-x))))


def _lg_winner(w):
    r = w.round_winner if w.round_winner in (0, 1) else getattr(w, "match_winner", None)
    if r in (0, 1):
        return r
    a, b = _lg_score(w)
    if a == b:
        a, b = [sum(p.hp / max(1.0, p.max_hp) for p in w.players if p.team == t and p.alive) for t in (0, 1)]
    return 0 if a >= b else 1


# ---------------- 해설 ----------------
_LG_CAST = (("장단이", "samul", (255, 140, 110)), ("부엉이", "owl", (150, 150, 255)))          # 캐스터, 해설
_LG_SAY = {
    "ban": ["{t}, {c} 금지! 만나기 싫었나 봅니다", "{c} 자릅니다. 상대 핵심을 지우네요", "{c} 밴! 예상했던 그림이에요"],
    "banfav": ["{c} 밴! {o}의 간판을 잘라 냈습니다", "이건 저격 밴이죠. {o} 표정이 굳겠는데요"],
    "pick": ["{t}, {c} 가져갑니다", "{c} 나왔습니다! {p} 선수가 잡아요", "{p} 선수의 {c}, 기대되네요"],
    "pickfav": ["역시 {t}! {c}는 못 참죠", "{c}! {t} 하면 이 캐릭터 아닙니까"],
    "counter": ["{c}! 상대 조합을 제대로 받아쳤습니다", "여기서 {c}를 꺼내네요. 상성을 노렸어요"],
    "last": ["마지막 픽 {c}, 조합이 완성됩니다"],
    "go": ["자, 시작합니다!", "양 팀 출발했습니다!", "경기 시작! 초반 자리 싸움부터 보시죠"],
    "first": ["첫 킬은 {p} 선수!", "{p}, 먼저 하나 끊어 냅니다!"],
    "kill": ["{p}, {v}를 잡았습니다", "{p} 선수의 {c}, 깔끔하네요", "{v} 쓰러졌습니다!"],
    "double": ["{p} 더블 킬!! 미쳤습니다!", "둘을 한꺼번에! {p}!!"],
    "triple": ["트리플 킬!!! {p}, 경기를 혼자 끝냅니다!!!", "전멸입니다!! {p} 선수!!!"],
    "gem": ["{t} 젬 10개! 카운트다운 들어갑니다!", "{t}, 이제 지키기만 하면 됩니다!"],
    "gembreak": ["카운트다운이 끊겼습니다! 아직 몰라요!", "막아 냈어요! 경기가 다시 열립니다"],
    "goal": ["고오오올!! {t}의 득점!", "들어갔습니다!! {t}!!"],
    "zone": ["{t}, 핫 존 절반을 넘겼습니다", "{t}가 가운데를 꽉 잡고 있어요"],
    "zone90": ["{t} 90%! 이제 정말 얼마 안 남았습니다!"],
    "swing": ["분위기가 {t} 쪽으로 넘어왔습니다!", "순식간에 {t}가 유리해졌어요"],
    "quiet": ["서로 거리를 재고 있네요", "{p} 선수, 자리 잡는 게 좋습니다", "한 번의 실수가 크게 돌아올 수 있어요", "팽팽합니다. 누가 먼저 들어갈까요?"],
    "win": ["{t}가 이번 판을 가져갑니다!", "{t} 승리! 멋진 경기였습니다"],
    "set": ["{t}, 세트를 따냅니다!!"],
    "match": ["{t}!!! 승리를 확정 짓습니다!!!"],
}
_LG_SAY2 = {
    "go": ["경기장이 달아오릅니다! 출발!", "자리 잡기부터 치열합니다, 시작!", "양 팀 선수들, 가운데로 달려 나갑니다!", "이번 판은 누가 가져갈까요? 시작합니다!"],
    "first": ["선취점은 {p} 선수의 몫입니다!", "{p}! 첫 교전에서 바로 결과를 냅니다!", "먼저 웃는 건 {p} 선수네요!"],
    "kill": ["{v}, 여기서 잘립니다!", "{p}! 도망갈 길을 안 줬어요", "{c} 앞에서 버티기는 어렵죠, {v} 아웃!", "{p} 선수, 마무리가 정확합니다", "{v} 선수, 한 발 늦었습니다", "이건 {p} 선수가 잘 기다렸어요", "{p}, 빈틈을 안 놓칩니다!"],
    "double": ["{p} 연속 처치!! 손이 안 멈춥니다!", "한 명 더! {p}, 더블 킬!!", "{p}가 전장을 휩씁니다!!"],
    "triple": ["{p}!!! 셋 다 쓸어 담았습니다!!!", "믿기지 않는 장면입니다! {p}, 트리플!!!"],
    "gem": ["{t} 젬이 다 모였습니다! 상대는 지금 들어가야 해요!", "카운트다운! {t}, 뒤로 빠지면서 시간을 씁니다"],
    "gembreak": ["젬이 쏟아집니다! 처음부터 다시예요!", "역전의 문이 열렸습니다!"],
    "goal": ["골망이 흔들립니다!! {t}!!", "{t}, 기어이 뚫어 냅니다! 골!!", "이건 못 막습니다! {t} 득점!!"],
    "zone": ["{t}, 점령 절반! 슬슬 상대가 급해집니다"],
    "zone90": ["{t}, 한 걸음 남았습니다! 몸으로라도 막아야 해요!"],
    "win": ["{t}, 이번 판의 주인입니다!", "판을 {t}가 접수합니다!", "{t}! 끝까지 집중력을 지켰습니다"],
    "set": ["세트는 {t}! 준비한 게 그대로 나왔어요!!", "{t}, 세트 스코어를 올립니다!!"],
    "match": ["경기 끝!!! 오늘의 승자는 {t}!!!", "{t}, 환호해도 됩니다!!! 승리!!!"],
    "ban": ["{c}, 이번 세트에서는 못 봅니다", "{t}의 선택은 {c} 금지"],
    "pick": ["{t}의 카드는 {c}!", "{c} 등장! {p} 선수가 맡습니다"],
}
for _k, _v in _LG_SAY2.items():
    _LG_SAY[_k] = _LG_SAY[_k] + _v


_LG_USED = []                                                                     # 최근에 한 말 (경기가 바뀌어도 이어짐)


def _lg_said(s):
    if s in _LG_USED:
        _LG_USED.remove(s)
    _LG_USED.append(s)
    del _LG_USED[:-220]


class _LgCast:
    """자막 해설: 급한 말이 먼저, 같은 말은 되풀이하지 않음"""

    def __init__(self, R):
        self.R, self.cur, self.last, self.used = R, None, 0.0, _LG_USED

    def say(self, k, pr=1, **kw):
        now = _bs_time.time()
        if self.cur is not None and now - self.cur[3] < (0.9 if pr > self.cur[2] else 3.6):        # 더 급한 말만 끼어듦
            return
        L = [s for s in _LG_SAY[k] if s not in self.used] or sorted(_LG_SAY[k], key=self.used.index)[:max(1, len(_LG_SAY[k]) // 2)]      # 다 썼으면 가장 오래된 말부터
        s = self.R.choice(L)
        _lg_said(s)
        who = 0 if k in ("go", "first", "double", "triple", "goal", "gem", "win", "set", "match", "ban", "pick") else 1
        self.nxt = None
        self.cur = (who, _lg_josa(s.format(**kw)), pr, now)

    def talk(self, L, pr=1, who=1):
        """상황 분석: L = [(주제, 문장)]. 최근에 한 주제는 피함. 말했으면 True"""
        now = _bs_time.time()
        if self.cur is not None and pr <= self.cur[2] or self.cur is not None and now - self.cur[3] < 0.6:
            if self.__dict__.get("nxt") or now - self.cur[3] < 2.6 + 0.075 * len(self.cur[1]) + 1.6:      # 다 읽고 한숨 돌릴 틈
                return False
        old = self.__dict__.setdefault("topic", [])
        L = [q for q in L if q[0] not in old and q[1] not in self.used]
        if not L:
            return False
        k, t = L[0] if self.R.random() < 0.6 else self.R.choice(L)                    # 앞쪽일수록 지금 중요한 이야기
        old.append(k)
        del old[:-5]
        _lg_said(t)
        q = re.split(r"(?<=[.!]) ", _lg_josa(t), maxsplit=1)
        self.cur, self.nxt = (who, q[0].rstrip("."), pr, now), (q[1].rstrip(".") if len(q) > 1 else None)
        return True

    def draw(self, sc, y=None, x=None):
        if self.cur is None or not _LG_SET["cast"]:
            return
        who, s, pr, t0 = self.cur
        u = _bs_time.time() - t0
        life = _lgw_life(s)
        if u > life:
            if self.__dict__.get("nxt"):                                           # 뒷문장은 앞 자막이 끝난 뒤 따로
                self.cur, self.nxt = (who, self.nxt, pr, _bs_time.time()), None
            return
        nm, art, col = _LG_CAST[who]
        f = _ui_font_big(34)
        im = f.render(s, True, (255, 255, 255))
        W = im.get_width() + 190
        x = (WIDTH // 2 - W // 2) if x is None else x
        y = (HEIGHT - 128 if y is None else y) + int(70 * max(0.0, 1 - u / 0.16) ** 2) + int(70 * max(0.0, (u - life + 0.2) / 0.2))
        r = pygame.Rect(x, y, W, 78)
        pygame.draw.polygon(sc, (12, 14, 34), [(r.x + 26, r.y), (r.right, r.y), (r.right - 26, r.bottom), (r.x, r.bottom)])
        pygame.draw.polygon(sc, col, [(r.x + 26, r.y), (r.x + 142, r.y), (r.x + 116, r.bottom), (r.x, r.bottom)])
        h = _hero(art, 112)
        if h is not None:
            b = abs(math.sin(u * 9)) * 6 if u < 1.6 else 0                          # 말하는 동안 통통
            sc.blit(h, h.get_rect(midbottom=(r.x + 72, int(r.bottom + 4 - b))))
        sc.blit(im, (r.x + 156, r.centery - im.get_height() // 2))


def _lg_josa(s):
    """'가/는/를/와' 를 앞 글자 받침에 맞춤"""
    out = []
    for i, ch in enumerate(s):
        if i and ch in "가는를" and not (ch == "는" and s[i - 1] in "없있맞막죽찾잡먹같않받닫쫓싶좋") and not (ch == "가" and s[i - 1] == "뭔") and (i + 1 == len(s) or s[i + 1] in " ,!.?") and "가" <= s[i - 1] <= "힣" and (ord(s[i - 1]) - 0xAC00) % 28:
            ch = {"가": "이", "는": "은", "를": "을"}[ch]
        out.append(ch)
    return "".join(out)


# ---------------- 그림 조각 ----------------
_LG_ART = {}


_LG_SHP = [
    [(0.10, 0.10), (0.5, 0.02), (0.90, 0.10), (0.92, 0.58), (0.5, 0.98), (0.08, 0.58)],                                    # 방패
    [(0.5 + 0.48 * math.cos(math.tau * i / 28), 0.5 + 0.48 * math.sin(math.tau * i / 28)) for i in range(28)],           # 원
    [(0.5 + 0.50 * math.sin(math.tau * i / 6), 0.5 + 0.50 * math.cos(math.tau * i / 6)) for i in range(6)],              # 육각
    [(0.5 + 0.50 * math.cos(math.tau * i / 4), 0.5 + 0.50 * math.sin(math.tau * i / 4)) for i in range(4)],              # 마름모
    [(0.5 + (0.50 if i % 2 else 0.40) * math.sin(math.tau * i / 24), 0.5 + (0.50 if i % 2 else 0.40) * math.cos(math.tau * i / 24)) for i in range(24)],   # 톱니
    [(0.06, 0.04), (0.94, 0.04), (0.94, 0.98), (0.5, 0.80), (0.06, 0.98)],                                                  # 깃발
]


def _lg_logo(t, s):
    """팀 문양: 틀 + 무늬 + 마스코트. 팀마다 조합이 다름"""
    k = (t, s)
    im = _LG_ART.get(k)
    if im is None:
        _, _, col, art, *_ = _LG_T[t]
        Z = 2
        S_ = s * Z
        sh = _LG_SHP[0 if t < 8 else (t * 5 + t // 6) % 6]
        b = pygame.Surface((S_, S_), pygame.SRCALPHA)
        P = lambda m: [(S_ * (0.5 + (x - 0.5) * m), S_ * (0.5 + (y - 0.5) * m)) for x, y in sh]
        dk, md, lt = (tuple(int(c * v) for c in col) for v in (0.36, 0.56, 0.74))
        pygame.draw.polygon(b, (12, 14, 32), P(1.0))
        pygame.draw.polygon(b, col, P(0.93))
        pt = pygame.Surface((S_, S_), pygame.SRCALPHA)
        pt.fill(dk)
        n = 0 if t < 8 else t % 5
        if n == 1:
            for i in range(-6, 12, 2):
                pygame.draw.polygon(pt, md, [(S_ * i / 8, 0), (S_ * (i + 1) / 8, 0), (S_ * (i + 5) / 8, S_), (S_ * (i + 4) / 8, S_)])
        elif n == 2:
            for i in range(12):
                a0, a1 = math.tau * i / 12, math.tau * (i + 0.5) / 12
                pygame.draw.polygon(pt, md, [(S_ / 2, S_ / 2), (S_ / 2 + S_ * math.cos(a0), S_ / 2 + S_ * math.sin(a0)), (S_ / 2 + S_ * math.cos(a1), S_ / 2 + S_ * math.sin(a1))])
        elif n == 3:
            for i in range(3):
                y = S_ * (0.30 + 0.24 * i)
                pygame.draw.lines(pt, md, False, [(0, y + S_ * 0.2), (S_ / 2, y), (S_, y + S_ * 0.2)], int(S_ * 0.09))
        elif n == 4:
            pygame.draw.rect(pt, md, (0, 0, S_ // 2, S_ // 2))
            pygame.draw.rect(pt, md, (S_ // 2, S_ // 2, S_ // 2, S_ // 2))
        mk = pygame.Surface((S_, S_), pygame.SRCALPHA)
        pygame.draw.polygon(mk, (255, 255, 255, 255), P(0.80))
        pt.blit(mk, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        b.blit(pt, (0, 0))
        im = pygame.transform.smoothscale(b, (s, s))
        a, _, n = art.partition(":")
        q = _hero(n, int(s * 0.74)) if a == "hero" else _zb_load(n) if a == "zb" else _rd_art(n, 0)
        if q is not None:
            z = min(s * 0.80 / q.get_width(), s * 0.76 / q.get_height())
            q = pygame.transform.smoothscale(q, (int(q.get_width() * z), int(q.get_height() * z)))
            im.blit(q, q.get_rect(center=(s // 2, int(s * 0.50))))
        _LG_ART[k] = im
    return im


def _lg_face(a, s):
    k = ("f", a, s)
    if k not in _LG_ART:
        F = [q for q in _LG_ART if q[0] == "f"]
        if len(F) > 110:                                                           # 시즌을 오래 봐도 메모리가 안 쌓이게 오래된 얼굴부터 버림
            for q in F[:55]:
                _LG_ART.pop(q, None)
                _HERO_IMG.pop((q[1], q[2], False), None)
        _LG_ART[k] = _hero(a, s) or _v100_face(a, int(s * 0.86), False)
    return _LG_ART[k]


def _lg_skew(sc, col, r, k=22, w=0):
    pygame.draw.polygon(sc, col, [(r.x + k, r.y), (r.right + k, r.y), (r.right - k, r.bottom), (r.x - k, r.bottom)], w)


def _lg_t(sc, s, pos, size, col=(255, 255, 255), al="c", mw=None, sh=True):
    """글자: al = l/c/r, mw 를 넘으면 줄임"""
    k = ("t", s, size, col, mw, sh)
    im = _LG_ART.get(k)
    if im is None:
        if len(_LG_ART) > 900:
            for q in [q for q in _LG_ART if q[0] == "t"][:400]:
                del _LG_ART[q]
        f = _ui_font_big(size)
        a = f.render(s, True, col)
        im = pygame.Surface((a.get_width() + 4, a.get_height() + 5), pygame.SRCALPHA)
        if sh:
            im.blit(f.render(s, True, (8, 10, 24)), (3, 4))
        im.blit(a, (1, 0))
        if mw and im.get_width() > mw:
            im = pygame.transform.smoothscale(im, (mw, max(1, im.get_height() * mw // im.get_width())))
        _LG_ART[k] = im
    x = pos[0] - (im.get_width() // 2 if al == "c" else im.get_width() if al == "r" else 0)
    sc.blit(im, (int(x), int(pos[1])))
    return im.get_width()


def _lg_split(sc, a, b, now, dark=0.45):
    """두 팀 색으로 비스듬히 갈라진 배경"""
    k = ("bg", a, b)
    im = _LG_ART.get(k)
    if im is None:
        for q in [q for q in _LG_ART if q[0] == "bg"]:
            del _LG_ART[q]
        im = pygame.Surface((WIDTH, HEIGHT)).convert()
        for t, sg in ((a, 0), (b, 1)):
            c = _LG_T[t][2]
            for i in range(18):
                u = i / 17.0
                x0, x1 = (WIDTH * (0.5 - 0.5 * u), WIDTH * (0.5 - 0.5 * u) + 60) if sg == 0 else (WIDTH * (0.5 + 0.5 * u) - 60, WIDTH * (0.5 + 0.5 * u))
                e = 0.18 + 0.42 * u
                cc = tuple(int(v * e + 10) for v in c)
                P = [(x0 + 150, 0), (x1 + 150, 0), (x1 - 150, HEIGHT), (x0 - 150, HEIGHT)]
                pygame.draw.polygon(im, cc, [(-400, 0), (x1 + 150, 0), (x1 - 150, HEIGHT), (-400, HEIGHT)] if sg == 0 else [(x0 + 150, 0), (WIDTH + 400, 0), (WIDTH + 400, HEIGHT), (x0 - 150, HEIGHT)])
        for t, x in ((a, WIDTH * 0.2), (b, WIDTH * 0.8)):                            # 크게 비치는 문양
            q = _lg_logo(t, 620).copy()
            q.set_alpha(34)
            im.blit(q, q.get_rect(center=(int(x), HEIGHT // 2)))
        pygame.draw.polygon(im, (255, 255, 255), [(WIDTH // 2 + 146, 0), (WIDTH // 2 + 154, 0), (WIDTH // 2 - 146, HEIGHT), (WIDTH // 2 - 154, HEIGHT)])
        _LG_ART[k] = im
    sc.blit(im, (0, 0))
    for i in range(26):                                                            # 떠오르는 빛
        x = (i * 397 + 60 * math.sin(now * 0.7 + i)) % WIDTH
        y = HEIGHT - (now * (40 + i * 5 % 60) + i * 173) % (HEIGHT + 60)
        pygame.draw.circle(sc, _LG_T[a if x < WIDTH / 2 else b][2], (int(x), int(y)), 2 + i % 3)


class _LgQuit(Exception):
    pass


class _LgBtns:
    """화면 아래 조작 줄. 어느 화면에서나 같은 자리"""

    def __init__(self):
        self.L = []

    def draw(self, sc, ui, L, y=None):
        """L: [(이름, 글자, 강조)]"""
        Y = HEIGHT - 66 if y is None else y
        c = _lg_layer("btn", (WIDTH, 60), tuple(L), self._row(L))
        self.L = [(k, r.move(0, Y - 2)) for k, r in c[2]]
        sc.blit(c[1], (0, Y - 2))

    def _row(self, L):
        return lambda sc: self._draw(sc, L)

    def _draw(self, sc, L):
        y = 2
        out = []
        x = WIDTH - 16
        for k, s, on in reversed(L):
            w = max(74, _ui_font_big(24).size(s)[0] + 34)
            x -= w + 8
            r = pygame.Rect(x, y, w, 54)
            pygame.draw.rect(sc, (70, 110, 240) if on else (18, 22, 46), r, border_radius=16)
            pygame.draw.rect(sc, (200, 214, 255) if on else (86, 96, 140), r, 2, border_radius=16)
            _lg_t(sc, s, (r.centerx, r.y + 11), 24, (255, 255, 255))
            out.append((k, r.inflate(6, 12)))
        return out

    def hit(self, pos):
        return next((k for k, r in self.L if r.collidepoint(pos)), None)


def _lg_events(bt, keys=()):
    """공통 입력. 반환 [(종류, 값)]"""
    out = []
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                out.append(("btn", "quit"))
            elif ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                out.append(("btn", "ok"))
            else:
                out.append(("key", ev.key))
        elif ev.type == pygame.MOUSEBUTTONDOWN:
            b = getattr(ev, "button", 1)
            if b in (4, 5):
                out.append(("wheel", (1 if b == 4 else -1, ev.pos)))
            elif b == 1:
                k = bt.hit(ev.pos)
                out.append(("btn", k) if k else ("down", ev.pos))
        elif ev.type == pygame.MOUSEBUTTONUP and getattr(ev, "button", 1) == 1:
            out.append(("up", ev.pos))
        elif ev.type == pygame.MOUSEMOTION and ev.buttons[0]:
            out.append(("drag", ev.pos))
    return out


def _lg_ask_quit(screen, ui):
    """나가기 확인"""
    clk = pygame.time.Clock()
    bg = GLASSUI.blurred(screen, None, 12, 0.45)
    a, b = pygame.Rect(WIDTH // 2 - 430, 560, 410, 110), pygame.Rect(WIDTH // 2 + 20, 560, 410, 110)
    while True:
        clk.tick(60)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN:
                return ev.key in (pygame.K_RETURN,)
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if a.collidepoint(ev.pos):
                    return False
                if b.collidepoint(ev.pos):
                    return True
        ui.update_mouse()
        screen.blit(bg, (0, 0))
        ui.text(screen, "중계를 그만 볼까요?", (WIDTH // 2, 400), 64, (255, 255, 255), center=True)
        ui.button(screen, a, "계속 보기", "lg_qa", (49, 130, 246), size=40)
        ui.button(screen, b, "나가기", "lg_qb", (150, 66, 84), size=40)
        pygame.display.flip()


# ---------------- 경기 소개 · 승부 예측 ----------------
def _lg_intro(screen, m):
    """팀 소개. 이길 팀을 눌러 예측"""
    ui = _ui_for_screen()
    ui.enter()
    clk, bt = pygame.time.Clock(), _LgBtns()
    a, b = m["t"]
    t0 = _bs_time.time()
    R = [pygame.Rect(150, 800, 560, 110), pygame.Rect(WIDTH - 710, 800, 560, 110)]
    _sfx("vs", 1.0)
    while True:
        clk.tick(60)
        now = _bs_time.time()
        u = now - t0
        for k, v in _lg_events(bt):
            if k == "btn" and v == "quit":
                if _lg_ask_quit(screen, ui):
                    raise _LgQuit
            elif k == "btn" and v in ("ok", "go") and u > 0.5:
                return
            elif k == "down":
                for i, r in enumerate(R):
                    if r.collidepoint(v):
                        m["guess"] = i
                        _sfx("pick", 0.9)
                        _sfx("cheer", 0.5)
        ui.update_mouse()
        _lg_split(screen, a, b, now)
        z = max(0.0, 1 - u / 0.45) ** 3
        for i, t in enumerate((a, b)):
            nm, tag, col, _, ds, _, pl = _LG_T[t]
            x = int((430 if i == 0 else WIDTH - 430) + (-1 if i == 0 else 1) * 900 * z)
            q = _lg_logo(t, 330)
            screen.blit(q, q.get_rect(center=(x, 330 + int(8 * math.sin(now * 2 + i)))))
            _lg_t(screen, nm, (x, 506), 72)
            _lg_t(screen, "%s   대표 작전: %s" % (ds, _LG_PLAN[_lgh_plan(t)][0]), (x, 600), 29, (240, 240, 250))
            _lg_t(screen, "    ".join("%s (%s)" % (q, _LGB_TRAIT[_lgb_trait(t, j)][0]) for j, q in enumerate(pl)), (x, 660), 29, tuple(min(255, c + 70) for c in col))
            c = int(_lg_rec()["cup"].get(tag, 0) or 0)
            if c:
                _lg_t(screen, "우승 %d번" % c, (x, 722), 30, (255, 226, 120))
            on = m.get("guess") == i
            ui.button(screen, R[i].move(x - (430 if i == 0 else WIDTH - 430), 0), "이 팀이 이긴다!" if on else "승리 예측", "lg_g%d" % i, col if on else (40, 46, 84), size=40)
        h_ = _lgc_h2h(a, b)
        if sum(h_):
            _lg_t(screen, "상대 전적  %d : %d" % h_, (WIDTH // 2, 560), 36, (255, 232, 150))
        for i, s in enumerate(m.get("pts") or ()):                                 # 관전 포인트
            e = min(1.0, max(0.0, u - 0.8 - i * 0.35) / 0.25)
            if e > 0:
                r = pygame.Rect(0, 0, int(620 * e), 46)
                r.center = (WIDTH // 2, 944 + i * 52)
                pygame.draw.rect(screen, (12, 14, 34), r, border_radius=16)
                if e >= 1:
                    _lg_t(screen, s, (r.centerx, r.y + 7), 27, (255, 236, 170), mw=590)
        s = 1 + 2.2 * max(0.0, 1 - max(0.0, u - 0.3) / 0.22) if u > 0.3 else 0
        if s:
            _lg_t(screen, "VS", (WIDTH // 2, int(420 - 60 * s)), int(120 * s) // 6 * 6, (255, 255, 255))
        _lg_t(screen, m["title"], (WIDTH // 2, 40), 46, (255, 236, 170))
        _lg_t(screen, "%s  ·  밴 4  ·  한 번 쓴 캐릭터는 다음 세트에서 못 씀" % ("규칙: %s" % _LGX_RULE[m["ru"]][0] if m["ru"] != "off" else "세트 1개" if m["need"] == 1 else "%d세트 먼저 따면 승리" % m["need"]), (WIDTH // 2, 104), 28, (226, 232, 250))
        bt.draw(screen, ui, [("quit", "나가기", False), ("go", "밴픽 보러 가기", True)])
        pygame.display.flip()


# ---------------- 밴픽 ----------------
_LG_ORD = [("b", 0), ("b", 1), ("b", 0), ("b", 1), ("p", 0), ("p", 1), ("p", 1), ("p", 0), ("p", 0), ("p", 1)]


def _lg_box(sc, r, title=None):
    pygame.draw.rect(sc, (13, 16, 36), r, border_radius=24)
    pygame.draw.rect(sc, (66, 74, 118), r, 2, border_radius=24)
    if title:
        _lg_t(sc, title, (r.x + 22, r.y + 10), 25, (255, 232, 150), al="l")


def _lg_drpanel(sc, m, mode, T, picks, H, view, pb, cast, now):
    """밴픽 아래 판: 이번 선택의 근거 · 조합 예상 승률과 단계별 변화 · 상성표"""
    A, B_, C = pygame.Rect(64, 686, 800, 322), pygame.Rect(878, 686, 470, 322), pygame.Rect(1362, 686, 554, 322)
    q = H[len(H) - 1 if view is None else view] if H else None
    if q is None:
        _lg_box(sc, A, "선택 근거")
        _lg_t(sc, "밴 4번, 픽 6번. 첫 픽은 두 팀이 동시에 공개. 고를 때마다 왜 골랐는지 여기 나와요", (A.centerx, A.centery - 10), 28, (206, 214, 240))
    else:
        kind, t, a, (why, alt), pr = q
        n = (len(H) if view is None else view + 1)
        col = tuple(min(255, c + 50) for c in _LG_T[T[t]][2])
        _lg_box(sc, A)
        _lg_t(sc, "%d번째  %s  %s" % (n, _LG_T[T[t]][0], "밴" if kind == "b" else "픽"), (A.x + 22, A.y + 10), 25, col, al="l")
        f = _lg_face(a, 150)
        sc.blit(f, f.get_rect(midbottom=(A.x + 100, A.y + 212)))
        if kind == "b":
            pygame.draw.line(sc, (255, 70, 80), (A.x + 44, A.y + 200), (A.x + 156, A.y + 70), 9)
        _lg_t(sc, _lg_nm(a), (A.x + 100, A.y + 216), 28, mw=176)
        for i, (x, v, ok) in enumerate(why):
            y = A.y + 50 + i * 35
            pygame.draw.circle(sc, (96, 226, 140) if ok else (255, 120, 110), (A.x + 212, y + 16), 7)
            _lg_t(sc, x, (A.x + 232, y), 25, (232, 236, 250), al="l", mw=410, sh=False)
            _lg_t(sc, v, (A.right - 22, y), 26, (140, 245, 170) if ok else (255, 160, 150), al="r", mw=140)
        if alt:
            _lg_t(sc, "다른 후보   " + "    ".join("%s (%+.1f점)" % (_lg_nm(x), v * 100) for x, v in alt), (A.x + 22, A.bottom - 48), 23, (176, 186, 220), al="l", mw=A.w - 44, sh=False)
    _lg_box(sc, B_, "조합 예상 승률")
    for t, x, al in ((0, B_.x + 22, "l"), (1, B_.right - 22, "r")):
        _lg_t(sc, "%d%%" % (round(pb * 100) if t == 0 else 100 - round(pb * 100)), (x, B_.y + 42), 54, tuple(min(255, c + 60) for c in _LG_T[T[t]][2]), al=al)
        _lg_t(sc, _LG_T[T[t]][0], (x, B_.y + 108), 21, (200, 208, 236), al=al, sh=False)
    g = pygame.Rect(B_.x + 24, B_.y + 146, B_.w - 48, 138)
    pygame.draw.rect(sc, (7, 9, 22), g, border_radius=10)
    pygame.draw.line(sc, (80, 88, 130), (g.x, g.centery), (g.right, g.centery), 2)
    P = [(g.x + 14, g.centery)] + [(g.x + 14 + (g.w - 28) * (i + 1) / 10.0, g.bottom - g.h * max(0.04, min(0.96, h[4]))) for i, h in enumerate(H)]
    for a, b in zip(P, P[1:]):
        pygame.draw.line(sc, _LG_T[T[0 if (a[1] + b[1]) / 2 <= g.centery else 1]][2], a, b, 5)
    for i, b in enumerate(P[1:]):
        pygame.draw.circle(sc, _LG_T[T[H[i][1]]][2], (int(b[0]), int(b[1])), 8)
        if (view if view is not None else len(H) - 1) == i:
            pygame.draw.circle(sc, (255, 255, 255), (int(b[0]), int(b[1])), 11, 3)
    _lg_t(sc, "밴 4번", (g.x + g.w * 0.22, g.bottom + 4), 19, (160, 170, 204), sh=False)
    _lg_t(sc, "픽 6번", (g.x + g.w * 0.72, g.bottom + 4), 19, (160, 170, 204), sh=False)
    _lg_box(sc, C, "맞대결 예상 승률 (왼쪽 팀 기준)")
    for j in range(3):
        for t in (0, 1):
            c = (C.x + 56, C.y + 128 + j * 66) if t == 0 else (C.x + 176 + j * 150, C.y + 70)
            if j < len(picks[t]):
                f = _lg_face(picks[t][j], 54)
                sc.blit(f, f.get_rect(center=c))
            else:
                _lg_t(sc, "?", (c[0], c[1] - 20), 32, (110, 120, 160))
        for k in range(3):
            r = pygame.Rect(C.x + 104 + k * 150, C.y + 100 + j * 66, 142, 58)
            if j < len(picks[0]) and k < len(picks[1]):
                v = _lg_vs(picks[0][j], [picks[1][k]], mode)
                e = min(1.0, abs(v - 0.5) * 3.2)
                w = _LG_T[T[0 if v >= 0.5 else 1]][2]
                pygame.draw.rect(sc, tuple(int(28 + (x * 0.75 - 28) * e) for x in w), r, border_radius=12)
                _lg_t(sc, "%d%%" % round(v * 100), (r.centerx, r.y + 9), 30)
            else:
                pygame.draw.rect(sc, (24, 28, 52), r, border_radius=12)


def _lg_draft(screen, m, cast):
    """한 세트의 밴픽을 보여 주며 진행. 반환 (왼쪽 셋, 오른쪽 셋)"""
    ui = _ui_for_screen()
    ui.enter()
    clk, bt = pygame.time.Clock(), _LgBtns()
    T, R, mode = m["t"], m["R"], m["mode"]
    fl = (m["set"] + m.setdefault("coin", R.randrange(2))) % 2                                                              # 세트마다 먼저 고르는 팀이 바뀜
    ORD = [(k, s ^ fl) for k, s in _LG_ORD]
    bans, picks, pt = [], ([], []), {}
    m["bans"] = bans
    pool = m["pool"] = _lg_pool(R, mode, T[0], T[1], m["used"])
    out_ = set(_lg_ids()) - pool
    PL = m["plan"] = [_lgh_pick(R, T[0]), _lgh_pick(R, T[1])]                                    # 두 팀의 작전 (세트마다 새로)
    _bs_music("battle")
    i, clock, skip = 0, 0.0, False
    think = 0.9 if _LG_SET["man"] else 1.5
    go1, H, view = False, [], None                                                # 직접 넘기기 신호, 단계별 기록, 다시 보고 있는 단계
    cnt = [None, 0.0]
    pb = 0.5
    last = _bs_time.time()
    done = 0.0
    while True:
        clk.tick(60)
        now = _bs_time.time()
        dt, last = min(0.1, now - last), now
        for k, v in _lg_events(bt):
            if k == "btn":
                if v == "quit":
                    if _lg_ask_quit(screen, ui):
                        raise _LgQuit
                    last = _bs_time.time()
                elif v == "spd":
                    _LG_SET["spd"] = {0.5: 0.7, 0.7: 1, 1: 2, 2: 4, 4: 0.5}[_LG_SET["spd"]]
                elif v == "cast":
                    _LG_SET["cast"] = not _LG_SET["cast"]
                elif v == "man":
                    _LG_SET["man"] = not _LG_SET["man"]
                    clock = 0.0
                elif v in ("next", "ok"):
                    if view is not None:
                        view = view + 1 if view + 2 < len(H) else None
                    else:
                        go1 = True
                elif v == "prev" and H:
                    view = max(0, (len(H) - 1 if view is None else view) - 1)
                elif v == "skip":
                    skip = True
        clock += dt * (1.6 if _LG_SET["spd"] == 2 else 2.6 if _LG_SET["spd"] == 4 else 1.0)
        while i < len(ORD) and (go1 or skip or (clock >= think and not _LG_SET["man"] and view is None)):
            kind, s = ORD[i]
            un = set(bans) | set(picks[0]) | set(picks[1]) | m["used"] | out_
            see = picks[1 - s][:-1] if i == 5 else picks[1 - s]                    # 첫 픽은 두 팀이 동시에 공개 (먼저 고르는 손해를 없앰)
            a = _lg_choose(R, mode, T[s], picks[s], see, un, kind == "b", T[1 - s], PL[s])
            nm = _LG_T[T[s]][0]
            why = _lg_why(mode, kind == "b", a, s, T, list(picks[s]), list(see), un, PL[s])
            if i == 5:
                why = ([("두 팀이 동시에 공개한 첫 픽", "블라인드", True)] + why[0][:5], why[1])
            go1 = False
            if kind == "b":
                bans.append(a)
                cast.say("banfav" if a in _LG_T[T[1 - s]][5].split() else "ban", 1, t=nm, c=_lg_nm(a), o=_LG_T[T[1 - s]][0])
                if not skip:
                    _sfx("hit_h", 0.8)
            else:
                picks[s].append(a)
                pt[(s, len(picks[s]) - 1)] = now
                pl = _LG_T[T[s]][6][len(picks[s]) - 1]
                cast.say("last" if i == len(ORD) - 1 else "counter" if picks[1 - s] and _lg_vs(a, picks[1 - s], mode) > 0.60 else "pickfav" if a in _LG_T[T[s]][5].split() else "pick", 1, t=nm, c=_lg_nm(a), p=pl)
                if not skip:
                    _sfx("pick", 1.0)
            i += 1
            H.append((kind, s, a, why, _lg_prob(picks[0], picks[1], mode)))
            view = None
            go1 = i == 5
            clock = 0.0
            think = 1.5 if i < 4 else 2.3
            cnt = [None, 0.0]
        if skip and i >= len(ORD) and done > 0.3:
            go1 = True
        skip = False
        if i >= len(ORD):
            done += dt * max(1, _LG_SET["spd"])
            if (go1 and done > 0.3) if _LG_SET["man"] else (done > 4.0 and view is None):
                m["dr"] = [(q[0], q[1], q[2], q[4]) for q in H]
                return list(picks[0]), list(picks[1])
        # ---- 그리기 ----
        _lg_split(screen, T[0], T[1], now)
        md, mc, _ = _LG_MODE[mode]
        cur = ORD[i] if i < len(ORD) else None
        _lg_topbar(screen, m, None)
        c = pygame.Rect(WIDTH // 2 - 170, 176, 340, 150)
        pygame.draw.rect(screen, (12, 14, 34), c, border_radius=26)
        pygame.draw.rect(screen, mc, c, 4, border_radius=26)
        _lg_t(screen, md, (c.centerx, c.y + 14), 46, mc)
        _lg_t(screen, m["map"][0], (c.centerx, c.y + 74), 32, (230, 236, 252))
        _lg_t(screen, "조합 완성!" if cur is None else ("금지할 캐릭터" if cur[0] == "b" else "고를 캐릭터"), (c.centerx, c.y + 112), 24, (255, 232, 150))
        for s in (0, 1):                                                           # 밴 칸
            for j in range(2):
                x = (c.x - 124 - j * 132) if s == 0 else (c.right + 124 + j * 132)
                B_ = [b for (k, q), b in zip(ORD, bans) if q == s]
                q = pygame.Rect(0, 0, 112, 112)
                q.center = (x, c.centery)
                act = cur is not None and cur == ("b", s) and len(B_) == j
                pygame.draw.rect(screen, (30, 20, 36), q, border_radius=20)
                pygame.draw.rect(screen, (255, 236, 150) if act and int(now * 5) % 2 else (150, 70, 90), q, 4, border_radius=20)
                if j < len(B_):
                    f = _lg_face(B_[j], 96)
                    screen.blit(f, f.get_rect(center=q.center))
                    pygame.draw.line(screen, (12, 8, 16), (q.x + 12, q.bottom - 12), (q.right - 12, q.y + 12), 16)
                    pygame.draw.line(screen, (255, 70, 80), (q.x + 12, q.bottom - 12), (q.right - 12, q.y + 12), 9)
                else:
                    _lg_t(screen, "밴", (q.centerx, q.y + 36), 32, (150, 110, 130))
        for s in (0, 1):                                                           # 픽 카드 셋
            col = _LG_T[T[s]][2]
            for j in range(3):
                x = (64 + j * 292) if s == 0 else (WIDTH - 64 - 276 - j * 292)
                r = pygame.Rect(x, 356, 276, 316)
                act = cur is not None and cur == ("p", s) and len(picks[s]) == j
                has = j < len(picks[s])
                e = min(1.0, (now - pt[(s, j)]) / 0.32) if has else 0.0
                pygame.draw.rect(screen, tuple(int(v * (0.50 if has else 0.20)) for v in col), r, border_radius=30)
                if has:
                    a = picks[s][j]
                    f = _lg_face(a, 212)
                    y = int(r.y + 222 + (1 - e) ** 2 * 260)
                    old = screen.get_clip()
                    screen.set_clip(r.inflate(-8, -8))
                    for w_ in range(3):
                        pygame.draw.circle(screen, tuple(int(v * (0.62 + 0.12 * w_)) for v in col), (r.centerx, r.y + 124), 104 - 26 * w_)
                    screen.blit(f, f.get_rect(midbottom=(r.centerx, y)))
                    if e < 1:
                        fl_ = pygame.Surface(r.size)
                        fl_.fill((255, 255, 255))
                        fl_.set_alpha(int(210 * (1 - e)))
                        screen.blit(fl_, r.topleft)
                    screen.set_clip(old)
                    pygame.draw.rect(screen, (12, 14, 34), (r.x + 4, r.y + 222, r.w - 8, 90), border_bottom_left_radius=26, border_bottom_right_radius=26)
                    _lg_t(screen, _lg_nm(a), (r.centerx, r.y + 222), 32, mw=r.w - 26)
                    _lg_t(screen, _DR_ROLE_KO.get(_drafter_role(a), "만능형"), (r.right - 14, r.y + 278), 22, (190, 200, 230), al="r", sh=False)
                elif act:                                                          # 고민하는 동안 얼굴이 휙휙
                    if now >= cnt[1]:
                        cnt = [R_VIS.choice(_lg_ids()), now + 0.11]
                    f = _lg_face(cnt[0], 170)
                    f.set_alpha(110)
                    screen.blit(f, f.get_rect(center=(r.centerx, r.y + 120)))
                    f.set_alpha(255)
                    p_ = max(0.0, 1 - clock / think)
                    pygame.draw.rect(screen, (255, 236, 150), (r.x + 24, r.y + 240, int((r.w - 48) * p_), 8), border_radius=5)
                _lg_t(screen, _LG_T[T[s]][6][j], (r.x + 16, r.y + 272) if has else (r.centerx, r.y + 262), 26, (255, 232, 150) if has else (180, 186, 214), al="l" if has else "c", mw=150)
                pygame.draw.rect(screen, (255, 236, 150) if act else col, r, 6 if act and int(now * 5) % 2 else 3, border_radius=30)
        tgt = _lg_prob(picks[0], picks[1], mode)
        pb += (tgt - pb) * min(1.0, dt * 5)
        _lg_drpanel(screen, m, mode, T, picks, H, view, pb, cast, now)
        if m["used"]:
            _lg_t(screen, "이미 쓴 캐릭터 %d명은 못 골라요" % len(m["used"]), (WIDTH // 2, 328), 22, (230, 220, 240))
        for s in (0, 1):                                                           # 이번 세트 작전
            _lg_t(screen, "작전  " + _LG_PLAN[PL[s]][0], (64 if s == 0 else WIDTH - 64, 318), 26, (255, 232, 150), al="l" if s == 0 else "r")
        cn = "다음 픽 보기" if i >= 4 else "다음 밴 보기"
        bt.draw(screen, ui, [("quit", "나가기", False), ("skip", "밴픽 한 번에 끝내기", False), ("man", "직접 넘기기" if _LG_SET["man"] else "자동 넘기기", False), ("spd", "%g배속" % _LG_SET["spd"], False)]
                + ([("prev", "이전", False)] if len(H) > 1 else [])
                + [("next", "다음" if view is not None else "경기 시작" if i >= len(ORD) else cn, True)])
        pygame.display.flip()


R_VIS = random.Random()


def _lg_probbar(sc, r, p, T, lab=None):
    a, b = _LG_T[T[0]][2], _LG_T[T[1]][2]
    pygame.draw.rect(sc, (10, 12, 28), r.inflate(8, 8), border_radius=r.h // 2 + 4)
    x = int(r.w * p)
    pygame.draw.rect(sc, b, r, border_radius=r.h // 2)
    pygame.draw.rect(sc, a, (r.x, r.y, max(r.h, x), r.h), border_top_left_radius=r.h // 2, border_bottom_left_radius=r.h // 2)
    pygame.draw.rect(sc, (255, 255, 255), (r.x + x - 3, r.y - 4, 6, r.h + 8))
    fs = max(18, r.h - 4)
    _lg_t(sc, "%d%%" % round(p * 100), (r.x + 12, r.y + r.h // 2 - fs // 2 - 5), fs, al="l")
    _lg_t(sc, "%d%%" % (100 - round(p * 100)), (r.right - 12, r.y + r.h // 2 - fs // 2 - 5), fs, al="r")
    if lab:
        _lg_t(sc, lab, (r.centerx, r.bottom + 5), 22, (222, 228, 248))


def _lg_topbar(sc, m, w):
    """위쪽 점수판 (1초에 한 번쯤만 다시 그림)"""
    rem = 0 if w is None else max(0, int(w.remaining)) if w.mode != "default" else int(w.time_in_round)
    c = _lg_layer("top", (WIDTH, 124), (w is None, rem, m["mode"], tuple(m["s"]), tuple(m["g"]), m["set"], m["game"], m["t"]), lambda s: _lg_topdraw(s, m, w))
    sc.blit(c[1], (0, 0))


def _lg_topdraw(sc, m, w):
    """점수판 그림: 팀 문양 · 이름 · 세트 점수 · 판 점수 · 가운데 시간/모드"""
    T = m["t"]
    y, h = 10, 84
    cx = WIDTH // 2
    for i, t in enumerate(T):
        nm, tag, col, *_ = _LG_T[t]
        r = pygame.Rect(cx - 136 - 560, y, 560, h) if i == 0 else pygame.Rect(cx + 136, y, 560, h)
        P = [(r.x + 34, r.y), (r.right, r.y), (r.right, r.bottom), (r.x, r.bottom)] if i == 0 else [(r.x, r.y), (r.right - 34, r.y), (r.right, r.bottom), (r.x, r.bottom)]
        pygame.draw.polygon(sc, (12, 14, 34), [(a, b + 6) for a, b in P])
        pygame.draw.polygon(sc, tuple(int(c * 0.62) for c in col), P)
        pygame.draw.line(sc, col, P[3], P[2], 7)
        q = _lg_logo(t, 104)
        sc.blit(q, q.get_rect(center=(r.x + 82 if i == 0 else r.right - 82, r.centery + 6)))
        _lg_t(sc, nm, (r.x + 146 if i == 0 else r.right - 146, r.y + 4), 38, al="l" if i == 0 else "r", mw=270)
        for j in range(_LG_G2W[m["mode"]]):                                        # 이번 세트에서 딴 판
            x = (r.x + 158 + j * 30) if i == 0 else (r.right - 158 - j * 30)
            pygame.draw.circle(sc, (20, 22, 44), (x, r.y + 66), 9)
            pygame.draw.circle(sc, (255, 228, 110) if m["g"][i] > j else (90, 96, 130), (x, r.y + 66), 7, 0 if m["g"][i] > j else 2)
        b = pygame.Rect(r.right - 86 if i == 0 else r.x + 6, r.y + 6, 80, h - 12)       # 세트 점수
        pygame.draw.rect(sc, (12, 14, 34), b, border_radius=14)
        _lg_t(sc, str(m["s"][i]), (b.centerx, b.y + 4), 54, (255, 255, 255))
    c = pygame.Rect(cx - 132, y - 4, 264, h + 12)
    pygame.draw.rect(sc, (12, 14, 34), c, border_radius=22)
    md, mc, _ = _LG_MODE[m["mode"]]
    pygame.draw.rect(sc, mc, c, 3, border_radius=22)
    if w is None:
        _lg_t(sc, "%d세트" % (m["set"] + 1), (cx, c.y + 10), 44)
        _lg_t(sc, "밴픽", (cx, c.y + 62), 24, (255, 232, 150))
    else:
        rem = max(0, int(w.remaining)) if w.mode != "default" else int(w.time_in_round)
        _lg_t(sc, "%d:%02d" % (rem // 60, rem % 60), (cx, c.y + 2), 50, (255, 120, 120) if w.mode != "default" and rem <= 10 else (255, 255, 255))
        _lg_t(sc, "%s · %d세트 %d판" % (md, m["set"] + 1, m["game"] + 1), (cx, c.y + 64), 22, mc)


# ---------------- 경기 중계 ----------------
_LG_CAMS = [("auto", "자동 연출"), ("full", "전체 화면"), ("pick", "선수 따라가기"), ("free", "자유 시점")]


class _LgText:
    """경기 위 글자를 화면 크기 그대로 또렷하게: 피해 숫자는 한 사람당 하나로 합치고, 기술 이름은 머리 위 이름표로. 서로 겹치지 않게 밀어냄"""

    def __init__(self):
        self.seen, self.num, self.tag = set(), [], {}

    def skill(self, p, s, col):
        self.tag[id(p)] = [p, s, col, _bs_time.time()]

    def feed(self, w):
        now = _bs_time.time()
        ids = set()
        for e in w.damage_texts:
            i = id(e)
            ids.add(i)
            if i in self.seen:
                continue
            s = str(e[1])
            pos = e[0]
            q = min((p for p in w.players if p.alive and p.__dict__.get("_lg")), key=lambda p: (p.pos - pos).length_squared(), default=None)
            near = q is not None and (q.pos - pos).length_squared() < 170 * 170
            hl = s.startswith("+") and s[1:].strip().isdigit()
            v = None
            if hl:
                v = int(s[1:])
            elif w._is_damage_num(e[1]):
                try:
                    v = abs(int(float(_dt_n(e[1]))))
                except ValueError:
                    v = None
            if v is not None:
                if v < 5 or not near:
                    continue
                for n in self.num:
                    if n[0] is q and n[2] == hl and now - n[4] < 0.9:
                        n[1] += v
                        n[4] = now
                        break
                else:
                    self.num.append([q, v, hl, now, now])
        self.seen = ids
        self.num = [n for n in self.num if now - n[4] < 0.9][-10:]

    def draw(self, sc, w, r, m):
        self.feed(w)
        now = _bs_time.time()
        kx, ky = WIDTH / float(r.w), HEIGHT / float(r.h)
        used = []

        def put(im, x, y):
            q = im.get_rect(midbottom=(int(x), int(y)))
            q.clamp_ip(pygame.Rect(286, 158, WIDTH - 572, HEIGHT - 158 - 90))
            for _ in range(5):
                h = next((u for u in used if u.colliderect(q)), None)
                if h is None:
                    break
                q.bottom = h.top - 2
            used.append(q)
            sc.blit(im, q)
        for p in w.players:                                                        # 체력바 자리는 비워 둠
            if p.alive and p.__dict__.get("_lg") and r.collidepoint(p.pos.x, p.pos.y):
                x, y = (p.pos.x - r.x) * kx, (p.pos.y - p.radius * 1.75 - r.y) * ky
                used.append(pygame.Rect(int(x - 62), int(y - 50), 124, 62))
        show = 0
        for i, (p, s, col, t0) in sorted(self.tag.items(), key=lambda q: -q[1][3]):
            u = now - t0
            if u > 1.3 or not p.alive:
                del self.tag[i]
                continue
            if show >= 2 or not r.collidepoint(p.pos.x, p.pos.y):                   # 한꺼번에 둘까지만 (새로 쓴 것부터)
                continue
            show += 1
            put(_lg_tagim(s, col), (p.pos.x - r.x) * kx, (p.pos.y - p.radius - 46 - r.y) * ky)
        for p, v, hl, t0, t1 in self.num:
            if v < (60 if hl else 90) or not r.collidepoint(p.pos.x, p.pos.y):
                continue
            size = 30 if hl or v < 400 else 38 if v < 1200 else 48
            c = (110, 245, 150) if hl else (255, 255, 255) if v < 400 else (255, 222, 90) if v < 1200 else (255, 140, 70)
            put(_lg_numim(("+%d" if hl else "%d") % v, size, c), (p.pos.x - r.x) * kx + (0 if hl else 58), (p.pos.y - r.y) * ky - 26 * min(1.0, (now - t0) * 2))


def _lg_tagim(s, col):
    """기술 이름표"""
    k = ("t", "tag", s, col)
    im = _LG_ART.get(k)
    if im is None:
        a = _ui_font_big(28).render(s, True, (255, 255, 255))
        im = pygame.Surface((a.get_width() + 34, a.get_height() + 10), pygame.SRCALPHA)
        q = im.get_rect()
        pygame.draw.rect(im, (10, 12, 28), q, border_radius=16)
        pygame.draw.rect(im, col, q, 3, border_radius=16)
        im.blit(a, (17, 4))
        _LG_ART[k] = im
    return im


def _lg_numim(s, size, col):
    """두꺼운 테두리 숫자 (낱글자를 저장해 두고 이어 붙임)"""
    L = []
    for ch in s:
        k = ("t", "num", ch, size, col)
        im = _LG_ART.get(k)
        if im is None:
            f = _ui_font_big(size)
            a, b = f.render(ch, True, col), f.render(ch, True, (10, 10, 22))
            im = pygame.Surface((a.get_width() + 8, a.get_height() + 8), pygame.SRCALPHA)
            for dx, dy in ((0, 4), (8, 4), (4, 0), (4, 8), (1, 1), (7, 1), (1, 7), (7, 7)):
                im.blit(b, (dx, dy))
            im.blit(a, (4, 4))
            _LG_ART[k] = im
        L.append(im)
    out = pygame.Surface((sum(i.get_width() - 7 for i in L) + 7, L[0].get_height()), pygame.SRCALPHA)
    x = 0
    for i in L:
        out.blit(i, (x, 0))
        x += i.get_width() - 7
    return out


_LG_TX = [None]
_lg_q_prev, _lg_e_prev = Player.cast_skill_q, Player.cast_skill_e


def _lg_used(p, sk):
    g = p.world.__dict__.get("_lg")
    if g is None or not p.__dict__.get("_lg"):
        return
    p._lg_sk = p.__dict__.get("_lg_sk", 0) + 1
    s = str((BRAWLER_SKILL_NAMES.get(p.archetype) or {}).get(sk, "") or "").split("/")[0].split("(")[0].strip()
    if s and _LG_TX[0] is not None:
        _LG_TX[0].skill(p, s[:16], g["col"][p.team])


def _lg_cast_q(self, t, aim_dir):
    r = _lg_q_prev(self, t, aim_dir)
    if r and "_lg" in self.__dict__:
        _lg_used(self, "Q")
    return r


def _lg_cast_e(self, t, aim_dir):
    r = _lg_e_prev(self, t, aim_dir)
    if r and "_lg" in self.__dict__:
        _lg_used(self, "E")
    return r


Player.cast_skill_q, Player.cast_skill_e = _lg_cast_q, _lg_cast_e


_lg_nfx_prev = _nfx


def _nfx(w, kind, pos, dur, **kw):
    """중계에서는 화면을 덮는 큰 외침 글자 대신 머리 위 이름표로"""
    if kind == "shout" and _LG_TX[0] is not None and w.__dict__.get("_lg") is not None:
        q = min((p for p in w.players if p.alive and p.__dict__.get("_lg")), key=lambda p: (p.pos - pos).length_squared(), default=None)
        if q is not None and kw.get("txt") and id(q) not in _LG_TX[0].tag:
            _LG_TX[0].skill(q, str(kw["txt"])[:16], w._lg["col"][q.team])
        return
    return _lg_nfx_prev(w, kind, pos, dur, **kw)


def _lg_gold(w, m):
    """황금 뱃지: 진 판 수만큼 다음 판에 x1.3 (일반 경기와 같은 규칙·같은 함수)"""
    for t in (0, 1):
        if m["g"][1 - t]:
            w.loser_buff_stacks_per_team[t] = m["g"][1 - t]
    w.loser_buff_teams = {t for t, n in w.loser_buff_stacks_per_team.items() if n > 0}
    w._apply_loser_buff()
    for p in w.players:
        p.loser_comeback_buff = False                                              # 머리 위 큰 뱃지 그림만 끔 (선수 칸에 이미 있음)


class _LgWork:
    """경기 계산을 옆 일꾼(스레드)에게 맡김: 화면 확대·내보내기·대기 시간 동안 다음 장면을 미리 계산해서 한 장 걸리는 시간을 줄임.
    월드를 그리는 동안에는 절대 돌지 않음 (wait 로 끝난 뒤에만 그림)"""

    def __init__(self):
        import threading
        self.go, self.ok = threading.Event(), threading.Event()
        self.ok.set()
        self.fn, self.err = None, None
        threading.Thread(target=self.loop, daemon=True).start()

    def loop(self):
        while True:
            self.go.wait()
            self.go.clear()
            f = self.fn
            if f is None:
                self.ok.set()
                return
            try:
                f()
            except BaseException as e:
                self.err = e
            self.ok.set()

    def run(self, f):
        self.fn = f
        self.ok.clear()
        self.go.set()

    def wait(self):
        self.ok.wait()
        e, self.err = self.err, None
        if e is not None:
            raise e

    def close(self):
        self.ok.wait()
        self.fn = None
        self.go.set()


def _lg_zoom2(zw, src, r, dst, linear):
    """확대를 위아래로 나눠 두 일꾼이 동시에 (확대하는 동안은 파이썬 잠금이 풀려 있음)"""
    W, H = dst.get_size()
    h = r.h // 2
    if r.h % 2 or not _bs_zoom(src, pygame.Rect(r.x, r.y, 8, 8), dst, False, (0, 0, 8, 8)):
        return _bs_zoom(src, r, dst, linear)
    zw.run(lambda: _bs_zoom(src, pygame.Rect(r.x, r.y + h, r.w, h), dst, linear, (0, H // 2, W, H - H // 2)))
    _bs_zoom(src, pygame.Rect(r.x, r.y, r.w, h), dst, linear, (0, 0, W, H // 2))
    zw.wait()


_LG_KEY = (255, 0, 254)


def _lg_layer(name, size, key, fn):
    """바뀔 때만 다시 그리는 화면 조각. 투명 대신 한 색을 비우는 방식이라 붙이는 게 훨씬 빠름"""
    c = _LG_ART.get(("layer", name))
    if c is None or c[0] != key or c[1].get_size() != tuple(size):
        s = pygame.Surface(size).convert()
        s.fill(_LG_KEY)
        ex = fn(s)
        s.set_colorkey(_LG_KEY, pygame.RLEACCEL)
        c = _LG_ART[("layer", name)] = (key, s, ex)
    return c


def _lg_gc(on):
    """경기 중에는 메모리 청소가 게임 전체를 훑느라 멈칫하지 않게 함. True 시작, None 새로 생긴 것만 가볍게, False 끝"""
    import gc
    try:
        if on is None:
            gc.collect(0)
        else:
            gc.unfreeze()
            if on:
                gc.collect()
                gc.freeze()
                gc.disable()
            else:
                gc.enable()
    except Exception:
        pass
    return _bs_time.perf_counter()


_lg_plan_prev = _ai3_plan


def _ai3_plan(self, iv):
    """느린 기기에서 중계를 볼 때만: 피할 길 계산을 0.09초마다 (평소 경기는 그대로)"""
    if not _LG_LAG[0] or self.world.__dict__.get("_lg") is None:
        return _lg_plan_prev(self, iv)
    t = self.world.time
    q = self.__dict__.get("_lg_pl")
    if q is not None and q[0] > t:
        return q[1]
    v = _lg_plan_prev(self, iv)
    self._lg_pl = (t + 0.12, v)
    return v


_LG_LAG = [bool(TOUCHUI.ANDROID), 0.012]                                           # [가볍게 그리기, 한 장 그리는 데 걸린 평균 시간]


_LG_BIG = [0]
_lg_fxsurf_prev = _bs_fxsurf


def _bs_fxsurf(size, flags=0):
    """중계에서는 화면 전체를 어둡게 덮는 초대형 이펙트를 빼고 그림 (잘 보이고 가벼움)"""
    if _LG_BIG[0] and size[0] * size[1] > _LG_BIG[0]:
        return pygame.Surface((1, 1), pygame.SRCALPHA)
    return _lg_fxsurf_prev(size, flags)


def _lg_wdraw(w, buf, r, slow):
    """경기 화면: 카메라에 보이는 곳만 그림. 느린 기기에서는 겹친 이펙트를 덜 그림 (경기 결과에는 영향 없음)"""
    buf.set_clip(r)
    ke = w.kill_effects
    w.kill_effects = [k for k in ke if r.inflate(200, 200).collidepoint(k["pos"].x, k["pos"].y)][-(1 if slow else 4):]
    fx, hz, dt = w.skill_fx, w.hazards, w.damage_texts
    D_ = w.__dict__
    old = {}
    _LG_BIG[0] = 420000 if slow else 1300000
    w.damage_texts = []                                                            # 글자는 확대한 뒤 또렷하게 따로 씀
    try:
        if slow:                                                                   # 안 보이거나 오래된 이펙트·장판·버섯은 건너뜀 (그림만)
            V = r.inflate(260, 260)
            for k_, n_, at in (("nfx", 7, "p"), ("warden_inks", 9, "pos"), ("toxic_mushrooms", 14, "pos")):
                L_ = D_.get(k_)
                if L_:
                    old[k_] = L_
                    D_[k_] = [q for q in L_ if V.collidepoint(q[at].x, q[at].y) and (k_ != "nfx" or w.time - q["t0"] < q["d"])][-n_:]
            hv = _LG_LAG[1] > 0.027                                                 # 아주 버거우면 한 번 더 줄임
            w.skill_fx = fx[-5 if hv else -9:]
            seen, L = {}, []
            for h in hz:                                                           # 같은 자리에 겹친 장판은 하나만
                k = (int(h[0].x) // 40, int(h[0].y) // 40, h[3])
                if k in seen:
                    if h[1] > L[seen[k]][1]:
                        L[seen[k]] = h
                else:
                    seen[k] = len(L)
                    L.append(h)
            A, ar = [], 0.0                                                        # 큰 장판은 넓이 한도까지만 칠하고 나머지는 테두리만
            for h in reversed(L):
                if ar < (26000 if hv else 52000) and len(A) < (5 if hv else 10):
                    A.append(h)
                    ar += h[1] * h[1]
            w.hazards = A[::-1]
            w._lgk_hz = L                                                          # 테두리는 안 칠한 장판까지 합쳐서
        w.draw()
        if slow:
            for h in L[:max(0, len(L) - len(A))][-24:]:
                _lgk_ring(w, buf, h[3], int(h[0].x), int(h[0].y), int(h[1]), 1)
    finally:
        if slow:
            w.skill_fx, w.hazards, w._lgk_hz = fx, hz, None
            D_.update(old)
            if "nfx" in old:
                D_["nfx"] = [q for q in old["nfx"] if w.time - q["t0"] < q["d"]]
        w.damage_texts = dt
        w.kill_effects = ke
        _LG_BIG[0] = 0
        buf.set_clip(None)


class _LgCam:
    def __init__(self):
        self.x, self.y, self.z = WIDTH / 2.0, HEIGHT / 2.0, 1.0
        self.who = 0
        self.fx, self.fy, self.fz = WIDTH / 2.0, HEIGHT / 2.0, 1.4
        self.hot = None

    def step(self, w, dt):
        P = [p for p in w.players if p.alive and p.__dict__.get("_lg")]
        md = _LG_SET["cam"]
        tx, ty, tz, sp = WIDTH / 2.0, HEIGHT / 2.0, 1.0, 3.0
        if md == "free":
            tx, ty, tz, sp = self.fx, self.fy, self.fz, 14.0
        elif md == "pick":
            L = [p for p in w.players if p.__dict__.get("_lg") == (self.who // 3, self.who % 3)]
            if L:
                tx, ty, tz, sp = L[0].pos.x, L[0].pos.y, 1.75, 5.0
        elif md == "auto" and P:
            pts = [(p.pos.x, p.pos.y) for p in P]
            if w.yb is not None:
                pts.append((w.yb["pos"].x, w.yb["pos"].y))
            K = [k for k in w._lg["kills"] if w.time - k[0] < 1.0]
            if K:                                                                  # 방금 쓰러진 곳으로 확 당김
                q = K[-1]
                pts = [(q[3].x, q[3].y)] + [(p.pos.x, p.pos.y) for p in P if p._lg == q[1]]
                sp = 4.5
            else:                                                                  # 서로 가장 가까이 붙은 싸움터 둘레
                A, B = [p for p in P if p.team == 0], [p for p in P if p.team == 1]
                if A and B and w.yb is None:
                    a, b = min(((a, b) for a in A for b in B), key=lambda q: (q[0].pos - q[1].pos).length_squared())
                    c = (a.pos + b.pos) / 2
                    pts = [(p.pos.x, p.pos.y) for p in P if (p.pos - c).length() < 620] + [(a.pos.x, a.pos.y), (b.pos.x, b.pos.y)]
            x0, x1, y0, y1 = min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts), max(q[1] for q in pts)
            tx, ty = (x0 + x1) / 2, (y0 + y1) / 2
            tz = max((1.6 if _LG_LAG[1] > 0.03 else 1.45) if _LG_LAG[0] else 1.0, min(1.65 + 0.35 * w.__dict__.get("_lgc", {}).get("v", 0.0), WIDTH / max(1.0, x1 - x0 + 700), HEIGHT / max(1.0, y1 - y0 + 420)))
        k = min(1.0, dt * sp)
        self.x += (tx - self.x) * k
        self.y += (ty - self.y) * k
        self.z += (tz - self.z) * min(1.0, dt * sp * 0.6)

    def rect(self):
        w, h = int(WIDTH / self.z), int(HEIGHT / self.z) & ~1
        return pygame.Rect(int(max(0, min(WIDTH - w, self.x - w / 2))), int(max(0, min(HEIGHT - h, self.y - h / 2))), w, h)

    def move(self, dx, dy):
        self.fx = max(0.0, min(float(WIDTH), self.fx - dx / self.z))
        self.fy = max(0.0, min(float(HEIGHT), self.fy - dy / self.z))

    def zoom(self, s):
        if _LG_SET["cam"] != "free":
            self.fx, self.fy, self.fz = self.x, self.y, self.z
            _LG_SET["cam"] = "free"
        self.fz = max(1.0, min(3.0, self.fz * (1.18 if s > 0 else 1 / 1.18)))


def _lg_cardrect(i):
    t, j = i // 3, i % 3
    return pygame.Rect(14 if t == 0 else WIDTH - 14 - 262, 142 + j * 122, 262, 112)


def _lg_cards(sc, w, m, cam):
    """양옆 선수 칸: 얼굴 · 이름 · 체력 · 궁극 게이지 · 처치/데스 · 부활"""
    real = sc
    for p in w.players:
        g = p.__dict__.get("_lg")
        if not g:
            continue
        i = g[0] * 3 + g[1]
        r0 = _lg_cardrect(i)
        L = g[0] == 0
        hy = bool(getattr(p, "hyper_charge_active", False))
        left = max(0.0, getattr(p, "respawn_at", 0.0) - w.time)
        key = (p.archetype, p.alive, _lg_k(p), p.deaths, int(40 * getattr(p, "display_hp", p.hp) / max(1.0, p.max_hp)), int(24 * float(getattr(p, "hyper_charge", 0.0) or 0.0) / max(1.0, float(getattr(p, "hyper_charge_max", 100.0) or 100.0))), hy and int(w.time * 4) % 2, getattr(p, "gems_count", 0), 0 if p.alive else math.ceil(left), _LG_SET["cam"] == "pick" and cam.who == i, getattr(p, "loser_buff_stacks", 0), m["t"][g[0]])
        im_ = _LG_ART.get(("card", i))
        if im_ is not None and im_[0] == key:                                      # 바뀐 칸만 다시 그림
            real.blit(im_[1], r0)
            continue
        sc = pygame.Surface(r0.size).convert()
        sc.fill(_LG_KEY)
        r = pygame.Rect(0, 0, r0.w, r0.h)
        col = _LG_T[m["t"][g[0]]][2]
        on = _LG_SET["cam"] == "pick" and cam.who == i
        pygame.draw.rect(sc, (14, 17, 38), r, border_radius=20)
        f_ = pygame.Rect(r.x if L else r.right - 92, r.y, 92, r.h)
        pygame.draw.rect(sc, tuple(int(c * (0.55 if p.alive else 0.2)) for c in col), f_, border_radius=20)
        im = _lg_face(p.archetype, 88)
        if not p.alive:
            im = _lg_gray(p.archetype)
        old = sc.get_clip()
        sc.set_clip(f_)
        sc.blit(im, im.get_rect(midbottom=(f_.centerx, f_.bottom - 6)))
        sc.set_clip(old)
        x = r.x + 102 if L else r.x + 10
        W = 150
        _lg_t(sc, _LG_T[m["t"][g[0]]][6][g[1]], (x if L else x + W, r.y + 6), 25, al="l" if L else "r", mw=W)
        k = m["st"].get(g, [0, 0, 0])
        _lg_t(sc, "%d킬 %d데스" % (_lg_k(p), p.deaths), (x if L else x + W, r.y + 76), 20, (206, 214, 240), al="l" if L else "r", sh=False)
        b = pygame.Rect(x, r.y + 42, W, 17)
        pygame.draw.rect(sc, (6, 8, 20), b, border_radius=8)
        if p.alive:
            u = max(0.0, min(1.0, getattr(p, "display_hp", p.hp) / max(1.0, p.max_hp)))
            c = (92, 226, 120) if u > 0.5 else (255, 200, 80) if u > 0.25 else (255, 92, 92)
            if u > 0.02:
                q = pygame.Rect(b.x if L else b.right - int(W * u), b.y, max(8, int(W * u)), b.h)
                pygame.draw.rect(sc, c, q, border_radius=8)
            hc = max(0.0, min(1.0, float(getattr(p, "hyper_charge", 0.0) or 0.0) / max(1.0, float(getattr(p, "hyper_charge_max", 100.0) or 100.0))))
            pygame.draw.rect(sc, (6, 8, 20), (x, r.y + 63, W, 8), border_radius=4)
            if hc > 0.02 or getattr(p, "hyper_charge_active", False):
                hc = 1.0 if getattr(p, "hyper_charge_active", False) else hc
                pygame.draw.rect(sc, (255, 240, 120) if hc >= 1 and int(w.time * 8) % 2 else (190, 110, 255), (x if L else x + W - int(W * hc), r.y + 63, max(6, int(W * hc)), 8), border_radius=4)
            if w.mode == "gemgrab" and getattr(p, "gems_count", 0):
                gx = r.right - 22 if L else r.x + 22
                pygame.draw.polygon(sc, (225, 90, 255), [(gx, r.y + 74), (gx + 11, r.y + 87), (gx, r.y + 100), (gx - 11, r.y + 87)])
                _lg_t(sc, str(p.gems_count), (gx - 22 if L else gx + 22, r.y + 74), 22, al="r" if L else "l")
        else:
            _lg_t(sc, "%d초 뒤 부활" % math.ceil(left) if w.mode != "default" and left > 0 else "쓰러짐", (b.centerx, b.y - 1), 22, (255, 140, 140))
        pygame.draw.rect(sc, (255, 236, 150) if on else col, r, 4 if on else 2, border_radius=20)
        if getattr(p, "loser_buff_stacks", 0):                                       # 황금 뱃지
            b_ = _bs_pill("x%.1f" % (1.3 ** p.loser_buff_stacks), (255, 232, 130), (255, 176, 40), (90, 50, 0), True)
            sc.blit(pygame.transform.smoothscale(b_, (66, 25)), (f_.x + 13, f_.y + 3))
        sc.set_colorkey(_LG_KEY, pygame.RLEACCEL)
        _LG_ART[("card", i)] = (key, sc)
        real.blit(sc, r0)


def _lg_gray(a):
    k = ("g", a)
    if k not in _LG_ART:
        im = _lg_face(a, 88)
        try:
            im = pygame.transform.grayscale(im)
        except Exception:
            im = im.copy()
        im.fill((110, 110, 120), special_flags=pygame.BLEND_RGB_MULT)
        _LG_ART[k] = im
    return _LG_ART[k]


def _lg_modehud(sc, w, m):
    """모드 점수: 점수판 바로 아래"""
    a, b = _lg_score(w)
    y = 112
    cx = WIDTH // 2
    ca, cb = _LG_T[m["t"][0]][2], _LG_T[m["t"][1]][2]
    if w.mode in ("hotzone", "gemgrab"):
        mx = 100.0 if w.mode == "hotzone" else 10.0
        for v, c, L in ((a, ca, True), (b, cb, False)):
            r = pygame.Rect(cx - 144 - 420, y, 420, 28) if L else pygame.Rect(cx + 144, y, 420, 28)
            pygame.draw.rect(sc, (10, 12, 28), r.inflate(6, 6), border_radius=17)
            q = int(r.w * min(1.0, v / mx))
            if q > 6:
                pygame.draw.rect(sc, c, (r.right - q if L else r.x, r.y, q, r.h), border_radius=14)
            _lg_t(sc, "%d%%" % v if w.mode == "hotzone" else "젬 %d / 10" % v, (r.x + 14 if L else r.right - 14, r.y - 2), 23, al="l" if L else "r")
        if w.mode == "gemgrab" and w.gem_countdown_active:
            t = w.gem_countdown_team
            n = int(w.gem_countdown_timer + 0.99)
            z = 1 + 0.25 * max(0.0, (w.gem_countdown_timer % 1.0) - 0.7) / 0.3
            _lg_t(sc, str(n), (cx, 150), int(110 * z) // 6 * 6, ca if t == 0 else cb)
    elif w.mode == "yujunball":
        for v, c, x in ((a, ca, cx - 200), (b, cb, cx + 200)):
            r = pygame.Rect(0, 0, 96, 60)
            r.midtop = (x, y - 4)
            pygame.draw.rect(sc, (10, 12, 28), r, border_radius=18)
            pygame.draw.rect(sc, c, r, 4, border_radius=18)
            _lg_t(sc, str(v), (x, r.y - 1), 48)
        _lg_t(sc, "골", (cx, y + 10), 28, (226, 232, 250))
    else:
        for v, c, sg in ((a, ca, -1), (b, cb, 1)):                                  # 남은 사람
            for j in range(3):
                x = cx + sg * (170 + j * 46)
                pygame.draw.circle(sc, (10, 12, 28), (x, y + 14), 19)
                pygame.draw.circle(sc, c if v > j else (62, 66, 92), (x, y + 14), 14)


def _lg_feed(sc, w, m):
    """처치 알림 (오른쪽 칸 아래)"""
    y = 520
    for t, a, v, _ in [k for k in w._lg["kills"] if w.time - k[0] < 5.0][-4:]:
        u = w.time - t
        x1 = WIDTH - 14 + int(260 * max(0.0, 1 - u / 0.15))
        vn, vc = _LG_T[m["t"][v[0]]][6][v[1]], _LG_T[m["t"][v[0]]][2]
        an = _LG_T[m["t"][a[0]]][6][a[1]] if a else "함정"
        ac = _LG_T[m["t"][a[0]]][2] if a else (180, 180, 190)
        f = _ui_font_big(24)
        W = f.size(an)[0] + f.size(vn)[0] + 92
        r = pygame.Rect(x1 - W, y, W, 42)
        pygame.draw.rect(sc, (14, 17, 38), r, border_radius=14)
        _lg_t(sc, an, (r.x + 14, r.y + 6), 24, tuple(min(255, c + 60) for c in ac), al="l")
        q = r.x + f.size(an)[0] + 46
        pygame.draw.lines(sc, (255, 255, 255), False, [(q - 16, r.centery), (q + 14, r.centery)], 4)
        pygame.draw.polygon(sc, (255, 255, 255), [(q + 20, r.centery), (q + 8, r.centery - 9), (q + 8, r.centery + 9)])
        _lg_t(sc, vn, (r.right - 14, r.y + 6), 24, tuple(int(c * 0.6 + 60) for c in vc), al="r")
        y += 48


class _LgPop:
    """큰 알림 띠: 더블 킬 · 골 · 판 승리"""

    slim = False

    def __init__(self):
        self.q = None

    def put(self, s, col, art=None, sub=""):
        self.q, self.slim = (s, col, art, sub, _bs_time.time()), False

    def draw(self, sc):
        if self.q is None:
            return
        s, col, art, sub, t0 = self.q
        u = _bs_time.time() - t0
        if u > 2.0:
            self.q = None
            return
        e = 1 - max(0.0, 1 - u / 0.18) ** 3 - max(0.0, (u - 1.75) / 0.25)
        h = int(176 * e)
        if h < 4:
            return
        if self.slim:                                                              # 변수 예고: 경기를 덜 가리는 얇은 띠
            h = int(66 * e)
            pygame.draw.polygon(sc, (12, 14, 34), [(430, 226 - h // 2 - 5), (1570, 226 - h // 2 - 5), (1550, 226 + h // 2 + 5), (410, 226 + h // 2 + 5)])
            pygame.draw.polygon(sc, tuple(int(c * 0.6) for c in col), [(430, 226 - h // 2), (1562, 226 - h // 2), (1544, 226 + h // 2), (416, 226 + h // 2)])
            if h > 50:
                _lg_t(sc, s + "   " + sub, (WIDTH // 2, 200), 38, mw=1080)
            return
        y = 330
        pygame.draw.polygon(sc, (12, 14, 34), [(0, y - h // 2 - 8), (WIDTH, y - h // 2 - 34), (WIDTH, y + h // 2 + 8), (0, y + h // 2 + 34)])
        pygame.draw.polygon(sc, tuple(int(c * 0.75) for c in col), [(0, y - h // 2), (WIDTH, y - h // 2 - 26), (WIDTH, y + h // 2), (0, y + h // 2 + 26)])
        x = int(WIDTH / 2 + (1 - min(1.0, u / 0.25)) ** 2 * 700 - u * 14)
        if art is not None:
            f = _lg_face(art, 260)
            sc.blit(f, f.get_rect(midbottom=(x - 430, y + 108)))
        _lg_t(sc, s, (x + (60 if art else 0), y - 88), 96)
        if sub:
            _lg_t(sc, sub, (x + (60 if art else 0), y + 38), 34, (255, 244, 200))


def _lg_read(w, m):
    """해설위원의 눈: 지금 화면의 실제 숫자(체력·인원·피해·궁극·점수·상성·남은 시간)에서 할 말을 뽑음. 중요한 것부터"""
    T, out = m["t"], []
    P = [q for q in w.players if q.__dict__.get("_lg")]
    A = [[q for q in P if q.team == t and q.alive] for t in (0, 1)]
    tn = lambda t: _LG_T[T[t]][0]
    pn = lambda q: _LG_T[T[q._lg[0]]][6][q._lg[1]]
    cn = lambda q: _lg_nm(q.archetype)
    hp = lambda q: q.hp / max(1.0, q.max_hp)
    H = [sum(map(hp, A[t])) for t in (0, 1)]
    S = _lg_score(w)
    tm = w.time_in_round
    n = [len(A[0]), len(A[1])]
    add = lambda k, s: out.append((k, s))
    if n[0] != n[1] and min(n):
        t = 0 if n[0] > n[1] else 1
        add("num", "%s가 %d대%d! 숫자가 많을 때 바로 들어가야 합니다" % (tn(t), n[t], n[1 - t]))
        if n[1 - t] == 1:
            add("solo", "%s 혼자 남았습니다. 벽을 끼고 시간을 벌어야 해요" % pn(A[1 - t][0]))
            if H[1 - t] > H[t] * 0.8:
                add("clutch", "%s 혼자인데 체력은 안 밀려요. 역전 냄새가 납니다!" % pn(A[1 - t][0]))
    if w.mode == "gemgrab":
        c = max((q for q in P if q.alive), key=lambda q: getattr(q, "gems_count", 0), default=None)
        g = getattr(c, "gems_count", 0) if c is not None else 0
        if g >= 4:
            add("carry", "젬 %d개를 %s 선수가 들고 있습니다. 여기가 쓰러지면 판이 뒤집혀요" % (g, pn(c)))
            if hp(c) < 0.4:
                add("carrylow", "%s 선수 체력이 %d%%! 젬을 들고 있어서 지금은 무조건 빠져야 합니다" % (pn(c), hp(c) * 100))
        if w.gem_countdown_active:
            add("count", "%s는 앞으로 나올 이유가 없어요. 급한 건 상대입니다" % tn(w.gem_countdown_team))
        elif max(S) >= 7:
            add("gem7", "%s 젬 %d개. 세 개 안쪽이면 다음 싸움이 승부처예요" % (tn(0 if S[0] > S[1] else 1), max(S)))
    elif w.mode == "hotzone" and max(S) >= 20:
        t = 0 if S[0] >= S[1] else 1
        if S[t] - S[1 - t] >= 20:
            add("zonegap", "점령 차이 %d%%p. %s는 존 밖 싸움만 받아 줘도 됩니다" % (S[t] - S[1 - t], tn(t)))
        else:
            add("zoneeq", "%d 대 %d, 존은 정말 팽팽합니다. 한 명만 잘려도 기울어요" % S)
    elif w.mode == "yujunball" and w.yb is not None:
        o = w.yb.get("own")
        if o is not None and o.__dict__.get("_lg"):
            d = abs(_yb_goal(1 - o.team).x - o.pos.x)
            if d < 240:
                add("shot", "%s, 슛 거리 안입니다! 수비는 각을 좁혀야 해요!" % pn(o))
            elif d > 1200:
                add("build", "%s 선수가 뒤에서부터 풀어 갑니다. 옆에서 받아 줘야 해요" % pn(o))
        if S[0] != S[1]:
            t = 0 if S[0] > S[1] else 1
            add("goalgap", "%s는 한 골이면 끝납니다. %s, 이제 라인을 올려야죠" % (tn(t), tn(1 - t)) if max(S) == 1 else "%s가 앞서 있습니다" % tn(t))
    low = min((q for q in P if q.alive), key=hp, default=None)
    if low is not None and hp(low) < 0.3:
        add("low", "%s 체력 %d%%. 상대가 이걸 봤다면 바로 물 겁니다" % (pn(low), max(1, hp(low) * 100)))
    hy = [q for q in P if q.alive and float(getattr(q, "hyper_charge", 0) or 0) >= 0.97 * float(getattr(q, "hyper_charge_max", 100) or 100)]
    if any(getattr(q, "hyper_charge_active", False) for q in P if q.alive):
        q = next(q for q in P if q.alive and getattr(q, "hyper_charge_active", False))
        add("hyon", "%s의 %s, 하이퍼차지 켰습니다! 상대는 맞서지 말고 흘려야 해요" % (pn(q), cn(q)))
    elif hy:
        add("hyrdy", "%s 선수 하이퍼차지가 찼습니다. 다음 싸움은 이걸 보고 열 거예요" % pn(hy[0]))
    D = sorted(P, key=lambda q: -q.damage_dealt)
    tot = [sum(q.damage_dealt for q in P if q.team == t) for t in (0, 1)]
    if tm > 6 and D and D[0].damage_dealt > 1200:
        q = D[0]
        sh = q.damage_dealt / max(1.0, tot[q.team])
        add("top", "지금까지 피해 1위는 %s, %s점입니다. 팀 피해의 %d%%예요" % (pn(q), "{:,}".format(int(q.damage_dealt)), sh * 100))
        if sh > 0.6:
            add("lean", "%s는 %s 선수에게 많이 기대고 있어요. 여기만 막으면 됩니다" % (tn(q.team), pn(q)))
        z = D[-1]
        if z.alive and z.damage_dealt < D[0].damage_dealt * 0.12:
            add("quiet1", "%s의 %s가 조용합니다. 아직 자기 거리를 못 잡았어요" % (pn(z), cn(z)))
    if tm > 8 and max(tot) > 2000 and max(tot) > 1.5 * max(1.0, min(tot)):
        t = 0 if tot[0] > tot[1] else 1
        add("dmgap", "주고받은 피해는 %s가 %.1f배 앞섭니다. 거리 싸움에서 이기고 있어요" % (tn(t), min(9.9, max(tot) / max(1.0, min(tot)))))
        if S[t] < S[1 - t]:
            add("odd", "피해는 %s가 앞서는데 점수는 뒤집니다. 싸움은 이기고 목표를 놓친 거죠" % tn(t))
    kd = max(P, key=lambda q: _lg_k(q) - q.deaths, default=None)
    if kd is not None and _lg_k(kd) >= 3:
        add("kda", "%s 선수 벌써 %d킬 %d데스! 오늘 컨디션이 다릅니다" % (pn(kd), _lg_k(kd), kd.deaths))
    if A[0] and A[1]:                                                              # 붙어 있는 두 사람의 상성
        a, b = min(((a, b) for a in A[0] for b in A[1]), key=lambda q: (q[0].pos - q[1].pos).length_squared())
        v = _lg_vs(a.archetype, [b.archetype], w.mode)
        x, y, v = (a, b, v) if v >= 0.5 else (b, a, 1 - v)
        d = (a.pos - b.pos).length()
        if v > 0.58:
            add("mu", "%s 대 %s, 상성은 %s 쪽이 %d%%로 좋습니다" % (cn(x), cn(y), pn(x), v * 100))
        rx, ry = float(getattr(x, "range", 300)), float(getattr(y, "range", 300))
        lo, sh = (x, y) if rx >= ry else (y, x)
        if abs(rx - ry) > 170:
            add("rng", ("%s는 사거리가 길어요. 이 거리를 지키면 %s는 할 게 없습니다" if d > min(rx, ry) else "거리가 좁혀졌습니다! 이러면 %s보다 %s가 편하죠") % (pn(lo), pn(sh)))
    if abs(H[0] - H[1]) > 0.8 and n[0] == n[1]:
        t = 0 if H[0] > H[1] else 1
        add("hpgap", "인원은 같은데 체력은 %s가 훨씬 많아요. 지금 싸우면 이깁니다" % tn(t))
    for t in (0, 1):
        k = max((getattr(q, "loser_buff_stacks", 0) for q in P if q.team == t), default=0)
        if k:
            add("gold", "%s는 황금 뱃지 x%.1f 효과를 받습니다. 정면으로 붙어도 밀리지 않아요" % (tn(t), 1.3 ** k))
    g = m["g"]
    nd = _LG_G2W[m["mode"]]
    for t in (0, 1):
        if g[t] == nd - 1:
            add("mp", "%s, 이번 판이면 세트가 끝납니다" % tn(t) if g[1 - t] < nd - 1 else "마지막 판입니다. 여기서 이기는 팀이 세트를 가져가요")
    rem = getattr(w, "remaining", 999) if w.mode != "default" else 999
    if rem < 30:
        add("time", "남은 시간 %d초! 지고 있는 쪽은 이제 다 걸어야 합니다" % max(0, rem))
    p = m["live"]
    if max(p, 1 - p) > 0.8:
        t = 0 if p > 0.5 else 1
        add("prob", "승률이 %s 쪽으로 %d%%까지 올라왔습니다. 무리만 안 하면 돼요" % (tn(t), max(p, 1 - p) * 100))
    elif 0.44 < p < 0.56:
        add("even", "승률 %d 대 %d. 숫자로도 누가 이길지 모르겠습니다" % (round(p * 100), 100 - round(p * 100)))
    return out


def _lg_endtalk(w, m, win):
    """판이 끝난 직후 한 줄 평: 왜 이겼나"""
    P = [q for q in w.players if q.__dict__.get("_lg")]
    pn = lambda q: _LG_T[m["t"][q._lg[0]]][6][q._lg[1]]
    tn = lambda t: _LG_T[m["t"][t]][0]
    tot = [sum(q.damage_dealt for q in P if q.team == t) for t in (0, 1)]
    b = max((q for q in P if q.team == win), key=lambda q: _lg_k(q) * 900 + q.damage_dealt - q.deaths * 350)
    L = []
    if tot[win] < tot[1 - win] * 0.85:
        L.append(("e1", "피해는 졌는데 판은 이겼습니다. %s, 싸울 때를 잘 골랐어요" % tn(win)))
    if b.damage_dealt > 0.55 * max(1.0, tot[win]):
        L.append(("e2", "이긴 이유는 %s 선수입니다. 혼자 %s점을 넣었어요" % (pn(b), "{:,}".format(int(b.damage_dealt)))))
    if _lg_k(b) >= 2 and b.deaths == 0:
        L.append(("e3", "%s 선수 %d킬에 한 번도 안 쓰러졌습니다. 완벽했어요" % (pn(b), _lg_k(b))))
    if w.time_in_round < 14:
        L.append(("e4", "%d초 만에 끝났습니다! 첫 싸움에서 이미 갈렸어요" % w.time_in_round))
    lo = (m.get("lowp") or [0.5, 0.5])[win]
    if lo < 0.3:
        L.insert(0, ("e5", "승률 %d%%까지 떨어졌던 판을 %s가 뒤집었습니다!" % (max(1, lo * 100), tn(win))))
    if any(getattr(q, "loser_buff_stacks", 0) for q in P if q.team == win):
        L.append(("e6", "황금 뱃지를 단 %s가 바로 갚아 줍니다!" % tn(win)))
    L.append(("e7", "%s 선수가 앞에서 흔들고 나머지가 정리했습니다. 호흡이 좋았어요" % pn(b)))
    return L


def _lg_stars(D, win):
    """선수 평점 3.0~10.0: 피해 비중·처치·생존·회복·승리"""
    out = {}
    av = max(1.0, sum(v[2] for v in D.values()) / max(1, len(D)))
    n = max(1.0, sum(v[1] for v in D.values()) / max(1, len(D)))
    for k, v in D.items():
        x = 5.6 + 1.5 * min(2.2, v[2] / av - 0.6) + 0.9 * min(2.5, (v[0] - v[1]) / n) + 0.5 * min(1.6, (v[3] if len(v) > 3 else 0) / av) + (0.7 if k[0] == win else 0)
        out[k] = max(3.0, min(10.0, x))
    return out


def _lg_elo(rec, a, b, win):
    """팀 리그 점수 (처음 1000점). 강한 팀을 이기면 더 많이"""
    E = rec.setdefault("elo", {})
    ta, tb = _LG_T[a][1], _LG_T[b][1]
    x, y = float(E.get(ta, 1000)), float(E.get(tb, 1000))
    d = round(36 * ((1 if win == 0 else 0) - 1 / (1 + 10 ** ((y - x) / 400.0))))
    E[ta], E[tb] = int(x + d), int(y - d)
    return (int(x), int(x + d)), (int(y), int(y - d))


def _lg_say_events(w, m, cast, pop, mem):
    """경기 안에서 벌어진 일을 해설과 띠 알림으로"""
    g = w._lg
    T = m["t"]
    pn = lambda q: _LG_T[T[q[0]]][6][q[1]]
    for ev in g["ev"]:
        _, _, a, v, n = ev
        if a is None:
            continue
        ar = m["pk"][a[0]][a[1]]
        if n >= 2:
            k = "double" if n == 2 else "triple"
            cast.say(k, 4, p=pn(a))
            pop.put("더블 킬!" if n == 2 else "트리플 킬!!" if n == 3 else "%d연속 킬!!!" % n, _LG_T[T[a[0]]][2], ar, "%s  ·  %s" % (pn(a), _lg_nm(ar)))
            _sfx("cheer", 1.0)
        elif not g["first"]:
            cast.say("first", 3, p=pn(a))
            _sfx("cheer", 0.6)
        else:
            cast.say("kill", 2, p=pn(a), v=pn(v), c=_lg_nm(ar))
        g["first"] = True
    g["ev"] = []
    if w.mode == "gemgrab":
        on = bool(w.gem_countdown_active)
        if on and not g["cd"]:
            cast.say("gem", 4, t=_LG_T[T[w.gem_countdown_team]][0])
            _sfx("cheer", 0.7)
        elif g["cd"] and not on and w.state == "playing":
            cast.say("gembreak", 4)
            _sfx("cheer", 0.8)
        g["cd"] = on
    elif w.mode == "yujunball" and w.yb is not None:
        for t in (0, 1):
            s = w.yb["score"][t]
            if s > g["goal"][t]:
                g["goal"][t] = s
                cast.say("goal", 5, t=_LG_T[T[t]][0])
                pop.put("고오올!!", _LG_T[T[t]][2], None, _LG_T[T[t]][0])
                _sfx("cheer", 1.0)
    elif w.mode == "hotzone":
        for t in (0, 1):
            v = w.hotzone_progress.get(t, 0)
            if v >= 90 and not g["zone"] & (4 << t):
                g["zone"] |= 4 << t
                cast.say("zone90", 4, t=_LG_T[T[t]][0])
            elif v >= 50 and not g["zone"] & (1 << t):
                g["zone"] |= 1 << t
                cast.say("zone", 3, t=_LG_T[T[t]][0])
    p = m["live"]
    if abs(p - mem["p"]) > 0.33 and w.time - mem["t"] > 6:
        cast.say("swing", 2, t=_LG_T[T[0 if p > mem["p"] else 1]][0])
        mem["p"], mem["t"] = p, w.time
    elif w.time - mem["t"] > 9:
        mem["p"], mem["t"] = p, w.time
    lp = m.setdefault("lowp", [0.5, 0.5])
    lp[0], lp[1] = min(lp[0], p), min(lp[1], 1 - p)
    if w.time_in_round > 2.5 and w.time - mem.get("a", -9) > 0.7:                       # 말이 빌 때마다 상황 분석
        mem["a"] = w.time
        if cast.free() and not cast.talk(_lg_read(w, m), 1, R_VIS.choice((1, 1, 0))):
            L = [q for q in w.players if q.alive and q.__dict__.get("_lg")]
            if L:
                if cast.cur is None or _bs_time.time() - cast.cur[3] > 6.5:
                    cast.say("quiet", 0, p=pn(R_VIS.choice(L)._lg))


def _lg_play(screen, font, kc, m, cast):
    """한 판 중계. 반환 이긴 쪽 0/1"""
    ui = _ui_for_screen()
    st = random.getstate()
    random.seed(m["R"].randrange(1 << 30))
    buf = _LG_ART.get(("buf",))
    if buf is None:
        buf = _LG_ART[("buf",)] = pygame.Surface((WIDTH, HEIGHT)).convert(screen)
    w = _lg_world(buf, font, kc, m["mode"], m["pk"][0], m["pk"][1], m["map"][1], m["t"])
    _fl_set(w, m.get("floor") or {"default": "ruins", "gemgrab": "mine", "hotzone": "tech", "yujunball": "pitch"}.get(m["mode"]))
    _lg_gold(w, m)
    _lgx_setup(w, m)
    tx = _LG_TX[0] = _LgText()
    base = _lg_prob(m["pk"][0], m["pk"][1], m["mode"])
    gd = m["g"][1] - m["g"][0]                                                    # 황금 뱃지 차이를 승률에 반영
    base = 1 / (1 + math.exp(-(math.log(base / (1 - base)) + 0.9 * gd * bool(_LG_SET.get("gold", True)))))
    smp = []
    m["live"] = base
    m["lowp"] = [base, 1 - base]
    cam, bt, pop = _LgCam(), _LgBtns(), _LgPop()
    cam.who = m.get("who", 0)
    clk = pygame.time.Clock()
    _bs_music("battle" if m["mode"] != "yujunball" else "ball")
    _sfx("whistle", 0.9)
    cast.say("go", 3)
    mem = {"p": base, "t": w.time}
    ring, rt = [], 0.0                                                             # 다시보기용 작은 화면 (약 4초)
    rw, rh = 704, 384
    pause, end, drag, hist = False, None, None, [base]
    acc = 0.0
    gct = _lg_gc(True)
    zw = _LgWork()
    wk, job, ff = _LgWork(), False, False                                          # 일꾼, 맡긴 계산이 있나, 판 넘기는 중
    swi = sys.getswitchinterval()
    sys.setswitchinterval(0.001)
    TOUCHUI.in_match = False
    TOUCHUI.release_all()
    pin = getattr(NETPLAY, "draw_pin_ui", None)
    if pin is not None:
        NETPLAY.draw_pin_ui = lambda *a, **k: None                                 # 이모트 버튼은 중계에 안 나오게
    cap = {"default": 90, "gemgrab": 200, "hotzone": 200, "yujunball": 230}[m["mode"]]
    try:
        while True:
            slow = _LG_LAG[0]
            dt = min(0.05, clk.tick(FPS) / 1000.0)                                # 30장 고정을 풀음: 폰이 되는 만큼 부드럽게
            t_w = _bs_time.perf_counter()
            wk.wait()                                                              # 앞 장면에서 맡긴 계산이 끝난 뒤에만 아래로
            w.fps = 1.0 / dt if dt > 0 else 0.0
            for k, v in _lg_events(bt):
                if k == "btn":
                    if v == "quit":
                        if _lg_ask_quit(screen, ui):
                            raise _LgQuit
                        clk.tick()
                    elif v == "spd":
                        _LG_SET["spd"] = {0.5: 0.7, 0.7: 1, 1: 2, 2: 4, 4: 0.5}[_LG_SET["spd"]]
                    elif v in ("pause", "ok"):
                        pause = not pause
                    elif v == "cam":
                        L = [c[0] for c in _LG_CAMS]
                        _LG_SET["cam"] = L[(L.index(_LG_SET["cam"]) + 1) % 4]
                        cam.fx, cam.fy, cam.fz = cam.x, cam.y, max(1.4, cam.z)
                    elif v == "hud":
                        _LG_SET["hud"] = (_LG_SET["hud"] - 1) % 3
                    elif v == "cast":
                        _LG_SET["cast"] = not _LG_SET["cast"]
                    elif v in ("zin", "zout"):
                        cam.zoom(1 if v == "zin" else -1)
                    elif v == "skip":
                        ff, pause = end is None, False
                elif k == "wheel":
                    cam.zoom(v[0])
                elif k == "down" and _lgx_tap(w, v):
                    pass
                elif k == "down":
                    i = next((i for i in range(6) if _LG_SET["hud"] == 2 and _lg_cardrect(i).collidepoint(v)), None)
                    if i is not None:                                              # 선수 칸을 누르면 그 선수를 따라감
                        _LG_SET["cam"] = "auto" if _LG_SET["cam"] == "pick" and cam.who == i else "pick"
                        cam.who = m["who"] = i
                        _sfx("tick", 0.8)
                    else:
                        drag = (v, v)
                elif k == "drag" and drag is not None:
                    if _LG_SET["cam"] != "free" and (vec2(v) - vec2(drag[1])).length() > 16:
                        cam.fx, cam.fy, cam.fz = cam.x, cam.y, max(1.25, cam.z)
                        _LG_SET["cam"] = "free"
                    if _LG_SET["cam"] == "free":
                        cam.move(v[0] - drag[0][0], v[1] - drag[0][1])
                    drag = (v, drag[1])
                elif k == "up":
                    drag = None
            if job:                                                                # 맡겼던 계산의 결과 정리
                job = False
                if end is None:
                    m["live"] += (_lg_live(w, base) - m["live"]) * min(1.0, 0.07 * _LG_SET["spd"])
                    if len(hist) < int(w.time_in_round * 2):
                        hist.append(m["live"])
                        P_ = [p for p in w.players if p.__dict__.get("_lg")]
                        smp.append((w.time_in_round, [sum(p.damage_dealt for p in P_ if p.team == t) for t in (0, 1)], _lg_score(w)))
                    _lg_say_events(w, m, cast, pop, mem)
                    if w.state in ("round_over", "match_over") or w.time_in_round > cap:
                        win = _lg_winner(w)
                        if ff:
                            ff, ring = False, []
                        end = (win, _bs_time.time())
                        m["live"] = 0.99 if win == 0 else 0.01
                        _sfx("win", 1.0)
                        _sfx("cheer", 1.0)
                        cast.say("win", 5, t=_LG_T[m["t"][win]][0])
                        pop.put("%s 승리!" % _LG_T[m["t"][win]][0], _LG_T[m["t"][win]][2], None, "%d세트 %d판" % (m["set"] + 1, m["game"] + 1))
            cam.step(w, dt * (1.0 if _LG_SET["spd"] < 4 else 1.6))
            w._sk_msg = None                                                       # 연속 처치 글자는 중계 띠가 대신함
            r = cam.rect()
            if not ff:
                _lg_wdraw(w, buf, r, slow)
            if cam.z < 1.01:
                screen.blit(buf, (0, 0))
            else:
                _lg_zoom2(zw, buf, r, screen, not slow)
            if not pause and not ff and (w.time - rt > 0.048 or w.time < rt) and (end is None or _bs_time.time() - end[1] < 1.5):      # 마지막 순간 뒤까지 담아야 결정타가 안 잘림
                rt = w.time
                s = ring.pop(0)[0] if len(ring) >= 60 else pygame.Surface((rw, rh)).convert(screen)
                _bs_zoom(buf, r, s, True)                                                 # 부드럽게 줄여 담음 (예전엔 점을 건너뛰어 지글거렸음)
                ring.append((s, w.time))
            tx.draw(screen, w, r, m)
            if _LG_SET["hud"] == 2:
                _lg_cards(screen, w, m, cam)
                _lg_feed(screen, w, m)
            if _LG_SET["hud"] >= 1:
                _lg_topbar(screen, m, w)
                _lg_modehud(screen, w, m)
                if _LG_SET["hud"] == 2:
                    _lg_probbar(screen, pygame.Rect(14, HEIGHT - 58, 470, 30), m["live"], m["t"], None)
                    _lg_t(screen, "실시간 승률", (18, HEIGHT - 96), 22, (222, 228, 248), al="l")
                    _lg_live_dot(screen)
            _lgx_hud(screen, w)
            pop.draw(screen)
            cast.draw(screen, HEIGHT - 162)
            if pause:
                _lg_t(screen, "일시정지", (WIDTH // 2, 440), 90)
            elif ff:
                _lg_t(screen, "판 넘기는 중  %d초" % w.time_in_round, (WIDTH // 2, 440), 72)
            cn = dict(_LG_CAMS)[_LG_SET["cam"]]
            if _LG_SET["cam"] == "pick":
                cn = _LG_T[m["t"][cam.who // 3]][6][cam.who % 3]
            bt.draw(screen, ui, [("quit", "나가기", False), ("skip", "판 넘기기", False), ("cast", "해설", _LG_SET["cast"]), ("hud", ("화면만", "간단히", "전부 표시")[_LG_SET["hud"]], False), ("zout", "축소", False), ("zin", "확대", False),
                                 ("cam", cn, _LG_SET["cam"] != "auto"), ("pause", "재생" if pause else "멈춤", pause), ("spd", "%g배속" % _LG_SET["spd"], _LG_SET["spd"] > 1)])
            if not pause and not ff:                                               # 버거우면 알아서 가볍게, 여유가 생기면 되돌림
                _LG_LAG[1] = _LG_LAG[1] * 0.94 + (_bs_time.perf_counter() - t_w) * 0.06
                if not slow and _LG_LAG[1] > 0.0155:
                    _LG_LAG[0] = True
                elif slow and _LG_LAG[1] < 0.007:
                    _LG_LAG[0] = False
            if _LG_SET["hud"] == 2:                                                 # 어디가 느린지 바로 보이게 (작은 글자)
                _lg_t(screen, "%d fps · %dms" % (round(clk.get_fps()), round(_LG_LAG[1] * 1000)), (150, 24), 20, (190, 198, 225), al="l")
            if _bs_time.perf_counter() - gct > 4.0:
                gct = _bs_time.perf_counter()
                _lg_gc(None)
            if not pause:
                job = True
                hs = 2 if slow or _LG_SET["spd"] > 1 else 1                         # 느린 기기·배속: 계산을 1/30초씩 묶어 절반만
                acc += dt * 60.0 * _LG_SET["spd"] / hs
                n = int(acc + 0.25)
                acc = max(-0.5, min(1.0, acc - n))
                hd = hs / 60.0
                if _LG_SET["spd"] <= 1:                                    # 느린 기기: 한 장에 계산 한 번만 (걸린 시간만큼 한 번에)
                    n, acc, hd = 1, 0.0, max(0.004, min(0.045, dt)) * _LG_SET["spd"]
                sl = 0.3 if end is not None else _lgc_slow(w, m)                                # 마지막 순간은 느리게
                if end is not None:
                    n, hd = 1, max(0.004, min(0.045, dt))

                def step(n=min(n, 16), h=hd * sl, st_=end is None, bud=0.016 if slow else 0.026):
                    tq = _bs_time.perf_counter()
                    for _ in range(n):
                        if _bs_time.perf_counter() - tq > bud:                     # 느린 폰: 배속보다 화면이 안 끊기는 쪽을 고름
                            break
                        if st_ or w.state == "playing":
                            w.update(h)
                        if w.state != "playing":
                            break

                def fast():
                    tq = _bs_time.perf_counter()
                    while w.state == "playing" and w.time_in_round < cap and _bs_time.perf_counter() - tq < 0.12:
                        w.update(1 / 30.0)
                        w._lg["ev"] = []
                wk.run(fast if ff else step)
            pygame.display.flip()
            if end is not None and len(end) == 2 and _bs_time.time() - end[1] > 1.0:
                end = end + (1,)
                cast.talk(_lg_endtalk(w, m, end[0]), 9)
            if end is not None and _bs_time.time() - end[1] > 3.0:
                break
    finally:
        wk.close()
        zw.close()
        sys.setswitchinterval(swi)
        _lg_gc(False)
        random.setstate(st)
        if pin is not None:
            NETPLAY.draw_pin_ui = pin
    m["last"] = {p._lg: [_lg_k(p), p.deaths, float(p.damage_dealt)] for p in w.players if p.__dict__.get("_lg")}
    for p in w.players:
        g = p.__dict__.get("_lg")
        if g:
            for D in (m["st"], m["st_all"]):
                q = D.setdefault(g, [0, 0, 0.0, 0.0, 0])
                q[0] += _lg_k(p)
                q[1] += p.deaths
                q[2] += p.damage_dealt
                q[3] += float(getattr(p, "healing_done", 0.0) or 0.0)
                q[4] += p.__dict__.get("_lg_sk", 0)
    m["hist"] = hist + [m["live"]]
    m["smp"] = smp
    m["kt0"] = w.time - w.time_in_round
    m["kl"] = [(k[0], k[1], k[2]) for k in w._lg["kills"]]
    _LG_TX[0] = None
    m["dur"] = m.get("dur", 0.0) + w.time_in_round
    m["dur_all"] = m.get("dur_all", 0.0) + w.time_in_round
    sc_ = _lgc_score(w, m, end[0])
    if len(ring) > 12:
        if sc_[0] >= 3.0:
            m["rtitle"] = sc_[1]
        _lg_replay(screen, m, ring, end[0])
        m["rtitle"] = None
        if not m.get("best") or sc_[0] > m["best"][0]:                              # 가장 멋진 판의 마지막 순간을 남겨 둠
            m["best"] = (sc_[0], ring[-44:], sc_[1], end[0])
    return end[0]


def _lg_live_dot(sc):
    r = pygame.Rect(16, 16, 118, 44)
    pygame.draw.rect(sc, (214, 40, 60), r, border_radius=12)
    if int(_bs_time.time() * 2) % 2:
        pygame.draw.circle(sc, (255, 255, 255), (r.x + 24, r.centery), 8)
    _lg_t(sc, "중계", (r.x + 74, r.y + 5), 26)


def _lg_replay(screen, m, ring, win):
    """마지막 순간 느린 다시보기: 화면을 가리는 띠 없이 전체를 보여 주고, 장과 장 사이를 섞어 부드럽게"""
    ui = _ui_for_screen()
    clk, bt = pygame.time.Clock(), _LgBtns()
    col = _LG_T[m["t"][win]][2]
    t0 = _bs_time.time()
    mix = pygame.Surface(ring[0][0].get_size()).convert(screen)
    a0, a1 = ring[0][1], ring[-1][1]
    t = a0
    _sfx("dash", 0.8)
    n = len(ring)
    while t < a1 + 0.5:
        dt = min(0.05, clk.tick(30 if _LG_LAG[0] else 60) / 1000.0)
        for k, v in _lg_events(bt):
            if k == "btn" and v == "quit" and _lg_ask_quit(screen, ui):
                raise _LgQuit
            if (k == "btn" and v in ("ok", "skip")) or k == "down":
                return
        t += dt * (0.9 if _LG_SET["spd"] > 1 else 0.65)
        i = max(0, min(n - 1, next((j for j, q in enumerate(ring) if q[1] > t), n) - 1))
        mix.blit(ring[i][0], (0, 0))
        _bs_zoom(mix, mix.get_rect(), screen, True)
        u = _bs_time.time() - t0
        pygame.draw.rect(screen, col, (0, 0, WIDTH, HEIGHT), 8)
        r = pygame.Rect(28, 26, 220, 62)
        pygame.draw.rect(screen, (12, 14, 34), r, border_radius=18)
        pygame.draw.rect(screen, col, r, 3, border_radius=18)
        _lg_t(screen, "명장면" if m.get("rtitle") else "다시보기", (r.centerx, r.y + 8), 36, (255, 255, 255) if int(u * 3) % 2 else (255, 230, 130))
        s = m.get("rtitle") or "%d세트 %d판  %s 승리" % (m["set"] + 1, m["game"] + 1, _LG_T[m["t"][win]][0])
        q = pygame.Rect(0, 26, _ui_font_big(30).size(s)[0] + 44, 62)
        q.right = WIDTH - 28
        pygame.draw.rect(screen, (12, 14, 34), q, border_radius=18)
        _lg_t(screen, s, (q.centerx, q.y + 11), 30)
        pygame.draw.rect(screen, (12, 14, 34), (28, HEIGHT - 44, 700, 14), border_radius=7)
        pygame.draw.rect(screen, col, (28, HEIGHT - 44, max(14, int(700 * min(1.0, (t - a0) / max(0.1, a1 - a0)))), 14), border_radius=7)
        cap = _lgrp_cap(m)
        if cap and u > 0.5:                                                        # 무슨 장면인지 한 줄
            q = pygame.Rect(0, 0, _ui_font_big(32).size(cap)[0] + 70, 66)
            q.center = (WIDTH // 2, HEIGHT - 104)
            pygame.draw.rect(screen, (12, 14, 34), q, border_radius=20)
            pygame.draw.rect(screen, col, q, 3, border_radius=20)
            _lg_t(screen, cap, (q.centerx, q.y + 12), 32)
        z = max(0.0, 1 - u / 0.35)
        if z:
            x = int(WIDTH * (1 - z) * 1.3) - 200
            pygame.draw.polygon(screen, col, [(x, 0), (WIDTH + 300, 0), (WIDTH + 300, HEIGHT), (x - 260, HEIGHT)])
        bt.draw(screen, ui, [("skip", "넘기기", False)])
        pygame.display.flip()


# ---------------- 세트·경기 결과 ----------------
def _lg_mvp(D, win):
    return max((k for k in D if k[0] == win), key=lambda k: D[k][0] * 900 + D[k][2] - D[k][1] * 350, default=(win, 0))


def _lg_axes(sc, g, dur, ys):
    """그래프 틀: 가로 = 시간, 세로 = ys [(위치 0~1, 글자)]"""
    pygame.draw.rect(sc, (8, 10, 24), g, border_radius=12)
    for y, lb in ys:
        yy = int(g.bottom - g.h * y)
        pygame.draw.line(sc, (46, 52, 88), (g.x, yy), (g.right, yy), 2)
        _lg_t(sc, lb, (g.x - 12, yy - 16), 22, (176, 186, 220), al="r", sh=False)
    st = 10 if dur <= 60 else 20 if dur <= 120 else 30
    for t in range(0, int(dur) + 1, st):
        x = int(g.x + g.w * t / max(1.0, dur))
        pygame.draw.line(sc, (32, 37, 66), (x, g.y), (x, g.bottom), 1)
        _lg_t(sc, "%d:%02d" % (t // 60, t % 60), (x, g.bottom + 6), 21, (176, 186, 220), sh=False)


def _lg_tabflow(sc, m, D, u):
    """승률 흐름: 0.5초마다 잰 값 + 누가 언제 쓰러졌나 + 크게 뒤집힌 순간"""
    T = m["t"]
    H = m.get("hist") or [0.5]
    S = m.get("smp") or []
    dur = max(1.0, S[-1][0] if S else len(H) / 2.0)
    bx = pygame.Rect(64, 206, WIDTH - 128, 780)
    _lg_box(sc, bx, "마지막 판 승률 흐름   위로 갈수록 %s, 아래로 갈수록 %s" % (_LG_T[T[0]][0], _LG_T[T[1]][0]))
    g = pygame.Rect(bx.x + 110, bx.y + 116, bx.w - 150, 420)
    _lg_axes(sc, g, dur, [(0, "0%"), (0.25, "25%"), (0.5, "50%"), (0.75, "75%"), (1, "100%")])
    N = max(2, int(len(H) * min(1.0, u / 0.9)))
    P = [(g.x + g.w * i / max(1, len(H) - 1), g.bottom - g.h * h) for i, h in enumerate(H[:N])]
    for a, b in zip(P, P[1:]):
        pygame.draw.line(sc, _LG_T[T[0 if (a[1] + b[1]) / 2 < g.centery else 1]][2], a, b, 6)
    for t, a, v in (m.get("kl") or [])[:24]:                                         # 처치: 잡은 팀 색
        tt = (t - m.get("kt0", 0.0))
        i = max(0, min(len(H) - 1, int(tt / dur * (len(H) - 1))))
        x, y = int(g.x + g.w * max(0.0, min(1.0, tt / dur))), int(g.bottom - g.h * H[i])
        k = 1 - v[0]
        c = _LG_T[T[k]][2]
        pygame.draw.line(sc, c, (x, g.y - 6), (x, y), 2)
        f = _lg_gray(m["pk"][v[0]][v[1]])
        f = _LG_ART.setdefault(("f", "mini", m["pk"][v[0]][v[1]]), pygame.transform.smoothscale(f, (38, max(1, f.get_height() * 38 // f.get_width()))))
        sc.blit(f, f.get_rect(midbottom=(x, g.y - 4)))
        pygame.draw.circle(sc, c, (x, y), 8)
    sw = sorted(((H[min(len(H) - 1, i + 8)] - H[i], i) for i in range(len(H))), key=lambda q: -abs(q[0]))
    pick = []
    for d, i in sw:
        if abs(d) >= 0.12 and all(abs(i - j) > 10 for _, j in pick):
            pick.append((d, i))
        if len(pick) == 3:
            break
    _lg_t(sc, "승부가 움직인 순간 (4초 사이 변화)", (bx.x + 24, g.bottom + 56), 27, (255, 232, 150), al="l")
    for n, (d, i) in enumerate(pick):
        t = 0 if d > 0 else 1
        x = bx.x + 24 + n * 590
        tt = i / max(1, len(H) - 1) * dur
        ks = [k for k in (m.get("kl") or []) if tt - 0.5 <= k[0] - m.get("kt0", 0.0) <= tt + 4.5 and k[2][0] != t]
        _lg_t(sc, "%d:%02d  %s +%d%%p" % (int(tt) // 60, int(tt) % 60, _LG_T[T[t]][0], round(abs(d) * 100)), (x, g.bottom + 98), 30, tuple(min(255, c + 60) for c in _LG_T[T[t]][2]), al="l", mw=560)
        _lg_t(sc, "처치 %d번" % len(ks) if ks else "체력·점수 차이로 앞섬", (x, g.bottom + 142), 24, (206, 214, 240), al="l", sh=False)
    if not pick:
        _lg_t(sc, "크게 뒤집힌 순간 없이 흘러간 판이에요", (bx.x + 24, g.bottom + 100), 28, (206, 214, 240), al="l")


def _lg_tabdmg(sc, m, D, u):
    """누적 피해 그래프 + 선수별 피해·비중·초당 피해·회복·기술 사용"""
    T = m["t"]
    S = m.get("smp") or [(0, [0, 0], (0, 0))]
    e = min(1.0, u / 0.9)
    bx = pygame.Rect(64, 206, 760, 780)
    _lg_box(sc, bx, "마지막 판 팀 누적 피해")
    g = pygame.Rect(bx.x + 110, bx.y + 100, bx.w - 150, 560)
    dur, mx = max(1.0, S[-1][0]), max(1000.0, max(max(q[1]) for q in S))
    _lg_axes(sc, g, dur, [(i / 4.0, "%.1f천" % (mx * i / 4000.0)) for i in range(5)])
    for t in (0, 1):
        P = [(g.x + g.w * q[0] / dur, g.bottom - g.h * q[1][t] / mx) for q in S[:max(2, int(len(S) * e))]]
        for a, b in zip(P, P[1:]):
            pygame.draw.line(sc, _LG_T[T[t]][2], a, b, 6)
        _lg_t(sc, "%s  %s" % (_LG_T[T[t]][0], "{:,}".format(int(S[-1][1][t]))), (bx.x + 24 if t == 0 else bx.right - 24, bx.bottom - 56), 28, tuple(min(255, c + 60) for c in _LG_T[T[t]][2]), al="l" if t == 0 else "r", mw=350)
    bx = pygame.Rect(840, 206, 1076, 780)
    _lg_box(sc, bx)
    X = [bx.x + 480, bx.x + 625, bx.x + 760, bx.x + 900, bx.x + 1020]
    for x, h in zip(X, ("피해", "팀 비중", "초당", "회복", "기술")):
        _lg_t(sc, h, (x, bx.y + 14), 24, (255, 232, 150))
    dm = max([1.0] + [v[2] for v in D.values()])
    tm = max(1.0, m.get("dur_all" if D is m["st_all"] else "dur", 1.0))
    for t in (0, 1):
        tot = max(1.0, sum(D.get((t, j), [0, 0, 0])[2] for j in range(3)))
        for j in range(3):
            v = D.get((t, j), [0, 0, 0.0, 0.0, 0])
            y = bx.y + 58 + (t * 3 + j) * 118 + t * 8
            c = _LG_T[T[t]][2]
            f = _lg_face(m["pk"][t][j], 84)
            sc.blit(f, f.get_rect(midbottom=(bx.x + 62, y + 98)))
            _lg_t(sc, _LG_T[T[t]][6][j], (bx.x + 120, y + 4), 30, al="l", mw=270)
            _lg_t(sc, "%s   %d킬 %d데스" % (_lg_nm(m["pk"][t][j]), v[0], v[1]), (bx.x + 120, y + 42), 22, (180, 190, 220), al="l", mw=280, sh=False)
            pygame.draw.rect(sc, (6, 8, 20), (bx.x + 120, y + 80, 920, 14), border_radius=7)
            pygame.draw.rect(sc, c, (bx.x + 120, y + 80, max(14, int(920 * v[2] / dm * e)), 14), border_radius=7)
            for x, q in zip(X, ("{:,}".format(int(v[2])), "%d%%" % round(100 * v[2] / tot), "%d" % (v[2] / tm), "{:,}".format(int(v[3])), "%d번" % v[4])):
                _lg_t(sc, q, (x, y + 20), 30, mw=140)


def _lg_tabpk(sc, m, D, u):
    """밴픽 되짚기: 단계별 예상 승률 + 실제 결과"""
    T, L, md = m["t"], m.get("dr") or [], m["mode"]
    bx = pygame.Rect(64, 206, WIDTH - 128, 780)
    _lg_box(sc, bx, "밴픽 순서와 예상 승률 변화 (%s 기준)" % _LG_T[T[0]][0])
    g = pygame.Rect(bx.x + 110, bx.y + 64, bx.w - 150, 380)
    pygame.draw.rect(sc, (8, 10, 24), g, border_radius=12)
    for y, lb in ((0, "0%"), (0.25, "25%"), (0.5, "50%"), (0.75, "75%"), (1, "100%")):
        yy = int(g.bottom - g.h * y)
        pygame.draw.line(sc, (46, 52, 88), (g.x, yy), (g.right, yy), 2)
        _lg_t(sc, lb, (g.x - 12, yy - 16), 22, (176, 186, 220), al="r", sh=False)
    old, W = 0.5, g.w / 10.0
    for i, (k, t, a, p) in enumerate(L):
        x = int(g.x + W * (i + 0.5))
        c = _LG_T[T[t]][2]
        y0, y1 = g.bottom - g.h * 0.5, g.bottom - g.h * p
        pygame.draw.rect(sc, _LG_T[T[0 if p >= 0.5 else 1]][2], (x - 26, int(min(y0, y1)), 52, max(4, int(abs(y1 - y0)))), border_radius=6)
        if k == "p":
            _lg_t(sc, "%d%%" % round(p * 100), (x, int(min(y0, y1)) - 36), 26)
        f = _lg_face(a, 84)
        sc.blit(f, f.get_rect(midbottom=(x, g.bottom + 104)))
        if k == "b":
            pygame.draw.line(sc, (255, 70, 80), (x - 34, g.bottom + 98), (x + 34, g.bottom + 24), 7)
        pygame.draw.rect(sc, c, (x - 60, g.bottom + 110, 120, 6), border_radius=3)
        _lg_t(sc, _lg_nm(a), (x, g.bottom + 122), 22, mw=int(W - 14))
        _lg_t(sc, "밴" if k == "b" else "픽 %+d%%p" % round((p - old) * 100), (x, g.bottom + 154), 21, (255, 150, 150) if k == "b" else (190, 200, 230), sh=False)
        old = p
    if L:
        p = L[-1][3]
        w = m["log"][-1][1] if m["log"] else 0
        f = 0 if p >= 0.5 else 1
        _lg_t(sc, "조합만 보면 %s %d%% 우세" % (_LG_T[T[f]][0], round(max(p, 1 - p) * 100)) + ("였고, 실제로도 이겼어요" if f == w else "였는데, %s가 뒤집었어요" % _LG_T[T[w]][0]), (bx.centerx, g.bottom + 226), 34, (255, 232, 150), mw=bx.w - 60)
        _lg_t(sc, "숫자는 게임 안 AI 대전 기록으로 계산한 예상치예요", (bx.centerx, g.bottom + 280), 22, (170, 180, 212), sh=False)


def _lg_board(screen, m, win, cast, final):
    """세트가 끝날 때: MVP · 기록표 · 승률 흐름"""
    ui = _ui_for_screen()
    ui.enter()
    clk, bt = pygame.time.Clock(), _LgBtns()
    T = m["t"]
    D = m["st_all"] if final else m["st"]
    mv = _lg_mvp(D, win)
    ar = m["pk"][mv[0]][mv[1]]
    nm, tag, col, *_ = _LG_T[T[win]]
    t0 = _bs_time.time()
    stars = _lg_stars(D, win)
    mx = max([1.0] + [v[2] for v in D.values()])
    _sfx("tier" if final else "round", 1.0)
    _sfx("cheer", 1.0)
    cast.say("match" if final else "set", 6, t=nm)
    tab, hold = "rec", False
    conf = [(R_VIS.uniform(0, WIDTH), R_VIS.uniform(-900, 0), R_VIS.uniform(180, 420), R_VIS.choice((col, (255, 255, 255), (255, 226, 110)))) for _ in range(110)] if final else []
    while True:
        clk.tick(60)
        now = _bs_time.time()
        u = now - t0
        for k, v in _lg_events(bt):
            if k == "btn" and v == "quit" and not final and _lg_ask_quit(screen, ui):
                raise _LgQuit
            if k == "btn" and v in ("rec", "flow", "dmg", "pk"):
                tab, hold = v, True
                _sfx("tick", 0.8)
            if k == "btn" and v in ("ok", "go") and u > 0.5 or (k == "btn" and v == "quit" and final):
                return
        if u > (30 if final else 11) and tab == "rec" and not hold and u > (30 if final else 11) / (1 if _LG_SET["spd"] <= 1 else 1.7) and not final:
            return
        ui.update_mouse()
        _lg_split(screen, T[0], T[1], now)
        _lg_t(screen, "%s %s" % (nm, "승리!" if final else "세트 획득!"), (WIDTH // 2, 26), 84, tuple(min(255, c + 60) for c in col))
        _lg_t(screen, "%s  %d : %d  %s" % (_LG_T[T[0]][0], m["s"][0], m["s"][1], _LG_T[T[1]][0]), (WIDTH // 2, 130), 44)
        if tab == "rec":
            r = pygame.Rect(70, 210, 500, 690)                                          # MVP
            pygame.draw.rect(screen, tuple(int(c * 0.45) for c in col), r, border_radius=40)
            for i in range(4):
                pygame.draw.circle(screen, tuple(int(c * (0.5 + 0.1 * i)) for c in col), (r.centerx, r.y + 300), 230 - 46 * i)
            f = _lg_face(ar, 440)
            e = 1 - max(0.0, 1 - u / 0.4) ** 3
            screen.blit(f, f.get_rect(midbottom=(r.centerx, int(r.y + 520 + 80 * (1 - e)))))
            pygame.draw.rect(screen, (12, 14, 34), (r.x, r.bottom - 160, r.w, 160), border_bottom_left_radius=40, border_bottom_right_radius=40)
            pygame.draw.rect(screen, (255, 226, 110), r, 6, border_radius=40)
            _lg_t(screen, ("이 경기의 선수  %.1f" if final else "이 세트의 선수  %.1f") % stars.get(mv, 5.0), (r.centerx, r.y + 18), 40, (255, 232, 140))
            _lg_t(screen, _LG_T[T[mv[0]]][6][mv[1]], (r.centerx, r.bottom - 154), 56)
            _lg_t(screen, "%s  ·  %d킬 %d데스" % (_lg_nm(ar), D[mv][0], D[mv][1]) if mv in D else "", (r.centerx, r.bottom - 74), 30, (222, 228, 248), mw=460)
            for t in (0, 1):                                                           # 기록표
                for j in range(3):
                    q = pygame.Rect(610, 210 + t * 306 + j * 98, 860, 90)
                    v = D.get((t, j), [0, 0, 0])
                    c = _LG_T[T[t]][2]
                    pygame.draw.rect(screen, (16, 19, 42), q, border_radius=24)
                    pygame.draw.rect(screen, c, (q.x, q.y, 12, q.h), border_top_left_radius=24, border_bottom_left_radius=24)
                    f = _lg_face(m["pk"][t][j], 84)
                    screen.blit(f, f.get_rect(midbottom=(q.x + 66, q.bottom - 3)))
                    _lg_t(screen, _LG_T[T[t]][6][j], (q.x + 124, q.y + 8), 32, (255, 232, 140) if (t, j) == mv else (255, 255, 255), al="l", mw=210)
                    _lg_t(screen, _lg_nm(m["pk"][t][j]), (q.x + 124, q.y + 50), 24, (180, 190, 220), al="l", mw=210, sh=False)
                    b = pygame.Rect(q.x + 346, q.y + 34, 178, 22)
                    pygame.draw.rect(screen, (6, 8, 20), b, border_radius=11)
                    pygame.draw.rect(screen, c, (b.x, b.y, max(10, int(b.w * v[2] / mx * min(1.0, u / 0.8))), b.h), border_radius=11)
                    _lg_t(screen, "{:,}".format(int(v[2])), (q.x + 534, q.y + 28), 23, al="l", mw=92)
                    _lg_t(screen, "%d킬 %d데스" % (v[0], v[1]), (q.right - 104, q.y + 30), 22, (214, 222, 246), al="r", mw=118)
                    sr = stars.get((t, j), 5.0)
                    z = pygame.Rect(q.right - 92, q.y + 16, 80, 58)                 # 평점
                    pygame.draw.rect(screen, (40, 170, 96) if sr >= 8 else (52, 110, 200) if sr >= 6.5 else (120, 110, 60) if sr >= 5 else (150, 62, 70), z, border_radius=16)
                    _lg_t(screen, "%.1f" % sr, (z.centerx, z.y + 6), 34)
            g = pygame.Rect(1500, 210, 412, 300)                                        # 승률 흐름
            pygame.draw.rect(screen, (16, 19, 42), g, border_radius=28)
            _lg_t(screen, "마지막 판 승률 흐름", (g.centerx, g.y + 12), 27, (222, 228, 248))
            k = pygame.Rect(g.x + 24, g.y + 62, g.w - 48, g.h - 90)
            pygame.draw.line(screen, (70, 78, 120), (k.x, k.centery), (k.right, k.centery), 2)
            H = m.get("hist") or [0.5]
            N = max(2, int(len(H) * min(1.0, u / 1.2)))
            P = [(k.x + k.w * i / max(1, len(H) - 1), k.bottom - k.h * h) for i, h in enumerate(H[:N])]
            for (x0, y0), (x1, y1) in zip(P, P[1:]):
                pygame.draw.line(screen, _LG_T[T[0 if (y0 + y1) / 2 < k.centery else 1]][2], (x0, y0), (x1, y1), 6)
            g2 = pygame.Rect(1500, 530, 412, 276)
            pygame.draw.rect(screen, (16, 19, 42), g2, border_radius=28)
            _lg_t(screen, "세트 기록", (g2.centerx, g2.y + 12), 27, (222, 228, 248))
            for i, (md, w_, sc_) in enumerate(m["log"][-4:]):
                _lg_t(screen, "%d세트 %s" % (len(m["log"]) - len(m["log"][-4:]) + i + 1, _LG_MODE[md][0]), (g2.x + 24, g2.y + 62 + i * 50), 27, al="l")
                _lg_t(screen, "%s %d:%d" % (_LG_T[T[w_]][1], sc_[0], sc_[1]), (g2.right - 24, g2.y + 62 + i * 50), 27, _LG_T[T[w_]][2], al="r")
        else:
            {"flow": _lg_tabflow, "dmg": _lg_tabdmg, "pk": _lg_tabpk}[tab](screen, m, D, u)
        if final and tab == "rec" and m.get("elo"):                                 # 팀 리그 점수 변화
            for t in (0, 1):
                a_, b_ = m["elo"][t]
                e_ = min(1.0, max(0.0, u - 0.6) / 0.9)
                _lg_t(screen, "%s  리그 점수 %d (%+d)" % (_LG_T[T[t]][0], round(a_ + (b_ - a_) * e_), b_ - a_), (1040, 838 + t * 42), 30, (150, 255, 190) if b_ > a_ else (255, 170, 160), mw=840)
        if final and tab == "rec" and m.get("guess") is not None:
            ok = m["guess"] == win
            _lg_t(screen, "예측 성공! 별가루 +15" if ok else "예측은 빗나갔어요", (1706, 832), 36, (150, 255, 190) if ok else (255, 180, 170))
            _lg_t(screen, _lgcf_guess(), (1706, 880), 23, (214, 222, 246), mw=410, sh=False)
        for x, y, v, c in (conf if tab == "rec" else ()):
            yy = (y + u * v) % (HEIGHT + 60) if u * v + y > 0 else -20
            q = vec2(12, 0).rotate(u * 300 + x)
            pygame.draw.line(screen, c, (x - q.x, yy - q.y), (x + q.x, yy + q.y), 8)
        if tab == "rec" and final and u > 4.0:
            _lge_quote_draw(screen, m, mv, win, u)
        elif tab == "rec":
            cast.draw(screen, 936, 70)
        bt.draw(screen, ui, ([] if final else [("quit", "나가기", False)]) + [(k, x, tab == k) for k, x in (("rec", "기록표"), ("flow", "승률 흐름"), ("dmg", "피해·회복"), ("pk", "밴픽 분석"))] + [("go", "확인" if final else "다음 세트", True)])
        pygame.display.flip()


def _lg_new(a, b, need, mode, title, R=None):
    return {"t": (a, b), "need": need, "want": mode, "title": title, "R": R or random.Random(), "s": [0, 0], "g": [0, 0], "set": 0, "game": 0, "used": set(), "log": [], "st": {}, "st_all": {}, "pk": ([], []), "mode": "default", "map": ("평지", None)}


def _lg_match(screen, font, kc, m):
    """경기 하나를 처음부터 끝까지 중계. 반환 이긴 쪽"""
    cast = _LgCast(m["R"])
    order = [k for k in _LG_MODE]
    m["R"].shuffle(order)
    m["mode"] = m["want"] if m["want"] in _LG_MODE else order[0]
    m["evm"] = _LG_ST.get("ev", "off")
    ru = _LG_ST.get("rule", "off")
    ro = [k for k in _LGX_RULE if k != "mix"]
    m["R"].shuffle(ro)
    m["ru"] = ru
    _lg_intro(screen, m)
    while max(m["s"]) < m["need"]:
        if m["want"] not in _LG_MODE:
            m["mode"] = order[m["set"] % len(order)]
        m["ru"] = ro[m["set"] % len(ro)] if ru == "mix" else ru
        if m["ru"] == "king":
            m["mode"] = "default"
        m["map"] = m["R"].choice(MAP_DATA_DICT["knockout" if m["mode"] == "default" else m["mode"]])
        m["g"], m["game"], m["st"], m["dur"] = [0, 0], 0, {}, 0.0
        if sum(v.get_width() * v.get_height() for D_ in (_SHOT_IMG, _ANIM_IMG) for v in D_.values() if isinstance(v, pygame.Surface)) > 9000000:      # 지난 경기 그림 비우기
            _SHOT_IMG.clear()
            _ANIM_IMG.clear()
        m["dr"], m["sub"], m["mood"] = [], [2, 2] if _LG_G2W[m["mode"]] > 2 else [1, 1], [0, 0]
        mps = list(MAP_DATA_DICT["knockout" if m["mode"] == "default" else m["mode"]])
        m["R"].shuffle(mps)
        fls = {"default": ["ruins", "plaza", "grave", "forest"], "gemgrab": ["mine", "sea"], "hotzone": ["tech", "tower"]}.get(m["mode"], ["pitch"])
        m["R"].shuffle(fls)
        if m["ru"] not in ("mirror", "lucky"):
            m["pk"] = _lg_draft(screen, m, cast)
        while max(m["g"]) < _LG_G2W[m["mode"]]:
            if m["ru"] == "lucky" or m["ru"] == "mirror" and not m["game"]:
                m["pk"] = _lgx_lineup(m)
                _lgx_reveal(screen, m, cast)
            m["map"], m["floor"] = mps[m["game"] % len(mps)], fls[m["game"] % len(fls)]            # 판마다 경기장이 바뀜
            win = _lg_play(screen, font, kc, m, cast)
            m["g"][win] += 1
            m["game"] += 1
            if max(m["g"]) < _LG_G2W[m["mode"]]:
                _lgb_break(screen, m, win, cast)
        win = 0 if m["g"][0] > m["g"][1] else 1
        m["s"][win] += 1
        m["log"].append((m["mode"], win, tuple(m["g"])))
        _lg_see(m["pk"])
        m["used"] |= set(m["pk"][0]) | set(m["pk"][1])
        final = max(m["s"]) >= m["need"]
        if final and m.get("best") and m["best"][0] >= 2.0 and m["set"] + m["game"] > 1:      # 오늘의 명장면
            m["rtitle"] = "오늘의 명장면   " + m["best"][2]
            _lg_replay(screen, m, m["best"][1], m["best"][3])
            m["rtitle"] = None
        if final:
            m["bestt"] = m["best"][2] if m.get("best") else ""
            m["best"] = None
        _bs_music("menu" if final else "battle")
        if final:
            rec = _lg_rec()
            rec["n"] += 1
            m["elo"] = _lg_elo(rec, m["t"][0], m["t"][1], win)
            _lgc_save(rec, m, win)
            if m.get("guess") == win:
                rec["ok"] += 1
                _mi_data()["dust"] += 15
            _pg_save()
        _lg_board(screen, m, win, cast, final)
        m["set"] += 1
    return win


# ---------------- 토너먼트 ----------------
def _lg_quick(c, a, b):
    """안 본 경기의 결과: 두 팀이 실제로 밴픽을 한 뒤 예상 승률로 정함"""
    R, s = c["R"], [0, 0]
    un = set()
    while max(s) < c["need"]:
        md = md0 = R.choice(list(_LG_MODE)) if c["want"] not in _LG_MODE else c["want"]
        pn = [_lgh_pick(R, a), _lgh_pick(R, b)]
        out_ = set(_lg_ids()) - _lg_pool(R, md0, a, b, un)
        pk, bn = ([], []), set(out_)
        for i_, (k, t) in enumerate(_LG_ORD):
            x = _lg_choose(R, md, (a, b)[t], pk[t], pk[1 - t][:-1] if i_ == 5 else pk[1 - t], un | bn | set(pk[0]) | set(pk[1]), k == "b", (a, b)[1 - t], pn[t])
            bn.add(x) if k == "b" else pk[t].append(x)
        un |= set(pk[0]) | set(pk[1])
        s[0 if R.random() < 0.5 + (_lg_prob(pk[0], pk[1], md) - 0.5) else 1] += 1
    return s


def _lg_tour(screen, font, kc, need, want, n=8):
    """8팀·16팀 토너먼트 (40팀 중 뽑힌 팀). 보고 싶은 경기만 골라 봄"""
    R = random.Random()
    L = R.sample(range(len(_LG_T)), n)
    nr = 4 if n == 8 else 5
    ch = 76 if n == 8 else 44
    c = {"tree": [L], "sc": {}, "R": R, "need": need, "want": want}
    ui = _ui_for_screen()
    ui.enter()
    clk, bt = pygame.time.Clock(), _LgBtns()
    X, CW = ((60, 560, 1010, 1440), 400) if n == 8 else ((40, 424, 808, 1192, 1576), 300)
    Y = {(r, i): 176 + (i + 0.5) * (760.0 / (n >> r)) for r in range(nr) for i in range(n >> r)}
    t0 = _bs_time.time()
    saved = False
    while True:
        clk.tick(60)
        now = _bs_time.time()
        rd = len(c["tree"]) - 1
        cur = c["tree"][-1]
        todo = [i for i in range(len(cur) // 2) if (rd, i) not in c["sc"]] if len(cur) > 1 else []
        BX = {i: pygame.Rect(X[rd] + CW - 6, int((Y[(rd, i * 2)] + Y[(rd, i * 2 + 1)]) / 2) - (32 if n == 8 else 22), 112 if n == 8 else 80, 64 if n == 8 else 44) for i in todo}
        if len(cur) > 1 and not todo:                                              # 라운드 끝 → 다음 라운드
            c["tree"].append([cur[i * 2 + (0 if c["sc"][(rd, i)][0] > c["sc"][(rd, i)][1] else 1)] for i in range(len(cur) // 2)])
            if len(c["tree"][-1]) == 1:
                tag = _LG_T[c["tree"][-1][0]][1]
                rec = _lg_rec()
                rec["cup"][tag] = int(rec["cup"].get(tag, 0) or 0) + 1
                _pg_save()
                _sfx("tier", 1.0)
                _sfx("cheer", 1.0)
                t0 = now
            continue
        play = None
        for k, v in _lg_events(bt):
            if k == "btn":
                if v == "quit":
                    if len(cur) == 1 or _lg_ask_quit(screen, ui):
                        return
                elif v in ("ok", "next") and todo:
                    play = todo[0]
                elif v == "rest" and todo:
                    for i in todo:
                        c["sc"][(rd, i)] = tuple(_lg_quick(c, cur[i * 2], cur[i * 2 + 1]))
                    _sfx("round", 0.8)
                elif v == "ok" and len(cur) == 1:
                    return
            elif k == "down":
                play = next((i for i, r in BX.items() if r.collidepoint(v)), play)
        if play is not None and (rd, play) not in c["sc"]:
            a, b = cur[play * 2], cur[play * 2 + 1]
            m = _lg_new(a, b, need, want, "AI 리그  %s" % (("8강", "4강", "결승") if n == 8 else ("16강", "8강", "4강", "결승"))[rd], random.Random(R.randrange(1 << 30)))
            _lg_match(screen, font, kc, m)
            c["sc"][(rd, play)] = tuple(m["s"])
            ui.enter()
            continue
        ui.update_mouse()
        ui.background(screen)
        ui.text(screen, "AI 리그 토너먼트", (WIDTH // 2, 26), 66, (255, 255, 255), center=True)
        ui.text(screen, "보고 싶은 경기를 누르세요" if todo else "우승  %s!" % _LG_T[cur[0]][0], (WIDTH // 2, 108), 34 if todo else 44, (206, 214, 240) if todo else (255, 228, 120), center=True, bold=not todo)
        for r in range(nr):
            for i in range(n >> r):
                q = pygame.Rect(X[r], int(Y[(r, i)] - ch // 2), CW, ch)
                t = c["tree"][r][i] if r < len(c["tree"]) else None
                s = c["sc"].get((r, i // 2))
                win = s is not None and s[i % 2] > s[1 - i % 2]
                if r < nr - 1:
                    y2, x2 = Y[(r + 1, i // 2)], X[r + 1]
                    mid = (q.right + x2) // 2
                    pygame.draw.lines(screen, (255, 226, 120) if win else (84, 92, 140), False, [(q.right, q.centery), (mid, q.centery), (mid, y2), (x2, y2)], 6 if win else 3)
                if t is None:
                    pygame.draw.rect(screen, (60, 68, 112), q, 3, border_radius=22)
                    _lg_t(screen, "?" if r < nr - 1 else "우승", (q.centerx, q.y + (18 if n == 8 else 5)), 32 if n == 8 else 25, (110, 120, 164))
                    continue
                col = _LG_T[t][2]
                k = 0.22 if s is not None and not win else 0.6
                pygame.draw.rect(screen, tuple(int(v * k + 8) for v in col), q, border_radius=22)
                pygame.draw.rect(screen, col if k > 0.5 else (70, 74, 100), q, 3, border_radius=22)
                g = _lg_logo(t, 84 if n == 8 else 52)
                screen.blit(g, g.get_rect(center=(q.x + (48 if n == 8 else 30), q.centery)))
                _lg_t(screen, _LG_T[t][0], (q.x + (100 if n == 8 else 62), q.y + (18 if n == 8 else 5)), 34 if n == 8 else 25, (255, 255, 255) if k > 0.5 else (150, 154, 176), al="l", mw=200)
                if s is not None:
                    _lg_t(screen, str(s[i % 2]), (q.right - 32, q.y + (10 if n == 8 else 2)), 44 if n == 8 else 30, (255, 228, 120) if win else (160, 166, 190))
        for i, r in BX.items():
            ui.button(screen, r, "보기", "lg_v%d%d" % (rd, i), (214, 40, 60), size=30 if n == 8 else 23)
        if len(cur) == 1:                                                          # 우승 축하
            u = now - t0
            t = cur[0]
            g = _lg_logo(t, 300)
            z = 1 + 0.5 * max(0.0, 1 - u / 0.4) ** 2
            g = g if z < 1.02 else pygame.transform.smoothscale(g, (int(300 * z), int(300 * z)))
            screen.blit(g, g.get_rect(center=(X[nr - 1] + CW // 2, 330)))
            _cupm_cup(screen, X[nr - 1] + CW // 2, 800 + 6 * math.sin(now * 2), 110, (255, 206, 80))
            for i in range(90):
                x, v = (i * 211) % WIDTH, 150 + i * 37 % 260
                y = (u * v - (i * 97) % 900) % (HEIGHT + 40) if u * v > (i * 97) % 900 else -20
                pygame.draw.circle(screen, (_LG_T[t][2], (255, 255, 255), (255, 226, 110))[i % 3], (int(x + 20 * math.sin(u * 3 + i)), int(y)), 6)
        bt.draw(screen, ui, [("quit", "나가기", False)] + ([("rest", "이 라운드 결과만 보기", False), ("next", "다음 경기 보기", True)] if todo else []))
        pygame.display.flip()


# ---------------- 시작 화면 ----------------
def _lg_home(screen, st):
    ui = _ui_for_screen()
    ui.enter()
    clk = pygame.time.Clock()
    back = pygame.Rect(60, 40, 170, 70)
    TL = [("season", "시즌"), ("tour", "8강 토너먼트"), ("t16", "16강 토너먼트"), ("one", "단판 경기")]
    TR = [pygame.Rect(WIDTH // 2 - 692 + i * 350, 134, 336, 76) for i in range(4)]
    if st["kind"] not in [k for k, _ in TL]:
        st["kind"] = "season"
    MD = [("mix", "세트마다 바꾸기", (150, 160, 200))] + [(k, v[0], v[1]) for k, v in _LG_MODE.items()]
    MR = [pygame.Rect(330 + i * 308, 232, 296, 72) for i in range(5)]
    NR = [(n, pygame.Rect(330 + i * 350, 322, 336, 70)) for i, n in enumerate((1, 2, 3))]
    go = pygame.Rect(WIDTH // 2 - 260, 936, 520, 112)
    GR = [pygame.Rect(118 + i * 220, 646, 206, 250) for i in range(8)]
    PG = [pygame.Rect(WIDTH - 118 - 330 + i * 220, 580, 110, 54) for i in range(2)]
    npg = (len(_LG_T) + 7) // 8
    while True:
        clk.tick(60)
        now = _bs_time.time()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return False
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return True
            if ev.type == pygame.MOUSEBUTTONDOWN and getattr(ev, "button", 1) == 1:
                if back.collidepoint(ev.pos):
                    return False
                if go.collidepoint(ev.pos):
                    return True
                if _LGR_R.collidepoint(ev.pos):
                    _lgr_room(screen)
                    ui.enter()
                    break
                for (k, _), r in zip(TL, TR):
                    if r.collidepoint(ev.pos):
                        st["kind"] = k
                        _sfx("tick", 0.8)
                for (k, _, _), r in zip(MD, MR):
                    if r.collidepoint(ev.pos):
                        st["mode"] = k
                        _sfx("tick", 0.8)
                for n, r in NR:
                    if r.collidepoint(ev.pos):
                        st["need"] = n
                        _sfx("tick", 0.8)
                _lgx_home_tap(st, ev.pos)
                for i, r in enumerate(PG):
                    if r.collidepoint(ev.pos):
                        st["pg"] = (st.get("pg", 0) + (1 if i else -1)) % npg
                        _sfx("tick", 0.8)
                if st["kind"] == "one":
                    for i, r in enumerate(GR):
                        i += st.get("pg", 0) * 8
                        if i < len(_LG_T) and r.collidepoint(ev.pos):
                            if i in st["t"]:
                                st["t"].remove(i)
                            else:
                                st["t"] = (st["t"] + [i])[-2:]
                            _sfx("pick", 0.8)
        ui.update_mouse()
        ui.background(screen)
        ui.button(screen, back, "← 뒤로", "lg_b", (52, 54, 66), size=30)
        ui.text(screen, "AI 리그", (WIDTH // 2, 30), 84, (255, 255, 255), center=True)
        for (k, s), r in zip(TL, TR):
            ui.button(screen, r, s, "lg_k" + k, (214, 40, 60) if st["kind"] == k else (46, 50, 92), size=38)
        ui.text(screen, "모드", (118, 250), 30, (206, 214, 240))
        for (k, s, c), r in zip(MD, MR):
            on = st["mode"] == k
            ui.button(screen, r, s, "lg_m" + k, tuple(int(v * 0.8) for v in c) if on else (46, 50, 92), size=34)
        ui.text(screen, "경기 길이", (118, 338), 30, (206, 214, 240))
        for n, r in NR:
            ui.button(screen, r, {1: "1세트 (짧게)", 2: "2세트 먼저", 3: "3세트 먼저"}[n], "lg_n%d" % n, (90, 110, 230) if st["need"] == n else (46, 50, 92), size=30)
        ui.text(screen, "맞붙을 두 팀을 고르세요 (안 고르면 랜덤)" if st["kind"] == "one" else "시즌: 10팀이 모두 한 번씩 붙고 위 4팀이 플레이오프 (이어서 볼 수 있음)" if st["kind"] == "season" else "참가 팀 %d (대회마다 새로 뽑아요)" % len(_LG_T), (118, 592), 30, (206, 214, 240))
        rec = _lg_rec()
        _lgx_home_draw(screen, ui, st)
        for i, r in enumerate(PG):
            ui.button(screen, r, "다음" if i else "이전", "lg_pg%d" % i, (70, 76, 130), size=28)
        _lg_t(screen, "%d / %d" % (st.get("pg", 0) + 1, npg), ((PG[0].right + PG[1].x) // 2, PG[0].y + 8), 30)
        for i, r in enumerate(GR):
            i += st.get("pg", 0) * 8
            if i >= len(_LG_T):
                continue
            nm, tag, col, *_ = _LG_T[i]
            on = st["kind"] == "one" and i in st["t"]
            pygame.draw.rect(screen, tuple(int(v * (0.62 if on else 0.30)) for v in col), r, border_radius=28)
            pygame.draw.rect(screen, (255, 236, 150) if on else col, r, 6 if on else 2, border_radius=28)
            g = _lg_logo(i, 140)
            screen.blit(g, g.get_rect(center=(r.centerx, r.y + 88 + (int(5 * math.sin(now * 3)) if on else 0))))
            _lg_t(screen, nm, (r.centerx, r.y + 166), 30, mw=190)
            n = int(rec["cup"].get(tag, 0) or 0)
            _lg_t(screen, ("우승 %d번" % n if n else _LG_T[i][1]) + ("  %d점" % rec["elo"][tag] if tag in rec["elo"] else ""), (r.centerx, r.y + 208), 24, (255, 228, 120) if n else (190, 198, 226))
        ui.button(screen, _LGR_R, "기록실", "lg_room", (90, 110, 230), size=30)
        ui.button(screen, go, "중계 시작", "lg_go", (214, 40, 60), size=52)
        if rec["n"]:
            _lg_t(screen, "본 경기 %d  ·  예측 적중 %d" % (rec["n"], rec["ok"]), (WIDTH - 60, 50), 28, (255, 232, 150), al="r")
        pygame.display.flip()


_LG_ST = {"kind": "season", "mode": "mix", "need": 1, "t": [], "rule": "off", "ev": "auto"}


def run_league(screen, font, kc=None):
    kc = kc or load_key_config()
    st = _LG_ST
    while True:
        if not _lg_home(screen, st):
            break
        try:
            if st["kind"] == "season":
                _lgs_run(screen, font, kc, st["need"], st["mode"])
            elif st["kind"] != "one":
                _lg_tour(screen, font, kc, st["need"], st["mode"], 16 if st["kind"] == "t16" else 8)
            else:
                L = list(st["t"])
                while len(L) < 2:
                    L.append(random.choice([i for i in range(len(_LG_T)) if i not in L]))
                _lg_match(screen, font, kc, _lg_new(L[0], L[1], st["need"], st["mode"], "AI 리그  친선 경기"))
        except _LgQuit:
            pass
        _bs_music("menu")
    _LG_ART.pop(("buf",), None)
    for k in [k for k in _LG_ART if k[0] in ("t", "bg", "f", "g")]:                 # 메모리 돌려줌
        del _LG_ART[k]


# ---------------- 유준볼 슛 개선 (모든 유준볼 경기) ----------------
YB_V0, YB_FR = 500.0, 532.0                                                     # 666·315 의 0.75배: 속도 500, 거리 235
_yb_act_prev = _yb_ai_act


def _yb_ai_act(w, p):
    """AI 슛: 공이 실제로 갈 길을 골문 곳곳으로 그려 보고, 들어가는 길 중 수비가 가장 먼 쪽으로 참. 없으면 예전 판단(패스·튕기기)"""
    yb, t = w.yb, w.time
    if yb["own"] is not p or t < getattr(p, "_yb_ai_t", 0.0) or t - yb["pick"] < 0.12:
        return
    eg = _yb_goal(1 - p.team)
    if t >= getattr(p, "_yb_s2", 0.0) and abs(eg.x - p.pos.x) < _yb_dist_stop(YB_V0) * 0.97:
        p._yb_s2 = t + 0.12
        foes = [e for e in w.players if e.alive and e.team != p.team and _yb_can(e) and not _yb_cc(e, t)]
        atk, held = _yb_atk(p.team), t - yb["pick"]
        best, bv = None, 0.0
        for oy in (0, -45, 45, -85, 85, -118, 118):
            g = vec2(eg.x + atk * 26, eg.y + oy)
            d = g - p.pos
            bl = _yb_blocked_by(w, p, g, foes)
            if bl > 0.72:
                continue
            v = 1.0 - bl - d.length() / 2600.0 + min(0.3, held * 0.12)
            if v > bv and _yb_trace(w, p, d, 1.0 / 30.0)[1] == "goal":
                bv, best = v, d
        if best is not None and bv > 0.38:
            p._yb_ai_t = t + 0.07
            return _yb_shoot(w, p, best)
    return _yb_act_prev(w, p)


_LG_R = pygame.Rect(1128, 142, 250, 56)
_lg_menu_prev, _lg_hit_prev = _draw_main_menu, _lobby_hit


def _draw_main_menu(screen, two_players):
    r = _lg_menu_prev(screen, two_players)
    ui = _MENU_UI[0]
    if ui is not None and not _outdated():
        ui.button(screen, _LG_R, "   AI 리그 중계", "lg_menu", (214, 40, 60), size=27)
        if int(_bs_time.time() * 2) % 2:
            pygame.draw.circle(screen, (255, 255, 255), (_LG_R.x + 30, _LG_R.centery - 1), 8)
    return r


def _lobby_hit(pos):
    if not _outdated() and _LG_R.collidepoint(pos):
        return pygame.K_F10
    return _lg_hit_prev(pos)


_lg_pgclean_prev = _pg_clean


def _pg_clean(s):
    out = _lg_pgclean_prev(s)
    r = s.get("lg") if isinstance(s.get("lg"), dict) else {}
    c = r.get("cup") if isinstance(r.get("cup"), dict) else {}
    out["lg"] = {"ok": _bk_int(r.get("ok"), 0, 99999, 0), "n": _bk_int(r.get("n"), 0, 99999, 0), "cup": {t[1]: _bk_int(c.get(t[1]), 0, 99999, 0) for t in _LG_T if c.get(t[1])}}
    e = r.get("elo") if isinstance(r.get("elo"), dict) else {}
    out["lg"]["elo"] = {t[1]: _bk_int(e.get(t[1]), 0, 9999, 1000) for t in _LG_T if e.get(t[1])}
    return out
