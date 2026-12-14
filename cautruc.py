#!/usr/bin/env python3
r"""cautruc.py — [06l] so CẤU TRÚC hình vẽ lại kiểu SGK (sgk_tikz) với ảnh gốc: từng nét đi đúng đường, đủ nét, đủ vạch chia,
nét liền/đứt như gốc, miền tô đúng chỗ. KHÔNG so độ dày, màu, mũi tên, kiểu gạch (đó là kiểu chung — QUY_TAC G19).

  python3 cautruc.py GOI FIG003[,FIG..] [--cfg CFG] [--out THU_MUC]      (cần GOI/QA/figflow/work/FIG/FIG_cautruc.json do sgk_tikz.Hinh.ghi viết)

Cách so (QUY_TAC G19, 7 điểm):
 1. mực gốc = xám đậm HOẶC màu (cyan/hồng nhạt vẫn thấy); CHỮ của gốc tách tự động (mảnh mực nhỏ, gọn, không nằm trên
    nét của bản mới) + `chu_vung` khai thêm trong figplan;
 2. lòng MIỀN tô không so từng nét gạch: so riêng miền (mật độ mực trong miền ≥ 2 lần ngoài miền);
 3. nét gốc không có ở bản mới: ở ĐẦU một nét (cùng phương) -> chỉ báo; vạch chia thiếu/thừa, nét thiếu hẳn -> LỖI;
 4. từng nét bản mới đi trong hành lang nét gốc: ≤ ngưỡng chặt -> khớp; ≤ 2% đường chéo -> khớp + QA "lệch nhỏ, vẽ theo toán";
    hơn -> LỖI;
 5. phép đổi tọa độ toán -> px gốc: co giãn riêng từng trục + tịnh tiến (không xoay), máy tự khớp lại O/đơn vị; lệch > 3% -> QA;
 6. nét LIỀN/ĐỨT của bản mới phải như gốc (đường gióng, nét khuất là nội dung);
 7. ngưỡng theo cỡ hình: chặt = max(2,5 px; 0,8% đường chéo), lỏng = max(4 px; 2% đường chéo).
Ra: THU_MUC/FIG_cautruc.png (xám = mực gốc, xanh = bản mới, đỏ = thiếu, cam = lệch, tím = chữ đã tách). Mã thoát 0.
"""
import sys, json, math, pathlib, argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, binary_erosion, binary_dilation, label, find_objects
from scipy.optimize import minimize
from skimage.morphology import skeletonize


def _ink(rgb):
    mx, mn = rgb.max(2), rgb.min(2); sat = (mx - mn) / np.maximum(mx, 1)
    bg = float(np.percentile(mn, 80))                     # nền (trắng, hoặc xám nhạt của ảnh quét)
    return (mn < min(190, bg - 50)) | ((sat > 0.22) & (mx < bg - 8)), mn < bg - 14


def _samples(pts, step=2.0):
    out = []
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); n = max(1, int(L / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    if pts: out.append(tuple(pts[-1]))
    return out


def _doan(s):
    """[06q] chỉ đúng ĐOẠN nét: đầu – giữa – cuối (px gốc), không chỉ điểm đầu"""
    a, m, b = s[0], s[len(s) // 2], s[-1]
    return f'đoạn ({a[0]:.0f}, {a[1]:.0f}) → ({b[0]:.0f}, {b[1]:.0f}), giữa ({m[0]:.0f}, {m[1]:.0f})'


def check(pkg, f, out=None, chu_vung=(), nen_xam=False, luoi=(), bo_vung=()):
    pkg = pathlib.Path(pkg)
    wd = pathlib.Path(out or pkg / 'QA' / 'figflow' / 'work' / f); wd.mkdir(parents=True, exist_ok=True)
    D = json.loads((wd / f'{f}_cautruc.json').read_text(encoding='utf-8'))
    rgb = np.array(Image.open(pkg / 'media' / 'fig' / f'{f}.png').convert('RGB')).astype(float)
    Hh, Ww = rgb.shape[:2]; diag = math.hypot(Ww, Hh)
    T1, T2 = max(2.5, 0.008 * diag), max(4.0, 0.02 * diag)
    if nen_xam:   # [06n] figplan `nen_xam: "lý do"`: nền trang trí xám nhạt KHÔNG MÀU (vòng cung, bóng nền, G2) -> coi là nền trắng
        mx_, mn_ = rgb.max(2), rgb.min(2); bo = (mn_ > 175) & ((mx_ - mn_) < 12); rgb = rgb.copy(); rgb[bo] = 255
    ink, fillish = _ink(rgb)
    # [11d] LƯỚI NỀN (H.luoi): mực NHẠT hơn nét trên các đường lưới chính -> nền; khai lưới mà gốc không có lưới -> LỖI
    _gl = [ps for k, ps in D['V'] if k == 'luoi']; _loi_luoi = None
    if _gl:
        ox_, oy_, ux_, uy_ = D['map']; gm = Image.new('L', (Ww, Hh), 0); dg = ImageDraw.Draw(gm)
        for ps in _gl: dg.line([(ox_ + ux_ * p[0], oy_ - uy_ * p[1]) for p in ps], fill=1, width=5)
        gm = np.array(gm) > 0; lum = rgb @ np.array([0.299, 0.587, 0.114])
        nen_ = np.percentile(lum, 80) - 6; tr_ = []                          # [12i] đo DỌC đường lưới (mỗi 1 px, lấy điểm tối nhất ±1 px): dải 5 px cố định làm lưới mảnh ảnh nhỏ chỉ đạt ~20%
        for ps in _gl:
            for (x0_, y0_), (x1_, y1_) in zip(ps, ps[1:]):
                a_ = np.array([ox_ + ux_ * x0_, oy_ - uy_ * y0_]); b_ = np.array([ox_ + ux_ * x1_, oy_ - uy_ * y1_])
                for t_ in np.linspace(0.03, 0.97, max(4, int(np.linalg.norm(b_ - a_)))):
                    xi_, yi_ = int(round(a_[0] + t_ * (b_[0] - a_[0]))), int(round(a_[1] + t_ * (b_[1] - a_[1])))
                    if 1 <= xi_ < Ww - 1 and 1 <= yi_ < Hh - 1: tr_.append(lum[yi_ - 1:yi_ + 2, xi_ - 1:xi_ + 2].min() < nen_)
        co = float(np.mean(tr_)) if tr_ else 0.0
        if co < 0.35: _loi_luoi = f'LƯỚI: script khai lưới nền (H.luoi) nhưng gốc chỉ có mực trên {co:.0%} đường lưới — đo lại bước lưới/O hoặc bỏ H.luoi'
        dam = float(np.percentile(lum[ink], 25)) if ink.any() else 0.0          # độ đậm của nét thật
        nhat = gm & (lum > dam + 0.35 * (255 - dam))
        rgb = rgb.copy(); rgb[nhat] = 255; ink, fillish = _ink(rgb)
    if bo_vung:                                                   # [12i] vùng BỎ (ảnh chụp ghép `anh`, `bo_minh_hoa`, `bo_chu`): không là nét, không là miền tô
        rgb = rgb.copy()
        for x0, y0, x1, y1 in bo_vung: rgb[max(0, int(y0)):int(y1) + 1, max(0, int(x0)):int(x1) + 1] = 255
        ink, fillish = _ink(rgb)
    gry = rgb @ np.array([0.299, 0.587, 0.114])   # [06q] độ sáng (luma): khe nét đứt trên nền màu ĐẬM (xanh, hồng) vẫn sáng hơn nét đen
    d_ink = distance_transform_edt(~ink)
    V = [(k, [tuple(p) for p in pts]) for k, pts in D['V'] if k != 'luoi']
    loi, qa = [], []
    if _gl and _loi_luoi: loi.append(_loi_luoi)
    # 5. khớp lại phép đổi (co giãn từng trục + tịnh tiến) trên mọi nét kể cả trục; bỏ mực trong lòng miền tô (gạch sọc kéo lệch)
    ox, oy, ux, uy = D['map']; m0 = [ox, oy, ux, uy]
    def M(p, m): return (m[0] + m[2] * p[0], m[1] - m[3] * p[1])
    im0 = Image.new('L', (Ww, Hh), 0); d0 = ImageDraw.Draw(im0)
    for k, ps in V:
        if k == 'mien': d0.polygon([M(p, m0) for p in ps], fill=1)
    in0 = binary_erosion(np.array(im0) > 0, iterations=int(math.ceil(T1)))
    d_fit = distance_transform_edt(~(ink & ~in0))
    pts_fit = [p for k, ps in V if k in ('net', 'phu', 'truc') for p in _samples(ps, 3.0)]
    def cost(m):
        c = []
        for p in pts_fit:
            x, y = M(p, m)
            if 0 <= x < Ww and 0 <= y < Hh: c.append(min(d_fit[int(y), int(x)], 8.0) ** 2)
        return float(np.mean(c)) if c else 64.0
    m = m0
    if pts_fit:
        r = minimize(cost, m0, method='Nelder-Mead', options=dict(xatol=0.05, fatol=1e-3, maxiter=800))
        if r.fun < cost(m0) - 0.05: m = list(r.x)
    dm = max(abs(m[2] / ux - 1), abs(m[3] / uy - 1)); dO = math.hypot(m[0] - ox, m[1] - oy)
    if dm > 0.08 or dO > 2 * T2:
        qa.append(f'khớp lại phép đổi lệch quá xa ({dm:.0%} đơn vị, {dO:.0f} px) — giữ O/đơn vị đã khai (H.khop); nếu báo lỗi nhiều, đo lại'); m = m0
    elif dm > 0.03 or dO > T2: qa.append(f'phép đổi tọa độ khớp lại lệch {dm:.1%} đơn vị, {dO:.1f} px gốc O (O/đơn vị trong H.khop nên đo lại)')
    Mp = lambda p: M(p, m)
    # nét của bản mới trên khung gốc
    can = Image.new('L', (Ww, Hh), 0); dr = ImageDraw.Draw(can)
    mien = Image.new('L', (Ww, Hh), 0); dmn = ImageDraw.Draw(mien)
    strokes, vach = [], []
    for k, ps in V:
        q = [Mp(p) for p in ps]
        if k == 'mien': dmn.polygon(q, fill=1); continue
        if k == 'vach':
            vach.append((ps[0], q[0])); x, y = q[0]
            dr.line([(x, y - 5), (x, y + 5)] if abs(ps[0][1]) < 1e-9 else [(x - 5, y), (x + 5, y)], fill=1, width=1); continue
        strokes.append((k, q)); dr.line(q, fill=1, width=1)
    ours = np.array(can) > 0; mien = np.array(mien) > 0
    can2 = Image.new('L', (Ww, Hh), 0); dr2 = ImageDraw.Draw(can2)
    for k, q in strokes:
        if k != 'truc': dr2.line(q, fill=1, width=1)
    d_khac = distance_transform_edt(~(np.array(can2) > 0))          # khoảng cách tới nét KHÔNG phải trục của bản mới
    d_ours = distance_transform_edt(~ours)
    # 1. chữ của gốc: mảnh mực nhỏ, gọn, không nằm dọc nét bản mới; + vùng khai tay
    lab, n = label(ink, structure=np.ones((3, 3)))
    chu = np.zeros_like(ink); lim = max(26, 0.09 * diag)
    for i, sl in enumerate(find_objects(lab)):
        h_, w_ = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h_ <= lim and w_ <= lim:
            comp = lab[sl] == i + 1
            if np.mean(d_ours[sl][comp] <= T1) < 0.6: chu[sl] |= comp
    for x0, y0, x1, y1 in chu_vung: chu[max(0, y0):y1, max(0, x0):x1] |= ink[max(0, y0):y1, max(0, x0):x1]
    thick = binary_dilation(distance_transform_edt(ink) > 4.5, iterations=6)   # mảng đặc (ô chú thích tô, nền màu): không là nét
    inside = binary_erosion(mien, iterations=int(math.ceil(T2)))
    nen = ink & ~chu & ~inside & ~thick
    sk = skeletonize(nen)
    # 4. từng nét bản mới trong hành lang nét gốc
    lech = np.zeros_like(ink)
    for k, q in strokes:
        if k == 'truc': continue
        s = [p for p in _samples(q) if 0 <= p[0] < Ww and 0 <= p[1] < Hh]
        if len(s) < 4: continue
        d = np.array([d_ink[int(p[1]), int(p[0])] for p in s])
        ok1, ok2 = np.mean(d <= T1), np.mean(d <= T2)
        if ok1 >= 0.9: pass
        elif ok2 >= 0.9: qa.append(f'nét {"đứt" if k == "phu" else "liền"} quanh px ({s[len(s) // 2][0]:.0f}, {s[len(s) // 2][1]:.0f}) lệch nhỏ so với gốc (≤ {T2:.0f} px): vẽ theo toán, gốc vẽ lệch hoặc đo lệch')
        else:
            loi.append(f'NÉT LỆCH: nét {"đứt" if k == "phu" else "liền"} quanh px ({s[len(s) // 2][0]:.0f}, {s[len(s) // 2][1]:.0f}) chỉ {ok2:.0%} điểm nằm trên nét gốc')
            for p in s:
                if d_ink[int(p[1]), int(p[0])] > T2: lech[int(p[1]), int(p[0])] = True
        # 6. liền / đứt: dò mực gốc theo PHÁP TUYẾN tại từng điểm (cách 1 px dọc nét; bù lệch ≤ ngưỡng chặt) — khe dọc nét còn nguyên
        if ok2 >= 0.9 and len(d) >= 12:
            # [06p] ngưỡng mực RIÊNG cho nét này: giữa độ đậm của chính nét và nền hai bên — miền tô nhạt / gạch dưới nét
            # không bị coi là "nét liền" (thay cho bản vá bỏ-xét 06n)
            mins, bgs, pts_ = [], ([], []), []
            for (xa, ya), (xb, yb) in zip(q, q[1:]):
                L = math.hypot(xb - xa, yb - ya)
                if L < 1e-6: continue
                nx, ny = -(yb - ya) / L, (xb - xa) / L
                for i in range(int(L)):
                    x, y = xa + (xb - xa) * i / L, ya + (yb - ya) * i / L
                    if not (0 <= x < Ww and 0 <= y < Hh): continue
                    vals = []
                    for o in np.arange(-T1, T1 + 0.01, 0.5):
                        X, Y = int(round(x + nx * o)), int(round(y + ny * o))
                        vals.append(gry[Y, X] if (0 <= X < Ww and 0 <= Y < Hh and not chu[Y, X]) else 255.0)
                    lb_ = []
                    for j_, o in enumerate((T1 + 3, -T1 - 3)):
                        X, Y = int(round(x + nx * o)), int(round(y + ny * o))
                        if 0 <= X < Ww and 0 <= Y < Hh: bgs[j_].append(gry[Y, X]); lb_.append(gry[Y, X])
                    mins.append(min(vals)); pts_.append(min(lb_) if lb_ else 255.0)
            if mins:
                dk = float(np.percentile(mins, 20))
                bg = min([float(np.median(b_)) for b_ in bgs if b_] or [255.0])   # phía nền ĐẬM hơn (nét nằm trên mép miền tô: khe lộ màu miền)
                thr = (dk + bg) / 2 if bg - dk > 25 else dk + 10
                # [07a] nền đổi dọc nét (nét mảnh xám trên nền trắng, rồi nét xanh đậm trên miền tô): so với NỀN TẠI CHỖ (phía đậm hơn)
                lb_ = np.array(pts_, float)
                pres = np.array([v_ < max(thr, l_ - max(12.0, 0.3 * (l_ - dk))) if l_ - dk > 25 else v_ < thr for v_, l_ in zip(mins, lb_)], bool)
            else: pres = np.array([], bool)
            _m = s[len(s) // 2]
            if len(pres) >= 20 and any(b[0] <= _m[0] <= b[2] and b[1] <= _m[1] <= b[3] for b in luoi): pres = np.array([], bool)     # [07k] nét NẰM TRONG vùng lưới dày (g0: luoi): nét mảnh sát nhau, liền/đứt đo không đáng tin — kiểu lưới so ở khung.so_sanh
            if len(pres) >= 20:
                runs, cur = [], 0
                for v_ in pres:
                    if not v_: cur += 1
                    elif cur: runs.append(cur); cur = 0
                gaps = [r_ for r_ in runs if 1.5 <= r_ <= max(10.0, 0.05 * diag)]
                gfrac = 1 - pres.mean()
                dut_goc = len(gaps) >= 4 and 0.12 < gfrac < 0.7 and len(gaps) >= 0.6 * len(runs)
                if k == 'phu' and len(gaps) < 2 and gfrac < 0.06: loi.append(f'KIỂU NÉT: bản mới nét đứt {_doan(s)} nhưng gốc là nét liền')
                if k == 'net' and dut_goc: loi.append(f'KIỂU NÉT: bản mới nét liền {_doan(s)} nhưng gốc là nét đứt')
    # 3. nét gốc không có ở bản mới
    miss = sk & (d_ours > T2)
    labm, nm = label(miss, structure=np.ones((3, 3)))
    ends = []
    for k, q in strokes:
        if len(q) >= 2:
            for a, b in ((q[0], q[1]), (q[-1], q[-2])): ends.append((a, (a[0] - b[0], a[1] - b[1])))
    thieu_v = np.zeros_like(ink); dau = 0
    for i, sl in enumerate(find_objects(labm)):
        comp = labm[sl] == i + 1; npx = int(comp.sum())
        if npx < max(6, 0.03 * diag): continue
        ys, xs = np.nonzero(comp); xs = xs + sl[1].start; ys = ys + sl[0].start
        if min(xs.min(), ys.min(), Ww - 1 - xs.max(), Hh - 1 - ys.max()) <= 3 and (xs.max() - xs.min() < 3 or ys.max() - ys.min() < 3): continue   # nét bị cắt ở mép ảnh
        c = np.array([xs.mean(), ys.mean()])
        cov = np.cov(np.vstack([xs, ys])) if npx > 2 else np.eye(2)
        w, v = np.linalg.eigh(cov); dirc = v[:, -1]; elong = math.sqrt(max(w[-1], 1e-9) / max(w[0], 1e-9))
        is_end = False
        for e, tv in ends:
            if min(math.hypot(x - e[0], y - e[1]) for x, y in zip(xs, ys)) <= 2 * T2:
                tn = math.hypot(*tv) or 1
                if abs(dirc[0] * tv[0] + dirc[1] * tv[1]) / tn > 0.85 and elong > 3: is_end = True; break
        if is_end: dau += npx; continue
        thieu_v[ys, xs] = True
        ext = max(xs.max() - xs.min(), ys.max() - ys.min())
        loi.append(('THIẾU CHI TIẾT' if ext <= 0.08 * diag else 'THIẾU NÉT') + f': gốc có nét quanh px ({c[0]:.0f}, {c[1]:.0f}), dài ~{ext} px, bản mới không có')
    if dau: qa.append(f'{dau} px nét gốc ở đầu các nét (bản mới vẽ ngắn hơn gốc) — độ dài trình bày, không chặn')
    # vạch chia: tại mỗi giá trị nguyên trong khung, đo độ dài mực vuông góc trục (về hai phía) so với bề dày trục ở chỗ không có vạch
    def run_len(x, y, dx, dy, lim):
        n = 0.0
        while n < lim:
            X, Y = int(round(x + dx * n)), int(round(y + dy * n))
            if not (0 <= X < Ww and 0 <= Y < Hh) or not ink[Y, X]: break
            n += 0.5
        return n
    lim = max(8.0, 0.05 * diag)
    def nhanh(px, axis):
        """độ dài mực nhô khỏi trục lớn nhất (2 phía, dò ±1,5 px dọc trục); None nếu chỗ dò bị chữ / miền / nét khác che"""
        best = None
        for s_ in (-1, 1):
            for t_ in (-1.5, -1, -0.5, 0, 0.5, 1, 1.5):
                x, y = (px[0] + t_, px[1]) if axis == 0 else (px[0], px[1] + t_)
                dx, dy = (0, s_) if axis == 0 else (s_, 0)
                X2, Y2 = int(round(x + dx * 3)), int(round(y + dy * 3))
                if not (0 <= X2 < Ww and 0 <= Y2 < Hh) or chu[Y2, X2] or mien[Y2, X2] or d_khac[Y2, X2] <= T1: continue
                best = max(best or 0.0, run_len(x, y, dx, dy, lim))
        return best
    for axis in ((0, 1) if D.get('vach', True) else ()):
        ours_t = {round(p[axis], 6) for p, _ in vach if abs(p[1 - axis]) < 1e-9}
        lo = hi = None
        for k, ps in V:
            if k == 'truc' and abs(ps[0][1 - axis]) < 1e-9 and abs(ps[1][1 - axis]) < 1e-9: lo, hi = sorted([ps[0][axis], ps[1][axis]])
        if lo is None: continue
        span = (hi - lo) * (m[2] if axis == 0 else m[3])
        base = [nhanh(Mp((t + 0.5, 0) if axis == 0 else (0, t + 0.5)), axis) for t in range(math.ceil(lo), math.floor(hi))]
        base = [b_ for b_ in base if b_]
        hw = float(np.median(base)) if base else 1.5                     # nửa bề dày trục
        for t in range(math.ceil(lo), math.floor(hi) + 1):
            if t == 0: continue
            px = Mp((t, 0) if axis == 0 else (0, t))
            pos = (px[0] if axis == 0 else px[1])
            end = Mp((hi, 0) if axis == 0 else (0, hi)); end = end[0] if axis == 0 else end[1]
            if not (3 < px[0] < Ww - 3 and 3 < px[1] < Hh - 3) or abs(pos - end) < max(0.06 * span, 0.03 * diag): continue   # gần mũi tên
            r_ = nhanh(px, axis)
            if r_ is None: continue                                          # chỗ vạch bị chữ / miền tô / nét khác che: không kết luận
            src_t = r_ >= hw + max(1.5, 0.6 * hw) and r_ < lim
            if src_t and t not in ours_t: loi.append(f'THIẾU VẠCH CHIA: {"Ox" if axis == 0 else "Oy"} tại {t} (gốc có)')
            if t in ours_t and not src_t: qa.append(f'vạch chia {"Ox" if axis == 0 else "Oy"} tại {t}: gốc không thấy rõ (kiểm bằng mắt)')
    # 2. miền tô
    labr, nr = label(mien)
    for i, sl in enumerate(find_objects(labr)):
        rg = labr == i + 1
        inn = binary_erosion(rg, iterations=int(math.ceil(T1))) & ~chu
        ring = binary_dilation(rg, iterations=int(math.ceil(T2 * 2))) & ~binary_dilation(rg, iterations=int(math.ceil(T2))) & ~chu & (d_ours > T1)
        if inn.sum() < 30: continue
        din = (fillish & inn).sum() / inn.sum(); dout = (fillish & ring).sum() / max(1, ring.sum())
        if not (din >= 0.06 and din >= 2 * dout + 0.02):
            ys, xs = np.nonzero(rg)
            loi.append(f'MIỀN TÔ: miền quanh px ({xs.mean():.0f}, {ys.mean():.0f}) — gốc tô {din:.0%} trong, {dout:.0%} ngoài (gốc không tô đúng chỗ này?)')
    # 2b. gốc có mảng tô (nền màu/xám) mà bản mới không tô chỗ đó
    from scipy.ndimage import uniform_filter
    wf = int(max(9, 0.03 * diag))
    dens = uniform_filter((fillish & ~chu & ~ink).astype(float), size=wf)   # chỉ phần tô nhạt (không tính nét đậm)
    ngoai = (dens > 0.6) & ~binary_dilation(mien, iterations=int(math.ceil(T2))) & ~thick
    labf, nf = label(ngoai)
    for i, sl in enumerate(find_objects(labf)):
        comp = labf[sl] == i + 1
        if comp.sum() >= (2 * wf) ** 2:
            ys, xs = np.nonzero(comp)
            loi.append(f'MIỀN TÔ THIẾU: gốc tô vùng quanh px ({xs.mean() + sl[1].start:.0f}, {ys.mean() + sl[0].start:.0f}) (~{comp.sum()} px), bản mới không tô')
    vis = np.full((Hh, Ww, 3), 255, np.uint8)
    vis[ink] = (205, 205, 205); vis[chu] = (215, 190, 235); vis[mien & ~ink] = (232, 240, 255)
    vis[ours] = (40, 100, 230); vis[thieu_v] = (230, 0, 0); vis[binary_dilation(lech, iterations=1)] = (255, 140, 0)
    Image.fromarray(vis).resize((Ww * 2, Hh * 2), Image.NEAREST).save(wd / f'{f}_cautruc.png')
    return dict(loi=loi, qa=qa, map=m, T=(T1, T2), png=str(wd / f'{f}_cautruc.png'))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('pkg'); ap.add_argument('figs'); ap.add_argument('--out')
    ap.add_argument('--cfg', help='đọc chu_vung của từng hình trong CFG/figplan.yaml'); a = ap.parse_args()
    plan = {}
    if a.cfg:
        import yaml; plan = yaml.safe_load((pathlib.Path(a.cfg) / 'figplan.yaml').read_text(encoding='utf-8')) or {}
    tot = 0
    for f in a.figs.split(','):
        r = check(a.pkg, f, a.out, (plan.get(f) or {}).get('chu_vung') or [], bool((plan.get(f) or {}).get('nen_xam')))
        tot += len(r['loi'])
        print(f'{f}: ' + ('ĐẠT' if not r['loi'] else f'{len(r["loi"])} LỖI') + f' (ngưỡng {r["T"][0]:.1f}/{r["T"][1]:.1f} px) — {r["png"]}')
        for x in r['loi']: print('   LỖI', x)
        for x in r['qa']: print('   QA ', x)
    print(f'cautruc: {tot} lỗi')


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
