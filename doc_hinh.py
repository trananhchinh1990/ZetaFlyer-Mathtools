"""doc_hinh.py — [25a] MÁY ĐỌC ẢNH hình học phẳng: đoạn thẳng, đường tròn, điểm, chữ -> bản khai nháp (model chỉ đối chiếu với đề)."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
CO = 800.0                                                              # mọi ảnh đưa về đường chéo 800 px rồi mới đọc


class Net:
    """kết quả đọc nét, tọa độ phức z = x − i·y trên ảnh đã đưa về cỡ CO"""


def _huong(m, sg=2.5):
    """hướng tiếp tuyến của mực tại từng điểm (tensor cấu trúc)"""
    import cv2
    g = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3); b = lambda a: cv2.GaussianBlur(a, (0, 0), sg)
    xx, yy, xy = b(gx * gx), b(gy * gy), b(gx * gy); return 0.5 * np.arctan2(2 * xy, xx - yy) + math.pi / 2, np.hypot(xx - yy, 2 * xy) / (xx + yy + 1e-6)


def _muc_nhat(M):
    """giữ thêm nét MẢNH NHẠT (thước hình học in 1 px xám): ngưỡng thấp, chỉ nhận mảng dài và mảnh"""
    import cv2
    nh = cv2.morphologyEx(M.d, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); v = nh[nh > 12]
    if not len(v): return M
    m = (nh > max(14, 0.16 * np.percentile(v, 97))).astype(np.uint8)
    if m.mean() > 0.2: return M
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); ok = np.zeros(n, bool)
    for i in range(1, n):
        x, y, a, b, dt = st[i]; o = lab[y:y + b, x:x + a] == i; t = cv2.distanceTransform(np.pad(o, 1).astype(np.uint8), cv2.DIST_L2, 3); ok[i] = max(a, b) > 0.012 * M.cheo and np.percentile(t[t > 0], 80) < 3.2
    M.muc = M.muc | ok[lab]; M.dt = np.maximum(cv2.distanceTransform((~M.muc).astype(np.uint8), cv2.DIST_L2, 5) - 0.5, 0); return M


def _ho(v):
    """khe trống dài nhất và dải liền dài nhất của dãy vòng tròn (tỉ lệ)"""
    v = np.asarray(v, bool); n = len(v); w = np.concatenate([v, v]); kq = []
    for g in (False, True):
        i = np.nonzero(w != g)[0]; kq.append(1.0 if not len(i) else min(n, int(np.diff(np.concatenate([[-1], i, [2 * n]])).max()) - 1) / n)
    return kq


def doc_net(im):
    """đọc nét; ảnh bị kéo giãn (đường tròn thành elip -> nhiều dây cung ngắn) thì tự thử khử giãn, R.sy = cao gốc / cao đã khử"""
    import cv2
    R = _doc(im); R.sy = 1.0; ngan = lambda R: sum(abs(s[1] - s[0]) < 0.16 * CO for s in R.doan)
    if ngan(R) >= 8 and not any(p > 0.8 for *_x, p in R.tron):
        tot = (0.72, None, 1.0)
        for f in (0.75, 0.82, 0.88, 0.94, 1.06, 1.13, 1.21, 1.3):
            q = _doc(cv2.resize(im, (im.shape[1], max(8, round(im.shape[0] * f))), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)); p = max([x[3] for x in q.tron] or [0])
            if p > tot[0] and ngan(q) < ngan(R): tot = (p, q, f)
        if tot[1] is not None:
            f0 = tot[2]
            for f in (f0 - 0.04, f0 - 0.02, f0 + 0.02, f0 + 0.04):
                q = _doc(cv2.resize(im, (im.shape[1], max(8, round(im.shape[0] * f))), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)); p = max([x[3] for x in q.tron] or [0])
                if p > tot[0]: tot = (p, q, f)
            R = tot[1]; R.sy = 1 / tot[2]
    C_ = [c for c in R.cung if c[1] > 0.1 * CO and c[2] > 0.14]
    if R.sy == 1.0 and not any(x[3] > 0.55 for x in R.tron) and (any(abs(a[0] - b[0]) < 50 and abs(a[1] - b[1]) < 40 for i, a in enumerate(C_) for b in C_[:i]) or any(c[4] and c[1] > 0.15 * CO and c[2] > 0.18 for c in C_)):      # vòng nét đứt đọc thành hai nửa lệch tâm: ảnh giãn vài %
        tot = (0.55, None, 1.0)
        for f in (0.92, 0.94, 0.96, 0.98, 1.02, 1.04, 1.06, 1.08):
            q = _doc(cv2.resize(im, (im.shape[1], max(8, round(im.shape[0] * f))), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)); p = max([x[3] for x in q.tron] or [0])
            if p > tot[0]: tot = (p, q, f)
        if tot[1] is not None: R = tot[1]; R.sy = 1 / tot[2]
    return R


def _doc(im):
    import cv2
    from phang import Muc
    from skimage.morphology import skeletonize
    H, W = im.shape[:2]; k = CO / math.hypot(H, W); im = cv2.erode(im, np.ones((max(1, round(0.7 / k)),) * 2, np.uint8)) if k < 0.7 else im; im = cv2.resize(im, (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); M = _muc_nhat(Muc(im)); R = Net(); R.k, R.M, R.im = k, M, im
    n, lab, st, ct = cv2.connectedComponentsWithStats(M.muc.astype(np.uint8), connectivity=8); w = max(M.w, 1.6); net = np.zeros(n, bool); R.chu, R.cham = [], []
    for i in range(1, n):
        x, y, a, b, dt = st[i]; d = max(a, b)
        if d >= 0.11 * CO: net[i] = True; continue
        ys, xs = np.nonzero(lab[y:y + b, x:x + a] == i)
        if dt < 6: continue
        c = np.cov(np.c_[xs, ys].T) if len(xs) > 3 else np.eye(2); e = np.sqrt(np.maximum(np.linalg.eigvalsh(c), 0.05)) * 3.46; day = dt / max(e[1], 1)
        if e[1] > 2.2 * e[0] and e[0] < 2.2 * w + 1.5 and d > 1.6 * w: net[i] = True; R.chu.append((i, x, y, a, b, 1)); continue       # vạch/nét đứt (cũng có thể là chữ I)
        if 1.3 * w < d < 5 * w and min(a, b) > 0.7 * d and dt > 0.62 * a * b and d < 0.022 * CO and 2 * cv2.distanceTransform(np.pad(lab[y:y + b, x:x + a] == i, 1).astype(np.uint8), cv2.DIST_L2, 5).max() > 0.72 * d: R.cham.append(complex(*ct[i]).conjugate()); continue
        if 0.012 * CO < d < 0.09 * CO: R.chu.append((i, x, y, a, b, 0))
        else: net[i] = True
    R.lab = lab; m = net[lab] & (lab > 0); sk = skeletonize(m); R.m, R.w = m, w; ys, xs = np.nonzero(sk); Z = xs - 1j * ys; th, kq = _huong(m); T = th[ys, xs]; Q = kq[ys, xs]
    con = np.ones(len(Z), bool); rng = np.random.default_rng(7); tol = 0.5 * w + 1.3
    # --- đường tròn: giao hai pháp tuyến
    R.tron, R.cung = [], []
    cam = np.zeros(len(Z), bool); thu = 0
    for _ in range(9):
        id_ = np.nonzero(con & ~cam & (Q > 0.75))[0]
        if len(id_) < 80: break
        i, j = rng.choice(id_, (2, 60000)); a, b = Z[i], Z[j]; na, nb = 1j * np.exp(-1j * T[i]), 1j * np.exp(-1j * T[j]); cr = lambda p, q: (np.conj(p) * q).imag; dd = cr(na, nb)
        ok = (abs(dd) > 0.25) & (abs(a - b) > 14); a, b, na, nb, dd = a[ok], b[ok], na[ok], nb[ok], dd[ok]; t = cr(b - a, nb) / dd; o = a + t * na; r = abs(o - a); g = (abs(abs(o - b) - r) < 3) & (r > 0.03 * CO) & (r < 0.65 * CO); o, r = o[g], r[g]
        if len(o) < 40: break
        key = np.round(np.c_[o.real, o.imag, r] / 7).astype(int); u, dem = np.unique(key, axis=0, return_counts=True); tot = None
        for q in np.argsort(-dem / np.maximum(u[:, 2], 6) ** 0.7)[:25]:
            c, r_ = complex(u[q, 0], u[q, 1]) * 7, u[q, 2] * 7.0
            for s_ in (7, 4, 2.5, 2):
                z = Z[con][abs(abs(Z[con] - c) - r_) < s_]
                if len(z) < 25: break
                A = np.c_[2 * z.real, 2 * z.imag, np.ones(len(z))]; p = np.linalg.lstsq(A, abs(z) ** 2, rcond=None)[0]; c = complex(p[0], p[1]); r_ = math.sqrt(max(p[2] + abs(c) ** 2, 1))
            else:
                g = np.exp(1j * np.linspace(0, 2 * np.pi, max(60, int(2 * np.pi * r_ / 2)), endpoint=False)); z = c + r_ * g; trong = (z.real > 0) & (z.real < M.W - 1) & (-z.imag > 0) & (-z.imag < M.H - 1)
                if trong.sum() < 0.3 * len(g): continue
                x, y = z.real[trong].round().astype(int), (-z.imag[trong]).round().astype(int); ph = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8))[y, x] > 0
                # hướng mực phải trùng tiếp tuyến
                hg = abs(np.cos(th[y, x] + np.angle(1j * g[trong]))) > 0.93; ph2 = (ph & hg).mean()
                if tot is None or ph2 * r_ ** 0.15 > tot[0]: tot = (ph2 * r_ ** 0.15, ph2, c, r_, ph.mean(), z[trong], ph & hg)
        if tot is None or tot[1] < 0.33: break
        _, p2, c, r_, p1, z, hit = tot; khe, _l = _ho(cv2.dilate(hit.astype(np.uint8)[None], np.ones((1, 5)))[0] > 0); dut = p1 < 0.85 and _dut(hit)
        if not ((p2 >= 0.6 and khe < 0.16) or (dut and khe < max(0.05, 0.05 * CO / (2 * np.pi * r_)))):       # không phải cả đường tròn
            con_ = con & (abs(abs(Z - c) - r_) < tol) & (abs(np.cos(T + np.angle(1j * (Z - c)))) > 0.95); R.cung += [(c, r_, _l, hit, dut)] if _l > 0.17 and p1 > 0.2 else []
            if thu >= 4: break
            thu += 1; cam |= con_; continue
        R.tron.append((c, r_, dut, p2)); con &= ~((abs(abs(Z - c) - r_) < tol + 1) & (abs(np.cos(T + np.angle(1j * (Z - c)))) > 0.9))
    # --- đoạn thẳng: bầu phiếu Hough, bóc dần
    A = np.deg2rad(np.arange(0, 180, 0.5)); ca, sa = np.cos(A), np.sin(A); D0 = int(CO) + 4; phieu = np.zeros((len(A), 2 * D0 // 2 + 2), np.int32)
    def bo(id_, dau):
        z = Z[id_]; hop = abs(np.cos(T[id_][:, None] - (A + np.pi / 2)[None, :])) > 0.94; hop |= (Q[id_] < 0.6)[:, None]
        rho = np.round((np.outer(z.real, ca) + np.outer(-z.imag, sa) + D0) / 2).astype(int); i, j = np.nonzero(hop); np.add.at(phieu, (j, rho[i, j]), dau)
    bo(np.nonzero(con)[0], 1); R.doan = []; mg = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    for _ in range(70):
        j, q = np.unravel_index(phieu.argmax(), phieu.shape)
        if phieu[j, q] < 0.045 * CO: break
        n_ = complex(ca[j], -sa[j]); d = 2.0 * q - D0; f = lambda z: z.real * n_.real + z.imag * n_.imag; s_ = f(Z) - d; g = con & (abs(s_) < 3.2)
        for _i in range(3):
            z = Z[g]
            if len(z) < 8: break
            c = z.mean(); u = np.linalg.eigh(np.cov(np.c_[z.real, z.imag].T))[1][:, 1]; u = complex(*u); s_ = (np.conj(u) * (Z - c)).imag; g = con & (abs(s_) < max(1.6, 0.5 * w)) & (abs(np.cos(T + np.angle(u))) > 0.9)
        if g.sum() < 8: phieu[max(0, j - 1):j + 2, max(0, q - 1):q + 2] = 0; continue
        t = (np.conj(u) * (Z[g] - c)).real; a0, b0 = t.min() - 3, t.max() + 3; ts = np.arange(a0, b0, 1.0); z = c + u * ts; x, y = np.clip(z.real.round().astype(int), 0, M.W - 1), np.clip((-z.imag).round().astype(int), 0, M.H - 1); ph = mg[y, x]
        moi = np.zeros(len(ts), bool); moi[np.clip((t - a0).astype(int), 0, len(ts) - 1)] = True; moi = np.convolve(moi, np.ones(9), 'same') > 0      # mực CHƯA dùng, cùng hướng
        kh = np.nonzero(ph)[0]; doan = []; bd = kh[0] if len(kh) else 0
        for p, e in zip(kh, list(kh[1:]) + [10 ** 9]):
            if e - p > 0.03 * CO: doan.append((bd, p)); bd = e
        lay = False
        for a_, b_ in doan:
            if b_ - a_ < 0.045 * CO: continue
            v = ph[a_:b_ + 1]; mo = moi[a_:b_ + 1]
            if mo.mean() < 0.4: continue
            i_ = np.nonzero(mo & v)[0]; a_, b_ = a_ + max(0, i_[0] - 3), a_ + min(len(v) - 1, i_[-1] + 3)      # đầu mút: bỏ phần mượn mực của nét khác
            if b_ - a_ < 0.045 * CO: continue
            v = ph[a_:b_ + 1]; lay = True; R.doan.append([c + u * ts[a_], c + u * ts[b_], bool(v.mean() < 0.9 and _dut(v)), float(v.mean())])
        id_ = np.nonzero(g)[0]; bo(id_, -1); con[id_] = False
        if not lay: phieu[max(0, j - 2):j + 3, max(0, q - 2):q + 3] = 0
    # --- chấm nằm trên nét: chỗ dày hơn hẳn nét
    t = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); day = max(1.0, float(np.median(t[sk])) if sk.any() else 1); g = (t > max(1.75 * day, day + 1.1)).astype(np.uint8); n3, _l3, s3, c3 = cv2.connectedComponentsWithStats(g); R.cham_net = [complex(c3[i][0], -c3[i][1]) for i in range(1, n3) if s3[i][4] >= 2 and max(s3[i][2:4]) < 0.02 * CO and min(s3[i][2:4]) > 0.5 * max(s3[i][2:4])]
    # --- chữ dính vào nét: xóa các nét vừa đọc rồi tìm lại mảng còn sót cỡ chữ
    cao = [t[4] for t in R.chu if not t[5] and t[4] >= 11]
    if len(cao) >= 2:
        h = np.median(cao); v = np.zeros(m.shape, np.uint8); q = lambda z: (int(round(z.real)), int(round(-z.imag))); day = int(round(M.wto if M.wto < 3 * w else w)) + 2
        for a_, b_, *_x in R.doan: cv2.line(v, q(a_), q(b_), 1, day)
        for c_, r_, *_x in R.tron: cv2.circle(v, q(c_), int(round(r_)), 1, day)
        con_ = (m & (v == 0)).astype(np.uint8); n2, l2, s2, _c = cv2.connectedComponentsWithStats(cv2.morphologyEx(con_, cv2.MORPH_CLOSE, np.ones((day + 1, day + 1), np.uint8)), connectivity=8); lab = lab.copy()
        for i in range(1, n2):
            x, y, a, b, dt = s2[i]
            if 0.62 * h < b < 1.45 * h and 0.12 * h < a < 1.7 * h:
                o = (l2[y:y + b, x:x + a] == i); mv = M.muc[y:y + b, x:x + a] & o
                if mv.sum() < 0.1 * a * b: continue
                n += 1; lab[y:y + b, x:x + a][mv] = n; ys, xs = np.nonzero(mv); R.chu.append((n, x, y, a, b, 2))
        R.lab = lab
    return R


def _dut(v):
    """dãy có/không mực: khe lặp đều?"""
    v = np.asarray(v, bool); e = np.diff(v.astype(int)); a, b = np.nonzero(e < 0)[0], np.nonzero(e > 0)[0]
    if not len(a) or not len(b): return False
    if b[0] < a[0]: b = b[1:]
    n = min(len(a), len(b)); L = (b[:n] - a[:n]); L = L[L >= 2]
    if len(L) < 3: return False
    m = np.median(L); return ((L >= 0.45 * m - 1) & (L <= 2.0 * m + 1.5)).mean() >= 0.68


def cat_chu(R, i):
    """ô chữ i -> ảnh 0/1 đã cắt sát (mảng bool)"""
    i, x, y, a, b, _ = R.chu[i]; return R.lab[y:y + b, x:x + a] == i


def dac_trung(o):
    """ảnh chữ -> vectơ đặc trưng (HOG 4×4×8 + khung 8×8 + tỉ lệ khung + số lỗ)"""
    import cv2
    h, w = o.shape; k = 24.0 / max(h, w); a = cv2.resize(o.astype(np.float32), (max(2, round(w * k)), max(2, round(h * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR); g = np.zeros((28, 28), np.float32); y, x = (28 - a.shape[0]) // 2, (28 - a.shape[1]) // 2; g[y:y + a.shape[0], x:x + a.shape[1]] = a
    g = cv2.GaussianBlur(g, (0, 0), 0.8); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); m = np.hypot(gx, gy); t = ((np.arctan2(gy, gx) + np.pi) / (2 * np.pi) * 8).astype(int) % 8; H = np.zeros((4, 4, 8), np.float32); I = np.arange(28) // 7
    np.add.at(H, (np.repeat(I, 28), np.tile(I, 28), t.ravel()), m.ravel()); H /= np.sqrt((H ** 2).sum()) + 1e-3; v = cv2.resize(g, (8, 8), interpolation=cv2.INTER_AREA).ravel(); v = v / (np.linalg.norm(v) + 1e-3)
    n, _, st, _ = cv2.connectedComponentsWithStats(np.pad(~o, 1, constant_values=True).astype(np.uint8), connectivity=4); lo = sum(st[j, 4] > 0.02 * h * w for j in range(1, n)) - 1
    return np.concatenate([H.ravel() * 2, v, [min(w / h, 2.0), lo == 0, lo == 1, lo >= 2]]).astype(np.float32)
