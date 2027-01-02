# 건축물대장 번호(A19)가 없는 건물이 무엇인지: 지역·모양 넓이·용도 칸·같은 필지의 대장과 다른 건물로 나눠 세고, 거래가 있는 지번에서 그 비율을 셈. 건수만 냄
# 실행: noid_audit.py 시도.zip title.zip 거래폴더 out.json
import glob,gzip,hashlib
from common import *
from bld_audit import read,area
from pair_audit import cls
SZ=[(10,'10㎡ 미만'),(20,'10~20'),(33,'20~33'),(66,'33~66'),(100,'66~100'),(330,'100~330'),(1000,'330~1000'),(1e18,'1000㎡ 이상')]
sz=lambda a:next(n for w,n in SZ if a<w)
def main(src,title,tx,out):
    sd=re.search(r'AL_D010_(\d\d)',src)[1];B=[];seen={};NM=defaultdict(set);A1=defaultdict(Counter);UC=Counter();FILL=defaultdict(Counter);RW=[]
    for r,s in read(src):
        p=s.points;geo=hashlib.md5(repr([(round(a[0],1),round(a[1],1)) for a in p]).encode()).digest()[:8] if p else b''
        k=(r[1],r[2],geo) if p else (len(B),'x')
        if k in seen:continue
        seen[k]=1;k,z=cls(r[4],r[2][:5]);h='번호 있음' if r[19] else '번호 없음'
        #  0필지 1번호 2넓이 3용도 4지역 5네지역
        B.append((r[2],r[19],area(p,s.parts) if p else 0,r[9],k,z));A1[h][shape(r[1])]+=1;A1[h]['모두']+=1
        for i in(9,11,12,13,14,15,16,20,23,24,25,26):FILL[h][BC[i]+' '+('빈칸' if r[i] in('','0','0.0','0.00') else '참 '+(r[i] if i==20 else ''))]+=1
        w=r[4].split()
        for n in(1,2):
            if len(w)>n:NM[(r[2][:5],''.join(w[-n:]))].add(r[2][:10]);NM[(r[2][:2],''.join(w[-n:]))].add(r[2][:10])
    del seen;ps={b[0] for b in B};BP=defaultdict(list);TP=defaultdict(list)
    for i,b in enumerate(B):BP[b[0]].append(i)
    ou=Counter()
    for t in title_rows(title):
        if len(t)==77:
            q=pnu(t)
            if q[:2]==sd or q in ps:TP[q].append((t[0].strip(),t[24].strip()[:1]!='부',num(t[26]) or 0,t[35].strip(),re.sub(r'\D','',t[60])[:4],num(t[16]) or 0))
    # 번호로 이어짐(같은 필지: 관청 번호 5자리 + 건축물ID, 또는 번호 전체)
    own=[None]*len(B)
    for i,b in enumerate(B):
        if b[1]:
            H=[t for t in TP.get(b[0],()) if t[0]==b[1] or len(b[1])>=4 and len(t[0])-len(b[1])==5 and t[0].endswith(b[1])]
            if len(H)==1:own[i]=H[0]
    Z=defaultdict(Counter);X=defaultdict(Counter);LU=defaultdict(Counter);PC=defaultdict(Counter)
    def group(i):
        b=B[i];I=BP[b[0]];T=TP.get(b[0],());num_=[k for k in I if B[k][1]];u={own[k][0] for k in I if own[k]};L=[t for t in T if t[0] not in u]
        big=b[2]>=max(B[k][2] for k in I)
        if not T:
            g='가. 그 필지에 대장이 하나도 없음 · '+('건물도 이것 하나' if len(I)==1 else '번호 있는 다른 건물은 있음' if num_ else '여러 채 모두 번호 없음')
        elif not L:g='나. 그 필지 대장은 모두 다른 건물 것으로 확인됨 · '+('이 건물이 가장 큼' if big else '이 건물이 더 작음')
        elif all(not t[1] for t in L):g='다. 그 필지에 주인 없는 부속건축물 대장만 남음'
        else:g='라. 그 필지에 주인 없는 주건축물 대장이 남음'
        return g,L
    for i,b in enumerate(B):
        for z in(b[4],b[5],'전체'):
            if z:PC[z]['번호 있음' if b[1] else '번호 없음']+=1
        if b[1]:continue
        g,L=group(i)
        for z in(b[4],b[5],'전체'):
            if z:Z[z][g]+=1
        X[g][sz(b[2])]+=1;X['모두'][sz(b[2])]+=1;UC[b[3] or '빈칸']+=1
        X[g+' · 용도 칸']['빈칸' if not b[3] else '있음']+=1
        if L:
            for t in L[:20]:LU[g[:2]+(' 주' if t[1] else ' 부속')][t[3] or '빈칸']+=1
    for b in B:
        if b[1]:X['(견줌) 번호 있는 건물'][sz(b[2])]+=1
    # ---- 거래가 있는 지번 ----
    D=defaultdict(Counter);DP=defaultdict(Counter);miss=Counter();seenp=set();txp=defaultdict(Counter);files=Counter()
    for p in sorted(glob.glob(tx+'/*.gz')):
        f,g,y=p.split('/')[-1][:-3].split('_');b=open(p,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;files[f]+=1
        ty={'apt':'아파트','rent':'아파트','offi':'오피스텔','orent':'오피스텔','villa':'빌라','vrent':'빌라','comm':'구분상가'}[f]
        for t in json.loads(b)['r']:
            dong,ji=re.sub(r'\s','',str(t[1])),str(t[2]).strip();m=re.fullmatch(r'(산)?(\d{1,4})(?:-(\d{1,4}))?',ji)
            if not m:miss[ty+' · '+('정부가 지번을 가림' if '*' in ji else '지번이 번지 꼴이 아님(블록 등)' if ji else '지번 빈칸')]+=1;continue
            c=NM.get((g,dong)) or NM.get((sd,dong)) or ()
            if len(c)!=1:miss[ty+' · '+('동 이름을 법정동 하나로 못 정함' if c else '건물 자료에 그 동 이름이 없음')]+=1;continue
            txp[ty][next(iter(c))+('2' if m[1] else '1')+m[2].zfill(4)+(m[3] or '0').zfill(4)]+=1
    for ty,C in txp.items():
        for p,n in C.items():
            I=BP.get(p,());z=B[I[0]][4] if I else ''
            if not I:s='그 지번에 건물 도형이 없음 · '+('대장은 있음' if TP.get(p) else '대장도 없음')
            else:
                a=sum(bool(own[i]) for i in I);h=sum(bool(B[i][1]) for i in I);mx=max(I,key=lambda i:B[i][2])
                s='모두 대장과 이어짐' if a==len(I) else ('대장과 이어진 건물이 있음 · 가장 큰 건물도 이어짐' if own[mx] else '대장과 이어진 건물이 있음 · 가장 큰 건물은 안 이어짐') if a else '번호는 있으나 대장과 안 이어짐' if h else '모든 건물에 번호가 없음 · '+('대장은 있음' if TP.get(p) else '대장도 없음')
            D[ty+'|지번'][s]+=1;D[ty+'|거래'][s]+=n
            if z:D[ty+'|'+z+'|거래'][s]+=n
            for i in I:DP[ty]['번호 있음' if B[i][1] else '번호 없음']+=1;
            for i in I:
                if not B[i][1]:DP[ty+' · 번호 없는 건물 크기'][sz(B[i][2])]+=1;DP[ty+' · 번호 없는 건물 갈래'][group(i)[0]]+=1
        seenp|=set(C)
    for i,b in enumerate(B):PC['거래 있는 지번' if b[0] in seenp else '거래 없는 지번(공개된 지번 기준)']['번호 있음' if b[1] else '번호 없음']+=1
    dump(dict(시도=sd,건물=len(B),수=PC,갈래=Z,크기=X,용도=UC.most_common(40),칸=FILL,통합번호꼴={k:dict(v.most_common(6)) for k,v in A1.items()},남은대장용도={k:dict(v.most_common(15)) for k,v in LU.items()},거래지번=D,거래지번건물=DP,못이은거래=miss,거래파일=files),out);print(sd,len(B),{k:dict(v) for k,v in PC.items()})
if __name__=='__main__':main(*sys.argv[1:5])
