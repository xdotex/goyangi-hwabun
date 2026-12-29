#!/bin/sh
# 새 측정 주가 나왔을 때 한 번 실행한다: GenRank API에서 새 주를 받고, 다시 세고, 만들고, 검사한 뒤 배포한다.
# 어느 단계든 실패하면 거기서 멈추고, 배포된 사이트는 앞 주의 상태로 남는다.
# 사용: GENRANK_API_KEY=키 ./refresh.sh
set -eu
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
"$PY" extract.py --fetch
"$PY" build.py
"$PY" check.py
[ "${1:-}" = "--no-deploy" ] && exit 0
./deploy.sh
