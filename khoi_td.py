"""khoi_td.py — [11g] VẬT THỂ ĐÁY ELIP + THIẾT DIỆN vuông góc Ox (tam giác đều / vuông cân …): MÁY tự khớp phép chiếu vào ảnh gốc
rồi dựng hình TikZ từ MÔ HÌNH 3D (không trace, không đọc tọa độ bằng mắt).

figplan (không viết script):
    FIG007: {cat: '11', may: {kieu: thiet_dien, a: 3, b: 2, td: deu, nhan: {'$x$': [641, 308], '$0$': [333, 308]}}}
        a, b   bán trục đáy theo đề (trục Ox, Oy);  td: deu | vuong_can
        luoi   true = mặt có lưới (máy tự nhận khi gốc dày nét);  nhan: chữ -> vị trí gần đúng (px gốc), máy bắt lại tâm + cỡ chữ
Máy làm: (1) tách bóng vật trên gốc; (2) khớp 8 tham số chiếu (O, ảnh của ex, ey, ez) bằng độ trùng bóng + nét trục;
(3) tìm thiết diện vẽ sẵn trên gốc (tam giác nét đứt / tam giác tô màu); (4) đo trục (đầu mũi tên), màu từng mảnh mặt;
(5) vẽ: mặt = các mảnh tô màu lấy từ gốc (thuật toán họa sĩ), viền, đáy khuất nét đứt, thiết diện, trục, nhãn.
Khớp < IOU_MIN -> dừng: mô hình không phải vật trong hình (đưa người dùng quyết).
"""
import math
import numpy as np

IOU_MIN = 0.93
KH = {'deu': math.sqrt(3), 'vuong_can': 1.0}


def anh(png):
    from PIL import Image
    im = Image.open(png).convert('RGBA'); w = Image.new('RGBA', im.size, 'white'); w.alpha_composite(im)
    return np.array(w.convert('RGB'))


def mat_na(a):
    """bóng vật thể trên ảnh gốc: miền không trắng lớn nhất, đã bỏ nét mảnh (trục, nhãn), lấp lỗ"""
    import cv2
    m = (a.min(axis=2) < 232).astype(np.uint8)
    k = max(3, int(round(min(a.shape[:2]) * 0.03))) | 1
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1: m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0; cv2.drawContours(m, cs, -1, 1, -1)
    return m


class MoHinh:
    def __init__(s, a, b, td='deu'): s.a, s.b, s.kh = float(a), float(b), KH[td]
    def Y(s, x): return s.b * math.sqrt(max(0.0, 1 - (x / s.a) ** 2))
    def tg(s, x): y = s.Y(x); return np.array([[x, y, 0.0], [x, -y, 0.0], [x, 0.0, s.kh * y]])
    def pt(s, x, sg, u): y = s.Y(x); return np.array([x, sg * y * (1 - u), s.kh * y * u])


def chieu(th, P):
    P = np.atleast_2d(np.asarray(P, float)); th = np.asarray(th, float)
    return th[0:2] + P[:, 0:1] * th[2:4] + P[:, 1:2] * th[4:6] + P[:, 2:3] * th[6:8]


def mat_mh(M, th, shape, n=48, s=1.0):
    import cv2
    m = np.zeros(shape, np.uint8)
    T = [chieu(th, M.tg(x)) * s for x in M.a * np.sin(np.linspace(-math.pi / 2, math.pi / 2, n))]
    for A, B in zip(T[:-1], T[1:]):
        h = cv2.convexHull(np.vstack([A, B]).astype(np.float32)); cv2.fillConvexPoly(m, np.round(h).astype(np.int32), 1)
    return m


def _lay(mp, p):
    xi = np.round(p[:, 0]).astype(int); yi = np.round(p[:, 1]).astype(int)
    ok = (xi >= 0) & (xi < mp.shape[1]) & (yi >= 0) & (yi < mp.shape[0])
    out = np.zeros(len(p), float); out[ok] = mp[yi[ok], xi[ok]]; return out, ok


def khop(a, M, seed=0, nhan=None):
    """-> dict(th=[8], iou, luoi) : khớp phép chiếu vào bóng + nét trục của ảnh gốc"""
    import cv2
    from scipy.optimize import differential_evolution, minimize
    H, W = a.shape[:2]; mk = mat_na(a); g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    dk = cv2.dilate((g < 125).astype(np.uint8), np.ones((3, 3), np.uint8))
    luoi = float(dk[mk > 0].mean()) > 0.30                       # mặt dày nét = có lưới
    dkt = dk * (1 - cv2.dilate(mk, np.ones((5, 5), np.uint8))) if luoi else dk
    ys, xs = np.nonzero(mk); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); bw, bh = x1 - x0, y1 - y0
    s = min(1.0, 150.0 / W); sh = (max(1, int(round(H * s))), max(1, int(round(W * s))))
    mk_s = (cv2.resize(mk * 255, (sh[1], sh[0]), interpolation=cv2.INTER_AREA) > 127).astype(np.uint8)
    dk_s = (cv2.resize(dkt * 255, (sh[1], sh[0]), interpolation=cv2.INTER_AREA) > 40).astype(np.uint8)

    lbs = [(i, np.array(nhan[k], float)) for k, i in (('$x$', 2), ('$y$', 4)) if nhan and k in nhan]

    def truc(th, dkm, sc):
        tot = 0.0
        for i, lb in lbs:                                        # trục phải đi gần nhãn x, y đã khai (nhãn đứng cạnh đầu mũi tên)
            e = th[i:i + 2]; n = np.hypot(*e) + 1e-9; d = abs((lb[0] - th[0]) * e[1] - (lb[1] - th[1]) * e[0]) / n
            tot += 1.6 * math.exp(-d / (0.05 * W))
        for e, L in ((th[2:4], 1.5 * M.a), (th[4:6], 2.2 * M.b)):
            t = np.linspace(-L, L, 80); v, ok = _lay(dkm, (th[0:2] + t[:, None] * e) * sc)
            tot += v[ok].mean() if ok.sum() > 10 else 0.0
        return tot / 2

    def f(th, mkm, dkm, sc):
        m = mat_mh(M, th, mkm.shape, 28 if sc < 1 else 48, sc)
        return -(float((m & mkm).sum()) / max(1, int((m | mkm).sum())) + 0.25 * truc(th, dkm, sc))

    R1 = bw / (2 * M.a) * 1.4; R2 = math.hypot(bw, bh) / (2 * M.b) * 1.2; R3 = bh / (M.kh * M.b) * 1.5
    bd = [(x0, x1), (y0, y1 + 0.2 * bh), (0, R1), (-R1, R1), (-R2, R2), (-R2, R2), (-R3 / 2, R3 / 2), (-R3, 0)]
    r = differential_evolution(f, bd, args=(mk_s, dk_s, s), seed=seed, popsize=20, maxiter=220, tol=1e-5, polish=False)
    r2 = minimize(f, r.x, args=(mk, dkt, 1.0), method='Nelder-Mead', options=dict(xatol=0.05, fatol=1e-6, maxiter=4000))
    th = np.array(r2.x if r2.fun <= r.fun + 0.05 else r.x)
    def f2(t):                                                   # tinh chỉnh cuối (mẫu dày), vẫn giữ nét trục
        m = mat_mh(M, t, mk.shape, 96); return -(float((m & mk).sum()) / max(1, int((m | mk).sum())) + 0.25 * truc(t, dkt, 1.0))
    for _ in range(2):
        r3 = minimize(f2, th, method='Nelder-Mead', options=dict(xatol=0.02, fatol=1e-6, maxiter=3000, initial_simplex=th + np.vstack([np.zeros(8), np.eye(8) * 3.0])))
        if r3.fun < f2(th): th = np.array(r3.x)
    m = mat_mh(M, th, mk.shape, 96); iou = float((m & mk).sum()) / max(1, int((m | mk).sum()))
    kd = max(5, int(round(0.02 * W)) | 1)
    dkn = cv2.dilate(((g < 185) & (mk == 0)).astype(np.uint8), np.ones((kd, kd), np.uint8))     # nét trục ngoài bóng (xám nhạt cũng tính)
    # chiều trục: phía có mũi tên (nét kéo dài ngoài bóng) là chiều dương
    tr = {}
    for nm, i in (('x', 2), ('y', 4)):
        d = _do_truc(mk, dkn, th[0:2], th[i:i + 2])
        if max(0.0, d[-1][1] - d[-1][0]) > max(0.0, d[1][1] - d[1][0]): th[i:i + 2] = -th[i:i + 2]; d = {1: d[-1], -1: d[1]}
        n = float(np.hypot(*th[i:i + 2]))
        tr[nm] = [float((-(d[-1][1] if d[-1][1] > d[-1][0] else d[-1][0])) / n), float((d[1][1] if d[1][1] > d[1][0] else d[1][0]) / n),
                  bool(d[1][1] > d[1][0])]
    return dict(th=[round(float(v), 3) for v in th], iou=round(iou, 4), luoi=bool(luoi), truc=tr)


def _do_truc(mk, dk, O, e):
    """quét dọc trục từ O về hai phía: {±1: (chỗ ra khỏi bóng, chỗ hết nét)} theo px"""
    import cv2
    u = np.asarray(e, float) / np.hypot(*e); H, W = mk.shape; mkd = cv2.dilate(mk, np.ones((5, 5), np.uint8)); out = {}
    for sg in (1, -1):
        ra, het, gap, bat = 0.0, 0.0, 0.0, False
        for t in np.arange(0, max(H, W), 0.5):
            x, y = int(round(O[0] + sg * t * u[0])), int(round(O[1] + sg * t * u[1]))
            if not (0 <= x < W and 0 <= y < H): break
            if mkd[y, x] and not bat: ra = t; continue
            if dk[y, x]: het = t; gap = 0.0; bat = True
            else:
                gap += 0.5
                if gap > (7 if bat else 12): break
        out[sg] = (ra, het)
    return out


def lech_mau(a, mk):
    """độ ngả đỏ/tím so với màu thân (r − g trừ trung vị của thân): > 0 ở miền tô màu khác thân"""
    d = a[:, :, 0].astype(float) - a[:, :, 1]; return np.clip(d - float(np.median(d[mk > 0])) - 18, 0, None)


def tim_td(a, M, th):
    """thiết diện vẽ sẵn trên gốc: [(x, 'dut', None)] tam giác nét tối; [(x, 'to', (r,g,b))] tam giác tô màu khác thân"""
    import cv2
    from scipy.signal import find_peaks
    kk = max(3, int(round(a.shape[1] * 0.02))) | 1          # sai số khớp ~2% bề rộng
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); dk = cv2.dilate((g < 125).astype(np.uint8), np.ones((kk, kk), np.uint8)).astype(float)
    rg = lech_mau(a, mat_na(a))
    xs = np.linspace(-0.96 * M.a, 0.96 * M.a, 240); t = np.linspace(0.12, 0.88, 24)[:, None]
    bc = np.array([(i, j) for i in np.linspace(0.15, 0.7, 5) for j in np.linspace(0.15, 0.7, 5) if i + j < 0.9])
    s1, s2 = [], []
    for x in xs:
        A, B, C = chieu(th, M.tg(x))
        v, ok = _lay(dk, np.vstack([A + t * (C - A), B + t * (C - B)])); s1.append(v.mean())
        v, ok = _lay(rg, A + bc[:, :1] * (B - A) + bc[:, 1:] * (C - A)); s2.append(v.mean())
    k = np.ones(5) / 5; s1 = np.convolve(s1, k, 'same'); s2 = np.convolve(s2, k, 'same'); out = []
    for i in find_peaks(s1, height=0.5, distance=10, prominence=0.12)[0]: out.append((float(xs[i]), 'dut', None))
    pk = find_peaks(s2, height=5, distance=30, prominence=3)[0]
    if len(pk):
        i = pk[int(np.argmax(s2[pk]))]; A, B, C = chieu(th, M.tg(xs[i]))
        P = A + bc[:, :1] * (B - A) + bc[:, 1:] * (C - A); xi = np.clip(np.round(P[:, 0]).astype(int), 0, a.shape[1] - 1); yi = np.clip(np.round(P[:, 1]).astype(int), 0, a.shape[0] - 1)
        out = [o for o in out if abs(o[0] - xs[i]) > 0.06 * M.a] + [(float(xs[i]), 'to', tuple(int(v) for v in np.median(a[yi, xi], axis=0)))]
    return sorted(out)


def nen_mau(a, mk, luoi, bo=None):
    """ảnh màu nền của thân (đã xóa nét tối, kéo màu ra ngoài mép) để lấy màu từng mảnh"""
    import cv2
    from scipy import ndimage
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    dm = cv2.dilate((g < (95 if luoi else 120)).astype(np.uint8), np.ones((3, 3), np.uint8))
    if bo is not None: dm = dm | cv2.dilate(bo, np.ones((7, 7), np.uint8))
    b = cv2.inpaint(a, dm * 255, 5, cv2.INPAINT_TELEA)
    inn = cv2.erode(mk, np.ones((3, 3), np.uint8), iterations=2)
    idx = ndimage.distance_transform_edt(inn == 0, return_distances=False, return_indices=True)
    b = b[idx[0], idx[1]]
    return cv2.GaussianBlur(b, (0, 0), max(2.0, 0.035 * a.shape[1]))


def bat_nhan(a, p, r, duong=()):
    """nhãn gần p: -> (tâm, chiều cao px) của cụm mực tối gần nhất trong bán kính r; không thấy -> (p, None)"""
    import cv2
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); H, W = g.shape
    x0, x1, y0, y1 = max(0, int(p[0] - r)), min(W, int(p[0] + r)), max(0, int(p[1] - r)), min(H, int(p[1] + r))
    w = (g[y0:y1, x0:x1] < 120).astype(np.uint8)
    Yg, Xg = np.mgrid[y0:y1, x0:x1]
    for O, e in duong:                                           # bỏ mực của các trục (mũi tên dính vào chữ)
        u = np.asarray(e, float) / np.hypot(*e); w[np.abs((Xg - O[0]) * u[1] - (Yg - O[1]) * u[0]) < 0.008 * W + 2.5] = 0
    w = cv2.dilate(w, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(w); best = None
    for i in range(1, n):
        bw, bh = st[i, cv2.CC_STAT_WIDTH], st[i, cv2.CC_STAT_HEIGHT]
        if bh < 0.25 * r or bh > 1.6 * r or bw > 2.2 * r: continue
        c = (x0 + st[i, cv2.CC_STAT_LEFT] + bw / 2, y0 + st[i, cv2.CC_STAT_TOP] + bh / 2); d = math.hypot(c[0] - p[0], c[1] - p[1])
        if best is None or d < best[0]: best = (d, c, bh - 2)
    return (best[1], best[2]) if best else (tuple(p), None)


def _rgbtex(c): return '{rgb,255:red,%d;green,%d;blue,%d}' % tuple(int(v) for v in c)


def ve(T, png, cfg, kq=None):
    """vẽ vào tay.Hinh T; trả kq (để lưu, lần sau khỏi khớp lại)"""
    import cv2, vec_tikz
    a = anh(png); H, W = a.shape[:2]; M = MoHinh(cfg['a'], cfg['b'], cfg.get('td', 'deu'))
    kq = kq or khop(a, M, nhan=cfg.get('nhan'))
    if kq['iou'] < IOU_MIN:
        raise SystemExit(f'khoi_td: MÔ HÌNH KHÔNG KHỚP HÌNH GỐC (bóng trùng {kq["iou"]:.1%} < {IOU_MIN:.0%}): vật trong hình không phải '
                         f'"đáy elip a={M.a:g}, b={M.b:g} + thiết diện {cfg.get("td", "deu")}" hoặc ảnh gốc méo — đưa người dùng quyết, không nới ngưỡng.')
    th = np.array(kq['th'], float); luoi = bool(cfg.get('luoi', kq['luoi'])); mk = mat_na(a)
    P = lambda p: T.P((float(p[0]), float(p[1]))); pl = lambda pts: ' -- '.join(P(p) for p in pts)
    v = np.cross([th[2], th[4], th[6]], [th[3], th[5], th[7]]); v = -v if v[2] < 0 else v          # hướng về người nhìn (nhìn từ trên)
    tds = [] if luoi else tim_td(a, M, th); bo = np.zeros(mk.shape, np.uint8)
    for x, kieu, col in tds:
        if kieu == 'to':
            bo = ((lech_mau(a, mk) > 0) & (mk > 0)).astype(np.uint8)       # mọi điểm ngả màu thiết diện
    nm = nen_mau(a, mk, luoi, bo); mm = mat_mh(M, th, mk.shape, 96)
    # 1. mặt: mảnh tô màu lấy từ gốc, xa trước gần sau
    N, U = (56, 12) if luoi else (44, 6)
    xs = M.a * np.sin(np.linspace(-math.pi / 2, math.pi / 2, N + 1)); us = np.linspace(0, 1, U + 1); Q = []
    for i in range(N):
        for sg in (1, -1):
            for j in range(U):
                q = np.array([M.pt(xs[i], sg, us[j]), M.pt(xs[i + 1], sg, us[j]), M.pt(xs[i + 1], sg, us[j + 1]), M.pt(xs[i], sg, us[j + 1])])
                Q.append((float(q.mean(axis=0) @ v), q, i, j))
    Q.sort(key=lambda t: t[0])
    for _, q, i, j in Q:
        p2 = chieu(th, q); c = p2.mean(axis=0); x, y = int(np.clip(round(c[0]), 0, W - 1)), int(np.clip(round(c[1]), 0, H - 1))
        col = _rgbtex(nm[y, x]); T.raw(f'\\path[fill={col},draw={col},line width=0.25pt] {pl(p2)} -- cycle;')
        if luoi: T.raw(f'\\draw[black!72,line width=0.14pt] {P(p2[3])} -- {P(p2[0])} -- {P(p2[1])};')
    # 2. viền (từ mô hình)
    m4 = mat_mh(M, th, (H * 4, W * 4), 200, 4.0); cs, _ = cv2.findContours(m4, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    R = max(cs, key=len)[:, 0, :].astype(float) / 4.0; k = int(np.argmax(np.hypot(*(R - R[0]).T)))
    Rq = np.vstack([vec_tikz._rdp(R[:k + 1], 0.2)[:-1], vec_tikz._rdp(np.vstack([R[k:], R[:1]]), 0.2)[:-1]])
    ring = (mk > 0) & (cv2.erode(mk, np.ones((3, 3), np.uint8), iterations=2) == 0)
    cv_ = 'black!75' if luoi else _rgbtex(np.clip(np.median(a[ring], axis=0) * 0.85, 0, 255))
    s = P(Rq[0]) + ''.join(f' .. controls {P(c1)} and {P(c2)} .. {P(p3)}' for c1, c2, p3 in vec_tikz._muot(Rq))
    T.raw(f'\\draw[draw={cv_},line width=0.5pt] {s} -- cycle;')
    # 3. đáy khuất (nét đứt), thiết diện có sẵn trên gốc
    if not luoi:
        me = cv2.erode(mm, np.ones((5, 5), np.uint8)); run = []
        E = chieu(th, [(M.a * math.cos(t), M.b * math.sin(t), 0) for t in np.radians(np.arange(0, 362, 2))])
        for p in list(E) + [None]:
            hid = p is not None and 0 <= int(round(p[1])) < H and 0 <= int(round(p[0])) < W and me[int(round(p[1])), int(round(p[0]))]
            if hid: run.append(p)
            else:
                if len(run) > 3: T.raw(f'\\draw[draw={cv_},dashed,line width=0.4pt] {pl(run)};')
                run = []
        for x, kieu, col in tds:
            A, B, C = chieu(th, M.tg(x))
            if kieu == 'dut': T.raw(f'\\draw[black!78,dashed,line width=0.5pt] {P(A)} -- {P(C)} -- {P(B)} -- cycle;')
            else:
                dm = _rgbtex(np.clip(np.array(col) * 0.75, 0, 255))
                T.raw(f'\\filldraw[fill={_rgbtex(col)},fill opacity=0.8,draw={dm},line width=0.5pt] {P(A)} -- {P(C)} -- {P(B)} -- cycle;')
    # 4. trục: trong bóng nét đứt, ngoài bóng nét liền + mũi tên
    md = cv2.dilate(mm, np.ones((3, 3), np.uint8))
    for nmx, i in (('x', 2), ('y', 4)):
        t0, t1, co = kq['truc'][nmx]; e = th[i:i + 2]; n = float(np.hypot(*e))
        if not co: continue
        ts = np.arange(t0 * n, t1 * n + 0.5, 1.0) / n; pts = th[0:2] + ts[:, None] * e
        ins = [bool(md[int(np.clip(round(p[1]), 0, H - 1)), int(np.clip(round(p[0]), 0, W - 1))]) for p in pts]
        runs = []; b0 = 0
        for k2 in range(1, len(pts) + 1):
            if k2 == len(pts) or ins[k2] != ins[b0]: runs.append((b0, k2 - 1, ins[b0])); b0 = k2
        runs = [r for r in runs if r[1] - r[0] >= 3]
        for ri, (b0, b1, inn) in enumerate(runs):
            last = ri == len(runs) - 1
            if inn and luoi: continue
            st = 'dashed,' if inn and not last else ''
            ar = '-{Stealth[length=1.5mm]},' if last else ''
            T.raw(f'\\draw[{ar}{st}black!78,line width=0.5pt] {P(pts[b0])} -- {P(pts[b1])};')
    if luoi:                                                         # mặt có lưới: trục chỉ là mẩu mũi tên ngoài bóng, hướng về phía nhãn đã khai
        for nmx, i in (('x', 2), ('y', 4)):
            lb = (cfg.get('nhan') or {}).get(f'${nmx}$')
            if lb is None: continue
            e = th[i:i + 2] / np.hypot(*th[i:i + 2]); e = e if np.dot(np.array(lb, float) - th[0:2], e) > 0 else -e
            t = 0.0
            while t < max(H, W):
                x, y = int(round(th[0] + t * e[0])), int(round(th[1] + t * e[1]))
                if not (0 <= x < W and 0 <= y < H) or not md[y, x]: break
                t += 0.5
            L = max(4.0, 0.6 * (np.dot(np.array(lb, float) - th[0:2], e) - t))
            T.raw(f'\\draw[-{{Stealth[length=1.3mm]}},black!78,line width=0.5pt] {P(th[0:2] + (t + 1) * e)} -- {P(th[0:2] + (t + 1 + L) * e)};')
    # 5. nhãn: bắt lại tâm + cỡ chữ theo gốc
    fs = min(10.0, max(7.0, 0.033 * W * T.U / 0.66))                # một cỡ chữ cho cả hình, theo cỡ ảnh gốc
    for txt, p in (cfg.get('nhan') or {}).items():
        T.raw(f'\\node[inner sep=0pt,font=\\fontsize{{{fs:.1f}}}{{{fs:.1f}}}\\selectfont] at {P(p)} {{{txt}}};')
    kq['td'] = [[round(x, 3), k] for x, k, _ in tds]
    return kq
