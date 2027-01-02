# 이번 실행: 거래 지번에 건물 도형이 없는 까닭. 앞 실행은 pair_audit·noid_audit·shape_audit·b_check. 실행: acc_audit.py 시도.zip title.zip out.json
import sys,re,subprocess,os
d=os.path.dirname(os.path.abspath(__file__));s,t,o=sys.argv[1:4];sd=re.search(r'AL_D010_(\d\d)',s)[1];r=lambda *a:subprocess.run([sys.executable,*a],check=True)
r(d+'/tx_get.py',sd,'tx');r(d+'/pin_get.py',sd,'pins');r(d+'/cause_audit.py',s,t,'tx','pins',o)
