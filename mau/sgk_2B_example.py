"""Hình 2B (Ứng dụng tích phân tính thể tích) vẽ lại KIỂU SGK (sgk_tikz.py, QUY_TAC G19).
Chạy qua figflow loại sgk: python3 sgk_2B.py GOI FIGnnn. O và đơn vị (px ảnh gốc) đo trên lưới ảnh gốc;
mọi điểm khác DỰNG từ dữ kiện đề/lời giải (assert)."""
import sys, pathlib, math
_H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_H))
import sgk_tikz as K
from PIL import Image

pkg = pathlib.Path(sys.argv[1]); F = sys.argv[2]
WPX = Image.open(pkg / 'media' / 'fig' / f'{F}.png').size[0]
WPT = {'FIG017': 174.6, 'FIG019': 191.1, 'FIG020': 140.8, 'FIG021': 90.0, 'FIG022': 176.8, 'FIG024': 171.8, 'FIG027': 201.3,
       'FIG028': 212.6, 'FIG029': 213.6, 'FIG030': 201.1}
S3 = math.sqrt(3)
DUT = 'line width=1.1pt,dash pattern=on 3pt off 2pt'   # nét đứt đậm chồng lên trục (gốc: OA, OC)


def mk(O, ux, uy, x=(-1, 1), y=(-1, 1), axes=False, vach=False, **kw):
    """khung theo ảnh gốc: O (px), ux/uy = px gốc của 1 đơn vị; cỡ in = cỡ ảnh gốc trong Word"""
    s = WPT[F] / 28.45 / WPX
    if not axes: kw.setdefault('ve_truc', (False, False)); kw.setdefault('goc', None); kw.setdefault('truc', (None, None))
    H = K.Hinh(x=x, y=y, don_vi=(s * ux, s * uy), **kw); H.khop(O, ux, uy, vach=vach); return H


def elip(cx, cy, rx, ry, t0=0, t1=360, n=120):
    return [(cx + rx * math.cos(math.radians(t0 + (t1 - t0) * i / n)), cy + ry * math.sin(math.radians(t0 + (t1 - t0) * i / n)))
            for i in range(n + 1)]


if F == 'FIG019':   # Ví dụ 16: ABCD chữ nhật AB = 6, AD = 10; elip a = 5, b = 3; đường tròn r = 3 tiếp xúc AD, BC
    H = mk((128.3, 79.2), 21.9, 21.9)
    E = elip(0, 0, 5, 3, 90, 270); C = elip(0, 0, 3, 3, 270, 90)
    H.to_poly(E + elip(0, 0, 3, 3, 270, 90)[1:], 'soc')                    # miền trái: elip (trái) – tròn
    H.to_poly(elip(0, 0, 5, 3, -90, 90) + elip(0, 0, 3, 3, 90, -90)[1:], 'soc')
    H.duong([(-5, 3), (5, 3), (5, -3), (-5, -3), (-5, 3)], 'canh')
    H.duong(elip(0, 0, 5, 3)); H.duong(elip(0, 0, 3, 3))
    H.diem(-5, 0, 1.2); H.diem(5, 0, 1.2)
    for p, t, v in [((-5, 3), 'A', 'above left'), ((5, 3), 'D', 'above right'), ((-5, -3), 'B', 'below left'),
                    ((5, -3), 'C', 'below right'), ((-5, 0), 'M', 'left'), ((5, 0), 'N', 'right')]:
        H.nhan(*p, f'${t}$', v)
    assert abs((0 / 5) ** 2 + (3 / 3) ** 2 - 1) < 1e-12          # elip và tròn tiếp xúc tại (0; ±3) trên AD, BC

if F == 'FIG020':   # Ví dụ 17: C gốc, AC = 5, BC = 3; cung tròn BD tâm C, elip AD trục AC
    H = mk((391.6, 253.6), 72.3, 72.3)
    E = elip(0, 0, 5, 3, 180, 90); Ci = elip(0, 0, 3, 3, 90, 180)
    H.to_poly(E + Ci[1:], 'soc')
    H.duong(E); H.duong(Ci); H.duong([(-5, 0), (0, 0), (0, 3)], 'canh')
    for p, t, v in [((-5, 0), 'A', 'above left'), ((-3, 0), 'B', 'above right'), ((0, 0), 'C', 'above right'), ((0, 3), 'D', 'above right')]:
        H.diem(*p, 2.0); H.nhan(*p, f'${t}$', v)
    assert abs(E[-1][0]) < 1e-9 and abs(E[-1][1] - 3) < 1e-9 and abs(Ci[0][1] - 3) < 1e-9   # elip, cung tròn cùng qua D(0; 3)

if F == 'FIG021':   # Ví dụ 18: AB = 3, AD = 2, F trung điểm BC, E cách AD 1 cm; cung ED tâm I trên AD bán kính 1
    H = mk((25, 548), 164.5, 160.3)
    A, B, C, D, Fp, E = (0, 3), (0, 0), (2, 0), (2, 3), (1, 0), (1, 2)
    arc = elip(1, 3, 1, 1, 0, -90, 60)                                       # từ D xuống E
    H.to_poly([A, D] + arc[1:] + [Fp, B], 'soc')
    H.duong([A, D, C, B, A]); H.duong(arc); H.duong([E, Fp])
    for p, t, v in [(A, 'A', 'above'), (D, 'D', 'above'), (E, 'E', 'below right'), (B, 'B', 'below left'), (Fp, 'F', 'below'), (C, 'C', 'below right')]:
        H.nhan(*p, f'${t}$', v)
    assert Fp == ((B[0] + C[0]) / 2, 0) and abs(arc[-1][0] - E[0]) < 1e-9 and abs(arc[-1][1] - E[1]) < 1e-9 and D[1] - E[1] == 1

if F == 'FIG022':   # Ví dụ 18 lời giải: A(0;0), D(0;2), B(3;0), E(1;1), I(0;1); cung ED của (x)^2+(y-1)^2 = 1
    H = mk((74, 497), 154, 160, x=(-0.05, 4.67), y=(-0.06, 2.86), axes=True, goc=None)
    up = elip(0, 1, 1, 1, 90, 0); lo = elip(0, 1, 1, 1, 0, -90)
    H.duong(up); H.duong(lo, 'phu'); H.doc(1, 0, 1, 'phu'); H.duong([(1, 1), (3, 1), (3, 0)], 'canh'); H.doc(0, 0, 2, 'canh')
    for p, t, v in [((0, 2), 'D', 'left'), ((0, 1), 'I', 'left'), ((1, 1), 'E', 'above right'), ((3, 1), 'F', 'above right'),
                    ((0, 0), 'A', 'below left'), ((1, 0), '1', 'below'), ((3, 0), 'B', 'below')]:
        H.diem(*p, 1.8); H.nhan(*p, f'${t}$', v)
    assert abs(up[-1][0] - 1) < 1e-9 and abs(up[-1][1] - 1) < 1e-9 and abs(lo[-1][1]) < 1e-9   # E(1;1), cung dưới qua A

if F == 'FIG024':   # Ví dụ 21: AB = AD = BC = a, CD = 2a; A(a/2; 0), D(0; -a√3/2), C(2a; -a√3/2); lấy a = 1
    s = S3 / 2
    H = mk((29.9, 138.2), 151.8, 151.8, x=(-0.03, 2.64), y=(-1.107, 0.76), axes=True, goc=None, truc=(None, None))
    O, A, B, D, Hh, E, C = (0, 0), (.5, 0), (1.5, 0), (0, -s), (.5, -s), (1, -s), (2, -s)
    H.duong([A, B]); H.duong([D, C], 'canh')
    for a, b in [(A, D), (A, Hh), (A, E), (B, C)]: H.duong([a, b], 'canh')
    for p, t in [(O, 'O'), (A, 'A'), (B, 'B'), (D, 'D'), (Hh, 'H'), (E, 'E'), (C, 'C')]:
        H.diem(*p, 1.6); H.nhan(*p, f'${t}$', 'above right')
    H.nhan(2.64, 0, '$x$', 'above left', xa=2); H.nhan(0, 0.76, '$y$', 'left', xa=2)
    assert abs(math.dist(A, D) - 1) < 1e-12 and abs(math.dist(B, C) - 1) < 1e-12 and abs(math.dist(A, E) - 1) < 1e-12

if F == 'FIG027':   # Bài 4.18.2: hai mặt cầu R = 3, tâm mặt này thuộc mặt kia; OO' = 3, H trung điểm OO'
    R = 3; H = mk((365.5, 398), 118.5, 118.5)
    A = (1.5, math.sqrt(R * R - 1.5 ** 2))
    H.duong(elip(0, 0, R, R)); H.duong(elip(3, 0, R, R)); H.duong([(-3, 0), (6, 0)], 'canh'); H.duong([(1.5, 0), A], 'canh')
    for p in [(-3, 0), (0, 0), (1.5, 0), (3, 0), (6, 0), A]: H.diem(*p, 1.3)
    for p, t, v in [(A, 'A', 'above'), ((0, 0), 'O', 'below left'), ((1.5, 0), 'H', 'below'), ((3, 0), "O'", 'below right')]:
        H.nhan(*p, f'${t}$', v)
    assert abs(math.dist(A, (0, 0)) - R) < 1e-12 and abs(math.dist(A, (3, 0)) - R) < 1e-12


def non(O, u, xA, yB, yBd, rx, x, y, z, lab_oa, lab_ob, alpha):
    """Bài 4.19, 4.19.1: tam giác OAB quay quanh Ox -> khối nón; vẽ như gốc (trục z xiên, elip đáy, OA nét đứt)"""
    H = mk(O, u, u, x=x, y=y, axes=True, goc=None, truc=(None, None))
    A, B, Bd = (xA, 0), (xA, yB), (xA, yBd)
    H.to_poly([(0, 0), A, B], 'xam')
    H.duong([(0, 0), A], DUT)        # như gốc: trục Ox liền, đoạn OA nét đứt đậm chồng lên trục
    H.duong([(0, 0), z], 'mdb truc')
    H.duong([(0, 0), B]); H.duong([(0, 0), Bd]); H.duong([A, B])
    H.duong(elip(xA, (yB + yBd) / 2, rx, (yB - yBd) / 2, n=480))
    H.nhan(0, 0, '$O$', 'above left'); H.nhan(*B, '$B$', 'above'); H.nhan(*A, '$A$', 'below', xa=1)
    H.nhan(x[1], 0, '$x$', 'below left', xa=2); H.nhan(0, y[1], '$y$', 'left', xa=2); H.nhan(*z, '$z$', 'below right')
    if alpha:
        t = math.degrees(math.atan2(yB, xA)); H.duong(elip(0, 0, 0.55, 0.55, 0, t, 20), 'canh')
        H.nhan(0.85 * math.cos(math.radians(t / 2)), 0.85 * math.sin(math.radians(t / 2)), '$\\alpha$', 'right')
    if lab_ob: H.nhan(xA / 2, yB / 2, f'${lab_ob}$', 'above left')
    if lab_oa: H.nhan(xA / 2, 0, f'${lab_oa}$', 'above')
    return H


if F == 'FIG028':   # Bài 4.19: tam giác OAB vuông tại A, OA = a trên Ox, góc AOB = α
    H = non((169, 200), 40, 4.85, 3.15, -3.15, 0.55, (-1.68, 6.4), (-3.28, 4.73), (-3.66, -3.65), None, None, True)
    assert abs(math.atan2(3.15, 4.85) - math.radians(33)) < math.radians(1.5)

if F == 'FIG029':   # Bài 4.19.1: OA = a, OB = 6
    H = non((177, 213), 40, 5.05, 3.3, -3.3, 0.6, (-1.73, 6.7), (-3.75, 4.98), (-3.8, -3.875), 'a', '6', False)
    assert 0 < 5.05 < math.hypot(5.05, 3.3)

if F == 'FIG030':   # Bài 4.19.2: hình chữ nhật OABC, parabol đỉnh O qua B; quay phần tô đậm quanh Ox
    u = 40; xC, yB = 4.925, 4.15; k = yB / xC ** 2
    H = mk((127, 217), u, u, x=(-1.45, 7.08), y=(-4.2, 5.2), axes=True, goc=None, truc=(None, None))
    P = K.ham(lambda t: k * t * t, 0, xC, 240); Pm = [(a, -b) for a, b in P]
    H.to(P, 0, 'xam')
    H.duong([(0, 0), (xC, 0)], DUT)
    H.duong([(0, 0), (-2.73, -4.18)], 'mdb truc')
    H.duong(P); H.duong(Pm); H.duong(elip(xC, 0, 0.625, yB, n=480))
    H.duong([(0, yB), (xC, yB), (xC, 0)], 'phu')
    for p, t, v in [((0, yB), 'A', 'left'), ((xC, yB), 'B', 'above right'), ((0, 0), 'O', 'above left'), ((xC, 0), 'C', 'below')]:
        H.diem(*p, 1.8); H.nhan(*p, f'${t}$', v)
    H.diem(xC, -yB, 1.8)
    H.nhan(7.08, 0, '$x$', 'below left', xa=2); H.nhan(0, 5.2, '$y$', 'left', xa=2); H.nhan(-2.73, -4.18, '$z$', 'above left')
    assert abs(k * xC ** 2 - yB) < 1e-12 and P[0] == (0.0, 0.0)

if F == 'FIG017':   # Lý thuyết khối tròn xoay: y = f(x) >= 0 trên [a; b] quay quanh Ox (hình phác: bám nét gốc)
    import numpy as np
    O, u = (40.5, 96), 20.0
    # nửa chiều cao đo trên ảnh gốc (px, tâm nét, trung bình nhánh trên và nhánh đối xứng dưới)
    px = [73, 80, 86, 92, 98, 104, 110, 116, 128, 140, 152, 158, 170, 176, 179]
    hp = [57.5, 55, 53, 50.5, 48.5, 46.5, 44.5, 43, 39, 36, 34.5, 34, 37, 40, 42.5]
    sp = np.poly1d(np.polyfit([(x - O[0]) / u for x in px], [h / u for h in hp], 3))   # làm trơn (bậc 3, không lượn sóng)
    a, b = (73 - O[0]) / u, (179 - O[0]) / u
    H = mk(O, u, u, x=((17 - O[0]) / u, (223 - O[0]) / u), y=((96 - 162) / u, (96 - 17) / u), axes=True,
           goc='$O$', goc_vi_tri='below left', truc=('$x$', '$y$'))
    up = K.ham(lambda t: float(sp(t)), a, b, 120); lo = [(x, -y) for x, y in up]
    H.to(up, 0, 'soc')
    H.duong(up); H.duong(lo); H.doc(a, 0, up[0][1]); H.doc(b, 0, up[-1][1])
    H.duong(elip(a, 0, 13 / u, up[0][1], n=240), 'phu'); H.duong(elip(b, 0, 9 / u, up[-1][1], n=240), 'phu')
    H.duong(elip(8.03, 0, 4 / u, 9 / u, -240, 75, 60), 'mdb canh,-{Stealth[length=1.6mm]}')   # mũi tên quay quanh Ox như gốc
    H.nhan(a, 0, '$a$', 'below left'); H.nhan(b, 0, '$b$', 'below right'); H.nhan(5.3, float(sp(5.3)), '$y=f(x)$', 'above')
    assert all(y > 0 for _, y in up) and abs(lo[0][1] + up[0][1]) < 1e-12

H.ghi(pkg, F)
