#!/bin/bash
# 사용법: tools/preview-theme.sh themes/<theme>.yaml
f="$1"
hex2rgb(){ h=${1#\#}; printf "%d;%d;%d" 0x${h:0:2} 0x${h:2:2} 0x${h:4:2}; }
get(){ grep -E "^$1:" "$f" | head -1 | sed -E 's/.*"(#[0-9a-fA-F]{6})".*/\1/'; }
bg=$(get background); fg=$(get foreground)
BG="\033[48;2;$(hex2rgb $bg)m"; FG="\033[38;2;$(hex2rgb $fg)m"; R="\033[0m"
echo; echo -e "${BG}${FG}  $(grep '^name:' "$f" | cut -d' ' -f2-)  (bg $bg / fg $fg)                         ${R}"
for k in accent cursor; do c=$(get $k); echo -e "${BG}  \033[38;2;$(hex2rgb $c)m██ $(printf '%-8s' $k) $c   ${FG}sample text ${R}"; done
for sec in normal bright; do
  echo -e "${BG}${FG}  [$sec]                                                    ${R}"
  awk -v s="$sec" '$1==s":"{f=1;next} /^  [a-z]+:$/{f=0} f' "$f" | while read -r line; do
    name=${line%%:*}; c=$(echo "$line" | sed -E 's/.*"(#[0-9a-fA-F]{6})".*/\1/')
    echo -e "${BG}  \033[48;2;$(hex2rgb $c)m      ${BG} \033[38;2;$(hex2rgb $c)m$(printf '%-8s' $name) $c  The quick brown fox ${R}"
  done
done; echo
