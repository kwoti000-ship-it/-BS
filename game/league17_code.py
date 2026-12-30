# ================ V153: 대회 밸런스 — 캐릭터 힘을 맞춰 픽보다 플레이로 갈리게 (중계 경기에서만) ================
_LGP = {"c": 0.17, "cap": 1.2}
_LGP_FIX = {"ranger": 0.142, "tank": -0.484, "assassin": 0.328, "toji": -0.19, "medic": -0.073, "grenadier": -0.289, "guardian": 0.144, "artillery": -0.156, "vanguard": 0.23, "trapper": 0.487, "storm": 0.286, "scout": 0.34, "bruiser": 0.505, "toxic": -0.7, "frost": -0.489, "warden": -0.7, "ember": -0.203, "zeropang": -0.326, "voltrix": -0.466, "spiderman": -0.292, "mocobomb": 0.296, "crashno": 0.339, "nebulloid": -0.131, "gojo": -0.152, "sukuna": -0.371, "reaper": 0.06, "leesin": 0.068, "psyker": 0.071, "higuruma": -0.013, "hakari": -0.416, "grabber": -0.017, "rewinder": -0.233, "bunnyhop": 0.141, "sacrifice": -0.7, "shockworld": 0.022, "reze": 0.286, "nytrom": 0.024, "magma": 0.048, "despair": -0.068, "chunram": 0.492, "mahoraga": 0.358, "jogo": -0.278, "makima": 0.13, "naoya": 0.484, "yuta": 0.317, "erceus": 0.496, "denji": 0.302, "reinhard": 0.388, "shadow": -0.268, "aizen": 0.386, "gundevil": 0.278, "yokai": -0.114, "reguard": 0.234, "okinawa": -0.004, "perfect_face": -0.264, "subaru": 0.261, "infinity_detector": 0.016, "mogger": -0.055, "oblivion": 0.057, "red_dragon_apocalypse": -0.04, "trickster": 0.345, "cheater": 0.151, "aizo": -0.437, "nebula": 0.102, "soul_master": 0.128, "warigari": -0.49, "alea": -0.24, "aoni": -0.126, "akani": 0.445, "midorini": -0.283, "shironi": 0.227, "marionettist": -0.147, "sheep_eat_human": 0.272, "baldwin_iv": -0.398, "corrupted_toxic": 0.543, "leesin_corrupted": -0.066, "gojo_shibuya": 0.088, "saitama": 0.438, "coco": 0.38, "inferno": -0.439, "charger": -0.074, "yoin": 0.283, "sans": -0.7, "full_rage": -0.7, "tokyo_madness": -0.244, "yoru": -0.098, "yoon_suk_yeol": 0.282, "villain": 0.035, "alphamale": -0.141, "shield_counter": 0.012, "death_creator": 0.041, "hitman": 0.577, "avantgarde": -0.064, "indominus": -0.282, "saber": 0.196, "claude": 0.041, "eclipse": 0.134, "slasher": 0.348, "ragdoller": -0.397, "nonbreath": 0.264, "bibimmyeon": -0.012, "rainbowking": -0.184, "memory_patcher": 0.238, "saptipus": 0.367, "marcus": -0.136, "excusemesir": -0.101, "void_worm": -0.175, "lane_devil": -0.348, "greek_gifter": -0.173, "obsidian": 0.173, "bad_idol": -0.517, "chaos_rand": 0.119, "death_deal": 0.048, "dragunov": 0.192, "kimoi": 0.065, "hunter": 0.109, "worms": 0.394, "owl": -0.056, "baduk": 0.387, "samul": -0.083, "kite": 0.286}                                                                    # 모의 경기에서 표와 다르게 나온 캐릭터 보정 (로그 단위)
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
