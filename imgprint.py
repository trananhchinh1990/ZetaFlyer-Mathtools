#!/usr/bin/env python3
"""imgprint.py — cải thiện & đơn giản hóa ảnh minh họa cho in ấn (MathDB).

Cách dùng (chạy từ thư mục tools, KHÔNG chạy bên trong gói):
    python imgprint.py <goi>                  # xử lý + báo cáo, chưa sửa main.tex
    python imgprint.py <goi> --cfg imgprint.yaml
    python imgprint.py <goi> --apply          # thay ảnh OK (và ảnh có trong accept:) vào main.tex
    python imgprint.py <goi> --sheet all      # trang so sánh cho mọi ảnh (mặc định: chỉ ảnh bị cờ)

<goi> là thư mục có main.tex. Ảnh gốc media/fig/*.png giữ nguyên; kết quả ghi vào fig/.
Báo cáo + trang so sánh ghi vào --out (mặc định ./imgprint_out), không ghi vào gói.

Phân loại tự động (ở mức ~96 dpi) -> chế độ:
    geo     hình học nét, < 200 dpi -> vector : nét đen, nền trắng, SVG -> PDF
    geo     hình học nét, >= 200 dpi-> ink    : giữ nguyên dáng nét/chữ, màu -> đen
    diagram sơ đồ có clipart    -> flat    : làm phẳng mảng xám nhạt + viền đậm (PNG xám)
    (bị cờ thì tự lùi: vector -> flat -> gray; ink -> gray; flat -> gray; vẫn cờ -> giữ ảnh gốc)
    photo   ảnh chụp bối cảnh   -> edges   : nền chỉ còn đường viền xám nhạt + lớp toán đậm
                                   (fade   : nền xám làm nhạt, giữ chi tiết)
    mau     [23a] GIỮ MÀU (mặc định figflow loại 10 / 11 fallback): bản màu ở đúng 300 dpi theo cỡ in (ảnh chụp JPEG q85,
            minh họa PNG <=128 màu) + bản in xám <F>_xam.<ext>; mathdb.sty `\\mdbinxam` dùng bản xám khi biên dịch
Ảnh chụp/clipart có hệ trục, điểm, kích thước: ưu tiên vẽ lại bằng scene_icons.py/scene_tikz.py (QUY_TAC_VE_HINH.md mục 3),
cfg ghi 'mode: keep' cho các ảnh đó. Lớp toán của ảnh chụp (khi vẫn dùng imgprint): tự động nếu nét toán có màu nổi trên ảnh xám; nếu không, cần spec
'overlay' trong cfg (tọa độ pixel ảnh gốc) -> fig/<X>.tex vẽ trục/điểm/nhãn bằng TikZ.

Tự kiểm: mọi thành phần nét đậm của ảnh gốc (chữ, nhãn, mũi tên vectơ, điểm) phải còn
trong bản xử lý; thiếu -> FLAG, không tự thay.
Phụ thuộc: opencv-python (khuyên dùng opencv-contrib-python-headless<5 để có FSRCNN),
numpy, pyyaml; vtracer + cairosvg cho chế độ vector (thiếu thì xuất PNG 600 dpi).
"""
import argparse, os, re, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
S = 4  # hệ số phóng to làm việc

# ---------------------------------------------------------------- tiện ích
def load(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None: raise IOError(path)
    if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    if im.dtype != np.uint8: im = (im / 257).astype(np.uint8)
    if im.shape[2] == 4:
        a = im[..., 3:4] / 255.0
        im = (im[..., :3] * a + 255 * (1 - a)).astype(np.uint8)
    return im

_SR = None
def bo_dai_den(img):
    """[30a] dải đen đặc sát mép ảnh, tách khỏi hình bằng khe trắng (lỗi chụp màn hình, L12_C5_1_1 FIG014) -> tô trắng. Ảnh chụp tối tới mép không có khe trắng nên không bị đụng."""
    im = img.copy(); bo = 0
    for k in range(4):                                             # xoay để mọi mép đều thành mép phải
        r = np.rot90(im, k); g = r.min(2) if r.ndim == 3 else r; W = g.shape[1]
        den = (g < 60).mean(0) > 0.95; trang = (g > 235).mean(0) > 0.95
        j = W - 1
        while j > W * 0.7 and trang[j]: j -= 1                    # lề trắng ngoài cùng
        e = j
        while j > W * 0.7 and not trang[j]: j -= 1
        if e > j and e - j <= max(3, 0.05 * W) and den[j + 1:e + 1].mean() > 0.6 and trang[max(0, j - 2):j + 1].all(): r[:, j + 1:] = 255; bo += 1
    return im, bo


def upscale(img):
    """FSRCNN x4 nếu có (OpenCV 4.x contrib), không thì Lanczos."""
    global _SR
    if _SR is None:
        _SR = False
        mp = os.path.join(HERE, "models", "FSRCNN_x4.pb")
        try:
            m = cv2.dnn_superres.DnnSuperResImpl_create(); m.readModel(mp); m.setModel("fsrcnn", 4); _SR = m
        except Exception:
            pass
    if _SR: return _SR.upsample(img)
    return cv2.resize(img, None, fx=S, fy=S, interpolation=cv2.INTER_LANCZOS4)

def ink_map(img):
    """Độ 'mực' 0..255: tối hoặc bão hòa màu đều là nét."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    sat = hsv[..., 1].astype(np.float32) * (hsv[..., 2] / 255.0) * 1.3
    return np.clip(np.maximum(255 - g, sat), 0, 255).astype(np.uint8)

def lost_components(orig, out_gray, ref_th=80, min_area=8, cover=0.6):
    """Thành phần nét đậm của ảnh gốc bị mất trong bản xử lý.
    So ở độ phân giải x4 (để mũi tên vectơ nhỏ không bị gộp với chữ), dung sai 3 px."""
    up = cv2.resize(orig, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    ref = (ink_map(up) > ref_th).astype(np.uint8)
    h, w = ref.shape
    o = cv2.resize(out_gray, (w, h), interpolation=cv2.INTER_AREA)
    got = cv2.dilate((o < 200).astype(np.uint8), np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ref, 8)
    lost = []
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < min_area * S: continue
        if got[lab == i].mean() < cover:
            x, y, bw, bh = st[i, :4] // S
            lost.append((int(x), int(y), int(bw), int(bh)))
    return lost

# ---------------------------------------------------------------- phân loại
def classify(img, dpi):
    if dpi > 110:                                       # quy về ~96 dpi để độ dày nét so sánh được
        f = 96.0 / dpi; img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    white = float((g > 235).mean())
    nonwhite = (g <= 235).astype(np.uint8)
    thick = cv2.morphologyEx(nonwhite, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    fill = float(thick.sum()) / max(int(nonwhite.sum()), 1)
    if white < 0.35: kind = "photo"
    elif fill > 0.25: kind = "diagram"
    else: kind = "geo"
    return kind, dict(white=round(white, 2), fill=round(fill, 2))

# ---------------------------------------------------------------- chế độ
def mode_vector(img, base, cfg):
    up = upscale(img); ink = ink_map(up)
    ths = [cfg["th"]] if "th" in cfg else [75, 60]
    best = None
    for th in ths:                                  # ngưỡng 75 (bỏ lưới mờ); mất nét thì hạ
        bw = np.where(ink > th, 0, 255).astype(np.uint8)
        bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8))
        lost = lost_components(img, bw)
        best = (th, bw, lost)
        if not lost: break
    th, bw, lost = best
    try:
        import vtracer, cairosvg
        tmp = base + "_tmp.png"; svg = base + "_tmp.svg"; cv2.imwrite(tmp, bw)
        vtracer.convert_image_to_svg_py(tmp, svg, colormode="binary", mode="spline", filter_speckle=6,
                                        corner_threshold=60, length_threshold=4.0, splice_threshold=45,
                                        path_precision=3)
        cairosvg.svg2png(url=svg, write_to=tmp, output_width=bw.shape[1], background_color="white")
        rend = cv2.imread(tmp, 0)
        cairosvg.svg2pdf(url=svg, write_to=base + ".pdf")
        os.remove(tmp); os.remove(svg); out, ext = rend, ".pdf"
        lost = lost_components(img, rend)          # kiểm lại trên bản vector thật
    except ImportError:
        out, ext = bw, ".png"; cv2.imwrite(base + ".png", bw)
    return out, ext, lost, f"th={th}"

def mode_ink(img, base, cfg):
    """Hình học đã đủ độ phân giải: giữ nguyên dáng nét/chữ, chỉ đổi màu -> đen, nền trắng."""
    ink = ink_map(img).astype(np.float32)
    out = np.clip(255 - (ink - cfg.get("floor", 40)) * 1.5, 0, 255).astype(np.uint8)  # bỏ lưới/nhiễu rất mờ
    cv2.imwrite(base + ".png", out)
    return out, ".png", lost_components(img, out), ""

def mode_flat(img, base, cfg):
    up = upscale(img)
    sm = cv2.edgePreservingFilter(up, flags=1, sigma_s=60, sigma_r=0.4)
    g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
    edges = cv2.adaptiveThreshold(cv2.medianBlur(g, 5), 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                  cv2.THRESH_BINARY, 15, cfg.get("edge_c", 6))
    q = (np.digitize(g, [90, 170]) * 60 + 130).astype(np.uint8)   # 3 mức xám nhạt
    q[g > 235] = 255
    out = np.minimum(q, edges)
    cv2.imwrite(base + ".png", out)
    return out, ".png", lost_components(img, out), ""

def _co_in(up, wpx):
    """[23a] đưa ảnh về đúng độ phân giải in (300 dpi theo cỡ in): nhỏ hơn thì phóng, lớn hơn thì thu."""
    if wpx and up.shape[1] < 0.9 * wpx: up = upscale(up)
    if wpx and up.shape[1] > wpx:
        up = cv2.resize(up, (int(wpx), max(1, round(up.shape[0] * wpx / up.shape[1]))), interpolation=cv2.INTER_AREA)
    return up

def mode_mau(img, base, cfg):
    """[23a] GIỮ MÀU (người dùng chốt 2026-11-23, phương án A): kho lưu bản màu, bản in xám là tệp kèm <F>_xam.<ext>
    (mathdb.sty \\mdbinxam chọn khi biên dịch). Ảnh chụp -> JPEG q85; minh họa -> PNG bảng màu <=128 màu. Đúng 300 dpi theo cỡ in."""
    up = _co_in(img, cfg.get("_wpx"))
    hsv = cv2.cvtColor(up, cv2.COLOR_BGR2HSV)
    nen = (up.min(axis=2) > 238) & (hsv[..., 1] < 18)
    up = up.copy(); up[nen] = 255
    g = cv2.cvtColor(up, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(clipLimit=1.2, tileGridSize=(8, 8)).apply(g); g[g > 235] = 255
    for e in (".png", ".jpg", "_xam.png", "_xam.jpg"):
        if os.path.exists(base + e): os.remove(base + e)
    if cfg.get("_kind") == "photo":
        ext = ".jpg"
        cv2.imwrite(base + ext, up, [cv2.IMWRITE_JPEG_QUALITY, int(cfg.get("jpeg", 85))])
        if not cfg.get("_khong_xam"): cv2.imwrite(base + "_xam" + ext, g, [cv2.IMWRITE_JPEG_QUALITY, int(cfg.get("jpeg", 85))])
    else:
        ext = ".png"
        from PIL import Image
        Image.fromarray(cv2.cvtColor(up, cv2.COLOR_BGR2RGB)).quantize(colors=int(cfg.get("so_mau", 128)), dither=Image.Dither.NONE).save(base + ext, optimize=True)
        if not cfg.get("_khong_xam"): Image.fromarray(g).save(base + "_xam" + ext, optimize=True)
    return up, ext, lost_components(img, 255 - ink_map(up)), ("không tạo bản xám (đề nhắc màu)" if cfg.get("_khong_xam") else "")

def mode_gray(img, base, cfg):
    """An toàn: phóng to, xám, nền trắng tuyệt đối; không bỏ chi tiết."""
    g = cv2.cvtColor(upscale(img), cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(clipLimit=1.2, tileGridSize=(8, 8)).apply(g)
    g[g > 235] = 255
    cv2.imwrite(base + ".png", g)
    return g, ".png", lost_components(img, g), ""

def _edges_bg(up, line_gray):
    sm = cv2.bilateralFilter(cv2.bilateralFilter(up, 9, 60, 60), 9, 60, 60)
    e = cv2.Canny(cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY), 40, 110)
    e = cv2.dilate(e, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(e, 8)
    keep = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 120])
    out = np.full(e.shape, 255, np.uint8); out[keep] = line_gray
    return out

def _fade_bg(up, fade):
    g = cv2.cvtColor(up, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8)).apply(g)
    return (255 - (255 - g.astype(np.float32)) * fade).astype(np.uint8)

def _auto_overlay(up):
    """Nét toán màu nổi trên ảnh chụp gần như xám (vd. điểm O đỏ). Trả mặt nạ hoặc None."""
    hsv = cv2.cvtColor(cv2.GaussianBlur(up, (3, 3), 0), cv2.COLOR_BGR2HSV)
    if np.median(hsv[..., 1]) > 40: return None          # ảnh nền nhiều màu -> không tự tin
    m = ((hsv[..., 1] > 110) & (hsv[..., 2] > 70)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    return m if cv2.countNonZero(m) > 30 else None

def _axes_ends(ov):
    ox, oy = ov["O"]
    return {k: (ox if v[0] is None else v[0], oy if v[1] is None else v[1]) for k, v in ov.get("axes", {}).items()}

def _extra_lines(ov):
    """[25h] overlay.arrows / overlay.segs: [{a:[x,y], b:[x,y], dashed:bool}] hoặc [[x,y],[x,y]]; tọa độ pixel ảnh gốc."""
    out = []
    for kind in ("arrows", "segs"):
        for e in ov.get(kind, []) or []:
            if not isinstance(e, dict): e = {"a": e[0], "b": e[1]}
            out.append(dict(e, kind=kind))
    return out


def _overlay_mask(shape, ov):
    m = np.zeros(shape, np.uint8); ox, oy = ov["O"]; r = int(ov.get("erase_r", 9) * S)
    for x, y in _axes_ends(ov).values():
        cv2.line(m, (int(ox*S), int(oy*S)), (int(x*S), int(y*S)), 255, 22)
        cv2.circle(m, (int(x*S), int(y*S)), r, 255, -1)
    for v in list(ov.get("labels", {}).values()) + list(ov.get("points", {}).values()):
        cv2.circle(m, (int(v[0]*S), int(v[1]*S)), 34, 255, -1)
    for e in _extra_lines(ov):                          # [25h] mũi tên/đoạn thẳng riêng (ngoài trục từ O)
        a, b = e["a"], e["b"]
        cv2.line(m, (int(a[0]*S), int(a[1]*S)), (int(b[0]*S), int(b[1]*S)), 255, 22)
        cv2.circle(m, (int(b[0]*S), int(b[1]*S)), r, 255, -1)
    cv2.circle(m, (int(ox*S), int(oy*S)), 20, 255, -1)
    return m

def _overlay_tikz(name, ov, W, width_pt, bgrel):
    u = width_pt / W
    P = lambda x, y: f"({x*u:.2f}pt,{-y*u:.2f}pt)"
    ox, oy = ov["O"]
    L = [f"% {name} | imgprint: nền ảnh chụp đơn giản hóa + lớp toán TikZ; ảnh gốc: media/fig/{name}.png",
         "\\begin{tikzpicture}[font=\\small]",
         f"\\node[anchor=north west,inner sep=0] at (0,0) {{\\includegraphics[width={width_pt}pt]{{{bgrel}}}}};"]
    for x, y in _axes_ends(ov).values():
        L.append(f"\\draw[line width=0.9pt,-{{Stealth[length=5pt]}}] {P(ox,oy)} -- {P(x,y)};")
    for e in _extra_lines(ov):
        st = "-{Stealth[length=5pt]}" if e["kind"] == "arrows" else ""
        dash = ",dashed" if e.get("dashed") else ""
        opts = ",".join(x for x in ("line width=0.9pt", e.get("style", ""), dash.lstrip(","), st) if x)   # [25j] không còn dấu phẩy thừa
        L.append(f"\\draw[{opts}] {P(*e['a'])} -- {P(*e['b'])};")
    pts = dict(ov.get("points", {}))
    if ov.get("point_O", True): pts.setdefault("O", [ox, oy])
    for v in pts.values():
        L.append(f"\\fill {P(v[0],v[1])} circle (1.6pt);")
    for k, v in ov.get("labels", {}).items():
        t = v[2] if len(v) > 2 else k
        L.append(f"\\node[fill=white,fill opacity=0.75,text opacity=1,inner sep=0.8pt] at {P(v[0],v[1])} {{${t}$}};")
    L.append("\\end{tikzpicture}%")
    return "\n".join(L) + "\n"

def _overlay_preview(bg, ov):
    """Vẽ nhanh lớp toán lên nền (chỉ để xem trên trang so sánh, không cần LaTeX)."""
    pv = cv2.cvtColor(bg, cv2.COLOR_GRAY2BGR); ox, oy = ov["O"]
    for x, y in _axes_ends(ov).values():
        cv2.arrowedLine(pv, (int(ox*S), int(oy*S)), (int(x*S), int(y*S)), (0, 0, 0), 4, tipLength=0.04)
    for e in _extra_lines(ov):
        cv2.arrowedLine(pv, (int(e["a"][0]*S), int(e["a"][1]*S)), (int(e["b"][0]*S), int(e["b"][1]*S)), (0, 0, 0), 4,
                        tipLength=0.04 if e["kind"] == "arrows" else 0.0001)
    for k, v in ov.get("labels", {}).items():
        t = v[2] if len(v) > 2 else k
        cv2.putText(pv, t, (int(v[0]*S) - 12, int(v[1]*S) + 12), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 0), 3)
    cv2.circle(pv, (int(ox*S), int(oy*S)), 7, (0, 0, 0), -1)
    return cv2.cvtColor(pv, cv2.COLOR_BGR2GRAY)

def mode_photo(img, base, cfg, name, width_pt, bg_kind):
    up = upscale(img); ov = cfg.get("overlay")
    if ov:                                              # lớp toán từ spec -> TikZ
        m = _overlay_mask(up.shape[:2], ov)
        clean = cv2.inpaint(up, m, 9, cv2.INPAINT_TELEA)
        bg = _edges_bg(clean, cfg.get("line_gray", 150)) if bg_kind == "edges" else _fade_bg(clean, cfg.get("fade", 0.4))
        if bg_kind == "edges":                          # xóa sạch vệt viền của nét cũ
            bg[cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0] = 255
        cv2.imwrite(base + "_bg.png", bg)
        open(base + ".tex", "w", encoding="utf-8").write(
            _overlay_tikz(name, ov, img.shape[1], width_pt, f"fig/{name}_bg.png"))
        return _overlay_preview(bg, ov), ".tex", [], "overlay=spec"
    m = _auto_overlay(up)                               # tự động theo màu
    bg = _edges_bg(up, cfg.get("line_gray", 150)) if bg_kind == "edges" else _fade_bg(up, cfg.get("fade", 0.4))
    if m is None:
        cv2.imwrite(base + ".png", bg)
        return bg, ".png", [None], "can spec overlay (net toan khong tach duoc theo mau)"
    bg[cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0] = 0
    cv2.imwrite(base + ".png", bg)
    return bg, ".png", [], "overlay=auto"

# ---------------------------------------------------------------- gói
INC = re.compile(r"\\includegraphics\[width=([\d.]+)pt([^\]]*)\]\{media/fig/(FIG[\w]+)\.png\}")

def sheet(rows, path):
    tiles = []
    for name, orig, out, line in rows:
        h = 260
        a = cv2.resize(orig, (max(1, int(orig.shape[1]*h/orig.shape[0])), h), interpolation=cv2.INTER_CUBIC)
        b = cv2.cvtColor(out, cv2.COLOR_GRAY2BGR) if out.ndim == 2 else out
        b = cv2.resize(b, (max(1, int(b.shape[1]*h/b.shape[0])), h), interpolation=cv2.INTER_AREA)
        r = np.hstack([a, np.full((h, 8, 3), 190, np.uint8), b])
        bar = np.full((24, r.shape[1], 3), 235, np.uint8)
        cv2.putText(bar, line[:110], (4, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1)
        tiles.append(np.vstack([bar, r]))
    if not tiles: return False
    W = max(t.shape[1] for t in tiles)
    tiles = [np.hstack([t, np.full((t.shape[0], W - t.shape[1], 3), 190, np.uint8)]) for t in tiles]
    cv2.imwrite(path, np.vstack([np.vstack([t, np.full((8, W, 3), 190, np.uint8)]) for t in tiles]))
    return True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pkg"); ap.add_argument("--cfg"); ap.add_argument("--out", default="imgprint_out")
    ap.add_argument("--apply", action="store_true"); ap.add_argument("--accept-all", action="store_true")
    ap.add_argument("--sheet", choices=["flag", "all", "none"], default="flag"); ap.add_argument("--only")
    a = ap.parse_args()
    cfg = {}
    if a.cfg:
        import yaml; cfg = yaml.safe_load(open(a.cfg, encoding="utf-8")) or {}
    accept = set(cfg.get("accept", []) or [])
    tex_p = os.path.join(a.pkg, "main.tex"); tex = open(tex_p, encoding="utf-8").read()
    os.makedirs(os.path.join(a.pkg, "fig"), exist_ok=True); os.makedirs(a.out, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    results, rows, seen = {}, [], set()
    for m in INC.finditer(tex):
        width_pt, name = float(m.group(1)), m.group(3)
        if name in seen or (only and name not in only): continue
        seen.add(name)
        c = cfg.get(name, {}) or {}
        img = load(os.path.join(a.pkg, "media", "fig", name + ".png"))
        img, bo_ = bo_dai_den(img)
        if bo_: print(f"{name}: bo {bo_} dai den o mep anh")
        dpi = img.shape[1] / (width_pt / 72.27)
        kind, met = classify(img, dpi)
        kind = c.get("kind", kind)
        auto = {"geo": "vector" if dpi < 200 else "ink", "diagram": "flat", "photo": "edges"}[kind]
        mode = c.get("mode", auto)
        c = dict(c, _wpx=int(width_pt / 72.27 * 300), _kind=kind)   # [23a] mode_mau: cỡ in + loại ảnh
        base = os.path.join(a.pkg, "fig", name)
        if mode == "keep":
            line = f"{name} {kind} {dpi:.0f}dpi -> keep"; print(line); continue
        chain = {"vector": ["vector", "flat", "gray"], "ink": ["ink", "gray"], "flat": ["flat", "gray"]}.get(mode, [mode])
        if "mode" in c: chain = [mode]                  # cfg chỉ định -> không tự lùi
        for md in chain:
            for ext_old in (".pdf", ".png", ".jpg", "_xam.png", "_xam.jpg", ".tex", "_bg.png"):
                if os.path.exists(base + ext_old) and md != chain[0]: os.remove(base + ext_old)
            if md == "vector": out, ext, lost, note = mode_vector(img, base, c)
            elif md == "flat": out, ext, lost, note = mode_flat(img, base, c)
            elif md == "gray": out, ext, lost, note = mode_gray(img, base, c)
            elif md == "ink": out, ext, lost, note = mode_ink(img, base, c)
            elif md == "mau": out, ext, lost, note = mode_mau(img, base, c)
            else: out, ext, lost, note = mode_photo(img, base, c, name, width_pt, md)
            if not lost: break
            if md != chain[-1]: note = ""
        if md != mode: note = (f"(lui tu {mode}) " + note).strip()
        mode = md
        status = "FLAG" if lost else "OK"
        if lost and lost != [None]: note += f" mat {len(lost)} net"
        line = f"{name} {kind} {dpi:.0f}dpi -> {mode}{ext} {status} {note}".rstrip()
        print(line)
        results[name] = (ext, status)
        if a.sheet == "all" or (a.sheet == "flag" and status == "FLAG"):
            o2 = img.copy()
            for b in lost:
                if b: cv2.rectangle(o2, (b[0]-2, b[1]-2), (b[0]+b[2]+2, b[1]+b[3]+2), (0, 0, 255), 1)
            rows.append((name, o2, out, line))
    if sheet(rows, os.path.join(a.out, "imgprint_sheet.png")):
        print("sheet:", os.path.join(a.out, "imgprint_sheet.png"))
    if a.apply:
        def rep(m):
            name = m.group(3); r = results.get(name)
            if not r or not (r[1] == "OK" or name in accept or a.accept_all): return m.group(0)
            if r[0] == ".tex": return f"\\input{{fig/{name}}}"
            return f"\\includegraphics[width={m.group(1)}pt{m.group(2)}]{{fig/{name}{r[0]}}}"
        new = INC.sub(rep, tex)
        open(tex_p, "w", encoding="utf-8").write(new)
        for name in results:                            # gói tối giản: xóa kết quả không dùng
            if f"{{fig/{name}" not in new:
                for e in (".pdf", ".png", ".jpg", "_xam.png", "_xam.jpg", ".tex", "_bg.png"):
                    f = os.path.join(a.pkg, "fig", name + e)
                    if not os.path.exists(f): continue
                    if e == ".tex" and "imgprint" not in open(f, encoding="utf-8").read(300):
                        continue                        # .tex của geo_tikz: không đụng
                    os.remove(f)
        print("apply: main.tex cap nhat", sum(1 for n, r in results.items() if r[1] == "OK" or n in accept or a.accept_all), "anh")

if __name__ == "__main__":
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
