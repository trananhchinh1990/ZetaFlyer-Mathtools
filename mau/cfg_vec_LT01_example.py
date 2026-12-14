"""LT01 — hình khối loại 11 (FIG009 hai cốc nước, FIG010 khối nêm tích phân) vẽ lại thành TikZ vector:
nét/miền xám = trace vector từ gốc (vec_tikz), nhãn R, α vẽ lại bằng chữ LaTeX."""
import sys, pathlib, glob
import tay, vec_tikz
from PIL import Image
pkg = pathlib.Path(sys.argv[1]); F = sys.argv[2]
RONG = {'FIG009': 284.9, 'FIG010': 135.0}
png = glob.glob(str(pkg / 'media' / 'fig' / (F + '.*')))[0]
W, H = Image.open(png).size
T = tay.Hinh(F, W, H, RONG[F])
if F == 'FIG010':
    che = [(18, 106, 43, 132), (2, 188, 29, 212), (78, 141, 100, 164), (163, 142, 192, 166), (240, 148, 256, 166)]
    n = vec_tikz.dung(T, png, k=4, che=che, loc=4, vien=0.0, eps=0.35, net=115)
    for p, t in [((30, 120), '$R$'), ((15, 200), '$R$'), ((89, 153), '$\\alpha$'), ((177, 154), '$R$')]:
        T.nhan(p, t)
    T.raw(f'\\filldraw[fill=black!8,draw=none] {T.P((243, 151))} rectangle {T.P((257, 164))};')
    T.raw(f'\\draw[black!75,line width=0.5pt] {T.P((257, 151))} -- {T.P((243, 151))} -- {T.P((243, 164))};')
    assert W == 306 and H == 247
else:
    n = vec_tikz.dung(T, png, k=4, loc=3, vien=0.0, eps=0.35, net=135)
T.ghi(pkg); print(F, 'vector hóa', n, 'miền')
