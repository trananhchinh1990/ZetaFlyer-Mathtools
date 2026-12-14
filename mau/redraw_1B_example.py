"""[mẫu 02c — L12_C4_1B] Vẽ tay loại 11 (tay.py): 6 đồ thị phác (y=x^2, y=x^3, f(x) tổng quát có vùng tô, GeoGebra y=2x+1, nửa đường tròn); trục xám nhạt; nhãn đặt theo cụm màu cyan của gốc; mẫu figplan: mau/figplan_1B_example.yaml (bo_vung + lý do).
Chỉ ĐO: gốc tọa độ, đơn vị trục, vài điểm trên đường cong f(x) (hình phác); mọi điểm khác DỰNG từ hàm/quan hệ."""
import sys, pathlib, math
_H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_H)); sys.path.insert(0, str(_H.parent / 'tools'))
import tay
from PIL import Image
import numpy as np
pkg = pathlib.Path(sys.argv[1]); F = sys.argv[2]
L = np.array(Image.open(pkg / 'media' / 'fig' / f'{F}.png').convert('L')).astype(float)
def on_ink(p, r=3, thr=170):
    x, y = int(round(p[0])), int(round(p[1])); w = L[max(0, y-r):y+r+1, max(0, x-r):x+r+1]
    return w.size > 0 and w.min() < thr
def poly(pts): return ' -- '.join(T.P(p) for p in pts)
def smooth(pts, t=0.55): return f'plot[smooth,tension={t}] coordinates {{' + ' '.join(T.P(p) for p in pts) + '}'
LAB = lambda s: '{\\small ' + s + '}'

def truc(O, x0, x1, y0, y1, w=0.6):       # trục có mũi tên: x từ x0 tới x1 (mũi tên), y từ y0 (dưới) tới y1 (mũi tên)
    T.raw(f'\\draw[-{{Latex[length=1.6mm]}},line width={w}pt] {T.P((x0, O[1]))} -- {T.P((x1, O[1]))};')
    T.raw(f'\\draw[-{{Latex[length=1.6mm]}},line width={w}pt] {T.P((O[0], y0))} -- {T.P((O[0], y1))};')

if F == 'FIG001':      # y = x^2, hình thang cong dưới đồ thị trên [1;2]; trục: 1 ở x=1, 2 ở x=2; 1 và 4 trên Oy
    T = tay.Hinh(F, 484, 609, 123.3)
    O = (66.0, 497.5); ux = (252.3 - O[0]) / 2; uy = (497.5 - 135.0) / 4        # đo: vạch x=2 tại 251; gióng y=4 tại 135
    f = lambda x: (O[0] + ux * x, O[1] - uy * x * x)
    assert abs((O[1] - f(1)[1]) - uy) < 1e-9 and abs(f(2)[1] - 135.0) < 1e-9     # (1;1), (2;4) thuộc y = x^2
    for p in (f(1), f(2), f(1.5), f(0.5)): assert on_ink(p), p                  # điểm dựng nằm trên nét gốc
    X = [i / 40 for i in range(0, 89)]                                          # x từ 0 tới 2,2
    T.raw(f'\\fill[gray!22] {T.P(f(1))} -- ' + poly([f(x) for x in [1 + i / 40 for i in range(41)]]) + f' -- {T.P((f(2)[0], O[1]))} -- {T.P((f(1)[0], O[1]))} -- cycle;')
    T.raw(f'\\draw[line width=0.5pt] {T.P(f(1))} -- {T.P((f(1)[0], O[1]))};'); T.raw(f'\\draw[line width=0.5pt] {T.P(f(2))} -- {T.P((f(2)[0], O[1]))};')
    T.net_dut((O[0], f(1)[1]), f(1), w=0.5); T.net_dut((O[0], f(2)[1]), f(2), w=0.5)
    T.raw(f'\\draw[line width=0.8pt] ' + poly([f(x) for x in X]) + ';')
    truc(O, 22, 410, 570, 42)
    T.nhan((37, 49), LAB('$y$')); T.nhan((47, 135), LAB('$4$')); T.nhan((47, 407), LAB('$1$')); T.nhan((44, 524), LAB('$O$'))
    T.nhan((160, 523), LAB('$1$')); T.nhan((252, 523), LAB('$2$')); T.nhan((398, 528), LAB('$x$'))
    T.nhan((331, 78), LAB('$y=x^{2}$')); T.nhan((208, 587), LAB('$a)$'))
elif F == 'FIG002':    # y = x^3, hình thang cong dưới đồ thị trên [0;1]; đường cong vẽ theo nét gốc (hình phác), đi qua O và (1;1)
    T = tay.Hinh(F, 467, 584, 119.0)
    O = (106.5, 437.5); X1 = 262.0; Y1 = 289.0
    ctr = [O, (126, 435.5), (140, 432.5), (154, 426.5), (168, 419.5), (182, 409.5), (196, 397.5), (210, 382), (224, 364),
           (242, 333.5), (253, 312), (X1, Y1), (278, 219), (294, 150), (310, 80)]          # đo trên đường cong gốc
    assert ctr[0] == O and (X1, Y1) in ctr                                                 # đồ thị qua O và (1;1); (1;1) ở hoành độ vạch 1
    assert all(ctr[i][1] > ctr[i + 1][1] - 1e-9 for i in range(len(ctr) - 1)) and all(ctr[i][0] < ctr[i + 1][0] for i in range(len(ctr) - 1))   # đơn điệu tăng
    for p in ctr[1:]: assert on_ink(p, r=4, thr=215), p
    lo = [p for p in ctr if p[0] <= X1]
    T.raw(f'\\fill[gray!35] ' + ' '.join(T.P(p) for p in [lo[0]]) + ' ' + smooth(lo, 0.6) + f' -- {T.P((X1, O[1]))} -- cycle;')
    T.raw(f'\\draw[line width=0.6pt] {T.P((X1, Y1))} -- {T.P((X1, O[1]))};')
    T.net_dut((O[0], Y1), (X1, Y1), w=0.5)
    T.raw(f'\\draw[line width=0.8pt] {T.P(ctr[0])} ' + smooth(ctr, 0.6) + ';')
    truc(O, 58, 388, 510, 45)
    T.nhan((76, 59), LAB('$y$')); T.nhan((88, 289), LAB('$1$')); T.nhan((83, 466), LAB('$O$'))
    T.nhan((X1, 468), LAB('$1$')); T.nhan((377, 470), LAB('$x$')); T.nhan((378, 92), LAB('$y=x^{3}$')); T.nhan((212, 560), LAB('$b)$'))
elif F == 'FIG003':    # hình thang cong ABMN: y = f(x) liên tục, không âm trên [a;b]; AN, BM vuông góc Ox
    T = tay.Hinh(F, 663, 574, 169.1)
    O = (89.5, 517.0)
    A = (203.0, 517.0); B = (476.5, 517.0); N = (203.0, 322.0); M = (476.5, 115.0)
    assert A[0] == N[0] and B[0] == M[0] and A[1] == B[1] == O[1]              # AN, BM thẳng đứng; A, B thuộc Ox
    ctr = [N, (240, 260), (280, 210), (320, 173), (340, 158), (400, 128), (440, 118), M]       # đo trên đường cong gốc
    for p in ctr: assert on_ink(p, r=4, thr=200), p
    T.raw(f'\\fill[gray!15] {T.P(A)} -- {T.P(N)} -- ' + smooth(ctr, 0.6) + f' -- {T.P(B)} -- cycle;')
    T.raw(f'\\draw[line width=0.5pt] {T.P(A)} -- {T.P(N)}; \\draw[line width=0.5pt] {T.P(B)} -- {T.P(M)};')
    T.raw(f'\\draw[line width=0.9pt] {T.P(N)} ' + smooth(ctr, 0.6) + ';')
    truc(O, 5, 640, 570, 30)
    T.nhan((61, 34), LAB('$y$')); T.nhan((631, 550), LAB('$x$')); T.nhan((61, 546), LAB('$O$'))
    T.nhan((180, 492), LAB('$A$')); T.nhan((502, 491), LAB('$B$')); T.nhan((204, 550), LAB('$a$')); T.nhan((480, 547), LAB('$b$'))
    T.nhan((185, 301), LAB('$N$')); T.nhan((481, 87), LAB('$M$')); T.nhan((245, 146), LAB('$y=f(x)$'))
elif F == 'FIG004':    # ý nghĩa hình học: S = diện tích hình thang cong dưới y = f(x) trên [a;b]
    T = tay.Hinh(F, 568, 411, 144.9)
    O = (52.0, 341.5); a = 120.0; b = 461.5
    ctr = [(98, 150), (136, 145.5), (176, 138), (216, 128), (236, 119), (256, 110.5), (276, 101), (296, 91.5), (316, 79.5),
           (336, 69.5), (356, 63.5), (376, 58.5), (396, 55.5), (416, 53), (440, 52), (482, 53)]
    for p in ctr[1:-1]: assert on_ink(p, r=4, thr=200), p
    ya = 148.0; yb = 52.5                                                          # độ cao đường cong tại x = a, x = b (đo)
    T.raw(f'\\fill[gray!15] {T.P((a, O[1]))} -- {T.P((a, ya))} -- ' + smooth([(a, ya)] + [p for p in ctr if a < p[0] < b] + [(b, yb)], 0.6)
          + f' -- {T.P((b, O[1]))} -- cycle;')
    T.raw(f'\\draw[line width=0.5pt] {T.P((a, O[1]))} -- {T.P((a, ya))}; \\draw[line width=0.5pt] {T.P((b, O[1]))} -- {T.P((b, yb))};')
    T.raw(f'\\draw[line width=0.9pt] {T.P(ctr[0])} ' + smooth(ctr, 0.6) + ';')
    truc(O, 5, 552, 395, 8)
    T.nhan((17, 37), LAB('$y$')); T.nhan((540, 375), LAB('$x$')); T.nhan((30, 373), LAB('$O$'))
    T.nhan((117, 375), LAB('$a$')); T.nhan((457, 373), LAB('$b$')); T.nhan((240, 66), LAB('$y=f(x)$')); T.nhan((280, 219), LAB('$S$'))
elif F == 'FIG005':    # Bài 4.8a: y = 2x+1, hình thang vuông ABCD, A(1;3), B(2;5), C(2;0), D(1;0)
    T = tay.Hinh(F, 422, 518, 185.8)
    O = (93.5, 465.0); u = 66.5
    P = lambda x, y: (O[0] + u * x, O[1] - u * y)
    A, B, C, D = P(1, 3), P(2, 5), P(2, 0), P(1, 0)
    assert all(abs(p[1] - (O[1] - u * (2 * (p[0] - O[0]) / u + 1))) < 1e-9 for p in (A, B))     # A, B thuộc y = 2x + 1
    assert A[0] == D[0] and B[0] == C[0] and C[1] == D[1] == O[1]                              # AD, BC thẳng đứng; D, C thuộc Ox
    for p in (A, B, C, D, P(0, 3), P(0, 5), P(1.5, 4)): assert on_ink(p, r=4), p
    T.raw(f'\\fill[gray!12] {T.P(D)} -- {T.P(C)} -- {T.P(B)} -- {T.P(A)} -- cycle;')
    T.raw(f'\\draw[line width=0.8pt,gray!85] {T.P(P(-0.9, 2 * -0.9 + 1))} -- {T.P(P(3.0, 7.0))};')
    T.raw(f'\\draw[line width=1.3pt] {T.P(A)} -- {T.P(B)}; \\draw[line width=1.1pt] {T.P(A)} -- {T.P(D)}; \\draw[line width=1.1pt] {T.P(B)} -- {T.P(C)}; \\draw[line width=1.3pt] {T.P(D)} -- {T.P(C)};')
    T.raw(f'\\draw[dotted,line width=1pt] {T.P(P(0, 3))} -- {T.P(A)}; \\draw[dotted,line width=1pt] {T.P(P(0, 5))} -- {T.P(B)};')
    T.raw(f'\\draw[-{{Latex[length=1.4mm]}},line width=0.6pt,black!40] {T.P((O[0], 518))} -- {T.P((O[0], 5))}; \\draw[-{{Latex[length=1.4mm]}},line width=0.6pt,black!55] {T.P((5, O[1]))} -- {T.P((410, O[1]))};')
    for v in (-1, 1, 2, 3, 4): T.raw(f'\\draw[line width=0.5pt,black!55] {T.P(P(v, 0.0))} -- {T.P((P(v, 0)[0], O[1] + 5))};'); T.nhan((P(v, 0)[0] - (4 if v < 0 else 0), 482), '{\\tiny $' + str(v) + '$}')
    for v in range(1, 7): T.raw(f'\\draw[line width=0.5pt,black!40] {T.P(P(0, v))} -- {T.P((O[0] - 5, P(0, v)[1]))};'); T.nhan((76, P(0, v)[1]), '{\\tiny $' + str(v) + '$}')
    for p in (P(0, 3), P(0, 5)): T.cham(p, 1.0)
    for p in (A, B, C, D): T.cham(p, 2.0)
    T.nhan((105, 12), LAB('$y$')); T.nhan((405, 453), LAB('$x$')); T.nhan((240, 91), LAB('$y=2x+1$')); T.nhan((84, 483), '{\\tiny $0$}')
    T.nhan((237, 118), LAB('$B$')); T.nhan((172, 250), LAB('$A$')); T.nhan((237, 447), LAB('$C$')); T.nhan((172, 447), LAB('$D$'))
elif F == 'FIG006':    # Bài 4.8b: y = sqrt(9 - x^2), nửa trên hình tròn tâm O bán kính 3
    T = tay.Hinh(F, 481, 352, 221.0)
    O = (232.0, 302.0); u = 65.0
    P = lambda x, y: (O[0] + u * x, O[1] - u * y)
    assert on_ink(P(-3, 0), r=5) and on_ink(P(3, 0), r=5) and on_ink(P(0, 3), r=5) and on_ink(P(2, math.sqrt(5)), r=5)
    assert abs(math.hypot(P(2, math.sqrt(5))[0] - O[0], P(2, math.sqrt(5))[1] - O[1]) - 3 * u) < 1e-9      # (2; √5) thuộc đường tròn r = 3
    arc = [P(3 * math.cos(math.radians(d)), 3 * math.sin(math.radians(d))) for d in range(0, 181, 3)]
    T.raw(f'\\fill[gray!12] ' + poly(arc) + ' -- cycle;')
    T.raw(f'\\draw[line width=0.9pt] ' + poly(arc) + ';')
    T.raw(f'\\draw[-{{Latex[length=1.4mm]}},line width=0.6pt,black!55] {T.P((O[0], 352))} -- {T.P((O[0], 6))}; \\draw[-{{Latex[length=1.4mm]}},line width=0.6pt,black!55] {T.P((0, O[1]))} -- {T.P((478, O[1]))};')
    T.raw(f'\\draw[line width=1.3pt] {T.P(P(-3, 0))} -- {T.P(P(3, 0))};')
    for v in (-3, -2, -1, 1, 2, 3): T.raw(f'\\draw[line width=0.5pt,black!55] {T.P(P(v, 0))} -- {T.P((P(v, 0)[0], O[1] + 5))};'); T.nhan((P(v, 0)[0] - (4 if v < 0 else 0), 322), '{\\tiny $' + str(v) + '$}')
    for v in (1, 2, 3, 4): T.raw(f'\\draw[line width=0.5pt,black!55] {T.P(P(0, v))} -- {T.P((O[0] - 5, P(0, v)[1]))};'); T.nhan((O[0] - 14, P(0, v)[1]), '{\\tiny $' + str(v) + '$}')
    for p in (O, P(-3, 0), P(3, 0)): T.cham(p, 1.9)
    T.nhan((216, 322), '{\\tiny $0$}'); T.nhan((247, 322), LAB('$O$'))
    T.nhan((466, 292), LAB('$x$')); T.nhan((250, 12), LAB('$y$')); T.nhan((390, 115), LAB('$y=\\sqrt{9-x^{2}}$'))
T.ghi(pkg)
