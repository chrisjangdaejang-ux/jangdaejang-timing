# 원자료 분석 공용(건수만 냄 — 지번·번호·이름 원문은 적지 않음)
import re,zipfile,io,json,sys
from collections import Counter,defaultdict
TC='관리건축물대장PK 대장구분코드 대장구분명 대장종류코드 대장종류명 대지위치 도로명대지위치 건물명 시군구코드 법정동코드 대지구분코드 번 지 특수지명 블록 로트 외필지수 새주소도로코드 새주소법정동코드 새주소지상지하코드 새주소본번 새주소부번 동명칭 주부속구분코드 주부속구분명 대지면적 건축면적 건폐율 연면적 용적률산정연면적 용적률 구조코드 구조명 기타구조 주용도코드 주용도명 기타용도 지붕코드 지붕명 기타지붕 세대수 가구수 높이 지상층수 지하층수 승용승강기수 비상용승강기수 부속건축물수 부속건축물면적 총동연면적 옥내기계식대수 옥내기계식면적 옥외기계식대수 옥외기계식면적 옥내자주식대수 옥내자주식면적 옥외자주식대수 옥외자주식면적 허가일 착공일 사용승인일 허가번호년 허가번호기관코드 허가번호기관명 허가번호구분코드 허가번호구분명 호수 에너지효율등급 에너지절감율 에너지EPI점수 친환경등급 친환경점수 지능형등급 지능형점수 생성일자 내진설계적용여부 내진능력'.split()
BC=['A0 도형번호','A1 건물통합번호','A2 필지번호','A3 법정동코드','A4 법정동명','A5 지번','A6 특수지코드','A7 특수지명','A8 용도코드','A9 용도명','A10 구조코드','A11 구조명','A12 건축면적','A13 사용승인일','A14 연면적','A15 대지면적','A16 높이','A17 건폐율','A18 용적률','A19 건축물ID','A20 위반여부','A21 참조연계키','A22 기준일','A23 원천시군구코드','A24 건물명','A25 동명','A26 지상층','A27 지하층','A28 변경일']
def shape(s):
    """글자 꼴: 숫자는 자릿수만(9x5), 한글은 가, 영문은 a. 원문이 남지 않음"""
    if s=='':return '빈칸'
    o=''
    for m in re.finditer(r'([0-9]+)|([가-힣]+)|([A-Za-z]+)|(\s+)|(.)',s):
        o+=f'9x{len(m[1])} ' if m[1] else '가 ' if m[2] else 'a ' if m[3] else '_ ' if m[4] else m[5]+' '
        if len(o)>40:return '긴 꼴'
    return o.strip()
def num(x):
    try:v=float(str(x).replace(',','').strip() or 0)
    except ValueError:return None
    return v if v==v and abs(v)<1e15 else None
def title_rows(path):
    """표제부 줄마다 칸 목록. 글자가 깨지면 그대로 세기 위해 replace"""
    with zipfile.ZipFile(path) as z:
        for n in z.infolist():
            if n.is_dir():continue
            with z.open(n) as f:
                head=f.read(4_000_000);enc='utf-8'
                try:head.rsplit(b'\n',1)[0].decode('utf-8')
                except UnicodeDecodeError:enc='cp949'
            with z.open(n) as f:
                for l in io.TextIOWrapper(f,encoding=enc,errors='replace',newline='\n'):yield l.rstrip('\r\n').split('|')
def pnu(r):
    """표제부 줄 → 필지번호 19자리. 대지구분 0 일반→1, 1 산→2, 그 밖은 ''"""
    k={'0':'1','1':'2'}.get(r[10].strip());s=r[8].strip()+r[9].strip();b,j=r[11].strip(),r[12].strip()
    return s+k+b.zfill(4)+j.zfill(4) if k and re.fullmatch(r'[0-9]{10}',s) and re.fullmatch(r'[0-9]{1,4}',b) and re.fullmatch(r'[0-9]{0,4}',j) else ''
def rel(a,b):
    """두 값의 차이 갈래"""
    if not a and not b:return '둘 다 없음'
    if not a:return '건물만 없음'
    if not b:return '대장만 없음'
    d=abs(a-b);r=d/max(a,b)
    return '같음' if d<=.011 else '0.1% 안' if r<=.001 else '1% 안' if r<=.01 else '5% 안' if r<=.05 else '10% 안' if r<=.1 else '20% 안' if r<=.2 else '50% 안' if r<=.5 else '50% 넘음'
def dump(o,p):
    f=lambda v:{str(k):f(x) for k,x in (v.most_common() if isinstance(v,Counter) else v.items())} if isinstance(v,dict) else v
    json.dump(f(o),open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
