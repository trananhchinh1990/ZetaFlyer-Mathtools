"""Đo nét gốc chính xác (máy): nắn đoạn thẳng gần đúng về ĐƯỜNG TÂM mực, giao hai đường -> đỉnh.
canh(img, p, q): lấy mẫu dọc p->q, mỗi mẫu tìm trọng tâm mực theo pháp tuyến trong dải ±band px, khớp bình phương tối thiểu.
Trả (điểm, vectơ đơn vị, độ lệch chuẩn px, bề dày px)."""
import math
import numpy as np
from PIL import Image

_cache = {}


def anh(path, nguong=160):
    if path not in _cache:
        g = np.asarray(Image.open(path).convert('L'), float)
        _cache[path] = np.clip((nguong - g) / nguong, 0, 1)
    return _cache[path]


def _canh_cu(ink, p, q, band=6, bo=0.12, n=120, toi_thieu=0.8):
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); u = d / L; nv = np.array([-u[1], u[0]])
    pts, ws = [], []
    H, W = ink.shape
    for t in np.linspace(bo, 1 - bo, n):
        c = p + d * t; off = np.arange(-band, band + 1)
        xy = c[None] + off[:, None] * nv[None]
        xi, yi = np.round(xy[:, 0]).astype(int), np.round(xy[:, 1]).astype(int)
        ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        v = np.zeros(len(off)); v[ok] = ink[yi[ok], xi[ok]]
        if v.sum() < toi_thieu: continue
        pts.append(c + nv * (off * v).sum() / v.sum()); ws.append(v.sum())
    if len(pts) < 2: raise ValueError(f'canh {tuple(p)}->{tuple(q)}: dải ±{band}px không đủ mực (< 2 mẫu)')   # [12g]
    P = np.array(pts); c0 = P.mean(0); _, _, vt = np.linalg.svd(P - c0); u2 = vt[0]
    r = (P - c0) @ np.array([-u2[1], u2[0]])
    return c0, u2 if u2 @ u > 0 else -u2, float(r.std()), float(np.median(ws))


def canh(ink, p, q, band=6, bo=0.12, n=120, toi_thieu=0.8, cum=None):
    """[12i] mỗi mẫu lấy CỤM mực gần đường p->q nhất (không trộn nét khác trong dải), ngưỡng mẫu tương đối
    (ảnh nhỏ/nét xám: mực mỗi mẫu ~0,3), khớp SVD rồi bỏ mẫu lệch > max(1,5; 2,5σ) và khớp lại.
    cum=None (mặc định): đo kiểu cũ; chỉ khi hướng đo lệch hướng p->q > 5° (dải lẫn nét khác, vd. FIG067 ảnh 176 px) mới đo lại theo cụm.
    cum=False: luôn kiểu cũ · cum=True: luôn theo cụm."""
    if cum is not True:
        try:
            r_ = _canh_cu(ink, p, q, band, bo, n, toi_thieu); u0 = (np.array(q, float) - np.array(p, float)); u0 = u0 / np.linalg.norm(u0)
            if cum is False or abs(float(r_[1] @ u0)) >= math.cos(math.radians(5)): return r_
        except ValueError:
            if cum is False: raise
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); u = d / L; nv = np.array([-u[1], u[0]])
    H, W = ink.shape; off = np.arange(-band, band + 1); mau = []
    for t in np.linspace(bo, 1 - bo, n):
        c = p + d * t
        xy = c[None] + off[:, None] * nv[None]
        xi, yi = np.round(xy[:, 0]).astype(int), np.round(xy[:, 1]).astype(int)
        ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        v = np.zeros(len(off)); v[ok] = ink[yi[ok], xi[ok]]
        co = v > 0.05; cum = []; k = 0
        while k < len(v):                                   # các cụm mực liền nhau theo pháp tuyến
            if co[k]:
                e = k
                while e + 1 < len(v) and co[e + 1]: e += 1
                w_ = v[k:e + 1]; cum.append(((off[k:e + 1] * w_).sum() / w_.sum(), w_.sum())); k = e + 1
            else: k += 1
        if cum: o_, s_ = min(cum, key=lambda z: abs(z[0])); mau.append((c + nv * o_, s_))
    if not mau: raise ValueError(f'canh {tuple(p)}->{tuple(q)}: dải ±{band}px không có mực')
    nguong = min(toi_thieu, 0.5 * float(np.median([s_ for _, s_ in mau])))
    pts = [c for c, s_ in mau if s_ >= nguong]; ws = [s_ for _, s_ in mau if s_ >= nguong]
    if len(pts) < 2: raise ValueError(f'canh {tuple(p)}->{tuple(q)}: dải ±{band}px không đủ mực (< 2 mẫu)')   # [12g]
    P = np.array(pts); Wt = np.array(ws)
    for _ in range(2):
        c0 = P.mean(0); _, _, vt = np.linalg.svd(P - c0); u2 = vt[0]
        r = (P - c0) @ np.array([-u2[1], u2[0]])
        giu = np.abs(r) <= max(1.5, 2.5 * r.std())
        if giu.all() or giu.sum() < max(2, 0.5 * len(P)): break
        P, Wt = P[giu], Wt[giu]
    return c0, u2 if u2 @ u > 0 else -u2, float(r.std()), float(np.median(Wt))


def giao(l1, l2):
    (p, u), (q, v) = l1[:2], l2[:2]
    A = np.array([u, -v]).T; t = np.linalg.solve(A, q - p)
    return tuple(np.round(p + u * t[0], 2))


def cham_mau(path, dk=lambda r, g, b: (r > 150) & (g < 110) & (b < 110), nho=4):
    """tâm các chấm màu (vd. chấm đỏ) — trả list (x, y, diện tích)"""
    from scipy import ndimage
    a = np.asarray(Image.open(path).convert('RGB'), int); m = dk(a[..., 0], a[..., 1], a[..., 2])
    lb, n = ndimage.label(m); out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lb == i)
        if len(xs) >= nho: out.append((round(xs.mean(), 1), round(ys.mean(), 1), len(xs)))
    return out


def hop_hop(dinh, chi):
    """khớp hình hộp (affine): dinh {tên: (x, y)}, chi {tên: (i, j, k)} -> gốc, e1, e2, e3 ảnh (bình phương tối thiểu) + lệch từng đỉnh"""
    ten = list(dinh); A = np.array([[1, *chi[t]] for t in ten], float); B = np.array([dinh[t] for t in ten], float)
    S = np.linalg.lstsq(A, B, rcond=None)[0]; r = A @ S - B
    return S, {t: round(float(np.hypot(*r[i])), 2) for i, t in enumerate(ten)}


def vien(mask, chon=None, dong=3, lech=0.8, buoc=2.5):
    """đường bao KÍN của miền tô (mask bool) -> spline tuần hoàn, lệch TB ≤ lech px so với biên pixel (không đổi dáng).
    chon(stats) -> True: giữ thành phần đó (mặc định: thành phần lớn nhất). Trả list điểm (x, y), điểm cuối = điểm đầu."""
    import cv2
    from scipy.interpolate import splprep, splev
    m = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((dong, dong), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    ids = [i for i in range(1, n) if (chon(st[i]) if chon else True)]
    i = max(ids, key=lambda i: st[i, 4])
    cs, _ = cv2.findContours((lb == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=len)[:, 0, :].astype(float) + 0.0            # biên pixel (tâm pixel mép)
    keep = np.r_[True, np.hypot(*np.diff(c, axis=0).T) > 1e-6]; c = c[keep]
    tck, _ = splprep([c[:, 0], c[:, 1]], s=len(c) * lech ** 2, per=1, k=3)
    L = np.hypot(*np.diff(c, axis=0).T).sum(); uu = np.linspace(0, 1, max(24, int(L / buoc)) + 1)
    X, Y = splev(uu, tck); P = [(float(x), float(y)) for x, y in zip(X, Y)]; P[-1] = P[0]
    return P


def cat_dung(poly, x):
    """các tung độ y nơi đường gấp khúc cắt đường thẳng đứng x (tăng dần)"""
    ys = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:]):
        if (x0 - x) * (x1 - x) <= 0 and x0 != x1: ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return sorted(ys)


def elip_khop(mask, c, a, b, goc=0.0, band=5, vong=3):
    """khớp elip vào MỰC gốc (mask bool) quanh elip gần đúng (tâm c, bán trục a, b, góc độ) -> (tâm, a, b, góc) theo cv2.fitEllipse"""
    import cv2
    ys, xs = np.nonzero(mask); P = np.c_[xs, ys].astype(float)
    for _ in range(vong):
        t = np.radians(goc); R = np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
        q = (P - c) @ R.T; r = np.hypot(q[:, 0] / a, q[:, 1] / b)
        sel = np.abs(r - 1) * min(a, b) < band
        (cx, cy), (w, h), g = cv2.fitEllipse(P[sel].astype(np.float32)); c = np.array([cx, cy]); a, b, goc = w / 2, h / 2, g
    return (round(float(c[0]), 2), round(float(c[1]), 2)), round(float(a), 2), round(float(b), 2), round(float(goc), 2), int(sel.sum())


def elip_vec(e):
    """(tâm, a, b, góc) -> tâm, vectơ bán trục 1, vectơ bán trục 2 (ảnh hai bán kính vuông góc)"""
    (c, a, b, g) = e[:4]; t = np.radians(g)
    return np.array(c), np.array([a * np.cos(t), a * np.sin(t)]), np.array([-b * np.sin(t), b * np.cos(t)])
