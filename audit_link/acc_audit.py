# 이번 실행: 번호 없는 건물이 무엇인지 세기(짝과 허용 폭은 pair_audit.py 로 끝남). 실행: acc_audit.py 시도.zip title.zip out.json
import sys,re,subprocess,os
d=os.path.dirname(os.path.abspath(__file__));s,t,o=sys.argv[1:4];sd=re.search(r'AL_D010_(\d\d)',s)[1]
subprocess.run([sys.executable,d+'/tx_get.py',sd,'tx'],check=True);subprocess.run([sys.executable,d+'/noid_audit.py',s,t,'tx',o],check=True)
