# 이번 실행: 거래 지번의 건물 도형·리 문제 + B 몫(대장 연결 원자료 검사). 앞 실행은 pair_audit.py, noid_audit.py. 실행: acc_audit.py 시도.zip title.zip out.json
import sys,re,subprocess,os,json
d=os.path.dirname(os.path.abspath(__file__));s,t,o=sys.argv[1:4];sd=re.search(r'AL_D010_(\d\d)',s)[1];r=lambda *a:subprocess.run([sys.executable,*a],check=True)
r(d+'/tx_get.py',sd,'tx');r(d+'/shape_audit.py',s,t,'tx','s.json');r(d+'/b_check.py',s,t,'bb.json','-')
json.dump(dict(시도=sd,S=json.load(open('s.json')),B=json.load(open('bb.json'))),open(o,'w'),ensure_ascii=False)
