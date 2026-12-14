"""[06l] Hình UD1B vẽ lại theo KIỂU SGK (sgk_tikz.py, QUY_TAC G19). Chạy (qua figflow loại sgk): python3 sgk_UD1B.py GOI FIGnnn
Nội dung theo hình gốc: hàm/dáng đường, miền tô, vạch chia, số, nhãn, nét liền/đứt. Kiểu vẽ = bộ chuẩn chung `mdb …` (mathdb.sty).
Đồ thị có công thức: vẽ từ HÀM; O và đơn vị đo trên ảnh gốc bằng Src.fit (chỉ để khai H.khop cho cautruc so cấu trúc).
Hình phác (không công thức): bám nét gốc (Src.trace + tay.tron) rồi đổi sang tọa độ hình bằng K.tu_anh."""
import sys, pathlib, math
_H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_H))
for _p in sorted((_H.parent / 'tools').glob('mathdb_tools_*')): sys.path.insert(0, str(_p))
import numpy as np
import sgk_tikz as K
import tay
from ud_lib import Src
from scipy.ndimage import maximum_filter
pkg = pathlib.Path(sys.argv[1]); F = sys.argv[2]
S = Src(pkg / 'media' / 'fig' / f'{F}.png')
PI = math.pi


def thick(S0):   # bản mực chỉ giữ nét đậm (bỏ gạch sọc mảnh) để bám đường
    S1 = Src.__new__(Src); S1.__dict__.update(S0.__dict__); S1.L = maximum_filter(S0.L, size=3); return S1


def moi(m, xL, xR, yB, yT, rong, phac=False, **kw):
    """khung trục theo ảnh gốc: m = (ox, oy, ux, uy) px; xL..xR, yB..yT = đầu trục (px); rong = bề rộng hình (cm).
    Giữ tỉ lệ hai trục như gốc (đơn vị y = đơn vị x × uy/ux) để dáng đường giống gốc."""
    ox, oy, ux, uy = m
    x = ((xL - ox) / ux, (xR - ox) / ux); y = ((oy - yB) / uy, (oy - yT) / uy)
    u = rong / (x[1] - x[0])
    H = K.Hinh(x=x, y=y, don_vi=(u, u * uy / ux), **kw); H.khop((ox, oy), ux, uy, vach=not phac); return H


def yat(C, x):
    """tung độ của đường C (theo x tăng) tại x; ngoài hai đầu thì kéo dài theo tiếp tuyến cuối (không gãy góc)"""
    if x < C[0][0] or x > C[-1][0]:
        (xa, ya), (xb, yb) = (C[0], C[min(3, len(C) - 1)]) if x < C[0][0] else (C[max(-4, -len(C))], C[-1])
        return ya + (yb - ya) * (x - xa) / ((xb - xa) or 1e-9)
    return float(np.interp(x, [p[0] for p in C], [p[1] for p in C]))


def doan_x(C, a, b):
    """đoạn của đường C (theo x tăng) trên [a; b], hai đầu nội suy"""
    e = 0.004 * (b - a) if b > a else 0
    return [(a, yat(C, a))] + [p for p in C if a + e < p[0] < b - e] + [(b, yat(C, b))]


# ---------------------------------------------------------------- đồ thị có công thức
if F == 'FIG003':   # Ví dụ 1: y = x^2 - 4, trục hoành, x = 0, x = 3
    f = lambda x: x * x - 4
    ox, oy, ux, uy, e = S.fit([(f, 0, 3)], (112, 355, 60, 59.8), free=(0, 1, 1, 1))
    H = moi((ox, oy, ux, uy), 12, 406, 618, 12, 4.4, goc_vi_tri='above left')
    H.to(K.ham(f, 0, 3), 0, 'xam')
    H.duong(K.ham(f, 0, 3.0))
    H.doc(3, 0, 5); H.ngang(5, 0, 3, 'phu'); H.doc(0, 0, -4)
    H.vach_x([-1, 1, 2, 3, 4], nhan={1: None, 2: None}); H.nhan(1, 0, '$1$', 'above'); H.nhan(2, 0, '$2$', 'below right')
    H.vach_y([-4, -3, -2, -1, 1, 2, 3, 4, 5])
    assert abs(f(2)) < 1e-12 and abs(f(3) - 5) < 1e-12 and f(0) == -4

if F == 'FIG004':   # Ví dụ 5: y = x^2 + x - 2 cắt Ox tại -2 và 1
    f = lambda x: x * x + x - 2
    ox, oy, ux, uy, e = S.fit([(f, -2.8, 1.8)], (303, 420, 88.3, 88.3), free=(0, 0, 1, 1))
    H = moi((ox, oy, ux, uy), 35, 539, 713, 26, 5.0, goc_vi_tri='above left')
    xa = -2.85; xb = 1.85
    H.to(K.ham(f, -2, 1), 0, 'xam')
    H.duong(K.ham(f, xa, xb))
    H.diem(-2, 0); H.diem(1, 0)
    H.nhan(-2, 0, '$-2$', 'below left'); H.nhan(1, 0, '$1$', 'below right')
    assert abs(f(-2)) < 1e-12 and abs(f(1)) < 1e-12

if F == 'FIG007':   # Ví dụ 10: y = x^3 - 1, x = 2, Ox, Oy
    f = lambda x: x ** 3 - 1
    ox, oy, ux, uy, e = S.fit([(f, -0.6, 2.05)], (106, 460, 65, 55), free=(0, 0, 1, 1))
    H = moi((ox, oy, ux, uy), 30, 303, 533, 9, 3.4, goc_vi_tri='above left')
    ytop = (oy - 10) / uy; xe = (ytop + 1) ** (1 / 3); yb = (oy - 531) / uy; xs = (yb + 1) ** (1 / 3) if yb > -1 else -((-yb - 1) ** (1 / 3))
    H.to(K.ham(f, 1, 2), 0, 'soc'); H.to([(0, 0)] + K.ham(f, 0, 1), 0, 'soc')
    H.duong(K.ham(f, max(xs, -0.65), xe))
    H.doc(2, (oy - 533) / uy, ytop); H.ngang(7, 0, 2, 'phu')
    H.nhan(1, 0, '$1$', 'below right'); H.nhan(2, 0, '$2$', 'below right')      # gốc không có vạch chia: chỉ ghi số
    H.nhan(0, 7, '$7$', 'left'); H.nhan(0, -1, '$-1$', 'above left')
    assert f(1) == 0 and f(2) == 7 and f(0) == -1

if F == 'FIG008':   # Ví dụ 11: y = x^2 - 2x - 1 và y = -x^2 + 3, giao tại x = -1, x = 2
    A = lambda x: x * x - 2 * x - 1; B = lambda x: -x * x + 3
    ox, oy, ux, uy, e = S.fit([(A, -1.4, 3.0), (B, -2.0, 2.3)], (195.5, 177.5, 60, 44), free=(0, 0, 1, 1))
    H = moi((ox, oy, ux, uy), 11, 440, 295, 2, 6.4, goc=None)
    yt = (oy - 29) / uy
    H.to(K.ham(B, -1, 2), K.ham(A, -1, 2), 'soc')
    H.duong([p for p in K.ham(A, -1.4, 3.0) if p[1] < yt])
    H.duong(K.ham(B, -2.0, 2.3), 'dothi2')
    H.doc(-1, 0, 2, 'phu'); H.doc(2, 0, -1, 'phu')
    H.nhan(-1, 0, '$-1$', 'below left'); H.nhan(2, 0, '$2$', 'above right'); H.nhan(0, 0, '$O$', 'below right', nen=True)   # gốc: O nằm trong miền gạch
    H.nhan(3.0, A(3.0), '$y=x^{2}-2x-1$', 'right'); H.nhan(2.3, B(2.3), '$y=-x^{2}+3$', 'right')
    assert A(-1) == B(-1) == 2 and A(2) == B(2) == -1

if F == 'FIG009':   # Ví dụ 14: y = sin x, y = cos x, x = π/4, x = π
    ox, oy, ux, uy, e = S.fit([(math.sin, -1, 7), (math.cos, -1, 7)], (30, 62, 28.3, 20.7), free=(0, 0, 1, 1))
    H = moi((ox, oy, ux, uy), 0, 210, 110, 2, 7.3, goc_vi_tri='below right')
    X0, X1 = PI / 4, PI
    xr = (210 - ox) / ux - 0.15
    H.to(K.ham(math.sin, X0, X1), K.ham(math.cos, X0, X1), 'xam')
    H.duong(K.ham(math.cos, -1.0, xr), 'dothi2'); H.duong(K.ham(math.sin, -1.0, xr))
    H.doc(X0, (oy - 108) / uy, (oy - 10) / uy); H.doc(X1, (oy - 108) / uy, (oy - 9) / uy)
    H.vach_x([-1, 1, 2, 3, 4, 5, 6], nhan={v: None for v in range(-1, 8)}); H.vach_y([-2, -1, 1, 2], nhan={v: None for v in (-2, -1, 1, 2)})
    H.nhan(1.95, 1.0, '$y=\\sin x$', 'above'); H.nhan(6.0, 1.0, '$y=\\cos x$', 'above')
    H.nhan(X0, (oy - 108) / uy, '$x=\\dfrac{\\pi}{4}$', 'below'); H.nhan(X1, (oy - 108) / uy, '$x=\\pi$', 'below')
    assert abs(math.sin(X0) - math.cos(X0)) < 1e-12 and abs(math.sin(X1)) < 1e-12

if F == 'FIG010':   # Ví dụ 15: y = e^x, y = x, x = 0, x = 1
    ox, oy, ux, uy, e = S.fit([(math.exp, -1.6, 1.1), (lambda x: x, -1.6, 2.2)], (53, 78, 34.7, 25.6), free=(0, 0, 1, 1))
    H = moi((ox, oy, ux, uy), 0, 137, 124, 4, 5.4, goc_vi_tri='below right')
    yt = (oy - 3) / uy
    H.to(K.ham(math.exp, 0, 1), [(0, 0), (1, 1)], 'xam')
    H.duong([p for p in K.ham(math.exp, -1.53, 1.2) if p[1] < yt])
    H.duong([(-1.5, -1.5), ((136 - ox) / ux, (136 - ox) / ux)], 'dothi2')
    H.doc(1, (oy - 117) / uy, yt)
    H.vach_x([-1, 1, 2], nhan={-1: None, 1: None, 2: None}); H.vach_y([-1, 1, 2], nhan={-1: None, 1: None, 2: None})
    H.nhan(-0.55, math.exp(-0.55), '$y=e^{x}$', 'above left'); H.nhan(-1.0, -1.0, '$y=x$', 'below right', xa=2)
    H.nhan(0, (oy - 117) / uy, '$x=0$', 'below left'); H.nhan(1, (oy - 117) / uy, '$x=1$', 'below right')
    assert abs(math.exp(0) - 1) < 1e-12 and math.exp(1) > 1

if F == 'FIG011':   # Ví dụ 16: y = -x^3 + 3x, y = -2x^2, x = -1, x = 0
    f = lambda x: -x ** 3 + 3 * x; g = lambda x: -2 * x * x
    ox, oy, ux, uy, e = S.fit([(f, -2.2, 2.0), (g, -1.3, 1.3)], (94, 132.5, 37, 37), free=(0, 0, 1, 1))
    H = moi((ox, oy, ux, uy), 3, 189, 290, 0, 5.2, goc_vi_tri='above left')
    yt, yb = (oy - 12) / uy, (oy - 281) / uy
    H.to(K.ham(f, -1, 0), K.ham(g, -1, 0), 'xam')
    H.duong([p for p in K.ham(f, -2.12, 2.2, 300) if yb < p[1] < yt])
    H.duong([p for p in K.ham(g, -1.42, 1.42) if p[1] > (oy - 277) / uy], 'dothi2')
    H.doc(-1, (oy - 285) / uy, (oy - 10) / uy)
    H.vach_x([-2, 1, 2], nhan={-2: None, 1: None, 2: None}); H.vach_y([-4, -3, -2, -1, 1, 2, 3, 4], nhan={v: None for v in range(-4, 5)})
    H.nhan(-1, 0, '$-1$', 'above left')
    H.nhan(1.55, f(1.55), '$y=-x^{3}+3x$', 'above right', xa=1); H.nhan(1.42, (oy - 277) / uy, '$y=-2x^{2}$', 'below')
    H.nhan(0, yb + 0.25, '$x=0$', 'above right', xa=1); H.nhan(-1, (oy - 285) / uy, '$x=-1$', 'below')
    assert f(-1) == -2 and g(-1) == -2 and f(0) == g(0) == 0

if F == 'FIG017':   # Bài 4.14: y = 5x - x^2 và y = x, giao (0;0), (4;4)
    f = lambda x: 5 * x - x * x; g = lambda x: x
    ox, oy, ux, uy, e = S.fit([(f, -0.1, 5.1), (g, -1.0, 5.0)], (41.5, 241.5, 33, 31), free=(1, 1, 1, 1))
    H = moi((ox, oy, ux, uy), 7, 274, 270, 11, 4.8, goc_vi_tri='above left')
    xr = (272 - ox) / ux
    H.to(K.ham(f, 0, 4), [(0, 0), (4, 4)], 'xam')
    H.duong(K.ham(f, -0.12, 5.12)); H.duong([(-1.05, -1.05), (xr, xr)], 'dothi2')
    H.diem(4, 4); H.nhan(4, 4, '$(4;4)$', 'right', xa=1)
    H.nhan(2.5, f(2.5), '$y=5x-x^{2}$', 'above')
    H.N.append(f'\\node[rotate={math.degrees(math.atan(uy / ux)):.0f},above=1.5pt] at ({xr - 0.55:.4f},{xr - 0.55:.4f}) {{$y=x$}};')
    assert f(4) == g(4) == 4 and f(0) == g(0) == 0

if F == 'FIG018':   # Bài 4.14a: y = x^3 - 3x^2, hình tô trên [0;3]
    f = lambda x: x ** 3 - 3 * x * x
    ox, oy, ux, uy, e = S.fit([(f, -1.0, 3.3)], (275.5, 228.5, 57.3, 45.7), free=(0, 0, 1, 1))
    H = moi((ox, oy, ux, uy), 0, 559, 455, 1, 7.6, goc_vi_tri='above right')
    yt, yb = (oy - 2) / uy, (oy - 453) / uy
    H.to(K.ham(f, 0, 3), 0, 'soc')
    H.duong([p for p in K.ham(f, -1.08, 3.6) if yb < p[1] < yt])
    H.vach_x([-4, -3, -2, -1, 1, 2, 3, 4], nhan={1: None, 2: None, 3: None}); H.nhan(3, 0, '$3$', 'above right')
    for v in (1, 2): H.nhan(v, 0, f'${v}$', 'below', xa=1.4, nen=True)   # như gốc: số dưới trục, trong miền gạch
    H.vach_y([-4, -3, -2, -1, 1, 2, 3, 4], nhan={-1: None}); H.nhan(0, -1, '$-1$', 'below right', xa=0.5)
    H.nhan(3.12, 3.0, '$y=f(x)$', 'left', xa=2)
    assert f(0) == 0 and f(2) == -4 and f(3) == 0

if F == 'FIG015':   # Vận dụng 1.2: y = (1/5) e^{-x/5}, vùng dưới đồ thị trên [5;10]; gốc chỉ có trục hoành
    f = lambda x: 0.2 * math.exp(-x / 5)
    ox, oy, ux, uy, e = S.fit([(f, 0.05, 13)], (-4.5, 504, 123.8, 2405), free=(0, 0, 0, 1))
    H = moi((ox, oy, ux, uy), 0, 1628, 504, 0, 15.0, truc=('', ''), goc=None, ve_truc=(True, False))
    H.x0 = (1 - ox) / ux
    H.to(K.ham(f, 5, 10), 0, 'xam')
    H.duong(K.ham(f, (2 - ox) / ux, (1626 - ox) / ux), 'dothi2'); H.duong(K.ham(f, 5, 10))
    H.doc(5, 0, f(5)); H.doc(10, 0, f(10))
    H.vach_x(list(range(1, 14)), nhan={5: None, 10: None})
    for v in (5, 10):
        H.L.append(f'\\fill ({v},0) ++(-3pt,-2.6pt) -- ++(6pt,0) -- ++(-3pt,5.2pt) -- cycle;'); H.nhan(v, 0, f'${v}$', 'below', xa=2.6)
    assert abs(f(5) - 0.2 / math.e) < 1e-12 and abs(f(10) - 0.2 / math.e ** 2) < 1e-12

# ---------------------------------------------------------------- hình phác (bám nét gốc)
if F == 'FIG001':   # Lý thuyết: y = f(x) phác tay trên [a; b], cắt Ox tại c1, c2, c3; hệ (H) và khung công thức
    g = [(124, 90), (132, 98), (145, 128), (158, 172), (169, 225), (179, 268), (188, 294), (197, 308), (210, 320), (225, 326), (245, 323), (265, 315),
         (282, 302), (298, 272), (315, 222), (335, 172), (355, 148), (372, 152), (385, 172), (395, 210), (401, 252), (406, 290), (411, 312), (420, 342),
         (430, 364), (440, 374)]
    C = tay.tron(thick(S).trace(g, w=7), lech=2.0)
    O, u = (65, 303), 50.0
    H = moi((O[0], O[1], u, u), 25, 545, 386, 26, 4.7, phac=True)
    P = K.tu_anh(C, O, u)
    xa, xb = (122 - O[0]) / u, (443 - O[0]) / u
    P = doan_x(P, xa, xb)
    cs = K.giao_ox(P)
    H.to_poly([(xa, 0)] + P + [(xb, 0)], 'soc')
    H.duong(P); H.doc(xa, 0, P[0][1], 'dothi'); H.doc(xb, 0, P[-1][1], 'dothi')
    H.nhan(xa, 0, '$a$', 'below left'); H.nhan(cs[0], 0, '$c_1$', 'below left'); H.nhan(cs[1], 0, '$c_2$', 'below right')
    H.nhan(cs[2], 0, '$c_3$', 'below left'); H.nhan(xb, 0, '$b$', 'below right')
    H.nhan((376 - O[0]) / u, (O[1] - 117) / u, '$y=f(x)$', 'above')
    H.N.append(f'\\node[anchor=west] at ({(640 - O[0]) / u:.3f},{(O[1] - 252) / u:.3f}) {{$(H)\\left\\{{\\renewcommand{{\\arraystretch}}{{1.25}}\\begin{{array}}{{l}}y=f(x)\\\\ y=0\\\\ x=a\\\\ x=b\\end{{array}}\\right.$}};')
    H.N.append(f'\\node[mdb khung,anchor=west] at ({(1010 - O[0]) / u:.3f},{(O[1] - 220) / u:.3f}) {{$\\displaystyle S=\\int_{{a}}^{{b}}\\left|f(x)\\right|\\mathrm{{d}}x$}};')
    assert len(cs) == 3, cs

if F == 'FIG002':   # Lý thuyết: (C1), (C2) cắt nhau tại c1, c2; gạch sọc các miền giữa hai đường trên [a; b]
    St = thick(S)
    g1 = [(77, 48), (92, 76), (108, 104), (125, 132), (143, 157), (160, 177), (175, 192), (190, 202), (205, 203), (225, 198), (250, 185), (270, 173), (285, 163), (300, 148)]
    g2 = [(77, 125), (92, 115), (108, 105), (125, 98), (145, 94), (165, 96), (185, 104), (205, 115), (225, 130), (245, 152), (262, 170), (280, 190), (292, 205), (303, 213)]
    C1 = St.trace(g1, w=6); C2 = St.trace(g2, w=6)
    C1 = tay.tron([(77.0, 48.0)] + [p for p in C1 if 79 < p[0] < 298] + [(301.0, 148.0)]); C2 = tay.tron([(77.0, 125.0)] + [p for p in C2 if 79 < p[0] < 299] + [(301.0, 213.0)])
    O, u = (45, 190), 50.0
    H = moi((O[0], O[1], u, u), 5, 376, 232, 8, 6.0, phac=True)
    P1, P2 = K.tu_anh(C1, O, u), K.tu_anh(C2, O, u)
    xa, xb = P1[0][0], P1[-1][0]
    xs = np.linspace(xa, xb, 600); d = [yat(P1, x) - yat(P2, x) for x in xs]
    cr = [xs[i] for i in range(1, 600) if d[i - 1] * d[i] < 0]; c1, c2 = cr[0], cr[-1]
    for a_, b_ in ((xa, c1), (c1, c2), (c2, xb)): H.to(doan_x(P1, a_, b_), doan_x(P2, a_, b_), 'soc')
    H.duong(P1); H.duong(P2)
    H.doc(xa, P2[0][1], P1[0][1], 'dothi'); H.doc(xb, P2[-1][1], P1[-1][1], 'dothi')
    H.doc(xa, 0, P2[0][1], 'phu'); H.doc(c1, 0, yat(P1, c1), 'phu'); H.doc(c2, 0, yat(P1, c2), 'phu')
    H.nhan(xa, 0, '$a$', 'below'); H.nhan(c1, 0, '$c_1$', 'below'); H.nhan(c2, 0, '$c_2$', 'below'); H.nhan(xb, 0, '$b$', 'below right')
    H.doan(K.tu_anh([(92, 68)], O, u)[0], K.tu_anh([(112, 55)], O, u)[0], 'canh'); H.nhan(*K.tu_anh([(112, 55)], O, u)[0], '$(C_1)$', 'above right', xa=-1)
    H.doan(K.tu_anh([(235, 140)], O, u)[0], K.tu_anh([(252, 130)], O, u)[0], 'canh'); H.nhan(*K.tu_anh([(252, 130)], O, u)[0], '$(C_2)$', 'above right', xa=-1)
    assert len(cr) == 2 and xa < c1 < c2 < xb

if F == 'FIG005':   # Ví dụ 8: đồ thị bậc ba phác tay cắt Ox tại -1, 1, 5; gạch sọc hai miền
    g = [(52, 292), (58, 255), (65, 215), (72, 170), (80, 130), (90, 95), (100, 72), (112, 56), (125, 50), (140, 54), (155, 68), (170, 92), (187, 122), (200, 145),
         (215, 175), (235, 210), (260, 245), (285, 264), (310, 271), (335, 268), (360, 250), (380, 222), (395, 190), (405, 150), (412, 128), (420, 95), (430, 55), (438, 19)]
    C = tay.tron(thick(S).trace(g, w=6), lech=2.5)
    O, u = (135, 129), 50.0
    H = moi((O[0], O[1], u, u), 25, 490, 296, 16, 7.4, phac=True)
    P = K.tu_anh(C, O, u); cs = K.giao_ox(P)
    H.to(doan_x(P, cs[0], cs[1]), 0, 'soc'); H.to(doan_x(P, cs[1], cs[2]), 0, 'soc')
    H.duong(P)
    H.duong(K.tu_anh([(135, 118), (147, 118), (147, 129)], O, u), 'mdb vach')
    H.nhan(cs[0], 0, '$-1$', 'above left'); H.nhan(cs[1], 0, '$1$', 'below left'); H.nhan(cs[2], 0, '$5$', 'below right')
    H.nhan((395 - O[0]) / u, (O[1] - 77) / u, '$y=f(x)$', 'left', xa=3)
    assert len(cs) == 3, cs

if F == 'FIG006':   # Ví dụ 9: đồ thị cắt Ox tại x = 1; hình phẳng giới hạn bởi đồ thị, Ox, x = -3, x = 2
    g = [(114, 368), (120, 366), (144, 360), (168, 349), (192, 333), (216, 312), (240, 289), (264, 263), (288, 235), (312, 208), (336, 181), (360, 155),
         (384, 133), (403, 121), (420, 110), (440, 100), (460, 93), (473, 90)]
    C = thick(S).trace(g, w=6)
    C = tay.tron([(114.0, 368.0)] + [p for p in C if 116 < p[0] < 471] + [(474.0, 90.0)])
    O, u = (329, 120), 50.0
    H = moi((O[0], O[1], u, u), 42, 544, 378, 25, 5.2, phac=True, goc_vi_tri='above left')
    P = K.tu_anh(C, O, u); cs = K.giao_ox(P); xa, xb = P[0][0], P[-1][0]
    H.to(doan_x(P, xa, cs[0]), 0, 'soc'); H.to(doan_x(P, cs[0], xb), 0, 'soc')
    H.duong(P); H.doc(xa, 0, P[0][1], 'dothi'); H.doc(xb, 0, P[-1][1], 'dothi')
    H.nhan(xa, 0, '$-3$', 'above left'); H.nhan(cs[0], 0, '$1$', 'below right'); H.nhan(xb, 0, '$2$', 'below')
    assert len(cs) == 1 and xa < 0 < cs[0] < xb

def kinhte(d):
    """đồ thị cung – cầu (FIG014, FIG016): bám nét hai đường, điểm cân bằng (x0; p0), nét đứt p0 và x0, ô chú thích"""
    ox, oy = d['ox'], d['oy']
    D = S.trace(d['dem'], w=6, thr=215); Sp = S.trace(d['sup'], w=6, thr=215)
    D = tay.tron([(ox, d['dem'][0][1])] + [p for p in D if ox + 2 < p[0] < d['dem'][-1][0] - 1] + [d['dem'][-1]])
    Sp = tay.tron([(ox, d['sup'][0][1])] + [p for p in Sp if ox + 2 < p[0] < d['sup'][-1][0] - 1] + [d['sup'][-1]])
    u = d['u']; O = (ox, oy)
    H = moi((ox, oy, u, u), d['x0'], d['x1'], d['yb'], d['yt'], d['rong'], phac=True, truc=('$x$', '$p$'))
    PD, PS = K.tu_anh(D, O, u), K.tu_anh(Sp, O, u)
    xs = np.linspace(0.05, PD[-1][0], 800); df = [yat(PD, x) - yat(PS, x) for x in xs]
    x0 = next(xs[i] for i in range(1, 800) if df[i - 1] * df[i] < 0); p0 = yat(PD, x0)
    if d.get('to'):
        H.to(doan_x(PD, 0, x0), [(0, p0), (x0, p0)], 'xam'); H.to([(0, p0), (x0, p0)], doan_x(PS, 0, x0), 'xam2')
    H.duong(PD); H.duong(PS)
    H.ngang(p0, 0, x0); H.doc(x0, 0, p0, 'phu'); H.diem(x0, p0)
    H.nhan(0, p0, '$p_0$', 'left'); H.nhan(x0, 0, '$x_0$', 'below'); H.nhan(x0, p0, '$(x_0;\\,p_0)$', 'right', xa=8)
    L = lambda q: K.tu_anh([q], O, u)[0]
    H.doan(L(d['leader'][0]), (x0, p0) if d.get('leader_toi_diem') else L(d['leader'][1]), 'canh')
    for t, q, vt in d['nhan']: H.nhan(*L(q), t, vt)
    for t, q, tail in d['o']:   # ô chú thích (nền xám nhạt) nối với đường bằng đoạn ngắn
        H.doan(L(tail[0]), L(tail[1]), 'canh'); H.N.append(f'\\node[fill=black!10,inner sep=2.5pt] at ({L(q)[0]:.4f},{L(q)[1]:.4f}) {{{t}}};')
    assert abs(yat(PD, x0) - yat(PS, x0)) < 0.05 and PD[0][1] > p0 > PS[0][1]
    return H

if F == 'FIG014':   # Vận dụng 1 (bỏ chú thích "Hình 4.19")
    H = kinhte(dict(ox=27, oy=170, x0=8, x1=210, yb=192, yt=5, u=25.0, rong=6.6, leader=((125, 95), (135, 117)), leader_toi_diem=True,
                    dem=[(27, 37), (50, 58), (80, 82), (110, 103), (135, 118), (160, 130), (185, 141), (205, 146)],
                    sup=[(27, 150), (60, 150), (90, 146), (120, 130), (135, 118), (160, 95), (180, 68), (203, 40)],
                    nhan=[('Điểm cân bằng', (128, 84), 'above'), ('\\shortstack[l]{Thặng dư\\\\tiêu dùng}', (55, 101), None),
                          ('\\shortstack[l]{Thặng dư\\\\sản xuất}', (55, 133), None)],
                    o=[('Hàm cầu', (74, 22), ((54, 35), (47, 52))), ('Hàm cung', (76, 189), ((52, 178), (46, 160)))]))

if F == 'FIG016':   # Vận dụng 1.3: thặng dư tiêu dùng (trên p0) và sản xuất (dưới p0)
    H = kinhte(dict(ox=38, oy=290, x0=3, x1=362, yb=330, yt=5, u=45.0, rong=6.6, to=True, leader=((210, 158), (226, 198)), leader_toi_diem=True,
                    dem=[(38, 58), (80, 100), (120, 135), (160, 165), (200, 188), (226, 200), (260, 216), (300, 233), (345, 248)],
                    sup=[(38, 256), (80, 257), (120, 253), (160, 243), (200, 222), (226, 200), (270, 172), (300, 138), (320, 108), (345, 65)],
                    nhan=[('Điểm cân bằng', (213, 143), 'above'), ('\\shortstack[l]{Thặng dư\\\\tiêu dùng}', (88, 171), None),
                          ('\\shortstack[l]{Thặng dư\\\\sản xuất}', (88, 225), None)],
                    o=[('Hàm cầu', (119, 35), ((90, 55), (80, 92))), ('Hàm cung', (125, 322), ((84, 303), (76, 262)))]))

if F == 'FIG020':   # Bài 4.16a: vành khuyên giữa hai đường tròn đồng tâm bán kính 6 cm, 8 cm; đường tròn nét đứt giữa; A cách tâm x cm
    c = (86.0, 87.3); ux, uy = 85 / 8, 87 / 8          # đơn vị = 1 cm (gốc hơi dẹt: px/cm theo hai trục)
    H = K.Hinh(x=(-8.2, 8.2), y=(-8.2, 8.2), don_vi=(0.27, 0.27 * uy / ux), truc=('', ''), goc=None, ve_truc=(False, False)); H.khop(c, ux, uy)
    tron = lambda r: [(r * math.cos(2 * PI * i / 160), r * math.sin(2 * PI * i / 160)) for i in range(161)]
    H.L.append('\\fill[mdb xam,even odd rule] ' + H._path(tron(8)) + ' -- cycle ' + H._path(tron(6)) + ' -- cycle;')
    for t0 in (0, PI):   # vành khuyên = hai nửa vành (đa giác đơn) để cautruc so miền tô
        cung = lambda r, a0, a1: [(r * math.cos(a0 + (a1 - a0) * i / 60), r * math.sin(a0 + (a1 - a0) * i / 60)) for i in range(61)]
        H.V.append(('mien', cung(8, t0, t0 + PI) + cung(6, t0 + PI, t0)))
    H.duong(tron(8), 'canh'); H.duong(tron(6), 'canh'); H.duong(tron(7.2), 'phu')
    q = lambda p: K.tu_anh([p], c, (ux, uy))[0]
    A = q((133, 25)); B6 = q((24, 71.6)); B8 = q((13, 131))
    A = (7.2 * A[0] / math.hypot(*A), 7.2 * A[1] / math.hypot(*A)); B6 = (6 * B6[0] / math.hypot(*B6), 6 * B6[1] / math.hypot(*B6))
    B8 = (8 * B8[0] / math.hypot(*B8), 8 * B8[1] / math.hypot(*B8))
    for p in (B6, B8, A): H.doan((0, 0), p)
    H.diem(*A); H.nhan(*A, '$A$', 'above right')
    H.nhan(B6[0] / 2, B6[1] / 2, '$6$ cm', 'above'); H.nhan(B8[0] / 2, B8[1] / 2, '$8$ cm', 'below right'); H.nhan(A[0] / 2, A[1] / 2, '$x$ cm', 'below right')
    assert abs(math.hypot(*B6) - 6) < 1e-9 and abs(math.hypot(*B8) - 8) < 1e-9 and 6 < math.hypot(*A) < 8

H.ghi(pkg, F)
