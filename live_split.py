"""지금 공개 파일(supply/*.json)의 단지를 새 판에서 '그대로 둠 / 확인 중'으로 나눠 셈(건수만, 이름·지번 안 찍음). supply_release.py make 바로 뒤에 같은 환경으로.
   python live_split.py <engine/scripts> <pub/data> <갈래에서 빼기 전 hub 폴더> <presale_ty.json> [판]"""
import sys, os, json, collections
sys.path.insert(0, sys.argv[1]); import structure as S, supply_release as R, area_official as O
site, hubd, ty = sys.argv[2:5]; rid = sys.argv[5] if len(sys.argv) > 5 else 'bulk-202611'
C = collections.defaultdict(collections.Counter); E = collections.defaultdict(list); SD = collections.defaultdict(collections.Counter); ER = collections.defaultdict(set); G = O.notices(ty); A = collections.Counter()
for f in sorted(os.listdir(os.path.join(site, 'supply'))):
    g = f[:5]
    if f != g + '.json' or not g.isdigit(): continue
    U = json.load(open(os.path.join(site, 'supply', f), encoding='utf-8')).get('u') or {}
    if not U: continue
    P1 = {(k, a): (v, ex) for k, L in S.supply_public(S.build_sgg(site, g, R.hub_of(rid, g))[0] or {}).items() for a, v, ex, n in L}; K1 = {k for k, _ in P1}
    L0 = {(c, j): x for (c, j), x in R.lots_of('legacy', g).items()}; ERR = {r['key'][1:]: r['e'] for r in R.against_notice('legacy', G, [g])[0]}; N1 = {r['key'][1:]: r['off'] for r in R.against_notice(rid, G, [g])[0]}
    RAW = {}                                                                     # 빼기 전 새 규칙: 지번마다 벽체 줄 있는 값이 있는지
    for h in os.listdir(hubd):
        if h[:5] == g and h.endswith('.json.gz'):
            for j, x in (S.gz_load(os.path.join(hubd, h)).get('lots') or {}).items(): RAW[(h[:10], j)] = [bool(t.get('w')) for a, t in x['types'].items() if R.value(t, a) is not None]
    DM = S.dong_map({c: dict(x) for c, x in R.hub_of('legacy', g).items()}, g)
    for k, rows in U.items():
        d, j = k.split('|')[:2]; c = (DM.get(d) or ('',))[0]; lot = (c, S.jnorm(j)); w = RAW.get(lot)
        grp = '그대로 둠' if k in K1 else '확인 중'; why = '' if k in K1 else '벽체 줄 없는 갈래' if w and True not in w else '대장 지번을 못 이음' if lot not in L0 else '모르는 말·층 등'
        C[grp][why] += 1; SD[g[:2]][grp] += 1; e0 = ERR.get(lot, {}); off = N1.get(lot, {})
        for a, v, ex, n in rows:
            p = P1.get((k, a)); A[grp + ' 단지의 면적 · ' + ('새 값 없음' if p is None else '새 값 ±0.5㎡' if abs(p[0] - v) <= .5 else '새 값 ±3.3㎡' if abs(p[0] - v) <= 3.3 else '옛 값이 3.3㎡ 넘게 작음' if v < p[0] else '옛 값이 3.3㎡ 넘게 큼')] += 1
            q = next((x for y, x in e0.items() if abs(float(y) - ex) < .006), None)
            if q is not None:
                E[grp + ' 옛 값'].append(q); E[(why or grp) + ' 옛 값(갈래)'].append(q); ER[grp].add((g, k))
                if abs(q) > 3.3: ER[grp + ' 틀린 면적이 있는 단지'].add((g, k))
                if p is not None: E['그대로 둠: 새 값으로 바꾸면'].append(q + p[0] - v)
print('[공개 중 기준] 단지', {k: [sum(v.values()), dict(v)] for k, v in C.items()}, '합', sum(sum(v.values()) for v in C.values()))
print('[공개 중 기준] 면적', dict(A)); print('[공개 중 기준] 시·도', {k: dict(v) for k, v in sorted(SD.items())})
for k, v in E.items(): print('[공개 중 기준] 공고와 견줌 ·', k, json.dumps(R.rates(v), ensure_ascii=False))
print('[공개 중 기준] 공고와 견준 단지', {k: len(v) for k, v in ER.items()})
