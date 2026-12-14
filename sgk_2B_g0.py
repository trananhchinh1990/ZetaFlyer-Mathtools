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
WPT = {'FIG001': 291.7, 'FIG002': 206.8, 'FIG003': 148.8, 'FIG004': 211.2, 'FIG005': 213.2, 'FIG006': 258.1,
       'FIG007': 247.6, 'FIG008': 305.1, 'FIG009': 211.8, 'FIG010': 278.6, 'FIG011': 306.1,
       'FIG012': 136.5, 'FIG013': 195.0, 'FIG014': 380.8, 'FIG015': 114.1, 'FIG016': 116.2}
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
    H.duong([m(p) for p in M.elip('mieng')], 'canh'); H.duong([m(p) for p in M.elip('day', 180, 0, 180)], 'canh')
    H.duong([m(p) for p in M.elip('day', 180, 180, 360)], 'phu')
    H.to_poly([m(M.px(n)) for n in ('A', 'B', 'C')], xam_cua='#CCFFCC'); H.L.append(H.L.pop(H._nf - 1)); H._nf -= 1   # [07q] gốc: miền ABC CHE nửa sau elip đáy (soi sau ô B) -> tô sau nét đứt đó, trước các nét khác
    H.duong([m((358, 93)), m((358, 367))], 'canh')
    AX((153, 367), (153, 26)); H.duong([m((153, 367)), m((358, 367))], 'phu'); AX((358, 367), (460, 367)); AX((153, 367), (52, 402))
    L(M, ['S', 'A', 'E']); L(M, ['A', 'B']); L(M, ['B', 'C'], 'phu'); L(M, ['E', 'F'], 'phu'); L(M, ['A', 'C'], 'phu'); L(M, ['S', 'O'], 'phu'); L(M, ['S', 'F'], 'phu')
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


def bam_net(ink, guide, band=(12, 9, 6, 4, 3, 3), lap=None):
    """[07f] bám ĐƯỜNG TÂM nét gốc cho cung tự do (không công thức): trên mỗi pháp tuyến lấy ĐOẠN MỰC GẦN TÂM NHẤT trong dải (dải thu dần
    12 -> 3 px, không nhảy sang nét khác), trọng tâm mực của đoạn đó; chỗ không có mực giữ đường dẫn; làm trơn nhẹ. Trả list (x, y)."""
    from scipy import ndimage
    g = np.array(guide, float)
    for bd in band:
        out = g.copy()
        for i in range(len(g)):
            d = g[min(i + 1, len(g) - 1)] - g[max(i - 1, 0)]; d = d / np.linalg.norm(d); nv = np.array([-d[1], d[0]])
            off = np.arange(-bd, bd + .01, .5); xy = g[i][None] + off[:, None] * nv[None]
            v = ndimage.map_coordinates(ink, [xy[:, 1], xy[:, 0]], order=1); on = v > .35
            if not on.any(): continue
            lb, n = ndimage.label(on); best = min(range(1, n + 1), key=lambda k: np.abs(off[lb == k]).min())
            sel = lb == best; out[i] = g[i] + nv * (off[sel] * v[sel]).sum() / v[sel].sum()
        k = np.ones(5) / 5; o2 = out.copy()
        o2[2:-2, 0] = np.convolve(out[:, 0], k, 'valid'); o2[2:-2, 1] = np.convolve(out[:, 1], k, 'valid'); g = o2
    return [tuple(p) for p in g]


if F == 'FIG007':   # Ví dụ 6: lều parabol rộng 3, dài 6, cao 2 — MINH HỌA (gốc đen trắng)
    import donet as DN, tay
    ink = DN.anh(str(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png'))
    P1, P2, Q1, Q2 = (52.97, 315.92), (287.11, 336.62), (391.11, 154.15), (624.79, 174.51)   # giao các đường tâm nét (donet.canh): hình bình hành khớp 0,5 px
    O = tuple((np.array(P1) + np.array(P2)) / 2); Tv = V(P1, Q1); HY = -144.0
    M = M3.Mo(F)
    M.khung_vec(O, V(O, P2), Tv, (0, HY))                                             # e1 theo nửa đáy, e2 theo chiều dài lều, e3 = chiều cao
    M.dat('P1', (-1, 0, 0), do=P1); M.dat('P2', (1, 0, 0), do=P2); M.dat('Q1', (-1, 1, 0), do=Q1); M.dat('Q2', (1, 1, 0), do=Q2)
    M.dat('Ht', (0, 0, 1)); M.dat('Hs', (0, 1, 1)); M.mat_phang('truoc', 'P1', 'P2', 'Ht'); M.mat_phang('sau', 'Q1', 'Q2', 'Hs')
    M.nang('S', (180.5, 182.8), 'truoc'); M.nang('S2', (514.2, 18.5), 'sau')           # hai đầu nét sống mái = chỗ tiếp xúc với hai cung (gốc: không ∥ tịnh tiến 1,5°, vẽ như gốc)
    from scipy import ndimage, optimize
    dt = ndimage.distance_transform_edt(~(ink > .45))                                   # khoảng cách tới mực gốc
    def cung(off, ten):                                                                 # cung KHỚP mực gốc: P(t) = O + off + t·a + (1 − |t|^p)·(hx, hy), t ∈ [−1, 1] (đầu mút = đỉnh dựng, không ghim)
        a_ = np.array(V(O, P2)); t_ = np.linspace(-1, 1, 200); mid = (t_ > -.98) & (t_ < .98)
        crv = lambda q, n=200: np.c_[O[0] + off[0] + np.linspace(-1, 1, n) * a_[0] + (1 - np.abs(np.linspace(-1, 1, n)) ** q[2]) * q[0],
                                     O[1] + off[1] + np.linspace(-1, 1, n) * a_[1] + (1 - np.abs(np.linspace(-1, 1, n)) ** q[2]) * q[1]]
        cost = lambda q: float(np.mean(ndimage.map_coordinates(dt, [crv(q)[mid, 1], crv(q)[mid, 0]], order=1) ** 2))
        r = min((optimize.minimize(cost, (0, HY, p0), method='Nelder-Mead', options=dict(xatol=.01, fatol=1e-6, maxiter=2000)) for p0 in (1.5, 1.8, 2.0)), key=lambda r: r.fun)
        d = ndimage.map_coordinates(dt, [crv(r.x)[:, 1], crv(r.x)[:, 0]], order=1)
        print(f'cung {ten}: hx={r.x[0]:.2f} hy={r.x[1]:.2f} p={r.x[2]:.3f} · lệch mực rms {np.sqrt(r.fun):.2f} px, tối đa {d.max():.1f} px'); assert d.max() < 3.5
        return [tuple(q) for q in crv(r.x)]
    CT, CS = cung(np.zeros(2), 'trước'), cung(np.array(Tv), 'sau')                      # gốc: hai cung KHÔNG tịnh tiến khít (lệch tới 4,4 px) -> mỗi cung khớp riêng, như gốc (G0.4)
    H.duong([m(p) for p in CT], 'canh'); H.duong([m(p) for p in CS], 'canh')
    L(M, ['S', 'S2'], 'dothi'); L(M, ['P1', 'P2'], 'dothi'); L(M, ['P2', 'Q2'], 'dothi')
    L(M, ['P1', 'Q1'], 'phu'); L(M, ['Q1', 'Q2'], 'phu')
    H.mo(M)
    assert np.allclose(M.X['Q1'] - M.X['P1'], M.X['Q2'] - M.X['P2'])

if F == 'FIG008':   # Ví dụ 6 lời giải: lều parabol, hệ Oxyz, thiết diện hình chữ nhật S(x) (gạch 45°); gốc: O lệch giữa chân lều 13 px
    import donet as DN
    from scipy import ndimage, optimize
    ink = DN.anh(str(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png')); dt = ndimage.distance_transform_edt(~(ink > .45))
    # đỉnh = giao các đường tâm nét (donet.canh + giao); hệ trục: x ∥ P1P2, y ∥ P1Q1, z ≈ đứng (nghiêng 1,3°)
    P1, P2, Q1, Q2 = (123.97, 417.97), (384.57, 504.49), (645.41, 242.84), (904.21, 331.26)
    O, Ap = (239.0, 456.9), (244.12, 230.43)
    S0, S1, S2, S3 = (296.52, 476.06), (817.52, 302.31), (296.49, 273.4), (817.49, 99.62)
    Tv = V(P1, Q1); Hh = V(O, Ap); sl = math.dist(P1, O) / math.dist(O, P2)
    M = M3.Mo(F)
    M.khung_vec(O, V(O, P2), Tv, Hh)                                                    # e1: O -> P2 (= 1), e2 = chiều dài lều (Q1 − P1 = 1), e3 = O -> đỉnh cung trước
    M.dat('P1', (-sl, 0, 0), do=P1); M.dat('P2', (1, 0, 0), do=P2); M.dat('Q1', (-sl, 1, 0), do=Q1); M.dat('Q2', (1, 1, 0), do=Q2)
    M.dat('O', (0, 0, 0)); M.dat('Ap', (0, 0, 1), do=Ap); M.vec('Aq', 'Ap', (0, 1, 0))
    M.tren_dt('S0', 'O', 'P2', do=S0); M.tinh_tien('S1', 'S0', 'P1', 'Q1', do=S1)       # thiết diện tại x: S0, S1 trên Ox; S2, S3 trên cung (chiều cao đo trên gốc)
    zc = (S0[1] - S2[1]) / (O[1] - Ap[1]); M.vec('S2', 'S0', (0, 0, zc), do=S2); M.tinh_tien('S3', 'S2', 'P1', 'Q1', do=S3)
    def cung(off, ten, H0):                                                             # cung KHỚP mực gốc: hai nửa 1 − |t|^p quanh đỉnh (p trái, p phải)
        def crv(q, n=120):
            tl, tr = np.linspace(-1, 0, n), np.linspace(0, 1, n)
            L_ = [(O[0] + off[0] + t * (O[0] - P1[0]) + (1 - abs(t) ** q[0]) * q[2], O[1] + off[1] + t * (O[1] - P1[1]) + (1 - abs(t) ** q[0]) * q[3]) for t in tl]
            R_ = [(O[0] + off[0] + t * (P2[0] - O[0]) + (1 - t ** q[1]) * q[2], O[1] + off[1] + t * (P2[1] - O[1]) + (1 - t ** q[1]) * q[3]) for t in tr[1:]]
            return np.array(L_ + R_)
        cost = lambda q: float(np.mean(ndimage.map_coordinates(dt, [crv(q)[6:-6, 1], crv(q)[6:-6, 0]], order=1) ** 2))
        r = min((optimize.minimize(cost, (a, a, *H0), method='Nelder-Mead', options=dict(xatol=.01, fatol=1e-6, maxiter=3000)) for a in (1.6, 2.0, 2.4)), key=lambda r: r.fun)
        c = crv(r.x); d = ndimage.map_coordinates(dt, [c[:, 1], c[:, 0]], order=1)
        print(f'cung {ten}: pT={r.x[0]:.2f} pP={r.x[1]:.2f} H=({r.x[2]:.1f}; {r.x[3]:.1f}) · lệch mực rms {np.sqrt(r.fun):.2f} px, tối đa {d.max():.1f} px'); assert d.max() < 3.5
        return [tuple(q) for q in c]
    CT, CS = cung(np.zeros(2), 'trước', Hh), cung(np.array(Tv), 'sau', Hh)
    H.to_poly([m(M.px(n)) for n in ('S0', 'S1', 'S3', 'S2')], 'pattern={Hatch[angle=45,distance=3pt,line width=0.5pt]},pattern color=black')   # gạch một chiều 45°, cách ~10 px gốc (đo)
    H.duong([m(p) for p in CT], 'canh'); H.duong([m(p) for p in CS], 'canh')
    L(M, ['Ap', 'Aq']); L(M, ['P1', 'P2'], 'dothi'); L(M, ['P2', 'Q2'])
    L(M, ['P1', 'Q1'], 'phu'); L(M, ['Q1', 'Q2'], 'phu')
    L(M, ['S0', 'S1', 'S3', 'S2', 'S0'])
    H.duong([m((15, 383)), m(M.px('P1'))], 'canh'); AX(M.px('P2'), (550, 559))     # Ox
    H.duong([m((100, 505)), m(M.px('O'))], 'canh'); H.duong([m(M.px('O')), m((870, 230))], 'phu'); AX((870, 230), (991, 188))               # Oy: trong lều đứt, ngoài liền
    H.duong([m((240, 560)), m(M.px('O'))], 'phu'); AX(M.px('O'), (244, 28))                                                                  # Oz
    H.nhan(*m((558, 312)), '$S(x)$', '', co=12.6)                                       # không nền trắng (quy định chung: nen=True chỉ khi gốc có nền)
    for p, txt in [((220, 482), 'O'), ((546, 545), 'x'), ((968, 222), 'y'), ((268, 46), 'z')]: T(p, f'${txt}$', 7)
    H.mo(M)


if F in ('FIG009', 'FIG010'):   # Ví dụ 7: đáy tròn x² + y² = 16, thiết diện ⟂ Ox là tam giác đều (FIG010 thêm hệ Oxyz)
    # đo bằng máy: elip đáy = donet.elip_khop (mực đen), vòm = elip khớp mực xanh nhạt (tâm thấp hơn tâm đáy ≈ 7 px: gốc, giữ), đỉnh tam giác = giao 3 cạnh (mực xanh đậm, donet.canh)
    PRM = {'FIG009': dict(O=(230.37, 191.4), a=218.15, b=71.73, D=(231.51, 198.11), da=218.41, db=173.93, A=(215.76, 262.33), B=(292.73, 31.24), C=(375.84, 139.19)),
           'FIG010': dict(O=(266.49, 321.38), a=218.33, b=71.74, D=(267.53, 328.21), da=218.45, db=174.06, A=(318.12, 389.21), B=(367.19, 172.59), C=(453.63, 284.68))}[F]
    Oc, a_, b_ = PRM['O'], PRM['a'], PRM['b']; A, B, C = PRM['A'], PRM['B'], PRM['C']
    phi = math.atan(-b_ * (C[0] - A[0]) / (a_ * (C[1] - A[1])))                       # cặp bán kính liên hợp (e1, e2) của elip đáy: e2 ∥ dây AC (AC ∥ Oy trên gốc)
    e1 = (a_ * math.cos(phi), b_ * math.sin(phi)); e2 = (a_ * math.sin(phi), -b_ * math.cos(phi))
    xy = np.linalg.solve(np.array([e1, e2]).T, np.array(A) - np.array(Oc)); y0 = abs(xy[1])
    Mid = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2); e3 = tuple(v / (math.sqrt(3) * y0) for v in V(Mid, B))   # B ngay trên trung điểm AC (gốc: lệch 3 px ngang), cao √3·y0
    M = M3.Mo(F)
    M.khung_vec(Oc, e1, e2, e3)
    M.dat('O', (0, 0, 0)); M.dat('X1', (1, 0, 0)); M.tron('day', 'O', 1)
    M.tren_tron('A', 'day', goc=math.degrees(math.atan2(*(np.linalg.solve(np.array([e1, e2]).T, np.array(A) - np.array(Oc))[::-1]))) % 360); M.chan_dt('H', 'A', 'O', 'X1'); M.doi_xung('C', 'A', 'H', do=C)                 # C đối xứng A qua Ox (cùng x, dây ⟂ Ox)
    M.vec('B', 'H', (0, 0, math.sqrt(3) * abs(M.X['A'][1])), do=B)                                               # AB = BC = CA: B cao √3·|y_A|
    dg = math.degrees(phi)
    def off_tam_giac(P, d):                                                            # tam giác dời ra (d > 0) / vào (d < 0) d px: đỉnh dời theo phân giác
        P = [np.array(x, float) for x in P]; c = sum(P) / 3; out = []
        for i in range(3):
            u, w = P[i - 1] - P[i], P[(i + 1) % 3] - P[i]; u, w = u / np.linalg.norm(u), w / np.linalg.norm(w)
            bis = -(u + w); bis = bis / np.linalg.norm(bis); sinh = math.sqrt((1 - u @ w) / 2)            # sin(nửa góc)
            out.append(tuple(P[i] + bis * d / sinh))
        return out
    TG = [M.px(n) for n in ('A', 'B', 'C')]
    H.to_poly([m(p) for p in off_tam_giac(TG, 0.8)], xam_cua='#42729D')                # viền gốc (xanh đậm #42729D, dày ~2 px) -> xám cùng độ sáng
    H.to_poly([m(p) for p in off_tam_giac(TG, -1.9)], xam_cua='#5B9BD5')               # ruột tam giác
    H.duong([m(p) for p in M.elip('day', 240, dg - 180, dg)], 'dothi' if F == 'FIG009' else 'mdb canh,line width=1.5pt'); H.duong([m(p) for p in M.elip('day', 240, dg, dg + 180)], 'phu')   # nửa trước liền đậm, nửa sau đứt
    Dc, da, db = PRM['D'], PRM['da'], PRM['db']; ye = 185.0 if F == 'FIG009' else 314.0                              # vòm: nửa elip trên, kết thúc ở y = 185 (gốc: nét xanh dừng tại đáy)
    tt = np.linspace(math.pi + math.asin(min(1, (Dc[1] - ye) / db)), 2 * math.pi - math.asin(min(1, (Dc[1] - ye) / db)), 200)
    H.duong([m((Dc[0] + da * math.cos(t), Dc[1] + db * math.sin(t))) for t in tt], 'canh')
    L(M, ['A', 'B', 'C', 'A'])
    if F == 'FIG010':
        H.duong([m((0, 318)), m((50, 318))], 'canh'); H.duong([m((50, 318)), m((482, 326))], 'phu'); AX((482, 326), (630, 334))                  # Ox: trong đáy đứt
        H.duong([m((122, 446)), m((194, 384))], 'canh'); H.duong([m((194, 384)), m((405, 192))], 'phu'); AX((405, 192), (506, 110))             # Oy: trong khối đứt
        H.duong([m((274, 446)), m((268, 154))], 'phu'); AX((268, 154), (255, 31))                                                               # Oz
        for p, txt in [((242, 304), 'O'), ((278, 21), 'z'), ((482, 104), 'y'), ((610, 350), 'x')]: T(p, f'${txt}$', 11)
    H.mo(M)
    assert abs(M.X['A'][0] - M.X['C'][0]) < 1e-12 and abs(M.X['A'][2]) < 1e-12 and abs(np.linalg.norm(M.X['B'] - M.X['A']) - np.linalg.norm(M.X['C'] - M.X['A'])) < 1e-9   # AC ⟂ Ox, tam giác đều

if F == 'FIG011':   # Ví dụ 8: chóp đỉnh O, đường cao trên Ox; thiết diện S0 (x = a), S(x), S1 (x = b) đồng dạng đáy S1 tỉ số x/b
    # đo máy (donet.canh + giao): O = giao trục x, z (155,5; 287,0); đáy S1 = 4 giao cạnh; ba thiết diện cùng tâm vị tự O (tỉ số đo trên gốc: X 0,645, S0 0,311)
    O = (155.6, 287.2); Q = [(642.5, 73.9), (809.6, 52.7), (727.6, 411.1), (561.9, 432.7)]; RX, R0 = 0.645, 0.311
    Bf = (642.5, 287.2)
    e1 = V(O, Bf); e2 = (64.6, -76.3); e3 = (0, -100.0)
    M = M3.Mo(F); M.khung_vec(O, e1, e2, e3)
    M.dat('O', (0, 0, 0)); M.dat('Bf', (1, 0, 0), do=Bf)
    for i, q in enumerate(Q):
        yz = np.linalg.solve(np.array([e2, e3]).T, np.array(q) - np.array(O) - np.array(e1)); M.dat(f'Q{i}', (1, yz[0], yz[1]), do=q)
    M.tren_dt('Xf', 'O', 'Bf', t=RX)
    for i in range(4): M.tren_dt(f'X{i}', 'O', f'Q{i}', t=RX)
    # S0 (x = a): gốc KHÔNG vị tự đúng đáy (lệch lên–trái ~2,5 px, đỉnh trái trên nhô khỏi cạnh O–Q0 3,9 px) -> vẽ như gốc (G0.4):
    # 4 đỉnh = giao 4 cạnh gốc (donet.canh + giao), nâng vào mặt phẳng x = a
    M.tren_dt('Yf', 'O', 'Bf', t=R0); M.vec('Yy', 'Yf', (0, 1, 0)); M.vec('Yz', 'Yf', (0, 0, 1)); M.mat_phang('mpa', 'Yf', 'Yy', 'Yz')
    M.nang('Y0', (303.9, 218.6), 'mpa')                                                 # chỉ đỉnh trái trên lệch thật (3,9 px khỏi O–Q0); 3 đỉnh kia trên cạnh như gốc (≤ 3 px)
    for i in (1, 2, 3): M.tren_dt(f'Y{i}', 'O', f'Q{i}', t=R0)
    for nm in ('Q', 'X', 'Y'): pass
    PX = lambda n: m(M.px(n))
    for nm in ('Q', 'X', 'Y'): H.to_poly([PX(f'{nm}{i}') for i in range(4)], xam_cua='#DFB3D1')
    for nm in ('Q', 'X', 'Y'):
        L(M, [f'{nm}3', f'{nm}2', f'{nm}1'] if nm == 'Q' else [f'{nm}0', f'{nm}3', f'{nm}2'])             # cạnh liền: trái + đáy (S1: cả bốn)
        if nm == 'Q': L(M, ['Q1', 'Q0']); L(M, ['Q0', 'Q3'])
        else: L(M, [f'{nm}2', f'{nm}1'], 'phu'); L(M, [f'{nm}1', f'{nm}0'], 'canh' if nm == 'Y' else 'phu')   # gốc: cạnh trên S0 liền
        L(M, [f'{nm}0', 'Bf' if nm == 'Q' else f'{nm}f'], 'phu')
    M.tren_dt('D2', 'O', 'Q2', t=44 / math.dist(O, Q[2]))                                                                       # gốc: nét đứt O–Q2 bắt đầu cách O ~44 px (pha nét đứt)
    L(M, ['O', 'Q0']); L(M, ['O', 'Q3']); L(M, ['O', 'Q1'], 'phu'); L(M, ['D2', 'Q2'], 'phu')
    H.duong([m((60, 287.2)), m(M.px('O'))], 'canh'); L(M, ['O', 'Bf'], 'phu'); AX(M.px('Bf'), (846, 288))                           # Ox
    H.duong([m((155.6, 447)), m(M.px('O'))], 'canh'); AX(M.px('O'), (155.6, 12))                                                  # Oz
    H.duong([m((20, 437)), m(M.px('O'))], 'canh'); AX(M.px('O'), (305, 115))                                                      # Oy
    AX((308.3, 365), (308.3, 298))                                                                                               # mũi tên S0 (gốc: đỏ, đo máy: x 308,3, y 365 → 298)
    for p_, txt, co in [((130, 28), 'z', 14.5), ((321, 130), 'y', 14.5), ((137, 261), 'O', 14.5), ((322, 300), 'a', 14.5), ((460, 308), 'x', 14.5), ((649, 306), 'b', 14.5),
                        ((694, 214), 'S_1', 14.5), ((300, 400), 'S_0', 14.5), ((837, 322), 'x', 14.5)]: T(p_, f'${txt}$', co)
    H.nhan(*m((514, 238)), '$S(x)$', '', co=14.5)
    H.mo(M)

if F == 'FIG012':   # Ví dụ 9: khối trụ cắt bởi mặt phẳng qua đường kính đáy PQ, góc 30° — MINH HỌA (GeoGebra: mặt tô xám mờ, KHÔNG có nét viền thân trụ/hai mặt phẳng)
    import cv2
    from scipy import optimize
    import donet as DN
    gx = np.asarray(Image.open(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png').convert('L'), float)
    # đo máy: elip đỉnh = donet.elip_khop trên mực cục bộ (tâm (149,33; 68,61), bán trục ngang 52,97, đứng 18,89); tâm đáy O = chấm giữa PQ (149,5; 167,0)
    Ot, RX, RY = (149.33, 68.61), 52.97, 18.89; O = (149.5, 167.0); Pm, Qm = (138.1, 147.9), (160.8, 185.2)
    M = M3.Mo(F); M.khung_vec(O, (RX, 0), (0, -RY), V(O, Ot))
    M.dat('O', (0, 0, 0)); M.tron('day', 'O', 1); M.dat('Ot', (0, 0, 1)); M.tron('tren', 'Ot', 1)
    M.tren_tron('P', 'day', do=Pm); M.doi_xung('Q', 'P', 'O', do=Qm)                    # P, Q hai đầu đường kính đáy (mặt cắt qua đường kính)
    psi = math.atan2(M.X['P'][1], M.X['P'][0]) - math.pi / 2                            # hướng dốc nhất của mặt cắt ⟂ PQ trong đáy
    # độ cao mặt cắt: cung giao tuyến z = c·cos(φ − ψ) KHỚP chấm đứt gốc (donet: tâm các nét đứt trên đường cong); c là độ cao điểm cao nhất
    CD = [(146.0, 139.5), (153.2, 133.2), (161.0, 127.4), (168.5, 122.0), (172.5, 119.5), (180.0, 116.0), (187.0, 114.0), (193.0, 114.0), (197.5, 115.0), (201.6, 120.2)]
    cv = lambda phi, c: M.chieu(np.array([math.cos(phi), math.sin(phi), c * math.cos(phi - psi)]))
    ph = np.radians(np.linspace(-80, 104, 400))
    fit = lambda c: sum(min(np.hypot(*(cv(f, c[0]) - np.array(q))) for f in ph) ** 2 for q in CD)
    c3 = float(optimize.minimize(fit, [0.5], method='Nelder-Mead', options=dict(xatol=1e-4, fatol=1e-6)).x[0])
    rms = math.sqrt(fit([c3]) / len(CD)); print(f'FIG012: z_max = {c3:.4f} chiều cao trụ (góc nghiêng mặt cắt: tan = {c3:.3f}) · lệch chấm đứt rms {rms:.2f} px'); assert rms < 1.5
    M.dat('T', (math.cos(psi), math.sin(psi), c3)); M.mat_phang('cat', 'P', 'Q', 'T')
    # miền tô: mức xám của gốc (làm mờ σ = 2) tách thành các lớp phẳng, mỗi lớp = đường bao miền gốc (donet.vien), màu = trung vị xám trong lớp (màu phẳng, ΔE ≤ 20)
    gb = cv2.GaussianBlur(gx.astype(np.float32), (0, 0), 3.0)
    def vien_het(mask, amin=200, eps=2.2):                                              # đường bao từng miền, nắn thẳng cạnh (mặt phẳng gốc là hình chữ nhật): approxPolyDP ≤ eps px
        cs, _ = cv2.findContours(cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        return [[tuple(map(float, q[0])) for q in cv2.approxPolyDP(c, eps, True)] for c in cs if cv2.contourArea(c) >= amin]
    THR = [222, 198, 179, 162, 152]
    for k, th in enumerate(THR):
        lop = (gb < th); trong = lop & (gb >= (THR[k + 1] if k + 1 < len(THR) else 0))
        mid = float(np.median(gx[trong & (gx > 125)])) if (trong & (gx > 125)).sum() > 50 else th - 8
        hx = '#%02X%02X%02X' % ((int(round(mid)),) * 3)
        for P_ in vien_het(lop): H.to_poly([m(p) for p in P_], mau=hx)
    tt = np.linspace(0, 2 * math.pi, 240); face = [m(tuple(M.chieu(np.array([math.cos(t), math.sin(t), 1.0])))) for t in tt]
    H.to_poly(face, mau='#%02X%02X%02X' % ((int(np.median(gx[60:78, 125:175])),) * 3))   # mặt trên trụ sáng hơn thân
    H.duong(face, 'canh')                                                               # elip đỉnh: liền
    H.duong([m(p) for p in M.elip('day', 180, 180, 360)], 'canh'); H.duong([m(p) for p in M.elip('day', 180, 0, 180)], 'phu')   # đáy: nửa trước liền, nửa sau đứt
    DD = 'line width=0.9pt,dash pattern=on 1.3pt off 1.9pt'
    H.duong([m(tuple(cv(math.radians(g), c3))) for g in np.linspace(102, 0, 120)], DD)        # giao tuyến: nửa sau (đứt)
    H.duong([m(tuple(cv(math.radians(g), c3))) for g in np.linspace(0, -78, 90)], 'dothi')    # nửa trước (liền)
    H.duong([m(M.px('P')), m(M.px('Q'))], 'line width=0.9pt,dash pattern=on 0.9pt off 0.8pt')  # đường kính PQ (gốc: chấm đậm)
    for n in ('P', 'O', 'Q'): DOT(M, n, 1.5)
    H.mo(M)


if F == 'FIG013':   # Ví dụ 9 lời giải: nửa đường tròn đáy đường kính AB, M ∈ AB, MN ⟂ AB (N ∈ nửa đường tròn), NP ⟂ đáy, ∠PMN = 30°; nền xám đổ bóng của gốc bỏ (nen_xam)
    O = (218.8, 181.7); A0, B0 = (170.3, 115.0), (271.2, 250.0); Mm, Nm, Pm = (242.0, 212.0), (437.8, 191.9), (437.9, 78.8)   # chấm đo máy (opening 5×5 trên nét đen)
    e1 = V(A0, B0, 2); xM = float(np.dot(V(O, Mm), e1) / np.dot(e1, e1)); yN = math.sqrt(1 - xM * xM)      # R = 1: e1 = OB, M = (xM; 0; 0)
    e2 = ((Nm[0] - Mm[0]) / yN, (Nm[1] - Mm[1]) / yN); t30 = math.tan(math.radians(30)); zP = t30 * yN
    e3 = ((Pm[0] - Nm[0]) / zP, (Pm[1] - Nm[1]) / zP)                                   # chiều cao gốc đo theo NP: ∠PMN = 30° dựng bằng zP = MN·tan30°
    M = M3.Mo(F); M.khung_vec(O, e1, e2, e3)
    M.dat('O', (0, 0, 0)); M.dat('A', (-1, 0, 0), do=A0); M.dat('B', (1, 0, 0), do=B0); M.tron('day', 'O', 1)
    M.dat('M', (xM, 0, 0), do=Mm); M.dat('N', (xM, yN, 0), do=Nm); M.dat('P', (xM, yN, zP), do=Pm)
    # gốc là ảnh GeoGebra phối cảnh: đường giao tuyến và đường tròn đáy KHỚP elip vào mực gốc (donet.elip_khop, đo máy), không dựng affine (lệch 5–9 px)
    import donet as DN
    from scipy import ndimage
    gx = np.asarray(Image.open(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png').convert('L'), float); ink = gx < 100; dt = ndimage.distance_transform_edt(~ink)
    def gu(c, v1, v2):
        U, S_, _ = np.linalg.svd(np.column_stack([v1, v2])); return tuple(c), float(S_[0]), float(S_[1]), math.degrees(math.atan2(U[1, 0], U[0, 0]))
    def conic(g0):
        e = DN.elip_khop(ink, np.array(g0[0]), g0[1], g0[2], g0[3], band=5, vong=3); c, v1, v2 = DN.elip_vec(e)
        return lambda f: c + np.outer(np.cos(f), v1) + np.outer(np.sin(f), v2) if np.ndim(f) else c + math.cos(f) * v1 + math.sin(f) * v2
    def cung(E_, Pa, Pb, ten):                                                          # cung elip từ gần Pa đến gần Pb, chọn chiều nằm trên mực gốc (DT nhỏ)
        ph = np.linspace(0, 2 * np.pi, 4000, endpoint=False); pts = E_(ph)
        ia, ib = int(np.argmin(np.hypot(*(pts - np.array(Pa)).T))), int(np.argmin(np.hypot(*(pts - np.array(Pb)).T)))
        best = None
        for lo, hi in ((ia, ib), (ib, ia)):
            idx = np.arange(lo, hi + 1) if lo <= hi else np.r_[np.arange(lo, 4000), np.arange(0, hi + 1)]
            seg = pts[idx]; d = ndimage.map_coordinates(dt, [seg[:, 1], seg[:, 0]], order=1)
            if best is None or d.mean() < best[1].mean(): best = (seg, d, lo == ia)
        seg, d, xuoi = best; print(f'FIG013: {ten}: cách mực gốc rms {math.sqrt((d ** 2).mean()):.2f} px, tối đa {d.max():.1f} px'); assert d.max() < (6.5 if 'sau' in ten else 3.5) and math.sqrt((d ** 2).mean()) < 2.5   # nét đứt: khe giữa hai gạch ≤ 6,5 px
        return [tuple(q) for q in (seg if xuoi else seg[::-1])]
    ES = conic(gu(O, e1, np.array((218.8, -145.7)))); EB = conic(gu(O, e1, np.array(e2)))
    CS = cung(ES, A0, B0, 'giao tuyến')
    H.to_poly([m(M.px(n)) for n in ('M', 'N', 'P')], xam_cua='#999999')
    H.duong([m(p) for p in CS], 'mdb canh,line width=1.2pt')                           # giao tuyến: A → đỉnh → P → B (nét đậm)
    CF = cung(EB, B0, Nm, 'đáy trước B→N'); CD = cung(EB, Nm, A0, 'đáy sau N→A')
    H.duong([m(p) for p in CF], 'dothi')                                                # đáy: cung trước B → N (liền)
    H.duong([m(p) for p in CD], 'line width=0.9pt,dash pattern=on 3pt off 2pt')         # cung sau N → A (đứt)
    L(M, ['N', 'P']); L(M, ['M', 'P']); L(M, ['M', 'N'], 'phu')
    H.duong([m((140.2, 81.8)), m(M.px('A'))], 'canh'); L(M, ['A', 'B'], 'dothi'); AX(M.px('B'), (318.4, 311.0))                       # trục x
    H.duong([m((56.9, 198.2)), m((242.0, 180.7))], 'canh'); H.duong([m((242.4, 180.9)), m((417.0, 161.9))], 'phu'); AX((433.0, 159.7), (613.0, 140.2))   # trục y
    for n in ('A', 'B', 'M', 'N', 'P', 'O'): DOT(M, n, 1.3)
    for p_, txt in [((144, 116), 'A'), ((190, 172), 'O'), ((222, 218), 'M'), ((250, 250), 'B'), ((454, 197), 'N'), ((454, 80), 'P'), ((332, 292), 'x'), ((569, 133.5), 'y')]: T(p_, f'${txt}$', 9.0 if txt == 'y' else 7)
    H.mo(M)


if F == 'FIG015':   # Ví dụ 10 lời giải: (H) = {x²+z² ≤ a², y²+z² ≤ a²} trong góc phần tám; đáy hình vuông cạnh a; thiết diện tại độ cao x là hình vuông cạnh √(a²−x²)
    O = (73.0, 93.0); R_, L_, F_, Ap = (139.0, 124.0), (27.0, 125.0), (92.0, 153.0), (73.0, 50.0)         # đỉnh đo trên gốc (giao các đường tâm nét, donet)
    Bk, Sl, Sr, Sf = (73.0, 67.0), (31.0, 96.0), (133.6, 95.8), (88.6, 120.2)
    e1, e2, e3 = V(O, R_), V(O, L_), V(O, Ap)[::1]; e3 = (e3[0], e3[1])                  # e1 ∥ OR (trục), e2 ∥ OL, e3 = O → đỉnh vòm (cao a)
    M = M3.Mo(F); M.khung_vec(O, e1, e2, e3)
    M.dat('O', (0, 0, 0)); M.dat('R', (1, 0, 0), do=R_); M.dat('L', (0, 1, 0), do=L_); M.dat('F', (1, 1, 0), do=F_); M.dat('Ap', (0, 0, 1), do=Ap)
    hz = abs(Bk[1] - O[1]) / abs(Ap[1] - O[1]); sz = math.sqrt(1 - hz * hz)                                # độ cao mặt cắt h (đo theo đỉnh sau), cạnh √(1 − h²)
    M.dat('Bk', (0, 0, hz), do=Bk); M.dat('Sl', (0, sz, hz), do=Sl); M.dat('Sr', (sz, 0, hz), do=Sr); M.dat('Sf', (sz, sz, hz), do=Sf)
    import donet as DN
    from scipy import ndimage, optimize
    ink = DN.anh(str(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png'), 230) > .25; dt = ndimage.distance_transform_edt(~ink)
    al = np.radians(np.linspace(0, 90, 80))
    def cung(Pa, Pb, ten):                                       # cung phần tư elip từ Pa đến Pb: C + sinα·(Pb − C) + cosα·(Pa − C), tâm C KHỚP mực gốc (gốc vẽ tay, không phải phép chiếu song song chuẩn)
        crv = lambda C: np.outer(np.sin(al), np.array(Pb) - C) + np.outer(np.cos(al), np.array(Pa) - C) + C
        cost = lambda C: float(np.mean(ndimage.map_coordinates(dt, [crv(C)[4:-4, 1], crv(C)[4:-4, 0]], order=1) ** 2))
        r = min((optimize.minimize(cost, np.array(c0, float), method='Nelder-Mead', options=dict(xatol=.01, fatol=1e-6)) for c0 in (O, (74, 122), (30, 50), (130, 50), (50, 150), (100, 150), (73, 30), (73, 180))), key=lambda r: r.fun); c = crv(r.x)
        d = ndimage.map_coordinates(dt, [c[:, 1], c[:, 0]], order=1); print(f'FIG015: cung {ten}: tâm ({r.x[0]:.1f}; {r.x[1]:.1f}) · cách mực gốc rms {math.sqrt(r.fun):.2f} px, tối đa {d.max():.1f} px (điểm xa nhất {tuple(c[int(np.argmax(d))].round(0))})'); assert d.max() < 3.5
        return [m(tuple(q)) for q in c]
    H.duong(cung(Ap, R_, 'vòm phải'), 'canh'); H.duong(cung(Ap, L_, 'vòm trái'), 'canh'); H.duong(cung(Ap, F_, 'giao tuyến hai mặt trụ'), 'canh')
    L(M, ['L', 'F']); L(M, ['F', 'R']); L(M, ['Sl', 'Sf']); L(M, ['Sf', 'Sr'])
    L(M, ['O', 'L'], 'phu'); L(M, ['O', 'R'], 'phu'); L(M, ['O', 'Ap'], 'phu'); L(M, ['Bk', 'Sl'], 'phu'); L(M, ['Bk', 'Sr'], 'phu')
    AX(M.px('Ap'), (73.0, 16.0))                                                                        # trục x
    for p_, txt in [((62, 14), 'x'), ((64, 44), 'a'), ((62, 66), 'x'), ((74, 106), 'O')]: T(p_, f'${txt}$', 9.7 if txt == 'O' else 7)
    H.mo(M)


if F == 'FIG016':   # Ví dụ 11: đáy tròn x²+y²=1, thiết diện ⟂ Ox là tam giác đều — LƯỚI mắt cáo (07j: luoi_tamgiac.py, QUY_TAC G0.13). figplan: mau: toan, KHÔNG g0 (không có chấm/nhãn điểm; kiểm bằng cautruc + nhancheck + kiemke)
    import luoi_tamgiac as LT
    P16 = [96.183, 171.369, 61.183, 18.069, 51.845, -20.929, 76.877]      # c, e1, e2, độ cao e3 — LT.khop() khớp vào mực gốc (lệch TB: cạnh bên 0,57; dây 0,29; cung đáy 0,24; cung đỉnh 0,03 px)
    FS16, FC16 = 0.707, 1.043                                           # pha 23 tam giác / 24 dây đáy (khớp, không giả định đối xứng)
    D = LT.lenh(P16, ns=23, nc=24, fs=FS16, fc=FC16); xL, xR = D['vien']; MESH = 'line width=0.25pt'
    for a, b in D['sides'] + D['chords']: H.duong([m(a), m(b)], MESH)
    sq, X = D['sq'], D['X']
    H.duong([m(X(xL, -sq(xL), 0))] + [m(q) for q in D['arch'](xL, xR)] + [m(X(xR, sq(xR), 0))], 'dothi')   # viền ngoài: 2 cạnh bên cực biên + cung đỉnh (máy tính)
    H.duong([m(q) for q in D['arch'](-1, xL, 60)], 'canh'); H.duong([m(q) for q in D['arch'](xR, 1, 60)], 'canh')
    H.duong([m(q) for q in D['ellipse'](math.pi, 2 * math.pi)], 'dothi'); H.duong([m(q) for q in D['ellipse'](0, math.pi)], 'canh')   # cung đáy trước đậm, sau mảnh
    AR = 'line width=0.45pt,-{Stealth[length=1.3mm,width=0.9mm]}'                       # trục: đo donet.canh + kính phóng 9×
    H.duong([m((97.39, 208.0)), m((96.09, 19.5))], AR); H.duong([m((4.3, 145.3)), m((188.3, 197.6))], AR); H.duong([m((19.0, 203.6)), m((172.0, 140.6))], AR)
    for p_, txt in [((87.5, 19.5), 'z'), ((185.5, 140.5), 'y'), ((190.0, 208.5), 'x')]: T(p_, f'${txt}$', 9.0)


H.ghi(GOI, F, 'G0: mô hình 3D (mohinh3d), màu + cỡ chữ theo gốc' if F != 'FIG016' else 'lưới tam giác thiết diện (luoi_tamgiac), hình toán đen trắng')
