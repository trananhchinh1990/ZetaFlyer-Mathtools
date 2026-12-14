#!/usr/bin/env python3
"""[06p, 07a] MẪU G0 — hình khối dựng trên MÔ HÌNH 3D (mohinh3d) rồi vẽ bằng sgk_tikz chế độ pixel (1 đơn vị = 1 px gốc).
2B Ứng dụng tích phân tính thể tích, đợt 1: FIG001 (vật thể + 3 mặt phẳng ⟂ Ox, biên miền tô `donet.vien`), FIG002/FIG004 (hình hộp
khớp 8 đỉnh `donet.hop_hop`), FIG003 (lăng trụ, chân đường cao), FIG005 (cốc nghiêng — MINH HỌA, gốc sai quan hệ -> bám nét gốc + QA),
FIG006 (cốc trụ, thiết diện ABC). figplan: g0: khoi + mau + quan_he_kiem (+ quan_he_goc_sai khi gốc sai thật, máy kiểm lại).

Cách làm (QUY_TAC G0, RUNBOOK 2a): đo ĐẠI LƯỢNG GỐC bằng máy (donet: đường tâm nét, giao, elip, biên miền tô) -> khai khung
trực chuẩn (M.khung_vec) -> DỰNG mọi điểm khác trong 3D (chân vuông góc, tịnh tiến, thuộc đường tròn/đường thẳng, giao) ->
vẽ bằng M.px(...) (không gõ lại tọa độ) -> hình toán: xám cùng độ sáng màu gốc `xam_cua=` (hình minh họa: `mau=`), cỡ chữ quy đổi
(khung.py in pt), nhãn ở tâm chữ gốc (đỉnh bị nắn: nhãn đi theo đỉnh); chỗ nét gốc dính mực phải là điểm chung dựng (G0.11).
"""
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sgk_tikz as K, mohinh3d as M3

GOI, F = sys.argv[1], sys.argv[2]
from PIL import Image
W, Hpx = Image.open(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png').size
WPT = {'FIG001': 291.7, 'FIG002': 206.8, 'FIG003': 148.8, 'FIG004': 211.2, 'FIG005': 213.2, 'FIG006': 258.1}
import numpy as np
s = WPT[F] / 28.45 / W
H = K.Hinh(x=(0, W), y=(-Hpx, 0), don_vi=(s, s), ve_truc=(False, False), goc=None, truc=(None, None))
H.khop((0, 0), 1, 1, vach=False)
m = lambda p: (p[0], -p[1])                                   # px gốc -> tọa độ hình (pixel mode)
V = lambda P, Q, k=1.0: ((Q[0] - P[0]) / k, (Q[1] - P[1]) / k)  # ảnh vectơ PQ / k


def L(M, names, k='canh'): H.duong([m(M.px(n)) for n in names], k)        # nét qua các điểm CÓ TÊN của mô hình
def DOT(M, n, r=2.2): H.diem(*m(M.px(n)), r)
def T(p, txt, co): H.nhan(*m(p), txt, '', co=co)                         # nhãn: tâm chữ đo trên gốc, cỡ quy đổi
def AX(p, q, k='mdb truc'): H.duong([m(p), m(q)], k)

if F == 'FIG003':   # Ví dụ 2: lăng trụ tam giác, đáy vuông cân (đỉnh góc vuông B3), đường cao h ∥ Ox
    r2, r3 = math.sqrt(2), math.sqrt(3)
    # gốc vẽ chân H (98; 432) — TRONG mặt đáy, dưới cạnh B1B2 — nhưng đường cao T1H (290 px) dài hơn đoạn trục O→h (277,7 px) 12 px.
    # Người dùng chốt: giữ đúng chỗ chân H; gốc tự mâu thuẫn chỗ nào thì vẽ như gốc chỗ đó (không chia đều sai số): chiều cao ảnh
    # lấy theo T1H, chấm h GIỮ đúng chỗ gốc (`giu_goc`, QA), O, chấm x, mọi đỉnh như gốc.
    B3, B1, B2 = (250, 523), (48, 418), (415, 418)
    O, Xt, LH = (190.7, 445.6), (190.9, 167.9), 432 - 142                                 # O, h đo trên gốc; độ dài ảnh đường cao T1H
    M = M3.Mo(F)
    M.khung_vec(B3, V(B3, B1, r2), V(B3, B2, r2), (0, -LH / r3))                       # e1 ∥ B3B1, e2 ∥ B3B2 (cạnh góc vuông a√2), e3 ∥ Ox (h = a√3)
    M.dat('B3', (0, 0, 0), do=B3); M.dat('B1', (r2, 0, 0), do=B1); M.dat('B2', (0, r2, 0), do=B2); M.mat_phang('day', 'B1', 'B2', 'B3')
    M.dat('P1', (0, 0, r3)); M.dat('P2', (1, 0, r3)); M.dat('P3', (0, 1, r3)); M.mat_phang('tren', 'P1', 'P2', 'P3')
    M.nang('O', O, 'day'); M.vec('Xh', 'O', (0, 0, r3), do=Xt)                          # h = trục gặp mặt trên (gốc vẽ thấp hơn 12 px)
    M.nang('T1', (97, 142), 'tren')                                                     # cạnh bên đo MỘT lần (T1), các đỉnh trên dựng
    M.tinh_tien('T2', 'B2', 'B1', 'T1', do=(465, 143)); M.tinh_tien('T3', 'B3', 'B1', 'T1', do=(298, 247))
    M.chan_mp('H', 'T1', 'day', do=(98, 432))                                           # chân đường cao: DỰNG trong 3D (gốc: trong mặt đáy, dưới B1B2)
    M.tren_dt('S1', 'B1', 'T1', do=(70, 300)); ts = M.lin['S1'][2]; M.tren_dt('S2', 'B2', 'T2', t=ts, do=(438, 300)); M.tren_dt('S3', 'B3', 'T3', t=ts, do=(270, 403))   # thiết diện: cùng t trên ba cạnh bên
    M.tren_dt('J', 'T1', 'T2', do=(456, 144))      # gốc tự mâu thuẫn: cạnh T3T2 gặp cạnh T1T2 cách đỉnh T2 9 px (T2 đo theo cạnh bên B2T2) -> vẽ như gốc
    M.mat_phang('tdien', 'S1', 'S2', 'S3'); M.giao_dt_mp('Xs', 'O', 'Xh', 'tdien', do=(190, 320))
    M.nang('K', (140, 444), 'day')                                                      # hướng cạnh dấu góc vuông trong mặt đáy (như gốc: H -> (119; 438), kéo dài)
    M.giao_anh('Xm', 'O', 'Xh', 'T1', 'T3')                                             # trục ra sau cạnh T1T3 trên ảnh: đổi đứt -> liền
    M.vec('Xd', 'O', (0, 0, -25 / (LH / r3)))                                               # đầu dưới trục (đứt), 25 px dưới O
    gv = M.goc_vuong('H', 'T1', 'K', 24)                                                # cạnh dấu ≈ 24 px như gốc (27 px theo đường cao, 22 px trong đáy)
    H.to_poly([m(M.px(n)) for n in ('T1', 'J', 'T3')], xam_cua='#ACDFED')              # hình toán: xám cùng độ sáng màu gốc (G0.2)
    H.to_poly([m(M.px(n)) for n in ('B1', 'B2', 'B3')], xam_cua='#B3D6E0')
    H.to_poly([m(M.px(n)) for n in ('S1', 'S2', 'S3')], 'pattern={Hatch[angle=0,distance=2pt,line width=0.25pt]},pattern color=black!60')
    L(M, ['T1', 'T2']); L(M, ['J', 'T3', 'T1']); L(M, ['T1', 'B1']); L(M, ['T2', 'B2']); L(M, ['T3', 'B3'])
    L(M, ['B1', 'B3', 'B2']); L(M, ['B1', 'B2'], 'phu'); L(M, ['S2', 'S3', 'S1']); L(M, ['S1', 'S2'], 'phu')
    L(M, ['T1', 'H'], 'phu'); H.duong([m(p) for p in gv], 'canh')
    H.duong([m(M.px('Xd')), m(M.px('Xm'))], 'phu')
    AX(M.px('Xm'), (190, 48), 'line width=0.5pt,-{Stealth[length=1.3mm,width=1.0mm]}')   # hình in nhỏ (148,8 pt): mũi chuẩn 2,2 mm to gấp đôi mũi gốc, đè nhãn x
    for n in ('Xh', 'Xs', 'O'): DOT(M, n, 1.6)                                          # bán kính chấm gốc ≈ 6,5 px × 0,246 pt/px
    cong = [((1 - t) ** 2 * 492 + 2 * t * (1 - t) * 409 + t * t * 356, (1 - t) ** 2 * 264 + 2 * t * (1 - t) * 269 + t * t * 322) for t in [i / 30 for i in range(31)]]
    H.duong([m(p) for p in cong], 'mdb canh,-{Stealth[length=1.6mm]}')
    for p, txt in [((216, 61), 'x'), ((219, 170), 'h'), ((118, 226), 'h'), ((208, 331), 'x'), ((157, 447), 'O'), ((291, 456), 'S'), ((542, 261), 'S(x)')]:
        T(p, f'${txt}$', 10.9)
    H.mo(M)
    for a, b in (('B1', 'T1'), ('B2', 'T2'), ('B3', 'T3')): assert math.dist(M.X[b] - M.X[a], M.X['T1'] - M.X['B1']) < 1e-9
    assert abs(M.X['H'][2]) < 1e-12 and math.dist(M.X['H'][:2], M.X['T1'][:2]) < 1e-12        # H thuộc đáy, T1H thẳng đứng

if F == 'FIG006':   # Ví dụ 5 lời giải: cốc trụ, nước là hình nêm qua đường kính EF của đáy và điểm S trên miệng
    c1, c0, rx, ry = (255.5, 367), (255.5, 93), 102.5, 34                                  # tâm đáy, tâm miệng, nửa trục elip (đo)
    M = M3.Mo(F)
    M.khung_vec(c1, (rx, 0), (0, ry), V(c1, c0))                                            # bán kính ⟂ bán kính (liên hợp), e3 = trục cốc
    M.dat('O', (0, 0, 0)); M.dat('O2', (0, 0, 1)); M.tron('day', 'O', 1); M.tron('mieng', 'O2', 1)
    M.tren_tron('S', 'mieng', do=(153, 93)); M.tren_tron('E', 'day', do=(219, 400)); M.doi_xung('F', 'E', 'O', do=(289.7, 335.9))   # F: giao đường tâm nét đứt EF (donet.canh) với đáy
    M.tren_dt('C', 'E', 'F', do=(238.0, 383.5))  # tâm chấm C đo bằng máy (soi.dac_trung); gốc: C cách đường tâm EF 0,6 px                                                 # C THUỘC đường kính EF (lỗi 06n: đo rời)
    M.tren_tron('B', 'day', do=(166, 385)); M.vec('Bz', 'B', (0, 0, 1))
    M.tren_dt('A', 'B', 'Bz', do=(166, 155))                                                # A thẳng đứng trên B
    M.mat_phang('nuoc', 'S', 'E', 'F')
    H.to_poly([m(M.px(n)) for n in ('A', 'B', 'C')], xam_cua='#CCFFCC')
    H.duong([m(p) for p in M.elip('mieng')], 'canh'); H.duong([m(p) for p in M.elip('day', 180, 0, 180)], 'canh')
    H.duong([m(p) for p in M.elip('day', 180, 180, 360)], 'phu')
    H.duong([m((358, 93)), m((358, 367))], 'canh')
    AX((153, 367), (153, 26)); H.duong([m((153, 367)), m((358, 367))], 'phu'); AX((358, 367), (460, 367)); AX((153, 367), (52, 402))
    L(M, ['S', 'A', 'E']); L(M, ['A', 'B']); L(M, ['B', 'C'], 'phu'); L(M, ['E', 'F'], 'phu'); L(M, ['S', 'C'], 'phu'); L(M, ['S', 'O'], 'phu'); L(M, ['S', 'F'], 'phu')
    for n in ('A', 'B', 'C'): DOT(M, n, 2.2)
    for p, txt in [((143, 157), 'A'), ((167, 405), 'B'), ((258, 384), 'C'), ((133, 24), 'z'), ((462, 348), 'y'), ((32, 385), 'x')]:
        T(p, f'${txt}$', 14.5)
    T((221, 369), '$\\alpha$', 9)                                                         # α gốc nhỏ hơn (cao chữ x 8 px)
    H.mo(M)
    assert abs(M.X['A'][0] - M.X['B'][0]) < 1e-12 and abs(M.X['A'][1] - M.X['B'][1]) < 1e-12   # AB ⟂ đáy
    assert abs(float(abs(M.X['C'][:2] @ [M.X['E'][1], -M.X['E'][0]]))) < 1e-12                 # C thuộc EF

if F in ('FIG002', 'FIG004'):   # Ví dụ 1 / Ví dụ 3: hình hộp ABCD.A'B'C'D' (lăng trụ), Ox ⟂ đáy qua O, thiết diện tại x ∥ đáy
    # hình hộp khớp bình phương tối thiểu từ 8 đỉnh = giao các đường tâm mực (donet.canh + giao; lệch ≤ 3,4 px FIG002, ≤ 6,3 px FIG004)
    FIT = {'FIG002': ((168.93, 458.79), (237.09, 0.14), (87.95, -67.68), (-115.63, -287.49)),
           'FIG004': ((321.94, 851.63), (422.51, 0.27), (156.52, -120.57), (-205.84, -512.32))}[F]
    DO = {'FIG002': dict(A=(166.06, 459.16), B=(408.92, 459.11), C=(490.73, 390.8), D=(260.07, 391.03), Ap=(49.96, 170.69), Bp=(293.68, 171.52), Cp=(375.37, 103.97), Dp=(144.24, 103.97),
                         O=(276.4, 436.5), Xh=(275.6, 129.8), X=(275.0, 283.8), Xt=(276.3, 12), Xd=(276.3, 505)),
          'FIG004': dict(A=(317.06, 852.45), B=(748.92, 852.44), C=(895.32, 730.31), D=(484.51, 730.72), Ap=(110.22, 338.07), Bp=(544.89, 339.46), Cp=(690.02, 219.6), Dp=(277.3, 219.49),
                         O=(515.9, 809.8), Xh=(514.0, 262.0), X=(514.0, 539.0), Xt=(514.4, 58), Xd=(514.4, 934))}[F]
    o, e1, e2, e3 = (np.array(v) for v in FIT)
    e3v = np.array(DO['Xh']) - np.array(DO['O'])                                   # ảnh vectơ đơn vị thẳng đứng (Ox ⟂ đáy, mặt trên z = 1)
    p_, q_ = np.linalg.solve(np.array([e1, e2]).T, e3 - e3v)                       # cạnh bên = p e1 + q e2 + e3 (lăng trụ xiên)
    M = M3.Mo(F)
    M.khung_vec(tuple(o), tuple(e1), tuple(e2), tuple(e3v))
    for n, xyz in dict(A=(0, 0, 0), B=(1, 0, 0), C=(1, 1, 0), D=(0, 1, 0)).items(): M.dat(n, xyz, do=DO[n])
    M.mat_phang('day', 'A', 'B', 'C')
    M.vec('Ap', 'A', (p_, q_, 1), do=DO['Ap'])
    for n in 'BCD': M.tinh_tien(n + 'p', n, 'A', 'Ap', do=DO[n + 'p'])
    M.mat_phang('tren', 'Ap', 'Bp', 'Cp')
    M.nang('O', DO['O'], 'day'); M.vec('Xh', 'O', (0, 0, 1), do=DO['Xh'])                # h: trục Ox gặp mặt trên
    M.tren_dt('X', 'O', 'Xh', do=DO['X'])
    M.vec('X1', 'X', (1, 0, 0)); M.vec('X2', 'X', (0, 1, 0)); M.mat_phang('td', 'X', 'X1', 'X2')   # thiết diện ∥ đáy qua x
    for n in 'ABCD': M.giao_dt_mp('S' + n, n, n + 'p', 'td')
    M.tren_dt('Xt', 'O', 'Xh', do=DO['Xt']); M.tren_dt('Xd', 'O', 'Xh', do=DO['Xd'])
    M.giao_anh('Xm', 'Xd', 'O', 'A', 'B')                                              # trục ra khỏi khối dưới cạnh AB: đứt -> liền
    for q4 in (('Ap', 'Bp', 'Cp', 'Dp'), ('SA', 'SB', 'SC', 'SD'), ('A', 'B', 'C', 'D')):
        H.to_poly([m(M.px(n)) for n in q4], xam_cua='#DFDFDF')
    L(M, ['Ap', 'Bp', 'Cp', 'Dp', 'Ap']); L(M, ['Ap', 'A', 'B', 'C', 'Cp']); L(M, ['B', 'Bp'])
    L(M, ['A', 'D', 'C'], 'phu'); L(M, ['D', 'Dp'], 'phu')
    L(M, ['SA', 'SB', 'SC']); L(M, ['SC', 'SD', 'SA'], 'phu')
    L(M, ['Ap', 'Xh']); L(M, ['A', 'O'], 'phu'); L(M, ['SA', 'X'], 'phu')
    L(M, ['Xd', 'Xm']); L(M, ['Xm', 'Xh'], 'phu'); AX(M.px('Xh'), M.px('Xt'))
    for n in ('O', 'X', 'Xh'): DOT(M, n, 1.5 if F == 'FIG002' else 1.3)
    cv = {'FIG002': ((514, 262.5), (438, 278.0), (352, 268.3)), 'FIG004': ((889, 514.3), (750, 528.6), (644, 511.5))}[F]
    cp = tuple(2 * np.array(cv[1]) - (np.array(cv[0]) + np.array(cv[2])) / 2)
    H.duong([m(tuple((1 - t) ** 2 * np.array(cv[0]) + 2 * t * (1 - t) * np.array(cp) + t * t * np.array(cv[2]))) for t in np.linspace(0, 1, 31)], 'mdb canh,-{Stealth[length=1.6mm]}')
    LAB = {'FIG002': (14.6, [((18.5, 176), "A'"), ((120, 86), "D'"), ((151, 482), 'A'), ((321, 177.5), "B'"), ((388.5, 90), "C'"), ((415, 483), 'B'),
                             ((514, 390.5), 'C'), ((238, 382), 'D'), ((563, 257), 'S(x)'), ((305, 20), 'x'), ((291, 118), 'h'), ((298, 265), 'x'), ((302, 430), 'O')]),
           'FIG004': (11.7, [((59, 345), "A'"), ((234.5, 185), "D'"), ((294.5, 890.5), 'A'), ((594, 349), "B'"), ((707, 193), "C'"), ((759.5, 894.5), 'B'),
                             ((932, 728), 'C'), ((445, 713.5), 'D'), ((1028, 485), 'S(x)'), ((565, 69), 'x'), ((566, 231.5), 'h'), ((554.5, 507.5), 'x'), ((561.5, 801.5), 'O')])}[F]
    HEP = {}
    GAN = {"A'": 'Ap', "B'": 'Bp', "C'": 'Cp', "D'": 'Dp', 'A': 'A', 'B': 'B', 'C': 'C', 'D': 'D'}   # nhãn đỉnh đi theo đỉnh khi nắn (cùng vectơ dời)
    dl = lambda t: np.array(M.px(GAN[t])) - np.array(DO[GAN[t]]) if t in GAN else np.zeros(2)
    for p, txt in LAB[1]: T(tuple(np.array(p) + dl(txt)), f'${txt}$', HEP.get(txt, LAB[0]))   # tâm chữ = tâm khối chữ xanh trên gốc, cỡ = chiều cao chữ hoa gốc (khung.py)
    H.mo(M)
    for n in 'BCD': assert np.allclose(M.X[n + 'p'] - M.X[n], M.X['Ap'] - M.X['A'])

if F == 'FIG001':   # Lý thuyết: vật thể giữa hai mặt phẳng x = a, x = b (⟂ Ox); thiết diện S(x) trong mặt phẳng ⟂ Ox
    import donet as DN
    a_ = np.asarray(__import__('PIL.Image', fromlist=['Image']).open(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png').convert('RGB'), int)
    sat = a_.max(2) - a_.min(2); xanh = (a_[..., 2] > 180) & (sat > 90)
    VAT = DN.vien(xanh, chon=lambda st: st[4] > 5000)                                   # vật thể: đường bao miền tô gốc (không làm trơn đổi dáng, không viền)
    TD = [DN.vien(xanh & (a_[..., 0] < 45), lech=1.6, chon=lambda st, x0=x0, x1=x1: st[0] >= x0 and st[0] + st[2] <= x1 and st[4] > 300)
          for x0, x1 in ((190, 280), (380, 460), (540, 650))]                           # ba thiết diện: biên miền tô đậm
    O = (96.65, 339.6); ey = (0.829, -0.559)                                            # O = giao Ox, Oz; phương Oy = phương cạnh xiên của 3 mặt phẳng (6 cạnh, ∥ Oy)
    M = M3.Mo(F)
    M.khung_vec(O, (1, 0), ey, (0, -1))
    M.dat('O', (0, 0, 0)); M.vec('Ex', 'O', (1, 0, 0)); M.vec('Ey', 'O', (0, 1, 0)); M.vec('Ez', 'O', (0, 0, 1))
    MP = [(233.21, 187.51, 290.31, 122.96, 426.79), (415.68, 364.4, 467.3, 122.94, 427.07), (588.85, 537.7, 640.4, 122.58, 426.23)]   # x vạch đứt, x cạnh trái/phải, y góc trên/dưới trái (đường tâm nét, donet)
    TRy, BRy = (54.1, 53.67, 53.31), (357.57, 357.09, 357.15)
    for i, (xa, xl, xr, yt, yb) in enumerate(MP):
        a = xa - O[0]; y0, y1 = (xl - xa) / ey[0], (xr - xa) / ey[0]
        z0, z1 = O[1] + y0 * ey[1] - yb, O[1] + y0 * ey[1] - yt                       # ảnh: y_px = O_y + y·ey_y − z
        for n, (yy, zz), do in (('BL', (y0, z0), (xl, yb)), ('TL', (y0, z1), (xl, yt)), ('TR', (y1, z1), (xr, TRy[i])), ('BR', (y1, z0), (xr, BRy[i]))):
            M.dat(f'{n}{i}', (a, yy, zz), do=do)
        M.mat_phang(f'mp{i}', f'BL{i}', f'TL{i}', f'TR{i}')
        M.dat(f'A{i}', (a, 0, 0))
        ys = DN.cat_dung(VAT, xr); M.tren_dt(f'R{i}a', f'BR{i}', f'TR{i}', do=(xr, ys[-1])); M.tren_dt(f'R{i}b', f'BR{i}', f'TR{i}', do=(xr, ys[0]))   # cạnh sau trong vật thể: đứt
        yd = DN.cat_dung(TD[i], xa)[-1]; M.dat(f'D{i}', (a, 0, O[1] - yd), do=(xa, yd))   # đầu đoạn đứt = điểm thấp nhất của thiết diện trên vạch x = a (chạm biên)
    H.to_poly([m(p) for p in VAT], xam_cua='#50BAE7')
    for t, c in zip(TD, ('#04ADED', '#0DABEA', '#01ADF1')): H.to_poly([m(p) for p in t], mau=K.xam(c, lech=-8))   # gốc: thiết diện đậm hơn vật thể (cùng độ sáng L* -> tách 8 mức, giữ thứ tự)
    for t in TD:                                                                     # biên thiết diện: nửa trái liền, nửa phải đứt (như gốc)
        i0, i1 = sorted((min(range(len(t) - 1), key=lambda i: t[i][1]), max(range(len(t) - 1), key=lambda i: t[i][1])))
        a1, a2 = t[i0:i1 + 1], t[i1:-1] + t[:i0 + 1]
        trai, phai = (a1, a2) if np.mean([q[0] for q in a1]) < np.mean([q[0] for q in a2]) else (a2, a1)
        H.duong([m(p) for p in trai], 'canh'); H.duong([m(p) for p in phai], 'phu')
    for i in range(3):
        L(M, [f'R{i}a', f'BR{i}', f'BL{i}', f'TL{i}', f'TR{i}', f'R{i}b']); L(M, [f'R{i}b', f'R{i}a'], 'phu'); L(M, [f'D{i}', f'A{i}'], 'phu')
    AX((10, O[1]), (713, O[1])); AX((O[0], 425), (O[0], 30))
    yo = lambda x: O[1] + (x - O[0]) * ey[1] / ey[0]
    AX((32, yo(32)), (171, yo(171)))
    H.duong([m((431, 155)), m((416.5, 237))], 'mdb canh,-{Stealth[length=1.6mm]}')
    for p, txt in [((121.5, 39.5), 'z'), ((146.5, 279.5), 'y'), ((119.5, 363), 'O'), ((237.5, 366), 'a'), ((418, 366), 'x'), ((591.5, 363), 'b'),
                   ((702, 366), 'x'), ((428.5, 126), 'S(x)')]:
        T(p, f'${txt}$', 16.9)
    H.mo(M)
    for i in range(3): assert abs(M.X[f'A{i}'][1]) < 1e-12 and np.allclose(M.X[f'BL{i}'][0], M.X[f'TR{i}'][0])

if F == 'FIG005':   # Ví dụ 5 đề (MINH HỌA): cốc trụ đứng có nước; cốc nghiêng, nước chạm miệng tại S, mặt nước qua đường kính EF của đáy
    import donet as DN
    E2 = lambda c, a, b, t0, t1, n=120: [(c[0] + a * math.cos(math.radians(t)), c[1] + b * math.sin(math.radians(t))) for t in np.linspace(t0, t1, n + 1)]
    # cốc đứng (không có quan hệ toán): elip khớp mực gốc (donet.elip_khop), ba elip cùng bán trục của elip miệng (cùng một trụ)
    cx, rx, ry, yt, ym, yd = 114.55, 98.4, 38.4, 50.81, 310.13, 394.14
    H.to_poly([m(p) for p in E2((cx, ym), rx, ry, 180, 360) + E2((cx, yd), rx, ry, 0, 180)], mau='#00ABCB')
    H.duong([m(p) for p in E2((cx, yt), rx, ry, 0, 360, 240)], 'canh')
    H.duong([m((cx - rx, yt)), m((cx - rx, yd))], 'canh'); H.duong([m((cx + rx, yt)), m((cx + rx, yd))], 'canh')
    for y in (ym, yd): H.duong([m(p) for p in E2((cx, y), rx, ry, 0, 180)], 'canh'); H.duong([m(p) for p in E2((cx, y), rx, ry, 180, 360)], 'phu')
    # cốc nghiêng: mô hình 3D — khung = hai bán kính vuông góc (bán trục elip đáy/miệng, khớp mực, lấy trung bình) + trục cốc
    c1, c0 = np.array((309.4, 338.8)), np.array((582.69, 220.47))
    g_ = math.radians((164.22 + 164.35) / 2); a1, a2 = (49.61 + 49.29) / 2, (115.13 + 114.45) / 2
    v1, v2, v3 = a1 * np.array([math.cos(g_), math.sin(g_)]), a2 * np.array([-math.sin(g_), math.cos(g_)]), c0 - c1
    M = M3.Mo(F)
    M.khung_vec(tuple(c1), tuple(v1), tuple(v2), tuple(v3))
    M.dat('O', (0, 0, 0)); M.dat('O2', (0, 0, 1)); M.tron('day', 'O', 1); M.tron('mieng', 'O2', 1)
    cr = lambda u, w: u[0] * w[1] - u[1] * w[0]
    th = math.atan2(cr(v2, v3), cr(v1, v3)); TH = sorted((th, th + math.pi), key=lambda t: (c1 + v1 * math.cos(t) + v2 * math.sin(t))[1])   # tiếp điểm đường sinh biên (trên, dưới)
    for n, t in zip(('Tt', 'Td'), TH): M.dat(n, (math.cos(t), math.sin(t), 0))
    M.tinh_tien('Tt2', 'Tt', 'O', 'O2', do=(550, 111)); M.tinh_tien('S', 'Td', 'O', 'O2', do=(615, 328))     # S = điểm thấp nhất của miệng (nước chạm miệng)
    M.tren_tron('E', 'day', do=(322, 255)); M.doi_xung('F', 'E', 'O', do=(297, 424)); M.mat_phang('nuoc', 'E', 'F', 'S')
    ang = lambda n: math.atan2(M.X[n][1], M.X[n][0])
    # mặt nước: gốc KHÔNG là giao của mặt phẳng EFS với mặt trụ (S lệch E 129° trên đường tròn, đúng phải 90° để S là điểm cao nhất
    # của mặt nước) -> hai cung mặt nước BÁM NÉT GỐC (G0.4: vẽ như gốc + QA), đầu mút ghim vào E, F, S của mô hình
    import tay
    a_ = np.asarray(__import__('PIL.Image', fromlist=['Image']).open(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png').convert('RGB'), float)
    xanh = (a_[..., 2] > 150) & (a_.max(2) - a_.min(2) > 100); g_ = a_.mean(2)
    pE, pF, pS = M.px('E'), M.px('F'), M.px('S')
    tren = [pE] + [(x, float(np.nonzero(xanh[:, x])[0].min()) - 0.5) for x in range(int(pE[0]) + 6, int(pS[0]) - 6, 3)] + [pS]
    duoi, y = [pF], pF[1]
    for x in range(int(pF[0]) + 6, 536, 3):                                          # nét liền F -> S: bám vệt đậm liên tục (tách khỏi đường sinh)
        ys = np.arange(int(y) - 6, int(y) + 3); y = float(ys[np.argmin(g_[ys, x])]); duoi.append((x, y))
    duoi.append(pS)
    tren, duoi = tay.tron(tren, 1.2), tay.tron(duoi, 1.2)
    tTd = ang('Td'); dg = lambda t: math.degrees(t) % 360
    goc_day = sorted([dg(TH[0]), dg(TH[1])])
    mid = math.radians((goc_day[0] + goc_day[1]) / 2); ngoai = np.dot(v1 * math.cos(mid) + v2 * math.sin(mid), v3) < 0
    lien = (goc_day[0], goc_day[1]) if ngoai else (goc_day[1], goc_day[0] + 360)                               # nửa đáy phía ngoài: liền
    dut = (goc_day[1], goc_day[0] + 360) if ngoai else (goc_day[0], goc_day[1])
    dF, dTd = dg(ang('F')), dg(tTd)
    lo, hi = lien[0] - 1e-6, lien[1] + 1e-6; f_ = dF if lo <= dF <= hi else dF + 360; d_ = dTd if lo <= dTd <= hi else dTd + 360
    vien = list(tren) + [M.px('Td')] + M.elip('day', 60, d_, f_) + [M.px('F')]
    H.to_poly([m(p) for p in vien], mau='#00ABCB')
    H.duong([m(p) for p in M.elip('day', 180, *lien)], 'canh'); H.duong([m(p) for p in M.elip('day', 180, *dut)], 'phu')
    H.duong([m(p) for p in M.elip('mieng', 360, 0, 360)], 'canh')
    L(M, ['Tt', 'Tt2']); L(M, ['Td', 'S'])
    H.duong([m(p) for p in tren], 'phu'); H.duong([m(p) for p in duoi], 'canh')
    L(M, ['E', 'F'], 'phu'); L(M, ['O', 'S'], 'phu')
    H.mo(M)

H.ghi(GOI, F, 'G0: mô hình 3D (mohinh3d), màu + cỡ chữ theo gốc')
