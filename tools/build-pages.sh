#!/bin/bash
# site/ → _site/ (GitHub Pages용). index.html 앞뒤에 문서 뼈대(doctype, charset, viewport)를 붙인다.
# site/index.html 자체는 뼈대 없이 둔다 (Claude Artifact로 올릴 때 Artifact가 뼈대를 붙이므로).
set -e; cd "$(dirname "$0")/.."
rm -rf _site && mkdir _site
cp site/themes.json _site/
{ printf '<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>\n'
  cat site/index.html
  printf '\n</body></html>\n'; } > _site/index.html
touch _site/.nojekyll
echo "pages: _site/"
