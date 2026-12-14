"""Vẽ lại FIG004, FIG006, FIG018 (gói L12_C3_3_1_1) — phần ảnh chụp giữ (bản imgprint đã làm sạch),
sơ đồ toán vẽ TikZ theo tọa độ pixel ảnh gốc media/fig (gốc trên-trái, y xuống); điểm được nắn đúng toán.
Chạy qua figflow (khuyên dùng): figplan `FIG004: {cat: 9, photo: [16,18,561,305], script: <file này>}` —
  figflow cắt ảnh chụp -> fig/FIG_bg.png và gọi `python3 <file này> GOI FIG` (box ở biến môi trường FIGFLOW_PHOTO_BOX).
Chạy tay: python3 mau/redraw_3_1_1_photo_example.py GOI [FIG004,FIG006,...]  (cần fig/FIGnnn.png bản imgprint để cắt ảnh chụp)
Chỉ ghi fig/FIGnnn.tex (+ fig/FIGnnn_bg.png); không sửa main.tex.
"""
import os, sys, pathlib
from PIL import Image

pkg = pathlib.Path(sys.argv[1])
ONLY = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
def want(name): return ONLY is None or name in ONLY
ARW = '-{Latex[length=2mm]}'


def mk(u):
    return lambda x, y: f'({x*u:.2f}pt,{-y*u:.2f}pt)'


def add(a, b, k=1): return (a[0] + k * b[0], a[1] + k * b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def photo(name, box, orig_w):
    """cắt phần ảnh chụp từ bản imgprint (fig/NAME.png, phóng k lần) -> fig/NAME_bg.png; trả (x0, y0, rộng) pixel gốc.
    Qua figflow: ảnh đã cắt sẵn, box lấy từ FIGFLOW_PHOTO_BOX (một nguồn duy nhất: figplan)."""
    env = os.environ.get('FIGFLOW_PHOTO_BOX')
    if env and want(name) and (pkg / 'fig' / f'{name}_bg.png').exists():
        x0, y0, x1, y1 = [float(v) for v in env.split(',')]
        return x0, y0, x1 - x0
    if not want(name): return box[0], box[1], box[2] - box[0]
    src = Image.open(pkg / 'fig' / f'{name}.png'); k = src.width / orig_w
    x0, y0, x1, y1 = box
    src.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(pkg / 'fig' / f'{name}_bg.png')
    return x0, y0, x1 - x0


def write(name, rid, lines, note, font=''):
    if not want(name): return
    hdr = f'% {name} | {rid} | TikZ vẽ lại (25k, {note}); ảnh gốc: media/fig/{name}.png\n'
    opt = 'line cap=round,line join=round,>={Latex[length=2mm]}' + (f',font={font}' if font else '')
    body = '\\begin{tikzpicture}[' + opt + ']\n' + '\n'.join(lines) + '\n\\end{tikzpicture}%\n'
    (pkg / 'fig' / f'{name}.tex').write_text(hdr + body, encoding='utf-8')


def img_node(P, u, name, x0, y0, w):
    return f'\\node[anchor=north west,inner sep=0] at {P(x0, y0)} {{\\includegraphics[width={w*u:.2f}pt]{{fig/{name}_bg.png}}}};'


# FIG003 (máy bay A -> B -> C): KHÔNG vẽ ở đây — dùng scene_icons (mau/scene_icons_example.yaml, R3 hướng máy bay theo AC).

# ---------------- FIG004 (Ví dụ 15): a) ảnh nhà gỗ, b) lăng trụ OAB.O'A'B' ----------------
u = 522.4 / 1092; P = mk(u)
x0, y0, w = photo('FIG004', (16, 18, 561, 305), 1092)
O = (797, 187); A = (707, 215); Ap = (887, 276); B = (736, 95)
d = sub(Ap, A)                           # lăng trụ đứng: mọi cạnh bên song song, bằng nhau
Op, Bp = add(O, d), add(B, d)
xT = add(A, sub(A, O), 0.99)             # trục Ox qua O, A
yT = add(Op, d, 0.47)                    # trục Oy qua O, O'
zT = (O[0], 22)
import math
def ang(p, q): return math.degrees(math.atan2(-(q[1] - p[1]), q[0] - p[0]))
a1, a2 = ang(Ap, Op), ang(Ap, Bp)
L = [img_node(P, u, 'FIG004', x0, y0, w),
     f'\\draw[semithick,dashed] {P(*B)} -- {P(*O)} -- {P(*A)} {P(*O)} -- {P(*Op)};',
     f'\\draw[semithick,{ARW}] {P(*O)} -- {P(*zT)};',
     f'\\draw[semithick,{ARW}] {P(*A)} -- {P(*xT)};',
     f'\\draw[semithick,{ARW}] {P(*Op)} -- {P(*yT)};',
     f'\\draw[thick] {P(*A)} -- {P(*B)} -- {P(*Bp)} -- {P(*Op)} -- {P(*Ap)} -- {P(*A)} {P(*Ap)} -- {P(*Bp)};',
     f'\\draw[thin] {P(*Ap)} ++({a1:.1f}:{14*u:.2f}pt) arc[start angle={a1:.1f},end angle={a2:.1f},radius={14*u:.2f}pt];',
     f'\\node at {P(912, 250)} {{$\\alpha$}};',
     f'\\node at {P(815, 30)} {{$z$}};', f'\\node at {P(724, 86)} {{$B$}};', f'\\node at {P(810, 176)} {{$O$}};',
     f'\\node at {P(700, 236)} {{$A$}};', f'\\node at {P(628, 258)} {{$x$}};', f'\\node at {P(932, 146)} {{$B\'$}};',
     f'\\node at {P(997, 232)} {{$O\'$}};', f'\\node at {P(880, 294)} {{$A\'$}};', f'\\node at {P(1052, 290)} {{$y$}};',
     f'\\node at {P(295, 330)} {{a)}};', f'\\node at {P(880, 330)} {{b)}};']
write('FIG004', 'L12.C3.3_1_1.VD15', L, 'a) ảnh nhà gỗ giữ; b) lăng trụ vẽ lại, cạnh bên nắn song song', font='\\small')

# ---------------- FIG006 (Ví dụ 16): khinh khí cầu, hệ trục Nam-Đông ----------------
u = 523.3 / 1506; P = mk(u)
x0, y0, w = photo('FIG006', (12, 16, 738, 449), 1506)
O = (1052, 263); X1 = (920, 365)          # điểm trên Ox ứng với 2 km về phía nam
M = (1152, 365)                          # hình chiếu khinh khí cầu xuống (Oxy): X1 + 1 km về phía đông
Yp = add(O, sub(M, X1))                  # (0;1;0): M - X1 song song Oy
Q = (1152, 163)                          # khinh khí cầu (2;1;0,5)
Zp = sub(Q, sub(M, O))                   # (0;0;0,5): Q - M song song Oz
xT = add(O, sub(X1, O), 1.5); yT = (1350, 263); zT = (1052, 15)
L = [img_node(P, u, 'FIG006', x0, y0, w),
     f'\\draw[thick,{ARW}] {P(*O)} -- {P(*zT)};',
     f'\\draw[thick,{ARW}] {P(*O)} -- {P(*yT)};',
     f'\\draw[thick,{ARW}] {P(*O)} -- {P(*xT)};',
     f'\\draw[thick,dashed] {P(*X1)} -- {P(*M)} -- {P(*Yp)} {P(*M)} -- {P(*Q)} -- {P(*Zp)};',
     f'\\fill {P(*Q)} circle (1.6pt);',
     # khinh khí cầu (icon xám)
     f'\\fill[gray!60,draw=gray!85,line width=.5pt] {P(1145, 135)} .. controls {P(1110, 110)} and {P(1105, 40)} .. {P(1145, 40)}'
     f' .. controls {P(1185, 40)} and {P(1180, 110)} .. {P(1145, 135)} -- cycle;',
     f'\\draw[white,line width=.6pt] {P(1145, 40)} -- {P(1145, 135)} {P(1145, 40)} .. controls {P(1125, 60)} and {P(1128, 110)} .. {P(1145, 135)}'
     f' {P(1145, 40)} .. controls {P(1165, 60)} and {P(1162, 110)} .. {P(1145, 135)};',
     f'\\fill[gray!80] {P(1138, 140)} rectangle {P(1152, 150)};',
     f'\\node at {P(1040, 30)} {{$z$}};', f'\\node at {P(1036, 252)} {{$O$}};', f'\\node at {P(1362, 238)} {{$y$}};',
     f'\\node[anchor=west] at {P(1380, 270)} {{Đông}};', f'\\node at {P(918, 406)} {{$x$}};', f'\\node at {P(865, 436)} {{Nam}};',
     f'\\node[anchor=west] at {P(1170, 218)} {{0,5 km}};', f'\\node at {P(1294, 330)} {{2 km}};', f'\\node at {P(1045, 395)} {{1 km}};']
write('FIG006', 'L12.C3.3_1_1.VD16', L, 'ảnh khinh khí cầu giữ; hệ trục nắn đúng (M-X1 // Oy, Q-M // Oz)', font='\\small')

# ---------------- FIG018 (Bài 49): đĩa treo bằng ba sợi dây ----------------
u = 123.6 / 165; P = mk(u)
O = (81, 20); G = (81, 130); rx, ry = 44, 15
import math
def on_ell(t): return (G[0] + rx * math.cos(math.radians(t)), G[1] - ry * math.sin(math.radians(t)))
A, B, C = on_ell(180), on_ell(125), on_ell(0)
Pt = (81, 228)
L = [  # (bỏ đường cong xám bên trái: nét nền thừa của ảnh gốc khi cắt hình)
     f'\\draw[gray!70,line width={4*u:.2f}pt] {P(13, 18)} -- {P(153, 18)};',
     f'\\fill[gray!20,draw=gray!70] {P(G[0]-rx, G[1])} -- {P(G[0]-rx, G[1]+6)} arc[start angle=180,end angle=360,x radius={rx*u:.2f}pt,y radius={ry*u:.2f}pt] -- {P(G[0]+rx, G[1])} -- cycle;',
     f'\\fill[gray!12,draw=gray!70] {P(*G)} ellipse ({rx*u:.2f}pt and {ry*u:.2f}pt);',
     f'\\draw[semithick] {P(*O)} -- {P(*A)} {P(*O)} -- {P(*B)} {P(*O)} -- {P(*C)};',
     f'\\draw[semithick,{ARW}] {P(*O)} -- {P(*lerp(O, A, .62))};',
     f'\\draw[semithick,{ARW}] {P(*O)} -- {P(*lerp(O, B, .58))};',
     f'\\draw[semithick,{ARW}] {P(*O)} -- {P(*lerp(O, C, .6))};',
     f'\\draw[dashed] {P(*G)} -- {P(*C)};',
     f'\\draw[semithick,{ARW}] {P(*G)} -- {P(*Pt)};',
     f'\\fill {P(*G)} circle (1.3pt);',
     f'\\draw[thin] {P(115, 100)} -- {P(136, 86)} {P(120, 122)} -- {P(133, 110)};',
     f'\\node at {P(92, 27)} {{$O$}};', f'\\node at {P(41, 82)} {{$\\vec{{F_{{1}}}}$}};', f'\\node at {P(78, 77)} {{$\\vec{{F_{{2}}}}$}};',
     f'\\node at {P(117, 79)} {{$\\vec{{F_{{3}}}}$}};', f'\\node at {P(141, 82)} {{$L$}};', f'\\node[font=\\footnotesize] at {P(146, 103)} {{18 in}};',
     f'\\node at {P(68, 106)} {{$B$}};', f'\\node at {P(53, 132)} {{$A$}};', f'\\node at {P(135, 131)} {{$C$}};',
     f'\\node at {P(91, 190)} {{$\\vec{{P}}$}};']
write('FIG018', 'L12.C3.3_1_1.B48', L, 'minh họa Bài 49 vẽ lại, đĩa xám')
print('ghi:', ', '.join(n for n in ('FIG004', 'FIG006', 'FIG018') if want(n)))
