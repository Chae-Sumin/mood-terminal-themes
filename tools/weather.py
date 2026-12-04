#!/usr/bin/env python3
"""데일리 테마용 오늘 날씨를 가져와 한 가지 형식의 JSON으로 출력한다. 클라우드 예약 작업이 쓴다.

순서: 기상청 단기예보(공공데이터포털) → 실패하면 Open-Meteo → 둘 다 실패하면 잠시 쉬고 다시 (최대 4번, 약 8분)
사용: python3 tools/weather.py --nx NX --ny NY --lat LAT --lon LON
  - 위치 값은 레포에 넣지 않는다 (개인 정보). 예약 작업 프롬프트에서만 넘긴다
  - 기상청은 환경 변수 KMA_API_KEY(일반 인증키, Decoding)가 필요하다. KMA_API_EP로 주소를 바꿀 수 있다
  - 키는 어떤 출력에도 나오지 않게 지운다
출력: {"source","attribution","weather","sky","precip_type","rain_hours","clear","tmin","tmax","rain_prob","precip_mm","wind_kmh","now_temp"}
실패하면 이유를 stderr에 쓰고 1로 끝난다.
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
KEY = os.environ.get("KMA_API_KEY", "")
EP = os.environ.get("KMA_API_EP", "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0").rstrip("/")
DAY = range(6, 22)   # 낮 시간(6~21시)으로 하늘·강수를 판단한다
SKY = {"1": "맑음", "3": "구름 많음", "4": "흐림"}
PTY = {"1": "비", "2": "비/눈", "3": "눈", "4": "소나기", "5": "빗방울", "6": "빗방울/눈날림", "7": "눈날림"}


def clean(s):
    s = str(s)
    for k in {KEY, urllib.parse.quote(KEY, safe=""), urllib.parse.quote_plus(KEY)}:
        if k:
            s = s.replace(k, "***")
    return s


def get(url, params):
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers={"User-Agent": "daily-theme-weather/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:   # 키 오류 등은 본문에 이유가 있다
        raise RuntimeError(f"HTTP {e.code}: " + " ".join(e.read().decode("utf-8", "replace").split())[:200]) from None


def kma_items(op, base_date, base_time, nx, ny):
    text = get(f"{EP}/{op}", dict(serviceKey=KEY, pageNo=1, numOfRows=1000, dataType="JSON",
                                  base_date=base_date, base_time=base_time, nx=nx, ny=ny))
    try:
        d = json.loads(text)
    except ValueError:   # 키 오류 등은 JSON을 달라고 해도 XML로 온다
        msg = re.search(r"<returnAuthMsg>(.*?)</returnAuthMsg>|<resultMsg>(.*?)</resultMsg>", text)
        raise RuntimeError(f"{op}: " + (next(g for g in msg.groups() if g) if msg else text[:200]))
    h = d["response"]["header"]
    if h["resultCode"] != "00":
        raise RuntimeError(f"{op}: {h['resultCode']} {h['resultMsg']}")
    return d["response"]["body"]["items"]["item"]


def mm(v):
    if not v or "없음" in v:
        return 0.0
    if "미만" in v:
        return 0.5
    n = re.findall(r"[\d.]+", v)
    return float(n[0]) if n else 0.0


def kma(a):
    if not KEY:
        raise RuntimeError("KMA_API_KEY 환경 변수가 없음")
    now = datetime.now(KST)
    today = now.strftime("%Y%m%d")
    # 02시 발표에 오늘 최저·최고가 모두 들어 있다. 02:15 전이면 전날 23시 발표를 쓴다
    bd, bt = (today, "0200") if now.hour * 60 + now.minute >= 135 else ((now - timedelta(days=1)).strftime("%Y%m%d"), "2300")
    items = [i for i in kma_items("getVilageFcst", bd, bt, a.nx, a.ny) if i["fcstDate"] == today]
    if not items:
        raise RuntimeError("getVilageFcst: 오늘 예보가 비어 있음")
    by = lambda c: [(int(i["fcstTime"][:2]), i["fcstValue"]) for i in items if i["category"] == c]
    tmp = [float(v) for _, v in by("TMP")]
    tmn, tmx = by("TMN"), by("TMX")
    sky_day = [v for h, v in by("SKY") if h in DAY]
    pty_day = [v for h, v in by("PTY") if h in DAY and v != "0"]
    sky = SKY.get(Counter(sky_day).most_common(1)[0][0], "") if sky_day else ""
    ptype = PTY.get(Counter(pty_day).most_common(1)[0][0], "") if pty_day else ""
    if ptype and len(pty_day) <= 3:
        weather = f"{sky or '흐림'}, 한때 {ptype}"
    else:
        weather = ptype or sky
    now_temp = None
    try:   # 현재 기온: 초단기실황은 매시 40분 이후에 그 시각 자료가 나온다
        nb = now - timedelta(minutes=40)
        ncst = kma_items("getUltraSrtNcst", nb.strftime("%Y%m%d"), nb.strftime("%H00"), a.nx, a.ny)
        now_temp = next((float(i["obsrValue"]) for i in ncst if i["category"] == "T1H"), None)
    except Exception as e:
        print("weather: 초단기실황 실패(무시):", clean(e), file=sys.stderr)
    return dict(source="kma", attribution="기상청 단기예보 (공공데이터포털)", weather=weather, sky=sky,
                precip_type=ptype, rain_hours=len(pty_day), clear=bool(sky_day) and set(sky_day) == {"1"} and not pty_day,
                tmin=float(tmn[0][1]) if tmn else min(tmp), tmax=float(tmx[0][1]) if tmx else max(tmp),
                rain_prob=max(int(v) for _, v in by("POP")),
                precip_mm=round(sum(mm(v) for _, v in by("PCP")) + sum(mm(v) for _, v in by("SNO")), 1),
                wind_kmh=round(max(float(v) for _, v in by("WSD")) * 3.6, 1), now_temp=now_temp)


WMO = {0: "맑음", 1: "대체로 맑음", 2: "구름 조금", 3: "흐림", 45: "안개", 48: "안개", 51: "이슬비", 53: "이슬비", 55: "이슬비",
       61: "비", 63: "비", 65: "강한 비", 66: "어는 비", 67: "어는 비", 71: "눈", 73: "눈", 75: "많은 눈", 77: "싸락눈",
       80: "소나기", 81: "소나기", 82: "강한 소나기", 85: "눈 소나기", 86: "눈 소나기", 95: "뇌우", 96: "뇌우", 99: "뇌우"}


def open_meteo(a):
    d = json.loads(get("https://api.open-meteo.com/v1/forecast", dict(
        latitude=a.lat, longitude=a.lon, timezone="Asia/Seoul", forecast_days=1,
        daily="weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,wind_speed_10m_max",
        current="temperature_2m,weather_code,cloud_cover")))
    if d.get("error"):
        raise RuntimeError("open-meteo: " + str(d.get("reason")))
    dy, cur = d["daily"], d["current"]
    code = dy["weather_code"][0]
    w = WMO.get(code, "흐림")
    rainy = code >= 51
    return dict(source="open-meteo", attribution="Open-Meteo (CC BY 4.0)", weather=w, sky="" if rainy else w,
                precip_type=w if rainy else "", rain_hours=None, clear=code == 0 and cur.get("cloud_cover", 100) < 20,
                tmin=dy["temperature_2m_min"][0], tmax=dy["temperature_2m_max"][0],
                rain_prob=dy["precipitation_probability_max"][0], precip_mm=dy["precipitation_sum"][0],
                wind_kmh=dy["wind_speed_10m_max"][0], now_temp=cur.get("temperature_2m"))


def main():
    p = argparse.ArgumentParser()
    for k in ("nx", "ny", "lat", "lon"):
        p.add_argument("--" + k, required=True)
    a = p.parse_args()
    waits = [60, 120, 300]
    for rnd in range(len(waits) + 1):
        for f in (kma, open_meteo):
            try:
                print(json.dumps(f(a), ensure_ascii=False))
                return 0
            except Exception as e:
                print(f"weather: {f.__name__} 실패 ({rnd + 1}번째):", clean(e), file=sys.stderr)
        if rnd < len(waits):
            time.sleep(waits[rnd])
    print("weather: 모든 날씨 API 실패", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
