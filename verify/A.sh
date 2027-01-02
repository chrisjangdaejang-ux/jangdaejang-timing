calc 188483315bd6b06b0e5420d3149560579082f277 assets/bjd-code.json
pub 662dd25063a216c660f4b15e2e41fca10b0d6b2d data/pmap data/villa data/comm data/bmap
python engine/scripts/lotxy.py audit "$BLD" pub/data calc/assets/bjd-code.json "$OUT" "$SGG"
python engine/scripts/lotxy.py make "$BLD" pub/data calc/assets/bjd-code.json /tmp/lot.json > /dev/null      # 자리 표는 크기만 재고 지움
python -c "import json,os;d=json.load(open('/tmp/lot.json'));print('[자리 표 크기]', len(d['k']), '줄', round(os.path.getsize('/tmp/lot.json')/1e6, 2), 'MB')"; rm /tmp/lot.json
