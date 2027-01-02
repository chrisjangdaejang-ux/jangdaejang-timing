# 같은 통합번호·필지·모양인데 값이 다른 줄: 변경일이 새 줄과 옛 줄 가운데 대장(번호+같은 필지)과 맞는 쪽. 건수만. 실행: alt_audit.py 시도.zip title.zip out.json
import hashlib
from common import *
from bld_audit import read,DUP
from pair_audit import cls
#  이름: (건물 칸, 대장 칸, 꼴)
FD={'높이':(16,42,'n'),'대지면적':(15,25,'n'),'건폐율':(17,27,'n'),'용적률':(18,30,'n'),'준공연도':(13,60,'y'),'준공일(날까지)':(13,60,'d'),'지상층수':(26,43,'n'),'연면적':(14,28,'n'),'건축면적':(12,26,'n'),'용도':(9,35,'s')}
def g(x,k):
    if k=='n':return num(x) or 0
    if k=='s':return x.strip()
    d=re.sub(r'\D','',x);return (d[:4] if k=='y' else d[:8]) if len(d)>=(4 if k=='y' else 8) else ''
eq=lambda a,b,k:abs(a-b)<=max(.011,.001*max(a,b)) if k=='n' else a==b
def main(src,title,out):
    sd=re.search(r'AL_D010_(\d\d)',src)[1];G=defaultdict(list)
    for r,s in read(src):
        if s.points:G[(r[1],r[2],hashlib.md5(repr([(round(a[0],1),round(a[1],1)) for a in s.points]).encode()).digest()[:8])].append(tuple(r))
    G={k:v for k,v in G.items() if len({tuple(r[i] for i in DUP) for r in v})>1};ps={k[1] for k in G};TP=defaultdict(list)
    for t in title_rows(title):
        if len(t)==77:
            q=pnu(t)
            if q in ps:TP[q].append(t)
    R=defaultdict(Counter);N=Counter()
    def put(z,f,c,w):
        for a in('전체',z):R[f'{a}|{f}|{c}'][w]+=1
    for (a1,q,_),v in G.items():
        U={}
        for r in v:
            c=tuple(r[i] for i in DUP);d=re.sub(r'\D','',r[28])
            if c not in U or d>U[c][0]:U[c]=(d,r)
        L=sorted(U.values(),key=lambda x:x[0]);ids={r[19] for _,r in L if r[19]};z=cls(L[0][1][4],q[:5])[1] or '그 밖'
        N['묶음']+=1;N['묶음의 줄 수 '+str(min(len(L),4))]+=1;t=None
        if len(ids)>1:N['건축물ID 가 서로 다름(따로 둠)']+=1;continue
        if ids:
            i=next(iter(ids));H=[t for t in TP.get(q,()) if t[0].strip()==i or len(i)>=4 and len(t[0].strip())-len(i)==5 and t[0].strip().endswith(i)];t=H[0] if len(H)==1 else None
        why='대장과 못 이음: '+('건물에 번호가 없음' if not ids else '번호가 그 필지 대장에 없음')
        N['대장과 이어짐' if t else why]+=1;n_d,new=L[-1]
        if len(ids)==1 and any(not r[19] for _,r in L):N['한 줄에만 번호가 있음']+=1
        for o_d,old in L[:-1]:
            od='새·옛 구분됨' if o_d and o_d<n_d else '변경일이 같거나 없어 새·옛을 모름';N['짝 · '+od]+=1
            for f,(a,b,k) in FD.items():
                x,y=g(new[a],k),g(old[a],k)
                if x==y or k=='n' and eq(x,y,k) and x and y:continue
                w=g(t[b],k) if t else None
                if od[0]!='새':
                    c='새·옛 모름: '+('한 줄만 값 있음' if not x or not y else '둘 다 값 있고 다름')
                    if not t:put(z,f,c,why)
                    elif not w:put(z,f,c,'대장도 빈칸')
                    elif not x or not y:put(z,f,c,'있는 값이 대장과 맞음' if eq(x or y,w,k) else '있는 값이 대장과 다름')
                    else:put(z,f,c,'한쪽이 대장과 맞음' if eq(x,w,k) or eq(y,w,k) else '둘 다 대장과 다름')
                    continue
                c='새 줄 빈칸·옛 줄 값' if not x else '새 줄 값·옛 줄 빈칸' if not y else '둘 다 값 있고 다름'
                if not t:r=why
                elif not w:r='대장도 빈칸'
                elif not x:r='옛 값이 대장과 맞음' if eq(y,w,k) else '옛 값이 대장과 다름'
                elif not y:r='새 값이 대장과 맞음' if eq(x,w,k) else '새 값이 대장과 다름'
                else:e,h=eq(x,w,k),eq(y,w,k);r='둘 다 맞음(작은 차이)' if e and h else '새 줄이 맞음' if e else '옛 줄이 맞음' if h else '둘 다 대장과 다름'
                put(z,f,c,r)
    dump(dict(시도=sd,묶음=N,칸=R),out);print(sd,dict(N))
if __name__=='__main__':main(*sys.argv[1:4])
