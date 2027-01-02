# A 몫: 지번이 공개된 부동산의 핀이 그 지번에 실제로 선 건물 안인가(지금 핀 · 국토교통부 건물 자리로 바꾼 핀). 건수만 남김
calc 188483315bd6b06b0e5420d3149560579082f277 assets/bjd-code.json
pub 662dd25063a216c660f4b15e2e41fca10b0d6b2d data/pmap data/villa data/comm data/bmap
export PARCEL="$(ls srcl/*.zip)"; [ -s "$PARCEL" ]
python engine/scripts/lotxy.py audit "$BLD" pub/data calc/assets/bjd-code.json "$OUT" "$SGG"
python - "$OUT" <<'P'      # 어느 판으로 만든 결과인지 적음(구판과 신판을 섞지 않게)
import json, sys
d = json.load(open(sys.argv[1])); d.update(raw_sha='cf64d3384eba1247f4055e6593c29b6a64b92904', bld_run='53242539923', pub_sha='662dd25063a216c660f4b15e2e41fca10b0d6b2d', asof='2027-01-02'); json.dump(d, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
P
python engine/scripts/lotxy.py make "$BLD" pub/data calc/assets/bjd-code.json /tmp/lot.json > /dev/null      # 자리 표는 크기만 재고 지움
python -c "import json,os;d=json.load(open('/tmp/lot.json'));print('[자리 표 크기]', len(d['k']), '줄', round(os.path.getsize('/tmp/lot.json')/1e6, 2), 'MB')"; rm /tmp/lot.json
