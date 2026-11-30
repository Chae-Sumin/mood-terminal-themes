#!/bin/bash
# site/ → _site/ (GitHub Pages용). index.html 앞뒤에 문서 뼈대(doctype, charset, viewport)를 붙인다.
# site/index.html 자체는 뼈대 없이 둔다 (Claude Artifact로 올릴 때 Artifact가 뼈대를 붙이므로).
# 데일리 페이지: 같은 index.html에 window.MTT_DAILY = true 를 앞에 붙여 _site/daily/에 만든다.
# site/daily.json이 있어야 한다 (build-daily-json.py + apple-terminal.swift가 만듦, 커밋 안 함)
set -e; cd "$(dirname "$0")/.."
rm -rf _site && mkdir -p _site/daily
cp site/themes.json _site/
[ -f site/daily.json ] && cp site/daily.json _site/daily/ || echo '[]' > _site/daily/daily.json
HEAD='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>'
{ echo "$HEAD"; cat site/index.html; printf '\n</body></html>\n'; } > _site/index.html
{ echo "$HEAD"; echo '<script>window.MTT_DAILY = true</script>'; cat site/index.html; printf '\n</body></html>\n'; } > _site/daily/index.html
touch _site/.nojekyll
echo "pages: _site/ (daily $(python3 -c 'import json;print(len(json.load(open("_site/daily/daily.json"))))'))"
