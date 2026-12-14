"""Vẽ lại FIG002, FIG017, FIG022 (gói L12_C3_3_1_1) bằng TikZ theo tọa độ pixel ảnh gốc media/fig.
Tọa độ pixel: gốc trên-trái, y xuống. Điểm thuộc trục/đường được chiếu đúng lên trục (regularize).
Chạy qua figflow: FIG002/FIG022 `{cat: 11, script: <file này>}`; FIG017 `{cat: 9, photo: [0, 0, 120, 304], script: <file này>}`.
Chạy tay: python3 mau/redraw_3_1_1_example.py GOI [FIG002,FIG017,FIG022]   (chỉ ghi fig/, không sửa main.tex)
"""
import os, sys, pathlib
from PIL import Image

pkg = pathlib.Path(sys.argv[1])
ONLY = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
def want(name): return ONLY is None or name in ONLY
ARW = '-{Latex[length=2.2mm]}'


def mk(u):
    return lambda x, y: f'({x*u:.2f}pt,{-y*u:.2f}pt)'


def on_line(a, b, x):
    """điểm trên đường ab có hoành độ x (pixel)"""
    return (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))


def meet(a, b, c, d):
    """giao điểm hai đường ab, cd"""
    x1, y1 = a; x2, y2 = b; x3, y3 = c; x4, y4 = d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1*y2 - y1*x2) * (x3 - x4) - (x1 - x2) * (x3*y4 - y3*x4)) / den
    py = ((x1*y2 - y1*x2) * (y3 - y4) - (y1 - y2) * (x3*y4 - y3*x4)) / den
    return (px, py)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def write(name, rid, lines, note):
    if not want(name): return
    hdr = f'% {name} | {rid} | TikZ vẽ lại (25j, {note}); ảnh gốc: media/fig/{name}.png\n'
    body = '\\begin{tikzpicture}[line cap=round,line join=round,>={Latex[length=2.2mm]}]\n' + '\n'.join(lines) + '\n\\end{tikzpicture}%\n'
    (pkg / 'fig' / f'{name}.tex').write_text(hdr + body, encoding='utf-8')


# ---------------- FIG002: vectơ [u,v] vuông góc với u và v (lý thuyết III) ----------------
P = mk(125.7 / 168)
O = (24, 159); W = (24, 13); U = (148, 128); V = (145, 203)
def unit(a, b, s):
    dx, dy = b[0] - a[0], b[1] - a[1]; n = (dx*dx + dy*dy) ** .5
    return (dx / n * s, dy / n * s)
s = 16
eu, ev, ew = unit(O, U, s), unit(O, V, s), unit(O, W, s)
L = [f'\\draw[thick,{ARW}] {P(*O)} -- {P(*W)};',
     f'\\draw[thick,{ARW}] {P(*O)} -- {P(*U)};',
     f'\\draw[thick,{ARW}] {P(*O)} -- {P(*V)};',
     # dấu vuông góc (hình bình hành trong phép chiếu): [u,v] ⟂ u và [u,v] ⟂ v
     f'\\draw[thin] {P(O[0]+ew[0], O[1]+ew[1])} -- {P(O[0]+ew[0]+eu[0], O[1]+ew[1]+eu[1])} -- {P(O[0]+eu[0], O[1]+eu[1])};',
     f'\\draw[thin] {P(O[0]+ew[0]*1.6, O[1]+ew[1]*1.6)} -- {P(O[0]+ew[0]*1.6+ev[0]*.8, O[1]+ew[1]*1.6+ev[1]*.8)} -- {P(O[0]+ev[0]*.8, O[1]+ev[1]*.8)};',
     f'\\node[anchor=west] at {P(30, 22)} {{$\\left[\\vec{{u}},\\vec{{v}}\\right]$}};',
     f'\\node at {P(132, 116)} {{$\\vec{{u}}$}};',
     f'\\node at {P(150, 190)} {{$\\vec{{v}}$}};']
write('FIG002', 'L12.C3.3_1_1.LT06', L, 'hình học nét, ảnh quét mờ')

# ---------------- FIG022: chậu cây trên giá bốn chân (Bài 50, đề) ----------------
P = mk(152.2 / 203)
Ox = (94, 129)
yA, yB = (22, 129), (195, 129)           # trục Oy (nằm ngang qua O)
xP, xN = (163, 75), (35, 177)            # trục Ox (đi qua O, mũi tên về phía dưới-trái)
xN = on_line(xP, Ox, 35); xP = on_line(xN, Ox, 163)   # ép trục Ox đi qua O
zT, zB = (94, 13), (94, 175)
S = (94, 64)
D = (32, 129); B = (155, 129)            # trên Oy
A = on_line(xP, xN, 59); C = on_line(xP, xN, 124)     # trên Ox (C giữ vị trí như hình gốc, tránh trùng SB)
t = {'A': 0.48, 'B': 0.5, 'C': 0.53, 'D': 0.45}       # điểm cuối vectơ lực trên các cạnh SA, SB, SC, SD (đo trên ảnh)
FA, FB, FC, FD = lerp(S, A, t['A']), lerp(S, B, t['B']), lerp(S, C, t['C']), lerp(S, D, t['D'])
L = [f'\\draw[semithick,{ARW}] {P(*zB)} -- {P(*zT)};',
     f'\\draw[semithick,{ARW}] {P(*yA)} -- {P(*yB)};',
     f'\\draw[semithick,{ARW}] {P(*xP)} -- {P(*xN)};',
     f'\\draw[semithick] {P(*S)} -- {P(*D)} {P(*S)} -- {P(*A)} {P(*S)} -- {P(*C)} {P(*S)} -- {P(*B)};',
     f'\\draw[very thick,{ARW}] {P(*S)} -- {P(*FD)};',
     f'\\draw[very thick,{ARW}] {P(*S)} -- {P(*FA)};',
     f'\\draw[very thick,{ARW}] {P(*S)} -- {P(*FC)};',
     f'\\draw[very thick,{ARW}] {P(*S)} -- {P(*FB)};',
     # chậu cây (icon xám, như hình gốc: vật -> icon)
     f'\\fill[gray!55] {P(85, 52)} -- {P(103, 52)} -- {P(100, 63)} -- {P(88, 63)} -- cycle;',
     f'\\fill[gray!30] {P(94, 37)} ellipse ({14*152.2/203:.2f}pt and {9*152.2/203:.2f}pt);',
     f'\\fill[gray!30] {P(84, 44)} circle ({7*152.2/203:.2f}pt) {P(104, 44)} circle ({7*152.2/203:.2f}pt);',
     f'\\draw[gray!70,line width=1pt] {P(94, 52)} -- {P(94, 42)};',
     f'\\fill {P(*S)} circle (1.2pt);',
     f'\\node at {P(76, 64)} {{$S$}};', f'\\node at {P(29, 138)} {{$D$}};', f'\\node at {P(101, 138)} {{$O$}};',
     f'\\node at {P(155, 138)} {{$B$}};', f'\\node at {P(60, 165)} {{$A$}};', f'\\node at {P(127, 114)} {{$C$}};',
     f'\\node at {P(88, 14)} {{$z$}};', f'\\node at {P(191, 141)} {{$y$}};', f'\\node at {P(27, 172)} {{$x$}};',
     f'\\node at {P(57, 83)} {{$\\vec{{F_{{4}}}}$}};', f'\\node at {P(85, 116)} {{$\\vec{{F_{{1}}}}$}};',
     f'\\node at {P(102, 96)} {{$\\vec{{F_{{3}}}}$}};', f'\\node at {P(123, 77)} {{$\\vec{{F_{{2}}}}$}};']
write('FIG022', 'L12.C3.3_1_1.B49', L, 'đề Bài 50; chậu cây -> icon')

# ---------------- FIG017: máy quay trên giá ba chân (Bài 48) ----------------
u = 339.6 / 453; P = mk(u)
# nền trái: ảnh máy quay + giá (bản imgprint đã làm sạch), chỉ phần ảnh chụp x 0..120 px
if want('FIG017'):
    if os.environ.get('FIGFLOW_PHOTO_BOX') and (pkg / 'fig' / 'FIG017_bg.png').exists():
        bgim = Image.open(pkg / 'fig' / 'FIG017_bg.png').convert('L')         # figflow đã cắt (box 0,0,120,304)
    else:
        src = Image.open(pkg / 'fig' / 'FIG017.png') if (pkg / 'fig' / 'FIG017.png').exists() else None
        if src is None: raise SystemExit('thiếu fig/FIG017.png (bản imgprint) để cắt phần ảnh máy quay')
        bgim = src.crop((0, 0, int(120 * src.width / 453), src.height)).convert('L')
    k = bgim.width / 120
    bgim.paste(255, (0, int(255 * k), int(20 * k), bgim.height))   # vết lạ góc dưới-trái của ảnh gốc
    bgim.save(pkg / 'fig' / 'FIG017_bg.png')
Pz = (267, 101)                           # P(0;0;4) dưới máy quay
yA, yB = (166, 182), (355, 200)           # trục Oy
xU, xT = (323, 141), (190, 257)           # trục Ox, mũi tên ở xT
O = meet(yA, yB, xU, xT)
Pz = (O[0], Pz[1]); zT = (O[0], 35); zC = (O[0], 62)   # P và trục Oz thẳng đứng qua O
Q1 = on_line(yA, yB, 233)                 # Q1(0;-1;0) trên Oy
Q3 = (295, 188); Q2 = (277, 205)
rx, ry = 31, 14
def arr(a, b, t=.55):
    m = lerp(a, b, t)
    return (f'\\draw[semithick] {P(*a)} -- {P(*b)};\n'
            f'\\draw[semithick,{ARW}] {P(*a)} -- {P(*m)};')
L = [f'\\node[anchor=north west,inner sep=0] at (0,0) {{\\includegraphics[width={120*u:.2f}pt]{{fig/FIG017_bg.png}}}};',
     f'\\draw[semithick,{ARW}] {P(*yA)} -- {P(*yB)};',
     f'\\draw[semithick,{ARW}] {P(*xU)} -- {P(*xT)};',
     f'\\draw[semithick] {P(*Pz)} -- {P(*O)};',
     f'\\draw[semithick,{ARW}] {P(*zC)} -- {P(*zT)};',
     f'\\draw[thin,dashed] {P(*O)} ellipse ({rx*u:.2f}pt and {ry*u:.2f}pt);',
     arr(Pz, Q1), arr(Pz, Q2, .6), arr(Pz, Q3),
     # máy quay (icon xám)
     f'\\fill[gray!45,draw=gray!80,line width=.6pt] {P(250, 66)} rectangle {P(289, 99)};',
     f'\\fill[gray!65,draw=gray!80,line width=.6pt] {P(232, 79)} rectangle {P(250, 95)};',
     f'\\fill[gray!25,draw=gray!80,line width=.4pt] {P(255, 92)} rectangle {P(285, 97)};',
     f'\\draw[gray!80,line width=1pt] {P(257, 66)} -- {P(257, 60)} -- {P(282, 60)} -- {P(282, 66)};',
     ''.join(f'\\fill {P(*q)} circle (1.4pt);' for q in (Q1, Q2, Q3, Pz)),
     f'\\node at {P(325, 111)} {{$P(0;0;4)$}};',
     f'\\node at {P(182, 203)} {{$Q_{{1}}(0;-1;0)$}};',
     f'\\node at {P(318, 236)} {{$Q_{{2}}\\left(\\dfrac{{\\sqrt{{3}}}}{{2}};\\dfrac{{1}}{{2}};0\\right)$}};',
     f'\\node at {P(380, 165)} {{$Q_{{3}}\\left(-\\dfrac{{\\sqrt{{3}}}}{{2}};\\dfrac{{1}}{{2}};0\\right)$}};',
     f'\\node at {P(229, 141)} {{$\\vec{{F_{{1}}}}$}};', f'\\node at {P(257, 156)} {{$\\vec{{F_{{2}}}}$}};',
     f'\\node at {P(298, 141)} {{$\\vec{{F_{{3}}}}$}};', f'\\node at {P(256, 182)} {{$O$}};',
     f'\\node at {P(180, 268)} {{$x$}};', f'\\node at {P(362, 207)} {{$y$}};', f'\\node at {P(276, 33)} {{$z$}};']
write('FIG017', 'L12.C3.3_1_1.B47', L, 'lớp toán TikZ + ảnh máy quay; ảnh imgprint cũ mất dấu trừ ở Q1')
print('ghi:', ', '.join(n for n in ('FIG002', 'FIG022', 'FIG017') if want(n)))
