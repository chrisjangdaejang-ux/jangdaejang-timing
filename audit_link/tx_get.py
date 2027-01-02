import sys;sys.exit('운영 서버(/tx)를 시험으로 부르지 않음 — 2027-01-02 21:38 규칙. 공용 사본을 쓸 것')
# 공개 거래 파일(지번이 공개된 종류, 2025~2026) 받기 — 색인의 md5 와 견주고, 하나라도 못 받으면 실패. 실행: tx_get.py 시도 폴더
import sys,json,os,subprocess,hashlib
sd,out=sys.argv[1:3];os.makedirs(out,exist_ok=True);P='https://chrisjangdaejang-ux.github.io/jangdaejang-data/data/';W='https://jipyebo-ai.chrisjangdaejang.workers.dev/tx/'
def get(L):
    open('c.cfg','w').write(''.join(f'url = "{u}"\noutput = "{o}"\n' for u,o in L));subprocess.run(['curl','-sS','-f','--parallel','--parallel-max','4','--retry','4','-m','90','-K','c.cfg'])
get([(P+'index.json','i.json')]);G=sorted({c for c in json.load(open('i.json'))['sgg'] if c[:2]==sd}|{c for c in('28720','47760') if c[:2]==sd})
K=['apt','rent','offi','orent','villa','vrent','comm'];get([(f'{P}tx/{k}/{g}.json',f'{k}_{g}.idx') for k in K for g in G]);L=[];no=0
for k in K:
    for g in G:
        if not os.path.exists(f'{k}_{g}.idx'):no+=1;print('색인 없음',k,g);continue
        j=json.load(open(f'{k}_{g}.idx'))
        L+=[(f'{W}{k}/{g}/{y}.json.gz',f'{out}/{k}_{g}_{y}.gz',j['yd'][y][1]) for y in('2025','2026') if j.get('y',{}).get(y)]
ok=lambda x:os.path.exists(x[1]) and hashlib.md5(open(x[1],'rb').read()).hexdigest()==x[2]
for _ in range(3):
    l=[x for x in L if not ok(x)]
    if l:get([x[:2] for x in l])
l=[x for x in L if not ok(x)];z=[x for x in l if not os.path.exists(x[1])];print('거래 파일',len(L),'못 받음',len(z),'색인과 판 다름(그대로 씀)',len(l)-len(z),'색인 없음',no)
if z or no:sys.exit(1)
