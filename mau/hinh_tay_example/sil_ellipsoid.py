"""sil_ellipsoid.py — [14a] đường viền (silhouette) nửa ellipsoid x²/a²+y²/b²+z²/h²=1 (z>=0) trong phép chiếu xiên
P(x,y,z) = (x + kx*y, ky*y + z): in dãy tọa độ TikZ để vẽ `\\draw plot[smooth] coordinates {...}`.
Dùng: python3 sil_ellipsoid.py [a b h kx ky]   (mặc định 3 1.8 0.95 -0.4 0.5 — mẫu mai_vom_oxyz_example.tex)
Quy tắc nét khuất (QUY_TAC G21): nửa SAU elip đáy (y>0), dây thiết diện trên mặt đáy và đoạn trục nằm TRONG vật = nét đứt."""
import sys
import numpy as np
a, b, h, kx, ky = (float(v) for v in sys.argv[1:6]) if len(sys.argv) >= 6 else (3, 1.8, 0.95, -0.4, 0.5)
S = np.diag([a, b, h]); A = np.array([[1, kx, 0], [0, ky, 1]])
d = np.array([-kx, 1, -ky]) if False else np.array([-kx * 1.0, 1.0, -ky])   # hướng nhìn: nghiệm của A d = 0
du = np.linalg.inv(S) @ d; du /= np.linalg.norm(du)
e1 = np.cross(du, [0, 0, 1]); e1 /= np.linalg.norm(e1); e2 = np.cross(du, e1)
ts = np.linspace(0, 2 * np.pi, 721); pts = []; tt = []
for t in ts:
    p = S @ (np.cos(t) * e1 + np.sin(t) * e2)
    if p[2] >= -1e-9: pts.append(A @ p); tt.append(t)
xy = np.array(pts); g = np.diff(tt); k = int(np.argmax(g)) if g.max() > 0.02 else None
if k is not None: xy = np.vstack([xy[k + 1:], xy[:k + 1]])
print(' '.join(f'({x:.3f},{y:.3f})' for x, y in xy[::6]))
