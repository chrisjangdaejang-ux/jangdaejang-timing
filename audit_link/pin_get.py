# 공개 핀 자료 받기(시·도 하나). 실행: pin_get.py 시도 폴더
import sys,json,os,subprocess
sd,out=sys.argv[1:3];os.makedirs(out,exist_ok=True);P='https://chrisjangdaejang-ux.github.io/jangdaejang-data/data/'
def get(L):
    open('p.cfg','w').write(''.join(f'url = "{u}"\noutput = "{o}"\n' for u,o in L));subprocess.run(['curl','-sS','-f','--parallel','--parallel-max','4','--retry','4','-m','90','-K','p.cfg'])
if not os.path.exists('i.json'):get([(P+'index.json','i.json')])
G=sorted(c for c in json.load(open('i.json'))['sgg'] if c[:2]==sd);L=[(P+u.format(g),f'{out}/{k}_{g}.json') for g in G for k,u in(('a','pmap/{}.json'),('o','pmap/o/{}.json'),('v','pmap/v/{}.json'),('c','comm/{}.json'))]
get(L);n=sum(os.path.exists(x[1]) for x in L);print('핀 파일',n,'/',len(L))
if n<len(L)*.6:sys.exit(1)
