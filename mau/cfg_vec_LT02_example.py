"""LT02 — hình minh họa 3D tô màu loại 11 (FIG005 nón lưới, FIG006/007 bán cầu có mặt cắt, FIG008 bình hoa, FIG009 thùng gỗ).
Vẽ lại bằng TikZ thuần: miền màu = trace vector (vec_tikz, nét tối xóa trước), nét đứt/trục/nhãn vẽ bằng TikZ theo pixel gốc."""
import sys, pathlib, math, glob
import numpy as np
import tay, vec_tikz
from PIL import Image
pkg = pathlib.Path(sys.argv[1]); F = sys.argv[2]
RONG = {'FIG005': 141.8, 'FIG006': 184.5, 'FIG007': 246.8, 'FIG008': 156.0, 'FIG009': 93.0}
png = glob.glob(str(pkg / 'media' / 'fig' / (F + '.*')))[0]
W, H = Image.open(png).size
T = tay.Hinh(F, W, H, RONG[F])
DK = 'black!75'


def dome(T, tf, nhan, co):
    P = lambda p: T.P(tf(p))
    # trục x: nét đứt trong thân, mũi tên ngoài
    T.raw(f'\\draw[dashed,{DK},line width=0.45pt] {P((157, 287))} -- {P((586, 287))};')
    T.raw(f'\\draw[-{{Stealth[length=1.6mm]}},{DK},line width=0.5pt] {P((586, 287))} -- {P((650, 287))};')
    # trục y
    T.raw(f'\\draw[{DK},line width=0.5pt] {P((308, 374))} -- {P((325, 345))};')
    T.raw(f'\\draw[dashed,{DK},line width=0.45pt] {P((325, 345))} -- {P((448, 127))};')
    T.raw(f'\\draw[-{{Stealth[length=1.6mm]}},{DK},line width=0.5pt] {P((448, 127))} -- {P((513, 55))};')
    # hai thiết diện tam giác bên trái (nét đứt)
    for A, B, C in [((214, 188), (181, 311), (227, 249)), ((277, 138), (230, 328), (295, 240))]:
        for u, v in [(A, B), (A, C), (B, C)]:
            T.raw(f'\\draw[dashed,{DK},line width=0.55pt] {P(u)} -- {P(v)};')
    # đáy sau (elip) nét đứt xanh nhạt
    pts = [(371 + 214 * math.cos(math.radians(t)), 287 - 47 * math.sin(math.radians(t))) for t in range(0, 181, 2)]
    T.raw('\\draw[dashed,cyan!50!blue!60,line width=0.4pt] ' + ' -- '.join(P(p) for p in pts) + ';')
    # mặt cắt tam giác ABC tô tím
    T.raw(f'\\filldraw[fill=magenta!30!blue!35,fill opacity=0.7,draw=magenta!60!blue!80,line width=0.5pt] {P((440, 126))} -- {P((462, 240))} -- {P((392, 330))} -- cycle;')
    for p, t in nhan: T.raw(f'\\node[font=\\{co}] at {P(p)} {{{t}}};')


if F in ('FIG006', 'FIG007'):
    if F == 'FIG007': tf = lambda p: p
    else: tf = lambda p: (16 + (p[0] - 157) / 3.16, 25 + (p[1] - 102) / 3.17)
    assert abs(tf((157, 287))[1] - 83.4) < 1 or F == 'FIG007'      # trục x qua y≈83 trên ảnh gốc FIG006
    n = vec_tikz.dung(T, png, k=2, sil=True, abre=33 if F == 'FIG007' else 11,
                      style='shading=radial,inner color=cyan!8,outer color=cyan!35!blue!45,draw=cyan!40!blue!65,line width=0.5pt')
    if F == 'FIG007':
        lab = [((333, 308), '$0$'), ((655, 322), '$x$'), ((493, 59), '$y$'), ((378, 366), '$A$'), ((483, 226), '$B$'), ((449, 107), '$C$'),
               ((117, 318), '$-3$'), ((595, 325), '$3$')]
        dome(T, tf, lab, 'small')
    else:
        lab = [((333, 308), '$0$'), ((655, 322), '$x$'), ((493, 59), '$y$')]
        dome(T, tf, lab, 'small')
elif F == 'FIG005':
    ap, c, rx, ry = np.array((72.0, 16.0)), np.array((74.5, 110.0)), 53.5, 28.0
    P = lambda p: T.P(p)
    arc = [c + (rx * math.cos(math.radians(t)), ry * math.sin(math.radians(t))) for t in range(0, 181, 2)]
    T.raw('\\path[left color=red!50!orange!65,middle color=pink!60!red!20,right color=yellow!70!orange!70,draw=black!60,line width=0.4pt] '
          + P(ap) + ' -- ' + P(arc[-1]) + ' -- ' + ' -- '.join(P(p) for p in reversed(arc)) + ' -- cycle;')
    n = 1
    ap, c, rx, ry = np.array((72.0, 16.0)), np.array((74.0, 113.0)), 52.0, 25.0
    P = lambda p: T.P(p)
    for t in range(0, 181, 10):                              # đường sinh (nửa trước)
        q = c + (rx * math.cos(math.radians(t)), ry * math.sin(math.radians(t)))
        T.raw(f'\\draw[black!55,line width=0.2pt] {P(ap)} -- {P(q)};')
    for h in (0.18, 0.34, 0.5, 0.66, 0.82):                  # vòng ngang
        ci = ap + (c - ap) * h; r = h
        pts = [ci + (rx * r * math.cos(math.radians(t)), ry * r * math.sin(math.radians(t))) for t in range(0, 181, 2)]
        T.raw('\\draw[black!45,line width=0.2pt] ' + ' -- '.join(P(p) for p in pts) + ';')
    T.raw(f'\\draw[black!75,line width=0.5pt] {P(ap)} -- {P((c[0] - rx, c[1]))};'); T.raw(f'\\draw[black!75,line width=0.5pt] {P(ap)} -- {P((c[0] + rx, c[1]))};')
    pts = [c + (rx * math.cos(math.radians(t)), ry * math.sin(math.radians(t))) for t in range(0, 181, 2)]
    T.raw('\\draw[black!75,line width=0.5pt] ' + ' -- '.join(P(p) for p in pts) + ';')
    T.raw(f'\\draw[-{{Stealth[length=1.2mm]}},black!75,line width=0.4pt] {P((125, 97))} -- {P((141, 93))};')
    T.raw(f'\\draw[-{{Stealth[length=1.2mm]}},black!75,line width=0.4pt] {P((102, 138))} -- {P((115, 152))};')
    T.raw(f'\\node[font=\\scriptsize] at {P((143, 101))} {{$y$}}; \\node[font=\\scriptsize] at {P((107, 155))} {{$x$}};')
    assert rx > 0 and ry < rx        # nón: đáy elip hẹp hơn rộng
elif F == 'FIG008':
    n = vec_tikz.dung(T, png, k=6, vien=0.035)
else:                                    # FIG009 thùng gỗ: dựng từ hình học (elip miệng/đáy, thân phình parabol, 3 đai, ván dọc)
    cx = 59.5
    hw = lambda y: 41 + 12.5 * (1 - ((y - 92) / 56) ** 2)
    el = lambda cy, rx, ry, a0, a1, st=3: [(cx + rx * math.cos(math.radians(t)), cy + ry * math.sin(math.radians(t))) for t in range(a0, a1 + 1, st)]
    pl = lambda pts: ' -- '.join(T.P(p) for p in pts)
    ys = np.linspace(38, 143, 36)
    left = [(cx - hw(y), y) for y in ys]; right = [(cx + hw(y), y) for y in ys]
    bot = el(143, hw(143), 8, 0, 180)                                     # cung đáy (nửa trước)
    T.raw('\\draw[blue!30!gray!45,line width=0.7pt] ' + T.P((61, 85)) + f' ellipse ({78 * 0 + 52 * T.U:.2f}pt and {78 * T.U:.2f}pt);')
    T.raw('\\path[left color=orange!45!yellow!80,middle color=yellow!70!orange!20,right color=orange!70!yellow!70,draw=orange!50!black!45,line width=0.4pt] '
          + pl(left) + ' -- ' + pl([bot[-1]]) + ' -- ' + pl(list(reversed(bot))) + ' -- ' + pl(list(reversed(right))) + ' -- cycle;')
    for u in np.linspace(-0.92, 0.92, 15):                                 # ván dọc
        T.raw('\\draw[orange!55!yellow!70,line width=0.25pt] ' + pl([(cx + u * hw(y), y) for y in np.linspace(46, 143, 30)]) + ';')
    T.raw('\\filldraw[fill=orange!65!yellow!45,draw=orange!60!black!50,line width=0.4pt] ' + pl(el(36, hw(38), 9, 0, 360)) + ' -- cycle;')
    T.raw('\\filldraw[fill=orange!55!yellow!60,draw=none] ' + pl(el(37, 37, 6.5, 0, 360)) + ' -- cycle;')
    for cy, ry, w in ((38, 9, 3.2), (62, 8, 3.0), (124, 9, 3.4), (143, 8, 2.2)):   # đai kim loại
        T.raw(f'\\draw[black!55!orange!40,line width={w * T.U:.2f}pt] ' + pl(el(cy + 3, hw(cy + 3), ry, 8, 172)) + ';')
    n = 1
    assert hw(92) > hw(143) > 0          # thân phình giữa, thu về đáy
T.ghi(pkg); print(F, 'vector hóa', n, 'miền màu')
