#!/usr/bin/env python3
"""khung.py — [06p] MÁY DỰNG KHUNG CỨNG từ ảnh gốc (QUY_TAC G0.7), giai đoạn 1.

Tách: miền tô màu (mã màu phẳng chủ đạo, điểm trong miền), vùng gạch/lưới (chỉ vị trí — kiểu gạch: giai đoạn 2),
chấm (tâm, bán kính), nhãn (tâm, chiều cao chữ -> cỡ chữ pt quy đổi, sàn 7 pt), đoạn thẳng (liền/đứt), elip.
Mục máy không chắc ghi `chac: false` + lý do — model chỉ xem đúng các mục đó (phóng vùng), không xem lại cả ảnh.

  python3 khung.py GOI FIG [--wpt 148.8] [--nen-xam]    -> QA/figflow/work/F/F_khung.yaml + F_khung.png, in tóm tắt ngắn
  (figflow loại sgk + `g0:` tự chạy; g0check gọi so_sanh(): nhãn / chấm / màu tô của bản vẽ phải khớp khung)
"""
import json, math, pathlib, re, shutil, subprocess, sys, tempfile
import numpy as np

CAP = 0.70             # chiều cao chữ hoa/chữ có nét lên ≈ 0,70 em
SAN_PT = 7.0


def _img(p):
    from PIL import Image
    return np.array(Image.open(p).convert('RGB')).astype(np.float32)


def _hsv(a):
    mx, mn = a.max(2), a.min(2); return (mx - mn) / np.maximum(mx, 1e-6), mx / 255, a.mean(2)


def _wpt(pkg, f, mp=None):
    """bề rộng in (pt): \\includegraphics trong main.tex, hoặc suy từ TikZ đã vẽ (x = … cm và map của H.khop)"""
    t = (pkg / 'main.tex').read_text(encoding='utf-8') if (pkg / 'main.tex').exists() else ''
    m = re.search(r'\\includegraphics\[width=([\d.]+)pt[^\]]*\]\{(?:media/)?fig/%s' % f, t)
    if m: return float(m.group(1))
    tp = pkg / 'fig' / f'{f}.tex'
    if mp and tp.exists():
        m = re.search(r'\\begin\{tikzpicture\}\[[^\]]*x=([\d.]+)cm', tp.read_text(encoding='utf-8'))
        if m:
            from PIL import Image
            return Image.open(pkg / 'media' / 'fig' / f'{f}.png').size[0] * float(m.group(1)) * 28.45 / mp[2]
    for q_ in (pkg / 'QA' / 'main_strict.tex', pkg / 'QA' / 'main_v1.tex'):   # [12i] bản main.tex TRƯỚC khi cài hình (còn \includegraphics[width=…pt])
        if q_.exists():
            m = re.search(r'\\includegraphics\[width=([\d.]+)pt[^\]]*\]\{(?:media/)?fig/%s' % f, q_.read_text(encoding='utf-8'))
            if m: return float(m.group(1))
    import os, yaml                                                   # [12i] hình đã cài (\input, không còn \includegraphics): cỡ in đo từ docx lúc goi_y (CFG/kich_thuoc.yaml)
    for c in (os.environ.get('MATHDB_CFG'), pkg / 'cfg', pkg / 'CFG', pkg.parent / 'CFG', pkg.parent.parent / 'CFG'):
        if c and (pathlib.Path(c) / 'kich_thuoc.yaml').exists():
            try:
                v = (yaml.safe_load((pathlib.Path(c) / 'kich_thuoc.yaml').read_text(encoding='utf-8')) or {}).get(f) or {}
                if v.get('rong_pt'): return float(v['rong_pt'])
            except Exception: pass
    return None


def tach(png, wpt=None, nen_xam=False):
    import cv2
    a = _img(png); H, W = a.shape[:2]; S, V, G = _hsv(a)
    ink = ((G < 150) & (S < 0.35)) | ((S >= 0.35) & (V < 0.6))
    out = {'W': W, 'H': H, 'wpt': wpt, 'mau': [], 'gach': [], 'cham': [], 'nhan': [], 'doan': [], 'elip': []}
    k3 = np.ones((3, 3), np.uint8)
    dt = cv2.distanceTransform(ink.astype(np.uint8), cv2.DIST_L2, 3)
    ridge = ink & (dt >= cv2.dilate(dt, k3) - 1e-6)
    nua = max(1.0, float(np.median(dt[ridge]))) if ridge.any() else 1.0          # nửa bề dày nét điển hình (px) = dt trên sống nét
    out['nua_net'] = round(nua, 2)
    # [06q] mực MỞ RỘNG: + nét/chữ màu (cyan, xanh lam, đỏ) + nét xám nhạt; bỏ khối dày (miền tô) — dùng cho nhãn, nối nét
    ro0 = int(math.ceil(nua)) + 1
    inkc = ink | (S >= 0.4) | ((G < 200) & (S < 0.12) & (V < 0.8))
    _day = cv2.morphologyEx(inkc.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ro0 + 5, 2 * ro0 + 5)))
    thick = cv2.dilate(_day, k3, iterations=2) > 0
    inkc = (inkc & ~thick) | ink
    # ---- vùng gạch/lưới: nhiều lần đổi mực/giấy theo hàng hoặc cột (nét đơn ≤ 2 lần), diện rộng
    i8 = ink.astype(np.float32)
    trx = cv2.boxFilter(np.abs(np.diff(i8, axis=1, prepend=0)), -1, (21, 21), normalize=False)
    tryy = cv2.boxFilter(np.abs(np.diff(i8, axis=0, prepend=0)), -1, (21, 21), normalize=False)
    tx = (np.maximum(trx, tryy) >= 3.5 * 21) & (cv2.blur(i8, (21, 21)) > 0.12)
    hm = cv2.morphologyEx(tx.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(hm)
    gach = np.zeros_like(ink)
    for i in range(1, n):
        if st[i, 4] >= 1500 and min(st[i, 2], st[i, 3]) >= 30:
            x, y, w, h = (int(v) for v in st[i, :4]); kg = kieu_gach(ink, [x, y, x + w, y + h], nua)
            if not kg['ho'] or min(z['chu_ky'] for z in kg['ho']) > min(20.0, max(14.0, 0.025 * math.hypot(W, H))): continue   # [07k] nét to thưa (không có chu kỳ gạch) -> không phải vùng gạch (FIG013)
            m = lab == i; gach |= cv2.dilate(m.astype(np.uint8), k3, iterations=2) > 0
            out['gach'].append({'bbox': [x, y, x + w, y + h], 'chac': False,
                                                                       'ly_do': 'nhãn trong vùng gạch máy không tách', '_ink': True})
    # ---- miền tô màu (phẳng chủ đạo) + xám
    cand = (S >= 0.10) & (V >= 0.55) & ~ink
    if not nen_xam: cand |= (S < 0.08) & (G >= 150) & (G <= 228)
    cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    if cand.any():
        px = a[cand]; lab_ = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
        K = min(4, max(1, len(px) // 500))
        cv2.setRNGSeed(0)   # [24b] kmeans++ dùng RNG chung của OpenCV: đặt lại để kết quả không phụ thuộc lệnh chạy trước (ca 2B_g0_FIG011 chập chờn)
        _, lb, cen = cv2.kmeans(lab_, K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
        lb = lb.ravel(); grp = list(range(K))
        for i in range(K):                                  # gộp cụm gần nhau (ΔE < 10)
            for j in range(i):
                if np.linalg.norm(cen[i] - cen[j]) < 10: grp[i] = grp[j]; break
        full = np.full((H, W), -1, np.int32); full[cand] = np.array([grp[x] for x in lb])
        for g in sorted(set(grp)):
            m = cv2.morphologyEx((full == g).astype(np.uint8), cv2.MORPH_CLOSE, k3)
            n, lab, st, _ = cv2.connectedComponentsWithStats(m)
            for i in range(1, n):
                if st[i, 4] < 0.004 * W * H: continue
                mi = lab == i; rgb = np.median(a[mi], 0).astype(int)
                dm = cv2.distanceTransform(mi.astype(np.uint8), cv2.DIST_L2, 3); y0, x0 = np.unravel_index(int(dm.argmax()), dm.shape)
                x, y, w, h = (int(v) for v in st[i, :4]); s_ = _hsv(rgb[None, None, :].astype(np.float32))[0][0, 0]
                out['mau'].append({'hex': '#%02X%02X%02X' % tuple(rgb), 'dien_tich': round(float(st[i, 4]) / (W * H), 4),
                                   'bbox': [x, y, x + w, y + h], 'trong': [int(x0), int(y0)], 'xam': bool(s_ < 0.08)})
    # ---- chấm: sống sót qua mở hình tròn r = 2 (nét mảnh mất), tròn đều
    ro = int(math.ceil(nua)) + 1
    op = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ro + 1, 2 * ro + 1)))
    n, lab, st, cc = cv2.connectedComponentsWithStats(op)
    for i in range(1, n):
        x, y, w, h, ar = (int(v) for v in st[i]); r = (w + h) / 4
        if (2 * ro + 1 <= w <= 24 and 2 * ro + 1 <= h <= 24 and abs(w - h) <= 2 and 0.6 <= ar / (w * h) <= 0.9 and not gach[int(cc[i][1]), int(cc[i][0])]
                and float(dt[y:y + h, x:x + w].max()) >= 1.8 * nua + 1):          # dày hẳn hơn nét
            cx, cy = float(cc[i][0]), float(cc[i][1]); rr = r + 3
            ring = [ink[int(round(cy + rr * math.sin(t)))][int(round(cx + rr * math.cos(t)))] for t in np.linspace(0, 2 * math.pi, 144, endpoint=False)
                    if 0 <= cy + rr * math.sin(t) < H - 0.5 and 0 <= cx + rr * math.cos(t) < W - 0.5]
            fr = float(np.mean(ring)) if ring else 1.0      # chấm thật: vòng quanh chỉ cắt vài nét; chỗ giao nét đậm: vòng cắt nhiều mực
            ok = fr < 0.3
            out['cham'].append({'x': round(cx, 1), 'y': round(cy, 1), 'r': round(r, 1), 'chac': ok,
                                **({} if ok else {'ly_do': 'chỗ giao nét đậm'})})
    dotm = cv2.dilate(op, k3, iterations=2) > 0
    # ---- nhãn: mảnh mực nhỏ không phải nét dài / nét đứt / chấm, gom theo dòng
    n, lab, st, cc = cv2.connectedComponentsWithStats((inkc & ~gach).astype(np.uint8), connectivity=8)
    gl = []; dash = np.zeros_like(ink)
    for i in range(1, n):
        x, y, w, h, ar = (int(v) for v in st[i])
        if max(w, h) > 45 or h < 5 or ar < 8: continue
        ys_, xs_ = np.nonzero(lab[y:y + h, x:x + w] == i)
        (_, _), (ra, rb), _ = cv2.minAreaRect(np.column_stack([xs_, ys_]).astype(np.float32))
        if min(ra, rb) <= 2 * nua + 1.5 and max(ra, rb) >= 1.8 * min(ra, rb):      # vạch nét đứt / mẩu nét (kể cả xiên)
            if max(w, h) <= 20: dash[lab == i] = True
            continue
        if dotm[int(cc[i][1]), int(cc[i][0])] and abs(w - h) <= 3 and ar > 0.55 * w * h: continue   # chấm
        if float(dt[y:y + h, x:x + w][lab[y:y + h, x:x + w] == i].max()) > 2.2 * nua + 0.5: continue  # khối đặc (mũi tên, chấm dính) — không phải chữ
        gl.append([x, y, x + w, y + h])
    gl.sort(); used = [False] * len(gl); groups = []
    for i, b in enumerate(gl):
        if used[i]: continue
        g = list(b); used[i] = True; ch = True
        while ch:
            ch = False
            for j, c in enumerate(gl):
                if used[j]: continue
                hh = max(g[3] - g[1], c[3] - c[1]); ov = min(g[3], c[3]) - max(g[1], c[1])
                gap = max(c[0] - g[2], g[0] - c[2])
                if ov > 0.25 * min(g[3] - g[1], c[3] - c[1]) and gap < 0.7 * hh:
                    g = [min(g[0], c[0]), min(g[1], c[1]), max(g[2], c[2]), max(g[3], c[3])]; used[j] = True; ch = True
        groups.append(g)
    hs = [g[3] - g[1] for g in groups if g[3] - g[1] >= 9]; hmed = float(np.median(hs)) if hs else 9.0
    nho = [g for g in groups if g[3] - g[1] < max(9, 0.45 * hmed)]; ctr = lambda g: ((g[0] + g[2]) / 2, (g[1] + g[3]) / 2)
    bo = set()
    for i, a_ in enumerate(nho):          # chuỗi mảnh nhỏ thẳng hàng, cách đều = nét đứt (không phải chữ)
        pa = ctr(a_)
        for j, b_ in enumerate(nho):
            if j == i or math.dist(pa, ctr(b_)) > 30: continue
            pb = ctr(b_); d = np.subtract(pb, pa); L_ = float(np.hypot(*d))
            for q, c_ in enumerate(nho):
                if q in (i, j): continue
                pc = ctr(c_); w_ = np.subtract(pc, pa)
                if math.dist(pb, pc) <= 30 and abs(d[0] * w_[1] - d[1] * w_[0]) / max(L_, 1e-9) < 2.0: bo |= {i, j, q}
    groups = [g for g in groups if not any(g is nho[k] for k in bo)]
    s_pt = (wpt / W) if wpt else None
    for g in groups:
        h = g[3] - g[1]; d = {'x': round((g[0] + g[2]) / 2, 1), 'y': round((g[1] + g[3]) / 2, 1), 'h': h, 'bbox': g, 'chac': True}
        if s_pt: d['pt'] = round(max(h * s_pt / CAP, SAN_PT), 1)
        if h < max(9, 0.45 * hmed): d.update(chac=False, ly_do='mảnh nhỏ: chữ nhỏ (α, x…) hay mẩu nét đứt? — phóng xem')
        elif h < 0.75 * hmed: d.update(chac=False, ly_do='chữ thấp (chữ thường x, a, …?) — cỡ chữ có thể nhỏ hơn thật')
        out['nhan'].append(d)
    # ---- đoạn thẳng (LSD) + liền/đứt
    try:
        lsd = cv2.createLineSegmentDetector(); segs = lsd.detect(G.astype(np.uint8))[0]
    except Exception: segs = None
    keep = []
    if segs is not None:
        for s_ in segs.reshape(-1, 4):
            x0, y0, x1, y1 = (float(v) for v in s_); L = math.hypot(x1 - x0, y1 - y0)
            if L < 15: continue
            t = np.linspace(0, 1, max(10, int(L))); nx, ny = -(y1 - y0) / L, (x1 - x0) / L; R = int(math.ceil(nua))
            sm = [any(ink[min(H - 1, max(0, int(round(y0 + (y1 - y0) * k + o * ny)))), min(W - 1, max(0, int(round(x0 + (x1 - x0) * k + o * nx))))]
                      for o in range(-R, R + 1)) for k in t]
            fr = float(np.mean(sm)); runs = sum(1 for a_, b_ in zip(sm, sm[1:]) if a_ and not b_)
            kieu = 'dut' if 0.25 < fr < 0.85 and runs >= 3 else ('lien' if fr >= 0.85 else '?')
            keep.append({'a': [round(x0, 1), round(y0, 1)], 'b': [round(x1, 1), round(y1, 1)], 'kieu': kieu, 'chac': kieu != '?'})
    hl = cv2.HoughLinesP(dash.astype(np.uint8) * 255, 1, math.pi / 360, 18, minLineLength=25, maxLineGap=14)
    for x0, y0, x1, y1 in (hl.reshape(-1, 4) if hl is not None else []):
        keep.append({'a': [float(x0), float(y0)], 'b': [float(x1), float(y1)], 'kieu': 'dut', 'chac': True})
    out['doan'] = _gop(keep)
    # ---- elip: mảnh cong còn lại sau khi bỏ đoạn thẳng
    rem = ink.astype(np.uint8).copy()
    for s_ in out['doan']:
        if math.dist(s_['a'], s_['b']) < 50 and s_['kieu'] != 'dut': continue
        cv2.line(rem, tuple(int(v) for v in s_['a']), tuple(int(v) for v in s_['b']), 0, 5)
    rem[gach] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(rem)
    for i in range(1, n):
        if st[i, 4] < 40 or max(st[i, 2], st[i, 3]) < 25: continue
        ys, xs = np.nonzero(lab == i); P = np.column_stack([xs, ys]).astype(np.float32)
        if len(P) < 6: continue
        (cx, cy), (A, B), ang = cv2.fitEllipse(P)
        if not (A > 4 and B > 4): continue
        th = math.radians(ang); c, s2 = math.cos(th), math.sin(th)
        u = ((xs - cx) * c + (ys - cy) * s2) / (A / 2); v = (-(xs - cx) * s2 + (ys - cy) * c) / (B / 2)
        res = float(np.mean(np.abs(np.hypot(u, v) - 1))) * min(A, B) / 2
        if res <= 1.5: out['elip'].append({'c': [round(cx, 1), round(cy, 1)], 'truc': [round(A / 2, 1), round(B / 2, 1)], 'goc': round(ang, 1),
                                             'chac': res <= 0.8})
    # ---- [06q] bảng chạm/hở nét (G0.11): xương của NÉT (cả nét xám nhạt; bỏ miền tô dày, chữ, chấm, vùng gạch thật)
    import cham
    net = inkc & ~thick
    import lop                                                               # [07g] tách lớp: chữ/ký hiệu MÀU không phải nét (FIG011 "a" dính cạnh S0)
    _cm = cv2.dilate(lop.tach(np.clip(a, 0, 255).astype(np.uint8))['chu_mau'].astype(np.uint8), k3, iterations=3) > 0     # nới 3 px: viền tối JPEG quanh chữ màu
    net = net & ~_cm
    # vùng gạch thưa một chiều (≥ 6 đoạn song song, cách ≤ 14 px): thêm vào vùng gạch
    for gm in _gach_song_song(out['doan'], H, W, nua):
        ys_, xs_ = np.nonzero(gm); bb_ = [int(xs_.min()), int(ys_.min()), int(xs_.max()), int(ys_.max())]; kg = kieu_gach(ink, bb_, nua)
        if not kg['ho'] or min(z['chu_ky'] for z in kg['ho']) > min(20.0, max(14.0, 0.025 * math.hypot(W, H))): continue      # [07k] không có chu kỳ gạch -> các nét to song song, không phải gạch
        gach |= gm; out['gach'].append({'bbox': bb_, 'chac': False, 'ly_do': 'gạch một chiều (đoạn song song)'})
    for g_ in out['gach']:                       # [07k] đo kiểu + mật độ từng vùng gạch (không còn "chưa đo")
        g_.pop('_ink', None); g_['kieu'] = kieu_gach(ink, g_['bbox'], nua)
        k_ = g_['kieu']; g_['ly_do'] = f"{k_['kieu']}: " + '; '.join(f"nét ∠{z['goc']:.0f}° cách {z['chu_ky']:.1f} px" for z in k_['ho']) + f" · mật độ mực {k_['mat_do']:.2f}"
    bo = gach | thick | _cm                    # khối dày (chấm màu, mũi tên đặc, miền tô) che chỗ nối -> không kết luận hở ở đó
    for d in out['nhan']: x0, y0, x1, y1 = d['bbox']; bo[max(0, y0 - 2):y1 + 3, max(0, x0 - 2):x1 + 3] = True
    for d in out['cham']: cv2.circle(bo.view(np.uint8), (int(d['x']), int(d['y'])), int(d['r']) + 2, 1, -1)
    dtn = cv2.distanceTransform(net.astype(np.uint8), cv2.DIST_L2, 3)
    out['noi'] = cham.bang(net, dtn, bo); out['_net'] = net
    return out


def kieu_gach(ink, bbox, nua=1.0):
    """[07k] ĐO KIỂU + MẬT ĐỘ vùng gạch/lưới (giai đoạn 2): phổ Fourier 2D của mực trong bbox -> các HỌ nét song song.
    -> {'ho': [{'goc': độ (hướng nét, 0..180), 'chu_ky': px (khoảng cách hai nét kề), 'manh': 0..1}], 'kieu': 'mot_chieu'|'cheo'|'luoi'|'khong_ro', 'mat_do': mực/diện tích}"""
    import cv2
    x0, y0, x1, y1 = (int(v) for v in bbox); sub = np.asarray(ink[max(0, y0):y1 + 1, max(0, x0):x1 + 1], np.float32)
    if min(sub.shape) < 16: return {'ho': [], 'kieu': 'khong_ro', 'mat_do': float(sub.mean()) if sub.size else 0.0}
    h, w = sub.shape; N = 256; mat_do = float(sub.mean())
    f = (sub - sub.mean()) * np.outer(np.hanning(h), np.hanning(w))
    F = np.abs(np.fft.fftshift(np.fft.fft2(f, s=(N, N))))
    yy, xx = np.indices(F.shape); fx, fy = (xx - N // 2) / N, (yy - N // 2) / N; r = np.hypot(fx, fy)
    F[(r < 1.0 / max(8.0, 1.2 * max(h, w) / 3.0)) | (r > 0.5)] = 0               # bỏ tần số thấp (bao hình) và vượt Nyquist
    half = (fy > 0) | ((fy == 0) & (fx > 0)); F[~half] = 0                         # nửa mặt phẳng (đối xứng)
    mx = float(F.max()) if F.size else 0.0
    if mx <= 0: return {'ho': [], 'kieu': 'khong_ro', 'mat_do': mat_do}
    ho = []; G = F.copy()
    for _ in range(6):
        i = int(np.argmax(G)); v = float(G.flat[i])
        if v < 0.30 * mx: break
        j, k = np.unravel_index(i, G.shape); ang = (math.degrees(math.atan2(fy[j, k], fx[j, k])) + 90) % 180     # hướng NÉT ⟂ vectơ sóng
        per = 1.0 / float(r[j, k]); ho.append({'goc': round(ang, 1), 'chu_ky': round(per, 1), 'manh': round(v / mx, 2)})
        G[(np.hypot(fx - fx[j, k], fy - fy[j, k]) < 0.012)] = 0
    # gộp họ cùng hướng (±8°) và cùng chu kỳ (±20%): họ mạnh nhất giữ lại
    gop = []
    for hh in sorted(ho, key=lambda z: -z['manh']):
        if not any(min(abs(hh['goc'] - g['goc']), 180 - abs(hh['goc'] - g['goc'])) < 8 and abs(hh['chu_ky'] / g['chu_ky'] - 1) < 0.2 for g in gop): gop.append(hh)
    # họ khác hướng: cạnh gần song song (< 8°) cùng một họ nếu chu kỳ ≥ 2× nhau (hài bậc 2)
    hs = []
    for hh in gop:
        if not any(min(abs(hh['goc'] - g['goc']), 180 - abs(hh['goc'] - g['goc'])) < 8 for g in hs): hs.append(hh)
    n = len(hs)
    kieu = 'khong_ro' if n == 0 else ('mot_chieu' if n == 1 else ('cheo' if n == 2 else 'luoi'))
    return {'ho': hs[:4], 'kieu': kieu, 'mat_do': round(mat_do, 3)}


def _gach_song_song(segs, H, W, nua=1.0):
    """nhóm ≥ 6 đoạn ngắn song song (lệch góc ≤ 4°), tâm cách nhau ≤ 14 px theo pháp tuyến, chồng nhau theo phương -> mặt nạ bao lồi"""
    import cv2
    S = [s for s in segs if 8 <= math.dist(s['a'], s['b']) <= 0.6 * max(H, W)]
    ang = lambda s: math.degrees(math.atan2(s['b'][1] - s['a'][1], s['b'][0] - s['a'][0])) % 180
    out, used = [], set()
    for i, s in enumerate(S):
        if i in used: continue
        a0 = ang(s); th = math.radians(a0); n_ = (-math.sin(th), math.cos(th)); d_ = (math.cos(th), math.sin(th))
        grp = [j for j, t in enumerate(S) if j not in used and min(abs(ang(t) - a0), 180 - abs(ang(t) - a0)) <= 4]
        if len(grp) < 6: continue
        c = lambda t: ((t['a'][0] + t['b'][0]) / 2, (t['a'][1] + t['b'][1]) / 2)
        grp.sort(key=lambda j: c(S[j])[0] * n_[0] + c(S[j])[1] * n_[1])
        run = [grp[0]]
        for j in grp[1:] + [None]:
            if j is not None:
                pj, pl = c(S[j]), c(S[run[-1]])
                gap = (pj[0] - pl[0]) * n_[0] + (pj[1] - pl[1]) * n_[1]; along = abs((pj[0] - pl[0]) * d_[0] + (pj[1] - pl[1]) * d_[1])
                if max(3.0, 2 * nua + 2) <= gap <= 14 and along <= 0.8 * max(math.dist(S[j]['a'], S[j]['b']), math.dist(S[run[-1]]['a'], S[run[-1]]['b'])): run.append(j); continue
                if gap < max(3.0, 2 * nua + 2): continue          # hai mép của CÙNG một nét (LSD) — không phải gạch
            if len(run) >= 6:
                pts = np.array([p for q in run for p in (S[q]['a'], S[q]['b'])], np.int32)
                m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, cv2.convexHull(pts), 1); out.append(m > 0); used |= set(run)
            run = [j] if j is not None else []
    return out


def _cr(u, v): return float(u[0] * v[1] - u[1] * v[0])


def _gop(segs):
    """gộp đoạn cùng phương nối tiếp (LSD hay cắt một nét thành nhiều mảnh)"""
    out = []
    for s in sorted(segs, key=lambda s: -math.dist(s['a'], s['b'])):
        a, b = np.array(s['a']), np.array(s['b']); d = (b - a) / max(np.linalg.norm(b - a), 1e-9); done = False
        for o in out:
            p, q = np.array(o['a']), np.array(o['b']); e = (q - p) / max(np.linalg.norm(q - p), 1e-9)
            if abs(d @ e) > 0.995 and abs(_cr(e, a - p)) < 2.0 and abs(_cr(e, b - p)) < 2.0:
                ts = [0, float((q - p) @ e), float((a - p) @ e), float((b - p) @ e)]
                if min(ts[2:]) <= ts[1] + 6 and max(ts[2:]) >= -6:
                    lo, hi = min(ts), max(ts); o['a'] = [round(float(x), 1) for x in p + lo * e]; o['b'] = [round(float(x), 1) for x in p + hi * e]
                    if o['kieu'] != s['kieu']: o['kieu'], o['chac'] = '?', False
                    done = True; break
        if not done: out.append(dict(s))
    return out


def ve(png, k, path):
    """ảnh kiểm khung: xanh = đoạn liền, cam = đứt, tím = elip, đỏ = chấm, lục = nhãn, vàng = gạch, ô màu = miền tô"""
    import cv2
    a = _img(png).astype(np.uint8)[:, :, ::-1].copy(); a = (a * 0.45 + 140).astype(np.uint8)
    for s in k['doan']: cv2.line(a, tuple(int(v) for v in s['a']), tuple(int(v) for v in s['b']), {'lien': (200, 80, 0), 'dut': (0, 140, 255)}.get(s['kieu'], (120, 120, 120)), 1)
    for e in k['elip']: cv2.ellipse(a, (tuple(int(v) for v in e['c']), tuple(int(2 * v) for v in e['truc']), e['goc']), (200, 0, 200), 1)
    for d in k['cham']: cv2.circle(a, (int(d['x']), int(d['y'])), int(d['r']) + 2, (0, 0, 230), 1)
    for d in k['nhan']: cv2.rectangle(a, tuple(d['bbox'][:2]), tuple(d['bbox'][2:]), (0, 170, 0) if d['chac'] else (0, 200, 255), 1)
    for g in k['gach']: cv2.rectangle(a, tuple(g['bbox'][:2]), tuple(g['bbox'][2:]), (0, 220, 220), 1)
    for m in k['mau']: cv2.circle(a, tuple(m['trong']), 5, tuple(int(m['hex'][i:i + 2], 16) for i in (5, 3, 1)), -1); cv2.circle(a, tuple(m['trong']), 5, (0, 0, 0), 1)
    cv2.imwrite(str(path), a)


def tom_tat(k):
    """in ngắn (tiết kiệm token): số thành phần + chỉ các mục chưa chắc"""
    L = [f"khung: {len(k['doan'])} đoạn ({sum(s['kieu'] == 'dut' for s in k['doan'])} đứt), {len(k['elip'])} elip, {len(k['cham'])} chấm, "
         f"{len(k['nhan'])} nhãn, {len(k['mau'])} miền tô, {len(k['gach'])} vùng gạch"]
    L += [f"  màu {m['hex']} tại {tuple(m['trong'])} ({m['dien_tich'] * 100:.1f}%)" for m in k['mau']]
    L += [f"  nhãn ({d['x']:.0f}, {d['y']:.0f}) cao {d['h']} px" + (f" -> {d['pt']} pt" if 'pt' in d else '') + ('' if d['chac'] else f" · CHƯA CHẮC: {d['ly_do']}") for d in k['nhan']]
    L += [f"  gạch {tuple(g['bbox'])} · CHƯA CHẮC: {g['ly_do']}" for g in k['gach']]
    n = sum(1 for s in k['doan'] if not s['chac'])
    if n: L.append(f'  {n} đoạn chưa rõ liền/đứt (xem F_khung.png, xám)')
    return '\n'.join(L)


def goc_de(png, xy, k=None):
    """[G0.6] chỗ nhãn (tâm xy, px gốc) trên ẢNH GỐC có bị nét đè/sát không -> ('de' | 'sach' | '?', mô tả).
    Nét = mảng mực lớn hơn hẳn khối chữ, chạm vùng chữ nới 0,3 chiều cao chữ."""
    import cv2
    k = k or tach(png); a = _img(png); S, V, G = _hsv(a); ink = ((G < 150) & (S < 0.35)) | ((S >= 0.35) & (V < 0.6)) | (S >= 0.4)
    c = min(k['nhan'], key=lambda d: math.dist((d['x'], d['y']), xy), default=None)
    if c is None or math.dist((c['x'], c['y']), xy) > 1.5 * max(c['h'], 8):
        # chữ gốc không tách được riêng: thường vì DÍNH vào nét -> xét thẳng vùng quanh tâm nhãn
        hs = [d['h'] for d in k['nhan'] if d['chac']]; h = float(np.median(hs)) if hs else 12.0
        b = [int(xy[0] - 0.5 * h), int(xy[1] - 0.5 * h), int(xy[0] + 0.5 * h), int(xy[1] + 0.5 * h)]
        mau = (S >= 0.2) & (V > 0.35)                                        # chữ màu nhạt (xanh, đỏ…) mà khung không tách được (ảnh mờ)
        r = int(round(0.8 * h)); y0_, x0_ = max(0, int(xy[1]) - r), max(0, int(xy[0]) - r)
        nm, lm, sm, _ = cv2.connectedComponentsWithStats(cv2.dilate(mau[y0_:int(xy[1]) + r, x0_:int(xy[0]) + r].astype(np.uint8), np.ones((3, 3), np.uint8)), connectivity=8)
        ok = [i for i in range(1, nm) if sm[i, 4] >= 12]
        if ok:
            xs = [sm[i, 0] for i in ok]; ys = [sm[i, 1] for i in ok]; xe = [sm[i, 0] + sm[i, 2] for i in ok]; ye = [sm[i, 1] + sm[i, 3] for i in ok]
            b = [x0_ + min(xs), y0_ + min(ys), x0_ + max(xe) - 1, y0_ + max(ye) - 1]; h = b[3] - b[1] + 1
            ink = ink & ~mau                                                 # chữ màu không tính là nét
        elif not ink[max(0, b[1]):b[3], max(0, b[0]):b[2]].any(): return '?', 'gốc không có chữ ở chỗ này'
    else: b = c['bbox']; h = c['h']
    e = max(2, int(round(0.3 * h)))
    x0, y0, x1, y1 = max(0, b[0] - e), max(0, b[1] - e), min(k['W'], b[2] + e + 1), min(k['H'], b[3] + e + 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
    ids = set(np.unique(lab[y0:y1, x0:x1])) - {0}
    def _la_net(i):   # nét = mảng lớn hơn hẳn khối chữ, HOẶC mảng mực đen (gạch của nét đứt) nằm phần lớn ngoài khung chữ
        if st[i, 2] > 1.6 * (b[2] - b[0] + 2) or st[i, 3] > 1.6 * (h + 2): return True
        mm = lab == i; ngoai = mm.sum() - mm[b[1]:b[3] + 1, b[0]:b[2] + 1].sum()
        return mm.sum() >= min(6, max(2, round(0.25 * h))) and ngoai > 0.5 * mm.sum() and float(S[mm].mean()) < 0.35   # [12i] ảnh nhỏ: gạch nét đứt chỉ 2–3 px
    net = [i for i in ids if _la_net(i)]
    return ('de', f'gốc: nét chạm vùng chữ ({len(net)} nét)') if net else ('sach', 'gốc: quanh chữ không có nét')


# ---------------------------------------------------------------------------------------- so bản vẽ với khung (g0check gọi)
def _lab(h):
    import cv2
    h = h.lstrip('#'); c = np.array([[[int(h[i:i + 2], 16) for i in (0, 2, 4)]]], np.uint8)
    return cv2.cvtColor(c, cv2.COLOR_RGB2LAB)[0, 0].astype(float) * [100 / 255, 1, 1] - [0, 128, 128]


def _opt(tex, i):
    """tex[i] == '[' -> (nội dung tùy chọn, chỉ số sau ']'), đếm ngoặc lồng [] {}"""
    d = 0
    for j in range(i, len(tex)):
        c = tex[j]
        if c in '[{': d += 1
        elif c in ']}':
            d -= 1
            if d == 0: return tex[i + 1:j], j + 1
    return '', len(tex)


def _fills(tex, mp):
    Ox, Oy, ux, uy = mp; num = r'(-?[\d.]+),(-?[\d.]+)'; out = []
    for m0 in re.finditer(r'\\fill\[', tex):
        st, j = _opt(tex, m0.end() - 1); e = tex.find(';', j)
        body = tex[j:e]
        if '-- cycle' not in body: continue
        pts = [(Ox + float(a) * ux, Oy - float(b) * uy) for a, b in re.findall(r'\(' + num + r'\)', body)]
        c = re.search(r'rgb,255:red,(\d+);green,(\d+);blue,(\d+)', st)
        col = '#%02X%02X%02X' % tuple(int(x) for x in c.groups()) if c else {'mdb xam': '#DBDBDB', 'mdb xam2': '#B8B8B8'}.get(st.strip())
        out.append({'pts': pts, 'mau': col, 'gach': 'pattern' in st or st.strip() == 'mdb soc', 'kieu': st})
    return out


def _duong(tex, mp):
    Ox, Oy, ux, uy = mp; num = r'(-?[\d.]+),(-?[\d.]+)'
    for m in re.finditer(r'\\draw\[((?:[^\[\]]|\[[^\]]*\])*)\] ((?:\(' + num + r'\)(?: -- )?)+);', tex):
        yield m.group(1), [(Ox + float(a) * ux, Oy - float(b) * uy) for a, b in re.findall(r'\(' + num + r'\)', m.group(2))]


def _cat_hop(pts, b):
    """đường gấp khúc có đi qua hộp b (x0, y0, x1, y1) không (lấy mẫu dày)"""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.dist((x0, y0), (x1, y1)) / 2))
        for k in range(n + 1):
            x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            if b[0] <= x <= b[2] and b[1] <= y <= b[3]: return True
    return False


def _trong(p, poly):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c


def render_ban_ve(pkg, f, mp, W, H, td, k=1):
    """[06q] bản vẽ đầy đủ đúng khung ảnh gốc (RGB, cùng hệ px) — để đặt cạnh gốc khi soi chỗ chạm/hở"""
    tex = (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8'); Ox, Oy, ux, uy = mp
    X0, X1, Y0, Y1 = (0 - Ox) / ux, (W - Ox) / ux, (Oy - H) / uy, Oy / uy
    tex = re.sub(r'(\\begin\{tikzpicture\}\[[^\n]*\]\n)', lambda m: m.group(1) + f'\\useasboundingbox ({X0:.4f},{Y0:.4f}) rectangle ({X1:.4f},{Y1:.4f});\n', tex, 1)
    import nhancheck
    (td / 'fig').mkdir(parents=True, exist_ok=True); (td / 'fig' / f'{f}.tex').write_text(tex, encoding='utf-8')
    shutil.copy(pathlib.Path(__file__).with_name('mathdb.sty'), td)
    (td / 'v.tex').write_text('\\documentclass[border=0pt]{standalone}\n' + nhancheck.preamble(pkg) + '\n\\begin{document}\\input{fig/%s}\\end{document}\n' % f, encoding='utf-8')
    subprocess.run(['xelatex', '-interaction=nonstopmode', 'v.tex'], cwd=td, capture_output=True, timeout=180)
    subprocess.run(['pdftoppm', '-r', '600', '-scale-to-x', str(W * k), '-scale-to-y', str(H * k), '-png', '-singlefile', 'v.pdf', 'v'], cwd=td, capture_output=True)
    from PIL import Image
    return Image.open(td / 'v.png').convert('RGB').resize((W * k, H * k))


def _render_chu(pkg, f, mp, W, H, td):
    """chữ của bản vẽ, khung = đúng khung ảnh gốc (useasboundingbox) -> mặt nạ chữ cùng hệ px với gốc"""
    tex = (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8'); Ox, Oy, ux, uy = mp
    X0, X1, Y0, Y1 = (0 - Ox) / ux, (W - Ox) / ux, (Oy - H) / uy, Oy / uy
    tex = re.sub(r'(\\begin\{tikzpicture\}\[[^\n]*\]\n)', lambda m: m.group(1) + f'\\useasboundingbox ({X0:.4f},{Y0:.4f}) rectangle ({X1:.4f},{Y1:.4f});\n', tex, 1)
    import nhancheck
    (td / 'fig').mkdir(parents=True, exist_ok=True); (td / 'fig' / f'{f}.tex').write_text(tex, encoding='utf-8')
    if (pkg / 'mathdb.sty').exists(): shutil.copy(pkg / 'mathdb.sty', td)
    else: shutil.copy(pathlib.Path(__file__).with_name('mathdb.sty'), td)
    (td / 'c.tex').write_text('\\documentclass[border=0pt]{standalone}\n' + nhancheck.preamble(pkg) +
                              '\n\\begin{document}\\tikzset{every path/.append style={draw opacity=0,fill opacity=0},every node/.append style={text opacity=1}}\\input{fig/%s}\\end{document}\n' % f, encoding='utf-8')
    subprocess.run(['xelatex', '-interaction=nonstopmode', 'c.tex'], cwd=td, capture_output=True, timeout=180)
    if not (td / 'c.pdf').exists(): return None
    subprocess.run(['pdftoppm', '-r', '600', '-scale-to-x', str(W), '-scale-to-y', str(H), '-png', '-singlefile', 'c.pdf', 'c'], cwd=td, capture_output=True)
    from PIL import Image
    return np.array(Image.open(td / 'c.png').convert('L').resize((W, H))) < 170


def loi_has(loi, bb): return any(str(tuple(bb)) in l and ('GẠCH' in l) for l in loi)


def so_sanh(pkg, f, wd, v, mp):
    pkg, wd = pathlib.Path(pkg), pathlib.Path(wd); loi, qa = [], []
    png = pkg / 'media' / 'fig' / f'{f}.png'; tp = pkg / 'fig' / f'{f}.tex'
    if not (png.exists() and tp.exists() and mp): return {'loi': loi, 'qa': qa}
    k = tach(png, v.get('wpt') or _wpt(pkg, f, mp), bool(v.get('nen_xam')))
    import yaml
    (wd / f'{f}_khung.yaml').write_text(yaml.safe_dump({a: b for a, b in k.items() if not a.startswith('_')}, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
    try: ve(png, k, wd / f'{f}_khung.png')
    except Exception as e: qa.append(f'{f} QA khung: không vẽ được ảnh soát {f}_khung.png ({type(e).__name__}: {e})')   # [12g]
    tex = tp.read_text(encoding='utf-8')
    # [06q] chạm / hở như mắt người (G0.11)
    wpt = v.get('wpt') or _wpt(pkg, f, mp)
    if wpt and k.get('noi') and str(v.get('g0')) == 'luoi' and k.get('gach'):      # [07k] hình lưới: chạm/hở bên trong vùng lưới dày không đo được từng nét — kiểu + mật độ lưới kiểm riêng (dưới)
        trg = lambda n: any(g['bbox'][0] <= n['x'] <= g['bbox'][2] and g['bbox'][1] <= n['y'] <= g['bbox'][3] for g in k['gach'])
        bo_n = [n for n in k['noi'] if trg(n)]; k['noi'] = [n for n in k['noi'] if not trg(n)]
        if bo_n: qa.append(f'{len(bo_n)} chỗ chạm/hở nằm trong vùng lưới dày không so từng chỗ (g0: luoi) — kiểu + mật độ lưới so ở dòng gạch/lưới')
    if wpt and k.get('noi'):
        import cham
        l_, q_ = cham.kiem(k['noi'], tex, mp, wpt / k['W'], k.get('_net')); loi += l_; qa += q_
    vb, ly_b = bo_chu(v, k['W'], k['H'])                      # [12i] vùng CHÚ THÍCH "Hình …" của gốc (quy tắc: bỏ chú thích) — figplan `bo_chu`
    if isinstance(vb, str): loi.append(vb); vb = []
    if vb: qa.append(f'bỏ so vùng chú thích {vb} ({ly_b})')
    inbo = lambda p: any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for x0, y0, x1, y1 in vb)   # nền xám trang trí -> `nen_xam`
    # màu tô — [23b, người dùng chốt 2026-11-23] MỌI hình vẽ lại giữ MÀU GỐC (ΔE ≤ 20); `mau: toan` còn dùng được nhưng KHÔNG ép xám nữa (thay G0.2 06q)
    fl = _fills(tex, mp); loai = v.get('mau')
    if loai not in ('toan', 'minh_hoa'): loi.append('figplan thiếu `mau: toan | minh_hoa` (23b: cả hai đều giữ màu gốc)')
    cap = []
    for m in k['mau']:
        p = tuple(m['trong'])
        if inbo(p): continue
        hit = [x for x in fl if _trong(p, x['pts'])]
        if not hit: loi.append(f"THIẾU MIỀN TÔ (gốc {m['hex']}) tại {p} (gốc tô {m['dien_tich'] * 100:.1f}% ảnh)"); continue
        top = hit[-1]
        if top['gach']: continue
        if not top['mau']: qa.append(f"miền tô tại {p}: kiểu [{top['kieu']}] máy không đọc được màu"); continue
        Lg, Ln = _lab(m['hex']), _lab(top['mau'])
        if False:   # [23b] bỏ ép xám cho hình toán
            sat = float(np.hypot(Ln[1], Ln[2]))
            if sat > 6: loi.append(f"MÀU TÔ tại {p}: hình toán phải tô XÁM (G0.2), bản vẽ {top['mau']} — to_poly(..., xam_cua='{m['hex']}')")
            cap.append((p, m['hex'], Lg, Ln))
        else:
            dE = float(np.linalg.norm(Lg - Ln))
            if dE > 20: loi.append(f"MÀU TÔ tại {p}: hình minh họa giữ màu gốc đơn giản hóa (ΔE ≤ 20), gốc {m['hex']}, bản vẽ {top['mau']} (ΔE {dE:.0f})")
    # [07a] THỪA MIỀN TÔ: bản vẽ tô chỗ gốc là nền trắng (đa giác tô đi sai cung, sai thứ tự đỉnh) — máy so diện tích
    import cv2
    a0 = _img(png); g0_ = a0.mean(2); trang = (g0_ >= 242) & ((a0.max(2) - a0.min(2)) < 18)
    for x in fl:
        if x['gach'] or len(x['pts']) < 3: continue
        mk = np.zeros(trang.shape, np.uint8); cv2.fillPoly(mk, [np.round(np.array(x['pts'])).astype(np.int32)], 1)
        mk = cv2.erode(mk, np.ones((7, 7), np.uint8)).astype(bool); n_ = int(mk.sum())
        if n_ < 0.002 * mk.size: continue
        th = float((mk & trang).sum()) / n_
        if th > 0.08:
            ys, xs = np.nonzero(mk & trang)
            loi.append(f"THỪA MIỀN TÔ: {th:.0%} miền tô bản vẽ (quanh ({xs.mean():.0f}, {ys.mean():.0f})) là nền trắng trên gốc — kiểm thứ tự đỉnh/cung của đa giác tô")
    for i in range(len(cap)):                     # thứ tự đậm nhạt + hai màu khác nhau không thành cùng mức xám
        for j in range(i + 1, len(cap)):
            (p1, h1, g1, n1), (p2, h2, g2, n2) = cap[i], cap[j]
            dLg, dLn, dEg = g1[0] - g2[0], n1[0] - n2[0], float(np.linalg.norm(g1 - g2))
            if abs(dLg) >= 8 and (dLg * dLn <= 0 or abs(dLn) < 3):
                loi.append(f"ĐẬM NHẠT ngược/mất: {p1} ({h1}) và {p2} ({h2}) — gốc chênh sáng {dLg:+.0f}, bản vẽ {dLn:+.0f} (dùng xam_cua=mã gốc)")
            elif abs(dLg) < 8 and dEg >= 15 and abs(dLn) < 5:
                loi.append(f"HAI MÀU KHÁC thành cùng mức xám: {p1} ({h1}) và {p2} ({h2}) — tách ≥ 5 mức sáng (xam(…, lech=±k)) hoặc gạch một miền")
    if False:   # [23b] hình toán không còn bị chặn nét/chữ có màu
        cm = sorted(set(re.findall(r'(?:draw|text|color)=\{rgb,255:red,(\d+);green,(\d+);blue,(\d+)\}', tex)))
        mau_net = ['#%02X%02X%02X' % tuple(int(c) for c in x) for x in cm if max(map(int, x)) - min(map(int, x)) > 12]
        if mau_net: loi.append(f"hình toán: nét/chữ phải đen–xám (G0.2), bản vẽ còn màu {', '.join(mau_net)}")
    chua = {}                # [07k] vùng gạch chưa có miền tô gạch: lưới VẼ BẰNG NÉT (mắt cáo) vẫn đạt nếu phổ nét khớp gốc
    for g in k['gach']:
        c = ((g['bbox'][0] + g['bbox'][2]) / 2, (g['bbox'][1] + g['bbox'][3]) / 2)
        if inbo(c): continue
        if not any(x['gach'] or x['mau'] for x in fl if _trong(c, x['pts'])): chua[tuple(g['bbox'])] = f"THIẾU VÙNG GẠCH/LƯỚI quanh {tuple(int(x) for x in c)}"
        else: qa.append(f"vùng gạch {tuple(g['bbox'])}: gốc {g.get('ly_do', '')}")
    # [07k] so KIỂU + MẬT ĐỘ gạch/lưới gốc với bản vẽ (cùng phép đo phổ Fourier trên cùng vùng) — G0.2: không đổi kiểu gạch (một chiều/chéo/mắt cáo), mật độ
    if k['gach'] and not inbo((0, 0)):
        try:
            td_ = pathlib.Path(tempfile.mkdtemp(prefix='gk_'))
            try: im_ = render_ban_ve(pkg, f, mp, k['W'], k['H'], td_, 1)
            finally: shutil.rmtree(td_, ignore_errors=True)
            d_ = np.asarray(im_); Sd, Vd, Gd = _hsv(d_); ink_d = ((Gd < 150) & (Sd < 0.35)) | ((Sd >= 0.35) & (Vd < 0.6))
            done = set()
            for g in k['gach']:
                bb = tuple(g['bbox'])
                if bb in done or 'kieu' not in g or inbo(((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)): continue   # [12i] vùng gạch nằm trong vùng bỏ (tranh trang trí)
                done.add(bb); kg, kd = g['kieu'], kieu_gach(ink_d, g['bbox'], k.get('nua_net', 1.0))
                if kg['kieu'] == 'khong_ro': continue
                mo = f"gốc {kg['kieu']} ({len(kg['ho'])} họ, chu kỳ {', '.join(str(z['chu_ky']) for z in kg['ho'])} px) · bản vẽ {kd['kieu']} ({len(kd['ho'])} họ, chu kỳ {', '.join(str(z['chu_ky']) for z in kd['ho']) or '—'} px)"
                lech_k = kg['kieu'] != kd['kieu']
                # họ mạnh nhất của gốc phải có họ cùng hướng (±10°) và cùng chu kỳ (±25%) trên bản vẽ
                h0 = kg['ho'][0]
                kh = [z for z in kd['ho'] if min(abs(z['goc'] - h0['goc']), 180 - abs(z['goc'] - h0['goc'])) <= 10 and abs(z['chu_ky'] / h0['chu_ky'] - 1) <= 0.25]
                ratio = kd['mat_do'] / max(1e-6, kg['mat_do'])
                if not kh:      # phổ gốc SẠCH (1–2 họ) -> chặn; gốc ≥ 3 họ (scan lưới nhòe/moiré, cạnh vùng lẫn vào phổ) -> chỉ QA: máy không tin chu kỳ (FIG003: gốc moiré ~2–3 px)
                    (qa if kg['kieu'] == 'luoi' else loi).append(f"KIỂU GẠCH/LƯỚI vùng {bb}: họ nét chính của gốc (∠{h0['goc']:.0f}°, cách {h0['chu_ky']} px) không có trên bản vẽ — {mo}"
                                                                 + (' [gốc ≥ 3 họ: phổ không sạch (moiré/nhòe), so bằng mắt]' if kg['kieu'] == 'luoi' else ''))
                elif lech_k and not (kg['kieu'] == 'luoi'): qa.append(f"KIỂU GẠCH/LƯỚI vùng {bb}: số họ nét khác — {mo}")
                if ratio < 0.5 or ratio > 2.0: loi.append(f"MẬT ĐỘ GẠCH/LƯỚI vùng {bb}: mực bản vẽ/gốc = {ratio:.2f} (gốc {kg['mat_do']}, bản vẽ {kd['mat_do']}) — giữ mật độ gốc (G0.2)")
                elif kh and not loi_has(loi, bb): qa.append(f"gạch/lưới {bb}: {mo}; mật độ mực bản vẽ/gốc {ratio:.2f} — khớp")
                else: qa.append(f"gạch/lưới {bb}: mật độ mực bản vẽ/gốc {ratio:.2f} (họ nét chính không xác nhận được — xem dòng trên)")
        except Exception as e_: qa.append(f'so kiểu gạch bị bỏ qua ({type(e_).__name__}: {e_})')
    for bb, ms in chua.items():
        if not any(f'gạch/lưới {bb}' in q and 'khớp' in q for q in qa): loi.append(ms)
    # chấm
    Ox, Oy, ux, uy = mp; num = r'(-?[\d.]+),(-?[\d.]+)'
    dots = [(Ox + float(a) * ux, Oy - float(b) * uy) for a, b in re.findall(r'\\fill\[mdb diem\] \(' + num + r'\) circle', tex)]
    cn = []
    for d in k['cham']:
        if inbo((d['x'], d['y'])): continue
        e = min((math.dist((d['x'], d['y']), q) for q in dots), default=1e9)
        if 3 < e <= 8: loi.append(f"CHẤM LỆCH: chấm gốc ({d['x']:.0f}, {d['y']:.0f}), chấm bản vẽ cách {e:.1f} px — đặt đúng tâm chấm gốc / dựng từ quan hệ")
        elif e > 8: cn.append(f"({d['x']:.0f}, {d['y']:.0f})")
    if cn: qa.append(f'{len(cn)} khối đặc trên gốc bản vẽ không có chấm (chấm thật hay đầu mũi tên/chỗ giao nét — phóng xem; giai đoạn 2 máy tự phân biệt): ' + ', '.join(cn))
    for q in dots:
        if min((math.dist((d['x'], d['y']), q) for d in k['cham']), default=1e9) > 3: qa.append(f'chấm ({q[0]:.0f}, {q[1]:.0f}) không thấy trên khung gốc (máy có thể sót: chấm dính chữ/nét đậm)')
    # nhãn: render chữ bản vẽ đúng khung gốc
    if k['nhan']:
        import cv2
        td = pathlib.Path(tempfile.mkdtemp(prefix='khung_'))
        try: ch = _render_chu(pkg, f, mp, k['W'], k['H'], td)
        finally: pass
        if ch is None: qa.append('không dựng được ảnh chữ của bản vẽ để so nhãn')
        else:
            n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(ch.astype(np.uint8), np.ones((3, 3), np.uint8)))
            boxes = [[int(st[i, 0]), int(st[i, 1]), int(st[i, 0] + st[i, 2]), int(st[i, 1] + st[i, 3])] for i in range(1, n) if st[i, 4] >= 4]
            nghi = []
            _mui = [pts[-1] for st_, pts in _duong(tex, mp) if 'Stealth' in st_ and 'mdb truc' not in st_]   # [12i] đầu mũi tên bản vẽ: khối đặc nhỏ ở đó trên gốc là ĐẦU MŨI, không phải chữ
            for d in k['nhan']:
                if inbo((d['x'], d['y'])): continue
                b0 = d['bbox']; pad = max(3, 0.6 * d['h'])
                hit = [b for b in boxes if b[0] < b0[2] + pad and b[2] > b0[0] - pad and b[1] < b0[3] + pad and b[3] > b0[1] - pad]
                net_qua = any(_cat_hop(pts, b0) for _, pts in _duong(tex, mp))
                if not hit:
                    b0_ = d['bbox']; pad_ = max(2, 0.3 * d['h'])
                    if (b0_[2] - b0_[0]) <= 2.2 * max(d['h'], 1) and any(b0_[0] - pad_ <= q[0] <= b0_[2] + pad_ and b0_[1] - pad_ <= q[1] <= b0_[3] + pad_ for q in _mui):
                        qa.append(f"khối gốc tại ({d['x']:.0f}, {d['y']:.0f}) chứa đầu mũi tên bản vẽ, quanh đó bản vẽ không có chữ — coi là ĐẦU MŨI, không phải nhãn (xem ảnh nếu nghi)"); continue
                    near = min((math.dist((d['x'], d['y']), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)) for b in boxes), default=1e9)
                    if d['chac'] and not net_qua:
                        b_ = d['bbox']; cap_ = (b_[2] - b_[0]) >= 2.5 * max(1, b_[3] - b_[1]) and d['y'] >= 0.75 * k['H']
                        loi.append(f"THIẾU/LỆCH NHÃN gốc tại ({d['x']:.0f}, {d['y']:.0f}) cao {d['h']} px" +
                                   (f' — chữ bản vẽ gần nhất cách {near:.0f} px' if near < 1e8 else '') + ' (G0.6: nhãn đúng vị trí gốc)' +
                                   (f" — [12i] dòng chữ dài ở đáy ảnh: nếu là chú thích \"Hình …\" (quy tắc: bỏ) -> figplan `bo_chu: {{vung: [[{b_[0] - 2}, {b_[1] - 2}, {b_[2] + 2}, {b_[3] + 2}]], ly_do: \"chú thích Hình …\"}}`" if cap_ else ''))
                    else: nghi.append(f"({d['x']:.0f}, {d['y']:.0f})")
                    continue
                hh = max(b[3] for b in hit) - min(b[1] for b in hit) - 2
                if d['chac'] and not 0.8 <= hh / d['h'] <= 1.25:
                    qa.append(f"cỡ chữ nhãn tại ({d['x']:.0f}, {d['y']:.0f}): gốc cao {d['h']} px, bản vẽ {hh} px" + (f" -> co={d['pt']}" if 'pt' in d else ''))
            if nghi: qa.append(f'{len(nghi)} mảnh nghi là chữ trên gốc không có chữ bản vẽ (máy chưa chắc — phóng xem): ' + ', '.join(nghi))
        shutil.rmtree(td, ignore_errors=True)
    return {'loi': loi, 'qa': qa}



def bo_chu(v, W, H):
    """[12i] figplan `bo_chu: {vung: [[x0,y0,x1,y1],…], ly_do: "chú thích Hình …"}` -> (list hộp, lý do) | (chuỗi LỖI, '').
    Chỉ cho CHÚ THÍCH chữ của gốc (quy tắc: bỏ "Hình …"): bắt buộc ly_do; mỗi hộp ≤ 15% diện tích ảnh."""
    out_m, ly_m = [], ''
    import os as _os
    if v.get('spec') and _os.environ.get('MATHDB_CFG') and (pathlib.Path(_os.environ['MATHDB_CFG']) / v['spec']).exists():   # [12i] vùng ảnh ghép `anh` của file khai: ảnh gốc giữ nguyên -> không so
        try:
            import yaml as _y
            for d_ in (_y.safe_load((pathlib.Path(_os.environ['MATHDB_CFG']) / v['spec']).read_text(encoding='utf-8')) or {}).get('ve') or []:
                if isinstance(d_, dict) and 'anh' in d_: out_m.append(tuple(float(t) for t in d_['anh'])); ly_m = 'vùng ảnh chụp giữ (ảnh ghép, QUY_TAC 4.8)'
        except Exception: pass
    bm = v.get('bo_minh_hoa')                                   # [12i] tranh trang trí (robot, nhân vật) trong ảnh hình toán: G2 bỏ; ≤ 60% ảnh, bắt buộc ly_do (QA -> REVIEW)
    if bm:
        if not isinstance(bm, dict) or not bm.get('vung') or not str(bm.get('ly_do') or '').strip():
            return 'figplan `bo_minh_hoa` phải là {vung: [[x0,y0,x1,y1]], ly_do: "tranh trang trí …; chữ trong tranh đã chép thành LaTeX / chờ duyệt"}', ''
        for h in bm['vung']:
            x0, y0, x1, y1 = (float(t) for t in h)
            if (x1 - x0) * (y1 - y0) > 0.60 * W * H: return f'`bo_minh_hoa` hộp {h} lớn hơn 60% ảnh', ''
            out_m.append((x0, y0, x1, y1))
        ly_m = (ly_m + '; ' if ly_m else '') + 'tranh trang trí bỏ: ' + str(bm['ly_do'])
    b = v.get('bo_chu')
    if not b: return out_m, ly_m
    if not isinstance(b, dict) or not b.get('vung') or not str(b.get('ly_do') or '').strip():
        return 'figplan `bo_chu` phải là {vung: [[x0,y0,x1,y1]], ly_do: "chú thích Hình …"} (bắt buộc ly_do)', ''
    out = []
    for h in b['vung']:
        x0, y0, x1, y1 = (float(t) for t in h)
        if (x1 - x0) * (y1 - y0) > 0.15 * W * H: return f'`bo_chu` hộp {h} = {(x1 - x0) * (y1 - y0) / (W * H):.0%} ảnh > 15% ({0.15 * W * H:.0f} px²) — chỉ khoanh dòng chú thích, không che hình', ''
        out.append((x0, y0, x1, y1))
    return out + out_m, str(b['ly_do']) + (('; ' + ly_m) if ly_m else '')


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    import argparse, yaml
    ap = argparse.ArgumentParser(); ap.add_argument('pkg'); ap.add_argument('fig'); ap.add_argument('--wpt', type=float); ap.add_argument('--nen-xam', action='store_true')
    a = ap.parse_args(); pkg = pathlib.Path(a.pkg)
    for f in a.fig.split(','):
        wd = pkg / 'QA' / 'figflow' / 'work' / f; wd.mkdir(parents=True, exist_ok=True)
        k = tach(pkg / 'media' / 'fig' / f'{f}.png', a.wpt or _wpt(pkg, f), a.nen_xam)
        (wd / f'{f}_khung.yaml').write_text(yaml.safe_dump({a: b for a, b in k.items() if not a.startswith('_')}, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
        ve(pkg / 'media' / 'fig' / f'{f}.png', k, wd / f'{f}_khung.png')
        print(f'{f}: ' + tom_tat(k) + f'\n  -> {wd / (f + "_khung.yaml")}, {f}_khung.png')
