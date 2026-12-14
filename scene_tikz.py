#!/usr/bin/env python3
"""scene_tikz.py — vẽ lại hình minh họa bằng TikZ: BỐ CỤC THEO ẢNH GỐC, SỐ LIỆU THEO ĐỀ.

Nguyên tắc: giữ đúng các phần hình (panel), góc nhìn, hướng trục, vật thể và vị trí nhãn như
ảnh gốc; dữ kiện đề chỉ dùng để đặt điểm/kích thước cho chính xác.

Spec YAML, mỗi hình một khóa:
  FIG007:
    width_pt: 331                       # bề rộng in như ảnh gốc
    panels:                             # 1 hoặc nhiều phần hình, xếp ngang
      - proj: {x: [-0.6,-0.48], y: [1,0], z: [0,1]}   # hướng 2D của trục (bắt chước ảnh gốc)
        items: [...]
      - px: true                        # tọa độ = pixel ảnh gốc [x, y] (y hướng xuống)
        items: [...]
Đối tượng (item): axes, unitvec, point, seg, arrow, dim, angle, rightangle, rect, grid, oval,
  tower, plane, crane, car, lamp, armchair, sidetable, rug, court.
Nhãn điểm/trục tự đặt vào chỗ trống (pos: auto, mặc định); ghi pos cụ thể để ép.
In ra: <out>/<FIG>.tex + danh sách điểm có nhãn (đối chiếu với lời giải).
Dùng:  python3 scene_tikz.py scene.yaml OUT_DIR             (chỉ sinh .tex)
       python3 scene_tikz.py scene.yaml GOI --apply         (sinh GOI/fig/*.tex + thay \\includegraphics trong GOI/main.tex)
onepass.py tự chạy khi CFG có scene.yaml (bước 4d).
"""
import math, os, re, sys
import yaml

COMPASS = {"right": (1, 0, "west"), "above right": (1, 1, "south west"), "above": (0, 1, "south"),
           "above left": (-1, 1, "south east"), "left": (-1, 0, "east"), "below left": (-1, -1, "north east"),
           "below": (0, -1, "north"), "below right": (1, -1, "north west")}
ORDER = ["above right", "below right", "above left", "below left", "right", "left", "above", "below"]

def add(a, b): return [a[i] + b[i] for i in range(3)]
def mul(a, k): return [a[i] * k for i in range(3)]
def v3(v): return (list(v) + [0, 0, 0])[:3]

class Scene:
    def __init__(self):
        self.L = []; self.segs = []; self.labels = []; self.pts = []; self.pr = None; self.off = (0, 0)

    # ------------------------------------------------ chiếu + vẽ cơ bản
    def P(self, v):
        x, y, z = v3(v); pr = self.pr
        if pr == "px": return (x * self.k + self.off[0], -y * self.k + self.off[1])
        return (x*pr["x"][0] + y*pr["y"][0] + z*pr["z"][0] + self.off[0],
                x*pr["x"][1] + y*pr["y"][1] + z*pr["z"][1] + self.off[1])
    @staticmethod
    def c(p): return f"({p[0]:.3f},{p[1]:.3f})"
    def raw(self, s, pts2d=()):
        self.L.append(s)
        for a, b in zip(pts2d, pts2d[1:]): self.segs.append((a, b))
    def path(self, vs, st, cycle=False, fill=None):
        ps = [self.P(v) for v in vs]
        f = f",fill={fill}" if fill else ""
        self.raw(f"\\draw[{st}{f}] " + " -- ".join(self.c(p) for p in ps) + (" -- cycle" if cycle else "") + ";",
                 ps + ([ps[0]] if cycle else []))
    def label(self, at2d, text, pos="auto", size=""):
        self.labels.append((at2d, text, pos, size))

    # ------------------------------------------------ ký hiệu toán
    def axes(self, len, labels=True, origin=(0, 0, 0), style="thick"):
        o = v3(origin)
        for k, idx in (("x", 0), ("y", 1), ("z", 2)):
            if k not in len: continue
            e = [0, 0, 0]; e[idx] = len[k]; tip = add(o, e)
            self.path([o, tip], f"{style},-{{Stealth[length=2.6mm]}}")
            if labels:
                pos = labels.get(k, "auto") if isinstance(labels, dict) else "auto"
                self.label(self.P(tip), f"${k}$", pos)
    def arrow(self, a, b, label=None, pos="auto", style="thick"):
        self.path([a, b], f"{style},-{{Stealth[length=2.6mm]}}")
        if label: self.label(self.P(b), f"${label}$", pos)
    def unitvec(self, names=("i", "j", "k"), origin=(0, 0, 0), len=1.0, pos=None, style="very thick"):
        pos = pos or {}
        for name, idx in zip(names, range(3)):
            e = [0, 0, 0]; e[idx] = len
            self.path([origin, add(v3(origin), e)], f"{style},-{{Stealth[length=2.2mm]}}")
            self.label(self.P(add(v3(origin), mul(e, .55))), f"$\\vec{{{name}}}$", pos.get(name, "auto"))
    def point(self, at, label=None, pos="auto", dot=True, size=1.4):
        p = self.P(at)
        if dot: self.raw(f"\\fill {self.c(p)} circle ({size}pt);")
        if label:
            self.label(p, f"${label}$", pos)
            if self.pr != "px": self.pts.append((label, v3(at)))
    def seg(self, a, b, style="thick"): self.path([a, b], style)
    def dim(self, frm, to, text, side="auto", style="<->"):
        self.path([frm, to], f"thin,{style},>={{Stealth[length=1.8mm]}}")
        m = [(v3(frm)[i] + v3(to)[i]) / 2 for i in range(3)]
        self.label(self.P(m), text, side, "\\footnotesize")
    def angle(self, at, a, b, text, r=0.9):
        po, pa, pb = self.P(at), self.P(a), self.P(b)
        t1 = math.degrees(math.atan2(pa[1]-po[1], pa[0]-po[0])); t2 = math.degrees(math.atan2(pb[1]-po[1], pb[0]-po[0]))
        if (t2 - t1) % 360 > 180: t1, t2 = t2, t1
        if t2 < t1: t2 += 360
        self.raw(f"\\draw[thin] {self.c(po)} ++({t1:.1f}:{r*0.5:.2f}) arc ({t1:.1f}:{t2:.1f}:{r*0.5:.2f});")
        tm = math.radians((t1 + t2) / 2)
        self.raw(f"\\node[font=\\footnotesize] at ({po[0]+math.cos(tm)*r*0.95:.3f},{po[1]+math.sin(tm)*r*0.95:.3f}) {{{text}}};")
    def rightangle(self, at, a, b, s=0.25):
        at, a, b = v3(at), v3(a), v3(b)
        u = [a[i]-at[i] for i in range(3)]; v = [b[i]-at[i] for i in range(3)]
        nu = math.sqrt(sum(t*t for t in u)) or 1; nv = math.sqrt(sum(t*t for t in v)) or 1
        p1 = add(at, mul(u, s/nu)); p3 = add(at, mul(v, s/nv)); self.path([p1, add(p1, mul(v, s/nv)), p3], "thin")

    # ------------------------------------------------ hình học phụ trợ
    def rect(self, o, u, v, style="thick", inner=None, panes=None, fill=None):
        o, u, v = v3(o), v3(u), v3(v)
        self.path([o, add(o, u), add(add(o, u), v), add(o, v)], style, cycle=True, fill=fill)
        if inner:
            d = inner; o2 = add(add(o, mul(u, d)), mul(v, d)); u2, w2 = mul(u, 1-2*d), mul(v, 1-2*d)
            self.path([o2, add(o2, u2), add(add(o2, u2), w2), add(o2, w2)], "thin", cycle=True)
        if panes:
            for k in range(1, panes[0]): self.path([add(o, mul(u, k/panes[0])), add(add(o, mul(u, k/panes[0])), v)], "thin")
            for k in range(1, panes[1]): self.path([add(o, mul(v, k/panes[1])), add(add(o, mul(v, k/panes[1])), u)], "thin")
    def quad(self, pts, style="thick", fill=None): self.path(pts, style, cycle=True, fill=fill)
    def polyline(self, pts, style="thin"): self.path(pts, style)
    def grid(self, o, u, v, n=(6, 6), style="very thin,gray!45"):
        o, u, v = v3(o), v3(u), v3(v)
        for k in range(n[0] + 1): self.path([add(o, mul(u, k/n[0])), add(add(o, mul(u, k/n[0])), v)], style)
        for k in range(n[1] + 1): self.path([add(o, mul(v, k/n[1])), add(add(o, mul(v, k/n[1])), u)], style)
    def oval(self, at, rx, ry, style="thin,gray"):
        p = self.P(at); k = self.k if self.pr == "px" else 1
        self.raw(f"\\draw[{style}] {self.c(p)} ellipse ({rx*k:.3f} and {ry*k:.3f});")

    # ------------------------------------------------ hình biểu tượng (2D, neo tại điểm chiếu)
    def _scope(self, at, size, body, rot=0):
        x, y = self.P(at)
        self.raw(f"\\begin{{scope}}[shift={{({x:.3f},{y:.3f})}},scale={size:.3f},rotate={rot}]{body}\\end{{scope}}")
        self.segs.append(((x - size*0.5, y), (x + size*0.5, y + size)))  # vùng chiếm chỗ (cho đặt nhãn)
    def tower(self, at, h, w=0.5, cab=0.75):
        x, y = self.P(at); t = y + h
        self.raw(f"\\draw[thick,fill=white] ({x-w/2:.3f},{y:.3f}) -- ({x-w/2:.3f},{t-cab:.3f}) -- ({x+w/2:.3f},{t-cab:.3f}) -- ({x+w/2:.3f},{y:.3f});"
                 f"\\draw[thick,fill=white] ({x-w*1.1:.3f},{t-cab:.3f}) -- ({x-w*1.5:.3f},{t-cab*0.35:.3f}) -- ({x+w*1.5:.3f},{t-cab*0.35:.3f}) -- ({x+w*1.1:.3f},{t-cab:.3f}) -- cycle;"
                 f"\\draw[thick,fill=gray!25] ({x-w*1.5:.3f},{t-cab*0.35:.3f}) rectangle ({x+w*1.5:.3f},{t-cab*0.15:.3f});"
                 f"\\draw[thick] ({x-w*1.2:.3f},{t-cab*0.15:.3f}) rectangle ({x+w*1.2:.3f},{t:.3f}); \\draw[thin] ({x:.3f},{t:.3f}) -- ({x:.3f},{t+0.3:.3f});",
                 [(x - w/2, y), (x - w/2, t), (x + w/2, t), (x + w/2, y)])
    def plane(self, at, size=0.9, heading=0):
        self._scope(at, size, "\\fill (-0.5,-0.04) -- (0.42,-0.04) to[out=0,in=0] (0.42,0.04) -- (-0.5,0.04) -- cycle;"
                    "\\fill (0.05,0) -- (-0.15,0.42) -- (-0.05,0.42) -- (0.2,0) -- (-0.05,-0.42) -- (-0.15,-0.42) -- cycle;"
                    "\\fill (-0.42,0) -- (-0.55,0.17) -- (-0.48,0.17) -- (-0.36,0) -- (-0.48,-0.17) -- (-0.55,-0.17) -- cycle;", heading)
    def crane(self, at, h, jib=1.6, w=0.22):
        x, y = self.P(at); n = max(2, int(h / 0.3))
        zz = " -- ".join(f"({x+(w/2 if k%2 else -w/2):.3f},{y+k*h/n:.3f})" for k in range(n+1)); jy = y + h
        m = max(2, int(jib / 0.2)); jj = " -- ".join(f"({x+w/2-k*(jib+w/2)/m:.3f},{jy-(0.18 if k%2 else 0):.3f})" for k in range(m+1))
        self.raw(f"\\draw[thick] ({x-w/2:.3f},{y:.3f}) -- ({x-w/2:.3f},{jy:.3f}) ({x+w/2:.3f},{y:.3f}) -- ({x+w/2:.3f},{jy:.3f});\\draw[thin] {zz};"
                 f"\\draw[thick] ({x-jib:.3f},{jy:.3f}) -- ({x+w/2:.3f},{jy:.3f}) ({x-jib:.3f},{jy-0.18:.3f}) -- ({x+w/2:.3f},{jy-0.18:.3f});\\draw[thin] {jj};",
                 [(x - w/2, y), (x - w/2, jy), (x - jib, jy)])
    def car(self, at, size=0.8):
        self._scope(at, size, "\\draw[thick,fill=white] (-0.1,0.12) -- (0.75,0.12) -- (0.75,0.42) -- (0.45,0.42) -- (0.38,0.62) -- (0.1,0.62) -- (0.05,0.42) -- (-0.1,0.42) -- cycle;"
                    "\\draw[thick,fill=white] (0.08,0.12) circle (0.14) (0.6,0.12) circle (0.14);")
    def lamp(self, at, ceiling):
        self.path([[v3(at)[0], v3(at)[1], ceiling], at], "thin"); x, y = self.P(at)
        self.raw(f"\\draw[thick,fill=white] ({x:.3f},{y-0.12:.3f}) circle (0.12); \\fill ({x-0.06:.3f},{y:.3f}) rectangle ({x+0.06:.3f},{y+0.08:.3f});")
    def armchair(self, at, size=1.0):
        """Ghế bành có tai, nhìn chéo; neo = giữa chân ghế trên sàn."""
        self._scope(at, size,
            "\\draw[thick,fill=white,rounded corners=1.5pt] (-0.42,0.42) -- (-0.44,1.25) to[out=80,in=180] (-0.3,1.38) -- (0.3,1.38) to[out=0,in=100] (0.44,1.25) -- (0.42,0.42) -- cycle;"
            "\\draw[thick,fill=white,rounded corners=2pt] (-0.62,0.25) -- (-0.62,0.82) to[out=90,in=180] (-0.48,0.95) -- (-0.36,0.9) -- (-0.36,0.25) -- cycle;"
            "\\draw[thick,fill=white,rounded corners=2pt] (0.62,0.25) -- (0.62,0.82) to[out=90,in=0] (0.48,0.95) -- (0.36,0.9) -- (0.36,0.25) -- cycle;"
            "\\draw[thick,fill=white,rounded corners=2pt] (-0.38,0.3) rectangle (0.38,0.55);"
            "\\draw[thin] (-0.25,0.85) -- (0.25,0.85) (-0.18,1.1) -- (0.18,1.1);"
            "\\draw[thick] (-0.5,0.25) -- (-0.54,0) (0.5,0.25) -- (0.54,0) (-0.2,0.25) -- (-0.22,0.06) (0.2,0.25) -- (0.22,0.06);")
    def sidetable(self, at, size=1.0):
        self._scope(at, size,
            "\\draw[thick,fill=white] (0,0.62) ellipse (0.3 and 0.07);"
            "\\draw[thick] (-0.24,0.58) -- (-0.3,0) (0.24,0.58) -- (0.3,0) (0,0.55) -- (0,0.02);"
            "\\draw[thick,fill=white] (-0.08,0.65) rectangle (0.06,0.82); \\draw[thin] (-0.01,0.82) -- (-0.12,0.98) (-0.01,0.82) -- (0.04,1.0) (-0.01,0.82) -- (0.12,0.95);")
    def rug(self, o, u, v, fringe=8):
        o, u, v = v3(o), v3(u), v3(v); self.rect(o, u, v, style="thin")
        self.rect(add(add(o, mul(u, .06)), mul(v, .08)), mul(u, .88), mul(v, .84), style="very thin")
        for side in (o, add(o, v)):
            for k in range(fringe + 1):
                p = add(side, mul(u, k/fringe)); self.path([p, add(p, mul(v, -0.06 if side is o else 0.06))], "very thin")
    def court(self, L=13.4, W=6.1, net_h=1.55, origin=(0, 0, 0), poles=True):
        o = v3(origin); X = lambda a: [o[0]+a[0], o[1]+a[1], o[2]+(a[2] if len(a) > 2 else 0)]
        self.path([X([0, 0]), X([W, 0]), X([W, L]), X([0, L])], "thick", cycle=True)
        for xs in (0.46, W-0.46): self.path([X([xs, 0]), X([xs, L])], "thin")
        h = L/2
        for ys in (h-1.98, h+1.98, 0.76, L-0.76): self.path([X([0, ys]), X([W, ys])], "thin")
        self.path([X([W/2, 0]), X([W/2, h-1.98])], "thin"); self.path([X([W/2, h+1.98]), X([W/2, L])], "thin")
        if poles:
            a, b, at, bt = X([0, h, 0]), X([W, h, 0]), X([0, h, net_h]), X([W, h, net_h])
            self.path([a, b, bt, at], "thin,gray", cycle=True, fill="gray!8")
            for k in range(1, 8): self.path([X([W*k/8, h, 0]), X([W*k/8, h, net_h])], "very thin,gray!60")
            self.path([a, at], "very thick"); self.path([b, bt], "very thick"); self.path([at, bt], "thick")

    # ------------------------------------------------ dựng
    def run_items(self, items):
        for it in items:
            (k, v), = it.items(); v = dict(v or {})
            if "from" in v: v["frm"] = v.pop("from")
            getattr(self, k)(**v)

def _hits(box, segs, n=12):
    x0, y0, x1, y1 = box; h = 0
    for (a, b) in segs:
        for t in range(n + 1):
            x = a[0] + (b[0]-a[0]) * t/n; y = a[1] + (b[1]-a[1]) * t/n
            if x0 < x < x1 and y0 < y < y1: h += 1
    return h

def place_labels(sc, scale, placed_boxes):
    out = []
    for (p, text, pos, size) in sc.labels:
        plain = re.sub(r"\\[a-z]+|[{}$^]", "", text)
        w = (len(plain) * (4.2 if size else 5.0) + 3) / 28.4527 / scale
        h = (8 if size else 9.5) / 28.4527 / scale; g = 2.2 / 28.4527 / scale
        cands = [pos] if pos != "auto" else ORDER
        best = None
        for i, c in enumerate(cands):
            dx, dy, anchor = COMPASS[c]
            cx = p[0] + dx*g + (0 if dx > 0 else -w if dx < 0 else -w/2)
            cy = p[1] + dy*g + (0 if dy > 0 else -h if dy < 0 else -h/2)
            box = (cx, cy, cx + w, cy + h)
            cost = _hits(box, sc.segs) * 10 + sum(1 for b in placed_boxes if not (box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3])) * 25 + i * 0.1
            if best is None or cost < best[0]: best = (cost, c, anchor, box)
        _, c, anchor, box = best; placed_boxes.append(box)
        font = f",font={size}" if size else ""
        out.append(f"\\node[anchor={anchor},inner sep={2.2 if True else 0}pt,fill=white,fill opacity=0.85,text opacity=1{font}] at ({p[0]:.3f},{p[1]:.3f}) {{{text}}};")
    return out

def render(name, spec, outdir):
    sc = Scene(); panels = spec.get("panels") or [spec]; x_cursor = 0.0; gap = spec.get("gap", 0.8)
    for pn in panels:
        sc.pr = "px" if pn.get("px") else pn["proj"]; sc.k = pn.get("k", 0.03); sc.off = (0, 0)
        mark = len(sc.L); seg_mark = len(sc.segs); lab_mark = len(sc.labels)
        sc.run_items(pn["items"])
        xs = [a[0] for s in sc.segs[seg_mark:] for a in s] or [0]
        dx = x_cursor - min(xs)
        # dịch panel sang phải bằng scope shift (tọa độ chữ giữ nguyên)
        sc.L.insert(mark, f"\\begin{{scope}}[shift={{({dx:.3f},0)}}]"); sc.L.append("\\end{scope}")
        sc.segs[seg_mark:] = [((a[0]+dx, a[1]), (b[0]+dx, b[1])) for a, b in sc.segs[seg_mark:]]
        sc.labels[lab_mark:] = [((p[0]+dx, p[1]), t, q, z) for p, t, q, z in sc.labels[lab_mark:]]
        x_cursor = max(a[0] for s in sc.segs for a in s) + gap
    allx = [a[0] for s in sc.segs for a in s]; wcm = max(allx) - min(allx)
    scale = spec["width_pt"] / 28.4527 / (wcm + 0.6)
    labs = place_labels(sc, scale, [])
    tikz = [f"% {name} | scene_tikz: bố cục theo ảnh gốc, số liệu theo đề; ảnh gốc: media/fig/{name}.png",
            f"\\begin{{tikzpicture}}[scale={scale:.3f},line cap=round,line join=round,font=\\small]"] + sc.L + labs + ["\\end{tikzpicture}%"]
    open(os.path.join(outdir, name + ".tex"), "w", encoding="utf-8").write("\n".join(tikz) + "\n")
    return sc.pts

PRE = "\\usepackage{tikz}\\usetikzlibrary{arrows.meta,calc}"

def apply_pkg(pkg, names):
    """Thay \\includegraphics{media/fig/FIG.png} bằng \\input{fig/FIG}; thêm TikZ vào preamble nếu thiếu."""
    mp = os.path.join(pkg, "main.tex"); t = open(mp, encoding="utf-8").read(); n = 0
    for name in names:
        t, k = re.subn(r"\\includegraphics\[[^\]]*\]\{media/fig/%s\.(?:png|jpe?g)\}" % name, lambda m: "\\input{fig/%s}" % name, t); n += k
    if "\\usepackage{tikz}" not in t and "{tikz}" not in t:
        t = t.replace("\\usepackage{graphicx}", "\\usepackage{graphicx}\n" + PRE, 1)
    elif "arrows.meta" not in t:
        t = t.replace("\\begin{document}", "\\usetikzlibrary{arrows.meta}\n\\begin{document}", 1)
    open(mp, "w", encoding="utf-8").write(t)
    return n

if __name__ == "__main__":
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    # python3 scene_tikz.py scene.yaml OUT_DIR [FIG1,FIG2]      -> chỉ sinh OUT_DIR/<FIG>.tex
    # python3 scene_tikz.py scene.yaml GOI --apply [FIG1,...]    -> sinh GOI/fig/<FIG>.tex và thay vào GOI/main.tex
    args = [x for x in sys.argv[1:] if not x.startswith("--")]; do_apply = "--apply" in sys.argv
    specs = yaml.safe_load(open(args[0], encoding="utf-8")); target = args[1]
    outdir = os.path.join(target, "fig") if do_apply else target; os.makedirs(outdir, exist_ok=True)
    only = args[2].split(",") if len(args) > 2 else None
    done = []
    for name, spec in specs.items():
        if only and name not in only: continue
        pts = render(name, spec, outdir); done.append(name)
        print(name, "diem:", "; ".join(f"{l}({';'.join(f'{t:g}' for t in a)})" for l, a in pts))
    if do_apply:
        print("apply: thay", apply_pkg(target, done), "hinh vao main.tex")
