"""Ve lai do thi ham so bang pgfplots (dung cho fix-source khi nguoi dung yeu cau ve lai hinh). [4B]

    import sympy as sp, graph_tikz as G
    x = sp.symbols('x')
    tex = G.graph(x**3 - 3*x + 1, xr=(-2.5, 2.5), yr=(-2, 4),
                  pts=[(-1, -1), (1, 3)],            # diem danh dau + duong gióng net dut toi hai truc
                  asym=[('v', 2), ('h', 1), ('o', 1, -1)],   # tiem can dung x=2, ngang y=1, xien y=x-1
                  center=(0, 1),                     # tam doi xung, ghi nhan I
                  marks=[(0, 1)],                    # diem chi cham, khong gióng
                  segs=[((-5, 13), (1, 1))])         # doan thang noi hai diem (vd. hai diem cuc tri)

- Toa do lay mau bang sympy/numpy, cat thanh tung nhanh tai tiem can dung va khi ra ngoai khung (khong noi qua tiem can).
- Nhan tren truc chi o hoanh do / tung do cua cac diem trong `pts` (kieu sach giao khoa), kieu so dang LaTeX (phan so, can).
- Ty le: x va y cung don vi neu hop ly; neu khung y qua cao thi nen y lai (`yunit`).
"""
import math
import sympy as sp

X = sp.symbols('x')
REPORTS = []   # [4B v2] moi lan goi graph(): danh sach nhan con va cham (chu, diem)


def _lab(v):
    v = sp.nsimplify(v)
    if v.is_Integer:
        return '$%d$' % int(v)
    return '$%s$' % sp.latex(v).replace('\\frac', '\\tfrac')


def _f(v):
    return float(sp.N(v))


def graph(f, xr, yr, pts=(), asym=(), center=None, marks=(), segs=(), width=7.0, maxh=8.0,
          color='blue!70!black', label_I='I', extra_xt=(), extra_yt=(), hide_xt=(), hide_yt=(), samples=400, dashed=(), top=False):
    f = sp.sympify(f)
    fn = sp.lambdify(X, f, 'math')
    x0, x1 = xr; y0, y1 = yr
    poles = [_f(a[1]) for a in asym if a[0] == 'v']
    xu = width / (x1 - x0)
    yu = xu if (y1 - y0) * xu <= maxh else maxh / (y1 - y0)
    # lay mau va cat nhanh
    branches, cur = [], []
    for i in range(samples + 1):
        xv = x0 + (x1 - x0) * i / samples
        if any(abs(xv - p) < 1e-9 for p in poles):
            if cur: branches.append(cur); cur = []
            continue
        if cur and any(cur[-1][0] < p < xv for p in poles):
            branches.append(cur); cur = []
        try:
            yv = fn(xv)
        except (ZeroDivisionError, ValueError):
            if cur: branches.append(cur); cur = []
            continue
        cur.append((xv, yv))
    if cur: branches.append(cur)
    # them diem sat tiem can de nhanh cham bien khung
    pad = (y1 - y0) * 0.25
    out = []
    for br in branches:
        seg = []
        for (xv, yv) in br:
            if y0 - pad <= yv <= y1 + pad:
                seg.append((xv, yv))
            else:
                if seg: seg.append((xv, max(min(yv, y1 + pad), y0 - pad))); out.append(seg); seg = []
                else: seg = [(xv, max(min(yv, y1 + pad), y0 - pad))]
        if len(seg) > 1: out.append(seg)
    xt = sorted({_f(p[0]) for p in pts} | {_f(v) for v in extra_xt})
    yt = sorted({_f(p[1]) for p in pts} | {_f(v) for v in extra_yt})
    labx = {}; laby = {}
    for p in pts:
        labx.setdefault(round(_f(p[0]), 6), _lab(p[0])); laby.setdefault(round(_f(p[1]), 6), _lab(p[1]))
    for v in extra_xt: labx.setdefault(round(_f(v), 6), _lab(v))
    for v in extra_yt: laby.setdefault(round(_f(v), 6), _lab(v))
    xt = [v for v in xt if abs(v) > 1e-9 and round(v, 6) not in {round(_f(h), 6) for h in hide_xt}]
    yt = [v for v in yt if abs(v) > 1e-9 and round(v, 6) not in {round(_f(h), 6) for h in hide_yt}]
    o = [r'\begin{tikzpicture}[x=%.4fcm,y=%.4fcm,>=Stealth,font=\small%s]' % (xu, yu, ',baseline=(current bounding box.north)' if top else ''),
         r'\begin{scope}',
         r'\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, y0, x1, y1)]
    # tiem can
    for a in asym:
        if a[0] == 'v':
            if abs(_f(a[1])) < 1e-9: continue   # [4B v2] tiem can dung la truc Oy
            o.append(r'\draw[red!70!black,dashed] (%.4f,%.3f)--(%.4f,%.3f);' % (_f(a[1]), y0, _f(a[1]), y1))
        elif a[0] == 'h':
            o.append(r'\draw[green!50!black,dashed] (%.3f,%.4f)--(%.3f,%.4f);' % (x0, _f(a[1]), x1, _f(a[1])))
        elif a[0] == 'o':
            m, c = _f(a[1]), _f(a[2])
            o.append(r'\draw[green!50!black,dashed] (%.3f,%.4f)--(%.3f,%.4f);' % (x0, m * x0 + c, x1, m * x1 + c))
    # gióng
    for p in pts:
        px, py = _f(p[0]), _f(p[1])
        if abs(px) > 1e-9 and abs(py) > 1e-9:
            o.append(r'\draw[densely dashed,gray] (%.4f,0)--(%.4f,%.4f)--(0,%.4f);' % (px, px, py, py))
    for (a, b) in dashed:
        o.append(r'\draw[dashed,black] (%.4f,%.4f)--(%.4f,%.4f);' % (_f(a[0]), _f(a[1]), _f(b[0]), _f(b[1])))
    for (a, b) in segs:
        o.append(r'\draw[black] (%.4f,%.4f)--(%.4f,%.4f);' % (_f(a[0]), _f(a[1]), _f(b[0]), _f(b[1])))
    for seg in out:
        o.append(r'\draw[%s,thick,smooth] plot coordinates {%s};' % (color, ' '.join('(%.4f,%.4f)' % q for q in seg)))
    o.append(r'\end{scope}')
    # truc
    o.append(r'\draw[->] (%.3f,0)--(%.3f,0) node[below left=-1pt] {$x$};' % (x0, x1 + 0.3 / xu))
    o.append(r'\draw[->] (0,%.3f)--(0,%.3f) node[below left=-1pt] {$y$};' % (y0, y1 + 0.3 / yu))
    for v in xt: o.append(r'\draw (%.4f,0) ++(0,-2pt)--++(0,4pt);' % v)
    for v in yt: o.append(r'\draw (0,%.4f) ++(-2pt,0)--++(4pt,0);' % v)
    for p in list(pts) + list(marks):
        o.append(r'\fill (%.4f,%.4f) circle (1.3pt);' % (_f(p[0]), _f(p[1])))
    if center is not None:
        o.append(r'\fill (%.4f,%.4f) circle (1.3pt);' % (_f(center[0]), _f(center[1])))
    # [4B v2] dat nhan bang bo xep tranh va cham (don vi cm): moi nhan thu cac vi tri ung vien,
    # chon vi tri it de len duong cong / tiem can / duong giong / truc / nhan khac nhat.
    labels = []   # (text, x_user, y_user, [ung vien (dx_cm, dy_cm)], style, w, h)
    def size(t):
        core = t.strip('$')
        if '\\frac' in core:
            parts = core.replace('\\tfrac', '\\frac').split('\\frac', 1)
            import re as _re
            nm = _re.findall(r'\{([^{}]*)\}', parts[1])
            w = 0.17 * max(len(_re.sub(r'\\[a-z]+', 'v', q)) for q in nm[:2]) + 0.17 * len(parts[0]) + 0.12
            return w, 0.50
        n = len(__import__('re').sub(r'\\[a-zA-Z]+|[{}]', 'v', core.replace(' ', '')))
        ops = sum(core.count(c) for c in '=+') + core.count('-') * 0.5
        return 0.17 * n + 0.2 * ops + 0.1, 0.32
    def fr(t):   # phan so dung \frac (to hon \tfrac), co chu nho
        return t.replace('\\tfrac', '\\frac')
    for v in xt:
        t = fr(labx[round(v, 6)]); w, h = size(t)
        c = [(0, -0.12 - h / 2), (0, 0.12 + h / 2), (-w / 2 - 0.06, -0.12 - h / 2), (w / 2 + 0.06, -0.12 - h / 2), (-w / 2 - 0.06, 0.12 + h / 2), (w / 2 + 0.06, 0.12 + h / 2),
             (0, -0.45 - h / 2), (0, 0.45 + h / 2)]
        labels.append((t, v, 0, c, 'tx', w, h))
    for v in yt:
        t = fr(laby[round(v, 6)]); w, h = size(t)
        c = [(-0.12 - w / 2, 0), (0.12 + w / 2, 0), (-0.12 - w / 2, h / 2 + 0.05), (-0.12 - w / 2, -h / 2 - 0.05), (0.12 + w / 2, h / 2 + 0.05), (0.12 + w / 2, -h / 2 - 0.05),
             (-0.45 - w / 2, 0), (0.45 + w / 2, 0)]
        labels.append((t, 0, v, c, 'ty', w, h))
    d = 0.22
    labels.append(('$O$', 0, 0, [(-d, -d), (-d, d), (d, -d), (d, d)], '', 0.25, 0.3))
    if center is not None:
        labels.append(('$%s$' % label_I, _f(center[0]), _f(center[1]), [(d, d), (-d, d), (d, -d), (-d, -d), (0.3, 0), (-0.3, 0)], '', 0.22, 0.3))
    for a in asym:
        if a[0] == 'v':
            if abs(_f(a[1])) < 1e-9: continue   # tiem can trung truc Oy: khong ve rieng, khong ghi nhan
            t = '$x=%s$' % sp.latex(sp.nsimplify(a[1])); w, h = size(t)
            X_ = _f(a[1]); c = []
            for yy in (y1 - h / 2 / yu - 0.05 / yu, y0 + h / 2 / yu + 0.05 / yu):
                for sd in (1, -1):
                    c.append(((sd * (w / 2 + 0.08)), (yy - 0) * yu))
            labels.append((t, X_, 0, c, 'red!70!black', w, h))
        elif a[0] == 'h':
            if abs(_f(a[1])) < 1e-9: continue
            t = '$y=%s$' % sp.latex(sp.nsimplify(a[1])); w, h = size(t)
            c = [((xx * xu + sd * (w / 2 + 0.05)), sv * (h / 2 + 0.06)) for xx in (x0, x1) for sd in ((1,) if xx == x0 else (-1,)) for sv in (1, -1)]
            labels.append((t, 0, _f(a[1]), c, 'green!40!black', w, h))
        elif a[0] == 'o':
            m, c0 = sp.nsimplify(a[1]), sp.nsimplify(a[2]); mf, cf = _f(m), _f(c0)
            t = '$y=%s$' % sp.latex(sp.expand(m * X + c0)); w, h = size(t)
            # [4B v3] nhan tiem can xien dat SONG SONG voi duong (xoay theo goc tren giay), sat mot ben duong
            th = math.atan2(mf * yu, xu); nx, ny = -math.sin(th), math.cos(th)
            cands = []
            for k in range(1, 20):
                xx = x0 + (x1 - x0) * k / 20; yy = mf * xx + cf
                if y0 + 0.5 / yu < yy < y1 - 0.5 / yu:
                    for sv in (1, -1):
                        cands.append((xx * xu + sv * (h / 2 + 0.07) * nx, yy * yu + sv * (h / 2 + 0.07) * ny))
            labels.append((t, 0, 0, cands, 'green!40!black', w, h, math.degrees(th)))
    # vat can (cm)
    obs = []
    def add_line(xa, ya, xb, yb, wgt):
        L = math.hypot((xb - xa) * xu, (yb - ya) * yu); n = max(2, int(L / 0.04))
        for i in range(n + 1):
            obs.append(((xa + (xb - xa) * i / n) * xu, (ya + (yb - ya) * i / n) * yu, wgt))
    for sg in out:
        for (qa, qb) in zip(sg, sg[1:]):
            if y0 - 1 <= qa[1] <= y1 + 1 or y0 - 1 <= qb[1] <= y1 + 1:
                add_line(qa[0], max(min(qa[1], y1), y0), qb[0], max(min(qb[1], y1), y0), 6)
    add_line(x0, 0, x1, 0, 1); add_line(0, y0, 0, y1, 1)
    for a in asym:
        if a[0] == 'v': add_line(_f(a[1]), y0, _f(a[1]), y1, 2)
        elif a[0] == 'h': add_line(x0, _f(a[1]), x1, _f(a[1]), 2)
        elif a[0] == 'o': add_line(x0, _f(a[1]) * x0 + _f(a[2]), x1, _f(a[1]) * x1 + _f(a[2]), 2)
    for p in pts:
        px, py = _f(p[0]), _f(p[1])
        if abs(px) > 1e-9 and abs(py) > 1e-9:
            add_line(px, 0, px, py, 0.3); add_line(px, py, 0, py, 0.3)
    for p in list(pts) + list(marks) + ([center] if center is not None else []):
        obs.append((_f(p[0]) * xu, _f(p[1]) * yu, 8))
    placed = []
    W0, W1, H0, H1 = x0 * xu, x1 * xu, y0 * yu, y1 * yu
    report = []
    def score(cx, cy, w, h, ang=0.0):
        sc = 0.0
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for (ox, oy, wg) in obs:
            mg = 0.08 if wg >= 6 else 0.03   # giu khoang cach rong hon voi duong cong
            rx, ry = (ox - cx) * ca + (oy - cy) * sa, -(ox - cx) * sa + (oy - cy) * ca   # toa do trong khung nhan (da xoay)
            if abs(rx) < w / 2 + mg and abs(ry) < h / 2 + mg: sc += wg
        if ang:   # so voi nhan khac: dung hop bao truc toa do cua nhan xoay
            w, h = abs(w * ca) + abs(h * sa), abs(w * sa) + abs(h * ca)
        for (px_, py_, pw, ph) in placed:
            ox = max(0, min(cx + w / 2, px_ + pw / 2) - max(cx - w / 2, px_ - pw / 2))
            oy = max(0, min(cy + h / 2, py_ + ph / 2) - max(cy - h / 2, py_ - ph / 2))
            if ox * oy > 0: sc += 200 + 2000 * ox * oy
        if cx - w / 2 < W0 - 0.3 or cx + w / 2 > W1 + 0.5 or cy - h / 2 < H0 - 0.4 or cy + h / 2 > H1 + 0.5: sc += 40
        return sc
    for lab in labels:
        t, ux, uy, cands, col, w, h = lab[:7]; ang = lab[7] if len(lab) > 7 else 0.0
        if not cands: continue
        if col in ('', 'tx', 'ty'):   # nhan tick / O / I: them vong ung vien xa dan (phat nhe theo khoang cach)
            cands = list(cands) + [((r_ + w / 2) * math.cos(math.radians(ang)), (r_ + h / 2) * math.sin(math.radians(ang)))
                                   for r_ in (0.2, 0.35) for ang in range(0, 360, 30)]
        best = None
        for k, (dx, dy) in enumerate(cands):
            cx, cy = ux * xu + dx, uy * yu + dy
            # nhan tick khong duoc troi xa khoi vach cua no / sang phia ben kia truc (de doc nham)
            if col == 'tx' and (abs(dx) > w / 2 + 0.12 or (abs(ux) > 1e-9 and cx * ux < 0 and abs(cx) > 0.02) or abs(dy) > h / 2 + 0.5): continue
            if col == 'ty' and (abs(dy) > h / 2 + 0.1 or (abs(uy) > 1e-9 and cy * uy < 0 and abs(cy) > 0.02) or abs(dx) > w / 2 + 0.5): continue
            sc = score(cx, cy, w, h, ang) + (0.5 * k if (k < 8 or ang) else 2 + 6 * math.hypot(dx, dy)) * (0.1 if ang else 1)
            if best is None or sc < best[0]: best = (sc, cx, cy)
        sc, cx, cy = best
        if ang:
            ca, sa = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
            placed.append((cx, cy, w * ca + h * sa, w * sa + h * ca))
        else:
            placed.append((cx, cy, w, h))
        if sc >= 6: report.append((t, round(sc, 1)))
        o.append(r'\node[inner sep=0pt,font=\footnotesize%s%s] at (%.4f,%.4f) {%s};' % ((',text=' + col) if col not in ('', 'tx', 'ty') else '',
                 (',rotate=%.2f' % ang) if ang else '', cx / xu, cy / yu, t))
    REPORTS.append(report)
    o.append(r'\end{tikzpicture}')
    return '\n'.join(o)


# =====================================================================================
# [4B v4] graph_src: VE LAI BAM SAT HINH GOC — chi dung cac so/diem/duong giong co tren hinh goc
# (nguoi dung 2026-10-18: "giu nguyen ban so tu hinh goc, chi cau truc giao dien cho de nhin hon;
#  y tac gia la hoc sinh can cu vao hinh de doc toa do").
#   xt / yt      : vach CO ghi so, [(gia_tri, 'nhan LaTeX')] hoac [gia_tri] (nhan tu dong)
#   xminor/ymin. : vach KHONG ghi so (vd. thang so nguyen tren hinh goc)
#   dots         : diem cham
#   guides       : duong giong net dut: ('xy', x, y) toi hai truc | ('x', x, y) xuong truc Ox | ('y', x, y) sang truc Oy
#   dsegs / segs : doan net dut / net lien bat ky
#   asym         : ('v', a[, nhan]) ('h', b[, nhan]) ('o', m, c[, nhan]) — nhan None = hinh goc khong ghi phuong trinh
#   labels       : nhan tu do [(x, y, 'chu')] vd. I; origin: 'O' | '0' | None
# Nhan duoc dat bang bo xep tranh va cham; nhan phuong trinh dat song song voi duong.
# =====================================================================================
def _box_est(t):
    import re as _re
    core = t.strip('$').replace(' ', '')
    if '\\frac' in core:
        nm = _re.findall(r'\{([^{}]*)\}', core.split('\\frac', 1)[1])
        pre = core.split('\\frac', 1)[0]
        return 0.17 * max(len(q) for q in nm[:2]) + 0.17 * len(pre) + 0.12, 0.50
    n = len(_re.sub(r'\\[a-zA-Z]+|[{}]', 'v', core))
    ops = sum(core.count(c) for c in '=+') + core.count('-') * 0.5
    return 0.17 * n + 0.2 * ops + 0.1, 0.32


def _graph_src_once(f, xr, yr, xt=(), yt=(), xminor=(), yminor=(), dots=(), guides=(), dsegs=(), segs=(), asym=(),
              labels=(), origin='O', width=6.5, maxh=8.5, color='blue!70!black', top=False, samples=600, font=r'\footnotesize',
              xdom=None, xlab='$x$', ylab='$y$', yscale=None):   # [5B] xdom=(a,b): chi ve duong cong tren [a,b]; xlab/ylab: ten truc; yscale: ti le y/x (don vi) ep tay
    f = sp.sympify(f); fn = sp.lambdify(X, f, 'math')
    x0, x1 = xr; y0, y1 = yr
    poles = [_f(a[1]) for a in asym if a[0] == 'v']
    xu = width / (x1 - x0)
    yu = (yscale * xu) if yscale else (xu if (y1 - y0) * xu <= maxh else maxh / (y1 - y0))
    # --- duong cong
    branches, cur = [], []
    _xs = [x0 + (x1 - x0) * i / samples for i in range(samples + 1)]
    if xdom is not None:   # [5B] gioi han mien ve, them dung hai dau mut
        _lo, _hi = max(_f(xdom[0]), x0), min(_f(xdom[1]), x1)
        _xs = sorted(set([v for v in _xs if _lo <= v <= _hi] + [_lo, _hi]))
    for xv in _xs:
        if any(abs(xv - p) < 1e-9 for p in poles) or (cur and any(cur[-1][0] < p < xv for p in poles)):
            if cur: branches.append(cur); cur = []
            if any(abs(xv - p) < 1e-9 for p in poles): continue
        try: yv = fn(xv)
        except (ZeroDivisionError, ValueError):
            if cur: branches.append(cur); cur = []
            continue
        cur.append((xv, yv))
    if cur: branches.append(cur)
    pad = (y1 - y0) * 0.25; out = []
    for br in branches:
        seg = []
        for (xv, yv) in br:
            cl = max(min(yv, y1 + pad), y0 - pad)
            if y0 - pad <= yv <= y1 + pad: seg.append((xv, yv))
            else:
                if seg: seg.append((xv, cl)); out.append(seg); seg = []
                else: seg = [(xv, cl)]
        if len(seg) > 1: out.append(seg)
    norm = lambda L: [(v if isinstance(v, tuple) else (v, None)) for v in L]
    xt = [(_f(v), l if l is not None else _lab(v)) for v, l in norm(xt)]
    yt = [(_f(v), l if l is not None else _lab(v)) for v, l in norm(yt)]
    o = [r'\begin{tikzpicture}[x=%.4fcm,y=%.4fcm,>=Stealth,font=%s%s]' % (xu, yu, font, ',baseline=(current bounding box.north)' if top else ''),
         r'\begin{scope}', r'\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, y0, x1, y1)]
    AC = {'v': 'red!70!black', 'h': 'green!45!black', 'o': 'green!45!black'}
    alines = []   # (x_a, y_a, x_b, y_b) trong don vi do thi
    for a in asym:
        if a[0] == 'v':
            alines.append((_f(a[1]), y0, _f(a[1]), y1))
            if abs(_f(a[1])) > 1e-9: o.append(r'\draw[%s,dashed] (%.4f,%.3f)--(%.4f,%.3f);' % (AC['v'], _f(a[1]), y0, _f(a[1]), y1))
        elif a[0] == 'h':
            alines.append((x0, _f(a[1]), x1, _f(a[1])))
            if abs(_f(a[1])) > 1e-9: o.append(r'\draw[%s,dashed] (%.3f,%.4f)--(%.3f,%.4f);' % (AC['h'], x0, _f(a[1]), x1, _f(a[1])))
        else:
            m, c = _f(a[1]), _f(a[2]); alines.append((x0, m * x0 + c, x1, m * x1 + c))
            o.append(r'\draw[%s,dashed] (%.3f,%.4f)--(%.3f,%.4f);' % (AC['o'], x0, m * x0 + c, x1, m * x1 + c))
    glines = []
    for g in guides:
        k, gx, gy = g[0], _f(g[1]), _f(g[2])
        if k in ('xy', 'x'): glines.append((gx, 0, gx, gy))
        if k in ('xy', 'y'): glines.append((gx, gy, 0, gy))
    for (a, b) in dsegs: glines.append((_f(a[0]), _f(a[1]), _f(b[0]), _f(b[1])))
    # [v4] gop cac duong giong chong len nhau (net dut lech pha trong nhu net lien)
    def _merge(ls):
        res = []
        for (xa, ya, xb, yb) in ls:
            hz, vt = abs(ya - yb) < 1e-9, abs(xa - xb) < 1e-9
            done = False
            for i, (pa, qa, pb, qb) in enumerate(res):
                if hz and abs(qa - qb) < 1e-9 and abs(qa - ya) < 1e-9 and min(xa, xb) <= max(pa, pb) + 1e-9 and min(pa, pb) <= max(xa, xb) + 1e-9:
                    lo, hi = min(xa, xb, pa, pb), max(xa, xb, pa, pb); res[i] = (lo, ya, hi, ya); done = True; break
                if vt and abs(pa - pb) < 1e-9 and abs(pa - xa) < 1e-9 and min(ya, yb) <= max(qa, qb) + 1e-9 and min(qa, qb) <= max(ya, yb) + 1e-9:
                    lo, hi = min(ya, yb, qa, qb), max(ya, yb, qa, qb); res[i] = (xa, lo, xa, hi); done = True; break
            if not done: res.append((xa, ya, xb, yb))
        return res
    glines = _merge(_merge(glines))
    for (xa, ya, xb, yb) in glines:
        o.append(r'\draw[densely dashed,gray!80!black] (%.4f,%.4f)--(%.4f,%.4f);' % (xa, ya, xb, yb))
    for (a, b) in segs:
        o.append(r'\draw[black] (%.4f,%.4f)--(%.4f,%.4f);' % (_f(a[0]), _f(a[1]), _f(b[0]), _f(b[1])))
    for sg in out:
        o.append(r'\draw[%s,thick] plot[smooth] coordinates {%s};' % (color, ' '.join('(%.4f,%.4f)' % q for q in sg)))
    o.append(r'\end{scope}')
    o.append(r'\draw[->] (%.3f,0)--(%.3f,0);' % (x0, x1 + 0.3 / xu))   # [opt] ten truc dat bang bo xep nhan (tranh de so)
    o.append(r'\draw[->] (0,%.3f)--(0,%.3f);' % (y0, y1 + 0.3 / yu))
    for v, _ in xt: o.append(r'\draw (%.4f,0) ++(0,-2pt)--++(0,4pt);' % v)
    for v in xminor: o.append(r'\draw (%.4f,0) ++(0,-1.5pt)--++(0,3pt);' % _f(v))
    for v, _ in yt: o.append(r'\draw (0,%.4f) ++(-2pt,0)--++(4pt,0);' % v)
    for v in yminor: o.append(r'\draw (0,%.4f) ++(-1.5pt,0)--++(3pt,0);' % _f(v))
    for p in dots: o.append(r'\fill (%.4f,%.4f) circle (1.4pt);' % (_f(p[0]), _f(p[1])))
    # --- vat can (cm)
    obs = []
    def add_line(xa, ya, xb, yb, wgt):
        L = math.hypot((xb - xa) * xu, (yb - ya) * yu); n = max(2, int(L / 0.04))
        for i in range(n + 1): obs.append(((xa + (xb - xa) * i / n) * xu, (ya + (yb - ya) * i / n) * yu, wgt))
    for sg in out:   # [v4] lay mau deu ~0.04 cm doc duong cong (khong lap diem)
        last = None
        for (qa, qb) in zip(sg, sg[1:]):
            L_ = math.hypot((qb[0] - qa[0]) * xu, (max(min(qb[1], y1), y0) - max(min(qa[1], y1), y0)) * yu)
            n_ = max(1, int(L_ / 0.04))
            for i in range(n_ + 1):
                px = (qa[0] + (qb[0] - qa[0]) * i / n_) * xu
                py = (max(min(qa[1], y1), y0) + (max(min(qb[1], y1), y0) - max(min(qa[1], y1), y0)) * i / n_) * yu
                if last is None or math.hypot(px - last[0], py - last[1]) >= 0.04:
                    obs.append((px, py, 6)); last = (px, py)
    add_line(x0, 0, x1, 0, 1.5); add_line(0, y0, 0, y1, 1.5)
    for L in alines: add_line(*L, 3)
    for L in glines: add_line(*L, 0.6)
    for (a, b) in segs: add_line(_f(a[0]), _f(a[1]), _f(b[0]), _f(b[1]), 3)
    for p in dots: obs.append((_f(p[0]) * xu, _f(p[1]) * yu, 8))
    # --- nhan can dat: (chu, x_cm, y_cm, ung_vien[(dx,dy)], loai, mau, goc)
    # [opt] kich thuoc that cua nhan (labelsize: do bang XeLaTeX, co cache); khong do duoc -> uoc luong cu
    _txts = [t for _, t in xt] + [t for _, t in yt] + [t for (_, _, t) in labels] + [xlab, ylab] + (['$%s$' % origin] if origin else [])
    _txts += ['$%s$' % (a[2] if a[0] in ('v', 'h') else (a[3] if len(a) > 3 else '')) for a in asym if (len(a) > 2 and a[0] in ('v', 'h') and a[2]) or (a[0] == 'o' and len(a) > 3 and a[3])]
    try:
        import labelsize as _LS; _meas = _LS.sizes(_txts, font)
    except Exception:
        _meas = {}
    def _box(t):
        if t in _meas: return _meas[t][0] + 0.04, _meas[t][1] + 0.03
        return _box_est(t)
    L = []
    for v, t in xt:
        w, h = _box(t)
        c = [(0, -0.12 - h / 2), (0, 0.12 + h / 2), (-0.1, -0.12 - h / 2), (0.1, -0.12 - h / 2), (-0.1, 0.12 + h / 2), (0.1, 0.12 + h / 2),
             (w / 2 + 0.07, -0.1 - h / 2), (-w / 2 - 0.07, -0.1 - h / 2), (w / 2 + 0.07, 0.1 + h / 2), (-w / 2 - 0.07, 0.1 + h / 2)]   # canh vach (khi tiem can/duong cong di qua vach)
        L.append((t, v * xu, 0, c, 'tx', '', 0, w, h))
    for v, t in yt:
        w, h = _box(t)
        c = [(-0.12 - w / 2, 0), (0.12 + w / 2, 0), (-0.12 - w / 2, 0.07), (-0.12 - w / 2, -0.07), (0.12 + w / 2, 0.07), (0.12 + w / 2, -0.07),
             (-0.1 - w / 2, h / 2 + 0.05), (-0.1 - w / 2, -h / 2 - 0.05),   # sat tren/duoi vach (khi tiem can ngang di qua vach)
             (-0.1 - w / 2, h / 2 + 0.15), (-0.1 - w / 2, -h / 2 - 0.15), (0.1 + w / 2, h / 2 + 0.15), (0.1 + w / 2, -h / 2 - 0.15)]
        L.append((t, 0, v * yu, c, 'ty', '', 0, w, h))
    d = 0.22
    if origin: L.append(('$%s$' % origin, 0, 0, [(-d, -d), (-d, d), (d, -d), (d, d)], 'pt', '', 0, 0.25, 0.3))
    for (lx, ly, t) in labels:
        w, h = _box(t)
        L.append((t, _f(lx) * xu, _f(ly) * yu, [(d, d), (-d, d), (d, -d), (-d, -d), (0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)], 'pt', '', 0, w, h))
    for a, (xa, ya, xb, yb) in zip(asym, alines):
        lab = a[2] if a[0] in ('v', 'h') and len(a) > 2 else (a[3] if a[0] == 'o' and len(a) > 3 else None)
        side = (a[3] if a[0] in ('v', 'h') and len(a) > 3 else (a[4] if a[0] == 'o' and len(a) > 4 else None))   # [v5] dau mut nhu hinh goc
        if not lab: continue
        t = '$%s$' % lab; w, h = _box(t)
        th = math.atan2((yb - ya) * yu, (xb - xa) * xu)
        if th > math.pi / 2: th -= math.pi
        if th < -math.pi / 2: th += math.pi
        nx, ny = -math.sin(th), math.cos(th); cands = []
        # [v5] nhu SGK: nhan phuong trinh nam o DAU MUT cua duong, sat mep ngoai khung hinh (khong o giua)
        # tinh doan nhin thay cua duong trong khung (cm), roi dat nhan cach dau mut ~ nua be rong nhan
        pts_in = []
        for k in range(0, 401):
            s_ = k / 400; px, py = (xa + (xb - xa) * s_) * xu, (ya + (yb - ya) * s_) * yu
            if y0 * yu <= py <= y1 * yu and x0 * xu <= px <= x1 * xu: pts_in.append((px, py))
        if pts_in:
            (ex0, ey0), (ex1, ey1) = pts_in[0], pts_in[-1]
            Lv = math.hypot(ex1 - ex0, ey1 - ey0); ux_, uy_ = (ex1 - ex0) / max(Lv, 1e-9), (ey1 - ey0) / max(Lv, 1e-9)
            ends = [(ex1, ey1, -1), (ex0, ey0, 1)]   # hai dau mut
            if isinstance(side, tuple):   # vi tri dat tay (toa do do thi) khi hinh qua chat
                cands = [(_f(side[0]) * xu, _f(side[1]) * yu, 0.0)]; ends = []
            if side and not isinstance(side, tuple):   # 'top'/'bottom' (tiem can dung), 'left'/'right' (ngang, xien)
                key = (lambda e: e[1]) if side in ('top', 'bottom') else (lambda e: e[0])
                ends = [max(ends, key=key)] if side in ('top', 'right') else [min(ends, key=key)]
            for (ex, ey, sg) in ends:
                for dd in (0.12, 0.3, 0.5, 0.75, 1.1, 1.5, 2.0, 2.6, 3.2):
                    cxm, cym = ex + sg * ux_ * (w / 2 + dd), ey + sg * uy_ * (w / 2 + dd)
                    for sv in (1, -1):
                        cands.append((cxm + sv * (h / 2 + 0.07) * nx, cym + sv * (h / 2 + 0.07) * ny, dd + (0.15 if ey < ey1 - 1e-9 and sg == 1 else 0)))
        L.append((t, 0, 0, cands, 'as', AC[a[0]], math.degrees(th), w, h))
    # [opt] ten truc: nam trong bo xep nhan (truoc day dat co dinh nen de len so cuoi truc)
    for (t, tipx, tipy, horiz) in ((xlab, x1 * xu + 0.3, 0.0, True), (ylab, 0.0, y1 * yu + 0.3, False)):
        if not t: continue
        w, h = _box(t)
        if horiz:
            c = [(-w / 2, -h / 2 - 0.1), (-w / 2, h / 2 + 0.1), (w / 2 + 0.1, 0), (-w / 2 + 0.15, -h / 2 - 0.35), (-w / 2 + 0.15, h / 2 + 0.35)]
        else:
            c = [(-w / 2 - 0.1, -h / 2), (w / 2 + 0.1, -h / 2), (0, h / 2 + 0.08), (-w / 2 - 0.1, -h / 2 - 0.3), (w / 2 + 0.1, -h / 2 - 0.3)]
        L.append((t, tipx, tipy, c, 'ax', '', 0, w, h))
    placed = []
    W0, W1, H0, H1 = x0 * xu, x1 * xu, y0 * yu, y1 * yu
    report = []
    def score(cx, cy, w, h, ang):
        sc = 0.0; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for (ox, oy, wg) in obs:
            mg = 0.08 if wg >= 6 else 0.03
            rx, ry = (ox - cx) * ca + (oy - cy) * sa, -(ox - cx) * sa + (oy - cy) * ca
            if abs(rx) < w / 2 + mg and abs(ry) < h / 2 + mg: sc += wg
        bw, bh = abs(w * ca) + abs(h * sa), abs(w * sa) + abs(h * ca)
        for (px_, py_, pw, ph) in placed:
            if ang:   # [v5] nhan xoay: kiem tra luoi diem cua hop da dat co roi vao hinh chu nhat xoay khong
                hit = 0
                for gx in (-0.5, -0.25, 0, 0.25, 0.5):
                    for gy in (-0.5, 0, 0.5):
                        qx, qy = px_ + gx * pw - cx, py_ + gy * ph - cy
                        if abs(qx * ca + qy * sa) < w / 2 and abs(-qx * sa + qy * ca) < h / 2: hit += 1
                if hit: sc += 200 + 40 * hit
                continue
            ox_ = max(0, min(cx + bw / 2, px_ + pw / 2) - max(cx - bw / 2, px_ - pw / 2))
            oy_ = max(0, min(cy + bh / 2, py_ + ph / 2) - max(cy - bh / 2, py_ - ph / 2))
            if ox_ * oy_ > 0: sc += 200 + 2000 * ox_ * oy_
        if cx - bw / 2 < W0 - 0.35 or cx + bw / 2 > W1 + 0.5 or cy - bh / 2 < H0 - 0.45 or cy + bh / 2 > H1 + 0.5: sc += 40
        return sc
    meta = []   # [opt] (chu, loai, cx, cy, w, h, goc) — de kiem tra de nhan sau khi xep
    for (t, ax, ay, cands, kind, col, ang, w, h) in L:
        if not cands: continue
        if kind == 'pt':   # [v4] nhan so tren truc: chi duoi/tren (Ox) hoac trai/phai (Oy), khong troi cheo
            cands = list(cands) + [((r_ + w / 2) * math.cos(math.radians(g_)), (r_ + h / 2) * math.sin(math.radians(g_)))
                                   for r_ in (0.2, 0.35) for g_ in range(0, 360, 30)]
        best = None; nb = 8
        for k, cand in enumerate(cands):
            dx, dy = cand[0], cand[1]; extra = cand[2] if len(cand) > 2 else 0.0
            cx, cy = ax + dx, ay + dy
            if kind == 'tx' and (abs(dx) > w / 2 + 0.12 + 0.01 or (abs(ax) > 1e-9 and cx * ax < 0 and abs(cx) > 0.02) or abs(dy) > h / 2 + 0.5): continue
            if kind == 'ty' and (abs(dy) > h / 2 + 0.16 or (abs(ay) > 1e-9 and cy * ay < 0 and abs(cy) > 0.02) or abs(dx) > w / 2 + 0.5): continue
            pen = 4 * extra if kind == 'as' else (0.6 * k if kind == 'ax' else (0.5 * k if k < nb else 2 + 6 * math.hypot(dx, dy)))   # nhan tiem can: cang sat dau mut cang tot
            sc = score(cx, cy, w, h, ang) + pen
            if best is None or sc < best[0]: best = (sc, cx, cy)
        sc, cx, cy = best
        ca, sa = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
        placed.append((cx, cy, w * ca + h * sa, w * sa + h * ca))
        meta.append((t, kind, cx, cy, w, h, ang))
        if sc >= 6: report.append((t, round(sc, 1)))
        o.append(r'\node[inner sep=0pt%s%s] at (%.4f,%.4f) {%s};' % ((',text=' + col) if col else '', (',rotate=%.2f' % ang) if ang else '', cx / xu, cy / yu, t))
    REPORTS.append(report)
    o.append(r'\end{tikzpicture}')
    return '\n'.join(o), _layout_issues(meta, obs, xu, yu)


# =====================================================================================
# [2026-10-19 opt] Kiem tra sau khi ve: de nhan + so lieu. graph_src tra ve Tikz (chuoi TikZ) co thuoc tinh .issues
# (fix_source gom vao QA/FIG_CHECK.md va chan dong goi neu con LOI).
# =====================================================================================
class Tikz(str):
    """Chuoi TikZ kem danh sach muc kiem tra (.issues). Dung nhu chuoi binh thuong."""
    issues = ()


def _layout_issues(meta, obs, xu, yu):
    iss = []
    def box(m):
        t, k, cx, cy, w, h, ang = m
        ca, sa = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang)))
        return cx, cy, w * ca + h * sa, w * sa + h * ca
    for i in range(len(meta)):
        for j in range(i + 1, len(meta)):
            a, b = box(meta[i]), box(meta[j])
            ox = min(a[0] + a[2] / 2, b[0] + b[2] / 2) - max(a[0] - a[2] / 2, b[0] - b[2] / 2)
            oy = min(a[1] + a[3] / 2, b[1] + b[3] / 2) - max(a[1] - a[3] / 2, b[1] - b[3] / 2)
            if ox > 0.02 and oy > 0.02:
                iss.append({'level': 'LỖI', 'code': 'overlap', 'msg': f'nhãn "{meta[i][0]}" đè nhãn "{meta[j][0]}"'})
    for m in meta:
        t, k, cx, cy, w, h, ang = m
        if ang: continue
        hit = sum(1 for (ox, oy, wg) in obs if wg >= 6 and abs(ox - cx) < w / 2 - 0.01 and abs(oy - cy) < h / 2 - 0.01)
        if hit: iss.append({'level': 'LỖI', 'code': 'on_curve', 'msg': f'nhãn "{t}" đè lên đường cong'})
    tx = [m for m in meta if m[1] == 'tx']
    if len(tx) >= 3:
        up = [m for m in tx if m[3] > 0]; dn = [m for m in tx if m[3] <= 0]
        minor = up if 0 < len(up) < len(dn) else (dn if 0 < len(dn) < len(up) else [])
        if minor:
            iss.append({'level': 'CẢNH BÁO', 'code': 'tick_flipped',
                        'msg': 'nhãn vạch x ' + ', '.join(f'"{m[0]}"' for m in minor) + ' phải đặt khác phía trục (chật chỗ) — cân nhắc tăng width'})
    return iss


def graph_src(f, xr, yr, xt=(), yt=(), xminor=(), yminor=(), dots=(), guides=(), dsegs=(), segs=(), asym=(),
              labels=(), origin='O', width=6.5, maxh=8.5, color='blue!70!black', top=False, samples=600, font=r'\footnotesize',
              xdom=None, xlab='$x$', ylab='$y$', yscale=None, xmul=1, ymul=1, offcurve=(), check=True, autofix=True):
    """Ve lai do thi bam sat hinh goc (xem chu thich [4B v4] o tren) + kiem tra tu dong:
    - de nhan (do kich thuoc that bang XeLaTeX): nhan de nhan, nhan de duong cong, ten truc de so;
      autofix: con LOI bo cuc -> noi rong hinh 15% (toi da 2 lan), giu ban it loi nhat.
    - so lieu (verify_fig.check_graph): nhan vach = gia tri (x xmul, y ymul khi truc ghi theo don vi nghin/tram...),
      diem cham / diem gióng / nhan toa do '(a; b)' nam tren do thi, tiem can dung.
    Tra ve Tikz (chuoi) co .issues."""
    kw = dict(xt=xt, yt=yt, xminor=xminor, yminor=yminor, dots=dots, guides=guides, dsegs=dsegs, segs=segs, asym=asym,
              labels=labels, origin=origin, color=color, top=top, samples=samples, font=font, xdom=xdom, xlab=xlab, ylab=ylab, yscale=yscale)
    best = None
    for k in range(3 if autofix else 1):
        sc = 1.15 ** k
        tex, lay = _graph_src_once(f, xr, yr, width=width * sc, maxh=maxh * sc, **kw)
        nerr = sum(1 for i in lay if i['level'] == 'LỖI')
        if best is None or nerr < best[0]: best = (nerr, tex, lay, sc)
        if nerr == 0: break
    nerr, tex, lay, sc = best
    iss = list(lay)
    if sc > 1: iss.append({'level': 'GHI CHÚ', 'code': 'autofix_width', 'msg': f'tự nới rộng hình ×{sc:.2f} để tránh đè nhãn'})
    if check:
        import verify_fig
        norm = lambda L: [(v if isinstance(v, tuple) else (v, None)) for v in L]
        xt_ = [(v, l if l is not None else _lab(v)) for v, l in norm(xt)]
        yt_ = [(v, l if l is not None else _lab(v)) for v, l in norm(yt)]
        try:
            iss += verify_fig.check_graph(f, xr, yr, xt_, yt_, dots, guides, labels, asym, xmul=xmul, ymul=ymul, offcurve=offcurve)
        except Exception as e:
            iss.append({'level': 'CẢNH BÁO', 'code': 'check_failed', 'msg': f'không kiểm tra được số liệu: {e}'})
    out = Tikz(tex); out.issues = iss
    return out
