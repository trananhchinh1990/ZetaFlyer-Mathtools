#!/usr/bin/env python3
"""cham.py — [06q] NÉT CHẠM / HỞ theo MẮT NGƯỜI (QUY_TAC G0.11).

Mắt nhìn MỰC, không nhìn đường tâm: hai nét gốc đậm lệch nhau vài px vẫn dính mực -> đọc là "chạm"; vẽ lại bằng nét mảnh thì
tách ra. Máy đo trên gốc theo BỀ DÀY NÉT GỐC, lập bảng chỗ chạm/hở, rồi buộc bản vẽ có đúng quan hệ ở bề dày mới.

Gốc (xương nét sau khi bỏ chữ, chấm, vùng gạch):
  điểm nhánh của xương = các nét gặp nhau -> CHAM (nhánh cụt ≤ VUOT_T × bề dày = bút to vẽ lố: kiểu T;
      nhánh dài hơn VUOT_CAT × bề dày = cắt thật; ở giữa = chua_chac)
  đầu mút tự do gần nét khác: khe mực = khoảng tâm − (w1 + w2)/2
      khe ≥ KHE_HO px và ≥ 0,5 bề dày -> HO · 0 < khe < KHE_HO -> chua_chac (model/QA quyết theo quan hệ)
Bản vẽ: CHAM -> hai nét (khác nhau, hoặc góc gấp khúc của cùng nét) cách tâm ≤ max(TRUNG; 0,5 bề dày nét mới) — mực dính hẳn;
        HO -> khe mực bản vẽ ≥ min(HO_MOI × bề dày nét mới; 0,8 khe gốc), tối thiểu 1 px.
Ngưỡng hiệu chỉnh trên 30 hình 2B (06q): xem MANIFEST.
"""
import math, re
import numpy as np

VUOT_T, VUOT_CAT, KHE_HO, TRUNG, HO_MOI = 1.0, 2.0, 1.5, 0.5, 1.5
SAN_T, SAN_CAT = 2.5, 4.5        # px: sàn tuyệt đối cho nét lố (xương nét mảnh nhiễu ±2 px ở chỗ giao) — hiệu chỉnh trên 2B
SONG_SONG, LECH_SS = 20.0, 2.0   # độ: dưới góc này hai nét coi là gần song song (mực dính do nét dày); px: phải giữ khoảng tâm như gốc
NAN_G04 = 3.0        # [07h] G0.4: lệch gốc ≤ 3 px là khiếm khuyết, nắn theo quan hệ
DAY_MO = 8.0          # [07a] bề dày nét gốc từ đây coi là nét mờ dày (ảnh chụp/phóng): nới chỗ hội tụ thêm 1,5 bề dày
LW = {'mdb canh': 0.6, 'mdb phu': 0.45, 'mdb truc': 0.5, 'mdb dothi': 0.9, 'mdb dothi2': 0.9, 'mdb vach': 0.4, 'canh': 0.6, 'phu': 0.45}


def _nb(sk):
    """số chuyển 0→1 quanh điểm (crossing number): 1 = đầu mút, ≥ 3 = điểm nhánh; không bị bậc thang chéo đánh lừa"""
    p = np.pad(sk.astype(np.int8), 1)
    H, W = sk.shape
    ring = [p[0:H, 1:W + 1], p[0:H, 2:W + 2], p[1:H + 1, 2:W + 2], p[2:H + 2, 2:W + 2],
            p[2:H + 2, 1:W + 1], p[2:H + 2, 0:W], p[1:H + 1, 0:W], p[0:H, 0:W]]
    t = sum(((ring[i] == 0) & (ring[(i + 1) % 8] == 1)).astype(np.int8) for i in range(8))
    return t * sk


def bang(ink, dt, bo):
    """ink: mặt nạ mực gốc; dt: biến đổi khoảng cách của ink; bo: mặt nạ bỏ (chữ, chấm, gạch). -> list dict"""
    import cv2
    m = (ink & ~bo).astype(np.uint8) * 255
    sk = cv2.ximgproc.thinning(m) > 0
    H, W = sk.shape
    def w_at(x, y, r=6):
        y0, y1, x0, x1 = max(0, y - r), min(H, y + r + 1), max(0, x - r), min(W, x + r + 1)
        v = dt[y0:y1, x0:x1][sk[y0:y1, x0:x1]]
        return 2 * float(np.median(v)) if v.size else 2.0
    # tỉa nhánh cụt: đi từ đầu mút tới điểm nhánh; ngắn -> bút lố (ghi lại độ dài để phân loại)
    nb = _nb(sk); vuot = {}
    for _ in range(2):
        ends = list(zip(*np.nonzero((nb == 1))))
        for (y, x) in ends:
            path = [(y, x)]; py, px_ = y, x; prev = None
            while len(path) < 40:
                nxt = [(py + dy, px_ + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx)
                       and 0 <= py + dy < H and 0 <= px_ + dx < W and sk[py + dy, px_ + dx] and (py + dy, px_ + dx) != prev and (py + dy, px_ + dx) not in path]
                if len(nxt) != 1: break
                prev = (py, px_); py, px_ = nxt[0]; path.append((py, px_))
                if nb[py, px_] >= 3: break
            if nb[py, px_] >= 3:
                L = len(path) - 1; w = w_at(px_, py)
                if L <= max(VUOT_CAT * w, SAN_CAT) + 1:
                    for q in path[:-1]: sk[q] = False
                    vuot[(py, px_)] = max(vuot.get((py, px_), 0), L)
        nb = _nb(sk)
    out = []
    # điểm nhánh -> CHAM (gom cụm trong 3 px)
    br = np.zeros_like(sk); br[nb >= 3] = True
    n, lab, st, cc = cv2.connectedComponentsWithStats(cv2.dilate(br.astype(np.uint8), np.ones((5, 5), np.uint8)))
    for i in range(1, n):
        x, y = float(cc[i][0]), float(cc[i][1]); w = w_at(int(x), int(y))
        v = max([r for (yy, xx), r in vuot.items() if abs(xx - x) <= 3 and abs(yy - y) <= 3] or [0])   # px
        kieu = 'cham' if v <= max(VUOT_T * w, SAN_T) else ('chua_chac' if v <= max(VUOT_CAT * w, SAN_CAT) else 'cham')
        v = v / max(w, 1e-6)
        xi, yi = int(round(x)), int(round(y)); rong = 2 * float(dt[max(0, yi - 3):yi + 4, max(0, xi - 3):xi + 4].max())   # bề rộng khối mực tại chỗ nối
        out.append({'x': round(x, 1), 'y': round(y, 1), 'loai': kieu, 'w': round(w, 1), 'rong': round(rong, 1),
                    **({'vuot': round(v, 2)} if v else {}), **({'ly_do': f'nét lố {v:.1f} bề dày: chữ T hay cắt?'} if kieu == 'chua_chac' else {})})
    # đầu mút tự do gần nét khác -> HO / chua_chac
    nb = _nb(sk); n2, lab2 = cv2.connectedComponents(sk.astype(np.uint8), connectivity=8)
    bo_d = cv2.dilate(bo.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    ln = np.bincount(lab2.ravel())
    ys, xs = np.nonzero(sk)
    for (y, x) in zip(*np.nonzero(nb == 1)):
        if ln[lab2[y, x]] < 20: continue                 # mẩu nét đứt / vụn
        if bo_d[y, x]: continue                          # đầu mút do máy cắt bỏ chữ/chấm/gạch, không phải đầu nét thật
        w1 = w_at(x, y); R = 3 * w1 + 8
        sel = (np.abs(xs - x) <= R) & (np.abs(ys - y) <= R)
        gan = _bfs(sk, x, y, int(3 * R) + 4)            # điểm xương nối với E bằng đường ngắn = chính nét của E
        cand = [(math.hypot(xx - x, yy - y), xx, yy) for xx, yy in zip(xs[sel], ys[sel]) if (yy, xx) not in gan]
        cand = [c for c in cand if c[0] > 1.5]
        if not cand: continue
        d, xx, yy = min(cand)
        if lab2[yy, xx] != lab2[y, x] and ln[lab2[yy, xx]] < 20: continue   # gần mẩu nét đứt
        w2 = w_at(int(xx), int(yy)); khe = d - (w1 + w2) / 2
        if any(bo_d[int(round(y + (yy - y) * t)), int(round(x + (xx - x) * t))] for t in np.linspace(0.15, 0.85, 8)): continue   # chỗ nối bị chấm/chữ che
        # nét đứt đi qua nét khác: sau chỗ hở, theo đúng hướng của nét, lại có mực -> khe là nhịp nét đứt, không phải hở
        tr = [q for q in gan if 4 <= abs(q[0] - y) + abs(q[1] - x) <= 8]
        if tr:
            ty, tx = y - np.mean([q[0] for q in tr]), x - np.mean([q[1] for q in tr]); tn = math.hypot(tx, ty) or 1
            tx, ty = tx / tn, ty / tn
            if any(0 <= int(round(y + ty * t)) < H and 0 <= int(round(x + tx * t)) < W and ink[int(round(y + ty * t)), int(round(x + tx * t))]
                   for t in np.arange(d + w2 + 1, d + w2 + 14, 1.0)): continue
        if khe <= 0: kieu = 'cham'
        elif khe < KHE_HO or khe < 0.5 * max(w1, w2): kieu = 'chua_chac'
        else: kieu = 'ho'
        out.append({'x': round(float(x), 1), 'y': round(float(y), 1), 'x2': float(xx), 'y2': float(yy), 'loai': kieu,
                    'khe': round(khe, 1), 'w': round(max(w1, w2), 1), **({'ly_do': f'khe mực {khe:.1f} px: chạm hay hở?'} if kieu == 'chua_chac' else {})})
    return out


def _bfs(sk, x, y, L):
    """các điểm xương đi tới được từ (x, y) trong ≤ L bước"""
    H, W = sk.shape; seen = {(y, x)}; fr = [(y, x)]
    for _ in range(L):
        nf = []
        for (py, px_) in fr:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = (py + dy, px_ + dx)
                    if 0 <= q[0] < H and 0 <= q[1] < W and sk[q] and q not in seen: seen.add(q); nf.append(q)
        if not nf: break
        fr = nf
    return seen


def _segs(tex, mp):
    """mọi \\draw gấp khúc -> list (id_nét, i_đoạn, a, b, lw_pt)"""
    Ox, Oy, ux, uy = mp; num = r'(-?[\d.]+),(-?[\d.]+)'; out = []
    for k, m in enumerate(re.finditer(r'\\draw\[((?:[^\[\]]|\[[^\]]*\])*)\] ((?:\(' + num + r'\)(?: -- )?)+);', tex)):
        st = m.group(1); pts = [(Ox + float(a) * ux, Oy - float(b) * uy) for a, b in re.findall(r'\(' + num + r'\)', m.group(2))]
        if 'black!25' in st: continue                            # [12i] nét LƯỚI nền xám nhạt (g0_spec `luoi`): không so chạm/hở (giao lưới nhạt đo không chắc; lưới kiểm ở cautruc)
        if 'Stealth' in st and len(pts) > 2: continue          # [12i] mũi tên CONG (cong: nội suy 3 điểm điều khiển, không đủ chính xác để so khe) — chỉ mũi tên thẳng được tính
        lw = next((float(x) for x in re.findall(r'line width=([\d.]+)pt', st)), None) or next((v for s_, v in LW.items() if s_ in st), 0.6)
        for i, (a, b) in enumerate(zip(pts, pts[1:])): out.append((k, i, a, b, lw))
    return out


def _dss(a, b, c, d):
    """khoảng cách hai đoạn thẳng 2D"""
    def dps(p, a, b):
        ab = np.subtract(b, a); t = 0 if not ab.any() else max(0, min(1, np.dot(np.subtract(p, a), ab) / np.dot(ab, ab)))
        return math.dist(p, np.add(a, t * ab))
    def cross(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if cross(a, b, c) * cross(a, b, d) < 0 and cross(c, d, a) * cross(c, d, b) < 0: return 0.0
    return min(dps(a, c, d), dps(b, c, d), dps(c, a, b), dps(d, a, b))


def _mau_diem(sg, p, R):
    """điểm mẫu (0,5 px) của mọi đoạn trong đĩa (p, R): dict id_nét -> mảng điểm; và cờ có GÓC (đỉnh gấp khúc) trong đĩa"""
    pts, goc = {}, []
    for k, i, a, b, lw in sg:
        L = math.dist(a, b)
        if _dss(a, b, p, p) > R: continue
        t = np.linspace(0, 1, max(2, int(L / 0.5) + 1)); q = np.outer(1 - t, a) + np.outer(t, b)
        q = q[np.hypot(q[:, 0] - p[0], q[:, 1] - p[1]) <= R]
        if len(q): pts.setdefault(k, []).append(q); pts.setdefault(('lw', k), lw)
    for k in [k for k in pts if not isinstance(k, tuple)]: pts[k] = np.vstack(pts[k])
    by = {}
    for k, i, a, b, lw in sg: by.setdefault(k, []).append((a, b))
    for k, ss in by.items():
        for (a1, b1), (a2, b2) in zip(ss, ss[1:]):
            if math.dist(b1, p) <= R:
                u, v = np.subtract(b1, a1), np.subtract(b2, a2)
                cs = abs(np.dot(u, v)) / max(np.linalg.norm(u) * np.linalg.norm(v), 1e-9)
                if cs < math.cos(math.radians(20)): goc.append((k, b1))
    return pts, goc


def _goc(P):
    """hướng (độ, 0–180) của dãy điểm mẫu (trục chính)"""
    if len(P) < 4: return None
    c = P - P.mean(0); w, v = np.linalg.eigh(c.T @ c); d = v[:, -1]; return math.degrees(math.atan2(d[1], d[0])) % 180


def _ss_cung_cho(net, sg, ks, p, R, w, buoc=(-4, -3, -2, -1, 0, 1, 2, 3, 4)):
    """[07h, lỗi FIG011] hai nét gần song song: đo khoảng tâm trên GỐC và trên BẢN VẼ tại cùng các pháp tuyến quanh p, cho đúng hai nét bản vẽ đi qua p.
    Trước đây: gốc đo MỘT pháp tuyến tại p (rơi vào khe nét đứt thì bắt sang nét kế bên), bản vẽ lấy min trong đĩa R (nét chụm -> min ở đầu chụm) — hai số không so được.
    Mỗi pháp tuyến: vị trí hai nét bản vẽ ba, bb; trên gốc tìm dải mực gần ba và gần bb (cửa sổ max(3, w) px); cùng một dải -> dính. Trả (ka, kb, d, d0, dinh) hoặc None."""
    H, W = net.shape; mau = {}
    for k, i, a, b, lw in sg:
        if k not in ks: continue
        a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.hypot(*(b - a)))
        if L < 1e-6: continue
        mau.setdefault(k, []).append(a + np.outer(np.linspace(0, 1, max(2, int(L / 0.5) + 1)), b - a))
    mau = {k: np.vstack(v) for k, v in mau.items()}
    def cat(X, q, u, n):
        r = X - q; al, be = r @ u, r @ n; i = int(np.argmin(np.abs(al)))
        return float(be[i]) if abs(al[i]) <= 0.8 else None
    best = None
    for ia, a in enumerate(ks):
        for b in ks[ia + 1:]:
            if a not in mau or b not in mau: continue
            ga, gb = _goc(mau[a][np.hypot(*(mau[a] - p).T) <= R]), _goc(mau[b][np.hypot(*(mau[b] - p).T) <= R])
            if ga is None or gb is None or _lech(ga, gb) >= SONG_SONG: continue
            ang = (ga + gb) / 2 if abs(ga - gb) < 90 else ga; t = math.radians(ang)
            u = np.array([math.cos(t), math.sin(t)]); n = np.array([-u[1], u[0]])
            ca, cb = cat(mau[a], np.asarray(p, float), u, n), cat(mau[b], np.asarray(p, float), u, n)
            if ca is None or cb is None or max(abs(ca), abs(cb)) > R: continue
            sc = max(abs(ca), abs(cb))
            if best is None or sc < best[0]: best = (sc, a, b, u, n)
    if best is None: return None
    _, a, b, u, n = best; win = max(3.0, w); tt = np.arange(-14, 14.01, 0.5); ds, gs, dinh_ = [], [], []
    for s_ in buoc:
        q = np.asarray(p, float) + s_ * u; ba, bb = cat(mau[a], q, u, n), cat(mau[b], q, u, n)
        if ba is None or bb is None: continue
        v = []
        for x in tt:
            X, Y = q + x * n
            v.append(0 <= Y < H - 0.5 and 0 <= X < W - 0.5 and bool(net[int(round(Y)), int(round(X))]))
        runs, cur = [], None
        for x, on in zip(tt, v):
            if on and cur is None: cur = [x, x]
            elif on: cur[1] = x
            elif cur is not None: runs.append(cur); cur = None
        if cur is not None: runs.append(cur)
        def gan(bv):
            c = [(abs(max(r[0], min(bv, r[1])) - bv), j_) for j_, r in enumerate(runs)]
            c = [z for z in c if z[0] <= win]; return min(c)[1] if c else None
        ra, rb = gan(ba), gan(bb)
        if ra is None or rb is None: continue                     # khe nét đứt / nét gốc lệch xa: bỏ pháp tuyến này
        ds.append(abs(ba - bb))
        if ra == rb: dinh_.append(True); gs.append(max(0.0, runs[ra][1] - runs[ra][0] - w))
        else: dinh_.append(False); gs.append(abs((runs[ra][0] + runs[ra][1]) / 2 - (runs[rb][0] + runs[rb][1]) / 2))
    if len(ds) < 3: return None
    dinh = sum(dinh_) * 2 > len(dinh_); g = [x for x, f in zip(gs, dinh_) if f == dinh]
    return a, b, float(np.median(ds)), float(np.median(g)), dinh


def _tam_goc(net, p, ang, w):
    """khoảng tâm hai nét trên GỐC đo theo pháp tuyến tại p: hai dải mực -> khoảng hai tâm; một dải (dính) -> bề rộng − w"""
    H, W = net.shape; th = math.radians(ang + 90); nx, ny = math.cos(th), math.sin(th)
    t = np.arange(-12, 12.01, 0.5); v = [bool(net[int(round(p[1] + ny * u)), int(round(p[0] + nx * u))]) if 0 <= p[1] + ny * u < H - 0.5 and 0 <= p[0] + nx * u < W - 0.5 else False for u in t]
    runs, cur = [], None
    for u, b in zip(t, v):
        if b and cur is None: cur = [u, u]
        elif b: cur[1] = u
        elif cur is not None: runs.append(cur); cur = None
    if cur is not None: runs.append(cur)
    if not runs: return w, True
    runs.sort(key=lambda r: abs((r[0] + r[1]) / 2))
    if len(runs) >= 2 and abs((runs[1][0] + runs[1][1]) / 2) <= 1.5 * w + 4:
        return abs((runs[0][0] + runs[0][1]) / 2 - (runs[1][0] + runs[1][1]) / 2), False
    return max(0.0, runs[0][1] - runs[0][0] - w), True


def _lech(a, b): x = abs(a - b) % 180; return min(x, 180 - x)


def _dmin(P, Q):
    d = np.hypot(P[:, None, 0] - Q[None, :, 0], P[:, None, 1] - Q[None, :, 1]); return float(d.min())


def kiem(tb, tex, mp, ptpx, net=None):
    """bảng gốc + fig/F.tex -> (loi, qa). ptpx = pt trên 1 px gốc. Chỉ xét nét bản vẽ TRONG đĩa quanh chỗ chạm/hở."""
    sg = _segs(tex, mp); loi, qa, hoi, khong = [], [], [], []
    Ox_, Oy_, ux_, uy_ = mp; num_ = r'(-?[\d.]+),(-?[\d.]+)'
    mui = [[(Ox_ + float(a) * ux_, Oy_ - float(b) * uy_) for a, b in re.findall(r'\(' + num_ + r'\)', m.group(2))][-1]
           for m in re.finditer(r'\\draw\[((?:[^\[\]]|\[[^\]]*\])*)\] ((?:\(' + num_ + r'\)(?: -- )?)+);', tex) if 'Stealth' in m.group(1)]
    for j in tb:
        p = (j['x'], j['y']); R = max(6.0, 1.5 * j['w'] + 3)
        if any(math.dist(p, q) <= max(6.0, 3 * j['w']) for q in mui): continue   # [12i] chỗ chạm ngay ĐẦU MŨI TÊN: thân nét bị đầu mũi che/rút ngắn -> không so khe (mũi tên nay được tính là nét)
        if j['loai'] == 'cham':
            pts, goc = _mau_diem(sg, p, R); ks = [k for k in pts if not isinstance(k, tuple)]
            if goc:   # góc gấp khúc của một nét: chỗ nối gốc có ≥ 3 nhánh -> nét còn lại phải đi qua đỉnh góc
                lw = max(pts[('lw', k)] for k in ks) / ptpx if ks else 1.0
                kh = [min(_dmin(pts[k], np.array([v])) for k in ks if k != kg) for kg, v in goc if any(k != kg for k in ks)]
                if not kh: khong.append(f"({p[0]:.0f}, {p[1]:.0f})"); continue
                if min(kh) <= max(TRUNG, 0.5 * lw): continue
                loi.append(f"CHẠM→HỞ tại ({p[0]:.0f}, {p[1]:.0f}): gốc ≥ 3 nét gặp nhau, bản vẽ có góc nhưng nét thứ ba cách đỉnh {min(kh):.1f} px — dựng đỉnh trên nét kia (G0.11)"); continue
            if len(ks) < 2: khong.append(f"({p[0]:.0f}, {p[1]:.0f})"); continue
            d, ka, kb = min((_dmin(pts[a], pts[b]), a, b) for ia, a in enumerate(ks) for b in ks[ia + 1:])
            lw = max(pts[('lw', k)] for k in ks) / ptpx
            if d <= max(TRUNG, 0.5 * lw): continue
            # hai nét gần song song (< SONG_SONG°): mực gốc dính vì nét DÀY — đạt nếu ở bề dày gốc chúng vẫn dính (d ≤ w gốc)
            if _goc(pts[ka]) is not None and _goc(pts[kb]) is not None and _lech(_goc(pts[ka]), _goc(pts[kb])) < SONG_SONG:
                ang = (_goc(pts[ka]) + _goc(pts[kb])) / 2 if abs(_goc(pts[ka]) - _goc(pts[kb])) < 90 else _goc(pts[ka])
                d0, dinh = _tam_goc(net, p, ang, j['w']) if net is not None else (j['w'], True)
                if net is not None:                                        # [07h] đo gốc và bản vẽ CÙNG CHỖ, CÙNG HAI NÉT (xem _ss_cung_cho)
                    r_ = _ss_cung_cho(net, sg, ks, p, R, j['w'])
                    if r_ is not None: ka, kb, d, d0, dinh = r_
                # [07h] gốc dính: đạt khi vẽ hai nét bản vẽ ở BỀ DÀY GỐC w thì khe mực d − w chưa tới ngưỡng HỞ của G0.11 (≥ 1,5 px và ≥ 0,5 w)
                if (d <= max(0.5 * lw, d0 + 0.5, j['w'] + max(1.5, 0.5 * j['w']))) if dinh else (abs(d - d0) <= LECH_SS): continue
                if not dinh and abs(d - d0) <= 2 * NAN_G04:                # [07h] mỗi nét được nắn ≤ 3 px theo quan hệ (G0.4) -> khoảng tâm hai nét lệch ≤ 6 px: QA, không chặn
                    qa.append(f"SÁT NHAU lệch {abs(d - d0):.1f} px tại ({p[0]:.0f}, {p[1]:.0f}): gốc tách (tâm cách ≈ {d0:.1f} px), bản vẽ {d:.1f} px — trong mức nắn G0.4 (mỗi nét ≤ {NAN_G04:g} px), xem ảnh chồng"); continue
                loi.append(f"SÁT NHAU {'DÍNH→TÁCH' if dinh else 'lệch'} tại ({p[0]:.0f}, {p[1]:.0f}): hai nét gần song song, gốc {'dính mực' if dinh else 'tách'} (tâm cách ≈ {d0:.1f} px), bản vẽ cách {d:.1f} px — đo lại hướng/điểm đầu của nét, chỗ hội tụ dựng điểm chung"); continue
            if j['w'] >= DAY_MO:                                           # [07a] nét gốc DÀY/MỜ (≥ 8 px): điểm nhánh của xương lệch khỏi đỉnh thật ~ vài bề dày
                p2, _ = _mau_diem(sg, p, R + 1.5 * j['w'])
                if ka in p2 and kb in p2 and _dmin(p2[ka], p2[kb]) <= max(TRUNG, 0.5 * lw): continue
            if True: loi.append(f"CHẠM→HỞ tại ({p[0]:.0f}, {p[1]:.0f}): gốc dính mực (nét gốc dày {j['w']:.1f} px) mà bản vẽ hở {d:.1f} px — dựng điểm chung (giao/thuộc), không đo rời (G0.11)")
        elif j['loai'] == 'ho':
            E, N = (j['x'], j['y']), (j['x2'], j['y2']); q = ((E[0] + N[0]) / 2, (E[1] + N[1]) / 2)
            pts, _ = _mau_diem(sg, q, math.dist(E, N) / 2 + 4); ks = [k for k in pts if not isinstance(k, tuple)]
            if len(ks) < 2: continue
            kE = min(ks, key=lambda k: _dmin(pts[k], np.array([E]))); kN = min(ks, key=lambda k: _dmin(pts[k], np.array([N])))
            if kE == kN: continue
            if max(_dmin(pts[kE], np.array([E])), _dmin(pts[kN], np.array([N]))) > max(3.0, j["w"]):   # đầu mút gốc không nằm trên nét nào của bản vẽ
                hoi.append(f"({p[0]:.0f}, {p[1]:.0f}) đầu mút hở gốc không ứng nét bản vẽ (chữ/ký hiệu?)"); continue
            d = _dmin(pts[kE], pts[kN]); lw = max(pts[('lw', kE)], pts[('lw', kN)]) / ptpx
            can = max(1.0, min(HO_MOI * lw, 0.8 * j['khe']))          # khe mực tối thiểu: 1,5 nét mới, nhưng không đòi hơn 80% khe gốc
            if d - lw < can: loi.append(f"HỞ→DÍNH tại ({p[0]:.0f}, {p[1]:.0f}): gốc hở {j['khe']:.1f} px mà bản vẽ khe mực {max(0, d - lw):.1f} px < {can:.1f} px")
        else: hoi.append(f"({p[0]:.0f}, {p[1]:.0f}) {j.get('ly_do', '')}")
    if khong: qa.append(f"{len(khong)} chỗ chạm gốc mà bản vẽ chỉ có một nét đi qua (gộp nét? thiếu nét? — cautruc so nét): " + ', '.join(khong[:10]) + (' …' if len(khong) > 10 else ''))
    if hoi: qa.append(f"{len(hoi)} chỗ chạm/hở chưa chắc (model quyết theo quan hệ của hình, ghi lý do): " + '; '.join(hoi[:12]) + (' …' if len(hoi) > 12 else ''))
    return loi, qa
