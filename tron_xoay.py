"""tron_xoay.py — [11g] vật TRÒN XOAY trục đứng kiểu THÙNG GỖ (thân phình, đai kim loại, ván dọc, elip nền): MÁY tự đo ảnh gốc rồi vẽ
TikZ sạch kiểu SGK đúng tỉ lệ (figplan `may: {kieu: thung}` — không viết script, không đo bằng mắt).

Máy đo: viền thân (bóng vật, bỏ elip nền), nửa bề rộng theo từng hàng, các đai (hàng không phải màu gỗ ở cột giữa + độ võng đo ở hai bên),
miệng thùng, vị trí ván (cực tiểu độ sáng ngang thân), elip nền (điểm ảnh xanh -> fitEllipse), màu gỗ trái/giữa/phải, màu đai.
"""
import math
import numpy as np


def _hw(pf, ylo, yhi):
    """nửa bề rộng thân theo hàng: đa thức (biến chuẩn hóa t = (y − ylo)/(yhi − ylo)) trong [ylo; yhi], ngoài đoạn nối tiếp tuyến (không gãy)"""
    dp = np.polyder(pf); L = float(yhi - ylo)
    def f(y):
        t = (y - ylo) / L; e = min(max(t, 0.0), 1.0); return max(1.0, float(np.polyval(pf, e) + np.polyval(dp, e) * (t - e)))
    return f


def do(a):
    import cv2
    H, W = a.shape[:2]; r, g, b = (a[:, :, i].astype(int) for i in range(3))
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); hh, ss, vv = (hsv[:, :, i].astype(int) for i in range(3))
    xanh = (b > r + 12) & (b >= g) & (a.min(axis=2) < 235)
    m = (((r - b > 20) | (a.max(axis=2) < 140)) & ~xanh).astype(np.uint8)        # thân = màu ấm (gỗ) hoặc tối (đai); elip nền xanh/xám nhạt bị loại
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0; cv2.drawContours(m, cs, -1, 1, -1)
    ys = np.nonzero(m.any(axis=1))[0]; yt, yb = int(ys.min()), int(ys.max())
    xl = np.array([np.nonzero(m[y])[0].min() for y in range(yt, yb + 1)]); xr = np.array([np.nonzero(m[y])[0].max() for y in range(yt, yb + 1)])
    mid = slice(int(0.25 * len(xl)), int(0.75 * len(xl))); cx = float(np.median((xl[mid] + xr[mid]) / 2))
    yy = np.arange(yt, yb + 1); lo, hi = int(0.12 * len(yy)), int(0.88 * len(yy))
    pf = np.polyfit((yy[lo:hi] - yy[lo]) / float(yy[hi - 1] - yy[lo]), (xr[lo:hi] - xl[lo:hi]) / 2.0, 4)
    hw = _hw(pf, int(yy[lo]), int(yy[hi - 1]))
    go = (hh >= 8) & (hh <= 38) & (ss > 60) & (m > 0)                                   # màu gỗ (vàng/cam)
    def dai_o(xc):
        col = np.array([go[y, max(0, xc - 2):xc + 3].mean() < 0.5 and m[y, xc] for y in range(H)]); out = []; y = 0
        while y < H:
            if col[y]:
                y1 = y
                while y1 + 1 < H and (col[y1 + 1] or (y1 + 2 < H and col[y1 + 2])): y1 += 1
                if y1 - y >= 2: out.append((y, y1))
                y = y1 + 1
            else: y += 1
        return out
    bands = dai_o(int(round(cx))); dai = []
    for (y0, y1) in bands:
        yc = (y0 + y1) / 2.0; sag = []
        for u in (-0.6, 0.6):
            cand = dai_o(int(round(cx + u * hw(yc))))
            if cand:
                c = min(cand, key=lambda t: abs((t[0] + t[1]) / 2 - yc))
                if abs((c[0] + c[1]) / 2 - yc) < 0.12 * (yb - yt): sag.append(yc - (c[0] + c[1]) / 2)
        ry = max(0.0, float(np.mean(sag)) / 0.2) if sag else 0.0
        px = a[y0:y1 + 1, max(0, int(cx - 0.8 * hw(yc))):int(cx + 0.8 * hw(yc))].reshape(-1, 3); lum = px.sum(axis=1)
        dai.append(dict(y=round(yc, 1), day=round(float(y1 - y0 + 1), 1), ry=round(ry, 1),
                        toi=[int(v) for v in np.median(px[lum <= np.percentile(lum, 30)], axis=0)], sang=[int(v) for v in np.median(px[lum >= np.percentile(lum, 85)], axis=0)]))
    # miệng: phần trên đai thứ nhất
    y1d = dai[0]['y'] - dai[0]['day'] / 2 if dai else yt + 0.1 * (yb - yt)
    ytc = int(np.nonzero(m[:, int(round(cx))])[0].min()); mo = dict(y=round((ytc + y1d) / 2, 1), ry=round(max(1.5, (y1d - ytc) / 2), 1))
    pm = a[int(ytc + 1):int(max(ytc + 2, y1d)), int(cx - 0.6 * hw(mo['y'])):int(cx + 0.6 * hw(mo['y']))].reshape(-1, 3)
    mo['mau'] = [int(v) for v in np.median(pm, axis=0)] if len(pm) else [240, 170, 80]
    # ván: cực tiểu độ sáng ngang thân, ở giữa hai đai xa nhau nhất
    ed = [yt] + [d['y'] for d in dai] + [yb]; k = int(np.argmax(np.diff(ed))); yv = int((ed[k] + ed[k + 1]) / 2); h2 = hw(yv)
    row = vv[yv - 2:yv + 3].mean(axis=0); xs = np.arange(int(cx - 0.94 * h2), int(cx + 0.94 * h2)); sm = np.convolve(row[xs], np.ones(3) / 3, 'same')
    from scipy.signal import find_peaks
    pk = find_peaks(-sm, prominence=2.0, distance=max(2, int(0.06 * h2)))[0]
    van = [round(float((xs[i] - cx) / h2), 3) for i in pk]
    if len(van) < 5: van = [round(float(math.sin(t)), 3) for t in np.linspace(-1.25, 1.25, 13)]
    gp = lambda x0, x1: [int(v) for v in np.median(a[yv - 6:yv + 7, int(x0):int(x1)][go[yv - 6:yv + 7, int(x0):int(x1)]], axis=0)]
    mau = [gp(cx - 0.9 * h2, cx - 0.5 * h2), gp(cx - 0.2 * h2, cx + 0.2 * h2), gp(cx + 0.5 * h2, cx + 0.9 * h2)]
    el = None; pts = np.argwhere(xanh & (cv2.dilate(m, np.ones((5, 5), np.uint8)) == 0))      # elip nền: điểm xanh NGOÀI thân
    if len(pts) > 30:                                   # elip nền: trục đứng, tâm trên trục thùng; khớp bình phương tối thiểu (cung bị thân che)
        ye = pts[:, 0].astype(float); xe = pts[:, 1].astype(float); cy = (ye.min() + ye.max()) / 2
        sol, *_ = np.linalg.lstsq(np.c_[(xe - cx) ** 2, (ye - cy) ** 2], np.ones(len(pts)), rcond=None)
        if sol.min() > 0:
            el = dict(c=[round(cx, 1), round(float(cy), 1)], d=[round(2 / math.sqrt(sol[0]), 1), round(2 / math.sqrt(sol[1]), 1)], goc=0.0,
                      mau=[int(v) for v in np.median(a[pts[:, 0], pts[:, 1]], axis=0)])
    C = max(cs, key=len)[:, 0, :].astype(float)
    return dict(cx=round(cx, 2), yt=yt, yb=yb, pf=[float(v) for v in pf], ylo=int(yy[lo]), yhi=int(yy[hi - 1]), dai=dai, so_dai=len(dai), mieng=mo, van=van, mau=mau,
                elip=el, vien=[[round(float(x), 1), round(float(y), 1)] for x, y in C[::2]])


def ve(T, png, cfg, kq=None):
    import khoi_td, vec_tikz
    a = khoi_td.anh(png); kq = kq or do(a)
    c = lambda col: '{rgb,255:red,%d;green,%d;blue,%d}' % tuple(int(v) for v in col)
    P = lambda p: T.P((float(p[0]), float(p[1]))); pl = lambda pts: ' -- '.join(P(p) for p in pts)
    cx = kq['cx']; hw = _hw(kq['pf'], kq['ylo'], kq['yhi'])
    if kq.get('elip'):
        e = kq['elip']; T.raw(f'\\draw[draw={c(e["mau"])},line width=0.8pt,rotate around={{{-e["goc"]:.1f}:{P(e["c"])}}}] {P(e["c"])} ellipse ({e["d"][0] / 2 * T.U:.2f}pt and {e["d"][1] / 2 * T.U:.2f}pt);')
    # thân: viền đo từ gốc, làm trơn
    import tay
    R = tay.tron([tuple(p) for p in kq['vien']] + [tuple(kq['vien'][0])], lech=1.0, buoc=8.5)[:-1]
    body = 'plot[smooth cycle,tension=0.55] coordinates {' + ' '.join(P(p) for p in R) + '}'
    vien = c(np.clip(np.array(kq['mau'][1]) * 0.55, 0, 255))
    T.raw(f'\\path[left color={c(kq["mau"][0])},middle color={c(kq["mau"][1])},right color={c(kq["mau"][2])}] {body};')
    T.raw('\\begin{scope}'); T.raw(f'\\clip {body};')
    y0 = kq['mieng']['y']; ysv = np.linspace(y0, kq['yb'], 40)
    for u in kq['van']: T.raw(f'\\draw[draw={c(np.clip(np.array(kq["mau"][1]) * 0.72, 0, 255))},line width=0.3pt] {pl([(cx + u * hw(y), y) for y in ysv])};')
    mo = kq['mieng']; rx = hw(mo['y']) * 0.9
    T.raw(f'\\filldraw[fill={c(mo["mau"])},draw={vien},line width=0.3pt] {P((cx, mo["y"]))} ellipse ({rx * T.U:.2f}pt and {mo["ry"] * T.U:.2f}pt);')
    us = np.linspace(-1.05, 1.05, 60); kn = mo['ry'] / max(1.0, rx)          # độ nghiêng nhìn: mọi đai là đường tròn cùng độ nghiêng với miệng
    for d in kq['dai']:
        d = dict(d, ry=kn * hw(d['y'])); sang = np.clip(np.array(d['sang']) * 0.45 + 255 * 0.55, 0, 255); toi = np.clip(np.array(d['toi']) * 0.78, 0, 255)
        tt = np.linspace(0.1 * math.pi, 0.9 * math.pi, 41)
        arc = lambda dy: [(cx + 1.07 * hw(d['y']) * math.cos(t), d['y'] + dy - d['ry'] + d['ry'] * math.sin(t)) for t in tt]
        tb = c(np.clip((toi + sang) / 2, 0, 255)); wd = d['day'] * T.U
        T.raw(f'\\draw[line cap=butt,draw={c(toi)},line width={wd + 0.5:.2f}pt] {pl(arc(0))};')
        T.raw(f'\\draw[line cap=butt,draw={tb},line width={wd:.2f}pt] {pl(arc(0))};')
        T.raw(f'\\draw[draw={c(sang)},line width={max(0.3, 0.3 * wd):.2f}pt] {pl(arc(0))};')
    T.raw('\\end{scope}'); T.raw(f'\\draw[draw={vien},line width=0.5pt] {body};')
    return kq
