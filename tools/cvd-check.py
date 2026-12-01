#!/usr/bin/env python3
"""색각 이상 시뮬레이션 검사.

사용: python3 tools/cvd-check.py themes/파일.yaml [...]
      python3 tools/cvd-check.py --simulate deutan themes/원본.yaml   (시뮬레이션한 색을 yaml로 출력)

- 시뮬레이션: Machado, Oliveira, Fernandes (2009) 행렬, 심도 1.0 (적색맹 protan / 녹색맹 deutan / 청색맹 tritan)
- 색 차이: CIEDE2000 (ΔE). 대략 10 이상이면 한눈에 다른 색, 5 아래면 헷갈린다
- 대비: WCAG 대비비 (배경 기준)
"""
import math, re, sys

M = {
    "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "tritan": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}
NAMES = {"normal": "정상", "protan": "적색맹", "deutan": "녹색맹", "tritan": "청색맹"}
CHROMA = ["red", "green", "yellow", "blue", "magenta", "cyan"]
# 터미널에서 특히 구분돼야 하는 짝 (diff 추가/삭제, 성공/실패/경고 등)
KEY_PAIRS = [("red", "green"), ("red", "yellow"), ("green", "yellow"), ("blue", "magenta"), ("green", "cyan"), ("blue", "cyan")]


def hex2rgb(h): return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
def rgb2hex(c): return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02x}" for v in c)
def lin(v): return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
def gam(v): v = max(0, min(1, v)); return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def simulate(h, kind):
    if kind == "normal": return h
    c = [lin(v) for v in hex2rgb(h)]
    m = M[kind]
    return rgb2hex([gam(sum(m[i][j] * c[j] for j in range(3))) for i in range(3)])


def lum(h):
    r, g, b = [lin(v) for v in hex2rgb(h)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True)
    return (x + 0.05) / (y + 0.05)


def lab(h):
    r, g, b = [lin(v) for v in hex2rgb(h)]
    X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    Y = (0.2126 * r + 0.7152 * g + 0.0722 * b)
    Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116
    fx, fy, fz = f(X), f(Y), f(Z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def de2000(h1, h2):
    L1, a1, b1 = lab(h1); L2, a2, b2 = lab(h2)
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cb = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dL, dC = L2 - L1, C2p - C1p
    dh = h2p - h1p
    if C1p * C2p == 0: dh = 0
    elif dh > 180: dh -= 360
    elif dh < -180: dh += 360
    dH = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh / 2))
    Lb, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0: hb = h1p + h2p
    elif abs(h1p - h2p) <= 180: hb = (h1p + h2p) / 2
    else: hb = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hb - 30)) + 0.24 * math.cos(math.radians(2 * hb))
         + 0.32 * math.cos(math.radians(3 * hb + 6)) - 0.20 * math.cos(math.radians(4 * hb - 63)))
    dt = 30 * math.exp(-((hb - 275) / 25) ** 2)
    Rc = 2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lb - 50) ** 2 / math.sqrt(20 + (Lb - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cbp, 1 + 0.015 * Cbp * T
    Rt = -math.sin(math.radians(2 * dt)) * Rc
    return math.sqrt((dL / Sl) ** 2 + (dC / Sc) ** 2 + (dH / Sh) ** 2 + Rt * (dC / Sc) * (dH / Sh))


def load(path):
    s = open(path).read()
    g = lambda k: re.search(rf'^{k}:\s*"(#\w+)"', s, re.M).group(1)
    sec = lambda n: dict(re.findall(r'(\w+):\s*"(#\w+)"', re.search(rf'^  {n}:\n((?:    .+\n?)+)', s, re.M).group(1)))
    return s, dict(bg=g("background"), fg=g("foreground"), accent=g("accent"), cursor=g("cursor"),
                   normal=sec("normal"), bright=sec("bright"))


def check(path):
    _, t = load(path)
    bg, n = t["bg"], t["normal"]
    print(f"\n== {path}  (bg {bg})")
    worst = {}
    for kind in ["normal", "protan", "deutan", "tritan"]:
        sn = {k: simulate(v, kind) for k, v in n.items()}
        sbg = simulate(bg, kind)
        pairs = [(a, b, de2000(sn[a], sn[b])) for i, a in enumerate(CHROMA) for b in CHROMA[i + 1:]]
        pairs.sort(key=lambda x: x[2])
        key = sorted([(a, b, de2000(sn[a], sn[b])) for a, b in KEY_PAIRS], key=lambda x: x[2])
        low = min(contrast(sn[k], sbg) for k in CHROMA)
        print(f"  {NAMES[kind]:<4} 최소 ΔE {pairs[0][2]:5.1f} ({pairs[0][0]}/{pairs[0][1]})  "
              f"핵심 짝 최소 {key[0][2]:5.1f} ({key[0][0]}/{key[0][1]})  red/green {de2000(sn['red'], sn['green']):5.1f}  최저 대비 {low:.2f}")
        worst[kind] = (pairs[0][2], key[0][2])
    fgc = contrast(t["fg"], bg)
    print(f"  글자 대비 {fgc:.1f}  normal: " + " ".join(f"{k} {contrast(v, bg):.1f}" for k, v in n.items()))
    print(f"  bright: " + " ".join(f"{k} {contrast(v, bg):.1f}" for k, v in t["bright"].items()))
    return worst


def simulate_file(kind, path):
    s, _ = load(path)
    return re.sub(r'"(#[0-9a-fA-F]{6})"', lambda m: f'"{simulate(m.group(1), kind)}"', s)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--simulate"]:
        sys.stdout.write(simulate_file(a[1], a[2]))
    else:
        for p in a: check(p)
