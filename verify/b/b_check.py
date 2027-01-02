"""B 몫: 전국 건물과 건축물대장(표제부)이 원자료에서 정말 이어지는지 독립으로 세고, 제품이 만든 연결표가 있으면 그것과 견줌.
제품 코드를 쓰지 않음. 결과 파일에는 건수만(지번·번호·이름 없음).
  python b_check.py 건물원본.zip 표제부.zip 결과.json 시군구,시군구|- [제품연결.jsonl]
제품연결 한 줄: {"k":"건물통합번호(A1)","p":"필지번호(A2)","pk":"대장 관리번호 또는 빈 글","use":"주용도","gfa":연면적,"ba":건축면적,"fl":지상층,"ap":"승인일"}  (시험 기계 안에서만 씀, 올리지 않음)
확실한 짝: ① 번호(관청 번호 5자리+건축물ID, 또는 번호 전체)가 그 필지의 대장 하나와 맞고 ② 연면적·건축면적·승인일 중 하나 이상이 같고 어긋나는 것이 없음. 번호나 지번만으로는 확실하다고 하지 않음."""
import hashlib
from common import *
from bld_audit import read
EQ=lambda a,b:abs(a-b)<=max(.011,.001*max(a,b))
def kind(main,etc,jip,raw=''):
    s=(main or raw)+' '+(etc or '')
    if '오피스텔' in s:return 'offi'
    if (main or raw).startswith('공동주택') or main in('아파트','다세대주택','연립주택'):
        return 'apt' if '아파트' in s and not re.search('연립|다세대',s) else 'villa' if re.search('연립|다세대',s) else ''
    if (main or raw).startswith('단독주택') or '다가구' in s:return 'multi' if '다가구' in s else 'house'
    if re.match('공장|창고',main or raw):return 'indu'
    return ('shop' if jip else 'bldg') if (main or raw) else ''
def main(src,title,out,sg,prod=None):
    sd=re.search(r'AL_D010_(\d\d)',src)[1];only=None if sg in('','-') else set(sg.split(','));B=[];seen=set()
    for r,s in read(src):
        if only and r[2][:5] not in only:continue
        p=s.points;geo=hashlib.md5(repr([(round(a[0],1),round(a[1],1)) for a in p]).encode()).digest()[:8] if p else b''
        k=(r[1],r[2],geo) if p else (len(B),)
        if k in seen:continue
        seen.add(k);B.append((r[2],r[19],num(r[14]) or 0,num(r[12]) or 0,num(r[26]) or 0,re.sub(r'\D','',r[13]),r[9],r[1]))
    TP=defaultdict(list);ps={b[0] for b in B}
    for t in title_rows(title):
        if len(t)==77:
            q=pnu(t)
            if q in ps:TP[q].append((t[0].strip(),num(t[28]) or 0,num(t[26]) or 0,num(t[43]) or 0,re.sub(r'\D','',t[60]),t[35].strip(),kind(t[35].strip(),t[36],t[2].strip().startswith('집합') or t[1].strip()=='2')))
    P={}
    if prod:
        for l in open(prod,encoding='utf-8'):
            x=json.loads(l);P.setdefault((x['k'],x['p']),x)
    R=defaultdict(Counter);W=defaultdict(Counter);sure=0
    def put(ty,g,ch,cell,why):
        ty=ty or 'none'          # 용도가 비어 유형을 모르는 건물도 표 안에 '유형 모름'으로 셈
        R[(ty,g,ch)][cell]+=1;W[(ty,g,ch)][why]+=1
    for b in B:
        g=b[0][:5];T=TP.get(b[0],());H=[t for t in T if b[1] and (t[0]==b[1] or len(b[1])>=4 and len(t[0])-len(b[1])==5 and t[0].endswith(b[1]))]
        h=H[0] if len(H)==1 else None;ty=(h[6] if h else '') or kind(b[6],'',False)
        if h:
            v=[None if not x or not y else EQ(x,y) for x,y in((b[2],h[1]),(b[3],h[2]))]+[None if len(b[5])<8 or len(h[4])<8 else b[5][:8]==h[4][:8]];ok,no=v.count(True),v.count(False)
            c,w=('pass','번호와 값이 모두 맞음') if ok and not no else ('error','번호는 맞고 값이 어긋남') if no else ('unknown','번호는 맞고 견줄 값이 없음')
        elif b[1]:c,w=('unknown','번호가 그 필지 대장에 없음(필지에 다른 대장은 있음)') if T else ('missing','번호는 있으나 그 필지에 대장이 없음')
        else:c,w=('unknown','건물에 대장 번호가 없음(필지에 대장은 있음)') if T else ('missing','건물에 대장 번호가 없고 필지에 대장도 없음')
        put(ty,g,'대장 연결(원자료)',c,w);T1=c=='pass';sure+=T1
        for n,x,y in(('연면적',b[2],h and h[1]),('건축면적',b[3],h and h[2]),('지상층',b[4],h and h[3]),('승인일',b[5][:8],h and h[4][:8]),('용도',b[6],h and h[5])):
            if not h:put(ty,g,n+'(원자료)',c,w);continue
            if not x or not y:put(ty,g,n+'(원자료)','missing','한쪽이 빈칸')
            elif x==y if n in('지상층','승인일','용도') else EQ(x,y):put(ty,g,n+'(원자료)','pass','같음')
            else:put(ty,g,n+'(원자료)','error','값이 다름')
        if prod is None:continue
        x=P.get((b[7],b[0]))
        if x is None:put(ty,g,'제품 대장 연결','missing','제품에 그 건물이 없음');continue
        k=str(x.get('pk') or '')
        if T1:put(ty,g,'제품 대장 연결',*(('pass','확실한 짝과 같음') if k==h[0] else ('missing','확실한 짝인데 잇지 않음') if not k else ('error','확실한 짝과 다른 대장에 이음')))
        else:put(ty,g,'제품 대장 연결',*(('unknown','확인 안 되는 건물을 잇지 않음(맞게 둠)') if not k else ('error','원자료 번호로 확인되지 않는 대장에 이음')))
        if T1 and k==h[0]:
            for n,a,y in(('연면적',x.get('gfa'),h[1]),('건축면적',x.get('ba'),h[2]),('지상층',x.get('fl'),h[3]),('승인일',re.sub(r'\D','',str(x.get('ap') or ''))[:8],h[4][:8]),('용도',x.get('use'),h[5])):
                put(ty,g,'제품 '+n,*(('missing','대장에 값이 없어 비워 둠') if not y and not a else ('error','대장에 없는 값을 적음') if not y else ('missing','대장에 있는 값을 안 적음') if not a else ('pass','대장과 같음') if (a==y if n in('지상층','승인일','용도') else EQ(float(a),y)) else ('error','대장과 다름')))
    rows=[dict(type=t,deal='all',sido=g[:2],sgg=g,check=ch,stage='fixed' if ch.startswith('제품') else 'now',target=sum(v.values()),**{c:v[c] for c in('pass','error','missing','masked','unknown')},why=dict(W[(t,g,ch)])) for (t,g,ch),v in sorted(R.items())]
    json.dump(dict(part='B',asof='2026-12-09',raw_sha='건물 2026-12-09 · 표제부 2026-11',pub_sha='',rows=rows,no_type={},total=len(B)),open(out,'w',encoding='utf-8'),ensure_ascii=False)
    print(sd,'건물',len(B),'확실한 짝',sure,'유형을 모르는 건물',sum(sum(v.values()) for (t,g,ch),v in R.items() if t=='none' and ch=='대장 연결(원자료)'))
if __name__=='__main__':main(*sys.argv[1:6])
