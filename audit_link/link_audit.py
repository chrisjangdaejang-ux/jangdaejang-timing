# 번호 규칙 찾기: 건물의 건축물ID(A19)가 같은 필지 대장의 관리번호 뒷자리인가, 앞자리는 무엇인가. 실행: link_audit.py 시도.zip title.zip out.json
from common import *
from bld_audit import read,area
def main(src,title,out):
    sd=re.search(r'AL_D010_(\d\d)',src)[1];R=[]
    for r,s in read(src):R.append((r[2],r[19],r[21],r[23],num(r[14]) or 0,num(r[12]) or 0,r[13],r[8],r[28],r[0],area(s.points,s.parts) if s.points else 0))
    ps={r[0] for r in R};TP=defaultdict(list);byl=Counter();made=Counter()
    for t in title_rows(title):
        if len(t)!=77:continue
        q=pnu(t);k=t[0].strip()
        if q in ps:TP[q].append((k,num(t[28]) or 0,num(t[26]) or 0,t[60].strip(),t[34].strip(),t[24].strip()[:1]));byl[f'대장 번호 {len(k)}자리 · 만든 날 {t[74][:4]}']+=1
    suf=Counter();pre=defaultdict(Counter);zero=Counter();val=Counter();chance=Counter();miss=Counter();lenp=Counter();keys=list(TP)
    import random;random.seed(7)
    for p,a,b,src_,tot,ba,ap,uc,ch,gid,A in R:
        if not a:continue
        T=TP.get(p)
        if not T:suf['필지에 대장 없음']+=1;continue
        H=[t for t in T if t[0].endswith(a)];n=len(H)
        suf['뒷자리 맞는 대장 '+('없음' if not n else '하나' if n==1 else '여럿')]+=1
        W=TP[keys[random.randrange(len(keys))]];chance['아무 필지나 골랐을 때 맞음' if any(t[0].endswith(a) for t in W) else '안 맞음']+=1
        if n==1:
            k=H[0][0];x=k[:-len(a)];lenp[(len(k),len(a),len(x))]+=1;z=len(x)-len(x.rstrip('0'));pre[p[:5]][x.rstrip('0')]+=1;zero['앞자리 뒤의 0 개수 '+str(z)]+=1
            val['연면적 '+rel(tot,H[0][1])]+=1;val['건축면적 '+rel(ba,H[0][2])]+=1;val['용도 '+('같음' if uc==H[0][4] else '건물 빈칸' if not uc else '다름')]+=1;val['승인일 '+('같음' if re.sub(r'\D','',ap)==H[0][3] else '한쪽 빈칸' if not ap or not H[0][3] else '다름')]+=1
        elif not n:
            b1=[t for t in T if tot and abs(t[1]-tot)<=.011];miss['뒷자리 안 맞음 · A19 '+str(len(a))+'자리 · 연면적이 똑같은 대장 '+('있음' if b1 else '없음')]+=1
            if len(b1)==1:k=b1[0][0];miss['  연면적 하나뿐인 대장의 번호 '+str(len(k))+'자리']+=1;c=0;[c:=i for i in range(1,len(a)+1) if k.endswith(a[-i:])];miss[f'  뒤에서 같은 자리 수 {c}/{len(a)}']+=1;miss['  번호 안에 들어 있음' if a in k else '  번호 안에 없음']+=1
    P={g:dict(종류=len(c),맨많은것비율=round(c.most_common(1)[0][1]/sum(c.values()),4),수=sum(c.values()),위=Counter(dict(c.most_common(4)))) for g,c in sorted(pre.items())}
    # A21 안에 A19 나 필지가 들어 있나, 몇 줄에 쓰이나
    k21=Counter(r[2] for r in R if r[2]);a21=Counter()
    for r in R:
        if r[2]:a21['한 줄에만' if k21[r[2]]==1 else '여러 줄에']+=1;a21['첫 글자 '+r[2][:1]+' 길이 '+str(len(r[2]))]+=1
    dump(dict(시도=sd,줄=len(R),뒷자리=suf,우연=chance,앞자리=P,영=zero,길이={str(k):v for k,v in lenp.most_common(25)},값=val,안맞음=Counter(dict(miss.most_common(40))),A21=Counter(dict(a21.most_common(20))),대장번호=Counter(dict(byl.most_common(30)))),out);print(sd,dict(suf),dict(chance))
if __name__=='__main__':main(*sys.argv[1:4])
