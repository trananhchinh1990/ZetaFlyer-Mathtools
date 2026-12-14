#!/usr/bin/env python3
"""luoi_tamgiac.py — [07j] LƯỚI MẮT CÁO của vật thể "đáy tròn x²+y²=1, thiết diện ⟂ Ox là tam giác" (2B FIG016, Ví dụ 11).
Công cụ cho hình G0 có lưới/gạch dày mà khung.py chưa đo được (QUY_TAC G0.13). KHÔNG nhận diện lưới: dựng lưới từ MÔ HÌNH 3D rồi
KHỚP mô hình vào mực gốc bằng bình phương tối thiểu (khoảng cách tới mực, cắt ở 3 px), in độ lệch từng nhóm nét.

Điểm 3D (x, y, z): X = c + x·e1 + y·e2 + z·e3 (ảnh song song; e3 thẳng đứng). Thiết diện tại x: tam giác đỉnh A = (x, 0, k·s),
chân P± = (x, ±s, 0), s = √(1−x²) (k = √3: tam giác đều). Nét của hình = ảnh của:
  cạnh bên A P± (họ song song hướng ±e2 − k·e3), dây đáy P+P− (∥ e2), cung đỉnh A(x), elip đáy.
Viền ngoài = hai cạnh bên tiếp xúc elip đáy + cung đỉnh giữa hai chân (`vien_ngoai`, máy tính, không đo tay).

  khop(png, p0, ns=23, nc=24, fs=.5, fc=.5, k=√3) -> dict tham số {c, e1, e2, h, fs, fc, lech: {sides, chords, rim, arch}}
  lenh(p, ...) -> {'sides': [(a,b)], 'chords': [(a,b)], 'arch': fn, 'ellipse': fn, 'vien': (xL, xR)}   (tọa độ px gốc, y xuống)
Mẫu dùng: sgk_2B_g0.py FIG016. Đo độ khớp bản vẽ: chonghinh_do.py."""
import math, numpy as np


def _X(p):
    c = np.array(p[0:2], float); e1 = np.array(p[2:4], float); e2 = np.array(p[4:6], float); e3 = np.array([0.0, -p[6]])
    return lambda x, y, z: c + x * e1 + y * e2 + z * e3, e1, e2, e3


def lenh(p, ns=23, nc=24, fs=0.5, fc=0.5, k=math.sqrt(3)):
    X, e1, e2, e3 = _X(p); sq = lambda x: math.sqrt(max(0.0, 1 - x * x))
    sides, chords = [], []
    for i in range(ns):
        x = -1 + (i + fs) * 2 / ns
        if abs(x) >= 0.999: continue
        A = X(x, 0, k * sq(x)); sides += [(A, X(x, sq(x), 0)), (A, X(x, -sq(x), 0))]
    for i in range(nc):
        x = -1 + (i + fc) * 2 / nc
        if abs(x) >= 0.999: continue
        chords.append((X(x, sq(x), 0), X(x, -sq(x), 0)))
    dm, dp = -e2 - k * e3, e2 - k * e3
    xs = np.linspace(-0.999, 0.999, 4001)
    xint = lambda x, sg, d: (lambda P: P[0] + (100.0 - P[1]) * d[0] / d[1])(X(x, sg * sq(x), 0))
    xL = float(xs[int(np.argmin([xint(x, -1, dm) for x in xs]))]); xR = float(xs[int(np.argmax([xint(x, 1, dp) for x in xs]))])
    arch = lambda a, b, n=160: [X(x, 0, k * sq(x)) for x in np.linspace(a, b, n)]
    el = lambda a, b, n=200: [X(math.cos(t), math.sin(t), 0) for t in np.linspace(a, b, n)]
    return dict(sides=sides, chords=chords, arch=arch, ellipse=el, vien=(xL, xR), X=X, sq=sq, k=k)


def khop(png, p0, ns=23, nc=24, fs=0.5, fc=0.5, k=math.sqrt(3), lan=3):
    """khớp (c, e1, e2, độ cao e3) + hai pha lưới vào mực gốc; p0 = [cx, cy, e1x, e1y, e2x, e2y, h] ước lượng đầu (đo từ elip đáy, trục)"""
    from PIL import Image
    from scipy import ndimage, optimize
    g = np.asarray(Image.open(png).convert('L'), float); ink = g < 175; dt = ndimage.distance_transform_edt(~ink)
    H, W = g.shape; sq = lambda x: math.sqrt(max(0.0, 1 - x * x))

    def samp(pts):
        pts = np.asarray(pts); return np.minimum(ndimage.map_coordinates(dt, [pts[:, 1], pts[:, 0]], order=1, mode='nearest'), 3.0)

    def nhom(q):
        X, *_ = _X(q[:7]); S, C, R, A = [], [], [], []
        for i in range(-1, ns + 2):
            x = -1 + (i + q[7]) * 2 / ns
            if abs(x) >= 0.97: continue
            a = X(x, 0, k * sq(x))
            for P in (X(x, sq(x), 0), X(x, -sq(x), 0)):
                S += [a + (P - a) * t for t in np.linspace(0.08, 0.92, 25) if 0.18 * W <= (a + (P - a) * t)[0] < 0.60 * W]
        for i in range(-1, nc + 2):
            x = -1 + (i + q[8]) * 2 / nc
            if abs(x) >= 0.97: continue
            a, b = X(x, sq(x), 0), X(x, -sq(x), 0); C += [b + (a - b) * t for t in np.linspace(0.1, 0.9, 30)]
        R = [X(math.cos(t), math.sin(t), 0) for t in np.linspace(math.pi * 1.12, math.pi * 1.88, 60)]
        A = [X(x, 0, k * sq(x)) for x in np.linspace(-0.55, 0.55, 50)]
        return [np.array(v) for v in (S, C, R, A)]

    def loss(q):
        S, C, R, A = nhom(q); return samp(S).mean() + samp(C).mean() + 1.5 * samp(R).mean() + 1.5 * samp(A).mean()
    best = None
    for st in ([*p0, fs, fc], [*p0, fs + .2, fc + .3], [*p0, fs - .2, fc - .3]):
        r = optimize.minimize(loss, st, method='Nelder-Mead', options=dict(xatol=0.01, fatol=1e-6, maxiter=8000))
        if best is None or r.fun < best.fun: best = r
    q = [float(v) for v in best.x]; S, C, R, A = nhom(q)
    lech = {n: round(float(samp(v).mean()), 2) for n, v in zip(('sides', 'chords', 'rim', 'arch'), (S, C, R, A))}
    return dict(p=q[:7], fs=q[7], fc=q[8], lech=lech)
