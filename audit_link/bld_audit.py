# 건물 원본 한 시·도: 칸마다 빈칸·꼴, 번호 칸(A19·A21)과 표제부 관리번호, 이어진 짝의 값 차이, 같은 번호·필지·모양인 줄. 실행: bld_audit.py 시도.zip title.zip out.json
import hashlib,tempfile,os,shutil,shapefile
from common import *
DUP=[i for i in range(29) if i not in(0,22,28)]
def area(pts,parts):
    c=list(parts or [0])+[len(pts)];A=0
    for i,j in zip(c,c[1:]):
        q=pts[i:j]
        if len(q)>2:A+=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))/2          # 구멍은 방향이 반대라 빠짐
    return abs(A)
def read(path):
    d=tempfile.mkdtemp()
    try:
        with zipfile.ZipFile(path) as z:z.extractall(d)
        for root,_,fs in os.walk(d):
            for f in fs:
                if f.lower().endswith('.shp'):
                    with shapefile.Reader(os.path.join(root,f),encoding='cp949',encodingErrors='replace') as r:
                        nm=[x[0] for x in r.fields if x[0]!='DeletionFlag'];ix=[nm.index(f'A{i}') for i in range(29)]
                        for x in r.iterShapeRecords():
                            v=x.record;yield [('' if v[i] is None else str(v[i]).strip()) for i in ix],x.shape
    finally:shutil.rmtree(d,ignore_errors=True)
def main(src,title,out):
    sd=re.search(r'AL_D010_(\d\d)',src)[1];n=0;blank=Counter();zero=Counter();sh=defaultdict(Counter);val=defaultdict(Counter);R=[];G=defaultdict(list)
    for r,s in read(src):
        n+=1
        for i,x in enumerate(r):
            if x=='':blank[BC[i]]+=1
            elif i in(12,14,15,16,17,18,26,27):zero[BC[i]]+=(num(x) or 0)==0
            elif i in(6,7,8,9,10,11,20,23):
                if len(val[BC[i]])<300 or x in val[BC[i]]:val[BC[i]][x]+=1
            elif i not in(4,24,25):
                q=shape(x);
                if len(sh[BC[i]])<40 or q in sh[BC[i]]:sh[BC[i]][q]+=1
        p=s.points;geo=hashlib.md5(repr([(round(a[0],1),round(a[1],1)) for a in p]+list(s.parts if len(s.parts or [])>1 else [])).encode()).digest()[:8] if p else b''
        A=area(p,s.parts) if p else 0;R.append((r,geo,A));G[(r[2],geo)].append(n-1)
    ids={x for r,_,_ in R for x in(r[19],r[21]) if x};ps={r[2] for r,_,_ in R if r[2]}
    T={};TP=defaultdict(list);tn=0;other=Counter()
    for t in title_rows(title):
        if len(t)!=77:continue
        k=t[0].strip();q=pnu(t);a=k in ids;b=q in ps
        if a or b:
            v=(k,q,t[2].strip(),t[24].strip(),t[22].strip(),num(t[26]) or 0,num(t[28]) or 0,num(t[43]) or 0,num(t[44]) or 0,t[60].strip(),t[34].strip(),t[35].strip(),t[7].strip(),num(t[25]) or 0,num(t[42]) or 0,num(t[29]) or 0);T[k]=v
            if b:TP[q].append(k)
    # ---- 번호 칸 ----
    L=Counter();why=Counter();use=Counter();pn=Counter();cnt19=Counter(r[19] for r,_,_ in R if r[19]);both=Counter()
    for r,g,A in R:
        a,b=r[19],r[21];ha,hb=a in T,b in T
        L['A19 '+('빈칸' if not a else '이어짐' if ha else '안 이어짐')]+=1;L['A21 '+('빈칸' if not b else '이어짐' if hb else '안 이어짐')]+=1
        both[('A19 이어짐' if ha else 'A19 없음' if not a else 'A19 안 이어짐')+' · '+('A21 이어짐' if hb else 'A21 없음' if not b else 'A21 안 이어짐')+(' · 서로 같음' if a and a==b else '')]+=1
        u='용도 있음' if r[9] else '용도 빈칸';lp='필지에 대장 있음' if TP.get(r[2]) else '필지에 대장 없음';use[u+' · '+('이어짐' if ha or hb else '안 이어짐')+' · '+lp]+=1
        if a and not ha:why['A19 꼴 '+shape(a)+' · '+lp]+=1
        if b and not hb:why['A21 꼴 '+shape(b)+' · '+lp]+=1
        k=a if ha else b if hb else ''
        if k:pn['필지번호 같음' if T[k][1]==r[2] else '대장 필지번호 못 만듦' if not T[k][1] else '법정동은 같고 번지가 다름' if T[k][1][:10]==r[2][:10] else '시·군·구는 같고 동이 다름' if T[k][1][:5]==r[2][:5] else '시·군·구가 다름']+=1
    # ---- 이어진 짝의 값 차이 ----
    cmpc=defaultdict(Counter);joint=Counter();ratio=Counter()
    for r,g,A in R:
        k=r[19] if r[19] in T else r[21] if r[21] in T else ''
        if not k:continue
        t=T[k];c='번호 하나에 건물 하나' if cnt19[r[19]]==1 else '번호 하나에 건물 여럿';c+=' · '+(t[3] or '빈칸')
        f=dict(연면적=rel(num(r[14]),t[6]),건축면적=rel(num(r[12]),t[5]),대지면적=rel(num(r[15]),t[13]),높이=rel(num(r[16]),t[14]))
        for a,b,nm in((num(r[26]),t[7],'지상층'),(num(r[27]),t[8],'지하층')):f[nm]='둘 다 없음' if not a and not b else '건물만 없음' if not a else '대장만 없음' if not b else '같음' if a==b else '1층 차이' if abs(a-b)==1 else '2층 넘게 차이'
        y,z=re.sub(r'\D','',r[13]),re.sub(r'\D','',t[9]);f['승인일']='둘 다 없음' if not y and not z else '건물만 없음' if not y else '대장만 없음' if not z else '같음' if y[:8]==z[:8] else '해가 같음' if y[:4]==z[:4] else '1년 차이' if y[:4].isdigit() and z[:4].isdigit() and abs(int(y[:4])-int(z[:4]))==1 else '2년 넘게 차이'
        f['용도']='둘 다 없음' if not r[8] and not t[10] else '건물만 없음' if not r[8] else '대장만 없음' if not t[10] else '같음' if r[8]==t[10] else '앞 두 자리 같음' if r[8][:2]==t[10][:2] else '다름'
        f['동이름']='둘 다 없음' if not r[25] and not t[4] else '건물만 없음' if not r[25] else '대장만 없음' if not t[4] else '같음' if re.sub(r'\s','',r[25])==re.sub(r'\s','',t[4]) else '다름'
        q=A/t[5] if t[5] else None;f['모양넓이/대장건축면적']='대장 건축면적 없음' if q is None else f'{[x for x in(0,.1,.25,.5,.7,.8,.9,.95,1,1.05,1.1,1.25,1.5,2,4,10) if x<=q][-1]}~'
        for m,v in f.items():cmpc[c+' · '+m][v]+=1
    # ---- 번호·필지·모양이 같은 줄 ----
    alt=Counter();fill=Counter();ev=Counter();dc=Counter();a23=Counter();pair=Counter();lostv=Counter()
    def group(key,lab):
        S=defaultdict(list)
        for i,(r,g,A) in enumerate(R):S[key(r,g)].append(i)
        for I in S.values():
            if len(I)<2:continue
            f=R[I[0]][0];seen=[tuple(f[i] for i in DUP)];alt[lab+' 묶음']+=1
            for j in I[1:]:
                r=R[j][0];c=tuple(r[i] for i in DUP)
                if c in seen:alt[lab+' 똑같은 줄']+=1;continue
                seen.append(c);alt[lab+' 값이 다른 줄']+=1
                if lab!='번호·필지·모양':continue
                D=[i for i in DUP if r[i]!=f[i]];dc[' '.join(BC[i].split(' ')[1] for i in D)]+=1
                a,b=f[19],r[19];ha,hb=a in T,b in T
                e='건축물ID 같음' if a==b and a else '건축물ID 둘 다 빈칸' if not a and not b else '한쪽만 건축물ID' if not a or not b else '건축물ID 다름'
                if a!=b and ha and hb:
                    x,y=T[a],T[b];e+=' · 둘 다 대장에 있음'+(' · 같은 필지' if x[1]==y[1] else ' · 다른 필지')+(' · 둘 다 주건축물' if x[3][:1]==y[3][:1]=='주' else ' · 주/부속')+(' · 연면적 같음' if abs(x[6]-y[6])<=.01 else ' · 연면적 다름')+(' · 동 이름 다름' if x[4]!=y[4] else '')
                elif a!=b:e+=f" · 대장에 {'먼저 줄만' if ha else '빠진 줄만' if hb else '둘 다 없음'}"
                ev[e]+=1;a23[(f[23][:2]+'…'+f[23][-5:])+' → '+(r[23][:2]+'…'+r[23][-5:]) if f[23]!=r[23] else '원천코드 같음']+=1
                for i in D:
                    x,y=f[i],r[i];z=i in(12,14,15,16,17,18,26,27);x0=not x or z and not num(x);y0=not y or z and not num(y)
                    fill[BC[i]+(' | 둘 다 빈칸이나 0' if x0 and y0 else ' | 먼저 줄만 빔(빠진 값이 쓸모)' if x0 else ' | 빠진 줄이 빔' if y0 else ' | 둘 다 있고 다름')]+=1
                if ha or hb:          # 대장과 견주면 어느 줄이 맞나
                    t=T[a if ha else b]
                    for i,k,nm in((14,6,'연면적'),(12,5,'건축면적'),(15,13,'대지면적'),(16,14,'높이'),(26,7,'지상층')):
                        if i in D:
                            x,y=num(f[i]) or 0,num(r[i]) or 0;w=t[k];p1,p2=abs(x-w)<=max(.02,w*.001),abs(y-w)<=max(.02,w*.001);lostv[nm+(' | 대장에 값 없음' if not w else ' | 둘 다 맞음' if p1 and p2 else ' | 먼저 줄이 대장과 맞음' if p1 else ' | 빠진 줄이 대장과 맞음' if p2 else ' | 둘 다 다름')]+=1
    group(lambda r,g:(r[1],r[2],r[3],g),'번호·필지·모양');group(lambda r,g:(r[2],r[3],g) if g else (id(r),),'필지·모양(번호 무관)');group(lambda r,g:g or id(r),'모양만')
    gid=Counter(r[1] for r,_,_ in R);alt['건물통합번호가 둘 이상 줄에 쓰임']=sum(1 for v in gid.values() if v>1)
    dump(dict(시도=sd,줄=n,표제부_찾은줄=len(T),빈칸=blank,영=zero,꼴={k:Counter(dict(v.most_common(15))) for k,v in sh.items()},값={k:Counter(dict(v.most_common(80))) for k,v in val.items()},번호=L,번호함께=both,안이어진까닭=Counter(dict(why.most_common(40))),용도와연결=use,이어진짝_필지=pn,이어진짝_값=cmpc,같은줄=alt,다른칸=Counter(dict(dc.most_common(40))),빠진값=fill,같은건물인가=ev,원천코드=Counter(dict(a23.most_common(20))),대장과견줌=lostv,한번호에건물수=Counter('1' if v==1 else '2~5' if v<=5 else '6~' for v in cnt19.values())),out)
    print(sd,'줄',n,dict(L),'같은 줄',dict(alt))
if __name__=='__main__':main(*sys.argv[1:4])
