# 사용법: python3 tools/make-preview.py  (themes/*.yaml로 루트에 preview.html 생성)
import re,glob,html,os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out=['<!doctype html><meta charset=utf-8><title>터미널 테마 미리보기</title><style>body{background:#222;font-family:Menlo,monospace;padding:20px;display:flex;flex-wrap:wrap;gap:24px}.t{padding:18px 22px;border-radius:10px;min-width:420px}.r{display:flex;align-items:center;gap:10px;margin:3px 0}.sw{width:46px;height:18px;border-radius:3px}h2{margin:0 0 10px;font-size:16px}h3{margin:12px 0 4px;font-size:13px;opacity:.7}</style>']
for f in sorted(glob.glob('themes/*.yaml')):
    s=open(f).read()
    g=lambda k:re.search(rf'^{k}:\s*"(#\w+)"',s,re.M).group(1)
    name=re.search(r'^name:\s*(.+)',s,re.M).group(1)
    bg,fg=g('background'),g('foreground')
    out.append(f'<div class=t style="background:{bg};color:{fg}"><h2>{html.escape(name)} <small>bg {bg} / fg {fg}</small></h2>')
    for k in ('accent','cursor'):
        c=g(k); out.append(f'<div class=r><div class=sw style="background:{c}"></div><span style="color:{c}">{k:8} {c}</span> sample text</div>')
    for sec in ('normal','bright'):
        block=re.search(rf'^  {sec}:\n((?:    .+\n?)+)',s,re.M).group(1)
        out.append(f'<h3>[{sec}]</h3>')
        for n,c in re.findall(r'(\w+):\s*"(#\w+)"',block):
            out.append(f'<div class=r><div class=sw style="background:{c}"></div><span style="color:{c}">{n:8} {c} &nbsp;The quick brown fox</span></div>')
    out.append('</div>')
open('preview.html','w').write('\n'.join(out))
