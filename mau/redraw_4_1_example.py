"""[mẫu 30b — L12_C2_4_1] Vẽ lại FIG003 (loại 11, tay.py), FIG007 & FIG008 (loại 9) của L12_C2_4_1. Tọa độ = pixel ảnh gốc media/fig."""
import os, sys, pathlib, math
_H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_H)); sys.path.insert(0, str(_H.parent / 'tools'))   # tools = thư mục chứa tay.py / imgprint.py / scene_icons.py
import tay
pkg = pathlib.Path(sys.argv[1]); F = sys.argv[2]
ARW = '-{Latex[length=2mm]}'

def mk(u): return lambda x, y: f'({x*u:.2f}pt,{-y*u:.2f}pt)'

if F == 'FIG003':    # đèn chùm: S.ABCD chóp đều, A,B,C,D trên mép đĩa (elip), S trên trục đĩa
    T = tay.Hinh('FIG003', 284, 263, 151.7)
    cx, cy, rx, ry = 135.5, 210.0, 105.5, 19.0
    S = (134.5, 33.0)
    A = tay.tren_elip((cx, cy), rx, ry, 180); C = tay.tren_elip((cx, cy), rx, ry, 0)
    B = (165.0, 192.0); D = (95.0, 227.5)
    for p in (A, B, C, D):    # quan hệ: bốn điểm thuộc mép đĩa; S trên trục thẳng đứng qua tâm
        assert abs(((p[0]-cx)/rx)**2 + ((p[1]-cy)/ry)**2 - 1) < 0.06, p
    assert abs(S[0] - cx) < 2
    T.raw(f'\\fill[gray!55,draw=black] {T.P((111,25))} rectangle {T.P((160,42))};')
    # đáy đĩa (phần dưới elip) xám đậm
    T.raw(f'\\fill[gray!45,draw=black,line width=0.5pt] {T.P(A)} .. controls {T.P((42,254))} and {T.P((229,254))} .. {T.P(C)} '
          f'arc[start angle=0,end angle=-180,x radius={rx*T.U:.2f}pt,y radius={ry*T.U:.2f}pt] -- cycle;')
    T.elip((cx, cy), rx, ry, w=0.7)
    for P_ in (A, B, C, D):
        T.raw(f'\\draw[line width=1.3pt,gray!70,dash pattern=on 1.6pt off 0.8pt] {T.P(S)} -- {T.P(P_)};')
    for P_ in (S, A, B, C, D): T.cham(P_, 1.3)
    T.nhan(S, '$S$', -0.5, -12); T.nhan(A, '$A$', -15, 6); T.nhan(B, '$B$', 14, -12)
    T.nhan(C, '$C$', 12, 3); T.nhan(D, '$D$', -4, 24)
    T.ghi(pkg)
    sys.exit(0)

import cv2, numpy as np
_H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_H)); sys.path.insert(0, str(_H.parent / 'tools'))   # tools = thư mục chứa tay.py / imgprint.py / scene_icons.py
import imgprint as IP

def write(name, lines, note, opt=''):
    hdr = f'% {name} | vẽ lại ({note}); ảnh gốc: media/fig/{name}.png\n'
    body = '\\begin{tikzpicture}[line cap=round,line join=round,>={Latex[length=2mm]},font=\\small' + opt + ']\n' + '\n'.join(lines) + '\n\\end{tikzpicture}%\n'
    (pkg / 'fig' / f'{name}.tex').write_text(hdr + body, encoding='utf-8')

if F == 'FIG008':    # ảnh phòng + hệ trục Oxyz + đoạn 8 m: nền ảnh làm nhạt, lớp toán TikZ
    W, H, wpt = 476, 310, 252.2; u = wpt / W; P = mk(u)
    src = [p for p in (pkg / 'media' / 'fig').glob('FIG008.png')][0]
    img = IP.load(str(src)); up = IP.upscale(img); S = IP.S
    O = (345.0, 219.5)
    ov = {'O': list(O), 'erase_r': 8, 'axes': {'z': [None, 80], 'x': [127, None], 'y': [459.5, 259.5]},
          'arrows': [[[180, 170.5], [19, 170.5]], [[180, 170.5], [341, 170.5]]],
          'labels': {'z': [330, 91], 'x': [134.5, 204], 'O': [364.5, 207.5], 'y': [454.5, 239]}}
    m = IP._overlay_mask(up.shape[:2], ov)
    cv2.rectangle(m, (158 * S, 146 * S), (205 * S, 168 * S), 255, -1)      # chữ "8 m" đỏ
    for (lx, ly) in ov['labels'].values(): cv2.rectangle(m, (int((lx - 13) * S), int((ly - 13) * S)), (int((lx + 13) * S), int((ly + 13) * S)), 255, -1)
    clean = cv2.inpaint(up, m, 9, cv2.INPAINT_TELEA)
    bg = IP._fade_bg(clean, 0.4); bg = cv2.resize(bg, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(pkg / 'fig' / 'FIG008_bg.png'), bg)
    L = [f'\\node[anchor=north west,inner sep=0] at (0,0) {{\\includegraphics[width={wpt}pt]{{fig/FIG008_bg.png}}}};',
         f'\\draw[line width=1.3pt,{ARW}] {P(*O)} -- {P(345,80)};',
         f'\\draw[line width=1.3pt,{ARW}] {P(*O)} -- {P(127,219.5)};',
         f'\\draw[line width=1.3pt,{ARW}] {P(*O)} -- {P(459.5,259.5)};',
         f'\\draw[line width=0.9pt,<->] {P(19,170.5)} -- {P(341,170.5)};',
         f'\\node[fill=white,fill opacity=0.75,text opacity=1,inner sep=0.8pt] at {P(181,156)} {{8 m}};']
    for t, (x, y) in {'$z$': (330, 91), '$x$': (134.5, 204), '$O$': (364.5, 207.5), '$y$': (454.5, 239)}.items():
        L.append(f'\\node[fill=white,fill opacity=0.75,text opacity=1,inner sep=0.8pt] at {P(x,y)} {{{t}}};')
    L = [l.replace('inner sep=0.8pt] at', 'inner sep=0.8pt,font=\\normalsize] at') for l in L]
    write('FIG008', L, 'ảnh phòng làm nhạt + lớp toán TikZ; quạt giữ như ảnh')

if F == 'FIG007':    # ảnh ghép: ảnh chụp ao | sơ đồ Oxyz chim bói cá
    W, wpt = 832, 442.6; u = wpt / W; P = mk(u)
    x0, y0, x1, y1 = [float(v) for v in os.environ['FIGFLOW_PHOTO_BOX'].split(',')]
    L = [f'\\node[anchor=north west,inner sep=0] at {P(x0,y0)} {{\\includegraphics[width={(x1-x0)*u:.2f}pt]{{fig/FIG007_bg.png}}}};']
    O = (579.5, 183.0)
    L += [f'\\fill[gray!12] {P(*O)} -- {P(809,183)} -- {P(745,335)} -- {P(467,335)} -- cycle;',
          f'\\draw[semithick,{ARW}] {P(*O)} -- {P(579.5,2)};',
          f'\\draw[semithick,{ARW}] {P(*O)} -- {P(809,183)};',
          f'\\draw[semithick,{ARW}] {P(*O)} -- {P(467,334)};',
          f'\\draw[thin] {P(571,181)} rectangle {P(582,193)}; \\draw[thin] {P(581,170)} rectangle {P(592,182)};'
          f'\\draw[thin] {P(571,181)} -- {P(581,170)} {P(582,181)} -- {P(592,170)} {P(582,193)} -- {P(592,182)};']
    for rx, ry in ((62, 17), (45, 12.5), (28, 8), (12, 4)):
        L.append(f'\\draw[gray!70,line width=0.4pt] {P(620,235)} ellipse[x radius={rx*u:.2f}pt,y radius={ry*u:.2f}pt];')
    C, B, A = (709, 85), (617, 231), (595, 266)
    L += [f'\\draw[semithick] {P(*C)} -- {P(*B)};', f'\\draw[semithick,dashed] {P(*B)} -- {P(*A)};']
    L += [f'\\fill {P(*p)} circle (1.4pt);' for p in (C, B, A)]
    # [30b] chim bói cá + cá: icon scene_icons (R3: chim giữ phương gốc, mỏ chúc xuống trái; cá đầu trái như gốc)
    import scene_icons as SI
    for nm, at, wpx, og, hp in (('bird', (718, 48), 82, 211, [list(C), list(B)]), ('fish', (601, 287), 60, 180, None)):
        line, r3 = SI.icon_px(nm, at, wpx, u, og, hp, 'FIG007'); L.append(line); print(r3)
    for t, (x, y) in {'$z$': (566, 9), '$y$': (799, 166), '$O$': (555, 177), '$x$': (457, 318), '$C$': (723, 92), '$B$': (600, 225), '$A$': (576, 264)}.items():
        L.append(f'\\node at {P(x,y)} {{{t}}};')
    write('FIG007', L, 'ảnh chụp ao giữ (imgprint); sơ đồ Oxyz vẽ lại, chim/cá icon xám')
