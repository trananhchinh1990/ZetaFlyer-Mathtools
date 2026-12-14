#!/usr/bin/env python3
"""Lăng trụ tam giác (Ví dụ 2, 2B): dựng bằng mô hình 3D (mohinh3d) + sgk_tikz pixel mode — như sgk_2B_g0 FIG003, đo lại trên ảnh người dùng gửi (938×774)."""
import math, sys, pathlib
T = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(T))
import sgk_tikz as K, mohinh3d as M3
from PIL import Image
GOI, F = sys.argv[1], 'FIG003'
W, Hpx = Image.open(pathlib.Path(GOI) / 'media' / 'fig' / f'{F}.png').size
WPT = 148.8
s = WPT / 28.45 / W
H = K.Hinh(x=(0, W), y=(-Hpx, 0), don_vi=(s, s), ve_truc=(False, False), goc=None, truc=(None, None))
H.khop((0, 0), 1, 1, vach=False)
m = lambda p: (p[0], -p[1])
V = lambda P, Q, k=1.0: ((Q[0] - P[0]) / k, (Q[1] - P[1]) / k)
def L(M, names, k='canh'): H.duong([m(M.px(n)) for n in names], k)
def DOT(M, n, r=2.2): H.diem(*m(M.px(n)), r)
r2, r3 = math.sqrt(2), math.sqrt(3)
B3, B1, B2 = (362, 730), (62, 572), (612, 572)
O, Xt, LH = (277.1, 613.6), (277.8, 195.0), 594.0 - 157                     # LH = T1H đo trên gốc (chân H ở 594, DƯỚI cạnh B1B2); chấm h (195) cách O 418,6 px -> gốc tự lệch, giữ chấm h như gốc
M = M3.Mo(F)
M.khung_vec(B3, V(B3, B1, r2), V(B3, B2, r2), (0, -LH / r3))
M.dat('B3', (0, 0, 0), do=B3); M.dat('B1', (r2, 0, 0), do=B1); M.dat('B2', (0, r2, 0), do=B2); M.mat_phang('day', 'B1', 'B2', 'B3')
M.dat('P1', (0, 0, r3)); M.dat('P2', (1, 0, r3)); M.dat('P3', (0, 1, r3)); M.mat_phang('tren', 'P1', 'P2', 'P3')
M.nang('O', O, 'day'); M.vec('Xh', 'O', (0, 0, r3), do=Xt); M.giu_goc('Xh', 'gốc: chấm h cách O 418,6 px, đường cao T1H 437 px — gốc tự lệch 18 px; vẽ chấm h như gốc')
M.nang('T1', (135, 157), 'tren')
M.tinh_tien('T2', 'B2', 'B1', 'T1', do=(688, 157)); M.tinh_tien('T3', 'B3', 'B1', 'T1', do=(432, 315))
M.chan_mp('H', 'T1', 'day', do=(137.0, 594.0))
M.tren_dt('S1', 'B1', 'T1', do=(94, 390)); ts = M.lin['S1'][2]; M.tren_dt('S2', 'B2', 'T2', t=ts, do=(645, 390)); M.tren_dt('S3', 'B3', 'T3', t=ts, do=(393, 548))
M.mat_phang('tdien', 'S1', 'S2', 'S3'); M.giao_dt_mp('Xs', 'O', 'Xh', 'tdien', do=(278.0, 452.2))
M.tren_dt('Hd', 'B1', 'B3', do=(137.5, 610.5))                                         # gốc: nét đứt đường cao kéo xuống chạm cạnh đáy B1B3 (dính mực dày 7,4 px) — điểm chung dựng trên B1B3
M.nang('K', (233, 622), 'day')                                                      # hướng cạnh dấu vuông trong đáy: từ H sang phải, hơi xuống (gốc: (33; 6) px)
M.vec('Xd', 'O', (0, 0, -45 / (LH / r3)))
gv = M.goc_vuong('H', 'T1', 'K', 34)
H.to_poly([m(M.px(n)) for n in ('T1', 'T2', 'T3')], xam_cua='#ACDFED')
H.to_poly([m(M.px(n)) for n in ('B1', 'B2', 'B3')], xam_cua='#B3D6E0')

for ang in (70, 111): H.soc([m(M.px(n)) for n in ('S1', 'S2', 'S3')], ang, 9.2, 0.40)   # gốc: lưới chéo 2 họ ∠70°/∠111°, chu kỳ 9,2 px, mật độ mực 0,43
L(M, ['T1', 'T2']); L(M, ['T1', 'T3', 'T2']); L(M, ['T1', 'B1']); L(M, ['T2', 'B2']); L(M, ['T3', 'B3'])
L(M, ['B1', 'B3', 'B2']); L(M, ['B1', 'B2'], 'phu'); L(M, ['S2', 'S3', 'S1']); L(M, ['S1', 'S2'], 'phu')
L(M, ['T1', 'Hd'], 'phu'); H.duong([m(p) for p in gv], 'canh')
H.duong([m(M.px('Xd')), m(M.px('Xh'))], 'phu')
H.duong([m(M.px('Xh')), m((277, 24))], 'line width=0.5pt,-{Stealth[length=1.3mm,width=1.0mm]}')
for n in ('Xh', 'Xs', 'O'): DOT(M, n, 1.1)
cong = [((1 - t) ** 2 * 728 + 2 * t * (1 - t) * 630 + t * t * 542, (1 - t) ** 2 * 337 + 2 * t * (1 - t) * 340 + t * t * 420) for t in [i / 30 for i in range(31)]]
H.duong([m(p) for p in cong], 'mdb canh,-{Stealth[length=1.6mm]}')
for p, txt, co in [((313, 33), 'x', 7.9), ((322, 200), 'h', 7.0), ((172, 288), 'h', 7.0), ((300, 440), 'x', 7.9), ((222, 615), 'O', 7.9), ((428, 628), 'S', 7.9), ((803, 337), 'S(x)', 7.9)]:
    H.nhan(*m(p), f'${txt}$', '', co=co)
H.mo(M)
for a, b in (('B1', 'T1'), ('B2', 'T2'), ('B3', 'T3')): assert math.dist(M.X[b] - M.X[a], M.X['T1'] - M.X['B1']) < 1e-9          # cạnh bên song song, bằng nhau
assert abs(M.X['H'][2]) < 1e-12 and math.dist(M.X['H'][:2], M.X['T1'][:2]) < 1e-12                                   # H thuộc đáy, T1H vuông góc đáy
H.ghi(GOI, F, 'lăng trụ tam giác: mô hình 3D, đo lại trên ảnh người dùng')
