#!/usr/bin/env python3
"""thanhphan.py — [07f] CHỈ RÕ THÀNH PHẦN tại một chỗ trên hình: nét nào, của điểm nào, gốc có gì.

Vấn đề: thông báo cửa chặn (cham, soi, cautruc) chỉ cho TỌA ĐỘ, model phải tự đoán "hai nét nào". Công cụ này in sẵn:
  - các nét BẢN VẼ đi qua đĩa quanh điểm: số nét, kiểu (liền/đứt, dày), hai đầu mút + TÊN ĐIỂM MÔ HÌNH gần nhất (≤ 4 px)
    -> đọc thẳng được "nét O–Q1 (đứt) và nét Q0–Q1 (liền) cách nhau 6,4 px";
  - mặt cắt mực GỐC theo pháp tuyến (dải mực: tâm, bề dày) -> gốc có 1 hay 2 nét ở đó, cách nhau bao nhiêu;
  - ảnh F_thanhphan.png: gốc xám, mỗi nét bản vẽ một màu + số, tên điểm mô hình, vòng tròn ở các điểm hỏi.
[07g] Có thêm dòng "gốc đường k liền/đứt …" (duong.py) — đường gốc qua chỗ đó, để ghép với nét bản vẽ.
Không có điểm: lấy mọi tọa độ "tại (x, y)" trong lần chạy g0 gần nhất (QA/figflow/work/F/F_g0.txt nếu có) — hoặc chép tay.

    python3 tools/thanhphan.py GOI FIG011 774,57 337,212
    python3 tools/thanhphan.py GOI FIG011 --loi "…dán dòng lỗi…"
"""
import json, math, re, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cham


def _ten(mo, p, r=4.0):
    best = min(((math.dist(v['px'], p), k) for k, v in mo.get('diem', {}).items()), default=(1e9, None))
    return best[1] if best[0] <= r else f'({p[0]:.0f};{p[1]:.0f})'


def _kieu(tex, k):
    m = list(re.finditer(r'\\draw\[((?:[^\[\]]|\[[^\]]*\])*)\]', tex))[k].group(1)
    dut = 'dash' in m or 'mdb phu' in m
    return ('đứt' if dut else 'liền') + (' trục' if 'truc' in m or 'Stealth' in m else '')


def mat_cat(ink, p, goc, w=12):
    """dải mực gốc dọc pháp tuyến của hướng `goc` (độ) qua p: list (khoảng cách tâm dải tới p, bề dày)"""
    H, W = ink.shape; th = math.radians(goc + 90); nx, ny = math.cos(th), math.sin(th)
    t = np.arange(-w, w + .01, .5)
    v = [ink[int(round(p[1] + ny * u)), int(round(p[0] + nx * u))] > .35 if 0 <= p[1] + ny * u < H - .5 and 0 <= p[0] + nx * u < W - .5 else False for u in t]
    runs, cur = [], None
    for u, b in zip(t, v):
        if b and cur is None: cur = [u, u]
        elif b: cur[1] = u
        elif cur is not None: runs.append(cur); cur = None
    if cur is not None: runs.append(cur)
    return [((a + b) / 2, b - a + .5) for a, b in runs]


def chay(pkg, f, diem, R=10.0):
    pkg = pathlib.Path(pkg); wd = pkg / 'QA' / 'figflow' / 'work' / f
    tex = (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8') if (pkg / 'fig' / f'{f}.tex').exists() else None
    if tex is None:
        c = sorted(wd.glob('*.tex')); tex = c[-1].read_text(encoding='utf-8') if c else ''
    mp = json.loads((wd / f'{f}_cautruc.json').read_text(encoding='utf-8'))['map']
    mo = json.loads((wd / f'{f}_mohinh.json').read_text(encoding='utf-8')) if (wd / f'{f}_mohinh.json').exists() else {}
    png = pkg / 'media' / 'fig' / f'{f}.png'
    g = np.asarray(Image.open(png).convert('L'), float); ink = np.clip((160 - g) / 160, 0, 1)
    sg = cham._segs(tex, mp)
    import duong; _L, _D = duong.do(np.asarray(Image.open(png).convert('RGB')))   # [07g] đường gốc (liền/đứt) đo trên lớp nét
    net = {}
    for k, i, a, b, lw in sg: net.setdefault(k, []).append((a, b))
    out = []
    for p in diem:
        out.append(f'== tại ({p[0]:.0f}, {p[1]:.0f})')
        gan = sorted({k for k, i, a, b, lw in sg if cham._dss(a, b, p, p) <= R})
        hu = []
        for k in gan:
            ab = net[k]; A, B = ab[0][0], ab[-1][1]
            seg = min(ab, key=lambda s: cham._dss(s[0], s[1], p, p)); d = cham._dss(seg[0], seg[1], p, p)
            ang = math.degrees(math.atan2(seg[1][1] - seg[0][1], seg[1][0] - seg[0][0])) % 180; hu.append(ang)
            out.append(f'  bản vẽ nét #{k} {_kieu(tex, k):9s} {_ten(mo, A)} → {_ten(mo, B)} · cách điểm {d:.1f} px · hướng {ang:.0f}°')
        for ln in duong.bang(_L, _D, p, R).splitlines()[1:]: out.append('  gốc ' + ln.strip())
        if hu:
            for s, w in mat_cat(ink, p, float(np.median(hu))):
                out.append(f'  gốc: dải mực lệch {s:+.1f} px theo pháp tuyến, dày {w:.1f} px')
    # ảnh
    im = Image.open(png).convert('L').point(lambda x: 140 + x * 115 // 255).convert('RGB'); S = 2
    im = im.resize((im.width * S, im.height * S)); dr = ImageDraw.Draw(im)
    pal = [(220, 40, 40), (30, 110, 220), (20, 150, 60), (200, 120, 0), (150, 40, 180), (0, 150, 160), (120, 80, 40)]
    for k, ab in net.items():
        c = pal[k % len(pal)]
        for a, b in ab: dr.line([a[0] * S, a[1] * S, b[0] * S, b[1] * S], fill=c, width=1)
        mid = ab[len(ab) // 2][0]; dr.text((mid[0] * S + 3, mid[1] * S + 3), f'#{k}', fill=c)
    for n, v in mo.get('diem', {}).items():
        x, y = v['px']; dr.ellipse([x * S - 2, y * S - 2, x * S + 2, y * S + 2], fill=(0, 0, 0)); dr.text((x * S + 4, y * S - 12), n, fill=(0, 0, 0))
    for p in diem: dr.ellipse([(p[0] - R) * S, (p[1] - R) * S, (p[0] + R) * S, (p[1] + R) * S], outline=(255, 0, 255), width=2)
    wd.mkdir(parents=True, exist_ok=True); im.save(wd / f'{f}_thanhphan.png')
    out.append(f'-> {wd / (f + "_thanhphan.png")}')
    return '\n'.join(out)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(1)
    pkg, f, rest = a[0], a[1], a[2:]
    if rest[:1] == ['--loi']: diem = [(float(x), float(y)) for x, y in re.findall(r'tại \((-?[\d.]+), (-?[\d.]+)\)', ' '.join(rest[1:]))]
    else: diem = [tuple(map(float, s.split(','))) for s in rest]
    print(chay(pkg, f, diem))
