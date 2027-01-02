#!/usr/bin/env bash
# C1 거래 행방: 원자료 한 줄 한 줄이 맞는 부동산에 붙었는지. 열쇠를 쓰지 않음. 건수와 까닭만 남김
# 받는 값: SIDO(두 자리), SGG(쉼표 목록, 전국이면 빈칸), OUT(결과 경로)
set -euo pipefail
need() { # need <저장소 폴더> <경로 정규식> : 필요한 파일만 한꺼번에 받음(풀지 않음)
  git -C "$1" ls-tree -r HEAD | awk -F'\t' -v r="$2" '$2 ~ r {split($1,a," "); print a[3]}' | sort -u | split -l 5000 - "$RUNNER_TEMP/oid."
  for f in "$RUNNER_TEMP"/oid.*; do [ -s "$f" ] && git -C "$1" -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin < "$f"; rm -f "$f"; done
}
case "$OUT" in /*) ;; *) OUT="$PWD/$OUT" ;; esac
cd "$RUNNER_TEMP"; rm -rf c_pub c_raw
git clone -q --depth 1 --filter=blob:none --no-checkout -b gh-pages https://github.com/chrisjangdaejang-ux/jangdaejang-data.git c_pub
git clone -q --depth 1 --filter=blob:none --no-checkout -b main https://github.com/chrisjangdaejang-ux/jangdaejang-timing.git c_raw
need c_raw '^data/sgg_codes\.json$'
G="${SGG:-$(git -C c_raw show HEAD:data/sgg_codes.json | python3 -c "import json,sys; print(','.join(g for g in json.load(sys.stdin)['codes'] if g[:2] == '$SIDO'))")}"
P="(${G//,/|})"
need c_pub "^data/(index\.json|(price|price/h|rent|rent/v|rent/o|offi|villa/h|bmap|tx/[a-z]+)/$P\.json|silv/$P/.*)\$"
need c_raw "^data/(raw|villa|offi_trade|sh_trade|land_trade|nrg_trade|indu_trade|silv_trade|rent|rh_rent|offi_rent|sh_rent)/$P/20(2[3-9]|[3-9][0-9])[0-9]{2}\.tsv\.gz\$"
echo "공개 자료 $(git -C c_pub rev-parse HEAD) · 원자료 $(git -C c_raw rev-parse HEAD)"
python3 "$GITHUB_WORKSPACE/engine/scripts/trade_where.py" "git:$PWD/c_pub@HEAD:data" "git:$PWD/c_raw@HEAD:data" --tx https://jipyebo-ai.chrisjangdaejang.workers.dev --sgg "$G" --jobs 4 --json "$OUT"
PUB=$(git -C c_pub rev-parse HEAD) RAW=$(git -C c_raw rev-parse HEAD) python3 - "$OUT" <<'P'
import json, os, sys
d = json.load(open(sys.argv[1], encoding='utf-8')); d['pub_sha'], d['raw_sha'] = os.environ['PUB'], os.environ['RAW']
json.dump(d, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
P
