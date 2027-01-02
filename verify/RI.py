"""#647 리 칸: 모든 해·전국에서 (1) 연도 파일 12종의 옛 모양(main)과 새 모양을 줄마다, 운영 화면 코드로도 견주고 (2) 단독·토지·분양권 집계 파일이 글자까지 같은지 봄.
python RI.py <몫 번호> <몫 수> [시군구 …]. 기록에는 시·군·구 코드와 건수만(지번·이름 없음). 지역마다 out/<시군구>.json 을 남김 → 끊겨도 끝난 곳은 남고, 다시 돌리면 남은 곳부터."""
import sys,os,json,gzip,subprocess,collections,shutil,tempfile,datetime
W=os.environ['RI_W']; RAW=W+'/timing'; CM=os.environ['RAW_SHA']; HERE=os.path.dirname(os.path.abspath(__file__)); OUT=W+'/out'; os.makedirs(OUT,exist_ok=True)
SUB=('raw','rent','villa','rh_rent','sh_rent','offi_rent','offi_trade','nrg_trade','indu_trade','land_trade','sh_trade','silv_trade')
def git(*a,**k): return subprocess.run(['git','-C',RAW,'-c','gc.auto=0','-c','maintenance.auto=false',*a],capture_output=True,check=True,**k).stdout
def have(paths):
    """필요한 파일을 한꺼번에 받아 둠(하나씩 받으면 몇 시간이 걸림)"""
    o=sorted({l.split()[2] for l in git('ls-tree','-r',CM,'--',*paths).decode().splitlines()})
    for i in range(0,len(o),4000): git('-c','fetch.negotiationAlgorithm=noop','fetch','-q','origin','--no-tags','--no-write-fetch-head','--recurse-submodules=no','--filter=blob:none','--stdin',input=('\n'.join(o[i:i+4000])+'\n').encode())
def mod(d):
    for m in ('tx_export','common','bjd'): sys.modules.pop(m,None)
    sys.path.insert(0,f'{W}/{d}/scripts'); import tx_export as X; sys.path.pop(0)
    for m in ('tx_export','common','bjd'): sys.modules.pop(m,None)
    return X
O=N=None
def year(g, YR):
    global O,N
    if O is None: O=mod('old'); N=mod('new'); assert len(O.KINDS['hrent'][4])==7 and len(N.fields('hrent'))==9
    T=tempfile.mkdtemp(dir=W); C=collections.Counter()
    try:
        P=subprocess.Popen(['git','-C',RAW,'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE); raw={}
        def rd(sub,m):
            if (sub,m) in raw: return raw[sub,m]
            P.stdin.write(f'{CM}:data/{sub}/{g}/{m}.tsv.gz\n'.encode()); P.stdin.flush(); h=P.stdout.readline().split()
            if len(h)!=3: r=None
            else: b=P.stdout.read(int(h[2])); P.stdout.read(1); r=[l.split('\t') for l in gzip.decompress(b).decode().split('\n') if l.strip()]
            raw[sub,m]=r; return r
        for k in N.KINDS:
            fo,fn=O.KINDS[k],N.KINDS[k]; A,B=[],[]; F=N.fields(k); sub=fo[1]
            for i in range(1,13):
                m=f'{YR}{i:02d}'; rows=rd(sub,m)
                if rows is None: continue
                for c in rows:
                    a,b=fo[3](c,m),N.full(k,c,m)
                    if not isinstance(a,list) or not isinstance(b,list):
                        C[k,'버린 줄 판정이 다름']+=a!=b; continue
                    w=b[:-2] if k=='hrent' else b[:-1]; C[k,'앞 칸이 다른 줄']+=w!=a or len(b)!=len(F) or (k=='hrent' and b[-2]!='') or fn[3](c,m)!=a; A.append(a); B.append(b)
                    u=c[{'apt':1,'rent':1,'villa':1,'vrent':1,'offi':1,'orent':1,'house':1,'hrent':0,'land':0}.get(k,3)].split()
                    C[k,'줄']+=1
                    if u and u[0][-1] in '읍면':
                        C[k,'읍면 줄']+=1; C[k,'원자료에 리 있음']+=len(u)>1; C[k,'리 실림']+=bool(b[-1]); C[k,'리가 원자료와 다름']+=b[-1]!=' '.join(u[1:])
                    elif b[-1]: C[k,'동인데 리가 실림']+=1
            if not A: continue
            for s,X,R in (('old',O,A),('new',N,B)):
                R.sort(key=lambda r:(-r[0],r[1])); z=X.year_body(k,g,YR,R); C[k,'크기 '+s]+=len(z); os.makedirs(f'{T}/{s}',exist_ok=True); open(f'{T}/{s}/{k}.json.gz','wb').write(z)
        P.stdin.close(); P.wait()
        j=json.loads(subprocess.run(['node',HERE+'/RI.js',T,g,YR],capture_output=True,text=True).stdout or '{"err":"출력 없음"}')
        if 'err' in j: C['오류','화면']+=1; return g,C,'화면 쪽 오류'
        for k,(a,b,d,e,s) in j.items(): C[k,'화면이 읽은 줄']+=a; C[k,'화면 값이 달라진 줄']+=d+(a!=b); C[k,'화면 요약이 다름']+=not s
        return g,C,[(k,v[2]) for k,v in j.items() if v[2]][:2]
    except Exception:
        e=sys.exc_info(); C['오류','계산']+=1; return g,C,f'{e[0].__name__} {e[2].tb_lineno}줄'      # 오류 글에 거래 값이 섞이지 않게 종류와 줄 번호만
    finally: shutil.rmtree(T,ignore_errors=True)

def region(g):
    f=f'{OUT}/{g}.json'
    if os.path.exists(f): return g,json.load(open(f))
    S=collections.Counter(); ex=[]
    for y in range(2006,2027):
        _,c,e=year(g,str(y)); S.update({f'{k}|{w}':v for (k,w),v in c.items()}); S[f'해 {y}|줄']+=sum(v for (k,w),v in c.items() if w=='줄'); S[f'해 {y}|다름']+=sum(v for (k,w),v in c.items() if w in BAD)
        if e: ex.append([y,str(e)[-300:]])
    r={'수':dict(S),'까닭':ex[:5]}; json.dump(r,open(f+'.t','w'),ensure_ascii=False); os.replace(f+'.t',f); return g,r
BAD=('앞 칸이 다른 줄','버린 줄 판정이 다름','리가 원자료와 다름','동인데 리가 실림','화면 값이 달라진 줄','화면 요약이 다름','화면','계산')
AGG='''
import sys,os,datetime
sys.path.insert(0,sys.argv[1]+'/scripts'); out=sys.argv[2]; os.makedirs(out,exist_ok=True); t=datetime.date(2027,1,2)
import volume_feed as V, land_feed as F
F.build(out,t); V.build(out,t)
'''
def agg(pick,codes,first):
    """단독·토지(이 몫의 시군구)와 분양권(첫 몫에서 전국): 새로 더한 칸을 빼면 main 과 같은가, 모름이 된 달이 있는가"""
    T=W+'/agg'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T+'/x'); D=T+'/x/data'; ps=['data/sgg_codes.json',*[f'data/manifest_{k}.json' for k in ('sh_trade','sh_rent','land_trade','silv_trade')],*[f'data/{s}/{g}' for s in ('sh_trade','sh_rent','land_trade') for g in pick],*(['data/silv_trade'] if first else [])]
    have(ps); a=subprocess.Popen(['git','-C',RAW,'archive',CM,*ps],stdout=subprocess.PIPE); subprocess.run(['tar','x','-C',T+'/x'],stdin=a.stdout,check=True)
    for m in ('sh_trade','sh_rent','land_trade','silv_trade'):
        p=f'{D}/manifest_{m}.json'; j=json.load(open(p)); json.dump(j if m=='silv_trade' and first else {} if m=='silv_trade' else {g:j[g] for g in pick if g in j},open(p,'w'))
    for v in ('old','new'): subprocess.run([sys.executable,'-c',AGG,f'{W}/{v}',f'{T}/{v}'],env={**os.environ,'JDJ_DATA':D},check=True,stdout=subprocess.DEVNULL)
    S=collections.Counter()
    for d in ('land','house','presale'):
        A,B=({f:open(f'{T}/{v}/{d}/{f}','rb').read() for f in os.listdir(f'{T}/{v}/{d}')} if os.path.isdir(f'{T}/{v}/{d}') else {} for v in ('old','new'))
        S[f'집계 {d}|파일']+=len(A); S[f'집계 {d}|파일 목록이 다름']+=set(A)!=set(B); S[f'집계 {d}|다름']+=sum(A[f]!=B.get(f) for f in A)      # 글자까지
    shutil.rmtree(T,ignore_errors=True); return S
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    i,n=int(sys.argv[1]),int(sys.argv[2]); codes=json.loads(git('show',f'{CM}:data/sgg_codes.json'))['codes']; L=sys.argv[3:] or sorted(codes)[i::n]; S=collections.Counter(); ex=[]
    f=f'{OUT}/agg_{i}.json'
    if os.path.exists(f): S.update(json.load(open(f)))
    else: a=agg(L,codes,i==0); json.dump(a,open(f,'w'),ensure_ascii=False); S.update(a)
    print('[리 대조] 집계 끝',{k:v for k,v in S.items()},flush=True)
    todo=[g for g in L if not os.path.exists(f'{OUT}/{g}.json')]
    if todo: have([f'data/{s}/{g}' for s in SUB for g in todo])
    with ProcessPoolExecutor(int(os.environ.get('RI_P','3'))) as P:
        for g,r in P.map(region,L):
            S.update(r['수']); ex+=[[g,*x] for x in r['까닭']]; print('[리 대조]',g,'줄',sum(v for k,v in r['수'].items() if k.endswith('|줄') and not k.startswith('해')),'다름',sum(v for k,v in r['수'].items() if k.split('|')[1] in BAD),flush=True)
    for k in sorted(S): print('[리 대조 합계]',k,f'{S[k]:,}')
    for x in ex[:20]: print('[리 대조] 까닭',*x)
    bad=sum(v for k,v in S.items() if k.split('|')[1] in BAD or k.startswith('집계') and k.split('|')[1] in ('다름','파일 목록이 다름','단지 합계 다름','모름이 된 달이 있음'))
    lines=sum(v for k,v in S.items() if k.startswith('해') and k.endswith('|줄')); print(f'[리 대조] 몫 {i+1}/{n} · 시군구 {len(L)}곳 · {lines:,}줄 · 어긋남 {bad}'); sys.exit(1 if bad or not lines else 0)
