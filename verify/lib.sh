# 몫마다 함께 쓰는 것(비밀값 없음, 공개 저장소만)
set -euo pipefail
calc(){ local s=$1; shift; git init -q calc; git -C calc fetch -q --depth 1 https://github.com/chrisjangdaejang-ux/jangdaejang-calc.git "$s"; git -C calc checkout -q FETCH_HEAD -- "$@"; }
_part(){ local d=$1 url=$2 s=$3; git init -q $d; git -C $d remote add origin $url; git -C $d config remote.origin.promisor true; git -C $d config remote.origin.partialclonefilter blob:none; git -C $d fetch -q --depth 1 --filter=blob:none origin "$s"; }
pub(){ local s=$1; shift; _part pub https://github.com/chrisjangdaejang-ux/jangdaejang-data.git "$s"; git -C pub checkout -q "$s" -- "$@"; }
# timing 원자료: 파일을 풀지 않고 git show 로 필요한 것만 → timing/
timing(){ _part timing https://github.com/chrisjangdaejang-ux/jangdaejang-timing.git "$1"; }
