"""nem.py — [12f] dạng `nem` của mẫu `khoi_dd` (dung.py): KHỐI NÊM cắt từ hình trụ (N3).

Mô hình (hệ trục theo lời giải SGK): đáy là nửa hình tròn x² + y² ≤ R², y ≥ 0 (đường kính nằm trên Ox, tâm O);
mặt cắt đi qua đường kính, tạo với đáy góc α: z = y·tan α. Thiết diện vuông góc Ox tại x: tam giác vuông M(x;0;0), N(x;√(R²−x²);0),
P(x;√(R²−x²);√(R²−x²)·tan α) vuông tại N. Thể tích (2/3)·R³·tan α.

Model khai (CFG/dung.yaml):
  mau_hinh: khoi_dd
  kieu: nem
  R: 6                    # bán kính đáy (chữ của đề -> tham_so)
  goc: 30                 # góc giữa mặt cắt và đáy (độ) — HOẶC  cao: 10  (độ cao mặt cắt tại mép y = R, tức tan α = cao / R)
  tru: 10                 # gốc vẽ cả hình trụ chứa nêm: chiều cao trụ (bỏ -> không vẽ trụ)
  thiet_dien: x           # hoành độ thiết diện gốc vẽ; ten_td: [M, N, P] tên ba đỉnh như gốc
  diem: {A: [-R, 0, 0], B: [R, 0, 0], O: [0, 0, 0]}   # điểm có tên + chấm trên gốc (tọa độ mô hình)
  he_truc: [x, y]         # các trục gốc vẽ (true = x, y, z)
  nhan_goc: $\\alpha$     # gốc ghi góc α (mặt cắt – đáy) ở thiết diện: máy vẽ cung + chữ tại đỉnh trên đường kính
  mat_phang: day          # gốc vẽ tấm phẳng (ảnh dựng 3D): day = mặt đáy, cat = mặt cắt, true = cả hai (hình bình hành xám nhạt)
Máy: nét gốc theo tương phản cục bộ (bỏ nền xám, mặt phẳng tô bóng); phép chiếu song song, ảnh trục z THẲNG ĐỨNG (SGK), dò thô theo
góc nhìn (phương vị × độ cao) rồi tinh chỉnh theo độ trùng nét; x hướng về người xem; nét khuất theo tia nhìn (trụ coi là vỏ trong suốt:
nét trụ khuất theo trụ, nét nêm khuất theo nêm); đối chiếu thể tích với đáp án.
"""
import math
import numpy as np


def _E(x, env):
    import khoi_dd
    return khoi_dd._E(x, env)


def net_goc(a_):
    """nét = điểm tối hơn nền cục bộ ≥ 35 (nền: trung vị cửa sổ lớn) — bỏ nền xám / mặt phẳng tô bóng, giữ nét đen, nét xám, nét màu mảnh"""
    import cv2
    mn = a_.min(axis=2).astype(np.uint8); H, W = mn.shape; k = max(15, (int(0.05 * max(H, W)) // 2) * 2 + 1)
    nen = cv2.medianBlur(mn, k).astype(int); d = ((nen - mn.astype(int)) > 35).astype(np.uint8)
    mau = ((a_.max(axis=2).astype(int) - a_.min(axis=2).astype(int)) > 70).astype(np.uint8)   # nét màu đậm
    d = d | (mau & (1 - cv2.morphologyEx(mau, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))))
    return d


class Nem:
    def __init__(s, R, t, tru=None, sy=1):
        s.R, s.t, s.tru, s.sy = float(R), float(t), (float(tru) if tru else None), sy   # sy = -1: nêm nằm phía y ≤ 0
        th = np.linspace(0, math.pi, 90); s.th = th
        s.ban = np.c_[s.R * np.cos(th), sy * s.R * np.sin(th), np.zeros_like(th)]                 # nửa đường tròn đáy
        s.tren = np.c_[s.R * np.cos(th), sy * s.R * np.sin(th), s.R * np.sin(th) * s.t]           # cung elip của mặt cắt
        s.kinh = np.array([[-s.R, 0, 0], [s.R, 0, 0.0]])
        if s.tru:
            T = np.linspace(0, 2 * math.pi, 180); s.T = T
            s.day = np.c_[s.R * np.cos(T), s.R * np.sin(T), np.zeros_like(T)]; s.nap = s.day + [0, 0, s.tru]
    def V(s): return s.R ** 3 * s.t * 2 / 3
    def td(s, x):
        Y = math.sqrt(max(0.0, s.R ** 2 - x ** 2)); return np.array([[x, 0, 0], [x, s.sy * Y, 0], [x, s.sy * Y, Y * s.t]])
    def trong_nem(s, q, tol):
        y = s.sy * q[:, 1]; return (q[:, 0] ** 2 + q[:, 1] ** 2 < (s.R - tol) ** 2) & (y > tol) & (q[:, 2] > tol) & (q[:, 2] < y * s.t - tol)
    def trong_tru(s, q, tol):
        return (q[:, 0] ** 2 + q[:, 1] ** 2 < (s.R - tol) ** 2) & (q[:, 2] > tol) & (q[:, 2] < s.tru - tol)
    def vien(s, M):
        """hai đường sinh viền của trụ: ảnh trục z thẳng đứng -> điểm đáy có hoành độ ảnh lớn / nhỏ nhất"""
        g = math.atan2(M[0, 1], M[0, 0]); return [np.array([[s.R * math.cos(a), s.R * math.sin(a), 0], [s.R * math.cos(a), s.R * math.sin(a), s.tru]]) for a in (g, g + math.pi)]
    def mau(s, M):
        L = [s.ban, s.tren, s.kinh[0] + (s.kinh[1] - s.kinh[0]) * np.linspace(0, 1, 40)[:, None]]
        if s.tru: L += [s.day, s.nap] + [v[0] + (v[1] - v[0]) * np.linspace(0, 1, 40)[:, None] for v in s.vien(M)]
        return np.vstack(L)


def khop(net, N, seeds=None, wr=0.4, truc=None):
    """-> (M 2×3 với M[0,2] = 0, o, độ trùng nét, dt): chấm = 0,6·(nét đề rơi trên mực gốc) + 0,4·(mực gốc có nét đề gần) — vế sau
    chặn nghiệm co nhỏ; ảnh thu về ≤ 360 px khi dò; dò thô theo góc nhìn (phương vị × độ cao × cỡ) rồi Nelder–Mead"""
    import cv2
    from scipy.optimize import minimize
    H, W = net.shape; k = min(1.0, 360.0 / max(H, W)); h, w = max(8, int(H * k)), max(8, int(W * k))
    nk = (cv2.resize(net.astype(np.uint8) * 255, (w, h), interpolation=cv2.INTER_AREA) > 40).astype(np.uint8)
    dt = cv2.distanceTransform((1 - nk).astype(np.uint8), cv2.DIST_L2, 3); ys, xs = np.nonzero(nk)
    rng = np.random.default_rng(0); sel = rng.choice(len(xs), min(1500, len(xs)), replace=False); gx, gy = xs[sel], ys[sel]
    cx, cy = np.median(xs), np.median(ys); ext = max(np.percentile(xs, 95) - np.percentile(xs, 5), np.percentile(ys, 95) - np.percentile(ys, 5))
    def diem(M, o, mem=True, sg=2.0, wr_=None):
        wr2 = wr if wr_ is None else wr_
        S = N.mau(M) @ M.T + o; x = np.round(S[:, 0]).astype(int); y = np.round(S[:, 1]).astype(int); ok = (x >= 0) & (x < w) & (y >= 0) & (y < h)
        d = np.full(len(S), 40.0); d[ok] = dt[y[ok], x[ok]]
        if not mem: return float((d <= 2).mean())
        p_ = float(np.exp(-(d / sg) ** 2).mean())
        im = np.zeros((h, w), np.uint8); cv2.polylines(im, [np.round(S).astype(np.int32).reshape(-1, 1, 2)], False, 1)
        dm = cv2.distanceTransform((1 - im).astype(np.uint8), cv2.DIST_L2, 3); r_ = float(np.exp(-(dm[gy, gx] / sg) ** 2).mean())
        return (1 - wr2) * p_ + wr2 * r_
    def Mo(p): return np.array([[p[0], p[1], 0.0], [p[2], p[3], p[4]]]), p[5:7]
    import huong
    def ht_(M):                                                          # [12f] hướng trục theo gốc (chiều x tự do: nêm đối xứng)
        if not truc or not truc[1]: return 0.0
        ds, ung, mt = truc
        if mt: lb = huong.la_ban(mt); return max(huong.diem_ten({k_: (M * [sx, 1, 1])[:, 'xyz'.index(k_)] for k_ in lb}, lb) for sx in (1, -1))   # hướng khai (thô) chỉ để chọn phương án
        return max(huong.diem({k_: (M * [sx, 1, 1])[:, 'xyz'.index(k_)] for k_ in ds}, ung) for sx in (1, -1)) / len(ds)
    f = lambda p: -(diem(*Mo(p)) + 0.15 * ht_(Mo(p)[0])) if p[4] < 0 else 1.0                    # z lên (ảnh y giảm)
    tam = np.array([0, N.sy * N.R * 0.4 * (0 if N.tru else 1), (N.tru or N.R * N.t) * 0.4])
    import bo_dem, inspect                                                # [25g] cache bền: cùng ảnh + mô hình + mã nguồn -> lấy M, o đã khớp
    kd = bo_dem.khoa(khop, net, N.__dict__, seeds, wr, truc, inspect.getsource(huong)); cu = bo_dem.doc('nem', kd)
    if cu is not None: return _ket_khop(net, N, np.array(cu['M']), np.array(cu['o']), k, H, W)
    cands = []                                                           # dò thô: mỗi góc nhìn × cỡ -> dời tốt nhất bằng tương quan chuẩn hóa (matchTemplate)
    G = cv2.GaussianBlur(nk.astype(np.float32), (0, 0), 3.0); nG = float(np.linalg.norm(G))
    for az in np.radians(np.arange(0, 360, 10)):
        for el in np.radians([8, 14, 20, 26, 33, 40, 48]):
            M1 = np.array([[math.cos(az), math.sin(az), 0], [math.sin(az) * math.sin(el), -math.cos(az) * math.sin(el), -math.cos(el)]])
            S1 = N.mau(M1) @ M1.T
            for sc_ in ext / (2.0 * N.R) * np.geomspace(0.5, 2.2, 9):
                S = S1 * sc_; mn_ = S.min(axis=0) - 6; S = S - mn_; tw, th_ = int(S[:, 0].max()) + 7, int(S[:, 1].max()) + 7
                if tw >= w or th_ >= h or tw < 8 or th_ < 8: continue
                tp = np.zeros((th_, tw), np.uint8); cv2.polylines(tp, [np.round(S).astype(np.int32).reshape(-1, 1, 2)], False, 1)
                tp = cv2.GaussianBlur(tp.astype(np.float32), (0, 0), 3.0)
                rr = cv2.matchTemplate(G, tp, cv2.TM_CCORR); _, mv, _, ml = cv2.minMaxLoc(rr); mv = mv / (np.linalg.norm(tp) * nG)   # cosin với CẢ ảnh: thiếu/thừa nét đều bị trừ
                M = M1 * sc_; cands.append((mv, M, np.array(ml, float) - mn_))
    cands = [(c[0] + 0.15 * ht_(c[1]), *c[1:]) for c in cands]
    if seeds: cands = [(diem(M * k, o * k, sg=6.0), M * k, o * k) for M, o in seeds] + cands
    cands.sort(key=lambda c: -c[0]); ket = []
    for sc, M, o in cands[:10]:
        f4 = lambda p: -(diem(*Mo(p), sg=5.0) + 0.15 * ht_(Mo(p)[0])) if p[4] < 0 else 1.0              # hai bậc: chấm mềm σ = 5 rồi σ = 2
        r = minimize(f4, np.r_[M[0, :2], M[1], o], method='Nelder-Mead', options=dict(maxiter=1500, xatol=0.05, fatol=1e-6))
        ket.append((-f(r.x), r.x))
    ket.sort(key=lambda c: -c[0]); k2 = []
    for _, x_ in ket[:3]:   # [18b] tinh chỉnh chỉ 3 ứng viên tốt nhất sau dò thô (kết quả ca kiểm không đổi, 105 s -> 79 s)
        r = minimize(f, x_, method='Nelder-Mead', options=dict(maxiter=2500, xatol=0.02, fatol=1e-7)); k2.append((-r.fun, *Mo(r.x)))
    ket = k2
    sc, M, o = max(ket, key=lambda c: c[0])
    bo_dem.ghi('nem', kd, {'M': np.asarray(M).tolist(), 'o': np.asarray(o).tolist()})
    return _ket_khop(net, N, M, o, k, H, W)


def _ket_khop(net, N, M, o, k, H, W):
    """phần cuối của khop (sau tối ưu): chuẩn hóa chiều x, đổi về cỡ ảnh gốc, độ trùng nét"""
    import cv2
    if M[1, 0] < 0: M = M * np.array([-1.0, 1, 1])                       # nêm đối xứng qua x = 0: x hướng về người xem (ảnh đi xuống)
    M, o = M / k, o / k
    full = cv2.distanceTransform((1 - net).astype(np.uint8), cv2.DIST_L2, 3)
    S = N.mau(M) @ M.T + o; x = np.clip(np.round(S[:, 0]).astype(int), 0, W - 1); y = np.clip(np.round(S[:, 1]).astype(int), 0, H - 1)
    return M, o, float((full[y, x] <= 3).mean()), full


def ve(D, pkg, f, v, kt, de, Vd_ten='khoi_dd nem'):
    a_ = D.anh(D.goc_png(pkg, f)); H, W = a_.shape[:2]
    tham = dict(v.get('tham_so') or {}); env = {k: (float(x) if isinstance(x, (int, float)) else float(np.mean(x))) for k, x in tham.items()}
    for k, x in tham.items():
        if not isinstance(x, (int, float)): D.qa(f, f'đề không cho {k}: máy lấy {k} = {env[k]:g} (chỉ để vẽ)')
    import khoi_dd as KD0; KD0.MAC_DINH.clear()
    R = _E(v.get('R', 1), env); env.setdefault('R', R)
    if isinstance(v.get('goc'), str) and not KD0.chua_biet({'thiet_dien': []}, env) and v['goc'].isidentifier() and v['goc'] not in env: env[v['goc']] = 30.0; KD0.MAC_DINH.append(v['goc'] + ' (góc, lấy 30°)')
    if v.get('goc') is not None: t = math.tan(math.radians(_E(v['goc'], env)))
    elif v.get('cao') is not None: t = _E(v['cao'], env) / R
    else: raise SystemExit('dung: khoi_dd nem: khai `goc` (độ) hoặc `cao` (độ cao mặt cắt tại mép đáy)')
    if KD0.MAC_DINH: print(f"  máy: đề không cho số của {', '.join(sorted(set(KD0.MAC_DINH)))} -> lấy giá trị mặc định để vẽ (hình chiếu song song không đổi theo tỉ lệ)")
    net = net_goc(a_); kq = []
    import huong
    ht = v.get('he_truc'); ds = (['x', 'y', 'z'] if ht is True else [c for c in str(ht) if c in 'xyz']) if ht else []
    ung0 = huong.truc_goc(net) if ds else []; mt = huong.muc_tieu(ung0, v.get('huong_truc')); khai = v.get('huong_truc')                             # nét thẳng dài của gốc (gồm cả đường sinh trụ): ràng buộc hướng khi khớp
    for sy in (1, -1):                                                   # nêm phía y ≥ 0 hay y ≤ 0 (đề không định; gốc quyết)
        for tr_ in ([_E(v['tru'], env), None] if v.get('tru') else [None]) if 'tru' in v else [None, 2.0 * R]:   # [12f] có vẽ trụ hay không: khai thì thử cả hai, không khai thì máy thử trụ cao 2R
            hs_ = [tr_] if tr_ is None or v.get('tru') else [R, 1.5 * R, 2.0 * R, 3.0 * R]
            for h_ in hs_:
                N_ = Nem(R, t, h_, sy); kq.append((khop(net, N_, truc=(ds, ung0, khai)), N_))
    import cv2
    ys_, xs_ = np.nonzero(net); sel_ = np.random.default_rng(1).choice(len(xs_), min(3000, len(xs_)), replace=False); gx_, gy_ = xs_[sel_], ys_[sel_]
    def _f1(M_, o_, N_, p_):                                             # F1 = cân bằng 'nét đề trên mực gốc' và 'mực gốc có nét đề' -> chọn có/không trụ đúng
        im = np.zeros(net.shape, np.uint8); S = N_.mau(M_) @ M_.T + o_
        for a0 in range(0, len(S), 90): cv2.polylines(im, [np.round(S[a0:a0 + 90]).astype(np.int32).reshape(-1, 1, 2)], False, 1)
        dm = cv2.distanceTransform((1 - im).astype(np.uint8), cv2.DIST_L2, 3); r_ = float((dm[gy_, gx_] <= 3).mean())
        return 2 * p_ * r_ / max(1e-9, p_ + r_)
    def phuong_an(K, N_):                                                # [12f] hướng theo gốc: thử chiều x (nêm đối xứng qua x = 0), chấm trục trùng nét trục gốc
        M_, o_, sc_, _ = K; sc_ = _f1(M_, o_, N_, sc_); ung = huong.truc_goc(net, bo=[P_ @ M_.T + o_ for P_ in (N_.ban, N_.tren, N_.kinh)] + ([N_.day @ M_.T + o_, N_.nap @ M_.T + o_] if N_.tru else []))
        tot = []
        for sx in (1, -1):
            Mx = M_ * np.array([sx, 1, 1]); at = {k_: Mx[:, 'xyz'.index(k_)] for k_ in ds}
            tot.append(((huong.diem_ten(at, huong.la_ban(khai)) * len(ds) if khai else huong.diem(at, ung)) if ds else 0.0, (1 if Mx[1, 0] > 0 else 0) + (1 if (Mx[0, 1] * N_.sy) > 0 else 0), Mx))   # gốc không có trục -> x về phía người xem, y sang phải   # gốc không có trục -> x về phía người xem
        h_, _, Mx = max(tot, key=lambda q: (round(q[0], 2), q[1])); return sc_ + 0.05 * h_, Mx, ung
    best = None
    for K, N_ in kq:
        d_, Mx, ung = phuong_an(K, N_)
        if best is None or d_ > best[0]: best = (d_, K, N_, Mx, ung)
    _, (M, o, sc, dt), N, M, ung = best
    if bool(N.tru) != bool(v.get('tru')): print(f"  máy: {'gốc có vẽ hình trụ chứa nêm -> vẽ trụ' if N.tru else 'gốc KHÔNG vẽ hình trụ -> bỏ trụ (khai tru bị bỏ qua)'}")
    print(f'  khớp ĐỀ–GỐC: nét của đề trùng nét gốc {sc:.0%}')
    if sc < 0.6: D.qa(f, f'GỐC KHÁC ĐỀ (hoặc máy khớp sai): nét {sc:.0%} — xem ảnh so sánh; đã vẽ ĐÚNG ĐỀ')
    if mt: huong.bao_ten(D, f, {k_: M[:, 'xyz'.index(k_)] for k_ in ds}, mt)
    elif ds: huong.bao(D, f, {k_: M[:, 'xyz'.index(k_)] for k_ in ds}, ung)
    P = lambda X: np.atleast_2d(X) @ M.T + o
    U = D.khung_in(kt, f, W, H) / D.PT; T = lambda q: (float(q[0]) * U, -float(q[1]) * U); TT = lambda X: [T(q) for q in P(X)]
    Vd = D.Ve(f, f'{Vd_ten}; nét {sc:.0%}')
    w = np.cross(M[0], M[1]); w = w / np.linalg.norm(w); w = w if w[2] > 0 else -w       # người xem nhìn từ trên xuống
    S_ = 2 * R + (N.tru or 0); ts = np.linspace(2e-3, 3.0, 300) * S_; tol = 1e-3 * S_
    def khuat(X, trong):
        Q = X[:, None, :] + ts[None, :, None] * w[None, None, :]
        return trong(Q.reshape(-1, 3), tol).reshape(len(X), len(ts)).any(axis=1)
    def tach(X, trong, thay='mdb canh', an='mdb phu', cuoi=None):
        X = np.asarray(X, float); thang = len(X) == 2
        if thang: X = X[0] + (X[1] - X[0]) * np.linspace(0, 1, 80)[:, None]
        k = khuat(X, trong); cat = [0] + [i for i in range(1, len(X)) if k[i] != k[i - 1]] + [len(X)]
        for a0, b0 in zip(cat, cat[1:]):
            seg = X[max(0, a0 - 1): b0]
            if len(seg) < 2: continue
            if thang: seg = seg[[0, -1]]
            Vd.net(TT(seg), an if k[a0] else (cuoi if (cuoi and b0 == len(X)) else thay))
    nem_ = N.trong_nem; tru_ = (N.trong_tru if N.tru else (lambda q, t_: np.zeros(len(q), bool)))
    hai = lambda q, t_: nem_(q, t_) | tru_(q, t_)
    mp = v.get('mat_phang')                                              # tấm phẳng như ảnh dựng 3D: day (mặt đáy) | cat (mặt cắt) | true (cả hai)
    if mp:
        L = 1.2 * R; tam_ = []
        if mp in (True, 'day'): tam_.append(np.array([[-L, -L, 0], [L, -L, 0], [L, L, 0], [-L, L, 0]]))
        if mp in (True, 'cat'): tam_.append(np.array([[-L, -0.25 * R, -0.25 * R * t], [L, -0.25 * R, -0.25 * R * t], [L, 1.45 * R, 1.45 * R * t], [-L, 1.45 * R, 1.45 * R * t]]))
        import khoi_dd as KD0_, cv2
        for Q in tam_:                                                   # [03b] tấm phẳng: màu như gốc (gốc xám nhạt -> black!8)
            mt = np.zeros((H, W), np.uint8); cv2.fillPoly(mt, [np.round(P(Q)).astype(np.int32)], 1); mt = cv2.erode(mt, np.ones((9, 9), np.uint8))
            Vd.B.append(f'\\fill[{KD0_._mau_to(a_, mt, "black!8")}] {Vd.pl(TT(Q))} -- cycle;')
    import khoi_dd as KD
    if KD.chua_biet(v, env): KD.tim_td(D, f, N.td, (-0.9 * R, 0.9 * R), dt, P, env, KD.chua_biet(v, env))   # [12f] thiết diện chưa có số -> máy đặt theo gốc
    x0s = [_E(x, env) for x in ([v['thiet_dien']] if isinstance(v.get('thiet_dien'), (int, float, str)) else v.get('thiet_dien') or [])]
    for x0 in x0s:                                                       # thiết diện tam giác vuông MNP
        Q = N.td(x0); import cv2                                         # [03b] thiết diện: màu tô như gốc (gốc xám -> mdb xam2)
        mt = np.zeros((H, W), np.uint8); cv2.fillPoly(mt, [np.round(P(Q)).astype(np.int32)], 1); mt = cv2.erode(mt, np.ones((5, 5), np.uint8))
        Vd.B.append(f'\\fill[{KD._mau_to(a_, mt, "mdb xam2")}] {Vd.pl(TT(Q))} -- cycle;')
        for i in range(3): tach(Q[[i, (i + 1) % 3]], lambda q, t_: np.zeros(len(q), bool))
    if N.tru:
        tach(N.day, tru_); tach(N.nap, tru_)
        for g in N.vien(M): Vd.net(TT(g), 'mdb canh')
    tach(N.ban, nem_); tach(N.tren, nem_); tach(N.kinh, nem_)
    diem_ = {ten: np.array([_E(c, env) for c in q], float) for ten, q in (v.get('diem') or {}).items()}
    if x0s and v.get('ten_td'): diem_.update(dict(zip(v['ten_td'], N.td(x0s[0]))))
    Vd.neo = [T(P(q)[0]) for q in diem_.values()]                       # [12f] nhãn không gần điểm khác hơn điểm của mình
    if v.get('nhan_goc') and x0s:                                        # [12f] góc α của mặt cắt với đáy: cung tại đỉnh trên đường kính, giữa cạnh tới đỉnh góc vuông và cạnh tới đỉnh trên mặt cắt
        Qm, Qn, Qp = [np.array(T(P(q)[0])) for q in N.td(x0s[0])]
        a1 = math.atan2(*(Qn - Qm)[::-1]); a2 = math.atan2(*(Qp - Qm)[::-1]); da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        r_ = 0.3 * min(np.linalg.norm(Qn - Qm), np.linalg.norm(Qp - Qm)); r_ = min(max(r_, 0.22), 0.5)
        arc = [Qm + r_ * np.array([math.cos(a1 + da * u), math.sin(a1 + da * u)]) for u in np.linspace(0, 1, 16)]
        Vd.net([tuple(q) for q in arc], 'mdb canh')                       # cung là vật cản: chữ α không được đè lên cung
        gm = a1 + da / 2; HU_ = {'right': 0, 'above right': 45, 'above': 90, 'above left': 135, 'left': 180, 'below left': 225, 'below': 270, 'below right': 315}
        g_ = math.degrees(gm) % 360; uu_ = tuple(sorted(HU_, key=lambda k_: min(abs(HU_[k_] - g_), 360 - abs(HU_[k_] - g_))))[:3]
        Vd.nhan(tuple(Qm + (r_ + 0.04) * np.array([math.cos(gm), math.sin(gm)])), v['nhan_goc'], uu_, xa=(1.0, 2.0, 3.5, 5.5, 8.0))   # chữ α NGOÀI cung, theo phân giác góc
    if ds:
        kq_ = huong.khop_truc({k_: M[:, 'xyz'.index(k_)] for k_ in ds}, ung)     # [12f] độ dài trục theo nét trục gốc
        for k_ in ds:
            e = np.eye(3)['xyz'.index(k_)]; L1 = 1.45 * R if k_ != 'z' else 1.25 * (N.tru or R * t)
            t0, t1 = huong.doan_truc(P, M, k_, kq_, ung, (-0.35 * R if k_ != 'z' else 0.0, L1))
            X = np.outer(np.linspace(t0, t1, 120), e)
            tach(X, hai, cuoi='mdb truc'); Vd.nhan(T(P(X[-1])[0]), f'${k_}$', ('right', 'above right', 'below right', 'above'))
    tam = P(np.array([0, N.sy * 0.4 * R, 0.3 * R * t]))[0]
    HU = {'right': 0, 'above right': 45, 'above': 90, 'above left': 135, 'left': 180, 'below left': 225, 'below': 270, 'below right': 315}
    def nhan(ten, q, cham=True):
        pq = P(q)[0]; g = math.degrees(math.atan2(-(pq[1] - tam[1]), pq[0] - tam[0])) % 360
        uu = tuple(sorted(HU, key=lambda k_: min(abs(HU[k_] - g), 360 - abs(HU[k_] - g))))
        if cham: Vd.L.append(f'\\fill[mdb diem] {Vd.p(T(pq))} circle (1.2pt);')
        Vd.nhan(T(pq), f'${ten}$' if '$' not in ten else ten, uu)
    for ten, q in diem_.items(): nhan(ten, q)
    D.so_dap_an(f, 'thể tích (2/3)·R³·tan α theo đề', N.V(), de)
    return Vd.tex()
