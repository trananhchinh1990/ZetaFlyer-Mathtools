"""tay.py — [25x] thư viện cho script vẽ tay (figflow loại 11). Viết theo PIXEL ẢNH GỐC để máy CHỒNG HÌNH được.

    import sys; sys.path.insert(0, TOOLS); import tay
    T = tay.Hinh('FIG008', W=167, H=255, rong_pt=108.9)    # W,H = cỡ ảnh gốc media/fig/FIG008.png (px); rong_pt = bề rộng in
    T.net(O, A, w=0.8); T.vecto(O, F1); T.net_dut(G, C); T.elip(G, rx, ry, fill='gray!15'); T.nhan(A, '$A$', dx=-7, dy=4)
    T.ghi(pkg)                                             # ghi fig/FIG008.tex (có khung = cỡ ảnh gốc -> figflow chồng hình)

Tọa độ (x, y) là pixel ảnh gốc, gốc trên-trái, y xuống. Đo trên ảnh lưới (figflow grid). Hàm tiện ích:
  tay.tren_elip(G, rx, ry, goc_do)   điểm trên mép elip (đường tròn nằm ngang nhìn nghiêng), góc đo như đường tròn thật
  tay.goc_tren_elip(G, rx, ry, P)    góc (độ) của điểm P đọc trên ảnh -> dùng để kiểm/ghi quan hệ
  tay.lerp(P, Q, t)
  tay.tron(diem_bam)                [06k] làm trơn đường phác tay sau khi bám nét (spline), không vẽ polyline mấp mô
"""
import math, pathlib


def tron(pts, lech=1.2, buoc=2.5):
    """[06k] làm TRƠN đường bám nét (trace) -> spline bậc 3 tham số, lệch trung bình ≤ `lech` px so với điểm bám, lấy mẫu lại
    mỗi `buoc` px theo độ dài cung; giữ nguyên hai đầu mút. Đường phác tay KHÔNG vẽ bằng polyline của điểm bám (ra mấp mô)."""
    import numpy as np
    from scipy.interpolate import splprep, splev
    P = np.array(pts, float)
    keep = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-6]; P = P[keep]
    if len(P) < 5: return [tuple(p) for p in P]
    seg = np.hypot(*np.diff(P, axis=0).T); u = np.r_[0, np.cumsum(seg)]; u /= u[-1]
    w = np.ones(len(P)); w[0] = w[-1] = 50.0                     # ghim hai đầu mút
    tck, _ = splprep([P[:, 0], P[:, 1]], u=u, w=w, s=len(P) * lech ** 2, k=3)
    L = u[-1] * seg.sum(); n = max(8, int(seg.sum() / buoc))
    uu = np.linspace(0, 1, n + 1); X, Y = splev(uu, tck)
    out = [tuple(p) for p in np.c_[X, Y]]; out[0], out[-1] = tuple(P[0]), tuple(P[-1])
    return out


def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def tren_elip(c, rx, ry, deg): t = math.radians(deg); return (c[0] + rx * math.cos(t), c[1] + ry * math.sin(t))
def goc_tren_elip(c, rx, ry, p): return math.degrees(math.atan2((p[1] - c[1]) / ry, (p[0] - c[0]) / rx)) % 360


class Hinh:
    def __init__(self, fid, W, H, rong_pt):
        self.fid, self.W, self.H, self.U = fid, W, H, rong_pt / W; self.L = []

    def P(self, p): return f'({p[0] * self.U:.2f}pt,{-p[1] * self.U:.2f}pt)'
    def raw(self, s): self.L.append(s)
    def net(self, a, b, w=0.8, mau=''): self.L.append(f'\\draw[line width={w}pt{"," + mau if mau else ""}] {self.P(a)} -- {self.P(b)};')
    def net_dut(self, a, b, w=0.5): self.L.append(f'\\draw[dashed,line width={w}pt] {self.P(a)} -- {self.P(b)};')
    def vecto(self, a, b, w=1.2, dau=1.6): self.L.append(f'\\draw[-{{Latex[length={dau}mm]}},line width={w}pt] {self.P(a)} -- {self.P(b)};')
    def cham(self, p, r=0.9): self.L.append(f'\\fill {self.P(p)} circle ({r}pt);')
    def elip(self, c, rx, ry, w=0.6, fill=None, draw='black'):
        self.L.append(f'\\draw[line width={w}pt,draw={draw}{",fill=" + fill if fill else ""}] {self.P(c)} '
                      f'ellipse[x radius={rx * self.U:.2f}pt,y radius={ry * self.U:.2f}pt];')
    def nhan(self, p, txt, dx=0, dy=0): self.L.append(f'\\node at {self.P((p[0] + dx, p[1] + dy))} {{{txt}}};')

    def tex(self):
        k = f'\\useasboundingbox (0pt,0pt) rectangle ({self.W * self.U:.2f}pt,{-self.H * self.U:.2f}pt);   % KHUNG = ảnh gốc (figflow chồng hình)'
        return (f'% {self.fid} | vẽ tay (tay.py, loại 11) theo pixel ảnh gốc media/fig/{self.fid}.png {self.W}x{self.H}\n'
                '\\begin{tikzpicture}[line cap=round,line join=round,font=\\scriptsize]\n' + k + '\n' + '\n'.join(self.L) + '\n\\end{tikzpicture}%\n')

    def doi_nhan(self, t):
        """[06k] áp dụng CFG/nhan_doi.yaml (nhancheck --ghi): node có chữ + tâm khớp (±2 px) -> thêm xshift/yshift (không đổi tọa độ nét)"""
        import os, re, sys
        f = pathlib.Path(os.environ.get('MATHDB_CFG') or pathlib.Path(sys.argv[0]).resolve().parent) / 'nhan_doi.yaml'
        if not f.exists(): return t
        import yaml
        lst = (yaml.safe_load(f.read_text(encoding='utf-8')) or {}).get(self.fid) or []
        if not lst: return t
        norm = lambda s: re.sub(r'[{}\s]', '', re.sub(r'\\(?:small|footnotesize|scriptsize|normalsize|large|tiny|bfseries|itshape)\b|\\fontsize\{[^}]*\}\{[^}]*\}\\selectfont', '', s))   # = nhancheck
        pat = re.compile(r'(\\node)(\[[^\]]*\])?(\s*at\s*\(\s*(-?[\d.]+)pt\s*,\s*(-?[\d.]+)pt\s*\)\s*)\{(.*?)\};'
                         r'|(\(\s*(-?[\d.]+)pt\s*,\s*(-?[\d.]+)pt\s*\)\s*node)(\[[^\]]*\])?(\s*)\{(.*?)\}(?=\s*(?:;|--|\())', re.S)
        used = []
        def rep(m):
            if m.group(1): x, y, txt, opt = float(m.group(4)), float(m.group(5)), m.group(6), m.group(2)
            else: x, y, txt, opt = float(m.group(8)), float(m.group(9)), m.group(12), m.group(10)
            px, py = x / self.U, -y / self.U
            d = next((d for d in lst if d['nhan'] == norm(txt) and abs(d['tai'][0] - px) <= 2 and abs(d['tai'][1] - py) <= 2), None)
            if not d: return m.group(0)
            used.append(d['nhan'])
            sh = f"xshift={d['doi'][0] * self.U:.2f}pt,yshift={-d['doi'][1] * self.U:.2f}pt"
            o = '[' + sh + (',' + opt[1:-1] if opt else '') + ']'
            if m.group(1): return m.group(1) + o + m.group(3) + '{' + txt + '};'
            return m.group(7) + o + m.group(11) + '{' + txt + '}'
        t = pat.sub(rep, t)
        print(f'{self.fid}: dời {len(used)}/{len(lst)} nhãn theo nhan_doi.yaml')
        return t

    def ghi(self, pkg):
        d = pathlib.Path(pkg) / 'fig'; d.mkdir(exist_ok=True); (d / f'{self.fid}.tex').write_text(self.doi_nhan(self.tex()), encoding='utf-8')
        print(f'{self.fid}: ghi fig/{self.fid}.tex')
