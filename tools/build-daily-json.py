# daily/YYYY-MM-DD.yaml + daily/YYYY-MM-DD.json → site/daily.json (최근 날짜가 먼저)
# site/daily.json은 커밋하지 않는다. GitHub Actions(macOS)가 만들고 apple-terminal.swift로 .terminal을 붙인다
import re, json, os, glob, datetime
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WD = "월화수목금토일"
out = []
for mp in sorted(glob.glob(f"{root}/daily/*.json"), reverse=True):
    m = json.load(open(mp)); date = m["date"]
    s = open(mp[:-5] + ".yaml").read()
    g = lambda k: re.search(rf'^{k}:\s*"(#\w+)"', s, re.M).group(1)
    sec = lambda n: dict(re.findall(r'(\w+):\s*"(#\w+)"', re.search(rf'^  {n}:\n((?:    .+\n?)+)', s, re.M).group(1)))
    d = datetime.date.fromisoformat(date)
    mood = f"{d.month}월 {d.day}일 ({WD[d.weekday()]}) · {m['weather']} {round(m['tmin'])}° / {round(m['tmax'])}°"
    out.append(dict(slug=f"daily-{date}", date=date, name=re.search(r'^name:\s*(.+)', s, re.M).group(1).strip(),
        mood=mood, desc=m["desc"], weather=m, bg=g('background'), fg=g('foreground'), accent=g('accent'), cursor=g('cursor'),
        details=re.search(r'^details:\s*(\w+)', s, re.M).group(1), normal=sec('normal'), bright=sec('bright'), warp=s))
json.dump(out, open(f"{root}/site/daily.json", "w"), ensure_ascii=False)
print(len(out), "daily themes")
