#!/usr/bin/env python3
"""scene_icons.py — ảnh minh họa: VẬT -> icon đơn giản, TOÁN (trục/vectơ/nhãn) -> vẽ như ảnh gốc.
Quy tắc R1-R9: QUY_TAC_HINH_TRA_CUU.md mục 4.6. Cắm vào scene_tikz.py (cùng thư mục).

Mục spec (chế độ px: tọa độ = pixel ảnh gốc, y hướng xuống):
  icon:   {name, at, size_px, heading_px: [[x0,y0],[x1,y1]], orig_heading: <độ>}      R3
  varrow: {a: [x,y] | icon, b: [x,y], label, label_at, style}                           R2, R4
  point:  {at, label, pos, dot}        grad: {box: [x0,y0,x1,y1], top, bottom}
  (chế độ proj còn có: vec, sea)
Kiểm tự động: R3 hướng vật, R7 nhãn đè nét, R9 vectơ bị vật che (tự thu nhỏ vật <= 25%, rồi R9b kéo dài vectơ <= 8%
nếu spec khai vec_len: free và vectơ không chạm vectơ khác; còn lỗi -> QA).
Dùng:  python3 scene_icons.py scene.yaml OUT [FIG1,FIG2] [--anh GOC.png] [--in-xam]
       [03b] mặc định GIỮ MÀU (G0.2, R5): nền/biển/trời như spec, mỗi icon tô màu chủ đạo của vật trên ảnh gốc (`--anh`, figflow tự truyền;
       spec icon `mau: '#rrggbb'` thắng; gốc không màu -> icon xám). `--in-xam` = bản đen trắng cũ (chỉ khi người dùng muốn bỏ màu).
       python3 scene_icons.py scene.yaml GOI --apply                    (ghi GOI/fig + thay vào GOI/main.tex)
Mã thoát 1 nếu còn QA.
"""
import copy, math, os, re, sys
import yaml
import scene_tikz as st

TH = {"dir_tol": 15, "min_out": 0.60, "tip_mm": 3.0, "shrink": 0.9, "min_scale": 0.75, "lab_r": 0.36,
      "ext_step": 0.02, "ext_max": 0.08}   # R9b: kéo dài vectơ tối đa 8% (chỉ khi spec khai vec_len: free)
O = "draw=black!65,line width=0.6pt"          # R8: viền vật
D = "black!50,line width=0.4pt"               # R8: nét chi tiết trong vật

ICONS = {
"plane": r"""
\fill[blue!55!cyan,%(o)s] (-0.40,0.03) -- (-0.50,0.27) -- (-0.39,0.27) -- (-0.22,0.03) -- cycle;
\fill[gray!35,%(o)s] (0.02,0.05) -- (-0.20,0.30) -- (-0.09,0.30) -- (0.17,0.05) -- cycle;
\fill[white,%(o)s] (-0.5,0.0) .. controls (-0.5,0.07) and (-0.45,0.085) .. (-0.35,0.085) -- (0.28,0.085)
  .. controls (0.46,0.085) and (0.52,0.03) .. (0.5,-0.005) .. controls (0.46,-0.07) and (0.36,-0.085) .. (0.25,-0.085)
  -- (-0.30,-0.07) .. controls (-0.44,-0.05) and (-0.5,-0.03) .. (-0.5,0.0) -- cycle;
\draw[blue!60!cyan,line width=0.8pt] (-0.30,0.012) -- (0.30,0.012);
\fill[gray!15,%(o)s] (0.06,-0.04) -- (-0.20,-0.30) -- (-0.08,-0.30) -- (0.22,-0.04) -- cycle;
\fill[gray!55,%(o)s] (0.05,-0.12) ellipse (0.075 and 0.04);
\fill[cyan!40,draw=%(d)s] (0.34,0.03) -- (0.44,0.03) -- (0.46,0.0) -- (0.34,0.0) -- cycle;
""",
"submarine": r"""
\fill[gray!60,%(o)s] (-0.50,-0.10) -- (-0.60,-0.17) -- (-0.60,0.17) -- (-0.50,0.10) -- cycle;
\fill[yellow!85!orange,%(o)s] (0,0) ellipse (0.50 and 0.17);
\fill[yellow!85!orange,%(o)s,rounded corners=1.5pt] (-0.14,0.15) rectangle (0.14,0.29);
\draw[%(d)s] (0.02,0.29) -- (0.02,0.41) -- (0.10,0.41);
\foreach \px in {-0.26,-0.06,0.14,0.34}{\fill[cyan!35,draw=%(d)s] (\px,0.0) circle (0.045);}
""",
"boat": r"""
\draw[%(d)s] (0.02,0.40) -- (0.02,0.86) (-0.34,0.15) -- (0.02,0.80) (0.02,0.80) -- (0.42,0.2);
\fill[white,%(o)s] (-0.16,0.15) rectangle (0.18,0.42);
\fill[cyan!35,draw=%(d)s] (-0.11,0.25) rectangle (-0.02,0.35) (0.04,0.25) rectangle (0.13,0.35);
\fill[orange!75,%(o)s] (-0.55,0.17) -- (-0.43,-0.10) -- (0.40,-0.10) -- (0.58,0.20) -- cycle;
\fill[white,draw=%(d)s] (-0.25,0.04) circle (0.055) (-0.08,0.04) circle (0.055);
""",
"drone_box": r"""
\draw[%(d)s] (-0.12,0.07) -- (-0.44,0.16) (0.12,0.07) -- (0.44,0.16) (-0.12,0.07) -- (-0.30,0.30) (0.12,0.07) -- (0.30,0.30);
\fill[gray!35,%(o)s] (-0.44,0.16) ellipse (0.15 and 0.025) (0.44,0.16) ellipse (0.15 and 0.025)
  (-0.30,0.30) ellipse (0.11 and 0.02) (0.30,0.30) ellipse (0.11 and 0.02);
\fill[gray!12,%(o)s,rounded corners=2pt] (-0.15,0.0) rectangle (0.15,0.16);
\draw[%(d)s] (-0.09,0.0) -- (-0.32,-0.16) (0.09,0.0) -- (0.32,-0.16);
\fill[brown!35!orange!80,%(o)s] (-0.40,-0.16) rectangle (0.40,-0.62);
\draw[%(d)s] (-0.2,-0.16) -- (-0.2,-0.62) (0.2,-0.16) -- (0.2,-0.62);
""",
"rig": r"""
\draw[black!65,line width=0.7pt] (-0.36,-0.08) -- (-0.36,0.38) (0.36,-0.08) -- (0.36,0.38) (-0.12,-0.08) -- (-0.12,0.38) (0.12,-0.08) -- (0.12,0.38);
\draw[%(d)s] (-0.36,0.0) -- (-0.12,0.28) (-0.12,0.0) -- (-0.36,0.28) (0.12,0.0) -- (0.36,0.28) (0.36,0.0) -- (0.12,0.28);
\fill[white,%(o)s] (-0.52,0.38) rectangle (0.52,0.48);
\fill[red!60!orange!70,%(o)s] (-0.46,0.48) rectangle (-0.18,0.62);
\fill[white,%(o)s] (0.30,0.48) rectangle (0.46,0.66);
\draw[black!65,line width=0.6pt] (0.0,0.48) -- (-0.09,1.05) -- (0.09,1.05) -- cycle (0.18,0.48) -- (0.50,0.80);
\draw[%(d)s] (-0.03,0.68) -- (0.03,0.68) (-0.05,0.86) -- (0.05,0.86);
""",
"cloud": r"""
\fill[white,draw=cyan!45!blue!30,line width=0.4pt] (-0.35,0) .. controls (-0.5,0.0) and (-0.5,0.2) .. (-0.30,0.2)
 .. controls (-0.30,0.38) and (-0.05,0.42) .. (0.02,0.28) .. controls (0.12,0.42) and (0.38,0.38) .. (0.38,0.2)
 .. controls (0.55,0.2) and (0.55,0) .. (0.35,0) -- cycle;
""",
"bird": r"""
\fill[gray!70,%(o)s] (-0.34,0.06) -- (-0.52,0.12) -- (-0.48,0.0) -- (-0.53,-0.08) -- (-0.34,-0.04) -- cycle;
\fill[gray!25,%(o)s] (-0.02,0.07) -- (0.04,0.40) -- (0.13,0.60) -- (0.19,0.52) -- (0.16,0.30) -- (0.12,0.06) -- cycle;
\draw[%(d)s] (0.05,0.12) -- (0.10,0.46) (0.10,0.10) -- (0.15,0.40);
\fill[gray!45,%(o)s] (-0.05,0.0) ellipse (0.31 and 0.11);
\fill[gray!15,draw=%(d)s] (-0.28,-0.03) .. controls (-0.15,-0.11) and (0.12,-0.12) .. (0.24,-0.04) .. controls (0.10,-0.02) and (-0.12,-0.01) .. (-0.28,-0.03) -- cycle;
\fill[gray!35,%(o)s] (-0.12,0.05) -- (-0.36,0.40) -- (-0.24,0.46) -- (-0.04,0.20) -- (0.04,0.05) -- cycle;
\draw[%(d)s] (-0.12,0.10) -- (-0.29,0.40) (-0.06,0.10) -- (-0.20,0.38);
\fill[gray!70,%(o)s] (0.27,0.04) circle (0.11);
\fill[white] (0.30,0.075) circle (0.025); \fill[black] (0.305,0.075) circle (0.012);
\fill[black!80] (0.36,0.075) -- (0.64,0.005) -- (0.36,0.0) -- cycle;
""",
"fish": r"""
\fill[gray!55,%(o)s] (-0.30,0.0) -- (-0.52,0.16) -- (-0.45,0.0) -- (-0.52,-0.16) -- cycle;
\fill[gray!55,%(o)s] (-0.02,0.14) -- (0.08,0.25) -- (0.20,0.14) -- cycle;
\fill[gray!35,%(o)s] (0.5,0.0) .. controls (0.36,0.17) and (-0.15,0.18) .. (-0.32,0.02) -- (-0.32,-0.02) .. controls (-0.15,-0.16) and (0.36,-0.15) .. (0.5,0.0) -- cycle;
\fill[gray!12] (0.46,-0.02) .. controls (0.30,-0.12) and (-0.12,-0.12) .. (-0.28,-0.03) -- (0.46,-0.02) -- cycle;
\draw[%(d)s] (0.30,0.11) arc[start angle=70,end angle=-70,radius=0.115];
\fill[black] (0.39,0.03) circle (0.022);
""",
}
EXT = {"plane": (-.5, -.3, .5, .3), "submarine": (-.6, -.17, .5, .41), "boat": (-.55, -.1, .58, .86),
       "drone_box": (-.59, -.62, .59, .32), "rig": (-.52, -.08, .52, 1.05), "cloud": (-.5, 0, .55, .42),
       "bird": (-.53, -.12, .64, .60), "fish": (-.52, -.16, .5, .25)}
SOLID = {"plane", "submarine", "boat", "drone_box", "rig", "bird", "fish"}          # cloud = nền, không tính R9
TURN = {"plane", "submarine", "boat", "bird", "fish"}

CHECKS, CUR, R9 = [], {"fig": "?"}, {"fail": set(), "rows": []}
PANEL = re.compile(r"\\begin\{scope\}\[shift=\{\(([-\d.]+),0\)\}\]$")

# ------------------------------------------------ hình học
def _ang(v): return math.degrees(math.atan2(v[1], v[0]))
def _dv(a, b): return (a - b + 180) % 360 - 180
def _hpx(pp): (x0, y0), (x1, y1) = pp; return math.degrees(math.atan2(-(y1 - y0), x1 - x0))
def _proj_vec(sc, at, v):
    p0 = sc.P(at); p1 = sc.P([at[i] + v[i] for i in range(3)]); return (p1[0] - p0[0], p1[1] - p0[1])
def _poly(cx, cy, s, h, flip, e):
    c, n = math.cos(h), math.sin(h); out = []
    for x, y in ((e[0], e[1]), (e[2], e[1]), (e[2], e[3]), (e[0], e[3])):
        x = -x if flip else x; out.append((cx + s * (x * c - y * n), cy + s * (x * n + y * c)))
    return out
def _inside(p, poly):
    x, y = p; r = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): r = not r
    return r
def _sd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy or 1e-12
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
def _dpoly(p, poly): return 0.0 if _inside(p, poly) else min(_sd(p, a, b) for a, b in zip(poly, poly[1:] + poly[:1]))
def _hits(box, segs):
    x0, y0, x1, y1 = box; h = 0
    for a, b in segs:
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.04))
        h += sum(1 for t in range(n + 1) if x0 < a[0] + (b[0] - a[0]) * t / n < x1 and y0 < a[1] + (b[1] - a[1]) * t / n < y1)
    return h
def _panel(sc): return sum(1 for l in sc.L if PANEL.match(l))

# ------------------------------------------------ mục vẽ
ANH = {"a": None}          # [03b] ảnh gốc (RGB numpy) để lấy màu vật


def _hex(c): return '#%02x%02x%02x' % tuple(int(round(t)) for t in c)


def mau_vat(at, size_px):
    """[03b] màu chủ đạo của VẬT quanh `at` (px ảnh gốc): bỏ nền (màu trung vị ở vành quanh vật), nét tối, nền trắng;
    chỉ lấy điểm có màu rõ, khác nền ΔRGB > 45. None nếu vật không có màu (icon giữ xám)."""
    import numpy as np
    a = ANH["a"]
    if a is None or size_px is None: return None
    H, W = a.shape[:2]; r = max(4, int(0.35 * float(size_px))); R_ = max(r + 4, int(1.0 * float(size_px))); x, y = int(at[0]), int(at[1])
    yy, xx = np.mgrid[max(0, y - R_):min(H, y + R_ + 1), max(0, x - R_):min(W, x + R_ + 1)]
    d = np.hypot(xx - x, yy - y); q = a[yy, xx].astype(int)
    trong, vanh = q[d <= r], q[(d > 0.75 * float(size_px)) & (d <= R_)]   # vành nền ngoài thân vật (thân ≈ nửa size_px)
    if not len(trong): return None
    nen = np.median(vanh, axis=0) if len(vanh) else np.array([255, 255, 255])
    sat = trong.max(axis=1) - trong.min(axis=1)
    giu = (sat > 40) & (trong.max(axis=1) > 60) & (trong.min(axis=1) < 235) & (np.abs(trong - nen).max(axis=1) > 45)
    if giu.sum() < max(20, 0.08 * len(trong)): return None
    return _hex(np.median(trong[giu], axis=0))


def to_mau(body, hexc, k):
    """[03b] đổi các mức xám của icon (gray!NN) thành sắc độ của màu vật: giữ thứ tự đậm nhạt"""
    import re as _re
    ten = f"mdbi{k}"
    def sub(m):
        n = int(m.group(1))
        return f"{ten}!{min(100, round(n * 1.6))}" if n <= 62 else f"{ten}!{max(40, 100 - round((n - 62) * 1.5))}!black"
    return f"\\definecolor{{{ten}}}{{HTML}}{{{hexc[1:].upper()}}}" + _re.sub(r"gray!(\d+)", sub, body)


def icon(self, name, at, size=1.0, along=None, heading=None, expect=None, note=None,
         size_px=None, heading_px=None, expect_px=None, orig_heading=None, _key=None, mau=None):
    at = st.v3(at); x, y = self.P(at)
    if size_px is not None: size = size_px * getattr(self, "k", 0.03)
    h, vh = 0.0, None
    if heading_px is not None: vh = _hpx(heading_px)
    elif along is not None: vh = _ang(_proj_vec(self, at, st.v3(along)))
    if expect_px is not None: vh = _hpx(expect_px)
    elif expect is not None: vh = _ang(_proj_vec(self, at, st.v3(expect)))
    if orig_heading is not None:            # R3: phương gốc, chiều theo vectơ, lệch <= 15° -> nắn song song
        o = float(orig_heading)
        if vh is None: h, s_, dl = o, "OK", 0.0
        else:
            o2 = o if abs(_dv(o, vh)) <= 90 else o + 180; dl = abs(_dv(o2, vh))
            h, s_ = (vh, "OK") if dl <= TH["dir_tol"] else (o2, "QA")
        CHECKS.append((CUR["fig"], f"R3 {name}: mũi {h:.1f}°, phương gốc {o:.0f}°, lệch {dl:.1f}°", s_))
    elif vh is not None: h = vh
    elif heading is not None: h = float(heading)
    flip = name in TURN and math.cos(math.radians(h)) < 0
    hr = h - 180 if flip else h
    if name not in TURN and along is None and heading is None and heading_px is None: hr, flip = 0.0, False
    body = ICONS[name] % {"o": O, "d": D}
    if ANH.get("mau", True):                 # [03b] icon mang màu vật gốc (spec `mau` thắng; gốc không màu -> giữ xám)
        c_ = mau or (mau_vat(at[:2], size_px) if getattr(self, "pr", None) == "px" else None)   # chỉ đo khi tọa độ là pixel ảnh gốc
        if c_: body = to_mau(body, c_, len(self.__dict__.get("icons", []))); CHECKS.append((CUR["fig"], f"màu {name}: {c_}" + (" (spec)" if mau else " (đo trên gốc)"), "OK"))
    self.raw(f"\\begin{{scope}}[shift={{({x:.3f},{y:.3f})}},scale={size:.3f},rotate={hr:.2f}{',xscale=-1' if flip else ''}]{body}\\end{{scope}}")
    poly = _poly(x, y, size, math.radians(hr), flip, EXT[name])
    self.__dict__.setdefault("icons", []).append({"key": _key, "name": name, "poly": poly, "panel": _panel(self)})
    self._icon_at = at
    for p in poly: self.segs.append((p, p))          # chỉ để tính khung hình

def varrow(self, a, b, label=None, label_at=None, style="line width=1.6pt", pos="center", head="2.6mm", r9=None,
           group=None, _key=None, _ext=None):
    """R9 chỉ áp cho vectơ (a: icon, nhãn có \\vec, hoặc r9: true); trục tọa độ không kiểm."""
    if r9 is None: r9 = a == "icon" or (label is not None and "\\vec" in label)
    if a == "icon": a = self._icon_at                  # R4: gốc vectơ tại tâm vật
    self.path([a, b], f"{style},-{{Stealth[length={head}]}}")
    if r9: self.__dict__.setdefault("vecs", []).append({"a": self.P(a), "b": self.P(b), "panel": _panel(self), "lab": label or "", "key": _key})
    if label: self.label(self.P(label_at if label_at else b), label, pos)

def vec(self, at, v, k=1.0, label=None, style="line width=1.6pt", pos="auto", nose=None):
    at = st.v3(at); v = st.v3(v)
    if nose:
        d = _proj_vec(self, at, v); L = math.hypot(*d) or 1.0
        at = [at[i] + (0.55 * nose / L) * v[i] for i in range(3)]
    varrow(self, at, [at[i] + k * v[i] for i in range(3)], label, None, style, pos, r9=True)

def grad(self, box, top="white", bottom="white", line=None):
    x0, y0, x1, y1 = box; p0 = self.P([x0, y0]); p1 = self.P([x1, y1])
    self.raw(f"\\shade[top color={top},bottom color={bottom},draw=none] ({p0[0]:.3f},{p0[1]:.3f}) rectangle ({p1[0]:.3f},{p1[1]:.3f});")
    if line: self.raw(f"\\draw[{line}] ({p0[0]:.3f},{p0[1]:.3f}) -- ({p1[0]:.3f},{p0[1]:.3f});")
    self.__dict__.setdefault("bgs", []).append((p0, p1, top, bottom, _panel(self)))
    self.segs += [(p0, p0), (p1, p1)]

def sea(self, o, u, v, fill="cyan!18"):
    o, u, v = st.v3(o), st.v3(u), st.v3(v)
    self.path([o, st.add(o, u), st.add(st.add(o, u), v), st.add(o, v)], f"draw=cyan!50!blue!50,thin,fill={fill}", cycle=True)

def point(self, at, label=None, pos="auto", dot=True, size=1.4):
    p = self.P(at)
    if dot: self.labels.append((p, "@@DOT@@", "right", size))
    if label:
        self.label(p, f"${label}$", pos)
        if self.pr != "px": self.pts.append((label, st.v3(at)))

for _f in (icon, varrow, vec, grad, sea, point): setattr(st.Scene, _f.__name__, _f)


def icon_px(name, at, width_px, u, orig_heading, heading_px=None, fig='?', mau=None):
    """[30b] icon cho script loại 9/11: at, width_px = pixel ảnh gốc; u = pt/px. R3: phương gốc orig_heading (độ, toán học),
    chiều theo heading_px [[x0,y0],[x1,y1]] nếu có (lệch <= 15° -> nắn song song, lớn hơn -> giữ gốc + QA).
    Trả (dòng TikZ, dòng R3 'OK'/'QA')."""
    o = float(orig_heading); h, s_, dl = o, 'OK', 0.0
    if heading_px is not None:
        vh = _hpx(heading_px); o2 = o if abs(_dv(o, vh)) <= 90 else o + 180; dl = abs(_dv(o2, vh))
        h, s_ = (vh, 'OK') if dl <= TH['dir_tol'] else (o2, 'QA')
    flip = name in TURN and math.cos(math.radians(h)) < 0
    hr = h - 180 if flip else h
    e = EXT[name]; s = width_px * u / 28.4528 / (e[2] - e[0])          # cm / đơn vị icon
    x, y = at[0] * u / 28.4528, -at[1] * u / 28.4528
    body = ICONS[name] % {'o': O, 'd': D}
    if mau: body = to_mau(body, mau, 0)      # [03b] script loại 9/11 truyền màu vật (vd. scene_icons.mau_vat sau khi nạp ANH)
    line = f"\\begin{{scope}}[shift={{({x:.3f},{y:.3f})}},scale={s:.3f},rotate={hr:.2f}{',xscale=-1' if flip else ''}]{body}\\end{{scope}}"
    return line, f"{fig} {'QA ' if s_ == 'QA' else ''}R3 {name}: mũi {h:.1f}°, phương gốc {o:.0f}°, lệch {dl:.1f}° {s_}"

# ------------------------------------------------ R7 nhãn + R9 vectơ (chạy khi đã biết tỉ lệ in)
def _place(sc, scale, placed):
    dxs = [float(m.group(1)) for l in sc.L for m in [PANEL.match(l)] if m]
    sh = lambda pts, pn: [(x + (dxs[pn] if pn < len(dxs) else 0), y) for x, y in pts]
    icons = [dict(i, sp=sh(i["poly"], i["panel"])) for i in sc.__dict__.get("icons", [])]
    solid = [i for i in icons if i["name"] in SOLID]
    # R9
    for n, v in enumerate(sc.__dict__.get("vecs", [])):
        ps = [i for i in solid if i["panel"] == v["panel"]]
        if not ps: continue
        a, b = v["a"], v["b"]; N = 60
        inside = sum(1 for t in range(N + 1) if any(_inside((a[0] + (b[0] - a[0]) * t / N, a[1] + (b[1] - a[1]) * t / N), i["poly"]) for i in ps)) / (N + 1)
        tip = min(_dpoly(b, i["poly"]) for i in ps) * scale * 10
        bad = []
        if 1 - inside < TH["min_out"]: bad += [i for i in ps if any(_inside((a[0] + (b[0] - a[0]) * t / N, a[1] + (b[1] - a[1]) * t / N), i["poly"]) for t in range(1, N + 1))]
        if tip < TH["tip_mm"]: bad += [i for i in ps if _dpoly(b, i["poly"]) * scale * 10 < TH["tip_mm"]]
        R9["fail"] |= {i["key"] for i in bad if i["key"] is not None}
        R9["rows"].append((re.sub(r"\\[a-z]+|[{}$]", "", v["lab"]) or f"#{n}", 1 - inside, tip, not bad, v.get("key")))
    # R7
    out, boxes = [], []
    bgs = [(sh([p0, p1], pn), t, b) for p0, p1, t, b, pn in sc.__dict__.get("bgs", [])]
    for (p, text, pos, size) in sc.labels:
        if text == "@@DOT@@": continue
        plain = re.sub(r"\\[a-z]+|[{}$^]", "", text)
        w = (len(plain) * (4.2 if size else 5.2) + 2) / 28.4527 / scale; h = (8 if size else 9.5) / 28.4527 / scale
        g = 2.0 / 28.4527 / scale
        cands = []
        for r in (0, TH["lab_r"] / 3, 2 * TH["lab_r"] / 3, TH["lab_r"]):
            if pos == "center":
                dirs = [(0, 0)] if r == 0 else [(math.cos(math.radians(t)), math.sin(math.radians(t))) for t in range(0, 360, 45)]
                cands += [(p[0] + r * dx, p[1] + r * dy, r) for dx, dy in dirs]
            else:
                for c in ([pos] if pos != "auto" else st.ORDER):
                    dx, dy, _ = st.COMPASS[c]
                    cands.append((p[0] + dx * (g + r + w / 2), p[1] + dy * (g + r + h / 2), r + 0.01 * st.ORDER.index(c)))
        best = None
        for cx, cy, r in cands:
            box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            hit = _hits(box, sc.segs)
            ico = sum(1 for i in solid for q in ((cx, cy), box[:2], box[2:], (box[0], box[3]), (box[2], box[1])) if _inside(q, i["sp"]))
            ov = sum(1 for bb in boxes if not (box[2] < bb[0] or box[0] > bb[2] or box[3] < bb[1] or box[1] > bb[3]))
            cost = hit * 10 + ico * 15 + ov * 25 + r * 3
            if best is None or cost < best[0]: best = (cost, cx, cy, box, hit + ico)
        _, cx, cy, box, dirty = best; boxes.append(box)
        fill = ""
        if dirty:                                       # R7: hết chỗ trống -> nền cùng màu nền tại đó
            col = "white"
            for (q0, q1), t, b in bgs:
                if min(q0[0], q1[0]) <= cx <= max(q0[0], q1[0]) and min(q0[1], q1[1]) <= cy <= max(q0[1], q1[1]):
                    col = t if abs(cy - q0[1]) < abs(cy - q1[1]) else b
            fill = f",fill={col}"; CHECKS.append((CUR["fig"], f"R7 nhãn {plain}: không có chỗ trống, nền {col}", "QA"))
        font = f",font={size}" if size else ""
        out.append(f"\\node[inner sep=0pt{fill}{font}] at ({cx:.3f},{cy:.3f}) {{{text}}};")
    return out + [f"\\fill ({l[0][0]:.3f},{l[0][1]:.3f}) circle ({l[3] / scale:.3f}pt);" for l in sc.labels if l[1] == "@@DOT@@"]
st.place_labels = _place

# ------------------------------------------------ chủ đề in (R5)
PRINT_MAP = [
 ("orange!90!yellow", "black"), ("red!75!black", "black"), ("red!70", "black"), ("blue!70!black", "black"),
 ("blue!30!cyan!35", "gray!14"), ("blue!25!cyan!35", "gray!14"), ("blue!12!cyan!18", "gray!6"),
 ("cyan!65!blue!55", "gray!30"), ("cyan!22", "gray!8"), ("cyan!60!blue!55", "gray!24"), ("blue!55!cyan!65", "gray!34"),
 ("green!35!black!45", "gray!42"), ("green!50!lime!45", "gray!12"), ("green!60!black!35", "gray!26"),
 ("cyan!45!blue!30", "black!45"), ("cyan!50!blue!50", "black!50"), ("cyan!18", "gray!12"),
 ("blue!55!cyan", "gray!65"), ("blue!60!cyan", "black!80"), ("yellow!85!orange", "gray!45"),
 ("orange!75", "gray!50"), ("brown!35!orange!80", "gray!50"), ("red!60!orange!70", "gray!60"),
 ("cyan!40", "white"), ("cyan!35", "white"),
]
def to_print(s):
    for a, b in PRINT_MAP: s = s.replace(a, b)
    return s.replace(",PD", ",dash pattern=on 4pt off 2.5pt")
def to_color(s): return s.replace(",PD", "")

# ------------------------------------------------ dựng 1 hình, tự sửa R9
def build(name, spec, out, theme):
    sp = copy.deepcopy(spec); ref, base, vref, vbase, last_icon = {}, {}, {}, {}, None
    for pi, pn in enumerate(sp.get("panels") or [sp]):
        for ii, it in enumerate(pn["items"]):
            (k, v), = it.items()
            if k == "icon":
                v["_key"] = (pi, ii); ref[(pi, ii)] = v; base[(pi, ii)] = v.get("size_px", v.get("size", 1.0)); last_icon = v["at"]
            elif k == "varrow":
                v["_key"] = (pi, ii); vref[(pi, ii)] = v
                tail = last_icon if v["a"] == "icon" else v["a"]
                vbase[(pi, ii)] = (list(map(float, tail)), list(map(float, v["b"])), list(map(float, v["label_at"])) if v.get("label_at") else None)
    for _ in range(6):
        CHECKS[:] = [c for c in CHECKS if c[0] != name]; R9.update(fail=set(), rows=[]); CUR["fig"] = name
        st.render(name, sp, out)
        ch = False
        for key in R9["fail"]:
            v = ref[key]; f = "size_px" if "size_px" in v else "size"; cur = v.get(f, 1.0)
            new = max(cur * TH["shrink"], base[key] * TH["min_scale"])
            if new < cur - 1e-9: v[f] = new; ch = True
        if not R9["fail"] or not ch: break
    # R9b: thu nhỏ vật chưa đủ -> kéo dài vectơ (giữ gốc + hướng, nhãn dời theo đầu mũi), tối đa ext_max
    bad = lambda: {r[4] for r in R9["rows"] if not r[3] and r[4] is not None}
    mode = sp.get("vec_len")
    if bad() and mode == "free":
        f, ext, blocked = 1.0, {}, set()
        while bad() and f < 1 + TH["ext_max"] - 1e-9:
            f = round(f + TH["ext_step"], 4)
            ks = set(bad()) - blocked
            for k in list(ks):                 # đầu mũi chạm điểm đầu/cuối vectơ khác mà không khai group -> có thể là quan hệ (tổng, nối đuôi): không kéo
                b0 = vbase[k][1]
                near = [j for j, (a1, b1, _) in vbase.items() if j != k and min(math.dist(b0, a1), math.dist(b0, b1)) < 3]
                if near and not vref[k].get("group"): ks.discard(k); blocked.add(k)
            if not ks: break
            ks |= {k for k, v in vref.items() if v.get("group") and v.get("group") in {vref[j].get("group") for j in ks}}   # nhóm: kéo cùng tỉ lệ
            for k in ks:
                a0, b0, l0 = vbase[k]; v = vref[k]; ext[k] = f
                v["b"] = [a0[i] + (b0[i] - a0[i]) * f for i in range(len(b0))]
                if l0: v["label_at"] = [l0[i] + v["b"][i] - b0[i] for i in range(len(l0))]
            CHECKS[:] = [c for c in CHECKS if c[0] != name]; R9.update(fail=set(), rows=[]); CUR["fig"] = name
            st.render(name, sp, out)
        for k in blocked:
            CHECKS.append((name, f"R9b vectơ {vref[k].get('label') or k}: đầu mũi chạm vectơ khác, không kéo (khai group nếu cần kéo cả nhóm)", "QA"))
        for k, e in ext.items():
            CHECKS.append((name, f"R9b vectơ {vref[k].get('label') or k}: kéo dài {e - 1:.0%} (gốc, hướng giữ nguyên)", "OK"))
    elif bad() and mode is None:
        CHECKS.append((name, "R9b: chưa khai vec_len (free = độ dài vectơ chỉ minh họa, cho kéo ≤ 8%; data = độ dài là số liệu)", "QA"))
    for key, v in ref.items():
        s = v.get("size_px", v.get("size", 1.0)) / base[key]
        if s < 0.999: CHECKS.append((name, f"R9 {v['name']}: thu nhỏ còn {s:.0%}", "OK"))
    for n, o, tip, ok, _k in R9["rows"]:
        if not ok: CHECKS.append((name, f"R9 vectơ {n}: ngoài vật {o:.0%}, đầu mũi cách vật {tip:.1f}mm", "QA"))
    fp = os.path.join(out, name + ".tex"); s = open(fp, encoding="utf-8").read()
    open(fp, "w", encoding="utf-8").write(to_print(s) if theme == "print" else to_color(s))

if __name__ == "__main__":
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    specs = yaml.safe_load(open(args[0], encoding="utf-8")); target = args[1]
    apply = "--apply" in sys.argv; out = os.path.join(target, "fig") if apply else target; os.makedirs(out, exist_ok=True)
    only = args[2].split(",") if len(args) > 2 else None
    theme = "print" if "--in-xam" in sys.argv else "color"     # [03b] mặc định giữ màu
    ANH["mau"] = theme == "color"
    if "--anh" in sys.argv:
        import numpy as np
        from PIL import Image
        ia = sys.argv.index("--anh"); ap = sys.argv[ia + 1]; args = [a for a in args if a != ap]
        im = Image.open(ap).convert("RGBA"); w = Image.new("RGBA", im.size, "white"); w.alpha_composite(im); ANH["a"] = np.array(w.convert("RGB"))
    done = []
    for name, spec in specs.items():
        if only and name not in only: continue
        build(name, spec, out, theme); done.append(name)
    if apply: print("apply: thay", st.apply_pkg(target, done), "hình vào main.tex")
    qa = [c for c in CHECKS if c[2] == "QA"]
    for fig, msg, s in CHECKS: print(f"  {fig:7s} {s:3s} {msg}")
    print(f"scene_icons [{theme}]: {len(done)} hình, {len(qa)} QA")
    sys.exit(1 if qa else 0)
