# 번호 규칙(관청 번호 5자리 + 건축물ID)으로 이은 짝: 갈래·값 분포·허용 폭·잘못 통과하는 비율, 번호를 가렸을 때 필지·수·모양으로 잇는 방법의 틀리는 비율. 건수만 냄
# 실행: acc_audit.py 시도.zip title.zip out.json
import random
from bisect import bisect
from common import *
from bld_audit import read,area,DUP
import hashlib
ISL=('옹진군','울릉군','신안군','완도군','진도군');AREA4={'11680':'강남구','47760':'영양군','28720':'옹진군','50110':'제주시'}
def cls(nm,sg):
    if sg in AREA4:z=AREA4[sg]
    else:z=''
    k='제주' if sg[:2]=='50' else '섬' if any(x in nm for x in ISL) else '읍면' if re.search(r'[읍면]( |$)',nm) else '대도시 동' if sg[:2] in('11','26','27','28','30','31') or sg[:3]=='121' else '그 밖 시의 동'
    return k,z
def q(a,signed=False):
    if not a:return {}
    a=sorted(a);n=len(a);f=lambda p:round(a[min(n-1,int(n*p))],5)
    return dict(n=n,**{f'{p*100:g}%':f(p) for p in((.001,.005,.01,.05,.1,.5,.9,.95,.99,.995,.999) if signed else (.5,.9,.95,.99,.995,.999))})
NUMF={'연면적':(3,1),'건축면적':(4,2),'대지면적':(5,3),'높이':(6,4)}
def main(src,title,out):
    sd=re.search(r'AL_D010_(\d\d)',src)[1];B=[];seen={};alt=defaultdict(list);nr=0
    for r,s in read(src):
        nr+=1;p=s.points;geo=hashlib.md5(repr([(round(a[0],1),round(a[1],1)) for a in p]).encode()).digest()[:8] if p else b''
        key=(r[1],r[2],geo) if p else (nr,);c=tuple(r[i] for i in DUP)
        if key in seen:
            if all(c!=x[0] for x in alt[key] or [(seen[key][1],)]):alt[key].append((c,r[28]))
            continue
        y=re.sub(r'\D','',r[13]);seen[key]=(len(B),c,r[28]) if r[19] else (len(B),c,r[28])
        #   0필지 1건축물ID 2모양넓이 3연면적 4건축면적 5대지 6높이 7지상 8지하 9승인 10용도 11동이름 12지역 13네 지역
        k,z=cls(r[4],r[2][:5]);B.append((r[2],r[19],area(p,s.parts) if p else 0,num(r[14]) or 0,num(r[12]) or 0,num(r[15]) or 0,num(r[16]) or 0,num(r[26]) or 0,num(r[27]) or 0,y,r[8],re.sub(r'\s','',r[25]),k,z))
    ps={b[0] for b in B};TP=defaultdict(list)
    def rec(t):return (t[0].strip(),num(t[28]) or 0,num(t[26]) or 0,num(t[25]) or 0,num(t[42]) or 0,num(t[43]) or 0,num(t[44]) or 0,re.sub(r'\D','',t[60]),t[34].strip(),re.sub(r'\s','',t[22]),t[24].strip()[:1]!='부',pnu(t),t[2].strip()[:2])
    #   대장: 0번호 1연면적 2건축면적 3대지 4높이 5지상 6지하 7승인 8용도 9동이름 10주건축물 11필지 12일반·집합
    for t in title_rows(title):
        if len(t)==77 and pnu(t) in ps:x=rec(t);TP[x[11]].append(x)
    PX=defaultdict(Counter)
    for b in B:
        if len(b[1])>=4:
            H=[t for t in TP.get(b[0],()) if t[0].endswith(b[1]) and len(t[0])-len(b[1])==5]
            if len(H)==1:PX[b[0][:5]][H[0][0][:5]]+=1
    PX={g:[x for x,n in c.most_common() if n>=max(5,sum(c.values())*.002)] for g,c in PX.items()};allp=sorted({x for v in PX.values() for x in v})
    want={x+b[1] for b in B if b[1] for x in PX.get(b[0][:5],allp)}|{b[1] for b in B if len(b[1])>20};T={}
    for t in title_rows(title):
        if len(t)==77 and t[0].strip() in want:x=rec(t);T[x[0]]=x
    link=[None]*len(B);L=defaultdict(Counter);S=defaultdict(Counter);many=Counter()
    for i,b in enumerate(B):
        if not b[1]:w='번호 없음'
        else:
            K=[T[k] for k in [x+b[1] for x in PX.get(b[0][:5],allp)]+[b[1]] if k in T];same=[t for t in K if t[11]==b[0]]
            t=same[0] if len(same)==1 else K[0] if not same and len(K)==1 else None;link[i]=t
            w='번호는 있는데 표제부에 없음' if not K else '여러 대장에 걸림' if not t else '이어짐: 필지 같음' if t[11]==b[0] else '이어짐: 대장 필지를 못 만듦' if not t[11] else '이어짐: 같은 법정동 다른 번지' if t[11][:10]==b[0][:10] else '이어짐: 다른 법정동'
            if t:many[t[0]]+=1
        for z in(b[12],b[13],'전체'):
            if z:L[z][w]+=1
        S[b[0][:5]]['줄']+=1;S[b[0][:5]][w]+=1
    # ---- 값 분포(번호 하나에 건물 하나 / 여럿, 주·부속, 필지 갈래) ----
    V=defaultdict(Counter);QS=defaultdict(list);SG=defaultdict(list);J=defaultdict(Counter)
    def same(b,t):
        o={}
        for n,(x,y) in NUMF.items():o[n]=rel(b[x],t[y])
        o['지상층']='둘 다 없음' if not b[7] and not t[5] else '한쪽 없음' if not b[7] or not t[5] else '같음' if b[7]==t[5] else '다름'
        o['승인일']='둘 다 없음' if not b[9] and not t[7] else '한쪽 없음' if not b[9] or not t[7] else '같음' if b[9][:8]==t[7][:8] else '해가 같음' if b[9][:4]==t[7][:4] else '다름'
        o['용도']='둘 다 없음' if not b[10] and not t[8] else '한쪽 없음' if not b[10] or not t[8] else '같음' if b[10]==t[8] else '다름'
        o['동이름']='둘 다 없음' if not b[11] and not t[9] else '한쪽 없음' if not b[11] or not t[9] else '같음' if b[11]==t[9] else '다름'
        return o
    EQ=('같음','0.1% 안');truth=[False]*len(B)
    for i,b in enumerate(B):
        t=link[i]
        if not t:continue
        pc='필지 같음' if t[11]==b[0] else '필지 다름';one='하나에 하나' if many[t[0]]==1 else '하나에 여럿';g=f"{pc}·{one}·{'주' if t[10] else '부속'}";o=same(b,t)
        for n,v in o.items():V[g+'|'+n][v]+=1
        ok=sum(o[n] in EQ for n in('연면적','건축면적','승인일'));no=sum(o[n] in('20% 안','50% 안','50% 넘음','다름') for n in('연면적','건축면적','승인일'));J[g][f'맞음 {ok}·어긋남 {no}']+=1;J[g+'|'+b[12]][f'맞음 {ok}·어긋남 {no}']+=1
        truth[i]=one=='하나에 하나' and ok>=1 and no==0
        if one=='하나에 하나' and t[2] and b[2]:SG[f"{pc}|모양넓이/대장건축면적|{b[12]}"].append(b[2]/t[2])
        if pc=='필지 같음' and one=='하나에 하나':
            for n,(x,y) in NUMF.items():
                if b[x] and t[y]:QS[n+'|'+b[12]].append(abs(b[x]-t[y])/max(b[x],t[y]))
    # ---- 같은 필지의 틀린 대장이 얼마나 통과하나 ----
    F=defaultdict(Counter);near=lambda a,b,w:bool(a and b and abs(a-b)<=w*max(a,b))
    def tests(b,t):
        A=near(b[3],t[1],.001);C=near(b[4],t[2],.001);D=bool(b[9]) and b[9][:8]==t[7][:8];U=bool(b[10]) and b[10]==t[8];H=bool(b[7]) and b[7]==t[5];g=[near(b[2],t[2],w) for w in(.02,.05,.1,.2,.3)]
        return {'연면적 0.1%':A,'건축면적 0.1%':C,'승인일 같음':D,'용도 같음':U,'지상층 같음':H,'연면적+건축면적':A and C,'연면적+승인일':A and D,'연면적·건축면적·승인일 중 둘':A+C+D>=2,'모양 2%':g[0],'모양 5%':g[1],'모양 10%':g[2],'모양 20%':g[3],'모양 30%':g[4],'모양 5%+층':g[1] and H,'모양 10%+층+용도':g[2] and H and U}
    for i,b in enumerate(B):
        if not truth[i] or link[i][11]!=b[0]:continue
        for n,v in tests(b,link[i]).items():F[b[12]+'|맞는 대장'][n]+=v
        F[b[12]+'|맞는 대장']['모두']+=1
        for t in TP[b[0]][:60]:
            if t[0]!=link[i][0]:
                for n,v in tests(b,t).items():F[b[12]+'|같은 필지의 틀린 대장'][n]+=v
                F[b[12]+'|같은 필지의 틀린 대장']['모두']+=1
    # ---- 번호를 가리고 필지·수·모양으로 이었을 때 ----
    BP=defaultdict(list)
    for i,b in enumerate(B):BP[b[0]].append(i)
    M=defaultdict(Counter);R_=defaultdict(Counter);BIN=[0,.1,.25,.5,.7,.8,.9,.95,1,1.05,1.1,1.25,1.5,2,4,10];bn=lambda x:f'{BIN[bisect(BIN,x)-1]}~';rnd=random.Random(5);keys=[p for p in TP if TP[p]]
    def pick(p,i,I,how,W=.1):
        TT=TP.get(p,());mj=[t for t in TT if t[10]];b=B[i]
        if how=='필지에 건물 하나·대장 하나':return TT[0] if len(I)==1 and len(TT)==1 else None
        if how=='필지에 건물 하나·주건축물 하나(부속 대장은 더 있음)':return mj[0] if len(I)==1 and len(mj)==1 and len(TT)>1 else None
        if how.startswith('수가 같고 넓이 차례로'):
            if not 2<=len(I)<=30 or len(I)!=len(TT):return None
            a=sorted(I,key=lambda k:-B[k][2]);c=sorted(TT,key=lambda t:-t[2]);t=c[a.index(i)];return t if how.endswith('만') or near(b[2],t[2],.1) else None
        if how.startswith('모양 넓이'):
            w=float(how.split(' ')[2].rstrip('%'))/100
            if len(I)*len(TT)>4000 or len(TT)<2 and len(I)<2:return None
            H=[t for t in TT if near(b[2],t[2],w)]
            return H[0] if len(H)==1 and sum(near(B[k][2],H[0][2],w) for k in I)==1 else None
        if how.startswith('나머지 하나씩') and len(I)<=300:      # 다른 건물은 번호로 잇고, 이 건물과 대장 하나만 남음
            u={link[k][0] for k in I if k!=i and link[k]};lf=[t for t in TT if t[0] not in u];lb=[k for k in I if k!=i and not link[k]]
            t=lf[0] if len(lf)==1 and not lb and len(I)>1 else None;return t if t and (how.endswith('만') or near(b[2],t[2],.1)) else None
    HOW=['필지에 건물 하나·대장 하나','필지에 건물 하나·주건축물 하나(부속 대장은 더 있음)','수가 같고 넓이 차례로만','수가 같고 넓이 차례로 + 모양 10%','모양 넓이 2% 하나뿐','모양 넓이 5% 하나뿐','모양 넓이 10% 하나뿐','나머지 하나씩만','나머지 하나씩 + 모양 10%']
    ids=[(p,i,I) for p,I in BP.items() for i in I]
    for p,i,I in ids:
        b=B[i];L0=link[i]
        if b[1]:
            for h in HOW:
                t=pick(p,i,I,h)
                if not t:continue
                if L0:r='맞음' if t[0]==L0[0] else '틀림: 진짜 대장은 다른 필지' if L0[11]!=b[0] else '틀림: 같은 필지의 다른 대장'
                else:
                    o=same(b,t);r='번호가 표제부에 없음 · '+('값은 맞음' if sum(o[n] in EQ for n in('연면적','건축면적','승인일'))>=2 else '값이 어긋남')
                for z in(b[12],b[13]):
                    if z:M[z+'|'+h][r]+=1
        else:          # 번호가 없는 진짜 대상: 모양 비율 분포를 맞는 짝·아무 짝과 견줌
            for h in(HOW[0],HOW[1],HOW[7]):
                t=pick(p,i,I,h)
                if t and t[2] and b[2]:R_[b[12]+'|번호 없는 건물 · '+h][bn(b[2]/t[2])]+=1
                if t:M[b[12]+'|번호 없는 건물 '+h]['이어 볼 수 있음']+=1
            M[b[12]+'|번호 없는 건물']['모두']+=1;M[b[12]+'|번호 없는 건물'][('필지에 대장 없음' if not TP.get(p) else '필지의 대장이 모두 다른 건물 것' if {t[0] for t in TP[p]}<={link[k][0] for k in I if link[k]} else '필지에 주인 없는 대장이 남음')]+=1
        if truth[i] and L0[11]==b[0] and L0[2] and b[2]:
            R_[b[12]+'|맞는 짝'+(' · 필지에 하나씩' if len(I)==1 and len(TP[p])==1 else ' · 그 밖')][bn(b[2]/L0[2])]+=1;t=TP[keys[rnd.randrange(len(keys))]];t=t[rnd.randrange(len(t))]
            if t[2]:R_[b[12]+'|아무 짝'][bn(b[2]/t[2])]+=1
    left=Counter()
    for p,TT in TP.items():
        u={link[k][0] for k in BP[p] if link[k]};
        for t in TT:left[('주' if t[10] else '부속')+('·건물과 이어짐' if t[0] in many else '·건물이 없음')]+=1
    # ---- 뺀 줄과 남긴 줄 가운데 대장과 맞는 쪽 ----
    AL=defaultdict(Counter);ad=Counter()
    for k,X in alt.items():
        i,c0,d0=seen[k];t=link[i]
        for c,d in X:
            ad['뺀 줄의 변경일이 '+('없음' if not d or not d0 else '더 새것' if d>d0 else '더 옛것' if d<d0 else '같음')]+=1;ad['대장과 이어짐' if t else '대장과 안 이어짐']+=1
            if not t:continue
            for a,n,y in((14,'연면적',1),(12,'건축면적',2),(15,'대지면적',3),(16,'높이',4),(26,'지상층',5),(27,'지하층',6),(13,'승인일',7),(8,'용도',8)):
                j=DUP.index(a);x0,x1=c0[j],c[j]
                if x0==x1:continue
                if a in(13,8):f=lambda s:re.sub(r'\D','',s) if a==13 else s;u,v,w=f(x0),f(x1),t[y];e=lambda s:s==w
                else:u,v,w=num(x0) or 0,num(x1) or 0,t[y];e=lambda s:abs(s-w)<=max(.011,w*.001)
                AL[n]['대장에 값 없음' if not w else '둘 다 맞음' if e(u) and e(v) else '남긴 줄이 맞음'+('(뺀 줄은 빈칸)' if not v else '') if e(u) else '뺀 줄이 맞음'+('(남긴 줄은 빈칸)' if not u else '') if e(v) else '둘 다 다름']+=1
    dump(dict(시도=sd,원본줄=nr,건물=len(B),갈래=L,시군구=S,앞자리수=Counter(len(v) for v in PX.values()),번호하나에건물=Counter('1' if n==1 else '2' if n==2 else '3~5' if n<=5 else '6~' for n in many.values()),값=V,함께=J,허용폭={k:q(v) for k,v in QS.items()},모양비율={k:q(v,True) for k,v in SG.items()},통과=F,번호가린시험=M,모양분포=R_,대장쪽=left,뺀줄=AL,뺀줄정보=ad,확실한짝=Counter(B[i][0][:5] for i in range(len(B)) if truth[i])),out)
    print(sd,'건물',len(B),dict(L['전체']))
if __name__=='__main__':main(*sys.argv[1:4])
