# -*- coding: utf-8 -*-
"""실측(evo/skillprobe.py → spec_raw.json) + 손으로 정한 아이콘 → skill_spec.json"""
import json, sys
# 브롤러: "Q아이콘 E아이콘" (실제 효과 기준). 종류: attack aoe heal shield move buff trap summon cc ult skull shot blink stun pull invis
ICONS = """
ranger shot move;tank cc shield;assassin attack invis;toji buff blink;medic heal heal;grenadier aoe trap;guardian shield aoe;artillery aoe shot
vanguard buff aoe;trapper trap trap;storm stun aoe;scout buff attack;bruiser aoe buff;toxic aoe trap;frost cc cc;warden attack shield
ember shot aoe;zeropang aoe trap;voltrix stun buff;spiderman pull move;mocobomb aoe aoe;crashno attack aoe;nebulloid shot pull;gojo shot attack
sukuna attack ult;reaper heal attack;leesin shot shield;psyker stun aoe;higuruma ult attack;hakari ult buff;grabber pull aoe;rewinder blink buff
bunnyhop aoe aoe;sacrifice buff shot;shockworld stun aoe;reze aoe skull;nytrom buff aoe;magma shot aoe;despair shot aoe;chunram attack aoe
mahoraga buff attack;jogo shot aoe;makima cc shot;naoya move buff;yuta buff summon;erceus aoe ult;denji buff buff;reinhard shield attack
shadow attack aoe;aizen blink trap;gundevil shot aoe;yokai summon blink;reguard shield trap;okinawa aoe attack;perfect_face buff blink;subaru buff aoe
infinity_detector buff cc;mogger attack move;oblivion aoe blink;red_dragon_apocalypse aoe ult;trickster blink trap;cheater buff trap;aizo cc blink;nebula shot move
soul_master summon aoe;warigari blink summon;alea buff buff;aoni move attack;akani buff shield;midorini trap cc;shironi shield cc;marionettist buff cc
sheep_eat_human pull summon;baldwin_iv move shield;corrupted_toxic trap trap;leesin_corrupted shot shield;gojo_shibuya shot heal;saitama attack move;coco cc shield;inferno aoe aoe
charger attack shield;yoin invis shot;sans shot cc;full_rage aoe buff;tokyo_madness stun cc;yoru summon buff;yoon_suk_yeol heal summon;villain shot blink
alphamale buff stun;shield_counter attack shield;death_creator summon aoe;hitman shot invis;avantgarde trap ult;indominus stun attack;saber shield attack;claude buff cc
eclipse ult move;slasher pull invis;ragdoller shot trap;nonbreath buff aoe;bibimmyeon aoe heal;rainbowking move cc;memory_patcher cc heal;saptipus trap trap
marcus shield move;excusemesir stun shield;void_worm move pull;lane_devil buff attack;greek_gifter summon summon;obsidian cc trap;bad_idol buff aoe;chaos_rand ult blink
death_deal shot skull;dragunov buff trap;kimoi cc summon;hunter cc shield;worms summon move;owl summon move
"""
# 범위 표시를 손으로 고치는 것: "-" = 표시 안 함(자기 강화·회복), c=내 주변 원, l=직선, m=이동 거리, t=대상 필요 거리
RANGE = {"owl": ["t:620", "t:620"], "higuruma": ["t:460", "c:150"], "worms": ["t:480", "t:620"], "kimoi": ["t:300", "-"], "hunter": ["l:380", "c:190"], "toji": ["-", "-"], "rewinder": ["-", "-"], "makima": [None, None], "medic": ["-", None], "scout": ["-", "-"],
         "cheater": ["-", None], "yuta": [None, "-"], "hakari": [None, "-"], "dragunov": ["-", None], "yoon_suk_yeol": ["-", None],
         "alphamale": ["-", None], "claude": ["-", None], "hitman": [None, "-"], "denji": [None, "-"], "marcus": ["-", None], "lane_devil": ["-", None]}

def rng(r):
    if not r:
        return None
    if r.get("need"):
        return ["t", r["need"]]
    h, m = r.get("hit", 0), min(600, r.get("move", 0))
    if h > 100 or (h and r.get("dmg", 0) > 150):
        return ["c", h] if r.get("round") else ["l", max(h, m)]
    if m >= 120:
        return ["m", m]
    return None

def main(raw):
    d = json.load(open(raw))
    ic = {}
    for tok in ICONS.replace("\n", ";").split(";"):
        p = tok.split()
        if p:
            ic[p[0]] = (p[1], p[2])
    out = {}
    for a, rec in d.items():
        ov = RANGE.get(a, [None, None])
        g = []
        for i, s in enumerate("qe"):
            o = ov[i]
            g.append(None if o == "-" else ([o.split(":")[0], int(o.split(":")[1])] if o else rng(rec.get(s))))
        out[a] = {"i": ic.get(a), "r": g}
    miss = [a for a in d if a not in ic]
    print("브롤러", len(out), "아이콘 없음", miss)
    json.dump(out, open("skill_spec.json", "w"), ensure_ascii=False, separators=(",", ":"))

main(sys.argv[1])
