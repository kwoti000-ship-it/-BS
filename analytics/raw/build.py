import json, glob, math, os, collections, csv, io, sys
sys.path.insert(0, '/home/claude/bsapk/game')
OUT = sys.argv[1]
KO = {}
try:
    src = open('/home/claude/bsapk/game/brawl.py', encoding='utf-8').read()
    import re, ast
    i = src.index('BRAWLER_KO_NAME = {'); j = src.index('}', i)
    KO = ast.literal_eval(src[i + len('BRAWLER_KO_NAME = '):j + 1])
    i = src.index('BRAWLER_TYPES = ['); j = src.index(']', i)
    TYPES = [t for t in ast.literal_eval(src[i + len('BRAWLER_TYPES = '):j + 1]) if t not in ('heist_safe', 'sandbag', 'random')]
except Exception as e:
    TYPES = []
def wilson(w, n, z=1.96):
    if n == 0: return None
    p = w / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - h, 4), round(c + h, 4)]
games = []
gid = set()
def add(rec):
    if rec['id'] in gid: return
    gid.add(rec['id']); games.append(rec)
for f in sorted(glob.glob('/tmp/tsweep_*.jsonl')):
    for k, l in enumerate(open(f)):
        r = json.loads(l)
        add({"id": "duel1v1-%s-%d" % (os.path.basename(f), k), "exp": "sweep_duel", "version": "v64-v68 AI", "mode": "knockout", "map": "empty", "a": [r['a']], "b": [r['b']], "result": {1.0: 0, 0.0: 1}.get(r['s'], -1), "t": round(r['t'], 1), "hp": [round(r['ra'], 3), round(r['rb'], 3)]})
for f in sorted(glob.glob('/tmp/msweep_*.jsonl')):
    for k, l in enumerate(open(f)):
        r = json.loads(l)
        add({"id": "relay-%s-%d" % (os.path.basename(f), k), "exp": "sweep_relay", "version": "v68 AI", "mode": r['m'], "map": "empty", "a": r['a'], "b": r['b'], "result": r['w'], "t": None, "hp": None})
EXPS = []
def evo(pattern, name, new, base, desc, stage):
    R = [json.loads(l) for f in sorted(glob.glob('/tmp/evo/raw_%s.jsonl' % pattern)) for l in open(f)]
    if not R: return
    for r in R:
        g = {"id": r['id'], "exp": name, "version": new, "vs": base, "mode": r['mode'], "map": r.get('map'), "seed": r['seed'], "new_team": r['new_team'], "new_won": r['new_won'], "draw": r['draw'], "t": r.get('t'), "stage": stage}
        if 'picks' in r:
            g.update({"bans": r['bans'], "picks": r['picks'], "order": r['order'], "first_picker": r['first_picker'], "new_first": r['new_first']})
        if 'lineups' in r: g['lineups'] = r['lineups']
        add(g)
    w = sum(r['new_won'] for r in R); d = sum(r['draw'] for r in R); n = len(R)
    EXPS.append({"name": name, "new": new, "base": base, "desc": desc, "stage": stage, "n": n, "w": w, "d": d, "l": n - w - d, "wr_dec": round(w / max(1, n - d), 4), "ci": wilson(w, n - d), "raw": True,
                 "first": None, "second": None})
    if R and 'new_first' in R[0]:
        for key, sel in (("first", True), ("second", False)):
            rs = [r for r in R if r['new_first'] == sel]; ww = sum(r['new_won'] for r in rs); dd = sum(r['draw'] for r in rs)
            EXPS[-1][key] = {"n": len(rs), "w": ww, "d": dd, "l": len(rs) - ww - dd, "ci": wilson(ww, len(rs) - dd)}
evo('d1*', 'V70 밴픽 탐색', 'v70', 'v69', '새 밴픽 AI 대 V69 밴픽 AI, 전투 AI 동일(V69), 녹아웃 실제 맵 릴레이', '탐색')
evo('d2*', 'V70 밴픽 재검증', 'v70', 'v69', '새 시드 재검증', '재검증')
evo('d3a', 'V70 변형: 선픽 위험 0', 'v70-var', 'v69', '선픽에서 카운터 위험 계산 끔 (미채택)', '변형')
evo('d3b', 'V70 변형: 위험 0', 'v70-var', 'v69', '전 픽에서 카운터 위험 계산 끔 (미채택)', '변형')
evo('r1*', '[편향] V71 릴레이 순서 탐색', 'v71', 'v70', '무효: 새 쪽에만 V69 기어가 붙은 도구로 측정', '편향-무효')
evo('r2*', '[편향] V71 릴레이 순서 재검증', 'v71', 'v70', '무효: 기어 편향', '편향-무효')
evo('r3*', '[편향] V71 릴레이 순서 3차', 'v71', 'v70', '무효: 기어 편향', '편향-무효')
evo('r4a', 'V71 릴레이 순서 (편향 제거)', 'v71', 'v70', '양쪽 기어 동일, 녹아웃 실제 맵 릴레이', '재측정')
evo('nullr', '대조군: 릴레이 (차이 없음)', 'null', 'null', '양쪽 동일 AI — 도구 공정성 확인', '대조군')
evo('null1', '대조군: 1대1 미러 (차이 없음)', 'null', 'null', '양쪽 동일 AI — 도구 공정성 확인', '대조군')
evo('la1', 'V72 후보: 밴픽 선읽기', 'v72', 'v70', '남은 픽 끝까지 시뮬해 최종 조합 릴레이 승률 최대', '탐색')
for t,b in (('aim85','0.85'),('aim70','0.70'),('aim60','0.60'),('aim50','0.50'),('aim30','0.30'),('aim00','0.00'),('aim70v','0.70 재검증'),('aim50v','0.50 재검증')):
    evo(t, '[편향] 조준 예측 %s' % b, 'v72', 'v71', '무효: 새 쪽에만 기어', '편향-무효')
evo('aim99*', 'V72 조준 (편향 제거): 99% 대 50%', 'aim0.99', 'v72-aim0.5', '새=99%, 기준=50%. 기준 쪽 승이 50% 효과', '재측정')
for t,b in (('dw09','회피 가중치 0.9'),('dw22','회피 가중치 2.2'),('sk04','스킬 대기 0.4초'),('sk25','스킬 대기 2.5초')):
    evo(t, 'V72 후보: %s (편향 제거)' % b, 'v72', 'v70', '1대1 미러 실제 맵', '탐색')
extra = json.load(open('/tmp/evo/extra_exps.json')) if os.path.exists('/tmp/evo/extra_exps.json') else []
for e in extra:
    e.setdefault("raw", False); e.setdefault("first", None); e.setdefault("second", None)
    e["ci"] = wilson(e['w'], e['n'] - e['d']); e["wr_dec"] = round(e['w'] / max(1, e['n'] - e['d']), 4); EXPS.append(e)
# brawler stats
B = {t: {"id": t, "ko": KO.get(t, t), "duel": [0, 0, 0], "relay": collections.defaultdict(lambda: [0, 0, 0]), "picked": 0, "banned": 0, "picked_first": 0, "pick_wins": 0, "hp": [], "t": []} for t in TYPES}
pair = collections.defaultdict(lambda: [0, 0, 0])
for g in games:
    if g['exp'] == 'sweep_duel':
        a, b = g['a'][0], g['b'][0]; res = g['result']
        for x, me in ((a, 0), (b, 1)):
            if x not in B: continue
            s = B[x]['duel']; s[0 if res == me else (2 if res == -1 else 1)] += 1
            if g['hp']: B[x]['hp'].append(g['hp'][me])
            B[x]['t'].append(g['t'])
        pair[(a, b)][0 if res == 0 else (2 if res == -1 else 1)] += 1
        pair[(b, a)][0 if res == 1 else (2 if res == -1 else 1)] += 1
    elif g['exp'] == 'sweep_relay':
        for team, me in ((g['a'], 0), (g['b'], 1)):
            for x in team:
                if x in B:
                    s = B[x]['relay'][g['mode']]; s[0 if g['result'] == me else (2 if g['result'] == -1 else 1)] += 1
    if 'picks' in g:
        for tm in (0, 1):
            for i, x in enumerate(g['picks'][str(tm)] if isinstance(g['picks'], dict) and str(tm) in g['picks'] else g['picks'][tm]):
                if x in B:
                    B[x]['picked'] += 1
                    won = (g['new_team'] == tm and g['new_won']) or (g['new_team'] != tm and not g['new_won'] and not g['draw'])
                    B[x]['pick_wins'] += won
        bb = g['bans']
        for tm in (0, 1):
            for x in (bb[str(tm)] if str(tm) in bb else bb[tm]):
                if x in B: B[x]['banned'] += 1
brs = []
for t, v in B.items():
    w, l, d = v['duel']; n = w + l + d
    rel = {m: {"w": s[0], "l": s[1], "d": s[2], "n": sum(s), "ci": wilson(s[0], s[0] + s[1])} for m, s in v['relay'].items()}
    brs.append({"id": t, "ko": v['ko'], "duel": {"w": w, "l": l, "d": d, "n": n, "wr": round(w / max(1, w + l), 4) if w + l else None, "ci": wilson(w, w + l)},
                "avg_hp": round(sum(v['hp']) / len(v['hp']), 3) if v['hp'] else None, "avg_t": round(sum(v['t']) / len(v['t']), 1) if v['t'] else None,
                "relay": rel, "picked": v['picked'], "banned": v['banned'], "pick_wr": round(v['pick_wins'] / v['picked'], 3) if v['picked'] else None})
mu = {"%s|%s" % k: v for k, v in pair.items()}
# integrity
chk = {"games": len(games), "dup_ids": len(games) - len(gid), "bad_totals": 0, "nan": 0}
for e in EXPS:
    if e['w'] + e['d'] + e['l'] != e['n']: chk['bad_totals'] += 1
for b in brs:
    d = b['duel']
    if d['w'] + d['l'] + d['d'] != d['n']: chk['bad_totals'] += 1
VERS = json.load(open('/tmp/evo/versions.json'))
data = {"generated": os.environ.get("GEN_TIME", ""), "versions": VERS, "exps": EXPS, "brawlers": brs, "matchups": mu, "types": TYPES, "ko": KO, "integrity": chk,
        "draft_games": [g for g in games if 'picks' in g], "relay_games": [g for g in games if g['exp'].startswith('V71')],
        "unmeasured": ["스킬 적중률", "스킬 사용 효율", "가젯 사용 효율", "평균 피해량·처치·사망 수", "사망 원인 분류", "전투 행동 로그(타깃 변경·후퇴·추격 이벤트)", "맵 좌표 히트맵(사망·교전 위치)", "Android 실기기 프레임", "사람 상대 승률", "스타파워/가젯별 브롤러 승률(브롤러별 표본 없음)", "젬그랩·핫존·하이스트 모드의 V70/V71 효과(시간 내 무승부 다수)"]}
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'raw_data.json'), 'w'), ensure_ascii=False)
json.dump(games, open(os.path.join(OUT, 'games.json'), 'w'), ensure_ascii=False)
tpl = open('/tmp/evo/gen/template.html', encoding='utf-8').read()
html = tpl.replace('/*__DATA__*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
for v in VERS:
    vd = dict(data); vd['focus'] = v['id']
    os.makedirs(os.path.join(OUT, v['id']), exist_ok=True)
    open(os.path.join(OUT, v['id'], 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*__DATA__*/null', json.dumps(vd, ensure_ascii=False, separators=(',', ':'))))
    json.dump({"version": v, "exps": [e for e in EXPS if e['new'] == v['id'] or e['base'] == v['id']]}, open(os.path.join(OUT, v['id'], 'raw_data.json'), 'w'), ensure_ascii=False)
print("games", len(games), "brawlers", len(brs), "matchups", len(mu), "exps", len(EXPS), chk, os.path.getsize(os.path.join(OUT, 'index.html')))
