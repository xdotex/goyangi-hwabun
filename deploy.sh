#!/bin/sh
# docs/를 gh-pages 브랜치에 올린다. GitHub Pages가 이 브랜치를 보여 준다.
set -eu
cd "$(dirname "$0")"
main=$(git rev-parse --short HEAD)
git fetch -q origin gh-pages 2>/dev/null || true
parent=$(git rev-parse -q --verify refs/remotes/origin/gh-pages || true)
export GIT_DIR="$PWD/.git" GIT_INDEX_FILE="$PWD/.git/pages-index" GIT_WORK_TREE="$PWD/docs"
cd docs
git read-tree --empty
git add -A -f .
tree=$(git write-tree)
commit=$(git commit-tree "$tree" ${parent:+-p "$parent"} -m "사이트 배포: main $main")
git push -q origin "$commit:refs/heads/gh-pages"
echo "배포했습니다: $commit"
