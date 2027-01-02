# 거래는 있는데 그 지번에 건물 도형이 없는 까닭. 공개 핀 자리에 도형이 있는지 직접 보고, 준공 연도·외필지·본번 유무·행정코드로 나눔. 건수만
# 실행: cause_audit.py 시도.zip title.zip 거래폴더 핀폴더 out.json
import glob,gzip,os,math
from common import *
from bld_audit import read,area
TY={'apt':'아파트','rent':'아파트','offi':'오피스텔','orent':'오피스텔','villa':'빌라','vrent':'빌라','comm':'구분상가'}
FIT={'아파트':'공동주택','빌라':'공동주택','오피스텔':'업무','구분상가':''}
def yb(y):return '빈칸' if not y else '~2009' if y<'2010' else '2010~2013' if y<'2014' else '2014~2016' if y<'2017' else '2017~2019' if y<'2020' else '2020~2022' if y<'2023' else '2023~'
def lot(j):
    m=re.fullmatch(r'(산)?\s*(\d{1,4})(?:\s*-\s*(\d{1,4}))?',str(j or '').strip());return ('2' if m[1] else '1')+m[2].zfill(4)+(m[3] or '0').zfill(4) if m and int(m[2]) else ''
def pins(d):
    P={}
    def add(ty,g,dong,j,x,y):
        l=lot(j)
        if l and x and y:P.setdefault((ty,g,re.sub(r'\s','',str(dong)),l),(x,y))
    for p in glob.glob(d+'/*.json'):
        k,g=os.path.basename(p)[:-5].split('_');o=json.load(open(p))
        if k=='a':
            for r in (o.get('d') or [])+(o.get('nx') or []):add('아파트',g,r[0],r[2],r[3],r[4])
        elif k=='o':
            for r in (o.get('b') or [])+(o.get('nx') or []):add('오피스텔',g,r[0],r[1],r[5],r[6])
        elif k=='v':
            for r in (o.get('b') or [])+(o.get('nx') or []):add('빌라',g,r[0],r[1],r[3],r[4])
        else:
            for u in o.get('units') or []:
                if isinstance(u.get('xy'),list):add('구분상가',g,u.get('d'),u.get('j'),*u['xy'][:2])
    return P
def dist(x,y,pts,parts):
    """점에서 도형까지 거리(안이면 0)"""
    c=list(parts or [0])+[len(pts)];w=False;m=1e18
    for i,j in zip(c,c[1:]):
        q=pts[i:j]
        for a,b in zip(q,q[1:]+q[:1]):
            if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:w=not w
            dx,dy=b[0]-a[0],b[1]-a[1];L=dx*dx+dy*dy;t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/L)) if L else 0;m=min(m,math.hypot(a[0]+t*dx-x,a[1]+t*dy-y))
    return 0 if w else m
def main(src,title,tx,pd,out):
    import pyproj
    sd=re.search(r'AL_D010_(\d\d)',src)[1];NM=defaultdict(set);EM=defaultdict(set);ps=set();bon=set();cod=set();ID=defaultdict(list);Yr=defaultdict(Counter)
    with zipfile.ZipFile(src) as z:
        n=[x for x in z.namelist() if x.lower().endswith('.prj')];crs=pyproj.CRS.from_wkt(z.read(n[0]).decode('utf-8','replace')) if n else pyproj.CRS(5186)
    for r,s in read(src):
        q=r[2];c=q[:10];ps.add(q);bon.add(q[:15]);cod.add(q[:5]);w=r[4].split()
        for n in(1,2):
            if len(w)>n:NM[(c[:5],''.join(w[-n:]))].add(c);NM[(sd,''.join(w[-n:]))].add(c)
        for x in w[1:]:
            if re.fullmatch(r'.+[읍면]',x):EM[(c[:5],x)].add(c);EM[(sd,x)].add(c)
        if len(r[19])>=4:ID[r[19]].append((q,num(r[14]) or 0,num(r[12]) or 0))
        Yr['도형 전체의 승인연도(건물 칸) · '+('번호 있음' if r[19] else '번호 없음')][yb(re.sub(r'\D','',r[13])[:4])]+=1
    TP=defaultdict(list)
    for t in title_rows(title):
        if len(t)==77:
            q=pnu(t)
            if q[:2]==sd:
                TP[q].append((t[0].strip(),t[24].strip()[:1]!='부',re.sub(r'\D','',t[60])[:4],t[35].strip(),num(t[28]) or 0,num(t[26]) or 0,num(t[16]) or 0,bool(t[13].strip() or t[14].strip() or t[15].strip())))
                if t[24].strip()[:1]!='부':Yr['대장 전체의 승인연도(주건축물) · 그 필지에 도형 '+('있음' if q in ps else '없음')][yb(re.sub(r'\D','',t[60])[:4])]+=1
    P=pins(pd);U={};skip=Counter()
    for p in sorted(glob.glob(tx+'/*.gz')):
        f,g,_=p.split('/')[-1][:-3].split('_');b=open(p,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;ty=TY[f]
        for t in json.loads(b)['r']:
            d=re.sub(r'\s','',str(t[1]));l=lot(t[2])
            if l:U.setdefault((ty,g,d,l),[0,''])[0]+=1
            else:skip[ty+' 지번이 번지 꼴 아님']+=1
    for k,v in U.items():
        ty,g,d,l=k
        if re.search('[읍면]$',d):C=[c for c in EM.get((g,d)) or EM.get((sd,d)) or () if any(x[3].startswith(FIT[ty]) for x in TP.get(c+l,()))]
        else:C=list(NM.get((g,d)) or NM.get((sd,d)) or ())
        if len(C)==1:v[1]=C[0]+l
        else:skip[ty+(' 동·리를 하나로 못 정함' if C else ' 이름이나 대장을 못 찾음')]+=v[0]
    K=[k for k,v in U.items() if v[1] and k in P];T=pyproj.Transformer.from_crs(4326,crs,always_xy=True);G=100;cell=defaultdict(list);XY={}
    for k in K:
        x,y=T.transform(*P[k]);XY[k]=(x,y)
        for i in range(int((x-60)//G),int((x+60)//G)+1):
            for j in range(int((y-60)//G),int((y+60)//G)+1):cell[(i,j)].append(k)
    near=defaultdict(list)
    for r,s in read(src):
        if not s.points:continue
        a,b,c,d=s.bbox;S=set()
        for i in range(int(a//G),int(c//G)+1):
            for j in range(int(b//G),int(d//G)+1):S.update(cell.get((i,j),()))
        for k in S:
            x,y=XY[k]
            if a-50<=x<=c+50 and b-50<=y<=d+50:
                h=dist(x,y,s.points,s.parts)
                if h<=50:near[k].append((h,r[2],r[19],re.sub(r'\D','',r[13])[:4],area(s.points,s.parts)))
    R=defaultdict(Counter)
    def put(a,b,n):R[a+' |지번'][b]+=1;R[a+' |거래'][b]+=n
    for k,(n,q) in U.items():
        if not q:continue
        ty=k[0];N=sorted(near.get(k,()));h=N[0][0] if N else 99
        if q in ps:
            if k in XY:put(ty+' (견줌) 도형 있는 지번의 핀','자기 지번 도형이 20m 안' if any(x[0]<=20 and x[1]==q for x in N) else '자기 지번 도형이 20~50m' if any(x[1]==q for x in N) else '50m 안에 다른 지번 도형만' if N else '50m 안에 도형 없음',n)
            continue
        L=TP.get(q,());M=[t for t in L if t[1]] or list(L);y=max([t[2] for t in M] or ['']);z=yb(y);ba=max([t[5] for t in M] or [0]);of='외필지 있음' if any(t[6]>0 for t in L) else '외필지 없음'
        el=[b for t in L for b in ID.get(t[0][5:],[])+ID.get(t[0],[]) if b[0]!=q and b[0][:5]==q[:5] and t[4] and abs(b[1]-t[4])<=max(.011,t[4]*.001)] if True else []
        bb='본번이 도형 자료에 있음(부번만 다름)' if q[:15] in bon else '본번부터 도형 자료에 없음(새로 매긴 지번으로 보임)'
        if not L:c='0. 대장도 없음'
        elif q[:5] not in cod:c='1. 행정구역 번호가 도형 자료에 없음'
        elif el:c='2. 같은 번호·같은 연면적의 도형이 다른 지번에 있음'
        elif k not in XY:c='5. 핀이 없어 자리를 볼 수 없음'
        elif h>50:c='4. 그 자리 50m 안에 도형이 없음'
        elif h>20:c='4-1. 20~50m 떨어진 곳에만 다른 지번 도형이 있음'
        else:
            x=[w for w in N if w[0]<=20];nw=[w for w in x if w[3] and y and abs(int(w[3])-int(y))<=1];sz=[w for w in x if ba and .6<=w[4]/ba<=1.6]
            c='3. 그 자리에 다른 지번 도형이 있음 · '+('승인연도가 대장과 1년 안' if nw else '번호 있는 다른(대개 옛) 건물' if all(w[2] for w in x) else '번호 없는 도형이고 넓이가 대장과 비슷' if any(not w[2] for w in sz) else '번호 없는 도형이고 넓이가 다름')
        put(ty+' 까닭',c,n);put(ty+' 승인연도',z,n);put(ty+' 까닭×연도',c[:3].strip()+' '+z,n);put(ty+' 외필지',of,n);put(ty+' 까닭×외필지',c[:3].strip()+' '+of,n);put(ty+' 본번',bb,n);put(ty+' 까닭×본번',c[:3].strip()+' '+bb,n)
        if any(t[7] for t in L):put(ty+' 대장에 블록·로트 이름','있음',n)
    dump(dict(시도=sd,좌표계=str(crs.to_epsg() or crs.name),까닭=R,연도=Yr,못정함=skip,핀=len(P),핀있는지번=len(XY)),out);print(sd,{k:dict(v) for k,v in R.items() if k.endswith('까닭 |거래')})
if __name__=='__main__':main(*sys.argv[1:6])
