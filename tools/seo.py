#!/usr/bin/env python3
"""GitHub Pages용 SEO 조각을 만든다. build-pages.sh가 호출한다.

사용: python3 tools/seo.py head main|daily   → <head> 안에 넣을 태그 (title, description, OG, JSON-LD)
      python3 tools/seo.py list main|daily   → 크롤러용 정적 테마 목록 (JS가 뜨면 카드로 바뀐다)
      python3 tools/seo.py sitemap           → sitemap.xml
"""
import html, json, os, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://chae-sumin.github.io/mood-terminal-themes/"
# 검색엔진 소유 확인 태그 (Google Search Console, 네이버 서치어드바이저). 공개돼도 괜찮은 값
VERIFY = {"google-site-verification": "d_8ZYxy254nMg2P2VQ51lD6uTjECMtq7XXo2iS95rwc",
          "naver-site-verification": "39b926c6e10f32490b76ef98511572fe202b35f3"}
TERMS = "iTerm2 · Windows Terminal · macOS 터미널 · Warp · Ghostty · Orca"

PAGES = {
    "main": dict(
        url=BASE,
        title="기분 터미널 테마 - iTerm2·Warp·Ghostty·Windows Terminal 무료 색 테마",
        desc="그날 기분에 맞춰 고르는 터미널 색 테마 모음. iTerm2, Windows Terminal, macOS 터미널, Warp, Ghostty, Orca용 파일을 무료로 받을 수 있어요. 색약을 위한 테마와 색맹 체험 테마도 있어요.",
        data="themes.json",
    ),
    "daily": dict(
        url=BASE + "daily/",
        title="데일리 터미널 테마 - 매일 서울 날씨로 만드는 색 테마",
        desc="매일 아침 서울 날씨와 기온을 보고 하나씩 만드는 터미널 색 테마. iTerm2, Windows Terminal, macOS 터미널, Warp, Ghostty, Orca용으로 받을 수 있어요.",
        data="daily.json",
    ),
}


def load(kind):
    p = os.path.join(ROOT, "site", PAGES[kind]["data"])
    try:
        return json.load(open(p))
    except FileNotFoundError:
        return []


def short(t):
    n = t["name"]
    return n.split(" · ", 1)[1] if " · " in n else n


def head(kind):
    p = PAGES[kind]
    e = lambda s: html.escape(s, quote=True)
    img = BASE + "og.png"
    themes = load(kind)
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": p["title"], "description": p["desc"], "url": p["url"], "inLanguage": "ko",
        "isPartOf": {"@type": "WebSite", "name": "기분 터미널 테마", "url": BASE},
        "license": "https://opensource.org/licenses/MIT",
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(themes), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": short(t), "description": t.get("desc", ""),
             "url": p["url"] + "#t-" + t["slug"]} for i, t in enumerate(themes[:60])]},
    }
    return "".join([
        f'<title>{e(p["title"])}</title>',
        f'<meta name="description" content="{e(p["desc"])}">',
        f'<link rel="canonical" href="{p["url"]}">',
        '<meta name="robots" content="index,follow">',
        *(f'<meta name="{k}" content="{v}">' for k, v in VERIFY.items()),
        '<meta name="theme-color" content="#14171c">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="기분 터미널 테마">',
        '<meta property="og:locale" content="ko_KR">',
        f'<meta property="og:url" content="{p["url"]}">',
        f'<meta property="og:title" content="{e(p["title"])}">',
        f'<meta property="og:description" content="{e(p["desc"])}">',
        f'<meta property="og:image" content="{img}">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="여러 가지 색의 터미널 테마 미리보기">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(p["title"])}">',
        f'<meta name="twitter:description" content="{e(p["desc"])}">',
        f'<meta name="twitter:image" content="{img}">',
        '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Crect width=%2232%22 height=%2232%22 rx=%227%22 fill=%22%2314171c%22/%3E%3Cpath d=%22M8 11l6 5-6 5%22 stroke=%22%23ff9a3c%22 stroke-width=%223%22 fill=%22none%22 stroke-linecap=%22round%22 stroke-linejoin=%22round%22/%3E%3Crect x=%2216%22 y=%2220%22 width=%228%22 height=%223%22 rx=%221.5%22 fill=%22%2370b5d9%22/%3E%3C/svg%3E">',
        '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>",
    ])


def listing(kind):
    themes = load(kind)
    if not themes:
        return '<p class="note">테마를 불러오는 중…</p>'
    e = html.escape
    items = "".join(f'<li><strong>{e(short(t))}</strong> - {e(t.get("mood", ""))}. {e(t.get("desc", ""))}</li>' for t in themes[:60])
    return (f'<div class="note"><p>테마를 불러오는 중… 아래는 테마 목록이에요. ({e(TERMS)}용 파일 제공)</p>'
            f'<ul>{items}</ul></div>')


def sitemap():
    today = date.today().isoformat()
    urls = "".join(f"<url><loc>{p['url']}</loc><lastmod>{today}</lastmod><changefreq>{'daily' if k == 'daily' else 'weekly'}</changefreq></url>"
                   for k, p in PAGES.items())
    return f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'


if __name__ == "__main__":
    cmd = sys.argv[1]
    out = {"head": lambda: head(sys.argv[2]), "list": lambda: listing(sys.argv[2]), "sitemap": sitemap}[cmd]()
    sys.stdout.write(out)
