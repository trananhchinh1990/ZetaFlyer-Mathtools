"""quay_ox.py — [12d] mẫu `quay_ox` của dung.py: KHỐI TRÒN XOAY QUAY QUANH Ox (miền y = f(x), a ≤ x ≤ b quay quanh trục hoành).

Model khai (CFG/dung.yaml) — chỉ số liệu của ĐỀ:
  mau_hinh: quay_ox
  ham: {f: "sqrt(x)"}            # biên dạng (bán kính) theo x; được dùng tham số: "tan(al)*x"
  x: [0, 1]                       # đoạn quay; được dùng tham số: [0, "a"]
  tham_so: {a: 1, al: [0.1, 0.8]} # (tùy chọn) tham số của đề: số = đề cho; [nhỏ, lớn] = đề KHÔNG cho -> máy dò trên ảnh gốc
  diem: {"$O$": [0, 0], "$A$": ["a", 0], "$B$": ["a", "f(a)"]}   # điểm có tên trên gốc (tọa độ theo đề, dùng được tham số, f(…))
  ...                             # các trường khác: xem khung KHUNG['quay_ox'] trong dung.py
Máy tự làm: tìm hai trục (hàng/cột nhiều mực tối nhất), dò đơn vị + tham số chưa cho bằng cách đặt biên dạng của đề (cả nửa trên lẫn nửa
đối xứng dưới) lên NÉT TỐI của gốc (bỏ miền tô màu), độ dẹt elip, trục z xiên (hướng + độ dài), hai hình cạnh nhau (miền phẳng | khối),
kiểu tô miền; nét khuất theo quy ước SGK: elip đầu phải liền cả vòng, elip đầu trái nửa phải đứt, trục Ox trong khối đứt.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import bieuthuc as BT   # [12g] tính biểu thức an toàn
import math, re
import numpy as np


def _ham_np(expr, ts, fns):
    """biểu thức theo x -> hàm vô hướng (dùng tham số ts và hàm khác fns)"""
    c = BT.bien_dich(str(expr).replace('^', '**'), '<quay_ox>')
    NS = {k: getattr(math, k) for k in ('sqrt', 'sin', 'cos', 'tan', 'exp', 'log', 'pi', 'e', 'asin', 'acos', 'atan')}
    NS.update(abs=abs, max=max, min=min, ln=math.log)
    def f(x):
        try: return float(BT.chay(c, dict(NS, x=x, **ts, **fns)))
        except (ValueError, ZeroDivisionError, OverflowError, TypeError): return float('nan')
    return f


def _so(e, ts, fns):
    if isinstance(e, (int, float)): return float(e)
    return _ham_np(e, ts, fns)(0.0)


def _dung(v, ts):
    fns = {}
    for k, e in (v.get('ham') or {}).items(): fns[k] = _ham_np(e, ts, fns)
    a, b = (_so(t, ts, fns) for t in v['x'])
    return fns, a, b


def _truc(den):
    """hàng / cột nhiều mực tối nhất -> (oy, ox, đầu-cuối trục x, đầu-cuối trục y) theo px"""
    H, W = den.shape
    r = den.sum(axis=1).astype(float); c = den.sum(axis=0).astype(float)
    oy = int(np.argmax(np.convolve(r, [1, 1, 1], 'same'))); ox = int(np.argmax(np.convolve(c, [1, 1, 1], 'same')))
    band = den[max(0, oy - 2):oy + 3].any(axis=0); xs = np.nonzero(band)[0]
    bandy = den[:, max(0, ox - 2):ox + 3].any(axis=1); ys = np.nonzero(bandy)[0]
    return oy, ox, (int(xs.min()), int(xs.max())), (int(ys.min()), int(ys.max())), r[oy] / W, c[ox] / H


def _tach_hinh(m):
    """hai hình cạnh nhau: dải cột trống rộng ≥ 3% ở giữa (20–80% bề rộng) -> cột cắt | None"""
    W = m.shape[1]; col = m.any(axis=0); best = None; i = int(0.2 * W)
    while i < int(0.8 * W):
        if not col[i]:
            j = i
            while j < W and not col[j]: j += 1
            if j - i >= max(6, 0.03 * W) and (best is None or j - i > best[1] - best[0]): best = (i, j)
            i = j
        else: i += 1
    return None if best is None else (best[0] + best[1]) // 2


def _khop(den, ox, oy, v, tham, co_dx=True):
    """dò đơn vị (ux, uy = k·ux, k ∈ [0,85; 1,18]) + tham số chưa cho: biên dạng f và -f nằm sát nét tối gốc nhất (điểm mềm exp(-(d/3)²))"""
    import cv2, itertools
    H, W = den.shape; it = den.copy(); it[max(0, oy - 2):oy + 3, :] = 0; it[:, max(0, ox - 2):ox + 3] = 0
    dt = cv2.distanceTransform((1 - it).astype(np.uint8), cv2.DIST_L2, 3)
    co = {k: x for k, x in tham.items() if isinstance(x, (int, float))}; do = {k: x for k, x in tham.items() if not isinstance(x, (int, float))}
    luoi = [np.linspace(float(lo), float(hi), 25) for lo, hi in do.values()] or [[None]]
    us = np.geomspace(max(4, W / 60), max(W, H) / 1.1, 60); ks = [1.0] if do else np.linspace(0.85, 1.18, 7)   # có tham số chưa cho: tỉ lệ trục cố định 1 (tham số mang tỉ lệ hình)
    def mau(ts):
        fns, a, b = _dung(v, ts); f = next(iter(fns.values()))
        t = np.linspace(0, 1, 160); xs = a + (b - a) * (1 - np.cos(np.pi * t)) / 2; ys = np.array([f(x) for x in xs])
        xe = np.linspace(b, b + 0.3 * (b - a), 25)[3:]; ye = np.array([f(x) for x in xe]); oe = np.isfinite(ye)
        ok = np.isfinite(ys); mau.ext = (xe[oe], ye[oe]); mau.ab = (a, b); mau.rr = tuple(abs(f(q)) if math.isfinite(f(q)) else 0.0 for q in (a, b)); xs, ys = xs[ok], ys[ok]
        for it_ in v.get('ve_them') or []:                               # đường phụ của đề cũng là bằng chứng để khớp (vd. cả đường tròn)
            g_ = _ham_np(it_['ham'], ts, fns); x_ = [_so(q, ts, fns) for q in it_['x']]; xx = np.linspace(x_[0], x_[1], 120); yy = np.array([g_(x) for x in xx]); o_ = np.isfinite(yy)
            xs, ys = np.r_[xs, xx[o_]], np.r_[ys, yy[o_]]
        return xs, ys
    G = np.radians(np.r_[np.linspace(72, 108, 13), np.linspace(252, 288, 13)])
    def diem_so(xs, ys, u, k, cung=False):
        out = []
        for x0, r in ((mau.ab[1], mau.rr[1]), (mau.ab[0], mau.rr[0])) if co_dx else ():   # đỉnh trên/dưới của elip hai đầu: khóa TỈ LỆ và vị trí đầu mút
            if r < 1e-9: continue
            px = np.round(ox + u * (x0 + 0.15 * k * r * np.cos(G))).astype(int); py = np.round(oy - k * u * r * np.sin(G)).astype(int)
            ok = (px >= 0) & (px < W) & (py >= 0) & (py < H); d = np.full(len(G), 99.0); d[ok] = dt[py[ok], px[ok]]; out += [d] * 2
        for sg in (1, -1) if co_dx else (1,):
            px = np.round(ox + u * xs).astype(int); py = np.round(oy - sg * k * u * ys).astype(int); ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
            d = np.full(len(xs), 99.0); d[ok] = dt[py[ok], px[ok]]; out.append(d)
        d = np.concatenate(out)
        if cung: return float((d <= 3.0).mean())
        xe, ye = mau.ext; phat = 0.0                                     # đường của đề KÉO DÀI quá b mà vẫn trùng mực -> cỡ quá nhỏ (khối gốc dài hơn)
        if len(xe):
            for sg in (1, -1) if co_dx else (1,):
                px = np.round(ox + u * xe).astype(int); py = np.round(oy - sg * k * u * ye).astype(int); ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
                if ok.any(): phat += float((dt[py[ok], px[ok]] <= 2.0).mean()) / (2 if co_dx else 1)
        L = float(np.hypot(np.diff(xs), np.diff(ys)).sum()) * u          # chiều dài nét (px): hình nhỏ li ti dễ "trùng" ngẫu nhiên -> giảm điểm
        return float(np.exp(-(d / 3.0) ** 2).mean()) * (1 - math.exp(-L / (0.25 * W))) - 0.5 * phat
    best = (-1, None, None, None)
    for combo in itertools.product(*luoi):
        ts = dict(co, **{k: x for k, x in zip(do, combo) if x is not None})
        xs, ys = mau(ts)
        if len(xs) < 10: continue
        for u in us:
            for k in ks:
                s = diem_so(xs, ys, u, k)
                if s > best[0]: best = (s, u, k, ts)
    s, u, k, ts = best
    for buoc in (0.03, 0.008):                                           # tinh chỉnh quanh nghiệm thô
        for _ in range(3):
            cand = []
            for i in range(-4, 5):
                for j in ((0,) if do else (-1, 0, 1)):
                    uu, kk = u * (1 + i * buoc), k * (1 + j * buoc)
                    for combo in itertools.product(*[[min(max(ts[q] * (1 + m * buoc), float(do[q][0])), float(do[q][1])) for m in range(-3, 4)] for q in do] or [[None]]):
                        t2 = dict(ts, **{q: x for q, x in zip(do, combo) if x is not None}); xs, ys = mau(t2)
                        if len(xs) >= 10: cand.append((diem_so(xs, ys, uu, kk), uu, kk, t2))
            s, u, k, ts = max(cand, key=lambda q: q[0])
    xs, ys = mau(ts)
    return dict(u=float(u), k=float(k), ts={q: float(x) for q, x in ts.items()}, khop=diem_so(xs, ys, u, k, cung=True), dt=dt, xs=xs, ys=ys)


def _do_det(den, ox, oy, u, xb, rb):
    """độ dẹt elip đầu phải: rx/ry đo trên gốc (hàng giữa nửa trên elip) — mặc định 0,2"""
    H, W = den.shape; y = int(round(oy - 0.5 * rb * u)); x0 = int(round(ox + u * xb)) + 2; x1 = min(W - 1, int(round(ox + u * xb + 0.7 * rb * u)))
    if not (0 <= y < H) or x1 <= x0: return 0.2
    hang = den[max(0, y - 1):y + 2, x0:x1].any(axis=0); xs = np.nonzero(hang)[0]
    if not len(xs): return 0.2
    k = (xs.max() + 2) / 0.866 / max(rb * u, 1)
    return float(min(0.45, max(0.08, k)))


def _truc_z(den, ox, oy):
    """trục z xiên: tia từ O nhiều mực tối nhất trong góc 195°–255° (xuống trái) -> (góc rad, độ dài px) | None"""
    H, W = den.shape; best = (0, None, 0)
    for g in np.radians(np.arange(195, 256, 1.0)):
        L = np.arange(8, int(0.9 * max(H, W)))
        px = np.round(ox + L * math.cos(g)).astype(int); py = np.round(oy - L * math.sin(g)).astype(int); ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
        hit = np.zeros(len(L), bool); hit[ok] = den[py[ok], px[ok]] > 0
        if hit[:40].mean() < 0.6: continue
        k = len(hit) - int(np.argmax(np.convolve(hit[::-1].astype(int), np.ones(5), 'same') >= 3)); s = hit[:k].mean() * k
        if s > best[0]: best = (s, g, k)
    return None if best[1] is None or best[2] < 40 else (float(best[1]), float(best[2]))


def _kieu_to(a_, D, poly_px):
    """kiểu tô miền phẳng trên gốc: miền MÀU đặc -> xam; còn lại đo bằng do_gach (soc | xam | None)"""
    import cv2
    m = np.zeros(a_.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(np.array(poly_px)).astype(np.int32)], 1); m = cv2.erode(m, np.ones((9, 9), np.uint8))
    if m.sum() < 60: return None
    px = a_[m > 0].astype(int); mau = (px.max(axis=1) - px.min(axis=1) > 45).mean(); toi = (px.min(axis=1) < 150).mean(); nen = np.median(px.min(axis=1))
    if mau > 0.4: return 'xam'                                           # miền MÀU đặc
    if toi < 0.3 and nen < 242: return 'xam'                             # [12e] miền xám nhạt (vài nét/chữ lẫn vào không phải gạch)
    return D.do_gach(a_, poly_px)[0]


def ve(D, pkg, f, v, kt, de):
    """D = module dung (Ve, qa, die, anh, goc_png, khung_in, do_gach, so_dap_an, PT)"""
    a_ = D.anh(D.goc_png(pkg, f)); H, W = a_.shape[:2]
    mn = a_.min(axis=2).astype(int); mx = a_.max(axis=2).astype(int)
    import cv2
    muc = ((mn < 165) | (mx - mn > 60)).astype(np.uint8)                 # mọi mực (cả nét MÀU)
    dac = cv2.dilate(cv2.morphologyEx(muc, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), np.ones((3, 3), np.uint8))
    toi = (((mn < 165) & (mx - mn < 60)) | (mx < 110)).astype(np.uint8)  # nét TỐI/xám -> tìm trục
    den = (toi | (muc & (1 - dac))).astype(np.uint8)                     # + NÉT MÀU mảnh (cung tròn đỏ…) -> khớp biên dạng; bỏ miền tô đặc
    tham = dict(v.get('tham_so') or {})
    if not v.get('ham') or 'x' not in v: D.die(f'{f}: quay_ox cần `ham: {{f: "…"}}` và `x: [a, b]`')
    cat = None if v.get('hai_hinh') is False else _tach_hinh(((a_.min(axis=2) < 200)).astype(np.uint8))
    phai = den[:, cat:] if cat else den; dx0 = cat or 0
    oy, ox, (xa, xb_), (ya, yb_), dx_r, dy_r = _truc(toi[:, cat:] if cat else toi)
    if dx_r < 0.25 or dy_r < 0.2:
        if cat:
            D.qa(f, 'gốc có thêm một hình bên phải KHÔNG có hệ trục (hình minh họa) — dung.py chưa vẽ hình đó; khung in thu theo hình chính')
            W = cat + 4; cat = None; phai = den[:, :W]; dx0 = 0; oy, ox, (xa, xb_), (ya, yb_), dx_r, dy_r = _truc(toi[:, :W])
        if dx_r < 0.2: D.die(f'{f}: quay_ox: không tìm thấy trục Ox trên gốc — hình không phải vật quay quanh Ox? (đổi mau_hinh / ngoai_mau)')
    K = _khop(phai, ox, oy, v, tham)
    u, ky, ts = K['u'], K['k'], K['ts']; fns, a, b = _dung(v, ts); fp = next(iter(fns.values())); ra, rb = abs(fp(a)), abs(fp(b))
    da = {k: round(x, 4) for k, x in ts.items() if not isinstance(tham.get(k), (int, float))}
    print(f'  máy đo gốc: O = ({ox + dx0}; {oy}) px, đơn vị = ({u:.1f}; {u * ky:.1f}) px' + (f', tham số dò trên gốc: {da}' if da else '') + (f'; hai hình cạnh nhau (cắt tại x = {cat} px)' if cat else ''))
    print(f'  khớp ĐỀ–GỐC: biên dạng của đề (nửa trên + nửa dưới) trùng nét gốc {K["khop"]:.0%}')
    if max((b - a) * u, 2 * max(ra, rb) * u * ky) < 0.15 * phai.shape[1]:
        D.qa(f, f'khối dựng ra quá nhỏ so với gốc ({max((b - a) * u, 2 * max(ra, rb) * u * ky):.0f} px) — nghi máy khớp sai: kiểm lại `ham`/`x`/`tham_so`, xem ảnh so sánh')
    if K['khop'] < 0.6: D.qa(f, f'GỐC KHÁC ĐỀ: biên dạng của đề chỉ trùng {K["khop"]:.0%} nét gốc — đã vẽ ĐÚNG ĐỀ')
    for k in da: D.qa(f, f'đề không cho {k}: máy lấy {k} = {da[k]:g} theo tỉ lệ hình gốc (chỉ để vẽ)')
    xs_ = np.linspace(a, b, 4001); D.so_dap_an(f, 'thể tích π∫f²dx theo đề', float(math.pi * np.trapezoid([fp(x) ** 2 for x in xs_], xs_)), de)
    kx = float(v.get('det', _do_det(phai, ox, oy, u * ky, b, rb))) * ky   # độ dẹt theo đơn vị x
    z = None if v.get('truc_z') is False else _truc_z(phai, ox, oy)
    if v.get('truc_z') is True and not z: z = (math.radians(225), 0.45 * (yb_ - oy + 40))
    # khung in: theo phần hình đang dựng (cả hai hình nếu có)
    U = D.khung_in(kt, f, a_.shape[1], H) / D.PT; Sx, Sy = u * U, u * ky * U          # cm / đơn vị toán (giữ tỉ lệ hai trục như gốc)
    T = lambda x, y: (x * Sx, y * Sy)
    V = D.Ve(f, f'quay_ox; O=({ox + dx0};{oy}) px, đơn vị={u:.1f} px, dẹt={kx:.2f}')
    X0, X1 = (xa - ox) / u, (xb_ - ox) / u; Y0, Y1 = (oy - yb_) / (u * ky), (oy - ya) / (u * ky)
    X1 = max(X1, b + kx * rb + 0.25); X0 = min(X0, min(a, 0) - 0.2); Y1 = max(Y1, max(ra, rb) + 0.25); Y0 = min(Y0, -max(ra, rb) - 0.25)
    t = np.linspace(0, 1, 241); xs = a + (b - a) * (1 - np.cos(np.pi * t)) / 2; ys = np.array([fp(x) for x in xs]); ok = np.isfinite(ys); xs, ys = xs[ok], ys[ok]
    tren = [T(x, y) for x, y in zip(xs, ys)]; duoi = [T(x, -y) for x, y in zip(xs, ys)]
    el = lambda x0, r, g0, g1, n=61: [T(x0 + kx * r * math.cos(g), r * math.sin(g)) for g in np.linspace(g0, g1, n)]
    Z = (lambda g, L: (L / u * math.cos(g), L / (u * ky) * math.sin(g)))
    # miền phẳng (nửa trên): kiểu tô đo trên gốc
    mien = v.get('mien', True)
    if mien:
        m = mien if isinstance(mien, dict) else {}; xm = [(_so(q, ts, fns)) for q in m.get('x', [a, b])]
        ft = _ham_np(m.get('tren', 'f(x)'), ts, fns); fd = _ham_np(m.get('duoi', '0'), ts, fns)
        xx = np.linspace(xm[0], xm[1], 160); poly = [(x, ft(x)) for x in xx] + [(x, fd(x)) for x in xx[::-1]]
        kieu = m.get('kieu') or _kieu_to(a_[:, dx0:] if cat else a_, D, [(ox + x * u, oy - y * u * ky) for x, y in poly])
        cm = [T(*q) for q in poly]
        if kieu == 'soc': V.B.append(f'\\fill[pattern=north east lines] {V.pl(cm)} -- cycle;')
        elif kieu == 'xam' or kieu is None: V.B.append(f'\\fill[mdb xam] {V.pl(cm)} -- cycle;')
    # thiết diện (hình tròn tại x0)
    for x0 in ([v['thiet_dien']] if isinstance(v.get('thiet_dien'), (int, float, str)) else v.get('thiet_dien') or []):
        x0 = _so(x0, ts, fns); r0 = abs(fp(x0)); V.B.append(f'\\fill[mdb xam2] {V.pl(el(x0, r0, 0, 2 * math.pi, 97))} -- cycle;')
        V.net(el(x0, r0, math.pi / 2, 3 * math.pi / 2), 'mdb canh'); V.net(el(x0, r0, -math.pi / 2, math.pi / 2), 'mdb phu')
    # trục
    V.net([T(X0, 0), T(a, 0)], 'mdb canh'); V.net([T(a, 0), T(b, 0)], 'mdb phu')
    V.net([T(b + kx * rb, 0), T(X1, 0)], 'mdb truc'); V.net([T(b, 0), T(b + kx * rb, 0)], 'mdb canh', can=False)
    V.net([T(0, Y0), T(0, Y1)], 'mdb truc')
    if z: V.net([T(0, 0), T(*Z(*z))], 'mdb truc')
    # khối: biên dạng trên + đối xứng dưới, elip hai đầu
    V.net(tren, 'mdb dothi', the='f')
    if v.get('doi_xung', True): V.net(duoi, 'mdb dothi', the='f')
    if rb > 1e-9: V.net(el(b, rb, 0, 2 * math.pi, 121), 'mdb canh')
    if ra > 1e-9: V.net(el(a, ra, math.pi / 2, 3 * math.pi / 2), 'mdb canh'); V.net(el(a, ra, -math.pi / 2, math.pi / 2), 'mdb phu')
    for it_ in v.get('ve_them') or []:                                   # đường phụ của đề (vd. cả đường tròn của mặt cầu)
        g_ = _ham_np(it_['ham'], ts, fns); x_ = [_so(q, ts, fns) for q in it_['x']]; xx = np.linspace(*x_, 160)
        sty = 'mdb ' + it_.get('kieu', 'phu')
        V.net([T(x, g_(x)) for x in xx if math.isfinite(g_(x))], sty)
        if it_.get('doi_xung', True): V.net([T(x, -g_(x)) for x in xx if math.isfinite(g_(x))], sty)
    for s_ in v.get('doan') or []:
        p, q = ([_so(c_, ts, fns) for c_ in s_[k]] for k in ('tu', 'den')); V.net([T(*p), T(*q)], 'mdb ' + s_.get('kieu', 'canh'))
    for g_ in v.get('giong') or []:
        x, y = (_so(c_, ts, fns) for c_ in g_['tai']); tr = g_.get('truc', 'x')
        if 'x' in tr: V.net([T(x, 0), T(x, y)], 'mdb phu')
        if 'y' in tr: V.net([T(0, y), T(x, y)], 'mdb phu')
    for c_ in v.get('cung') or []:                                       # cung góc tại một điểm: tu, den = góc (rad, theo đề), nhan
        x, y = (_so(q, ts, fns) for q in c_['tai']); g0, g1 = (_so(q, ts, fns) for q in (c_.get('tu', 0), c_['den'])); r_ = 0.22 * max(rb, ra, 0.4)
        arc = [T(x + r_ * math.cos(g), y + r_ * math.sin(g) / ky * ky) for g in np.linspace(g0, g1, 25)]; V.net(arc, 'mdb canh', can=False)
        if c_.get('nhan'): V.nhan(T(x + 1.5 * r_ * math.cos((g0 + g1) / 2), y + 1.5 * r_ * math.sin((g0 + g1) / 2)), c_['nhan'], ('right', 'above right', 'below right'), xa=(0.5, 2))
    # nhãn
    tr = v.get('truc', ['$x$', '$y$', '$z$'])
    if tr[0]: V.nhan(T(X1, 0), tr[0], ('below left', 'above left'), xa=(3.5, 6))
    if tr[1]: V.nhan(T(0, Y1), tr[1], ('below left', 'below right'), xa=(3.5, 6))
    if z and len(tr) > 2 and tr[2]: V.nhan(T(*Z(*z)), tr[2], ('right', 'above right', 'below right'), xa=(3, 5))
    for ten, (x, y) in (v.get('diem') or {}).items():
        x_, y_ = _so(x, ts, fns), _so(y, ts, fns); q = T(x_, y_)
        if v.get('cham', False): V.L.append(f'\\fill[mdb diem] {V.p(q)} circle (1.3pt);')
        uu = (('left', 'below left', 'above left') if abs(x_) < 1e-9 and abs(y_) > 1e-9 else ('below left', 'below right', 'above left') if abs(x_) < 1e-9 else ('below right', 'below', 'below left') if abs(y_) < 1e-9 else ())
        V.nhan(q, ten, uu + ('above right', 'above left', 'right', 'above', 'below right', 'left', 'below'))
    so = lambda t_: ('$%g$' % t_).replace('.', '{,}')
    for x in v.get('so_x') or []: V.nhan(T(_so(x, ts, fns), 0), x if isinstance(x, str) and '$' in x else so(_so(x, ts, fns)), ('below', 'below right', 'below left'))
    for k_, txt in (v.get('nhan_ham') or {}).items():
        g_ = fns[k_]; best = None
        for x in np.linspace(a, b, 21)[2:-2]:
            q = T(x, g_(x))
            for uu in ('above left', 'above', 'above right', 'left'):
                kh_, c_, bx = V.thu(q, txt, (uu,), 8.0, (4.0,))
                if best is None or kh_ > best[0]: best = (kh_, q, uu)
        if best: V.nhan(best[1], txt, (best[2],), co=8.0, xa=(4.0,))
    # hình phẳng bên trái (hai hình cạnh nhau): miền trước khi quay
    if cat:
        L_ = den[:, :cat]; oy2, ox2, (xa2, xb2), (ya2, yb2), r2, c2 = _truc(toi[:, :cat])
        if r2 < 0.25 or c2 < 0.2:
            D.qa(f, 'gốc có thêm một hình bên trái (không phải hệ trục) — dung.py CHƯA vẽ hình đó (G1: xem lại, vẽ bổ sung theo đường cũ)')
        else:
            K2 = _khop(L_, ox2, oy2, v, dict(tham, **{k: ts[k] for k in da}), co_dx=False); u2, k2 = K2['u'], K2['k']
            P2 = lambda px, py: T((px - ox - cat) / u, (oy - py) / (u * ky))     # px gốc của hình trái -> tọa độ bản vẽ
            off = lambda x, y: P2(ox2 + u2 * x, oy2 - u2 * k2 * y)
            V2 = [off(x, y) for x, y in zip(xs, ys)]
            if mien: V.B.append(f'\\fill[mdb xam] {V.pl([off(xs[0], 0)] + V2 + [off(xs[-1], 0)])} -- cycle;')
            V.net(V2, 'mdb dothi', the='f2'); V.net([P2(xa2, oy2), P2(xb2, oy2)], 'mdb truc'); V.net([P2(ox2, yb2), P2(ox2, ya2)], 'mdb truc')
            if fp(b) > 0: V.net([off(b, 0), off(b, fp(b))], 'mdb canh')
            if tr[0]: V.nhan(P2(xb2, oy2), tr[0], ('below left',), xa=(3.5,))
            if tr[1]: V.nhan(P2(ox2, ya2), tr[1], ('below left', 'below right'), xa=(3.5,))
            for ten, (x, y) in (v.get('diem') or {}).items():
                x_, y_ = _so(x, ts, fns), _so(y, ts, fns)
                if abs(y_) < 1e-9: V.nhan(off(x_, y_), ten, ('below left', 'below right', 'below'))
            for x in v.get('so_x') or []: V.nhan(off(_so(x, ts, fns), 0), so(_so(x, ts, fns)), ('below', 'below right'))
            for x0 in ([v['thiet_dien']] if isinstance(v.get('thiet_dien'), (int, float, str)) else v.get('thiet_dien') or []):
                x0 = _so(x0, ts, fns); V.net([off(x0, 0), off(x0, fp(x0))], 'mdb canh')
            for k_, txt in (v.get('nhan_ham') or {}).items():
                q = off(a + 0.4 * (b - a), fns[k_](a + 0.4 * (b - a))); V.nhan(q, txt, ('above left', 'left', 'above'), co=8.0, xa=(4.0,))
            ym = (ya + oy) / 2; V.net([P2(xb2 + 10, ym), P2(cat + xa - 10, ym)], 'mdb canh,-{Stealth}', can=False)   # mũi tên: miền phẳng -> khối
    return V.tex()
