"""Thư viện đo/vẽ cho redraw_UD1B.py: khớp hàm với mực ảnh gốc, bám nét (trace), gạch chéo."""
import math, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.optimize import minimize


class Src:
    def __init__(self, path):
        self.L = np.array(Image.open(path).convert('L')).astype(float); self.H, self.W = self.L.shape
        self.mask = self.L < 170; self.dist = distance_transform_edt(~self.mask)
    def d(self, p):
        x, y = int(round(p[0])), int(round(p[1]))
        if not (0 <= x < self.W and 0 <= y < self.H): return 99.0
        return float(self.dist[y, x])
    def on_ink(self, p, r=3): return self.d(p) <= r
    def frac_on(self, pts, r=3): return sum(self.on_ink(p, r) for p in pts) / max(1, len(pts))

    def fit(self, curves, init, free=(1, 1, 1, 1)):
        """curves: [(f, x0, x1)]; init=(ox, oy, ux, uy); tối ưu để các điểm hàm nằm trên mực. -> (ox, oy, ux, uy, độ lệch TB)"""
        def pts(p, n=60):
            ox, oy, ux, uy = p; out = []
            for f, a, b in curves:
                for i in range(n + 1):
                    x = a + (b - a) * i / n; out.append((ox + ux * x, oy - uy * f(x)))
            return out
        def cost(v):
            p = list(init); k = 0
            for i in range(4):
                if free[i]: p[i] = v[k]; k += 1
            return float(np.mean([min(self.d(q), 8) ** 2 for q in pts(p)]))
        v0 = [init[i] for i in range(4) if free[i]]
        best = None
        for dx in (-3, 0, 3):
            r = minimize(cost, [v0[0] + (dx if free[0] else 0)] + v0[1:], method='Nelder-Mead', options=dict(xatol=0.05, fatol=1e-4, maxiter=800))
            if best is None or r.fun < best.fun: best = r
        p = list(init); k = 0
        for i in range(4):
            if free[i]: p[i] = best.x[k]; k += 1
        return (*p, math.sqrt(best.fun))

    def trace(self, guess, w=7, thr=110, step=4):
        """bám nét đậm quanh đường phác guess (list điểm px) theo pháp tuyến -> list điểm đã chỉnh về tâm nét"""
        G = np.array(guess, float); seg = np.hypot(*np.diff(G, axis=0).T); s = np.r_[0, np.cumsum(seg)]
        n = max(2, int(s[-1] / step)); out = []
        for t in np.linspace(0, s[-1], n + 1):
            x = np.interp(t, s, G[:, 0]); y = np.interp(t, s, G[:, 1])
            x2 = np.interp(t + 2, s, G[:, 0]); y2 = np.interp(t + 2, s, G[:, 1]); x1 = np.interp(t - 2, s, G[:, 0]); y1 = np.interp(t - 2, s, G[:, 1])
            tx, ty = x2 - x1, y2 - y1; nn = math.hypot(tx, ty) or 1; nx, ny = -ty / nn, tx / nn
            offs = np.arange(-w, w + 0.01, 0.5); vals = []
            for o in offs:
                px, py = int(round(x + nx * o)), int(round(y + ny * o))
                vals.append(self.L[py, px] if 0 <= px < self.W and 0 <= py < self.H else 255)
            ink = np.array(vals) < thr
            if ink.any():
                idx = np.flatnonzero(ink); br = np.flatnonzero(np.diff(idx) > 1)
                st = np.r_[idx[0], idx[br + 1]]; en = np.r_[idx[br], idx[-1]]
                cs = [(abs(offs[(a + b) // 2]), (a + b) // 2) for a, b in zip(st, en)]
                o = offs[min(cs)[1]]; out.append((x + nx * o, y + ny * o))
            else: out.append((x, y))
        # làm trơn nhẹ
        A = np.array(out); B = A.copy()
        for i in range(1, len(A) - 1): B[i] = (A[i - 1] + 2 * A[i] + A[i + 1]) / 4
        return [tuple(p) for p in B]


def hatch_lines(T, poly, spacing=6.0, w=0.35, ang=45, mau='black!70', phase=None):
    """gạch chéo trong đa giác poly (px) bằng clip"""
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); H = y1 - y0
    T.raw('\\begin{scope}\\clip ' + ' -- '.join(T.P(p) for p in poly) + ' -- cycle;')
    t = math.tan(math.radians(ang)); k = x0 - H
    if phase: xr, yr = phase; k = xr + (yr - y1) / t; k -= spacing * math.ceil((k - (x0 - H)) / spacing)
    while k < x1 + 1:
        T.raw(f'\\draw[line width={w}pt,{mau}] {T.P((k, y1))} -- {T.P((k + H / t, y0))};'); k += spacing
    T.raw('\\end{scope}')


def smooth(T, pts, t=0.5):
    return f'plot[smooth,tension={t}] coordinates {{' + ' '.join(T.P(p) for p in pts) + '}'


def poly(T, pts): return ' -- '.join(T.P(p) for p in pts)


def arrow_axes(T, O, x0, x1, y0, y1, w=0.6, mau='black!70'):
    T.raw(f'\\draw[-{{Latex[length=1.6mm]}},line width={w}pt,{mau}] {T.P((x0, O[1]))} -- {T.P((x1, O[1]))};')
    T.raw(f'\\draw[-{{Latex[length=1.6mm]}},line width={w}pt,{mau}] {T.P((O[0], y0))} -- {T.P((O[0], y1))};')
