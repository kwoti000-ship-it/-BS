# ================ V153: 대회 밸런스 — 캐릭터 힘을 맞춰 픽보다 플레이로 갈리게 (중계 경기에서만) ================
_LGP = {"c": 0.17, "cap": 1.2}
_LGP_FIX = {"ranger": 0.194, "tank": -0.766, "assassin": 0.309, "toji": 0.015, "medic": -0.122, "grenadier": -0.117, "guardian": 0.076, "artillery": -0.108, "vanguard": 0.075, "trapper": 0.449, "storm": 0.24, "scout": 0.218, "bruiser": 0.635, "toxic": -0.9, "frost": -0.816, "warden": -0.9, "ember": 0.016, "zeropang": -0.687, "voltrix": -0.569, "spiderman": -0.135, "mocobomb": 0.543, "crashno": 0.237, "nebulloid": 0.11, "gojo": -0.123, "sukuna": -0.608, "reaper": -0.276, "leesin": 0.093, "psyker": 0.312, "higuruma": 0.177, "hakari": -0.546, "grabber": 0.265, "rewinder": -0.504, "bunnyhop": 0.127, "sacrifice": -0.9, "shockworld": 0.023, "reze": 0.409, "nytrom": 0.145, "magma": 0.051, "despair": 0.2, "chunram": 0.402, "mahoraga": 0.391, "jogo": -0.021, "makima": 0.131, "naoya": 0.266, "yuta": 0.141, "erceus": 0.593, "denji": 0.106, "reinhard": 0.248, "shadow": -0.126, "aizen": 0.102, "gundevil": 0.069, "yokai": 0.048, "reguard": 0.352, "okinawa": 0.069, "perfect_face": -0.702, "subaru": 0.392, "infinity_detector": 0.215, "mogger": 0.296, "oblivion": 0.146, "red_dragon_apocalypse": 0.125, "trickster": 0.279, "cheater": 0.085, "aizo": -0.732, "nebula": 0.263, "soul_master": -0.183, "warigari": -0.192, "alea": -0.616, "aoni": 0.066, "akani": 0.442, "midorini": -0.522, "shironi": 0.425, "marionettist": -0.17, "sheep_eat_human": 0.429, "baldwin_iv": -0.424, "corrupted_toxic": 0.586, "leesin_corrupted": 0.202, "gojo_shibuya": 0.163, "saitama": 0.345, "coco": 0.2, "inferno": -0.232, "charger": -0.089, "yoin": 0.274, "sans": -0.458, "full_rage": -0.887, "tokyo_madness": -0.204, "yoru": 0.295, "yoon_suk_yeol": 0.029, "villain": 0.322, "alphamale": -0.026, "shield_counter": -0.047, "death_creator": 0.018, "hitman": 0.662, "avantgarde": -0.078, "indominus": -0.303, "saber": 0.066, "claude": -0.134, "eclipse": 0.165, "slasher": 0.206, "ragdoller": -0.39, "nonbreath": 0.017, "bibimmyeon": 0.184, "rainbowking": -0.339, "memory_patcher": 0.249, "saptipus": 0.128, "marcus": 0.214, "excusemesir": 0.18, "void_worm": -0.352, "lane_devil": -0.35, "greek_gifter": -0.142, "obsidian": -0.213, "bad_idol": -0.607, "chaos_rand": 0.118, "death_deal": 0.176, "dragunov": 0.177, "kimoi": 0.194, "hunter": 0.239, "worms": 0.268, "owl": -0.046, "baduk": 0.009, "samul": -0.03, "kite": 0.419}                                                                    # 모의 경기에서 표와 다르게 나온 캐릭터 보정 (로그 단위)
_LGP_T = {}


def _lgp_s(mode):
    """캐릭터마다 다른 모두와의 1대1 유불리 평균 (로그 단위, 평균 0)"""
    m = "knockout" if mode == "default" else mode
    T = _LGP_T.get(m)
    if T is None:
        I = _lg_ids()
        J, T = I[::3], {}
        for a in I:
            x = 0.0
            for b in J:
                p = max(0.04, min(0.96, _v71_pwin(a, b, m)))
                x += math.log(p / (1 - p))
            T[a] = x / len(J)
        q = sum(T.values()) / len(T)
        T = _LGP_T[m] = {a: v - q for a, v in T.items()}
    return T


_LGP_PW = {}


def _lg_pw(a, b, mode):
    """대회 밸런스에서 a 가 b 를 상대로 갖는 유불리: 힘 차이는 뺐으니 순수한 상성만 남음"""
    k = (mode, a, b)
    v = _LGP_PW.get(k)
    if v is None:
        p, S = max(0.04, min(0.96, _v71_pwin(a, b, mode))), _lgp_s(mode)
        v = _LGP_PW[k] = 1.0 / (1.0 + math.exp(-(math.log(p / (1 - p)) - S.get(a, 0.0) + S.get(b, 0.0))))
    return v


def _lgp_k(a, mode):
    """이 캐릭터가 주는 피해에 곱하고 받는 피해에서 나누는 값"""
    s = _lgp_s(mode).get(a, 0.0)
    return math.exp(max(-_LGP["cap"], min(_LGP["cap"], -_LGP["c"] * s + _LGP_FIX.get(a, 0.0))))


_lgp_setup_prev, _lgp_take_prev = _lgx_setup, Player.take_damage


def _lgx_setup(w, m):
    r = _lgp_setup_prev(w, m)
    for p in w.players:
        if "_lgb_tr" in p.__dict__:
            p._lgp_k = _lgp_k(p.archetype, w.mode) if _LGP["c"] else 1.0
    return r


def _lgp_take(self, dmg, attacker, *a, **k):
    d = self.__dict__
    if attacker is not None and attacker is not self and "_lgb" in self.world.__dict__ and self.team != getattr(attacker, "team", None):
        o = attacker if "_lgp_k" in attacker.__dict__ else getattr(attacker, "owner", None)
        dmg = dmg * (getattr(o, "_lgp_k", 1.0) if o is not None else 1.0) / d.get("_lgp_k", 1.0)
    return _lgp_take_prev(self, dmg, attacker, *a, **k)


Player.take_damage = _lgp_take
