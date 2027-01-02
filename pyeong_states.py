"""평형 최종 모양의 면적 유형별 상태를 전국에서 셈(건수만, 이름·지번 안 찍음). supply_release.py make 바로 뒤, 같은 환경으로.
   python pyeong_states.py <engine/scripts> <pub/data> <갈래에서 빼기 전 hub> <presale_ty.json> [판]
   ㉮ 공고와 대장(새 규칙 또는 지금 공개 값)이 ±0.5㎡ 로 같음 · ㉯ 새 규칙이 답하고 견줄 공고가 없음 · ㉰ 그 밖(까닭별)"""
import sys, os, re, json
from collections import Counter, defaultdict
sys.path.insert(0, sys.argv[1]); import structure as S, supply_release as R, area_official as O
site, hubd, ty = sys.argv[2:5]; rid = sys.argv[5] if len(sys.argv) > 5 else 'bulk-202611'
# ---- 공고 잇기: 주소의 동을 먼저 봄(engine 로컬 360d8bd7 과 같은 글자)
_EMD = re.compile(r'[가-힣0-9]+?(?:동\d+가|로\d+가|동|읍|면|리|가)(?=$|[^가-힣0-9])')
def emd_words(t): return {w for w in _EMD.findall(t or '') if len(w) > 1}      # 공고 주소에 적힌 읍·면·동·리 이름


def same_place(name, A):
    """대장 법정동 이름('수원시 권선구 금곡동'·'아산시 배방읍 공수리')과 공고 주소의 동 이름들 → True 같음 · False 다른 곳 · None 알 수 없음(공고에 동 이름이 없거나 법정동 이름표가 없음).
    주소에 그 읍·면의 다른 리가 적혀 있으면 다른 곳. '성수동'은 '성수동1가'와 같은 곳"""
    w = [x for x in (name or '').split() if re.search(r'(동|읍|면|리|가)$', x)]
    if not w or not A: return None
    last = w[-1]; hit = lambda x: x in A or re.sub(r'\d+가$', '', x) in A
    if hit(last): return True
    if last.endswith('리') and len(w) > 1 and hit(w[-2]): return None if not any(a.endswith('리') for a in A) else False
    return False


def link(lots, G, names=None):
    """lots {(동코드, 지번): (이름, {전용})} → {지번 열쇠: [공고 번호, 이름, 공고일, {전용: {공급}}]} · 공급면적은 보지 않음
    근거 차례(ChatGPT #640 — 면적만 같은 다른 동의 단지에 이어지던 것): ① 공고 주소의 동과 대장 동이 다르면 잇지 않음 ② 동이 같으면 단지 이름이 같거나 소수 면적 둘 이상·60% 가 맞을 때
    ③ 공고에 동이 없으면(도로명·지구) 이름과 면적이 모두 맞을 때만. 후보가 여럿이면 동+이름 → 동 → 이름+면적 차례로, 같은 차례에서 둘 이상이면 잇지 않음(면적 개수로 고르지 않음)"""
    import presale as Q
    if names is None:
        import structure as ST; names = ST.bjd_all_names()
    out = {}; C = Counter()
    for no, nm, A, pb, S in G:
        hit = defaultdict(list); near = Counter()
        for k, (n, E) in lots.items():
            h = [a for a in S if a in E]; fine = len([a for a in h if round(a, 1) != a]) >= 2 and len(h) >= .6 * len(S); nk = bool(h) and bool(Q.name_match(n, nm))
            if not (fine or nk): continue
            sp = same_place(names.get(k[0]) if isinstance(k, tuple) else None, A)
            if sp is False: near['다른 동'] += 1
            elif sp: hit[0 if nk else 1].append(k)
            elif nk and fine: hit[2].append(k)
            else: near['동을 모르고 이름·면적 가운데 하나만'] += 1
        top = hit[min(hit)] if hit else []
        if not top: C['공고: 잇지 않음(' + near.most_common(1)[0][0] + ')' if near else '공고: 대장에 없음(짓는 중 포함)'] += 1; continue
        if len(top) > 1: C['공고: 지번이 여럿'] += 1; continue
        C['공고: 이어짐'] += 1; C[('공고 근거: 동+이름', '공고 근거: 동+면적', '공고 근거: 이름+면적(동 없음)')[min(hit)]] += 1; o = out.setdefault(top[0], [no, nm, pb, {}])
        for a, v in S.items(): o[3].setdefault(a, set()).update(v)           # 같은 단지의 다시 낸 공고는 한 단지로
    return out, C



NM = S.bjd_all_names(); G = defaultdict(list); REF = '202611'
for no, p in (json.load(open(ty, encoding='utf-8')).get('pj') or {}).items():
    if (p.get('mv') or '') > REF: continue
    s0 = defaultdict(set)
    for t in p.get('ty') or ():
        if t[1] and t[2]: s0[round(t[1], 4)].add(t[2])
    if s0: G[p['g']].append((no, p['nm'], frozenset(emd_words(p.get('dg')) | emd_words(p.get('ad'))), p.get('pb') or '', dict(s0)))
A = defaultdict(Counter); DJ = defaultdict(set); TR = defaultdict(Counter); WHY = Counter(); WT = Counter(); LK = Counter(); YR = defaultdict(Counter); ACC = defaultdict(list); SD = defaultdict(Counter); BADN = Counter()
def year(g, j, hub): return ''
for f in sorted(os.listdir(os.path.join(site, 'price'))):
    g = f[:5]
    if f != g + '.json' or not g.isdigit(): continue
    P = json.load(open(os.path.join(site, 'price', f), encoding='utf-8')); lf = os.path.join(site, 'supply', f); U = (json.load(open(lf, encoding='utf-8')).get('u') or {}) if os.path.exists(lf) else {}
    T = defaultdict(Counter)                                                  # 단지 → 거래 전용면적 → 최근 1년 거래 수
    last = max((t[0] for u in P['units'] for t in (u[11] or ())), default=0); cut = last - 10000
    for u in P['units']:
        for t in u[11] or ():
            if t[0] > cut: T[f'{u[1]}|{S.jnorm(u[8])}|{u[2]}'][float(t[1])] += 1
    H = {h[:10]: S.gz_load(os.path.join(hubd, h)) for h in os.listdir(hubd) if h[:5] == g and h.endswith('.json.gz')}
    X = {(c, j): x for c, h in H.items() for j, x in (h.get('lots') or {}).items()}; HN = {c: NM.get(c) or h.get('name') or '' for c, h in H.items()}
    E = {k: (x['nm'], {round(float(e), 4) for t in x['types'].values() for e in t.get('exr') or ()}) for k, x in X.items()}; M, c0 = link(E, G.get(g, []), HN); LK.update(c0)
    DM = S.dong_map({c: dict(x) for c, x in R.hub_of(rid, g).items()}, g); KEYS = set(T) | {'|'.join([k.split('|')[0], S.jnorm(k.split('|')[1]), *k.split('|')[2:]]) for k in U}; LV = {'|'.join([k.split('|')[0], S.jnorm(k.split('|')[1]), *k.split('|')[2:]]): v for k, v in U.items()}
    for k in KEYS:
        d, j = k.split('|')[:2]; c = (DM.get(d) or ('',))[0]; lot = (c, j); x = X.get(lot); m = M.get(lot); live = {float(r[0]): r for r in LV.get(k, ())}; pub = k in LV
        for a in set(T[k]) | set(live):
            n = T[k][a]; L = live.get(a); ty1 = None
            if x:
                q = [(abs(float(e) - a), b, t) for b, t in x['types'].items() if (not t.get('purp') or S.is_res(t['purp'])) for e in t.get('exr') or ()]
                q = sorted((z for z in q if z[0] < .0051), key=lambda z: (z[0], z[1])); ty1 = q[0] if q and len({z[1] for z in q if z[0] - q[0][0] < 1e-9}) == 1 else None
            t = ty1[2] if ty1 else None; v = R.value(t, ty1[1]) if t else None; off = set()
            if m and t:
                off = {s1 for e in t.get('exr') or () for s1 in m[3].get(round(float(e), 4), ())}; ok = {s1 for s1 in off if R.RATIO[0] <= s1 / a <= R.RATIO[1]}
                if off and not ok: BADN['공고 비율이 1.05~1.8 밖(계약면적 등)'] += 1
                off = ok
            near = lambda z: z is not None and any(abs(z - s1) <= .5 for s1 in off)
            new = v if v is not None and t.get('w') else None
            if off and new is not None: ACC['새 규칙 값'].append(min((new - s1 for s1 in off), key=abs))
            if off and L: ACC['지금 공개 값'].append(min((L[1] - s1 for s1 in off), key=abs)); 
            if off and L and new is not None: ACC['같은 면적: 지금 공개 값'].append(min((L[1] - s1 for s1 in off), key=abs)); ACC['같은 면적: 새 규칙 값'].append(min((new - s1 for s1 in off), key=abs))
            if off and (near(new) or near(L[1] if L else None) or near(v)): st, why = 'ㄱ 공고로 확인', ''
            elif off: st, why = 'ㄷ 확인 중', '공고와 대장이 다름'
            elif new is not None: st, why = 'ㄴ 대장으로 확인', ''
            else:
                st = 'ㄷ 확인 중'; why = '대장 지번을 못 이음' if not x else '거래 면적을 대장 유형에 못 이음' if not t else '벽체 줄이 없음' if v is not None else '호마다 값이 다름' if t.get('sup') is not None else '모르는 말·층 또는 계단 줄 없음'
            for w in (('전국 거래 있는 면적',) if n else ()) + (('공개 중',) if L else ()):
                A[w][st] += 1; DJ[(w, st)].add((g, k)); TR[w][st] += n
                if why: WHY[(w, why)] += 1; WT[(w, why)] += n
            if L: SD[g[:2]][st] += 1
            if off and not (near(new) or near(L[1] if L else None) or near(v)) and t:                                                    # 공고 쪽이 틀렸을 수 있는지: 전용+모든 공용(계약면적)과 같거나, 공용이 아주 작음
                full = a + (t.get('pub') or 0); BADN['공고와 다름: ' + ('공고가 계약면적과 같음' if any(abs(s1 - full) <= .5 for s1 in off) else '공고의 공용이 전용의 12% 미만(계단 빠짐 의심)' if max(off) / a < 1.12 else '그 밖')] += 1
tot = lambda c: sum(c.values()) or 1
for w in A:
    allk = set().union(*[v for (w1, _), v in DJ.items() if w1 == w]); print(f'[평형 상태] {w} · 면적 {sum(A[w].values())} · 단지 {len(allk)} · 최근 1년 거래 {sum(TR[w].values())}')
    for st in sorted(A[w]): print(f'[평형 상태]   {st} · 면적 {A[w][st]} ({A[w][st] / tot(A[w]):.1%}) · 그런 면적이 있는 단지 {len(DJ[(w, st)])} · 거래 {TR[w][st]} ({TR[w][st] / tot(TR[w]):.1%})')
    un = DJ[(w, 'ㄷ 확인 중')] - DJ[(w, 'ㄱ 공고로 확인')] - DJ[(w, 'ㄴ 대장으로 확인')]; print(f'[평형 상태]   모든 면적이 확인 중인 단지 {len(un)}')
    for (w1, y), n in sorted(WHY.items(), key=lambda z: -z[1]):
        if w1 == w: print(f'[평형 상태]   까닭 {y} · 면적 {n} · 거래 {WT[(w1, y)]}')
for k, v in ACC.items(): print('[평형 상태] 공고와 견줌 ·', k, json.dumps(R.rates(v), ensure_ascii=False))
print('[평형 상태] 공고 잇기', dict(LK)); print('[평형 상태] 공고 쪽 의심', dict(BADN)); print('[평형 상태] 시·도(공개 중 면적)', {k: dict(v) for k, v in sorted(SD.items())})
