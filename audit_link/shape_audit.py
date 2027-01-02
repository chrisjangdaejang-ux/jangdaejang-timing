# 거래 지번에 건물 도형이 없을 때 그 대장은 언제 지은 것인지, 공개 거래에 '리'가 없어 지번이 여러 곳에 걸리는지. 건수만. 실행: shape_audit.py 시도.zip title.zip 거래폴더 out.json
import glob,gzip,shapefile,os,tempfile
from common import *
from bld_audit import read
def main(src,title,tx,out):
    sd=re.search(r'AL_D010_(\d\d)',src)[1];NM=defaultdict(set);EM=defaultdict(set);ps=set()
    for r,_ in read(src):
        ps.add(r[2]);w=r[4].split();c=r[2][:10]
        for n in(1,2):
            if len(w)>n:NM[(c[:5],''.join(w[-n:]))].add(c);NM[(sd,''.join(w[-n:]))].add(c)
        for x in w[1:]:
            if re.fullmatch(r'.+[읍면]',x):EM[(c[:5],x)].add(c);EM[(sd,x)].add(c)
    TP=defaultdict(list)
    for t in title_rows(title):
        if len(t)==77:
            q=pnu(t)
            if q[:2]==sd:TP[q].append((t[24].strip()[:1]!='부',re.sub(r'\D','',t[60])[:4],t[35].strip(),num(t[28]) or 0,re.sub(r'\D','',t[74])[:4]))
    Y=defaultdict(Counter);R=defaultdict(Counter)
    for p in sorted(glob.glob(tx+'/*.gz')):
        f,g,_=p.split('/')[-1][:-3].split('_');b=open(p,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
        ty={'apt':'아파트','rent':'아파트','offi':'오피스텔','orent':'오피스텔','villa':'빌라','vrent':'빌라','comm':'구분상가'}[f]
        for t in json.loads(b)['r']:
            d=re.sub(r'\s','',str(t[1]));m=re.fullmatch(r'(산)?(\d{1,4})(?:-(\d{1,4}))?',str(t[2]).strip())
            if not m:continue
            j=('2' if m[1] else '1')+m[2].zfill(4)+(m[3] or '0').zfill(4)
            if re.search('[읍면]$',d):
                C=EM.get((g,d)) or EM.get((sd,d)) or ();a=[c for c in C if c+j in TP];s=[c for c in C if c+j in ps]
                hit=[c for c in a if any(x[2].startswith('공동주택' if ty in('아파트','빌라') else '업무' if ty=='오피스텔' else '') for x in TP[c+j])]
                R[ty+' 읍면: 그 지번에 대장이 있는 리의 수'][str(min(len(a),5))]+=1;R[ty+' 읍면: 용도까지 맞는 대장이 있는 리의 수'][str(min(len(hit),5))]+=1
                if len(hit)!=1:continue
                q=hit[0]+j;z='읍면(용도까지 맞는 리가 하나)'
            else:
                C=NM.get((g,d)) or NM.get((sd,d)) or ()
                if len(C)!=1:R[ty+' 동'][('동 이름 못 찾음' if not C else '동 이름이 여럿')]+=1;continue
                q=next(iter(C))+j;z='동'
            s='도형 있음' if q in ps else '도형 없음';R[f'{ty} {z}'][s+(' · 대장 있음' if q in TP else ' · 대장 없음')]+=1
            if q in TP:
                y=max([x[1] for x in TP[q] if x[0]] or [''])
                Y[f'{ty} {z} {s}']['승인연도 빈칸' if not y else '2024~' if y>='2024' else '2020~2023' if y>='2020' else '2015~2019' if y>='2015' else '2010~2014' if y>='2010' else '2000~2009' if y>='2000' else '~1999']+=1
    dump(dict(시도=sd,승인=Y,연결=R),out);print(sd,{k:dict(v) for k,v in R.items()})
if __name__=='__main__':main(*sys.argv[1:5])
