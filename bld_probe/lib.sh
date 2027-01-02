# 몫마다 함께 쓰는 것(비밀값 없음, 공개 저장소만)
set -euo pipefail
calc(){ local s=$1; shift; git init -q calc; git -C calc fetch -q --depth 1 https://github.com/chrisjangdaejang-ux/jangdaejang-calc.git "$s"; git -C calc checkout -q FETCH_HEAD -- "$@"; }
_part(){ local d=$1 url=$2 s=$3; git init -q $d; git -C $d remote add origin $url; git -C $d config remote.origin.promisor true; git -C $d config remote.origin.partialclonefilter blob:none; git -C $d fetch -q --depth 1 --filter=blob:none origin "$s"; }
# 파일을 하나씩 받으면 몇 분이 걸려, 필요한 것을 먼저 한꺼번에 받고 꺼냄
pub(){ local s=$1; shift; _part pub https://github.com/chrisjangdaejang-ux/jangdaejang-data.git "$s"; git -C pub ls-tree -r "$s" -- "$@" | awk '{print $3}' | sort -u > pub.oid
  split -l 4000 pub.oid pub.oid.; for f in pub.oid.*; do git -C pub -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin < $f; rm $f; done; rm pub.oid; git -C pub checkout -q "$s" -- "$@"; }
timing(){ _part timing https://github.com/chrisjangdaejang-ux/jangdaejang-timing.git "$1"; }
