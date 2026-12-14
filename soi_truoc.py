#!/usr/bin/env python3
"""soi_truoc.py [07q] — SOI ẢNH GỐC TRƯỚC KHI DỰNG (và đối chiếu SAU khi dựng), để không vẽ theo giả định.
Sinh ra từ các lỗi lặp: chân đường vuông góc vẽ trên cạnh đáy (gốc nằm dưới), nối nhầm đầu mút trong chùm nét (S–C thay A–C).

  python3 soi_truoc.py PKG FIG --cfg CFG --diem "S=153,93 A=166,155 ..." [--phong=6] [--o=48]      (ghi biên bản CFG/soi/FIG_truoc.txt — figflow g0 đòi)
      TRƯỚC: (1) máy tìm chỗ dễ sai trên gốc: đỉnh ≥ 3 nét gặp nhau (xương mực), + các điểm khai trong --diem;
             (2) cắt ô ±o px quanh mỗi chỗ, phóng ×phong (mặc định ×6: hai nét cách 3 px trên gốc -> 18 px), ghép lưới
                 16 ô / tấm -> QA/figflow/work/FIG/FIG_soi_truoc_N.png (mỗi tấm ≈ 1 ảnh xem, ~1.600 token);
             (3) có --diem: đo mực gốc dọc MỌI cặp điểm (cửa sổ 5×5 chặt) -> in danh sách nét CÓ trên gốc
                 (liền ≥ 0,90 / đứt 0,60–0,90) và cặp sát ngưỡng; với mỗi điểm: các nét quy tụ, xếp theo độ phủ.
                 Đây là DANH SÁCH NÉT để viết script, không suy từ đề.
  python3 soi_truoc.py PKG FIG --cfg CFG --tim       [11b] MÁY TÌM ĐIỂM -> CFG/soi/FIG_diem.yaml (P01…) + ảnh FIG_diem.png; model đổi tên/xóa/thêm,
      rồi chạy `soi_truoc.py PKG FIG --cfg CFG` (không --diem = đọc file đó).
  python3 soi_truoc.py PKG FIG --sau [--diem ...]
      SAU: cùng các ô, mỗi ô gốc | bản vẽ (fig/FIG.tex dựng lại) -> FIG_soi_sau_N.png. figflow (g0) tự chạy, đọc FIG_soi_sau.json (khớp nét từng ô)
           và CHẶN ô < 0,85 chưa có ghi chú trong figplan `soi_ghi_chu: {tên ô: "đã soi: …"}`.
Ngưỡng tối: --nguong=140 (ảnh chụp mờ, nét xám: tăng lên 170)."""
import math, os, pathlib, sys
import numpy as np, cv2
T = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(T))


def _ink(im):
    """mực gốc: tối trung tính hoặc màu đậm"""
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    S, V = hsv[..., 1] / 255, hsv[..., 2] / 255
    G = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return ((G < 150) & (S < 0.35)) | ((S >= 0.35) & (V < 0.6))


def _thin(im, w, thr=30):
    """nét mảnh = chỗ tối hơn nền cục bộ ≥ thr (black-hat) — nét màu sáng, nét trên miền tô"""
    G = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    k = int(max(9, 7 * w)) | 1
    return cv2.morphologyEx(G, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > thr


def muc(im): return _ink(im) | _thin(im, 1.5)


def render(GOI, F, wpt, W, Hh):
    """dựng fig/F.tex đúng khung ảnh gốc (W × Hh px) -> ảnh BGR"""
    import re, subprocess, tempfile
    t = (GOI / 'fig' / f'{F}.tex').read_text(encoding='utf-8')
    t = re.sub(r'(\\begin\{tikzpicture\}\[[^\]]*\])', lambda m: m.group(1) + '\\useasboundingbox (0,%d) rectangle (%d,0);' % (-Hh, W), t, count=1)
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / 'body.tex').write_text(t, encoding='utf-8')
        (d / 'e.tex').write_text('\\documentclass[border=0pt]{standalone}\n\\usepackage{%s}\n\\begin{document}\n\\input{body}\n\\end{document}\n' % (T / 'mathdb').as_posix(), encoding='utf-8')
        subprocess.run(['xelatex', '-interaction=nonstopmode', 'e.tex'], cwd=d, capture_output=True)
        subprocess.run(['pdftoppm', '-r', f'{2 * 72 / (wpt / W):.3f}', '-png', 'e.pdf', 'e'], cwd=d, check=True)
        n = cv2.imread(str(next(d.glob('e-*.png'))))
    return cv2.resize(n, (W, Hh), interpolation=cv2.INTER_AREA)


LOG = []
def P(x): print(x); LOG.append(x)


def _arg(k, d=None):
    for a in sys.argv:
        if a.startswith(f'--{k}='): return a.split('=', 1)[1]
    if f'--{k}' in sys.argv:
        i = sys.argv.index(f'--{k}')
        if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--'): return sys.argv[i + 1]
    return d


def diem_kho(im, toi_da=40):
    """đỉnh ≥ 3 nét gặp nhau trên xương mực gốc (bỏ cụm nhỏ = chữ); trả [(x, y, so_nhanh)]"""
    from skimage.morphology import skeletonize
    from scipy import ndimage
    ink = muc(im)
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
    keep = np.zeros_like(ink)
    for i in range(1, n):
        if max(st[i, 2], st[i, 3]) >= 30: keep |= lab == i                       # mảnh nhỏ (chữ, chấm) không tạo đỉnh giả
    sk = skeletonize(keep)
    nb = ndimage.convolve(sk.astype(np.uint8), np.ones((3, 3), np.uint8), mode='constant') - 1
    j = (sk & (nb >= 3)).astype(np.uint8)
    j = cv2.dilate(j, np.ones((9, 9), np.uint8))
    m, jl, js, jc = cv2.connectedComponentsWithStats(j, connectivity=8)
    dens = cv2.boxFilter(keep.astype(np.float32), -1, (31, 31))               # vùng vân/lưới dày: giao điểm giả, không soi
    out = []
    for i in range(1, m):
        x, y = jc[i]; r = 14
        if dens[int(y), int(x)] > 0.28: continue
        ring = [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
        v = [bool(keep[int(q[1]), int(q[0])]) if 0 <= int(q[1]) < keep.shape[0] and 0 <= int(q[0]) < keep.shape[1] else False for q in ring]
        nh = sum(1 for k in range(len(v)) if v[k] and not v[k - 1])            # số nhánh cắt vòng tròn bán kính 14 px
        if nh >= 3: out.append((float(x), float(y), nh))
    out.sort(key=lambda p: -p[2])
    return out[:toi_da]


def tim_diem(pkg, F, cfg):
    """[11b] MÁY TÌM ĐIỂM ỨNG VIÊN (model không đo bằng mắt): giao + đầu mút các đường thẳng dài (duong.py, cả nét đứt), đỉnh ≥ 3 nét của xương mực
    (bắt cả chỗ đường cong gặp nhau), tâm chấm (khung.py). Gộp điểm cách < 8 px, đặt tên P01… -> CFG/soi/F_diem.yaml (không ghi đè) + ảnh F_diem.png."""
    import yaml, duong, lop, khung
    png = pkg / 'media' / 'fig' / f'{F}.png'; im = cv2.imread(str(png)); Hh, W = im.shape[:2]; diag = math.hypot(W, Hh)
    lines, dinh = duong.do(lop.anh(png))
    dens = cv2.boxFilter(muc(im).astype(np.float32), -1, (31, 31))
    ok = [i for i, (p, q, *_) in enumerate(lines) if math.dist(p, q) >= max(40, 0.06 * diag) and dens[int((p[1] + q[1]) / 2), int((p[0] + q[0]) / 2)] <= 0.28]
    cand = [(x, y) for x, y, i, j in dinh if i in ok and j in ok]
    def _cach(p, a, b):
        a, b, p = np.array(a, float), np.array(b, float), np.array(p, float); t = max(0.0, min(1.0, float((p - a) @ (b - a)) / (float((b - a) @ (b - a)) or 1)))
        return float(np.linalg.norm(p - a - t * (b - a)))
    _huong = lambda i: math.degrees(math.atan2(lines[i][1][1] - lines[i][0][1], lines[i][1][0] - lines[i][0][0])) % 180
    for i in ok:                                                                 # đầu mút: chỉ giữ khi có đường KHÁC HƯỚNG (≥ 10°) chạm trong 8 px (bỏ mẩu gãy của cùng một nét; đường kia dài ≥ 20 px)
        for e in (lines[i][0], lines[i][1]):
            if any(j != i and min(abs(_huong(i) - _huong(j)), 180 - abs(_huong(i) - _huong(j))) >= 10 and _cach(e, lines[j][0], lines[j][1]) <= 10 for j in range(len(lines)) if math.dist(lines[j][0], lines[j][1]) >= 20): cand.append(tuple(map(float, e)))
    cand += [(x, y) for x, y, _ in diem_kho(im)]
    try: cand += [(c['x'], c['y']) for c in khung.tach(png, None, True).get('cham', []) if c.get('chac')]
    except Exception: pass
    cand = [(x, y) for x, y in cand if 2 <= x < W - 2 and 2 <= y < Hh - 2]
    nhom = []
    for x, y in cand:
        for g in nhom:
            if math.dist((x, y), (g[0] / g[2], g[1] / g[2])) < 8: g[0] += x; g[1] += y; g[2] += 1; break
        else: nhom.append([x, y, 1])
    pts = sorted(((g[0] / g[2], g[1] / g[2]) for g in nhom), key=lambda p: (round(p[1] / 25), p[0]))
    D = {f'P{k + 1:02d}': [round(x, 1), round(y, 1)] for k, (x, y) in enumerate(pts)}
    cs = pathlib.Path(cfg) / 'soi'; cs.mkdir(parents=True, exist_ok=True); fy = cs / f'{F}_diem.yaml'
    if fy.exists(): print(f'{fy} đã có — KHÔNG ghi đè (xóa file nếu muốn máy tìm lại)'); D = yaml.safe_load(fy.read_text(encoding='utf-8'))
    else:
        fy.write_text(f'# {F}: điểm máy tìm trên ảnh gốc (px). ĐỔI TÊN P.. thành tên điểm của hình (A, B, S, O…; điểm không có chữ: T1, H, Xh…), XÓA điểm nhiễu, THÊM điểm thiếu.\n'
                      + ''.join(f'{k}: [{v[0]}, {v[1]}]\n' for k, v in D.items()), encoding='utf-8')
    f = 2 if W <= 1000 else 1
    v = cv2.resize((im.astype(np.float32) * 0.55 + 115).clip(0, 255).astype(np.uint8), None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    for g in range(0, max(W, Hh), 50):                                          # lưới 50 px gốc (số mỗi 100) để đọc tọa độ điểm THIẾU
        cv2.line(v, (g * f, 0), (g * f, Hh * f), (235, 200, 160), 1); cv2.line(v, (0, g * f), (W * f, g * f), (235, 200, 160), 1)
        if g % 100 == 0: cv2.putText(v, str(g), (g * f + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (160, 90, 0), 1); cv2.putText(v, str(g), (2, g * f + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (160, 90, 0), 1)
    for k, (x, y) in D.items():
        c = (int(x * f), int(y * f)); cv2.circle(v, c, 5, (0, 0, 255), -1)
        cv2.putText(v, str(k), (c[0] + 6, c[1] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 4); cv2.putText(v, str(k), (c[0] + 6, c[1] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 0, 0), 1)
    wd = pkg / 'QA' / 'figflow' / 'work' / F; wd.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(wd / f'{F}_diem.png'), v)
    print(f'{F}: {len(D)} điểm -> {fy}; ảnh có tên điểm: {wd / (F + "_diem.png")}')
    return D


def phu(g, a, b, ng=140, t0=0.08, t1=0.92):
    a, b = np.array(a, float), np.array(b, float); h = []
    for t in np.linspace(t0, t1, 120):
        x, y = a + t * (b - a); w = g[max(0, int(y) - 2):int(y) + 3, max(0, int(x) - 2):int(x) + 3]
        if w.size: h.append(w.min() < ng)
    return sum(h) / max(1, len(h))


def o_anh(im, c, o, f, ten):
    H, W = im.shape[:2]; x, y = int(round(c[0])), int(round(c[1]))
    pad = cv2.copyMakeBorder(im, o, o, o, o, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    t = pad[y:y + 2 * o, x:x + 2 * o]
    t = cv2.resize(t, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)
    k = t.shape[0] // 2; cv2.drawMarker(t, (k, k), (0, 0, 255), cv2.MARKER_CROSS, 16, 1)
    cv2.putText(t, ten, (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 1)
    return t


def luoi(tiles, cot=4):
    if not tiles: return None
    h, w = tiles[0].shape[:2]; rows = []
    for i in range(0, len(tiles), cot):
        r = tiles[i:i + cot] + [np.full_like(tiles[0], 255)] * (cot - len(tiles[i:i + cot]))
        rows.append(np.hstack([np.pad(t, ((2, 2), (2, 2), (0, 0)), constant_values=120) for t in r]))
    return np.vstack(rows)


def main():
    pkg, F = pathlib.Path(sys.argv[1]), sys.argv[2]
    sau = '--sau' in sys.argv; f = float(_arg('phong', 6)); o = int(_arg('o', 48)); ng = float(_arg('nguong', 140))
    im = cv2.imread(str(pkg / 'media' / 'fig' / f'{F}.png')); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if '--tim' in sys.argv:
        if not _arg('cfg'): sys.exit('--tim cần --cfg CFG')
        tim_diem(pkg, F, _arg('cfg')); return
    D = {}
    if not _arg('diem') and not sau and _arg('cfg') and (pathlib.Path(_arg('cfg')) / 'soi' / f'{F}_diem.yaml').exists():   # [11b] mặc định đọc điểm từ CFG/soi/F_diem.yaml
        import yaml
        D = {str(k): (float(v[0]), float(v[1])) for k, v in yaml.safe_load((pathlib.Path(_arg('cfg')) / 'soi' / f'{F}_diem.yaml').read_text(encoding='utf-8')).items()}
    if _arg('diem'): D = {k: tuple(map(float, v.split(','))) for k, v in (t.split('=') for t in _arg('diem').split())}
    wd0 = pkg / 'QA' / 'figflow' / 'work' / F
    if sau and not D and (wd0 / f'{F}_mohinh.json').exists():                   # SAU: lấy các điểm có tên của mô hình 3D (chỗ dựng)
        import json
        D = {k: tuple(v['px']) for k, v in json.load(open(wd0 / f'{F}_mohinh.json', encoding='utf-8'))['diem'].items()}
        import re as _re
        _t = (pkg / 'fig' / f'{F}.tex').read_text(encoding='utf-8') if (pkg / 'fig' / f'{F}.tex').exists() else ''
        _t = '\n'.join(l for l in _t.splitlines() if 'black!25' not in l)          # [12i] điểm chỉ có nét LƯỚI nền đi qua: không soi ô (lưới kiểm ở cautruc)
        _xy = [(float(x), -float(y)) for x, y in _re.findall(r'\((-?[\d.]+),(-?[\d.]+)\)', _t)]
        if _xy: D = {k: p for k, p in D.items() if any(abs(p[0] - q[0]) < 1.5 and abs(p[1] - q[1]) < 1.5 for q in _xy)}   # chỉ điểm CÓ nét/chấm đi qua (bỏ điểm phụ dựng mặt phẳng)
    _bo = []
    if sau and os.environ.get('MATHDB_CFG'):                                   # [12i] ô soi trong vùng bỏ (ảnh ghép `anh`, `bo_minh_hoa`, `bo_chu`): không soi
        try:
            import yaml as _y, khung as _k
            _v = ((_y.safe_load((pathlib.Path(os.environ['MATHDB_CFG']) / 'figplan.yaml').read_text(encoding='utf-8')) or {}).get(F) or {})
            _b = _k.bo_chu(_v, im.shape[1], im.shape[0])[0]; _bo = _b if isinstance(_b, list) else []
        except Exception: _bo = []
    _trong_bo = lambda q: any(b[0] <= q[0] <= b[2] and b[1] <= q[1] <= b[3] for b in _bo)
    D = {k: p for k, p in D.items() if not _trong_bo(p)}
    spots = []
    for k, p in D.items():
        if all(math.dist(p, q) > o * 0.35 for _, q in spots): spots.append((k, p))   # điểm sát nhau gộp một ô
    nD = len(spots)
    _gx = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    for x, y, nh in diem_kho(im):
        if sau and _trong_bo((x, y)): continue
        if sau and _gx[max(0, int(y) - 2):int(y) + 3, max(0, int(x) - 2):int(x) + 3].min() > 165: continue   # [12i] giao điểm của nét RẤT NHẠT (lưới nền): không soi ô
        if all(math.dist((x, y), p) > o * 0.6 for _, p in spots): spots.append((f'#{x:.0f},{y:.0f}', (x, y)))                # tên ô ổn định = tọa độ (khóa của soi_ghi_chu)
    wd = pkg / 'QA' / 'figflow' / 'work' / F; wd.mkdir(parents=True, exist_ok=True)
    ve = None
    if sau:
        import khung
        wpt = khung._wpt(pkg, F) or im.shape[1] * 0.75
        H_, W_ = im.shape[:2]; ve = render(pkg, F, wpt, W_, H_)
    tiles = []
    for ten, p in spots:
        a = o_anh(im, p, o, f, ten)
        tiles.append(np.hstack([a, np.full((a.shape[0], 4, 3), 0, np.uint8), o_anh(ve, p, o, f, 've')]) if sau else a)
    if sau:                                                                       # số khớp nét từng ô (đường tâm, 2 px): mắt soi ô điểm thấp trước
        from skimage.morphology import skeletonize
        gv_ = cv2.cvtColor(ve, cv2.COLOR_BGR2GRAY); mo = muc(im); mv = gv_ < 130
        so, sv = skeletonize(mo), skeletonize(mv)
        lg_ = (cv2.dilate(((gv_ >= 130) & (gv_ < 235)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~(cv2.dilate(mv.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
        so = so & ~lg_                                                             # [12i] mực gốc nằm dưới LƯỚI xám nhạt của bản vẽ (`luoi`, cautruc kiểm riêng) không tính vào ô
        do_ = cv2.distanceTransform((~mo).astype(np.uint8), cv2.DIST_L2, 3); dv = cv2.distanceTransform((~mv).astype(np.uint8), cv2.DIST_L2, 3)
        diem_o = []
        for ten, p in spots:
            x0, y0 = max(0, int(p[0]) - o), max(0, int(p[1]) - o); sl = (slice(y0, int(p[1]) + o), slice(x0, int(p[0]) + o))
            r = float((dv[sl][so[sl]] <= 2).mean()) if so[sl].any() else 1.0; q = float((do_[sl][sv[sl]] <= 2).mean()) if sv[sl].any() else 1.0
            diem_o.append((min(r, q), ten, r, q))
        P('KHỚP NÉT TỪNG Ô (đủ = gốc có mà bản vẽ có; đúng = bản vẽ có mà gốc có; < 0,85 -> soi kỹ ô đó):')
        import json
        (wd / f'{F}_soi_sau.json').write_text(json.dumps({ten: [round(r, 3), round(q, 3)] for _, ten, r, q in diem_o}, ensure_ascii=False), encoding='utf-8')
        for v, ten, r, q in sorted(diem_o)[:12]: P(f'  {ten}: đủ {r:.2f} · đúng {q:.2f}' + ('   <- SOI KỸ' if v < 0.85 else ''))
    per = 8 if sau else 16; files = []
    for k in range(0, len(tiles), per):
        p_ = wd / f'{F}_soi_{"sau" if sau else "truoc"}_{k // per + 1}.png'
        cv2.imwrite(str(p_), luoi(tiles[k:k + per], 2 if sau else 4)); files.append(p_)
    P(f'{F}: {len(spots)} chỗ soi ({nD} điểm khai + {len(spots) - nD} đỉnh ≥ 3 nét máy tìm), phóng ×{f:g}, ô ±{o} px -> ' + ', '.join(str(x) for x in files))
    if D and not sau:
        ks = list(D); co, sat = [], []
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = ks[i], ks[j]
                if math.dist(D[a], D[b]) < 20: continue
                v = phu(g, D[a], D[b], ng)
                (co if v >= 0.60 else sat if v >= 0.45 else []).append((v, a, b))
        P('NÉT CÓ TRÊN GỐC (độ phủ mực; ≥ 0,90 thường là liền, 0,60–0,90 thường là đứt — xác nhận ở ô phóng):')
        for v, a, b in sorted(co, reverse=True): P(f'  {a}–{b}: {v:.2f}')
        if sat: P('SÁT NGƯỠNG (0,45–0,60: có thể là nét đứt thưa HOẶC đoạn nằm sát nét khác — phóng xem, đừng nối theo đề):')
        for v, a, b in sorted(sat, reverse=True): P(f'  {a}–{b}: {v:.2f}')
        P('CHÙM NÉT tại mỗi điểm (đầu mút cùng phía, góc lệch < 4°: chỉ một trong số đó là nét thật — chọn độ phủ cao nhất):')
        for a in ks:
            nb = [(phu(g, D[a], D[b], ng), b, math.degrees(math.atan2(D[b][1] - D[a][1], D[b][0] - D[a][0]))) for b in ks if b != a and math.dist(D[a], D[b]) >= 20]
            nb.sort(key=lambda t: t[2])
            for (v1, b1, g1), (v2, b2, g2) in zip(nb, nb[1:]):
                if abs(g1 - g2) < 4 and max(v1, v2) >= 0.45: P(f'  {a}: {a}–{b1} {v1:.2f} ({g1:.1f}°) / {a}–{b2} {v2:.2f} ({g2:.1f}°)')

    if D and not sau and _arg('cfg'):                                           # biên bản soi trước: figflow (g0) đòi file này mới cho chạy script
        cs = pathlib.Path(_arg('cfg')) / 'soi'; cs.mkdir(parents=True, exist_ok=True)
        (cs / f'{F}_truoc.txt').write_text('--diem "' + (_arg('diem') or ' '.join(f'{k}={p[0]:g},{p[1]:g}' for k, p in D.items())) + '"\n' + '\n'.join(LOG) + '\n', encoding='utf-8'); print(f'biên bản: {cs / (F + "_truoc.txt")}')


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
