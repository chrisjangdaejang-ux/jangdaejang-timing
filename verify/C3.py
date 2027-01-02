"""고친 수집기(#646)를 실제 국토부 응답으로 시험하고, 아파트 전월세 등 '누락 의심'의 까닭을 칸마다 가름. 한 종류씩.
  python C3.py <engine/scripts> git:<원자료 폴더>@HEAD:data <종류> <지난 장부.json | 없음> <늦은 신고 속도 lag.json> [--budget 수] [--minutes 분]
하는 일(모두 #646 의 fetch_month 로 받음)
  ㄱ. 장부에 '누락 의심'이 있는 칸 전부 + 그 종류에서 1,000건의 배수로 끝난 달 전부(전 기간): 빠진 줄이 응답의 어디에 있는지, 늦은 신고 속도로 설명되는지, 다시 받아 적으면 메워지는지
  ㄴ. 지금의 모든 시·군·구 × 세 달: 물은 시군구 코드와 줄에 적힌 코드가 같은지(행정구역이 바뀐 곳 전부 포함), 못 받은 칸이 있는지
  ㄷ. 아파트 매매: landCd 값과 지번의 '산', 본번·부번과 지번 글자가 맞는지
기록에는 시·군·구 코드·달·건수·까닭만 남김. 지번·이름·금액은 메모리에서만 보고 버림. 인증키는 환경값 DATA_GO_KR_KEY 로만 받고 나가는 글은 모두 거름(Veil). 받은 자료는 임시 폴더에만 적고 끝나면 지움."""
import datetime, json, os, re, shutil, sys, tempfile, threading, time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
a = sys.argv[1:]; opt = {a[i][2:]: a[i + 1] for i in range(len(a)) if a[i].startswith('--')}; ENG, ROOT, KIND, LED, LAG = a[:5]
sys.path.insert(0, ENG); os.environ['KIND'] = KIND; TMP = tempfile.mkdtemp()
import collect as C, count_audit as A, molit_check as M
SUB, MF, _, F, X, HOME, DEAL = M.KIND[KIND]; DI = M.DAY[KIND]; kind = lambda s: ' '.join(re.sub(r'\d+', '', s).split())


def dates(ym, d):
    try: return datetime.date(int(ym[:4]), int(ym[4:]), int(d))
    except ValueError: return None


def late(rows, ym, at, today, H):
    """받은 날(at)부터 오늘까지 늦게 들어올 것으로 기대되는 줄 수 — H = [[나이 시작, 끝, 하루 비율]…] (수집 저장소의 지난 판에서 잰 값)"""
    s = 0.0
    for c in rows:
        d = dates(ym, c[DI])
        if d: s += sum(r * max(0, min((today - d).days, b) - max((at - d).days, a_, 0)) for a_, b, r in H)
    return s


def judge(ours, rows, ym, at, today, H):
    """→ (까닭, 빠진 줄 수, 기대 수, 한 단지에 몰린 몫)"""
    q = lambda c: tuple(M.norm(v.strip()) for v in (c[i] if i < len(c) else '' for i in HOME + DEAL)); left = Counter(q(c) for c in ours or []); gone = []
    for i, c in enumerate(rows):
        if left[q(c)] > 0: left[q(c)] -= 1
        else: gone.append(i)
    if not gone: return '빠진 줄 없음', 0, 0.0, 0.0
    n, T = len(ours or []), len(rows); exp = late(rows, ym, at, today, H) if at else 0.0; top = Counter(tuple(rows[i][j].strip() for j in HOME[:2]) for i in gone).most_common(1)[0][1] / len(gone); S = set(gone)
    page = [(lo, min(lo + 1000, T)) for lo in range(0, T, 1000) if n and all(i in S for i in range(lo, min(lo + 1000, T)))]
    if any(hi - lo == 1000 for lo, hi in page): why = '쪽이 덜 와서 잘림(1,000줄짜리 쪽이 통째로 없음)'
    elif page and n % 1000 == 0: why = '잘림 의심(마지막 쪽이 통째로 없음 — 늦은 신고가 맨 뒤에 붙은 것일 수도 있음)'
    elif n == 0: why = '우리는 0건'
    elif len(gone) <= 3 * exp + 5: why = '늦은 신고로 설명됨(잰 속도의 범위 안)'
    elif top >= .5: why = '속도보다 많음 · 절반 이상이 한 단지에 몰림(한꺼번에 신고)'
    else: why = '설명 안 됨'
    return why, len(gone), exp, top


def main():
    key = C.service_key(); sys.stdout = M.Veil(sys.stdout, key); sys.stderr = M.Veil(sys.stderr, key); C.OUTDIR = os.path.join(TMP, 'out')
    C.BUDGET = int(opt.get('budget', 3000)); C.MAX_MIN = float(opt.get('minutes', 100)); C.START = time.time(); C.calls = 0
    today = C.kst_now().date(); mani = A.load(os.path.join(ROOT, MF)); codes = A.load(os.path.join(ROOT, 'sgg_codes.json'))['codes']; H = json.load(open(LAG))[KIND]; Q = json.load(open(LED)) if os.path.exists(LED) else {'cells': {}}
    sus = {tuple(k.split('|')): sum(n for w, n in v[5].items() if '누락 의심' in w) for k, v in Q['cells'].items()}; sus = {k: n for k, n in sus.items() if n}
    cut = [(g, m) for g, v in mani.items() for m, r in v.items() if (r.get('n') or 0) and r['n'] % 1000 == 0]
    last = C.ym_add(today.strftime('%Y%m'), -1); probe = [(g, m) for m in (last, C.ym_add(last, -18), C.ym_add(last, -60)) for g in sorted(codes)]
    print(f'[C3] {KIND} 누락 의심 칸 {len(sus):,}(장부 {sum(sus.values()):,}줄) · 1,000의 배수에서 끝난 달 {len(cut)} · 코드 확인 칸 {len(probe)}', flush=True)
    for w, f in (('계약한 달', lambda k: k[1]), ('우리가 받은 날', lambda k: (mani.get(k[0], {}).get(k[1]) or {}).get('at'))):
        T = Counter()
        for k, n in sus.items(): T[f(k)] += n
        print(f'[C3] {KIND} 장부의 누락 의심 · {w}:', ', '.join(f'{x} {n:,}' for x, n in sorted(T.items(), key=str)), flush=True)
    lock, gate = threading.Lock(), threading.Lock(); SG, LC, ERR, NM = Counter(), Counter(), Counter(), defaultdict(set); real = C.check_row; jx = F.index('jibun') if 'jibun' in F else None
    def row(it, g, m):
        v = {c.tag: (c.text or '').strip() for c in it}
        with lock:
            s = v.get('sggCd', '칸 없음') or '빈칸'; SG['같음' if s == g else f'{g}→{s}'] += 1
            if 'landCd' in v:
                l = re.fullmatch(r'(산)?\s*0*(\d+)(?:-0*(\d+))?', v.get('jibun', '')); LC[f"landCd {v['landCd'] or '빈칸'} · 지번 글자 {'산' if v.get('jibun', '').startswith('산') else '일반' if l else '숫자 아님'}"] += 1
                if l and v.get('bonbun', '').isdigit() and v.get('bubun', '').isdigit(): LC['본번·부번과 지번 글자 ' + ('같음' if (int(l[2]), int(l[3] or 0)) == (int(v['bonbun']), int(v['bubun'])) else '다름')] += 1
                NM[g, v.get('umdNm')].add(v.get('umdCd'))
        return real(it, g, m)
    C.check_row = row; stop = threading.Event()
    def job(x):
        if stop.is_set(): return x, None, '안 물음'
        try: rows, miss = C.fetch_month(key, *x)
        except (C.QuotaExceeded, C.NotRegistered) as e: stop.set(); return x, None, '안 물음'
        except Exception as e: return x, None, '못 받음 · ' + kind(str(e))[:60] if isinstance(e, C.BadAnswer) else '못 받음 · ' + type(e).__name__
        if x not in sus and x not in cuts: return x, (len(rows), miss), ''
        with gate: ours = A.raw(ROOT, SUB, *x)
        rec = (mani.get(x[0]) or {}).get(x[1]) or {}; at = C.day_of(rec.get('at')); r = judge(ours, rows, x[1], at, today, H)
        C.write_month(*x, rows); back = (C.read_month(*x) or '').split('\n')[:-1]; full = judge([l.split('\t') for l in back], rows, x[1], at, today, H)[1] == 0 and len(back) == len(rows)
        return x, (len(rows), miss, len(ours or []), *r, full, rec.get('at')), ''
    cuts = set(cut); L = sorted(cuts) + [k for k, _ in sorted(sus.items(), key=lambda t: -t[1]) if k not in cuts]; L += [x for x in probe if x not in cuts and x not in sus]; W, N, E, lack, U, done, filled, lag0 = Counter(), Counter(), Counter(), Counter(), [], 0, 0, Counter()
    with ThreadPoolExecutor(4) as P:
        for x, v, err in P.map(job, L):
            if v is None: ERR[err] += 1; (x in cuts or x in sus) and ERR.update(['(그중 누락 의심·배수 칸)']); continue
            done += 1; lack.update(v[1].keys())
            if len(v) > 2:
                W[v[3]] += 1; N[v[3]] += v[4]; E[v[3]] += v[5]; filled += v[7]
                if x in cuts or v[3].startswith(('쪽이', '잘림', '설명 안', '우리는', '속도보다')): U.append((x in cuts, v[3], x, v))
    print(f'[C3] {KIND} 받은 칸 {done:,}/{len(L):,} · 호출 {C.calls:,} · 못 받음', dict(ERR) or '없음', '· 못 받은 칸 이름', dict(lack) or '없음', flush=True)
    print(f'[C3] {KIND} 줄의 시군구 코드:', f"같음 {SG.pop('같음', 0):,}", '· 다름', dict(SG.most_common(60)) or '없음', flush=True)
    if LC: print(f'[C3] {KIND} 공식 번호:', dict(LC), '· 한 동 이름에 법정동 코드가 둘 이상', sum(len(v) > 1 for v in NM.values()), '/', len(NM), flush=True)
    for w, n in N.most_common(): print(f'[C3] {KIND} 까닭 | {w} | 칸 {W[w]:,} | 빠진 줄 {n:,} | 속도로 기대한 줄 {E[w]:,.0f}', flush=True)
    print(f'[C3] {KIND} 다시 받아 적은 칸 {sum(W.values()):,} 가운데 빠진 줄이 모두 메워진 칸 {filled:,}', flush=True)
    for c, w, (g, m), v in sorted(U, key=lambda u: (not u[0], -u[3][4]))[:400]: print(f"[C3] {KIND} 칸 {g} {m}{' 배수' if c else ''} | 국토부 {v[0]:,} 우리 {v[2]:,} | 받은 날 {v[8]} | 빠진 줄 {v[4]:,} 기대 {v[5]:.1f} 한 단지 몫 {v[6]:.0%} | {w}", flush=True)
    return 0


if __name__ == '__main__':
    try: r = main()
    finally: shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(r)
