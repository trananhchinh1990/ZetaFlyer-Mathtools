"""khoi_dd.py — [12e] mẫu `khoi_dd` của dung.py: KHỐI ĐA DIỆN / KHỐI CÓ THIẾT DIỆN S(x) vuông góc trục Ox (lăng trụ, hộp, chóp, chóp cụt, vòm parabol).

Model khai (CFG/dung.yaml) — chỉ số liệu của ĐỀ (cú pháp trong khung KHUNG['khoi_dd'] của dung.py):
  mau_hinh: khoi_dd
  kieu: lang_tru | chop | vom
  day: {hinh: tam_giac_vuong_can, canh: "a*sqrt(2)"}   # đáy (lang_tru, chop) — hoặc danh sách đỉnh [[u, v], …] trong mặt đáy
  h: "a*sqrt(3)"                                       # chiều cao (lang_tru: hai đáy; chop: đỉnh -> đáy; vom: chiều cao vòm)
  ...
Máy tự làm: vật trên gốc (vùng mực lớn nhất, bỏ nét mảnh thò ra: trục, mũi tên, đường dẫn nhãn) -> bao lồi -> đỉnh bao;
khớp phép chiếu song song (2×3 + dời) bằng cách ghép 4 đỉnh bao với 4 đỉnh mô hình (thử mọi cách), chấm bằng độ trùng bóng, rồi
tinh chỉnh theo độ trùng nét; trục Ox (lăng trụ) dò riêng hướng + chỗ xuyên đáy (gốc vẽ lăng trụ xiên); mặt thấy/khuất theo chiều
của mặt chiếu, chọn chiều trùng nét đứt gốc; mặt nào gốc tô thì tô xám; thiết diện tô kiểu gốc (sọc | xám).
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import bieuthuc as BT   # [12g] tính biểu thức an toàn
import math, itertools
import numpy as np

r2, r3 = math.sqrt(2), math.sqrt(3)


MAC_DINH = []                                                            # [12f] chữ của đề chưa có số -> máy lấy 1 (phép chiếu song song hấp thụ tỉ lệ: hình không đổi)


def _E(x, env):
    if isinstance(x, (int, float)): return float(x)
    NS = {k: getattr(math, k) for k in ('sqrt', 'sin', 'cos', 'tan', 'pi', 'radians', 'atan2', 'hypot')}
    for _ in range(6):
        try: return float(BT.tinh(str(x).replace('^', '**'), dict(NS, **env)))
        except NameError as e:
            ten = getattr(e, 'name', None) or str(e).split("'")[1]
            if not ten.isidentifier() or ten in env: break
            env[ten] = 1.0; MAC_DINH.append(ten)
        except Exception as e: raise SystemExit(f'dung: khoi_dd: không tính được `{x}` ({e})')
    raise SystemExit(f'dung: khoi_dd: không tính được `{x}`')


def chua_biet(v, env):
    """[12f] tên thiết diện chưa có số (chữ đề không cho, model không khai tham_so) -> máy tự đặt theo gốc"""
    if v.get('thiet_dien') is None and v.get('ten_td'): v['thiet_dien'] = 'x'   # có tên đỉnh thiết diện mà quên thiet_dien -> máy coi là thiết diện x
    ds = [v['thiet_dien']] if isinstance(v.get('thiet_dien'), (int, float, str)) else (v.get('thiet_dien') or [])
    out = []
    for x in ds:
        if isinstance(x, str) and x.isidentifier() and x not in env:
            out.append(x)
    return out


def tim_td(D, f, td, khoang, dt, P, env, ten, da_co=()):
    """quét x trong khoảng, chấm cạnh thiết diện td(x) chiếu lên nét gốc (khoảng cách ≤ 2 px) -> các ĐỈNH điểm (cách nhau ≥ 8% khoảng).
    ten: một tên hoặc danh sách tên (theo thứ tự tăng dần của đề, vd [a, x]) -> gán các đỉnh tốt nhất, xếp tăng dần; ghi env + QA"""
    H, W = dt.shape; a, b = khoang; xs = np.linspace(a, b, 161); T_ = np.linspace(0, 1, 30)[:, None]; sc = []
    for x in xs:
        Q = td(x); S = np.vstack([Q[i] * (1 - T_) + Q[(i + 1) % len(Q)] * T_ for i in range(len(Q))]); S = P(S)
        xi = np.clip(np.round(S[:, 0]).astype(int), 0, W - 1); yi = np.clip(np.round(S[:, 1]).astype(int), 0, H - 1)
        sc.append(0.0 if any(abs(x - y) < 0.06 * (b - a) for y in da_co) else float((dt[yi, xi] <= 2).mean()))
    sc = np.array(sc); ds = [ten] if isinstance(ten, str) else list(ten); chon = []
    for i in np.argsort(-sc):
        if len(chon) == len(ds): break
        if all(abs(xs[i] - xs[j]) >= 0.08 * (b - a) for j in chon): chon.append(int(i))
    chon = sorted(chon, key=lambda i: xs[i])
    for t_, i in zip(ds, chon):
        env[t_] = float(xs[i]); print(f'  máy: thiết diện {t_} đặt tại {xs[i]:.3g} theo chỗ gốc vẽ (khớp nét {sc[i]:.0%})')
        if sc[i] < 0.5: D.qa(f, f'thiết diện {t_}: gốc không thấy rõ thiết diện (khớp {sc[i]:.0%}) — máy đặt tại {xs[i]:.3g}; xem ảnh so sánh, cần thì khai số trong tham_so')
    return [env[t_] for t_ in ds]


def _day(spec, env):
    """đáy -> (đỉnh [[u, v]…] theo thứ tự quanh đáy)"""
    if isinstance(spec, list): return np.array([[_E(u, env), _E(v, env)] for u, v in spec], float)
    h = spec.get('hinh'); g = lambda k, d=None: _E(spec[k], env) if k in spec else d
    if h == 'tam_giac_vuong_can': c = g('canh', 1.0); return np.array([[0, 0], [c, 0], [0, c]])
    if h == 'tam_giac_vuong': p, q = g('a', 1.0), g('b', 1.0); return np.array([[0, 0], [p, 0], [0, q]])
    if h == 'tam_giac_deu': c = g('canh', 1.0); return np.array([[0, 0], [c, 0], [c / 2, c * r3 / 2]])
    if h == 'tam_giac': p, q, t = g('a', 1.0), g('b', 1.0), math.radians(g('goc', 60.0)); return np.array([[0, 0], [p, 0], [q * math.cos(t), q * math.sin(t)]])
    if h == 'vuong': c = g('canh', 1.0); return np.array([[0, 0], [c, 0], [c, c], [0, c]])
    if h == 'chu_nhat': p, q = g('a', 1.0), g('b', 1.0); return np.array([[0, 0], [p, 0], [p, q], [0, q]])
    if h in ('hinh_thoi', 'binh_hanh'):
        p = g('canh', g('a', 1.0)); q = g('canh', g('b', p)) if h == 'hinh_thoi' else g('b', p); t = math.radians(g('goc', 60.0))
        return np.array([[0, 0], [p, 0], [p + q * math.cos(t), q * math.sin(t)], [q * math.cos(t), q * math.sin(t)]])
    if h == 'deu':                                                       # đa giác đều n cạnh (đáy chóp đều)
        n = int(g('n', 4)); c = g('canh', 1.0); R = c / (2 * math.sin(math.pi / n))
        return np.array([[R * math.cos(2 * math.pi * k / n + math.pi / n), R * math.sin(2 * math.pi * k / n + math.pi / n)] for k in range(n)])
    raise SystemExit(f'dung: khoi_dd: day.hinh `{h}` chưa có (tam_giac_vuong_can | tam_giac_vuong | tam_giac_deu | tam_giac | vuong | chu_nhat | hinh_thoi | binh_hanh | deu) — hoặc khai danh sách đỉnh')


def mo_hinh(v, env):
    """-> dict: V (n×3), canh [(i, j)], mat [[i…]] (thứ tự quanh mặt), then (chỉ số đỉnh dùng ghép với gốc), truc (điểm, hướng, t0, t1),
       td(x) -> đa giác thiết diện 3D tại x, ten (tên đỉnh), cong (đường cong mẫu: list mảng n×3)"""
    k = v.get('kieu', 'lang_tru'); h = _E(v.get('h', 1), env)
    if k in ('lang_tru', 'hop'):
        D = _day(v.get('day', {'hinh': 'vuong'}), env); n = len(D); c = D.mean(axis=0)
        V = np.r_[np.c_[D, np.zeros(n)], np.c_[D, np.full(n, h)]]
        canh = [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % n) for i in range(n)] + [(i, n + i) for i in range(n)]
        mat = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        td = lambda x: np.c_[D, np.full(n, x)]
        ten = list(v.get('ten', [])) ; ten = ten + [t + "'" for t in ten] if ten and len(ten) == n else ten
        return dict(V=V, canh=canh, mat=mat, then=list(range(2 * n)), td=td, ten=ten, truc=(np.r_[c, 0.0], np.array([0, 0, 1.0]), -0.25 * h, 1.45 * h),
                    dai=h, kieu='lang_tru', cong=[], S=0.5 * abs(sum(D[i][0] * D[(i + 1) % n][1] - D[(i + 1) % n][0] * D[i][1] for i in range(n))))
    if k == 'chop':
        D = _day(v.get('day', {'hinh': 'vuong'}), env); D = D - D.mean(axis=0); n = len(D)
        V = np.r_[[[0, 0, 0]], np.c_[np.full(n, h), D]]                  # đỉnh O ở gốc, trục chóp = Ox, đáy tại x = h (tọa độ y, z)
        canh = [(0, 1 + i) for i in range(n)] + [(1 + i, 1 + (i + 1) % n) for i in range(n)]
        mat = [[1 + i for i in range(n)]] + [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)]
        td = lambda x: np.c_[np.full(n, x), D * x / h]
        return dict(V=V, canh=canh, mat=mat, then=list(range(n + 1)), td=td, ten=list(v.get('ten', [])), truc=(np.zeros(3), np.array([1.0, 0, 0]), 0.0, 1.3 * h),
                    dai=h, kieu='chop', cong=[], S=None)
    if k == 'vom':                                                       # mặt cắt parabol z = h(1 − (2x/r)²), |x| ≤ r/2, kéo dài theo y ∈ [0, dai]
        r = _E(v.get('rong', 1), env); L = _E(v.get('dai', 1), env); xs = np.linspace(-r / 2, r / 2, 41); zs = h * (1 - (2 * xs / r) ** 2)
        V = np.array([[-r / 2, 0, 0], [r / 2, 0, 0], [r / 2, L, 0], [-r / 2, L, 0], [0, 0, h], [0, L, h]], float)
        canh = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5)]
        cong = [np.c_[xs, np.zeros_like(xs), zs], np.c_[xs, np.full_like(xs, L), zs]]
        mat = [[0, 1, 2, 3]]
        td = lambda x: np.array([[x, 0, 0], [x, L, 0], [x, L, h * (1 - (2 * x / r) ** 2)], [x, 0, h * (1 - (2 * x / r) ** 2)]])
        return dict(V=V, canh=canh, mat=mat, then=[0, 1, 2, 3, 4, 5], td=td, ten=list(v.get('ten', [])), truc=None, dai=r, kieu='vom', cong=cong, S=None, vom=(r, L, h))
    raise SystemExit(f'dung: khoi_dd: kieu `{k}` chưa có (lang_tru | chop | vom)')


# ---------------------------------------------------------------- ảnh gốc
def mat_na(a_):
    import cv2
    H, W = a_.shape[:2]; mn = a_.min(axis=2).astype(int); mx = a_.max(axis=2).astype(int)
    muc = ((mn < 200) | (mx - mn > 40)).astype(np.uint8)
    toi = (((mn < 165) & (mx - mn < 60)) | (mx < 110)).astype(np.uint8)
    dac = cv2.dilate(cv2.morphologyEx(((mn < 165) | (mx - mn > 60)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), np.ones((3, 3), np.uint8))
    net = (toi | (((mn < 165) | (mx - mn > 60)) & (1 - dac))).astype(np.uint8)
    m = cv2.morphologyEx(muc, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); obj = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    cs, _ = cv2.findContours(obj, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); fill = np.zeros_like(obj); cv2.drawContours(fill, cs, -1, 1, -1)
    kk = max(9, int(0.04 * max(H, W))); fill = cv2.morphologyEx(fill, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
    n2, l2, s2, _ = cv2.connectedComponentsWithStats(fill, 8); fill = (l2 == 1 + int(np.argmax(s2[1:, 4]))).astype(np.uint8)
    return net, fill


def _dinh_bao(fill):
    import cv2
    cs, _ = cv2.findContours(fill, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); hull = cv2.convexHull(max(cs, key=cv2.contourArea))
    return cv2.approxPolyDP(hull, 0.02 * cv2.arcLength(hull, True), True)[:, 0, :].astype(float)


def _mau(MH):
    """điểm mẫu 3D của mọi cạnh + đường cong + cạnh thiết diện đã khai (để chấm độ trùng nét; thiết diện phân biệt các nghiệm đối xứng)"""
    T = np.linspace(0, 1, 40)[:, None]; V = MH['V']; td = [MH['td'](x) for x in MH.get('xs_td', [])] if MH['kieu'] != 'vom' else []   # vòm không đối xứng nhầm: bỏ thiết diện (x tùy chọn) khỏi phép khớp
    return np.vstack([V[i] * (1 - T) + V[j] * T for i, j in MH['canh']] + MH['cong'] + [Q[i] * (1 - T) + Q[(i + 1) % len(Q)] * T for Q in td for i in range(len(Q))])


def _mau_to(a_, mm, mac_dinh):
    """[03b] màu tô như GỐC (QUY_TAC G0.2, G20.5): trung vị màu các điểm ảnh tô trong vùng (bỏ nét tối, bỏ nền trắng).
    Gốc tô MÀU (độ bão hòa trung vị > 25) -> fill={rgb,255:…}; gốc tô xám/không rõ -> kiểu chuẩn của kho (mac_dinh)."""
    px = a_[mm > 0].astype(int)
    if not len(px): return mac_dinh
    giu = (px.max(axis=1) > 110) & (px.min(axis=1) < 245)                 # bỏ nét/chữ tối (kênh lớn nhất thấp) và nền trắng; màu bão hòa vẫn giữ
    if giu.sum() < 30: return mac_dinh
    c = np.median(px[giu], axis=0)
    if c.max() - c.min() <= 25: return mac_dinh
    return 'fill={rgb,255:red,%d;green,%d;blue,%d}' % tuple(int(round(t)) for t in c)


def khop(net, fill, MH):
    """phép chiếu P(X) = X·Mᵀ + o: ghép đỉnh bao gốc với đỉnh mô hình -> bóng trùng nhất -> tinh chỉnh theo nét"""
    import cv2
    from scipy.optimize import minimize
    H, W = net.shape; dt = cv2.distanceTransform((1 - net).astype(np.uint8), cv2.DIST_L2, 3)
    poly = _dinh_bao(fill); k = len(poly); V = MH['V']; Vk = V[MH['then']]; A3 = np.c_[Vk, np.ones(len(Vk))]; S3 = _mau(MH)
    if MH['cong']: Vk = np.r_[Vk, *[c[::4] for c in MH['cong']]]; A3 = np.c_[Vk, np.ones(len(Vk))]
    def iou(P):
        mm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(mm, cv2.convexHull(np.round(P).astype(np.int32)), 1)
        return (mm & fill).sum() / max(1, (mm | fill).sum())
    def net_khop(M, o, mem=True):
        S = S3 @ M.T + o; x = np.round(S[:, 0]).astype(int); y = np.round(S[:, 1]).astype(int); ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
        d = np.full(len(S), 30.0); d[ok] = dt[y[ok], x[ok]]; return float(np.exp(-(d / 2.5) ** 2).mean()) if mem else float((d <= 3).mean())
    import bo_dem                                                        # [25g] cache bền: cùng ảnh + mô hình + mã nguồn -> lấy M, o đã khớp
    kd = bo_dem.khoa(khop, net, fill, MH); cu = bo_dem.doc('khoi_dd', kd)
    if cu is not None:
        M, o = np.array(cu['M']), np.array(cu['o']); allp = (lambda M, o: np.r_[V, *MH['cong']] @ M.T + o) if MH['cong'] else (lambda M, o: V @ M.T + o)
        return dict(M=M, o=o, iou=iou(allp(M, o)), net=net_khop(M, o, mem=False), dt=dt)
    cands = []; m = len(MH['then'])
    for s in range(k):
        Q = np.array([poly[(s + i) % k] for i in range(4)])
        for perm in itertools.permutations(range(m), 4):
            A = A3[list(perm)]
            try: sol = np.linalg.lstsq(A, Q, rcond=None)[0]
            except np.linalg.LinAlgError: continue
            M, o = sol[:3].T, sol[3]
            if np.linalg.matrix_rank(M) < 2: continue
            P = np.c_[V, np.ones(len(V))] @ sol
            sc = iou(P if not MH['cong'] else np.c_[Vk, np.ones(len(Vk))] @ sol)
            if sc > 0.75: cands.append((sc, M, o))
    if not cands: raise SystemExit('dung: khoi_dd: không ghép được khối của đề vào bóng trên gốc (hình không phải khối này?) — đổi kieu/day hoặc ngoai_mau')
    cands.sort(key=lambda q: -q[0]); cands = cands[:400]
    sc2 = [(0.5 * c[0] + 0.5 * net_khop(c[1], c[2]), c) for c in cands]; top = max(q[0] for q in sc2)
    gan = [c for s_, c in sc2 if s_ >= top - (0.02 if MH['kieu'] == 'lang_tru' else 0.06)]                       # các nghiệm gần bằng nhau (khối đối xứng): chọn theo quy ước vẽ SGK
    def le(c):
        M_, o_ = c[1], c[2]; PV = V @ M_.T + o_; n = len(V) // 2 if MH['kieu'] == 'lang_tru' else 0
        d = 0.0
        if MH['kieu'] == 'lang_tru': d += 1.0 if PV[:n, 1].mean() > PV[n:, 1].mean() else 0.0               # đáy dưới, đáy trên ở trên
        if len(V) > 2 and MH['kieu'] == 'lang_tru': d += 0.5 if PV[0, 0] < PV[1, 0] else 0.0                   # A bên trái B
        if MH['kieu'] == 'lang_tru' and n >= 4: d += 0.25 if PV[n - 1, 1] < PV[0, 1] else 0.0                   # đỉnh cuối (D) ở phía sau (cao hơn A)
        if MH['kieu'] in ('chop', 'vom'):                                 # quy ước SGK: trục z hướng LÊN, trục y hướng sang PHẢI
            uz, uy = M_[:, 2], M_[:, 1]
            d += 1.0 if -uz[1] > 0.7 * np.linalg.norm(uz) else 0.0
            d += 0.5 if uy[0] > 0 else 0.0
        return d + [s_ for s_, cc in sc2 if cc is c][0]
    _, M, o = max(gan, key=le)
    allp = (lambda M, o: np.r_[V, *MH['cong']] @ M.T + o) if MH['cong'] else (lambda M, o: V @ M.T + o)
    dz = MH['kieu'] == 'vom'                                             # vòm: trục z (chiều cao) vẽ THẲNG ĐỨNG theo quy ước SGK -> ghim M[0,2] = 0
    def Mo(p): M_ = p[:6].reshape(2, 3).copy(); M_[0, 2] = 0.0 if dz else M_[0, 2]; return M_, p[6:]
    f = lambda p: -(0.7 * net_khop(*Mo(p)) + 0.3 * iou(allp(*Mo(p))))
    r = minimize(f, np.r_[M.ravel(), o], method='Nelder-Mead', options=dict(maxiter=4000, xatol=0.01, fatol=1e-7))
    M, o = Mo(r.x)
    bo_dem.ghi('khoi_dd', kd, {'M': M.tolist(), 'o': np.asarray(o).tolist()})
    return dict(M=M, o=o, iou=iou(allp(M, o)), net=net_khop(M, o, mem=False), dt=dt)


def truc_xien(net, fill, MH, M, o):
    """lăng trụ: trục Ox ⟂ đáy; gốc thường vẽ lăng trụ XIÊN (cạnh bên không song song trục). Máy tìm NÉT THẲNG thò ra ngoài khối
    (phần trục có mũi tên), lấy đường thẳng đó; O = giữa đoạn trục nằm trong ảnh đáy dưới, điểm h = giữa đoạn nằm trong ảnh đáy trên.
    -> (ảnh O, ảnh điểm h) px | None"""
    import cv2
    H, W = net.shape; ngoai = (net & (1 - cv2.dilate(fill, np.ones((7, 7), np.uint8)))).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(ngoai, 8); best = None
    for i in range(1, n):
        ys, xs = np.nonzero(lab == i)
        if len(xs) < 0.05 * max(H, W): continue
        Pt = np.c_[xs, ys].astype(float); c = Pt.mean(axis=0); u, sv, vt = np.linalg.svd(Pt - c, full_matrices=False)
        if sv[1] > 0 and sv[0] / sv[1] < 6: continue                     # không phải nét thẳng
        e = vt[0]; L = float(np.ptp((Pt - c) @ e))
        ts = np.linspace(-max(H, W), max(H, W), 4 * max(H, W)); q = c + np.outer(ts, e); ok = (q[:, 0] >= 0) & (q[:, 0] < W) & (q[:, 1] >= 0) & (q[:, 1] < H)
        qi = np.clip(np.round(q[ok]).astype(int), 0, [W - 1, H - 1])
        if not fill[qi[:, 1], qi[:, 0]].any(): continue                  # đường thẳng phải xuyên qua khối
        if best is None or L > best[0]: best = (L, c, e)
    if not best: return None
    _, c, e = best; n = len(MH['V']) // 2; PV = MH['V'] @ M.T + o
    def giua(poly):
        ts = np.linspace(-2 * max(H, W), 2 * max(H, W), 8000); q = c + np.outer(ts, e); pc = poly.astype(np.float32).reshape(-1, 1, 2)
        ins = [t for t, qq in zip(ts, q) if cv2.pointPolygonTest(pc, (float(qq[0]), float(qq[1])), False) >= 0]
        return None if not ins else c + e * (min(ins) + max(ins)) / 2
    pO, pH = giua(PV[:n]), giua(PV[n:])
    return None if pO is None or pH is None else (pO, pH)


def _trong(MH):
    """-> hàm q(m×3) -> bool[m]: điểm nằm HẲN bên trong khối (dùng thử tia nhìn)"""
    V = MH['V']; S = float(np.ptp(V, axis=0).max()); tol = 1e-3 * S
    if MH['kieu'] == 'vom':
        r, L, h = MH['vom']
        return lambda q: (np.abs(q[:, 0]) < r / 2 - tol) & (q[:, 1] > tol) & (q[:, 1] < L - tol) & (q[:, 2] > tol) & (q[:, 2] < h * (1 - (2 * q[:, 0] / r) ** 2) - tol)
    from scipy.spatial import ConvexHull
    hu = ConvexHull(V); A, b = hu.equations[:, :3], hu.equations[:, 3]
    return lambda q: ((q @ A.T + b) < -tol).all(axis=1)


def _khuat(MH, w):
    """-> hàm q(m×3) -> bool[m]: điểm bị khối che khi nhìn theo hướng w (tia từ điểm về phía người xem đi vào lòng khối)"""
    tr = _trong(MH); S = float(np.ptp(MH['V'], axis=0).max()); ts = np.linspace(2e-3, 3.0, 300) * S
    def k(q):
        q = np.atleast_2d(q); Q = q[:, None, :] + ts[None, :, None] * w[None, None, :]
        return tr(Q.reshape(-1, 3)).reshape(len(q), len(ts)).any(axis=1)
    return k


def ve(D, pkg, f, v, kt, de):
    """D = module dung"""
    if v.get('kieu') == 'nem':                                           # [12f] khối nêm cắt từ trụ -> nem.py
        import nem; return nem.ve(D, pkg, f, v, kt, de)
    import cv2
    a_ = D.anh(D.goc_png(pkg, f)); H, W = a_.shape[:2]
    tham = dict(v.get('tham_so') or {}); env = {k: (float(x) if isinstance(x, (int, float)) else float(np.mean(x))) for k, x in tham.items()}
    for k, x in tham.items():
        if not isinstance(x, (int, float)): D.qa(f, f'đề không cho {k}: máy lấy {k} = {env[k]:g} (giữa khoảng; phép chiếu song song không đo được — chỉ để vẽ)')
    MAC_DINH.clear(); MH = mo_hinh(v, env); net, fill = mat_na(a_)
    for k_ in ('h', 'rong', 'dai'):                                       # [12f] tên trường dùng được như chữ của đề (nhan_truc: {$h$: h})
        if v.get(k_) is not None and k_ not in env: env[k_] = _E(v[k_], env)
    an_td = chua_biet(v, env)                                            # tên thiết diện chưa có số (sau khi dựng khối): máy đặt theo gốc
    if MAC_DINH: print(f"  máy: đề không cho số của {', '.join(sorted(set(MAC_DINH)))} -> lấy 1 để vẽ (hình chiếu song song không đổi theo tỉ lệ)")
    MH['xs_td'] = [_E(x0, env) for x0 in ([v['thiet_dien']] if isinstance(v.get('thiet_dien'), (int, float, str)) else v.get('thiet_dien') or []) if x0 not in an_td]
    if an_td and MH['kieu'] == 'lang_tru':                               # lăng trụ đối xứng: cần một thiết diện để chọn đúng nghiệm -> thử vài chỗ, giữ phép khớp nét tốt nhất
        K = max((khop(net, fill, dict(MH, xs_td=MH['xs_td'] + [u * MH['dai']])) for u in (0.3, 0.5, 0.7)), key=lambda k_: k_['net'] + 0.5 * k_['iou'])
    else: K = khop(net, fill, MH)
    M, o = K['M'], K['o']
    print(f"  khớp ĐỀ–GỐC: bóng khối theo đề trùng bóng gốc {K['iou']:.0%}, nét trùng {K['net']:.0%}")
    if K['iou'] < 0.9 or K['net'] < 0.6: D.qa(f, f"GỐC KHÁC ĐỀ (hoặc máy khớp sai): bóng {K['iou']:.0%}, nét {K['net']:.0%} — xem ảnh so sánh; đã vẽ ĐÚNG ĐỀ")
    V = MH['V']; c_truc = d_truc = None
    import huong
    ht_ = v.get('he_truc'); ds_ = (['x', 'y', 'z'] if ht_ is True else [c for c in str(ht_) if c in 'xyz']) if ht_ else []
    bo_ = [(_mau(MH)[i:i + 40] @ M.T + o) for i in range(0, len(_mau(MH)), 40)]
    ung = huong.truc_goc(net, bo=bo_) if ds_ else []; mt = huong.muc_tieu(ung, v.get('huong_truc'))
    lb = huong.la_ban(v.get('huong_truc'))
    hd = (lambda at: huong.diem_ten(at, mt) * 3) if mt else (lambda at: huong.diem(at, ung))
    hd0 = (lambda at: huong.diem_ten(at, lb) * 3) if lb else hd                   # chọn phương án rời rạc (chiều x vòm) theo hướng khai thô
    if MH['kieu'] == 'vom':                                              # vòm đối xứng qua x = 0: chiều x theo nét trục gốc; gốc không vẽ trục -> x về phía người xem (SGK)
        pa = [M * np.array([sx, 1, 1]) for sx in (1, -1)]
        M = max(pa, key=lambda M_: (round(hd0({k_: M_[:, 'xyz'.index(k_)] for k_ in ds_}), 2), M_[1, 0] > 0))
    if MH['kieu'] == 'chop' and not v.get('giu_day'):                    # đề không định hướng đáy trong mặt (y, z): xoay đáy cho trục y, z trùng nét trục gốc; không có -> z thẳng đứng, y sang phải
        C = M[:, 1:]; pa = []
        for g_ in np.radians(np.arange(0, 360, 2)):
            for lat in (1.0, -1.0):
                Rm = np.array([[math.cos(g_), -math.sin(g_)], [math.sin(g_), math.cos(g_)]]) @ np.diag([lat, 1.0]); C2 = C @ Rm
                z_ = C2[:, 1] / (np.linalg.norm(C2[:, 1]) + 1e-12); sgk = -z_[1] + (0.2 if C2[0, 0] > 0 else 0)
                pa.append((round(hd({'y': C2[:, 0], 'z': C2[:, 1]}), 2) if (ung or mt) else 0, sgk, Rm, C2))
        _, _, Rm, C2 = max(pa, key=lambda q: (q[0], q[1]))
        M = np.c_[M[:, :1], C2]; V = V.copy(); V[:, 1:] = V[:, 1:] @ Rm; td0 = MH['td']
        MH = dict(MH, V=V, td=lambda x, td0=td0, Rm=Rm: np.c_[td0(x)[:, :1], td0(x)[:, 1:] @ Rm])
    if mt: huong.bao_ten(D, f, {k_: M[:, 'xyz'.index(k_)] for k_ in ds_}, mt)
    elif ds_: huong.bao(D, f, {k_: M[:, 'xyz'.index(k_)] for k_ in ds_}, ung)
    if MH['kieu'] == 'lang_tru' and v.get('truc', True):
        tx = None if v.get('dung') else truc_xien(net, fill, MH, M, o)
        h_ = MH['dai']
        if tx is None:                                                   # lăng trụ đứng / gốc không vẽ trục: trục song song cạnh bên qua tâm đáy
            a2, cxy = M[:, 2].copy(), MH['truc'][0][:2]
            if not v.get('dung'): print('  trục Ox: gốc không có nét trục thò ra ngoài khối -> vẽ trục song song cạnh bên qua tâm đáy')
        else:
            pO, pH = tx; a2 = (pH - pO) / h_; cxy = np.linalg.solve(M[:, :2], pO - o); print('  trục Ox: lấy theo nét trục thò ra ngoài khối trên gốc')
        # đổi biến: ảnh của (0, 0, 1) phải là a2; cạnh bên (ảnh M[:,2]) giữ nguyên -> cạnh bên = (lech, 1) trong 3D
        Lv = M[:, 2].copy(); lech = np.linalg.solve(M[:, :2], Lv - a2) if np.linalg.matrix_rank(M[:, :2]) == 2 else np.zeros(2)
        M = np.c_[M[:, :2], a2]; n = len(V) // 2; V = V.copy(); V[n:, :2] += lech * MH['dai']; MH = dict(MH, V=V)
        td0 = MH['td']; MH['td'] = lambda x, td0=td0, lech=lech: td0(x) + np.r_[lech * x, 0]
        c_truc = np.r_[cxy, 0.0]; d_truc = np.array([0, 0, 1.0])
        if np.linalg.norm(lech) > 0.05 * MH['dai'] and not v.get('dung'): D.qa(f, 'gốc vẽ lăng trụ XIÊN (cạnh bên không song song trục Ox) — giữ như gốc; đề nói lăng trụ đứng thì khai `dung: true`')
    elif MH['truc'] is not None: c_truc, d_truc = MH['truc'][0], MH['truc'][1]
    P = lambda X: np.atleast_2d(X) @ M.T + o
    if an_td:                                                            # [12f] thiết diện chưa có số -> máy đặt theo gốc
        h_ = MH['dai']; kh_ = {'lang_tru': (0.06 * h_, 0.94 * h_), 'chop': (0.05 * h_, 0.97 * h_), 'vom': (-0.45 * h_, 0.45 * h_)}[MH['kieu']]
        MH['xs_td'] += tim_td(D, f, MH['td'], kh_, K['dt'], P, env, an_td, MH['xs_td'])
    U = D.khung_in(kt, f, W, H) / D.PT; T = lambda q: (float(q[0]) * U, -float(q[1]) * U)          # px gốc -> cm (y lên)
    TT = lambda X: [T(q) for q in P(X)]
    Vd = D.Ve(f, f"khoi_dd {MH['kieu']}; bóng {K['iou']:.0%}")
    # mặt thấy / khuất: dấu diện tích có hướng của ảnh mặt; chọn chiều nhìn trùng nét đứt gốc
    PV = P(V); area = lambda idx: 0.5 * sum(PV[idx[i]][0] * PV[idx[(i + 1) % len(idx)]][1] - PV[idx[(i + 1) % len(idx)]][0] * PV[idx[i]][1] for i in range(len(idx)))
    tt = np.linspace(0, 1, 30)[:, None]; dt = K['dt']
    def phu(i, j):                                                       # tỉ lệ mực gốc dọc cạnh (nét liền ≈ 1, nét đứt ≈ 0,5)
        S = PV[i] * (1 - tt) + PV[j] * tt; x = np.clip(np.round(S[:, 0]).astype(int), 0, W - 1); y = np.clip(np.round(S[:, 1]).astype(int), 0, H - 1)
        return float((dt[y, x] <= 1.5).mean())
    def thay(sg): fm = [i for i, m in enumerate(MH['mat']) if sg * area(m) < 0]; return fm, {tuple(sorted(e)) for i in fm for e in zip(MH['mat'][i], MH['mat'][i][1:] + MH['mat'][i][:1])}
    sc_ = []
    for sg in (1, -1):
        fm, ce = thay(sg); vis = [phu(i, j) for i, j in MH['canh'] if tuple(sorted((i, j))) in ce]; hid = [phu(i, j) for i, j in MH['canh'] if tuple(sorted((i, j))) not in ce]
        sc_.append((np.mean(vis) if vis else 0) - (np.mean(hid) if hid else 0))
    sg = 1 if sc_[0] >= sc_[1] else -1; fm, ce = thay(sg)
    # hướng nhìn w (ảnh của w = 0); dấu của w chọn khớp nét đứt gốc (khối đa diện: khớp mặt thấy đã chọn)
    w0 = np.cross(M[0], M[1]); w0 = w0 / np.linalg.norm(w0); TTm = np.linspace(0.05, 0.95, 9)[:, None]
    def diem_canh(i, j): return V[i] * (1 - TTm) + V[j] * TTm
    def cham_w(w):
        kh = _khuat(MH, w); vis, hid = [], []
        for i, j in MH['canh']:
            (hid if kh(diem_canh(i, j)).mean() > 0.5 else vis).append(phu(i, j))
        return (np.mean(vis) if vis else 0) - (np.mean(hid) if hid else 0)
    if MH['kieu'] == 'vom':
        w = w0 if cham_w(w0) >= cham_w(-w0) else -w0
    else:
        dong = lambda w: sum((_khuat(MH, w)(diem_canh(i, j)).mean() <= 0.5) == (tuple(sorted((i, j))) in ce) for i, j in MH['canh'])
        w = w0 if dong(w0) >= dong(-w0) else -w0
    KH = _khuat(MH, w)
    def tach(X, kieu_thay='mdb canh', kieu_khuat='mdb phu', cuoi=None):
        """vẽ đường 3D X (m×3) tách đoạn thấy / khuất theo tia nhìn; cuoi = kiểu cho đoạn THẤY cuối cùng (mũi tên trục)"""
        X = np.asarray(X, float); thang = len(X) == 2 or np.linalg.matrix_rank(X[1:] - X[0], tol=1e-9 * (1 + np.abs(X).max())) <= 1
        if len(X) == 2: X = X[0] + (X[1] - X[0]) * np.linspace(0, 1, 60)[:, None]
        k = KH(X); cat = [0] + [i for i in range(1, len(X)) if k[i] != k[i - 1]] + [len(X)]
        for a0, b0 in zip(cat, cat[1:]):
            seg = X[max(0, a0 - 1) if a0 else 0: b0]
            if len(seg) < 2: continue
            if thang: seg = seg[[0, -1]]                                 # đường thẳng: chỉ ghi hai đầu đoạn
            Vd.net(TT(seg), kieu_khuat if k[a0] else (cuoi if (cuoi and b0 == len(X)) else kieu_thay))
    # tô mặt nào gốc tô
    for i, m in enumerate(MH['mat']):
        poly = np.round(PV[m]).astype(np.int32); mm = np.zeros((H, W), np.uint8); cv2.fillPoly(mm, [poly], 1); mm = cv2.erode(mm, np.ones((7, 7), np.uint8))
        for x0 in MH['xs_td']:                                           # bỏ phần thiết diện (thiết diện tô màu nằm trong ảnh mặt)
            if np.allclose(V[m][:, 0 if MH['kieu'] in ('chop', 'vom') else 2], x0): continue          # mặt chính là thiết diện (đáy chóp tại x = b)
            cv2.fillPoly(mm, [np.round(P(MH['td'](x0))).astype(np.int32)], 0)
        if mm.sum() < 50: continue
        px = a_[mm > 0].astype(int); to = ((px.max(axis=1) - px.min(axis=1) > 35) | (px.min(axis=1) < 225)).mean()
        if to > 0.5: Vd.B.append(f'\\fill[{_mau_to(a_, mm, "mdb xam")}] {Vd.pl(TT(V[m]))} -- cycle;')
    # thiết diện
    import quay_ox as Qx
    ds_td = [_E(x0, env) for x0 in ([v['thiet_dien']] if isinstance(v.get('thiet_dien'), (int, float, str)) else v.get('thiet_dien') or [])]
    kieu_ds = [v.get('kieu_td') or Qx._kieu_to(a_, D, [tuple(q) for q in P(MH['td'](x0))]) or 'xam' for x0 in ds_td]
    if 'xam' in kieu_ds and not v.get('kieu_td'): kieu_ds = ['xam'] * len(ds_td)   # nhiều thiết diện: một cái tô màu -> cả loạt cùng kiểu (thiết diện tùy chọn x có thể lệch chỗ gốc)
    for x0, kieu in zip(ds_td, kieu_ds):
        Q = MH['td'](x0); cm = TT(Q)
        if kieu != 'soc':                                                # [03b] thiết diện tô: màu như gốc (gốc xám -> mdb xam2)
            mt = np.zeros((H, W), np.uint8); cv2.fillPoly(mt, [np.round(P(Q)).astype(np.int32)], 1); mt = cv2.erode(mt, np.ones((7, 7), np.uint8))
        Vd.B.append((f'\\fill[pattern=north east lines] ' if kieu == 'soc' else f'\\fill[{_mau_to(a_, mt, "mdb xam2")}] ') + f'{Vd.pl(cm)} -- cycle;')
        if kieu == 'soc': Vd.soc.append(cm)
        for i in range(len(Q)):
            j = (i + 1) % len(Q); mid = (Q[i] + Q[j]) / 2
            # cạnh thiết diện nằm trên mặt bên nào: mặt có khoảng cách nhỏ nhất (lăng trụ/chóp: mặt bên thứ i); thấy nếu mặt đó thấy
            ben = 2 + i if MH['kieu'] == 'lang_tru' else (1 + i if MH['kieu'] == 'chop' else None)
            Vd.net([cm[i], cm[j]], 'mdb canh' if (ben is None or ben in fm) else 'mdb phu')
    # [12f] điểm neo của mọi nhãn (để nhãn không đứng gần điểm khác hơn điểm của mình)
    ct_, dt_ = (c_truc, d_truc) if c_truc is not None else ((np.zeros(3), np.array([1.0, 0, 0])) if MH['kieu'] == 'chop' else (None, None))
    Vd.neo = [T(P(q)[0]) for q in V[:len(MH['ten'])]] + ([T(P(ct_ + _E(t, env) * dt_)[0]) for t in (v.get('nhan_truc') or {}).values()] if ct_ is not None else [])
    if v.get('he_truc'): Vd.neo.append(T(P(np.zeros(3))[0]))
    # hệ trục Oxyz (gốc vẽ đủ ba trục): đoạn trong khối nét đứt, đoạn ngoài liền, mũi tên ở đầu
    ht = v.get('he_truc')
    if ht:
        ht = ht if isinstance(ht, dict) else {}
        S_ = float(np.ptp(V, axis=0).max()); mn, mx = V.min(axis=0), V.max(axis=0)
        kq_ = huong.khop_truc({k_: M[:, 'xyz'.index(k_)] for k_ in ds_}, ung)    # [12f] độ dài trục theo nét trục gốc
        for k_, e in [(k_, np.eye(3)['xyz'.index(k_)]) for k_ in ds_]:
            i_ = 'xyz'.index(k_); r_ = max(abs(mn[i_]), mx[i_])
            t0, t1 = ht.get(k_, huong.doan_truc(P, M, k_, kq_, ung, (-0.25 * r_ - 0.05 * S_, max(1.3 * mx[i_], 0.3 * S_))))
            t0, t1 = _E(t0, env), _E(t1, env); X = np.outer(np.linspace(t0, t1, 120), e)
            tach(X, 'mdb canh', 'mdb phu', cuoi='mdb truc'); Vd.nhan(T(P(X[-1])[0]), f'${k_}$', ('right', 'above right', 'above', 'below right'))
        Vd.nhan(T(P(np.zeros(3))[0]), '$O$', ('left', 'above left', 'below left'))
        c_truc = None if MH['kieu'] != 'lang_tru' else c_truc
        if MH['kieu'] == 'chop': c_truc, d_truc, MH = np.zeros(3), np.array([1.0, 0, 0]), dict(MH, truc=None)
    # trục
    if c_truc is not None and MH['truc'] is not None and not (ht and MH['kieu'] != 'lang_tru'):
        t0, t1 = (MH['truc'][2], MH['truc'][3]); dai = MH['dai']
        ra = (lambda t: c_truc + t * d_truc)
        if MH['kieu'] == 'lang_tru':
            Vd.net(TT(np.array([ra(t0), ra(0)])), 'mdb canh'); Vd.net(TT(np.array([ra(0), ra(dai)])), 'mdb phu'); Vd.net(TT(np.array([ra(dai), ra(t1)])), 'mdb truc')
        else:
            Vd.net(TT(np.array([ra(0), ra(dai)])), 'mdb phu'); Vd.net(TT(np.array([ra(dai), ra(t1)])), 'mdb truc')
    # cạnh + đường cong
    for i, j in MH['canh']:
        if MH['kieu'] == 'vom':
            if (i, j) == (4, 5):                                         # đường sinh viền (pháp tuyến mặt parabol ⟂ hướng nhìn) thay cho đường đỉnh
                r_, L_, h_ = MH['vom']; xs_ = -w[2] * r_ ** 2 / (8 * h_ * w[0]) if abs(w[0]) > 1e-9 else 0.0
                if abs(xs_) < r_ / 2:
                    zs_ = h_ * (1 - (2 * xs_ / r_) ** 2); Vd.net(TT(np.array([[xs_, 0, zs_], [xs_, L_, zs_]])), 'mdb canh'); continue
            tach(V[[i, j]]); continue
        Vd.net(TT(V[[i, j]]), 'mdb canh' if tuple(sorted((i, j))) in ce or not MH['mat'] else 'mdb phu')
    for c in MH['cong']: tach(c)
    # nhãn
    HU = {'right': 0, 'above right': 45, 'above': 90, 'above left': 135, 'left': 180, 'below left': 225, 'below': 270, 'below right': 315}
    tam = PV.mean(axis=0)
    if MH['ten'] and MH['kieu'] == 'lang_tru' and not v.get('giu_ten'):  # [12f] quy ước SGK: A = đỉnh đáy dưới phía trước–trái, B kế bên phải -> máy xoay vòng / đảo tên
        n_ = len(V) // 2; t0_ = list(v.get('ten'))[:n_]
        if len(t0_) == n_:
            pv = PV[:n_]; bot = max(range(n_), key=lambda i: pv[i][1] - 0.35 * pv[i][0]); nxt = (bot + 1) % n_; prv = (bot - 1) % n_
            chieu = 1 if pv[nxt][0] - pv[bot][0] >= pv[prv][0] - pv[bot][0] else -1
            moi = [None] * n_
            k0 = min(range(n_), key=lambda i: t0_[i])                    # vòng tên bắt đầu từ chữ đầu bảng chữ cái (A)
            for j in range(n_): moi[(bot + chieu * j) % n_] = t0_[(k0 + j) % n_]
            if moi != t0_: print(f"  máy: đặt tên đáy theo quy ước SGK (A trước–trái, B bên phải): {''.join(moi)}")
            MH = dict(MH, ten=moi + [t + "'" for t in moi])
    for ten, q in zip(MH['ten'], V):                                     # tên đỉnh: đặt về phía NGOÀI khối (hướng từ tâm ảnh khối ra đỉnh)
        pq = P(q)[0]; g = math.degrees(math.atan2(-(pq[1] - tam[1]), pq[0] - tam[0])) % 360
        uu = tuple(sorted(HU, key=lambda k_: min(abs(HU[k_] - g), 360 - abs(HU[k_] - g))))
        Vd.nhan(T(pq), f'${ten}$' if '$' not in ten else ten, uu)
    for ten, q in (v.get('chu') or {}).items():                          # chữ khác ghi trên gốc, tọa độ mô hình (lăng trụ: [u, v, độ cao]; chóp: [x, y, z])
        Vd.nhan(T(P(np.array([_E(c, env) for c in q]))[0]), ten, ('above', 'right', 'left', 'below'), xa=(1, 3))
    for ten, t in (v.get('nhan_truc') or {}).items():                    # chữ ghi trên trục Ox tại x = t (O, x, h…)
        if c_truc is None or (ht and ten.strip('$ ') == 'O'): continue   # he_truc đã ghi O
        q = T(P(c_truc + _E(t, env) * d_truc)[0]); Vd.L.append(f'\\fill[mdb diem] {Vd.p(q)} circle (1.2pt);'); Vd.nhan(q, ten, ('right', 'left', 'above right', 'below right') if MH['kieu'] == 'lang_tru' else ('below', 'below right', 'above', 'right'))
    if isinstance(v.get('nhan_td'), dict):                              # nhiều thiết diện: {nhãn: x} ghi giữa thiết diện; {nhãn: {x: .., chi: true}} ghi dưới + mũi tên
        for ten, x0 in v['nhan_td'].items():
            chi = isinstance(x0, dict) and x0.get('chi'); x0 = _E(x0['x'] if isinstance(x0, dict) else x0, env); Q = P(MH['td'](x0)); cx = Q.mean(axis=0)
            tren = (cx + np.mean(sorted(Q, key=lambda q: q[1])[:2], axis=0)) / 2; duoi = (cx + np.mean(sorted(Q, key=lambda q: q[1])[-2:], axis=0)) / 2
            if chi:                                                      # nhãn dưới thiết diện, mũi tên chỉ vào nửa dưới (nửa trên/giữa để cho nhãn trục)
                lo = max(Q, key=lambda q: q[1]); lab = T((duoi[0], lo[1] + 0.12 * H)); Vd.net([lab, T(duoi)], 'mdb canh,-{Stealth[length=1.6mm]}', can=False); Vd.nhan(lab, ten, ('below',), xa=(1, 2))
            else: Vd.nhan(T(tren if MH['kieu'] == 'chop' else cx), ten, ('above', 'right', 'left', 'below'), xa=(0.5, 2))   # chóp: trục Ox đi qua tâm -> ghi ở nửa trên
    elif v.get('nhan_td') and v.get('thiet_dien') is not None and MH['kieu'] == 'vom':   # vòm: nhãn giữa thiết diện (như SGK)
        Vd.nhan(T(P(MH['td'](_E(v['thiet_dien'] if not isinstance(v['thiet_dien'], list) else v['thiet_dien'][0], env))).mean(axis=0)), v['nhan_td'], ('above', 'right', 'left', 'below'), xa=(0.5, 2))
    elif v.get('nhan_td') and v.get('thiet_dien') is not None:
        x0 = _E(v['thiet_dien'] if not isinstance(v['thiet_dien'], list) else v['thiet_dien'][0], env); Q = P(MH['td'](x0)); cx = Q.mean(axis=0)
        far = max(Q, key=lambda q: q[0]); tip = T((cx + far) / 2); lab = T((far[0] + 0.08 * W, far[1] - 0.06 * H))
        Vd.net([lab, tip], 'mdb canh,-{Stealth[length=1.6mm]}', can=False); Vd.nhan(lab, v['nhan_td'], ('right', 'above right'), xa=(1.5, 3))
    if MH['kieu'] == 'lang_tru' and MH['S'] and v.get('h') is not None:
        D.so_dap_an(f, 'thể tích S·h theo đề', MH['S'] * MH['dai'], de)
    return Vd.tex()
