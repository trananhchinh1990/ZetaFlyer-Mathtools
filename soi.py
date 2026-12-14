#!/usr/bin/env python3
"""[07c] KÍNH LÚP — "mắt" cho model ở mức vài px (người dùng yêu cầu 2026-11-07: chồng hình mà không nhìn rõ thành phần thì sẽ vẽ lỗi).

Với MỖI điểm có tên của mô hình 3D (F_mohinh.json), máy:
  1. tìm ĐẶC TRƯNG GỐC gần nhất trên ảnh gốc: đầu mút nét, điểm nhánh (giao/chạm), tâm chấm — từ xương mực gốc (không dùng số model khai);
  2. đo lệch điểm mô hình ↔ đặc trưng gốc (px gốc) và ↔ đặc trưng cùng loại trên BẢN VẼ (render đúng khung ảnh gốc);
  3. dựng MỘT ảnh `F_soi.png`: mỗi điểm một ô phóng ×8 có lưới 1 px / 5 px và số tọa độ —
     gốc | bản vẽ | chồng (xám = gốc, xanh = bản vẽ), dấu + xanh = điểm mô hình, vòng đỏ = đặc trưng gốc; ô lệch lớn xếp trước.
Model xem MỘT ảnh/hình thay cho đọc tọa độ bằng mắt trên ảnh lưới; số px trong ô là số máy đo, không phải ước lượng.

python3 soi.py GOI FIG003 [--r 22] [--k 8]   -> QA/figflow/work/F/F_soi.png + bảng in ra (điểm, mô hình, gốc, loại, lệch)
Gọi từ figflow (bước g0): `kiem(pkg, f, wd)` -> dòng QA "SOI: P lệch N px so với <đặc trưng> gốc".
"""
import json, math, pathlib, sys, tempfile
import numpy as np

LECH = 3.0        # px gốc: điểm mô hình cách đặc trưng gốc cùng chỗ hơn ngưỡng này -> đánh dấu (QA; giai đoạn hiệu chỉnh)
TIM = 16.0        # px: bán kính tìm đặc trưng gốc quanh điểm mô hình


def _ink(a):
    # [07i] GIỮ định nghĩa cũ cho phép đo TÂM CHẤM: đổi sang lop.muc làm tâm chấm lệch ~1,5 px (FIG004: 514;812 -> 513;813) -> ca chuẩn đổi kết luận.
    # Định nghĩa mực mới của bộ công cụ là lop.tach()['muc'] (duong, kiemke dùng); soi chuyển khi ca chuẩn được đo lại.
    g = a.mean(2); s = a.max(2) - a.min(2)
    return (g < 165) & (s < 90) | (g < 110)            # nét đen/xám đậm (bỏ miền tô nhạt, chữ màu nhạt)


def dac_trung(a):
    """xương mực -> list (x, y, loai) với loai ∈ {'dau', 'nhanh', 'cham'}"""
    import cv2
    m = _ink(a).astype(np.uint8)
    sk = cv2.ximgproc.thinning(m * 255) > 0
    P = np.pad(sk, 1).astype(np.uint8)
    nb = sum(np.roll(np.roll(P, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)[1:-1, 1:-1]
    ring = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]
    cn = np.zeros(sk.shape, int)
    for i in range(8):
        a1 = np.roll(np.roll(P, -ring[i][0], 0), -ring[i][1], 1)[1:-1, 1:-1]; b1 = np.roll(np.roll(P, -ring[(i + 1) % 8][0], 0), -ring[(i + 1) % 8][1], 1)[1:-1, 1:-1]
        cn += (a1 == 0) & (b1 == 1)
    out = [(float(x), float(y), 'dau') for y, x in zip(*np.nonzero(sk & (nb == 1)))]
    out += [(float(x), float(y), 'nhanh') for y, x in zip(*np.nonzero(sk & (cn >= 3)))]
    # góc gấp khúc (hai nét gặp nhau tạo góc: đỉnh hình) — Shi–Tomasi trên mực làm mờ nhẹ
    cr = cv2.goodFeaturesToTrack(cv2.GaussianBlur(m * 255, (5, 5), 1.2), 1500, 0.03, 4)
    if cr is not None: out += [(float(x), float(y), 'goc') for x, y in cr[:, 0]]
    # chấm: khối đặc tròn (mở hình thái), tâm khối
    k = max(3, int(round(2 * float(np.median(cv2.distanceTransform(m, cv2.DIST_L2, 3)[sk])) + 2)) | 1)
    o = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k + 2, k + 2)))
    n, lb, st, cc = cv2.connectedComponentsWithStats(o)
    for i in range(1, n):
        if 8 <= st[i, 4] <= 400 and 0.5 < st[i, 2] / max(1, st[i, 3]) < 2: out.append((float(cc[i][0]), float(cc[i][1]), 'cham'))
    # chấm MÀU (đỏ/xanh đặc, tròn) — chữ màu bị loại vì không đặc/không tròn
    s = a.max(2) - a.min(2); mm = ((s > 100) & (a.min(2) < 120)).astype(np.uint8)
    n, lb, st, cc = cv2.connectedComponentsWithStats(mm)
    for i in range(1, n):
        w_, h_, ar = st[i, 2], st[i, 3], st[i, 4]
        if 12 <= ar <= 500 and 0.6 < w_ / max(1, h_) < 1.6 and ar >= 0.6 * w_ * h_: out.append((float(cc[i][0]), float(cc[i][1]), 'cham'))
    return out


def _gan(ft, p, loai=None):
    c = [(math.dist(p, (x, y)), x, y, l) for x, y, l in ft if loai is None or l in loai]
    return min(c, default=None)


def _render(pkg, f, mp, W, H, k):
    import khung
    from PIL import Image
    td = pathlib.Path(tempfile.mkdtemp(prefix='soi_'))
    im = khung.render_ban_ve(pkg, f, mp, W, H, td, k)
    return np.asarray(im.convert('RGB'), float)


def kiem(pkg, f, wd, r=22, k=8, ve=True):
    from PIL import Image, ImageDraw, ImageFont
    pkg, wd = pathlib.Path(pkg), pathlib.Path(wd)
    a = np.asarray(Image.open(pkg / 'media' / 'fig' / f'{f}.png').convert('RGB'), float); H, W = a.shape[:2]
    mo = json.loads((wd / f'{f}_mohinh.json').read_text(encoding='utf-8'))
    mp = json.loads((wd / f'{f}_cautruc.json').read_text(encoding='utf-8'))['map']
    ft = dac_trung(a)
    S = 4                                                               # bản vẽ render ×4 rồi thu về khung gốc để tìm đặc trưng
    b4 = _render(pkg, f, mp, W, H, S); b1 = np.asarray(Image.fromarray(b4.astype(np.uint8)).resize((W, H), Image.LANCZOS), float)
    fb = dac_trung(b1)
    import re, cham
    tex = (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8'); Ox, Oy, ux, uy = mp; num = r'(-?[\d.]+),(-?[\d.]+)'
    nets, mui_ten = [], []                                               # (điểm, nét đứt?) mỗi \draw gấp khúc; đầu có mũi tên
    import khung
    for m_ in re.finditer(r'\\draw\[', tex):                              # tùy chọn có ngoặc lồng (mũi tên -{Stealth[...]}) -> khung._opt
        st_, j_ = khung._opt(tex, m_.end() - 1); e_ = tex.find(';', j_); body = tex[j_:e_]
        if not re.fullmatch(r'\s*(?:\(' + num + r'\)\s*(?:--\s*)?)+', body): continue
        pts = [(Ox + float(x) * ux, Oy - float(y) * uy) for x, y in re.findall(r'\(' + num + r'\)', body)]
        if len(pts) >= 2:
            nets.append((pts, 'phu' in st_ or 'dash' in st_)); mui_ten.append((pts[-1] if re.search(r'-\s*(\{|>|Stealth)', st_) or 'mdb truc' in st_ else None,
                                                                              pts[0] if re.search(r'(\}|<)\s*-', st_) else None))
    dots = [(Ox + float(x) * ux, Oy - float(y) * uy) for x, y in re.findall(r'\\fill\[mdb diem\] \(' + num + r'\) circle', tex)]
    import cv2, yaml
    kh = wd / f'{f}_khung.yaml'; kk = (yaml.safe_load(kh.read_text(encoding='utf-8')) or {}) if kh.exists() else {}
    che = np.zeros((H, W), bool)                                         # che CHỮ và CHẤM ở cả gốc lẫn bản vẽ: mực của chúng không phải nét kéo dài
    for d_ in kk.get('nhan', []):
        if not d_.get('chac', True): continue                             # mảnh nghi là chữ (thường là gạch nét đứt) -> không che
        hs_ = sorted(x['h'] for x in kk['nhan'] if x.get('chac', True)); hm_ = hs_[len(hs_) // 2]
        if d_['bbox'][2] - d_['bbox'][0] > 3 * hm_ or d_['bbox'][3] - d_['bbox'][1] > 1.6 * hm_: continue   # khối "chữ" quá to = chữ dính nét: không che (sẽ che mất nét)
        x0_, y0_, x1_, y1_ = d_['bbox']; che[max(0, y0_ - 2):y1_ + 3, max(0, x0_ - 2):x1_ + 3] = True
    for c_ in kk.get('cham', []):                                          # chấm khung gốc chắc chắn (không dùng khối đặc nghi ngờ ở góc nét dày)
        if c_.get('chac', True): cv2.circle(che.view(np.uint8), (int(round(c_['x'])), int(round(c_['y']))), int(c_.get('r', 4)) + 3, 1, -1)
    for q_ in dots: cv2.circle(che.view(np.uint8), (int(round(q_[0])), int(round(q_[1]))), 7, 1, -1)
    def _m(img):
        g = img.mean(2); s = img.max(2) - img.min(2)
        mau_ = ((s >= 50) & (img.min(2) < 175) & (g < 205)).astype(np.uint8)
        mau_ = (mau_ > 0) & ~(cv2.morphologyEx(mau_, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)) > 0)   # [12i] chỉ NÉT màu mảnh; mảng màu dày (quả táo, miền tô đậm) không là nét
        m = ((g < 165) & (s < 60) | mau_) & ~che   # [12i] + nét MÀU đậm vừa (vectơ xanh/đỏ); miền tô nhạt (min ≥ 160) vẫn bỏ
        return m, cv2.ximgproc.thinning(m.astype(np.uint8) * 255) > 0
    ink0, sk0 = _m(a); ink1, sk1 = _m(b1)
    dt0 = cv2.distanceTransform(ink0.astype(np.uint8), cv2.DIST_L2, 3)
    def cung_phuong(x, y, u, sk0=sk0):
        xi, yi = int(round(x)), int(round(y)); ys, xs = np.nonzero(sk0[max(0, yi - 4):yi + 5, max(0, xi - 4):xi + 5])
        if len(xs) < 3: return True
        P = np.c_[xs, ys].astype(float); P -= P.mean(0); w_, v_ = np.linalg.eigh(P.T @ P)
        return abs(float(np.dot(v_[:, 1], u))) > 0.9 or w_[1] < 2 * w_[0]    # cùng phương (< 25°) hoặc không rõ phương (chấm, góc)
    def dau_goc(P, Q, dut, ink0=ink0, sk0=sk0):
        """nét bản vẽ Q -> P kết thúc ở P: dò mực GỐC dọc tia Q->P (±2 px ngang) -> đầu mút nét gốc; trả độ lệch có dấu (+: gốc dài hơn)"""
        d = np.subtract(P, Q); L = float(np.hypot(*d))
        if L < 6: return None
        u = d / L; n_ = np.array([-u[1], u[0]]); gap = 14 if dut else 3; t, last, miss, gmax = -min(15.0, L - 1), None, 0, 0
        while t <= 30:
            hit = False
            for o in (-2, -1, 0, 1, 2):
                x, y = P[0] + u[0] * t + n_[0] * o, P[1] + u[1] * t + n_[1] * o
                xi, yi = int(round(x)), int(round(y))
                if 0 <= xi < W and 0 <= yi < H and ink0[yi, xi]:
                    xa, ya = int(round(x + n_[0] * 6)), int(round(y + n_[1] * 6)); xb, yb = int(round(x - n_[0] * 6)), int(round(y - n_[1] * 6))
                    ngang = all(0 <= xx < W and 0 <= yy < H and ink0[yy, xx] for xx, yy in ((xa, ya), (xb, yb)))
                    if not (ngang and t > 1) and (t <= 1 or cung_phuong(x, y, u, sk0)): hit = True   # mực của nét KHÁC cắt tia: không tính là nét này kéo dài
                    break
            if hit:
                if last is not None: gmax = max(gmax, miss)
                last, miss = t, 0
            else:
                miss += 1
                if last is not None and miss > gap: break
            t += 1.0
        return None if last is None else (last, gmax)
    rows = []
    for ten, d in mo['diem'].items():
        p = tuple(d['px'])
        if not (0 <= p[0] < W and 0 <= p[1] < H): continue
        ds = []
        for q_ in dots:
            if math.dist(q_, p) < 0.6:
                g = _gan(ft, p, ('cham',)); ds.append(((g[1], g[2]), 'cham', g[0]) if g and g[0] <= TIM else (None, 'cham', None))
        for pts, dut in nets:
            for end, prev in ((pts[0], pts[1] if len(pts) > 1 else None), (pts[-1], pts[-2] if len(pts) > 1 else None)):
                if prev is None or math.dist(end, p) > 0.6: continue
                xi_, yi_ = int(round(p[0])), int(round(p[1]))
                if che[max(0, yi_ - 2):yi_ + 3, max(0, xi_ - 2):xi_ + 3].any(): continue   # đầu mút nằm trong chấm/chữ: đo bằng phép so chấm
                u0 = np.subtract(end, prev) / max(1e-9, math.dist(end, prev))
                noi = any(math.dist(e2, p) < 0.6 and math.dist(e2, pv2) > 1e-6 and float(np.dot(np.subtract(pv2, e2) / math.dist(e2, pv2), u0)) > 0.98
                          for pts2, _ in nets for e2, pv2 in ((pts2[0], pts2[1] if len(pts2) > 1 else pts2[0]), (pts2[-1], pts2[-2] if len(pts2) > 1 else pts2[-1])))
                if noi: continue                                         # chỗ đổi liền/đứt: nét bản vẽ đi tiếp thẳng hàng, không phải đầu mút
                if any(a is not None and math.dist(a, p) < 0.6 for mt in mui_ten for a in mt): continue   # (07d) đầu mũi tên: không so như đầu mút nét
                bac = sum((1 if i in (0, len(pts2) - 1) else 2) for pts2, _ in nets for i, q2 in enumerate(pts2) if math.dist(q2, p) < 0.6)
                if bac >= 3: continue
                def _trong(a, b):                                        # p nằm giữa đoạn ab (không ở hai đầu)
                    ab = np.subtract(b, a); L2 = float(ab @ ab)
                    if L2 < 1e-9: return False
                    t = float(np.subtract(p, a) @ ab) / L2
                    return 0.02 < t < 0.98 and math.dist(p, np.add(a, t * ab)) < 0.6
                if any(_trong(pts2[i], pts2[i + 1]) for pts2, _ in nets for i in range(len(pts2) - 1)): continue   # (07d) chạm kiểu T: đầu mút dừng trên nét khác (cham.py kiểm)                                    # ≥ 3 nét hội tụ (kể cả nét gấp khúc đi QUA điểm): đầu mút không tách được (xem ảnh)
                r0 = dau_goc(p, prev, dut); r1 = dau_goc(p, prev, dut, ink1, sk1)
                e = None if r0 is None else r0[0]                                # gốc: đầu mút mực (nét đứt: chỉ biết trong một khe r0[1])
                e1 = None if r1 is None else max(0.0, r1[0])                     # bản vẽ: đầu mút đúng P (nhịp nét đứt của bản vẽ không tính)
                if e is not None:
                    dq = np.subtract(p, prev); dq = dq / np.hypot(*dq)            # bề dày CHÍNH nét này: biến đổi khoảng cách dọc thân nét (t = −14…−4)
                    ws = [dt0[int(round(p[1] + dq[1] * tt)), int(round(p[0] + dq[0] * tt))] for tt in range(-14, -3)
                          if 0 <= int(round(p[1] + dq[1] * tt)) < H and 0 <= int(round(p[0] + dq[0] * tt)) < W]
                    ws = [w for w in ws if w > 0]; w0 = 2 * float(np.median(ws)) if ws else 1.0
                    e -= max(0.0, w0 - 2.0) / 2                                  # nét gốc dày/mờ: mực lố qua đỉnh nửa bề dày
                if e is not None and e1 is not None:
                    dd = float(np.hypot(*np.subtract(p, prev))); u = np.subtract(p, prev) / dd
                    dv = e - e1                                                  # +: mực gốc đi QUA đầu mút bản vẽ (chắc chắn lệch); −: gốc ngắn hơn
                    if dut and dv < 0: dv = min(0.0, dv + max(r0[1], 8.0))         # gốc nét đứt ngắn hơn: đầu mút thật nằm trong khe cuối -> trừ một khe
                    ds.append(((p[0] + u[0] * dv, p[1] + u[1] * dv), 'dau', abs(dv)))
        if not ds: continue                                              # điểm phụ / điểm giữa nét: không có đặc trưng để so
        q_, l_, dd = max(ds, key=lambda z: -1 if z[2] is None else z[2])
        rows.append((ten, p, q_, l_, dd if dd is not None else TIM))
    rows.sort(key=lambda z: -z[4])
    qa = [f"SOI: {t} mô hình ({p[0]:.0f}; {p[1]:.0f}) lệch {dd:.1f} px so với {dict(dau='đầu mút nét', nhanh='chỗ giao/chạm', cham='chấm', goc='góc nét')[l]} gốc" + (f" ({q[0]:.0f}; {q[1]:.0f})" if q else ' (không thấy trong 16 px)')
          for t, p, q, l, dd in rows if dd > LECH]
    if ve:
        try: ft_ = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
        except Exception: ft_ = ImageFont.load_default()
        Z = 2 * r * k; tiles = []
        for ten, p, q, l, dd in rows:
            x0, y0 = int(round(p[0])) - r, int(round(p[1])) - r
            def crop(img, s=1):
                c = np.full((2 * r * s, 2 * r * s, 3), 255.0)
                ys0, xs0 = y0 * s, x0 * s
                sy0, sx0 = max(0, ys0), max(0, xs0); sy1, sx1 = min(img.shape[0], ys0 + 2 * r * s), min(img.shape[1], xs0 + 2 * r * s)
                if sy1 > sy0 and sx1 > sx0: c[sy0 - ys0:sy1 - ys0, sx0 - xs0:sx1 - xs0] = img[sy0:sy1, sx0:sx1]
                return Image.fromarray(c.astype(np.uint8)).resize((Z, Z), Image.NEAREST if s == 1 else Image.LANCZOS)
            go, bv = crop(a), crop(b4, S)
            ga, ba = np.asarray(go.convert('L'), float), np.asarray(bv.convert('L'), float)
            ch = np.full((Z, Z, 3), 255.0); m1 = ga < 200; m2 = ba < 160
            ch[m1] = (180, 180, 180); ch[m2] = (30, 90, 230); ch = Image.fromarray(ch.astype(np.uint8))
            for im in (go, bv, ch):
                dr = ImageDraw.Draw(im)
                for i in range(2 * r + 1):
                    col = (255, 150, 150) if (x0 + i) % 5 == 0 else (235, 235, 235)
                    dr.line([(i * k, 0), (i * k, Z)], fill=col, width=1); dr.line([(0, i * k), (Z, i * k)], fill=col if (y0 + i) % 5 == 0 else (235, 235, 235), width=1)
                for i in range(0, 2 * r + 1, 10):
                    dr.text((i * k + 2, 2), str(x0 + i), fill=(200, 0, 0), font=ft_); dr.text((2, i * k + 2), str(y0 + i), fill=(200, 0, 0), font=ft_)
                cx, cy = (p[0] - x0) * k, (p[1] - y0) * k
                dr.line([(cx - 14, cy), (cx + 14, cy)], fill=(0, 60, 255), width=2); dr.line([(cx, cy - 14), (cx, cy + 14)], fill=(0, 60, 255), width=2)
                if q is not None:
                    qx, qy = (q[0] - x0) * k, (q[1] - y0) * k; dr.ellipse([qx - 9, qy - 9, qx + 9, qy + 9], outline=(230, 0, 0), width=3)
            T = Image.new('RGB', (3 * Z + 40, Z + 34), 'white'); dr = ImageDraw.Draw(T)
            bad = q is not None and dd > LECH
            txt = f"{ten}: mô hình ({p[0]:.1f}; {p[1]:.1f})" + (f" · gốc {dict(dau='đầu mút', nhanh='giao/chạm', cham='chấm', goc='góc nét')[l]} ({q[0]:.0f}; {q[1]:.0f}) · lệch {dd:.1f} px" if q is not None else " · không thấy đặc trưng gốc trong 16 px")
            dr.text((6, 6), txt + ('  ✗' if bad else ''), fill=(200, 0, 0) if bad else (0, 0, 0), font=ft_)
            for i, im in enumerate((go, bv, ch)): T.paste(im, (i * (Z + 20), 30))
            tiles.append(T)
        if tiles:
            cols = 2; Wt, Ht = tiles[0].size; rows_ = (len(tiles) + cols - 1) // cols
            sheet = Image.new('RGB', (cols * Wt, rows_ * Ht + 30), 'white'); d0 = ImageDraw.Draw(sheet)
            d0.text((6, 6), f'{f} · KÍNH LÚP ×{k}: gốc | bản vẽ | chồng (xám gốc, xanh bản vẽ) · + mô hình · ○ đặc trưng gốc · ô lệch lớn trước', fill=(0, 0, 0), font=ft_)
            for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * Wt, 30 + (i // cols) * Ht))
            sheet.save(wd / f'{f}_soi.png')
    return {'qa': qa, 'bang': rows, 'nets': nets}


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    import argparse
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    ap = argparse.ArgumentParser(); ap.add_argument('pkg'); ap.add_argument('fig'); ap.add_argument('--r', type=int, default=22); ap.add_argument('--k', type=int, default=8)
    x = ap.parse_args(); pkg = pathlib.Path(x.pkg); wd = pkg / 'QA' / 'figflow' / 'work' / x.fig
    kq = kiem(pkg, x.fig, wd, x.r, x.k)
    for t, p, q, l, dd in kq['bang']:
        print(f"  {t:6s} mô hình ({p[0]:6.1f}; {p[1]:6.1f})  " + (f"gốc {l:5s} ({q[0]:6.1f}; {q[1]:6.1f})  lệch {dd:5.1f} px" + ('  ✗' if dd > LECH else '') if q is not None else '— không thấy đặc trưng gốc gần'))
    print(f'  -> {wd}/{x.fig}_soi.png')
