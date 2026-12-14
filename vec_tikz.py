"""vec_tikz.py — [11f] vector hóa ảnh minh họa màu (raster) thành đường TikZ thật (không còn PNG), để figflow loại 11 / tay.py dùng.

    import vec_tikz
    T = tay.Hinh('FIG008', W, H, rong_pt)
    vec_tikz.dung(T, png, k=6, che=[(x0,y0,x1,y1)])   # k màu sau gộp; `che` = hộp (px gốc) xóa trước khi dò (chữ/nhãn sẽ vẽ lại bằng \\node)
    T.nhan(...); T.ghi(pkg)

Cách làm: phóng ảnh x3 -> gộp màu k-means (k màu phẳng) -> vtracer (spline) -> đổi `M/C/L/Z` của SVG sang `\\fill`/`\\draw` TikZ theo pixel ảnh gốc.
Đây là TRACE hình minh họa (không có quan hệ toán): nét và màu lấy từ gốc, đường cong trơn, phóng to không vỡ.
"""
import re, pathlib, tempfile, os
import numpy as np


def _net(a, nd, xam_lo=240, mo=7):
    """[11f] hình nét đen trên nền trắng (có thể có miền xám): 3 mức — đen (nét), xám (miền tô, bỏ viền mờ quanh nét), trắng."""
    import cv2
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); g = cv2.resize(g, (g.shape[1] * 3, g.shape[0] * 3), interpolation=cv2.INTER_CUBIC)
    g = cv2.GaussianBlur(g, (0, 0), 0.8)
    den = (g < nd).astype(np.uint8)
    xam = ((g >= nd) & (g < xam_lo)).astype(np.uint8)
    xam = cv2.morphologyEx(xam, cv2.MORPH_OPEN, np.ones((mo, mo), np.uint8))
    q = np.full(g.shape + (3,), 255, np.uint8); q[xam > 0] = (228, 228, 228); q[den > 0] = (0, 0, 0)
    return q


def _gop_mau(img, k, che, bo_toi=0, vien=0.0, abre=0, sil=False, net=0):
    import cv2
    a = np.array(img.convert('RGB'))
    if net:
        for x0, y0, x1, y1 in che or []: a[int(y0):int(y1) + 1, int(x0):int(x1) + 1] = 255
        q = _net(a, net); b = max(6, int(vien * q.shape[1])); q[:b] = 255; q[-b:] = 255; q[:, :b] = 255; q[:, -b:] = 255
        return q
    if sil:      # chỉ lấy BÓNG (silhouette) của vật: mọi điểm không trắng, bỏ nét mảnh, lấp lỗ -> một miền phẳng
        m = (a.min(axis=2) < 232).astype(np.uint8)
        m = cv2.resize(m, (a.shape[1] * 3, a.shape[0] * 3), interpolation=cv2.INTER_NEAREST)
        if abre: m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((abre, abre), np.uint8))
        m = (cv2.GaussianBlur(m.astype(np.float32) * 255, (0, 0), 5.0) > 127).astype(np.uint8)      # bậc thang px -> biên trơn
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        if n > 1: m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0; cv2.drawContours(m, cs, -1, 1, -1)
        q = np.full(m.shape + (3,), 255, np.uint8); q[m > 0] = (120, 120, 120)
        return q
    if bo_toi:      # xóa nét/chữ tối (sẽ vẽ lại bằng TikZ): tô lại từ màu xung quanh
        g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); m = (g < bo_toi).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2); a = cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA)
    for x0, y0, x1, y1 in che or []:
        a[int(y0):int(y1) + 1, int(x0):int(x1) + 1] = 255
    h, w = a.shape[:2]
    a = cv2.resize(a, (w * 3, h * 3), interpolation=cv2.INTER_CUBIC)
    a = cv2.bilateralFilter(a, 7, 40, 7)
    Z = a.reshape(-1, 3).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, lab, cen = cv2.kmeans(Z, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    q = cen[lab.flatten()].reshape(a.shape).astype(np.uint8)
    q = cv2.medianBlur(q, 13)          # làm trơn biên miền màu -> ít nút Bézier
    if abre:      # mở hình thái: xóa nét mảnh còn sót ngoài miền tô (trục, vệt)
        nz = (q.min(axis=2) < 245).astype(np.uint8)
        nz = cv2.morphologyEx(nz, cv2.MORPH_OPEN, np.ones((abre, abre), np.uint8)); q[nz == 0] = 255
    b = max(6, int(vien * q.shape[1]))
    q[:b, :] = 255; q[-b:, :] = 255; q[:, :b] = 255; q[:, -b:] = 255   # bỏ viền ảnh gốc
    return q


def _svg_sang_tikz(svg, s, nguong_dt=6.0):
    """-> list (mau_hex, tikz_path_str) theo thứ tự vẽ; tọa độ chia s (về px gốc)."""
    out = []
    for m in re.finditer(r'<path d="([^"]+)" fill="(#[0-9a-fA-F]{6})"(?: transform="translate\(([-\d.]+),([-\d.]+)\)")?', svg):
        d, mau, tx, ty = m.group(1), m.group(2), float(m.group(3) or 0), float(m.group(4) or 0)
        toks = re.findall(r'[MCLZmclz]|-?\d+\.?\d*', d)
        i = 0; parts = []; cur = None; area_pts = []
        def pt(a, b): return ((float(a) + tx) / s, (float(b) + ty) / s)
        while i < len(toks):
            c = toks[i]; i += 1
            if c == 'M': p = pt(toks[i], toks[i + 1]); i += 2; parts.append(('M', p)); area_pts.append(p)
            elif c == 'L': p = pt(toks[i], toks[i + 1]); i += 2; parts.append(('L', p)); area_pts.append(p)
            elif c == 'C':
                q = [pt(toks[i + j], toks[i + j + 1]) for j in (0, 2, 4)]; i += 6; parts.append(('C', q)); area_pts.append(q[2])
            elif c in 'Zz': parts.append(('Z', None))
            else: pass
        if len(area_pts) < 3: continue
        xs = [p[0] for p in area_pts]; ys = [p[1] for p in area_pts]
        if (max(xs) - min(xs)) * (max(ys) - min(ys)) < nguong_dt / 4: continue
        out.append((mau, parts))
    return out


def _phang(parts, n=5):
    """Béziers -> đa tuyến (pixel gốc); trả list các đường con [(pts, kin)]"""
    subs = []; cur = []
    for c, v in parts:
        if c == 'M':
            if len(cur) > 2: subs.append(cur)
            cur = [v]
        elif c == 'L': cur.append(v)
        elif c == 'C':
            p0 = cur[-1]
            for j in range(1, n + 1):
                t = j / n; u = 1 - t
                cur.append((u**3*p0[0] + 3*u*u*t*v[0][0] + 3*u*t*t*v[1][0] + t**3*v[2][0],
                            u**3*p0[1] + 3*u*u*t*v[0][1] + 3*u*t*t*v[1][1] + t**3*v[2][1]))
    if len(cur) > 2: subs.append(cur)
    return subs


def _rdp(P, eps):
    P = np.array(P, float)
    if len(P) < 3: return P
    a, b = P[0], P[-1]; ab = b - a; L = np.hypot(*ab)
    d = np.abs(ab[0] * (P[:, 1] - a[1]) - ab[1] * (P[:, 0] - a[0])) / L if L > 1e-9 else np.hypot(*(P - a).T)
    i = int(np.argmax(d))
    if d[i] > eps: return np.vstack([_rdp(P[:i + 1], eps)[:-1], _rdp(P[i:], eps)])
    return np.vstack([a, b])


def _muot(P, goc_cung=55.0):
    """đa giác kín (đã RDP) -> list Bézier Catmull-Rom; đỉnh quay > goc_cung độ giữ là góc nhọn"""
    n = len(P); segs = []
    def tang(i):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        v1, v2 = b - a, c - b
        n1, n2 = np.hypot(*v1), np.hypot(*v2)
        if n1 < 1e-9 or n2 < 1e-9: return np.zeros(2), True
        cs = np.clip(np.dot(v1, v2) / (n1 * n2), -1, 1)
        if np.degrees(np.arccos(cs)) > goc_cung: return np.zeros(2), True
        return (c - a) / 6.0, False
    T = [tang(i) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n; p0, p3 = P[i], P[j]
        t0, t1 = T[i][0], T[j][0]
        l = np.hypot(*(p3 - p0))
        lim = lambda t: t * min(1.0, 0.4 * l / max(np.hypot(*t), 1e-9))
        c1 = p0 + (lim(t0) if T[i][1] is False else (p3 - p0) / 3.0); c2 = p3 - (lim(t1) if T[j][1] is False else (p3 - p0) / 3.0)
        segs.append((c1, c2, p3))
    return segs


def dung(T, png, k=6, che=None, nen_trang=True, bo_nen=240, loc=8, mau_nen=None, eps=0.6, bo_toi=0, vien=0.0, abre=0, style=None, sil=False, net=0):
    """Vẽ vào tay.Hinh T các miền màu của ảnh `png` (pixel gốc). `bo_nen`: bỏ miền gần trắng (≥ bo_nen mỗi kênh)."""
    import vtracer
    from PIL import Image
    img = Image.open(png)
    if img.mode in ('RGBA', 'LA', 'P'):
        bg = Image.new('RGB', img.size, 'white'); im2 = img.convert('RGBA'); bg.paste(im2, mask=im2.split()[3]); img = bg
    q = _gop_mau(img, k, che, bo_toi, vien, abre, sil, net)
    td = pathlib.Path(tempfile.mkdtemp())
    src, svg = td / 'q.png', td / 'q.svg'
    Image.fromarray(q).save(src)
    vtracer.convert_image_to_svg_py(str(src), str(svg), colormode='color', hierarchical='cutout' if net else 'stacked', mode='spline',
                                    filter_speckle=loc, color_precision=8, layer_difference=8, corner_threshold=60,
                                    length_threshold=4.0, max_iterations=10, splice_threshold=45, path_precision=2)
    paths = _svg_sang_tikz(svg.read_text(), 3.0)
    n = 0; defs = {}
    for mau, parts in paths:
        r, g, b = (int(mau[i:i + 2], 16) for i in (1, 3, 5))
        if nen_trang and min(r, g, b) >= bo_nen: continue
        name = 'vc' + mau[1:]
        if name not in defs: defs[name] = 1; T.raw(f'\\definecolor{{{name}}}{{RGB}}{{{r},{g},{b}}}')
        s = ''
        for sub in _phang(parts):
            R = np.array(sub); m = int(np.argmax(np.hypot(*(R - R[0]).T)))
            Q = np.vstack([_rdp(R[:m + 1], eps)[:-1], _rdp(np.vstack([R[m:], R[:1]]), eps)[:-1]])
            if len(Q) < 3: continue
            sg = _muot(Q)
            s += (' ' if s else '') + T.P(Q[0])
            for c1, c2, p3 in sg: s += ' .. controls ' + T.P(c1) + ' and ' + T.P(c2) + ' .. ' + T.P(p3)
            s += ' -- cycle'
        if not s: continue
        T.raw(f'\\path[{style}] {s};' if style else f'\\fill[{name},even odd rule] {s};' if net else f'\\fill[{name},draw={name},line width=0.15pt] {s};')
        n += 1
    return n
