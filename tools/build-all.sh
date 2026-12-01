#!/bin/bash
# yaml 수정·추가 후 실행: 공유 페이지 데이터, 미리보기, Orca 플러그인을 모두 다시 만든다
set -e; cd "$(dirname "$0")/.."
python3 tools/build-themes-json.py
(cd site && swift ../tools/apple-terminal.swift themes.json apple)
python3 tools/build-daily-json.py && (cd site && swift ../tools/apple-terminal.swift daily.json daily-apple)   # 확인용, 커밋 안 함
python3 tools/make-preview.py
node tools/build-orca-plugin.js
orca plugin validate orca-plugin/mood-terminal-themes --json | grep -q '"valid": true' && echo "orca plugin valid"
