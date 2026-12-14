r"""hinhdang.py — [25d] SO HÌNH DẠNG (không chồng ảnh) giữa ảnh gốc và hình dựng theo đề (mẫu `oxyz` của dung.py).

Người dùng chốt 2026-11-26: so "hình dạng" — cùng phương, cùng hướng, tương quan hình học, nét liền/đứt hợp lý — không đòi trùng khít.
Phương án B: máy được đổi các yếu tố KHÔNG mang số liệu để hình giống gốc hơn, nhưng KHÔNG được sai logic toán:
  chỉ đổi tham số PHÉP CHIẾU SONG SONG (góc + độ co của trục xiên, góc vẽ hướng ra sau). Phép chiếu song song giữ nguyên
  thuộc, song song, tỉ lệ trên một đường, tiếp xúc; nét khuất tính lại theo phép chiếu mới. Tọa độ/số đo của đề không đổi.

Model khai (CFG/dung.yaml, hình oxyz): `goc_px: {A: [x, y], B: [...], O: [...]}` — vị trí điểm có tên trên ẢNH GỐC (px, đọc lưới ×4).
Máy:
  1. mô tả gốc: vị trí điểm (goc_px), nét liền/đứt dọc mỗi đoạn `canh` có hai đầu trong goc_px (dò mực), viền tròn lớn nhất (Hough);
  2. mô tả hình mới: ảnh các điểm, chuỗi liền/đứt mỗi đoạn (từ nét khuất đã tính), viền cầu;
  3. so: (a) hướng vectơ giữa MỌI cặp điểm khai; (b) trái/phải, trên/dưới từng cặp; (c) chiều quay từng bộ ba;
     (d) điểm trong/trên/ngoài viền; (e) chuỗi liền/đứt từng đoạn; (f) hướng trục (`huong_truc`);
  4. tìm tham số phép chiếu (trong khoảng cho phép) làm (a)–(d), (f) gần gốc nhất -> oxyz dựng bằng tham số đó;
  5. mục còn lệch sau bước 4 = không chỉnh được mà vẫn đúng đề -> QA "GỐC KHÁC ĐỀ (hình dạng)" kèm số đo; không chặn (G13).
"""
import math
import numpy as np

NGUONG_GOC = 15.0          # độ: hướng cặp điểm lệch hơn -> báo
NGUONG_TL = 1.5            # tỉ lệ độ dài đoạn gấp hơn -> báo


def _goc(v):
    return math.degrees(math.atan2(v[1], v[0]))


def _lech(a, b):
    return abs((a - b + 180) % 360 - 180)


# ------------------------------------------------------------------ mô tả ảnh gốc
def muc(img):
    """mặt nạ mực (nét tối, kể cả nét xám) của ảnh gốc RGB/RGBA uint8"""
    a = np.asarray(img)
    if a.ndim == 3 and a.shape[2] == 4:
        al = a[..., 3:4].astype(float) / 255; a = (a[..., :3] * al + 255 * (1 - al)).astype(np.uint8)
    g = a.min(axis=2) if a.ndim == 3 else a
    return g < 150


def net_doan(m, p, q, cua=12):
    """chuỗi kiểu nét dọc đoạn p->q trên ảnh gốc (px, y xuống): 'L' liền, 'D' đứt, '-' không có nét; mỗi ô ~cua px, đã gộp"""
    p, q = np.asarray(p, float), np.asarray(q, float); L = float(np.linalg.norm(q - p))
    if L < 2 * cua: return ''
    u = (q - p) / L; nrm = np.array([-u[1], u[0]]); H, W = m.shape
    co = []
    for t in np.arange(4, L - 4, 1.0):                                  # bỏ 4 px hai đầu (chấm điểm, chữ)
        c = p + u * t; hit = False
        for o in (-1.5, -0.75, 0, 0.75, 1.5):
            x, y = (c + nrm * o).round().astype(int)
            if 0 <= x < W and 0 <= y < H and m[y, x]: hit = True; break
        co.append(hit)
    co = np.array(co); out = []
    for i in range(0, len(co) - cua // 2, cua):
        f = co[i:i + cua].mean(); out.append('L' if f > 0.85 else ('D' if f > 0.2 else '-'))
    s = ''.join(out); g = []
    for ch in s:                                                       # gộp + bỏ ô lẻ (nhiễu chữ/giao điểm)
        if g and g[-1][0] == ch: g[-1][1] += 1
        else: g.append([ch, 1])
    g = [x for x in g if x[1] >= 2 or len(g) == 1]
    s2 = ''.join(ch for ch, _ in g)
    return ''.join(ch for i, ch in enumerate(s2) if i == 0 or s2[i - 1] != ch)


def vien_tron(m, goi_y_r=None):
    """đường tròn lớn nhất trên gốc (viền cầu) -> (cx, cy, r) px hoặc None"""
    try:
        import cv2
    except Exception:
        return None
    H, W = m.shape; g = (255 - m.astype(np.uint8) * 255); g = cv2.GaussianBlur(g, (5, 5), 1.2)
    rmin = int(min(H, W) * 0.15); rmax = int(min(H, W) * 0.62)
    c = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT, dp=1.2, minDist=min(H, W) // 3, param1=120, param2=40, minRadius=rmin, maxRadius=rmax)
    if c is None: return None
    best = None
    for x, y, r in c[0]:                                                # chọn vòng có tỉ lệ mực trên vòng cao nhất
        t = np.linspace(0, 2 * math.pi, 360); xs = (x + r * np.cos(t)).round().astype(int); ys = (y + r * np.sin(t)).round().astype(int)
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H); f = 0.0
        if ok.sum():
            hits = [m[max(0, yy - 1):yy + 2, max(0, xx - 1):xx + 2].any() for xx, yy in zip(xs[ok], ys[ok])]; f = float(np.mean(hits))
        if f > 0.6 and (best is None or f * r > best[3] * best[2]): best = (float(x), float(y), float(r), f)
    return best[:3] if best else None


def vi_tri_vong(p, vong, tol=0.06):
    """'trong' | 'tren' | 'ngoai' viền tròn (p, vong cùng hệ tọa độ)"""
    d = math.hypot(p[0] - vong[0], p[1] - vong[1]) / vong[2]
    return 'tren' if abs(d - 1) <= tol else ('trong' if d < 1 else 'ngoai')


# ------------------------------------------------------------------ chi phí hình dạng (dùng chung: tối ưu + báo cáo)
def chi_phi(P2, G2, vong_moi=None, vong_goc=None, truc=None, truc_goc=None, tren_net=()):
    """P2: {tên: (x, y) hệ y LÊN} hình mới; G2: {tên: (x, y) hệ y LÊN} gốc; tren_net: cặp điểm cùng nằm trên một nét đã vẽ
    (mắt người so hướng NÉT trước: trọng số ×3). -> (chi phí, danh sách lệch)"""
    ks = [k for k in G2 if k in P2]; c = 0.0; lech = []
    if len(ks) >= 2:
        span = max(np.ptp(np.array([G2[k] for k in ks]), axis=0).max(), 1e-9)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                vg = np.subtract(G2[b], G2[a]); vm = np.subtract(P2[b], P2[a])
                if np.linalg.norm(vg) < 0.08 * span: continue          # hai điểm quá gần trên gốc: hướng không tin được
                w = min(1.0, float(np.linalg.norm(vg)) / span) * (3.0 if frozenset((a, b)) in tren_net else 1.0); dg = _lech(_goc(vm), _goc(vg))
                c += w * (math.radians(dg) ** 2)
                if dg > NGUONG_GOC: lech.append(('huong', f'{a}{b}', round(_goc(vg)), round(_goc(vm)), round(dg)))
        for i, a in enumerate(ks):                                       # trái/phải, trên/dưới (chỉ khi rõ ràng trên gốc)
            for b in ks[i + 1:]:
                vg = np.subtract(G2[b], G2[a]); vm = np.subtract(P2[b], P2[a])
                for j, ten in ((0, 'trái/phải'), (1, 'trên/dưới')):
                    if abs(vg[j]) > 0.12 * span and np.sign(vg[j]) != np.sign(vm[j]):
                        c += 0.5; lech.append(('vi_tri', f'{a}{b}', ten))
    if vong_moi is not None and vong_goc is not None:
        for k in ks:
            vg_, vm_ = vi_tri_vong(G2[k], vong_goc), vi_tri_vong(P2[k], vong_moi)
            if vg_ != vm_ and not ('tren' in (vg_, vm_) and abs(math.hypot(P2[k][0] - vong_moi[0], P2[k][1] - vong_moi[1]) / vong_moi[2] - 1) < 0.15):
                c += 1.0; lech.append(('vong', k, vg_, vm_))
    for t, a in (truc or {}).items():
        if t in (truc_goc or {}):
            dg = _lech(_goc(a), truc_goc[t]); c += 3.0 * math.radians(dg) ** 2
            if dg > NGUONG_GOC: lech.append(('truc', t, round(truc_goc[t]), round(_goc(a)), round(dg)))
    return c, lech


def chu(l):
    """một mục lệch -> câu tiếng Việt"""
    if l[0] == 'huong': return f'hướng {l[1]}: gốc {l[2]}°, mới {l[3]}° (lệch {l[4]}°)'
    if l[0] == 'vi_tri': return f'{l[1][0]} và {l[1][1:]}: đảo {l[2]} so với gốc'
    if l[0] == 'vong': t_ = {'trong': 'trong', 'tren': 'trên', 'ngoai': 'ngoài'}; return f'điểm {l[1]}: gốc ở {t_[l[2]]} viền cầu, mới ở {t_[l[3]]}'
    if l[0] == 'truc': return f'trục {l[1]}: gốc {l[2]}°, mới {l[3]}° (lệch {l[4]}°)'
    if l[0] == 'net': return f'nét {l[1]}: gốc {l[2] or "?"}, mới {l[3]}'
    return str(l)


def chuoi_net(pieces):
    """[(t0, t1, dut)] theo t tăng -> 'LDL'"""
    s = ''.join('D' if p[2] else 'L' for p in sorted(pieces) if p[1] - p[0] > 0.04)
    return ''.join(ch for i, ch in enumerate(s) if i == 0 or s[i - 1] != ch)
