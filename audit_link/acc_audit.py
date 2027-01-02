# 이번 실행: 겹친 줄의 새 값·옛 값 가운데 대장과 맞는 쪽. 실행: acc_audit.py 시도.zip title.zip out.json
import sys,subprocess,os
subprocess.run([sys.executable,os.path.dirname(os.path.abspath(__file__))+'/alt_audit.py',*sys.argv[1:4]],check=True)
