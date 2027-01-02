#!/usr/bin/env bash
# C2 국토교통부 대조: 한 종류. 인증키 DATA_GO_KR_KEY 는 마지막 단계(C2.sh run)에만 줌. 장부에는 시·군·구 코드, 달, 건수, 지문, 까닭만 남음
# 쓰는 법: C2.sh get(열쇠 없이) → C2.sh run(열쇠를 주는 단 하나의 단계). 받는 값: KIND, LEDGER(장부 경로 — 지난 장부가 있으면 그 자리에 두고 시작), MINUTES
set -euo pipefail
cd "$RUNNER_TEMP"
case "$1" in
get)
  rm -rf c2_raw; git clone -q --depth 1 --filter=blob:none --no-checkout -b main https://github.com/chrisjangdaejang-ux/jangdaejang-timing.git c2_raw
  D="$KIND"; [ "$KIND" = trade ] && D=raw
  git -C c2_raw ls-tree -r HEAD | awk -F'\t' -v r="^data/((sgg_codes|collect_status|manifest[a-z_]*)\\.json|$D/[0-9]+/[0-9]+\\.tsv\\.gz)\$" '$2 ~ r {split($1,a," "); print a[3]}' | sort -u | split -l 5000 - oid2.
  for f in oid2.*; do git -C c2_raw -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin < "$f"; rm -f "$f"; done
  git -C c2_raw remote remove origin      # 뒤 단계에서 밖과 통신하지 않게
  echo "원자료 $(git -C c2_raw rev-parse HEAD)" ;;
run)
  for s in 1 2 3; do      # 앞 단계가 남아 있으면 그날 몫을 거기서 다 쓰고, 끝났으면 부르지 않고 지나감
    left=$((MINUTES - SECONDS / 60)); [ "$left" -gt 2 ] || break
    python3 "$GITHUB_WORKSPACE/engine/scripts/molit_check.py" run "git:$PWD/c2_raw@HEAD:data" --stage $s --kind "$KIND" --ledger "$LEDGER" --minutes "$left" --jobs 4
  done
  env -u DATA_GO_KR_KEY python3 "$GITHUB_WORKSPACE/engine/scripts/molit_check.py" cause "git:$PWD/c2_raw@HEAD:data" --ledgers "$LEDGER" ;;      # 요약은 열쇠 없이
esac
