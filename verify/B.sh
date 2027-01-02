# B 몫: 건물 원본과 건축물대장 표제부가 정말 이어지는지 제품 코드 없이 셈. 로그·결과에는 건수만(지번·번호·이름 없음). 원본은 이 실행 안에서만 쓰고 지움
[ -s tsrc/title.zip ]; SRC="$(ls srcb/AL_D010_*.zip)"; [ "$(echo "$SRC" | wc -l)" = 1 ]
pip install -q pyshp pyproj
python verify/b/b_check.py "$SRC" tsrc/title.zip "$OUT" "${SGG:--}"
rm -rf srcb tsrc
