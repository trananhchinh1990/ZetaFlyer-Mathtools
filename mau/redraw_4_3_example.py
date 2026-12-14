"""[mẫu 31d — L12_C2_4_3] Vẽ tay (loại 11, tay.py) theo QUY_TAC G16b. FIG009 (camera, TLN5) đang dùng.
FIG007 (đèn treo): bản vẽ tay mẫu G16b (dựng từ quan hệ, assert < 1 px, kiểm điểm trên nét gốc) — từ 31d FIG007 chạy loại 6 (mau/geo_spec_4_3_example.yaml, ellipses)."""
import sys, pathlib, math
_H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_H)); sys.path.insert(0, str(_H.parent / 'tools'))
import tay
pkg = pathlib.Path(sys.argv[1]); F = sys.argv[2]

if F == 'FIG007':   # đèn tròn treo bởi ba dây OA, OB, OC; lực F1,F2,F3 DỌC DÂY; trọng lực P thẳng đứng qua tâm
    # Quy tắc vẽ tay (QUY_TAC G16b): chỉ ĐO các đại lượng gốc (O, tâm + 2 bán kính đĩa, góc của A/B/C, tỉ lệ t
    # của đầu mũi tên); mọi điểm khác DỰNG từ quan hệ; assert < 1 px; mỗi điểm phải nằm trên nét ảnh gốc.
    from PIL import Image
    import numpy as np
    T = tay.Hinh('FIG007', 229, 297, 102.9)
    G = (112.7, 156.7); rx, ry, dz = 55.3, 21.0, 7.5          # mặt trên đĩa; thành đĩa dày dz
    O = (113.3, 17.0)                                           # điểm treo trên trần
    A = tay.tren_elip(G, rx, ry, 155)                           # mép trước, bên trái
    B = tay.tren_elip(G, rx, ry, 235)                           # mép sau, bên trái
    C = tay.tren_elip(G, rx, ry, 0)                             # đầu mút phải: CÙNG ĐỘ CAO với tâm
    F1, F2, F3 = tay.lerp(O, A, 0.476), tay.lerp(O, B, 0.72), tay.lerp(O, C, 0.45)   # đầu mũi tên NẰM TRÊN dây
    Gd = (G[0], G[1] + ry + dz)                                 # đáy đĩa, ngay dưới tâm
    Pt = (G[0], 279.0)                                          # mũi tên P thẳng đứng
    # --- kiểm quan hệ (< 1 px) ---
    def cross(p, a, b): return abs((p[0]-a[0])*(b[1]-a[1]) - (p[1]-a[1])*(b[0]-a[0])) / math.hypot(b[0]-a[0], b[1]-a[1])
    for p in (A, B, C): assert abs(((p[0]-G[0])/rx)**2 + ((p[1]-G[1])/ry)**2 - 1) < 1e-9
    assert abs(C[1] - G[1]) < 1e-9                              # nét đứt tâm -> C nằm ngang
    for Fi, Pi in ((F1, A), (F2, B), (F3, C)): assert cross(Fi, O, Pi) < 1e-9
    assert Gd[0] == G[0] == Pt[0]                               # tâm, đáy, P cùng đường thẳng đứng
    # --- kiểm trên ảnh gốc: mỗi điểm dựng ra phải nằm trên nét (pixel đậm trong bán kính 2 px) ---
    im = Image.open(pkg / 'media' / 'fig' / 'FIG007.png').convert('L'); L = np.array(im).astype(float)
    def on_ink(p, r=2.0, thr=150):
        x, y = int(round(p[0])), int(round(p[1])); w = L[max(0, y-int(r)):y+int(r)+1, max(0, x-int(r)):x+int(r)+1]
        return w.min() < thr
    for name, p in (('O', O), ('A', A), ('B', B), ('C', C), ('F1', F1), ('F2', F2), ('F3', F3), ('đáy', Gd)):
        assert on_ink(p), f'{name} {p} không nằm trên nét ảnh gốc'
    for a, b in ((O, A), (O, B), (O, C)):                       # dọc mỗi dây: >= 90% điểm mẫu nằm trên nét gốc
        ok = sum(on_ink(tay.lerp(a, b, k / 40)) for k in range(2, 39)); assert ok >= 0.9 * 37, (a, b, ok)
    # --- vẽ (đen trắng, nét mảnh như gốc; mặt trên đậm hơn thành đĩa như gốc) ---
    k = lambda p: T.P(p)
    T.raw(f'\\fill[black!65] {k((30, 12.5))} rectangle {k((204, 18.5))};')
    T.raw(f'\\draw[line width=0.55pt,fill=gray!12] {k((G[0]-rx, G[1]))} -- {k((G[0]-rx, G[1]+dz))} '
          f'arc[start angle=180,end angle=360,x radius={rx*T.U:.2f}pt,y radius={ry*T.U:.2f}pt] -- {k((G[0]+rx, G[1]))} -- cycle;')
    T.elip(G, rx, ry, w=0.55, fill='gray!40')
    for Pi in (A, B, C): T.net(O, Pi, w=0.5)
    for Fi in (F1, F2, F3): T.vecto(O, Fi, w=0.5, dau=1.6)
    T.net_dut(G, C, w=0.5); T.net_dut(G, Gd, w=0.5); T.cham(G, 1.4)
    T.vecto(Gd, Pt, w=0.6, dau=1.8)
    S = '\\tiny '
    T.nhan((129.5, 26), '$O$'); T.nhan((74, 160), '$A$'); T.nhan((97, 127), '$B$'); T.nhan((179, 158), '$C$')
    T.nhan((71.5, 85), '{' + S + '$\\vec{F_{1}}$}'); T.nhan((108.5, 92), '{' + S + '$\\vec{F_{2}}$}')
    T.nhan((153, 71.5), '{' + S + '$\\vec{F_{3}}$}'); T.nhan((126, 228), '{' + S + '$\\vec{P}$}')
    T.ghi(pkg)
elif F == 'FIG009':   # camera trên sân: bốn cột M, N, P, Q (cao 30), K0 -> K1; hệ trục Oxyz
    T = tay.Hinh('FIG009', 671, 303, 238.3)
    O = (167.8, 166.8); Q = (168.8, 62.8); P = (583.0, 62.8); M = (59.4, 172.8); N = (473.0, 174.5)
    K0 = (321.0, 136.0); K1 = (321.0, 200.7)
    assert abs(Q[1] - P[1]) < 1 and abs(Q[0] - O[0]) < 2          # Q, P cùng độ cao 30; Q thẳng đứng trên O
    assert abs(K0[0] - K1[0]) < 1 and abs(K0[0] - (Q[0] + N[0]) / 2) < 6 and K0[1] < K1[1]   # K0, K1 thẳng đứng, K0 ở giữa
    T.raw(f'\\fill[gray!20,draw=gray!60,line width=0.4pt] {T.P((200, 188.6))} -- {T.P((537, 190))} -- {T.P((449, 285))} -- {T.P((110, 284.6))} -- cycle;')
    for a, b in ((O, Q), (P, (583.0, 166.8)), (M, (58.7, 275.8)), (N, (473.0, 275.8))): T.net(a, b, w=1.3, mau='gray!85')
    for a in (M, N, P, Q): T.net(a, K0, w=0.45, mau='gray!70')   # bốn dây cáp từ đỉnh cột tới camera K0
    for a in (Q, P, M, N): T.net_dut(a, K1, w=0.4)
    T.vecto(O, (169.5, 5.0), w=0.6, dau=1.2); T.vecto(O, (634.0, 166.8), w=0.6, dau=1.2); T.vecto(O, (35.0, 300.0), w=0.6, dau=1.2)
    for p in (Q, P, M, N, K0, K1, (582.5, 166.8), (58.7, 275.8), (473.0, 275.8)): T.cham(p, 1.2)
    T.cham((482.5, 216.8), 1.2)
    T.nhan((154, 13.4), '$z$'); T.nhan((624, 147.7), '$y$'); T.nhan((53.7, 298.7), '$x$')
    T.nhan((241, 51), '$Q(0;0;30)$'); T.nhan((604, 46.3), '$P(0;120;30)$'); T.nhan((97.3, 144.3), '$M(90;0;30)$'); T.nhan((550, 180), '$N(90;120;30)$')
    T.nhan((324, 117.4), '$K_{0}$'); T.nhan((322, 220), '$K_{1}$'); T.nhan((173, 178), '$O$'); T.nhan((496, 217.4), '$A$')
    T.ghi(pkg)
