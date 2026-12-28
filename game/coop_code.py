# ======================= V118: 온라인 협동 3대3 (방 모드 9번째 = comp 8) — 친구 + 나 + AI vs AI 셋 =======================
_CO = [None]                # (첫째 사람 캐릭터, 둘째 사람 캐릭터). 협동 판을 만드는 동안과 라운드가 새로 뽑힐 때만 씀
_CO_MODE = {"default": ("섬멸전", (70, 130, 200)), "gemgrab": ("젬 그랩", (160, 100, 255)), "hotzone": ("핫 존", (0, 184, 110)), "yujunball": ("유준볼", (60, 170, 230))}
_CO_LV = {"plain": ("보통",), "rule": ("변칙 규칙",)}
_co_archs_prev, _co_lane_prev = _rl_archs, _rl_lane


def _rl_archs(w, team, pool):
    c = _CO[0]
    if c is None:
        return _co_archs_prev(w, team, pool)
    for a in c:
        if a in pool:
            pool.remove(a)
    out = [pool.pop() for _ in range(3)]
    if team == 0:
        out[1], out[2] = c
    return out


def _rl_lane(team, lane_arch):
    c = _CO[0]
    if c is None:
        return _co_lane_prev(team, lane_arch)
    if team == 0:                                                                 # 가운데 = 첫째, 아래 = 둘째, 위 = AI
        ai = [a for a in lane_arch if a not in c]
        lane_arch[:] = [ai[0] if ai else lane_arch[0], c[0], c[1]]
    return lane_arch


def _co_slot(w, team, lane_i):
    """협동일 때 이 자리를 누가 조종하는지: None = 협동 아님, (사람인지, 조작)"""
    if _CO[0] is None:
        return None
    if team == 0 and lane_i in (1, 2):
        return True, "wasd" if lane_i == 1 else "arrows"
    return False, None


_co_team_prev, _co_my_prev = _mi_team, _ui95_my_team


def _mi_team(w):
    return 0 if w.__dict__.get("_co") else _co_team_prev(w)


def _ui95_my_team(w):
    return 0 if w.__dict__.get("_co") else _co_my_prev(w)


def run_coop_online(screen, font, kc, sess):
    random.seed(sess.seed)
    NETPLAY.COMP = NETPLAY.CompNet(sess)
    q = _rd_setup(screen, sess, "3v3")
    NETPLAY.COMP = None
    if q is None:
        sess.close()
        return
    mine, his, mode, lv = q
    random.seed(sess.seed ^ 0x3C0F)
    try:
        _BS_OFF[0] = False
        globals()["_BOSS_NEXT"] = False
        _MIRROR[0] = None
        _RL_ME[0] = None
        _CO[0] = (mine, his) if sess.host else (his, mine)
        _RL[0] = _rl_draw2() if lv == "rule" else None
        md = pick_map("knockout" if mode == "default" else mode)[1]
        w = World(screen, font, mode=mode, two_players=True, practice_pair=None, competitive_lineups=None, competitive_loadouts=None, key_config=kc,
                  is_3p=False, is_training=False, training_brawler=None)
        w.grid = GridMap(mode=mode, map_data=md)
        _bs_relocate(w)
        w.is_duel_mode = False
        w._co = True
        sess.intro_until = 0
        clk = pygame.time.Clock()
        TOUCHUI.in_match = True
        TOUCHUI.release_all()
        _bs_music("battle")
        while NETPLAY.run_frame(sess, w, screen, font, clk) == "run":
            pass
    finally:
        _CO[0] = _RL[0] = None
        TOUCHUI.in_match = False
        TOUCHUI.release_all()
    if getattr(sess, "rematch_ok", False):
        sess.rematch_ok = False
        _REMATCH[0] = sess
