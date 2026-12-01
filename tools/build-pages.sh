#!/bin/bash
# site/ → _site/ (GitHub Pages용). index.html 앞뒤에 문서 뼈대(doctype, charset, viewport)와 SEO 태그를 붙인다.
# site/index.html 자체는 뼈대 없이 둔다 (Claude Artifact로 올릴 때 Artifact가 뼈대를 붙이므로).
# SEO(tools/seo.py): <title>·설명·OG·JSON-LD를 head에 넣고, 크롤러용 정적 테마 목록을 "불러오는 중" 자리에 넣는다 (JS가 뜨면 카드로 바뀜).
# 데일리 페이지: 같은 index.html에 window.MTT_DAILY = true 를 앞에 붙여 _site/daily/에 만든다.
# site/daily.json이 있어야 한다 (build-daily-json.py + apple-terminal.swift가 만듦, 커밋 안 함)
set -e; cd "$(dirname "$0")/.."
rm -rf _site && mkdir -p _site/daily
cp site/themes.json _site/
cp site/og.png _site/
cp -R site/apple _site/apple   # macOS 터미널 파일 (받을 때만 가져옴)
[ -d site/daily-apple ] && cp -R site/daily-apple _site/daily/apple || mkdir -p _site/daily/apple
[ -f site/daily.json ] && cp site/daily.json _site/daily/ || echo '[]' > _site/daily/daily.json
python3 tools/seo.py sitemap > _site/sitemap.xml

page() {  # $1 = main|daily, $2 = 출력 파일, $3 = body 앞에 붙일 것
  python3 - "$1" "$2" "$3" <<'PY'
import subprocess, sys
kind, out, pre = sys.argv[1:4]
seo = lambda *a: subprocess.run(["python3", "tools/seo.py", *a], check=True, capture_output=True, text=True).stdout
body = open("site/index.html").read()
title = body[body.index("<title>"):body.index("</title>") + 8]
body = body.replace(title, "", 1)   # 페이지별 title은 head에 넣는다
ph = '<p class="note">테마를 불러오는 중…</p>'
assert ph in body, "site/index.html의 '불러오는 중' 자리를 못 찾음"
body = body.replace(ph, seo("list", kind), 1)
head = ('<!doctype html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">' + seo("head", kind) + '</head><body>')
open(out, "w").write(head + pre + body + "\n</body></html>\n")
PY
}
page main _site/index.html ""
page daily _site/daily/index.html '<script>window.MTT_DAILY = true</script>'
touch _site/.nojekyll
echo "pages: _site/ (daily $(python3 -c 'import json;print(len(json.load(open("_site/daily/daily.json"))))'))"
