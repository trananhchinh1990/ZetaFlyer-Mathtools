#!/usr/bin/env python3
"""chonghinh_do.py — [07j] ĐO ĐỘ KHỚP bản vẽ lại với ảnh gốc bằng chồng pixel (precision/recall theo dung sai px GỐC) + ảnh diff.
  python3 chonghinh_do.py GOI FIG WPT_PT [NGUONG_GOC=175]
Dựng fig/FIG.tex với \\useasboundingbox đúng khung ảnh gốc, render 2×, so với gốc phóng 2×. precision = nét bản vẽ nằm trong dung sai của mực gốc;
recall = mực gốc nằm trong dung sai của bản vẽ. Hình có nền xám (gốc G0 bỏ nền): đặt NGUONG_GOC thấp (≈120) để chỉ đếm nét đen.
Ảnh: GOI/QA/figflow/work/FIG/FIG_diff.png (xám = trùng, đỏ = chỉ gốc, xanh = chỉ bản vẽ). In kết quả ở 1/2/3 px."""
import pathlib, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage

T = pathlib.Path(__file__).resolve().parent
GOI, F, wpt = pathlib.Path(sys.argv[1]), sys.argv[2], float(sys.argv[3]); thr = float(sys.argv[4]) if len(sys.argv) > 4 else 175
o = Image.open(GOI / 'media' / 'fig' / f'{F}.png').convert('L'); W, Hh = o.size
t = (GOI / 'fig' / f'{F}.tex').read_text(encoding='utf-8')
t = re.sub(r'(\\begin\{tikzpicture\}\[[^\]]*\])', lambda m: m.group(1) + '\\useasboundingbox (0,%d) rectangle (%d,0);' % (-Hh, W), t, count=1)
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); (d / 'body.tex').write_text(t, encoding='utf-8')
    (d / 'e.tex').write_text('\\documentclass[border=0pt]{standalone}\n\\usepackage{%s}\n\\begin{document}\n\\input{body}\n\\end{document}\n' % (T / 'mathdb').as_posix(), encoding='utf-8')
    subprocess.run(['xelatex', '-interaction=nonstopmode', 'e.tex'], cwd=d, capture_output=True)
    subprocess.run(['pdftoppm', '-r', f'{2 * 72 / (wpt / W):.3f}', '-gray', '-png', 'e.pdf', 'e'], cwd=d, check=True)
    n = Image.open(next(d.glob('e-*.png'))).convert('L'); n.load()
n = n.resize((2 * W, 2 * Hh), Image.LANCZOS) if abs(n.size[0] - 2 * W) > 3 or abs(n.size[1] - 2 * Hh) > 3 else n.crop((0, 0, 2 * W, 2 * Hh))
a = np.asarray(o.resize((2 * W, 2 * Hh), Image.LANCZOS), float); b = np.asarray(n, float)
io, ib = a < thr, b < 150; do, db = ndimage.distance_transform_edt(~io), ndimage.distance_transform_edt(~ib)
for tol in (1, 2, 3): print(f'{F}: dung sai {tol} px gốc: precision {(do[ib] <= 2 * tol).mean():.3f}  recall {(db[io] <= 2 * tol).mean():.3f}')
D = np.full(a.shape + (3,), 255, np.uint8); D[io & (db <= 2)] = (170, 170, 170); D[io & ~(db <= 3)] = (230, 30, 30); D[ib & ~(do <= 3)] = (30, 60, 230)
w = GOI / 'QA' / 'figflow' / 'work' / F; w.mkdir(parents=True, exist_ok=True); Image.fromarray(D).save(w / f'{F}_diff.png'); print('ảnh diff:', w / f'{F}_diff.png')
