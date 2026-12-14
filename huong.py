"""huong.py — [12f] HƯỚNG HÌNH THEO GỐC (người dùng chốt 2026-11-12): hình dựng theo đề phải có phương hướng tương đồng ảnh gốc.

Dùng chung cho các mẫu khối của dung.py (khoi_dd, nem, …):
  truc_goc(net, bo=[…])   -> các nét THẲNG DÀI trên gốc không thuộc khối (ứng viên trục tọa độ), mỗi nét có hướng (từ đầu gần tâm mực ra đầu xa = chiều mũi tên)
  khop_truc(anh_truc, ung) -> mỗi trục của bản dựng ghép với nét gốc gần hướng nhất: {tên: (lệch độ, có cùng chiều)}
  bao(D, f, lech)          -> QA "HƯỚNG KHÁC GỐC" cho trục lệch > 15°
Đề để tự do (xoay đáy, nêm nằm phía nào, chiều dương của x) -> mẫu thử các phương án, chọn phương án trục trùng gốc nhất; gốc không vẽ trục -> quy ước SGK.
"""
import math
import numpy as np

NGUONG = 15.0


def truc_goc(net, bo=(), min_dai=0.18):
    """net: mặt nạ nét (0/1). bo: danh sách mảng điểm px (n×2) của nét KHỐI bản dựng — nét gốc trùng các đường này bị bỏ.
    -> [(vec đơn vị theo chiều mũi tên, độ dài px, p0, p1)]"""
    import cv2
    H, W = net.shape; D = max(H, W)
    L = cv2.HoughLinesP((net * 255).astype(np.uint8), 1, np.pi / 360, threshold=max(20, int(0.06 * D)), minLineLength=int(min_dai * D * 0.6), maxLineGap=max(6, int(0.012 * D)))
    if L is None: return []
    seg = [tuple(map(float, l)) for l in np.asarray(L).reshape(-1, 4)]
    nhom = []                                                            # gộp đoạn cùng đường thẳng (lệch góc ≤ 3°, lệch khoảng ≤ 4 px)
    for x0, y0, x1, y1 in seg:
        g = math.atan2(y1 - y0, x1 - x0) % math.pi; n = np.array([-math.sin(g), math.cos(g)]); c = n @ [x0, y0]
        for G in nhom:
            if min(abs(G['g'] - g), math.pi - abs(G['g'] - g)) < math.radians(3) and abs(G['n'] @ [x0, y0] - G['c']) < 4:
                G['p'] += [(x0, y0), (x1, y1)]; break
        else: nhom.append(dict(g=g, n=n, c=c, p=[(x0, y0), (x1, y1)]))
    if bo:
        mk = np.zeros((H, W), np.uint8)
        for P in bo: cv2.polylines(mk, [np.round(np.asarray(P)).astype(np.int32).reshape(-1, 1, 2)], False, 1, 7)
    ys, xs = np.nonzero(net); tam = np.array([np.median(xs), np.median(ys)])
    def dau_mt(Q, ra):                                                   # mực cánh mũi tên (chữ V, cả hai bên) lùi sau đầu mút Q, ra = hướng ra ngoài
        r = max(6, int(0.022 * D)); x0, x1 = int(max(0, Q[0] - r)), int(min(W, Q[0] + r + 1)); y0, y1 = int(max(0, Q[1] - r)), int(min(H, Q[1] + r + 1))
        yy, xx = np.nonzero(net[y0:y1, x0:x1]); pts = np.c_[xx + x0, yy + y0] - Q
        if not len(pts): return 0
        dd = pts @ ra; sd = pts @ np.array([-ra[1], ra[0]]); lat = np.abs(sd)
        m = (dd > -r) & (dd < 1) & (lat > 2.5) & (lat < 0.8 * r) & (np.hypot(*pts.T) < r) & (lat > 0.15 * -dd) & (lat < 0.8 * -dd)
        return int(min((m & (sd > 0)).sum(), (m & (sd < 0)).sum()))
    out = []
    for G in nhom:
        e = np.array([math.cos(G['g']), math.sin(G['g'])]); t = np.array([e @ p for p in G['p']]); P0 = np.array(G['p'][int(t.argmin())]); P1 = np.array(G['p'][int(t.argmax())])
        def keo(Q, e_):                                                  # kéo đầu mút theo nét tới hết mực (khe ≤ 4 px) — đầu Hough thường hụt
            k, khe = 0, 0
            while khe <= 4 and k < D:
                k += 1; q = np.round(Q + e_ * k).astype(int)
                if not (0 <= q[0] < W and 0 <= q[1] < H): break
                khe = 0 if net[max(0, q[1] - 1):q[1] + 2, max(0, q[0] - 1):q[0] + 2].any() else khe + 1
            return Q + e_ * max(0, k - khe - 1)
        P0, P1 = keo(P0, -e), keo(P1, e)
        dai = float(np.linalg.norm(P1 - P0))
        if dai < min_dai * D: continue
        if bo:
            q = P0 + np.outer(np.linspace(0, 1, 60), P1 - P0); qi = np.clip(np.round(q).astype(int), 0, [W - 1, H - 1])
            if mk[qi[:, 1], qi[:, 0]].mean() > 0.8: continue                 # nét của khối (nằm gần hết trên nét bản dựng), không phải trục — trục luôn thò ra ngoài khối
        def dau(Q, ra):                                                  # mực lệch khỏi đường (cánh mũi tên) quanh đầu mút Q, phía trong đoạn
            r = max(6, int(0.022 * D)); x0, x1 = int(max(0, Q[0] - r)), int(min(W, Q[0] + r + 1)); y0, y1 = int(max(0, Q[1] - r)), int(min(H, Q[1] + r + 1))
            yy, xx = np.nonzero(net[y0:y1, x0:x1]); pts = np.c_[xx + x0, yy + y0] - Q
            if not len(pts): return 0
            dd = pts @ ra; lat = np.abs(pts @ np.array([-ra[1], ra[0]]))
            sd = pts @ np.array([-ra[1], ra[0]]); m = (dd > -r) & (dd < 1) & (lat > 2.5) & (lat < 0.8 * r) & (np.hypot(*pts.T) < r) & (lat > 0.15 * -dd) & (lat < 0.8 * -dd)   # cánh hình chữ V lùi sau đầu mút
            return int(min((m & (sd > 0)).sum(), (m & (sd < 0)).sum()))     # cánh mũi tên có ở CẢ hai bên
        e1 = (P1 - P0) / dai; a1, a0 = dau(P1, e1), dau(P0, -e1)
        if a0 > a1 * 1.3 or (abs(a0 - a1) <= 0.3 * max(a0, a1, 1) and np.linalg.norm(P1 - tam) < np.linalg.norm(P0 - tam)): P0, P1 = P1, P0   # chiều = đầu có cánh mũi tên; không rõ -> ra xa tâm mực
        out.append([(P1 - P0) / dai, dai, P0, P1])
    def gan_dt(Q, j):                                                    # khoảng cách từ Q tới đoạn thứ j
        _, _, A, B = out[j]; t = np.clip((Q - A) @ (B - A) / max(1e-9, (B - A) @ (B - A)), 0, 1); return float(np.linalg.norm(Q - (A + t * (B - A))))
    for i, c in enumerate(out):                                          # đầu mút trùng chỗ giao với trục khác = GỐC trục (đuôi) -> mũi tên ở đầu kia
        _, dai, P0, P1 = c; r = 0.03 * D
        g0 = any(gan_dt(P0, j) < r for j in range(len(out)) if j != i); g1 = any(gan_dt(P1, j) < r for j in range(len(out)) if j != i)
        if g1 and not g0: c[2], c[3] = P1, P0; c[0] = (P0 - P1) / dai
    return [tuple(c) for c in out]


def khop_truc(anh_truc, ung):
    """anh_truc: {tên: vec px của ảnh trục (theo chiều dương)}; ung: kết quả truc_goc.
    Ghép theo PHƯƠNG (không kể chiều) gần nhất — mỗi nét gốc dùng một lần — rồi mới so CHIỀU: trục vẽ ngược mũi tên gốc -> lệch ~180°.
    -> {tên: (lệch độ có hướng, chỉ số nét)}"""
    cap = []
    for k, v in anh_truc.items():
        v = np.asarray(v, float); v = v / (np.linalg.norm(v) + 1e-12)
        for i, (u, *_r) in enumerate(ung): cap.append((math.degrees(math.acos(min(1, abs(float(u @ v))))), k, i, math.degrees(math.acos(max(-1, min(1, float(u @ v)))))))
    Lm = max([c[1] for c in ung] or [1.0]); cap.sort(key=lambda c: c[0] - 15 * ung[c[2]][1] / Lm)   # gần phương + DÀI (trục là nét dài nhất cùng phương)
    kq, dung = {}, set()
    for dp, k, i, dh in cap:
        if k in kq or i in dung or dp > 40: continue
        kq[k] = (dh, i); dung.add(i)
    return kq


def doan_truc(P, M, k, kq, ung, t_mh):
    """[12f] độ dài trục theo GỐC: trục k ghép được với nét gốc (lệch ≤ 20°) -> (t0, t1) sao cho hai đầu trục bản dựng trùng hai đầu nét gốc
    (chiếu lên phương trục); không ghép được -> t_mh (mặc định của mẫu). P: hàm chiếu điểm 3D -> px; M: ma trận chiếu."""
    if k not in kq or kq[k][0] > 20: return t_mh
    _, _, A, B = ung[kq[k][1]]; O = P(np.zeros(3))[0]; m = M[:, 'xyz'.index(k)]; mm = float(m @ m)
    t0, t1 = float((A - O) @ m / mm), float((B - O) @ m / mm)
    t1 = max(t1, t_mh[1] * 0.6); t0 = min(0.0, max(t0, t_mh[0] * 3 if t_mh[0] < 0 else -0.5 * abs(t_mh[1])))
    return (t0, t1)


def diem(anh_truc, ung):
    """điểm trùng hướng (càng lớn càng giống gốc): tổng cos lệch của các trục ghép được; gốc không có nét trục -> 0"""
    if not ung: return 0.0
    return sum(math.cos(math.radians(min(d, 90))) for d, _ in khop_truc(anh_truc, ung).values())


def bao(D, f, anh_truc, ung, ten='trục'):
    """ghi QA cho trục lệch hướng gốc > NGUONG; in bảng ngắn"""
    if not ung: print('  hướng: gốc không vẽ trục thẳng dài -> theo quy ước SGK'); return
    kq = khop_truc(anh_truc, ung); lech = {k: d for k, (d, _) in kq.items()}
    print('  hướng so gốc: ' + ', '.join(f'{ten} {k} lệch {d:.0f}°' for k, d in lech.items()))
    xa = [f'{k} ({d:.0f}°)' for k, d in lech.items() if d > NGUONG]
    if xa: D.qa(f, f'HƯỚNG KHÁC GỐC: {ten} ' + ', '.join(xa) + ' — gốc vẽ khác hướng mô hình theo đề (gốc tự mâu thuẫn hoặc khai sai); đã vẽ ĐÚNG ĐỀ, xem ảnh so sánh')


# ---------------------------------------------------------------- trục có TÊN (model khai hướng mũi tên từng trục khi nhìn gốc)
HUONG = {'phai': 0, 'tren_phai': 45, 'len': 90, 'tren_trai': 135, 'trai': 180, 'duoi_trai': 225, 'xuong': 270, 'duoi_phai': 315}


def la_ban(khai):
    """hướng khai (8 hướng) -> vec px"""
    return {k: np.array([math.cos(math.radians(HUONG[h])), -math.sin(math.radians(HUONG[h]))]) for k, h in (khai or {}).items() if h in HUONG}


def muc_tieu(ung, khai):
    """khai: {x: 'duoi_phai', y: 'phai', z: 'len'} (hướng mũi tên trên GỐC, ảnh y lên) -> {tên: vec px (ảnh y xuống)}: nét trục gốc gần hướng khai nhất
    (lệch ≤ 35°, ưu tiên nét dài); không có nét -> chính hướng khai"""
    kq = {}
    for k, h in (khai or {}).items():
        if h not in HUONG: raise SystemExit(f'dung: huong_truc.{k} = `{h}` không hiểu — dùng: ' + ', '.join(HUONG))
        g = math.radians(HUONG[h]); v = np.array([math.cos(g), -math.sin(g)])
        ok = [(c[1] * float(c[0] @ v) ** 4, c[0]) for c in ung if c[0] @ v > math.cos(math.radians(50))]   # khai theo 8 hướng: nhận nét lệch ≤ 50°, chọn theo dài × cos⁴(lệch)
        kq[k] = max(ok, key=lambda q: q[0])[1] if ok else v
    return kq


def diem_ten(anh_truc, mt):
    """trung bình cos(lệch) giữa ảnh trục bản dựng và mục tiêu cùng tên"""
    c = [float(np.asarray(anh_truc[k]) @ v / (np.linalg.norm(anh_truc[k]) + 1e-12)) for k, v in mt.items() if k in anh_truc]
    return float(np.mean(c)) if c else 0.0


def bao_ten(D, f, anh_truc, mt):
    lech = {k: math.degrees(math.acos(max(-1, min(1, float(np.asarray(anh_truc[k]) @ v / (np.linalg.norm(anh_truc[k]) + 1e-12)))))) for k, v in mt.items() if k in anh_truc}
    print('  hướng so gốc: ' + ', '.join(f'trục {k} lệch {d:.0f}°' for k, d in lech.items()))
    xa = [f'{k} ({d:.0f}°)' for k, d in lech.items() if d > NGUONG]
    if xa: D.qa(f, 'HƯỚNG KHÁC GỐC: trục ' + ', '.join(xa) + ' — gốc vẽ trục khác hướng mô hình theo đề (gốc tự mâu thuẫn hoặc khai `huong_truc` sai); đã vẽ ĐÚNG ĐỀ, xem ảnh so sánh')


# ---------------------------------------------------------------- [12f] máy tự đọc TÊN trục (chữ x, y, z cạnh đầu mũi tên) bằng tesseract
def doc_ten(a_, ung, D_=None):
    """-> {tên: chỉ số nét trong ung}: cắt vùng quanh đầu mũi tên (và hơi lùi), đọc một ký tự x|y|z; trùng tên -> giữ nét dài hơn. Không có tesseract -> {}"""
    import shutil, subprocess, tempfile, os, cv2
    if not shutil.which('tesseract') or not ung: return {}
    H, W = a_.shape[:2]; D = D_ or max(H, W); r = int(0.07 * D); kq = {}
    g = cv2.cvtColor(a_, cv2.COLOR_RGB2GRAY) if a_.ndim == 3 else a_
    for i, (u, dai, P0, P1) in enumerate(ung):
        tot = None
        for lui in (0.0, 0.06):                                          # chữ thường ở cạnh mũi tên, đôi khi lùi vào trong một chút
            c = P1 - u * lui * D; x0, x1, y0, y1 = int(max(0, c[0] - r)), int(min(W, c[0] + r)), int(max(0, c[1] - r)), int(min(H, c[1] + r))
            im = g[y0:y1, x0:x1].copy()
            if im.size < 25: continue
            # xóa nét thẳng của chính trục (và mũi tên) để còn lại chữ
            m = np.zeros_like(im); q0 = (P0 - [x0, y0]).astype(int); q1 = (P1 - [x0, y0]).astype(int)
            cv2.line(m, tuple(int(v) for v in q0), tuple(int(v) for v in q1), 255, max(5, int(0.012 * D))); cv2.circle(m, tuple(int(v) for v in q1), int(0.03 * D), 255, -1)
            im[m > 0] = 255; im = cv2.resize(im, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
            fd, fn = tempfile.mkstemp(suffix='.png'); os.close(fd); cv2.imwrite(fn, im)
            for psm in ('10', '8', '7'):
                o = subprocess.run(['tesseract', fn, '-', '--psm', psm, '-c', 'tessedit_char_whitelist=xyzXYZ'], capture_output=True, text=True).stdout.strip().lower()
                if len(o) == 1 and o in 'xyz': tot = o; break
            os.remove(fn)
            if tot: break
        if tot and (tot not in kq or dai > ung[kq[tot]][1]): kq[tot] = i
    return kq
