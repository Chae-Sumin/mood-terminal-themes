#!/usr/bin/env python3
"""공유 미리보기 이미지(site/og.png, 1200x630)를 만든다. macOS + Google Chrome 필요.
테마를 크게 바꿨을 때만 다시 실행하고 결과 png를 커밋한다.  사용: python3 tools/make-og.py
"""
import html, json, os, subprocess, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PICK = ["mood-excited-neon-festival", "after-hours-lamp", "fun-jeju-tangerine", "abyssal-bioluminescence",
        "mood-joy-sunny-picnic", "fun-midnight-ramen", "cvd-signal-dark", "fun-cherry-blossom-night"]

themes = {t["slug"]: t for t in json.load(open(f"{ROOT}/site/themes.json"))}
pick = [themes[s] for s in PICK if s in themes]


def tile(t):
    n = t["normal"]
    name = html.escape(t["name"].split(" · ", 1)[-1])
    sp = lambda c, s: f'<span style="color:{n[c]}">{html.escape(s)}</span>'
    lines = [f'<span style="color:{t["accent"]}">~</span> {sp("blue", "main")} $ git status',
             sp("green", "+ added  theme.yaml"), sp("red", "- removed old.yaml"),
             f'{sp("yellow", "warn")} {sp("magenta", "feat")} {sp("cyan", "ok")}']
    sw = "".join(f'<i style="background:{n[k]}"></i>' for k in ["red", "yellow", "green", "cyan", "blue", "magenta"])
    return (f'<div class="t" style="background:{t["bg"]};color:{t["fg"]}"><b style="color:{t["accent"]}">{name}</b>'
            f'<pre>{"<br>".join(lines)}</pre><div class="sw">{sw}</div></div>')


page = f'''<!doctype html><meta charset="utf-8"><style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
body{{background:#101215;color:#eee;font-family:"Apple SD Gothic Neo",-apple-system,sans-serif;padding:46px 54px;box-sizing:border-box}}
h1{{margin:0;font-size:58px;letter-spacing:-1px}} h1 span{{color:#ff9a3c}}
p{{margin:10px 0 30px;font-size:24px;color:#a9adb5}}
.g{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}}
.t{{border-radius:12px;padding:14px 16px;height:190px;box-sizing:border-box;overflow:hidden}}
.t b{{font:600 16px Menlo,monospace}}
pre{{margin:10px 0 14px;font:15px/1.6 Menlo,monospace}}
.sw{{display:flex;gap:4px}} .sw i{{flex:1;height:7px;border-radius:3px}}
</style><h1><span>&gt;_</span> 기분 터미널 테마</h1>
<p>iTerm2 · Windows Terminal · macOS 터미널 · Warp · Ghostty · Orca 무료 색 테마</p>
<div class="g">{"".join(tile(t) for t in pick)}</div>'''

with tempfile.TemporaryDirectory() as d:
    src = os.path.join(d, "og.html"); open(src, "w").write(page)
    out = f"{ROOT}/site/og.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1200,630", f"--screenshot={out}", "file://" + src],
                   check=True, capture_output=True)
print("site/og.png")
