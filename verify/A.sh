# A 몫: 지번이 공개된 부동산의 핀이 그 지번에 실제로 선 건물 안인가(지금 핀 · 국토교통부 건물 자리로 바꾼 핀). 건수만 남김
# 오류로 멈추면 오류의 종류만 기록에 남김(오류 글에 지번·이름이 섞일 수 있어). 끝난 시·도의 결과 파일은 몫마다 따로 저장됨
quiet() { "$@" 2> err.txt || { c=$?; echo "멈춤: $(basename "$2") $(tail -1 err.txt | grep -oE '^([A-Za-z_.]+(Error|Exception|Interrupt)|\[[가-힣 ]{1,12}\])' || echo '종류 모름')"; rm -f err.txt; return $c; } >&2; rm -f err.txt; }
calc 188483315bd6b06b0e5420d3149560579082f277 assets/bjd-code.json
PUB=662dd25063a216c660f4b15e2e41fca10b0d6b2d
# 전체 수를 따로 세는 데 쓰는 시세 파일까지(날짜별·묶음 파일은 빼고 필요한 것만)
_part pub https://github.com/chrisjangdaejang-ux/jangdaejang-data.git $PUB
git -C pub ls-tree -r $PUB -- data/pmap data/villa data/comm data/bmap data/price data/rent data/offi data/silv data/house data/land data/bunyang data/newbuild.json | awk -F'\t' '$2 ~ /^data\/(pmap(\/[a-z])?|villa|comm|bmap|price(\/old)?|rent(\/[ovd])?|offi|house|land)\/[0-9]+\.json$/ || $2 ~ /^data\/(newbuild|bunyang\/(notices|plan|extra))\.json$/ || $2 ~ /^data\/silv\/[0-9]+\/index\.json$/' > pub.ls
awk '{print $3}' pub.ls | sort -u > pub.oid; cut -f2 pub.ls > pub.names; [ "$(wc -l < pub.names)" -gt 3000 ]
split -l 4000 pub.oid pub.oid.; for f in pub.oid.*; do git -C pub -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin < $f; done
git -C pub checkout -q $PUB --pathspec-from-file=- < pub.names; rm -f pub.oid pub.oid.* pub.ls pub.names
export PARCEL="$(ls srcl/*.zip)"; [ -s "$PARCEL" ]
quiet python engine/scripts/lotxy.py audit "$BLD" pub/data calc/assets/bjd-code.json "$OUT" "$SGG"
# 공개 파일이 없는 칸(종류 × 시군구)은 국토교통부 원자료로 '정말 없음'인지 확인 — 그 칸에 필요한 폴더만
quiet python engine/scripts/verify_scope.py need pub/data "${SGG:-$SIDO}" calc/assets/bjd-code.json > need.txt; RAWSHA=2687ebb3727cb7f57d14399fa4b26a892a744c9b; mkdir -p timing/data
if [ -s need.txt ] && [ -n "$(tr -d '[:space:]' < need.txt)" ]; then
  timing $RAWSHA; xargs git -C timing ls-tree -r $RAWSHA -- < need.txt > t.ls; awk '{print $3}' t.ls | sort -u > t.oid
  split -l 4000 t.oid t.oid.; for f in t.oid.*; do git -C timing -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin < $f; rm $f; done
  cut -f2 t.ls | git -C timing checkout -q $RAWSHA --pathspec-from-file=-; rm -f t.ls t.oid
fi
quiet python engine/scripts/verify_scope.py pub/data "$OUT" "${SGG:-$SIDO}" timing/data calc/assets/bjd-code.json      # 대상 수를 검사 코드와 따로 셈 — 안 봄이 있으면 공통 표가 실패
python - "$OUT" <<'P'      # 어느 판으로 만든 결과인지 적음(구판과 신판을 섞지 않게)
import json, sys
d = json.load(open(sys.argv[1])); d.update(raw_sha='cf64d3384eba1247f4055e6593c29b6a64b92904', bld_run='53242539923', pub_sha='662dd25063a216c660f4b15e2e41fca10b0d6b2d', deal_sha='2687ebb3727cb7f57d14399fa4b26a892a744c9b', asof='2027-01-02'); json.dump(d, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
P
rm -rf srcl bld
