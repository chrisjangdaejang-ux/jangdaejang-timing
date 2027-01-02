# 표제부 전체: 칸마다 빈칸·꼴·값 갈래, 관리번호 겹침, 주/부속·집합/일반·동 이름, 필지마다 대장 수. 실행: title_audit.py title.zip out.json
import hashlib
from common import *
CODE={1,2,3,4,10,19,23,24,31,32,34,35,37,38,61,64,65,67,70,72,75}          # 값을 그대로 적어도 되는 코드 칸
NUM={16,25,26,27,28,29,30,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,66}
def main(p,out):
    n=Counter();ncol=Counter();blank=defaultdict(Counter);zero=defaultdict(Counter);sh=defaultdict(Counter);val=defaultdict(Counter);bad=Counter();sgg=Counter()
    PK={};dup={};P=defaultdict(Counter);combo=Counter();dongk=defaultdict(Counter);same=Counter();rel49=Counter();yr=defaultdict(Counter);hk=Counter();pk5=Counter()
    for r in title_rows(p):
        ncol[len(r)]+=1
        if len(r)!=77:continue
        r=[x.strip() for x in r];sd=r[8][:2];n[sd]+=1;sgg[r[8]]+=1
        if any('\ufffd' in x for x in r):bad[sd]+=1
        for i,x in enumerate(r):
            if x=='':blank[i][sd]+=1;continue
            if i in NUM:
                v=num(x)
                if v is None:sh[i]['숫자 아님']+=1
                elif v==0:zero[i][sd]+=1
                elif v<0:sh[i]['음수']+=1
            elif i in CODE:
                if len(val[i])<400 or x in val[i]:val[i][x]+=1
                else:val[i]['(그 밖)']+=1
            else:
                s=shape(x)
                if len(sh[i])<60 or s in sh[i]:sh[i][s]+=1
                else:sh[i]['(그 밖의 꼴)']+=1
        k=r[0];h=hashlib.md5('|'.join(r).encode()).digest()[:8]
        pk5['관리번호 앞 5자리 = 시군구코드' if k[:5]==r[8] else '다름']+=1
        if k in PK:
            dup.setdefault(k,[]);hk['똑같은 줄' if PK[k]==h else '값이 다른 줄']+=1
        else:PK[k]=h
        q=pnu(r);hk['필지번호를 만들 수 있음' if q else '필지번호를 못 만듦(대지구분 '+r[10]+')']+=1
        m=r[24] or '빈칸';g=r[2] or '빈칸';combo[(sd,g,m)]+=1
        d=r[22];dk='빈칸' if not d else '숫자+동' if re.fullmatch(r'제?\s*[0-9]+\s*동',d) else '가나다+동' if re.fullmatch(r'제?\s*[가-힣]\s*동',d) else '영문+동' if re.fullmatch(r'[A-Za-z]-?[0-9]*\s*동?',d) else '주/부속 글자' if re.search('주건축|부속|주동|본동|별동|관리',d) else '숫자만' if re.fullmatch('[0-9]+',d) else '그 밖 글자'
        dongk[g][dk]+=1
        if q:P[q][(m[:1],g[:1])]+=1;P[q]['d:'+str(hash(d))]+=1
        y=r[60][:4];yr[sd]['빈칸' if not r[60] else '이상' if not y.isdigit() or not 1850<int(y)<2027 else y[:3]+'0년대' if r[60][4:8] not in('','0000') else '달·날 없음']+=1
        t,a=num(r[49]) or 0,num(r[28]) or 0;rel49['총동연면적 0' if not t else '총동=이 동' if abs(t-a)<=.01 else '총동>이 동' if t>a else '총동<이 동']+=1
    # 겹친 번호의 값이 어디가 다른지(둘째 읽기)
    dc=Counter();first={}
    if dup:
        for r in title_rows(p):
            if len(r)!=77:continue
            r=[x.strip() for x in r]
            if r[0] in dup:
                if r[0] not in first:first[r[0]]=r
                else:
                    D=[TC[i] for i,(a,b) in enumerate(zip(first[r[0]],r)) if a!=b];dc[' '.join(D[:8]) or '같음']+=1
    lot=Counter();mix=Counter()
    for q,c in P.items():
        t=sum(v for k,v in c.items() if isinstance(k,tuple));mj=sum(v for k,v in c.items() if isinstance(k,tuple) and k[0]=='주');gs={k[1] for k in c if isinstance(k,tuple)}
        b=lambda x:str(x) if x<=5 else '6~10' if x<=10 else '11~50' if x<=50 else '51~';lot[(q[:2],'대장 '+b(t))]+=1
        mix['주건축물 없음(부속만)' if not mj else '주 하나' if mj==1 else '주 여럿']+=1
        if len(gs)>1:mix['한 필지에 일반·집합이 섞임']+=1
        if any(k.startswith('d:') and v>1 for k,v in c.items() if isinstance(k,str)):mix['한 필지에 같은 동 이름이 둘 이상(빈칸 포함)']+=1
    dump(dict(줄=n,칸수=ncol,깨진글자=bad,시군구수=len(sgg),빈칸={TC[i]:v for i,v in blank.items()},영={TC[i]:v for i,v in zero.items()},꼴={TC[i]:Counter(dict(v.most_common(25))) for i,v in sh.items()},값={TC[i]:Counter(dict(v.most_common(120))) for i,v in val.items()},번호=hk,번호앞=pk5,겹친번호=len(dup),겹친번호_다른칸=Counter(dict(dc.most_common(40))),주부속_집합={'|'.join(k):v for k,v in combo.items()},동이름=dongk,필지대장수={'|'.join(k):v for k,v in lot.items()},필지섞임=mix,필지수=len(P),사용승인=yr,총동=rel49),out)
    print('줄',sum(n.values()),'칸수',dict(ncol),'겹친 번호',len(dup),'필지',len(P))
if __name__=='__main__':main(*sys.argv[1:3])
