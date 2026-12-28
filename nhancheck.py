#!/usr/bin/env python3
r"""nhancheck.py — [06k] kiểm NHÃN của hình vẽ lại: nhãn bị nét đè / chạm nét, hai nhãn dính nhau (QUY_TAC mục 5:
"nhãn không đè nét, không chồng nhau"). Máy kiểm thay mắt, chạy được với model yếu.

  python3 nhancheck.py GOI FIG001[,FIG002…] [--out THU_MUC]     (mặc định GOI/QA/figflow/work/FIG/)

Cách làm: biên dịch fig/F.tex 2 lần — (1) chỉ NÉT (chữ trong node ẩn), (2) chỉ CHỮ (nét/tô ẩn) — ở độ phân giải ×3 ảnh gốc;
mỗi mảnh chữ gán về node gần nhất (toạ độ `\node at (…)` / `(…) node`). Lỗi:
  - NHÃN ĐÈ NÉT: chữ của một node (nới 1 px) chạm nét > max(3 px, 2% số px của chữ);
  - NHÃN DÍNH NHAU: chữ của hai node khác nhau (nới 1 px) chạm nhau.
Ảnh minh họa: THU_MUC/F_nhan.png (đỏ = chữ chạm nét, cam = hai nhãn dính, xanh = chữ, xám = nét).
Mã thoát 0 khi kiểm được mọi hình (còn `LỖI` hay không), 1 khi có hình KHÔNG KIỂM ĐƯỢC; in `LỖI` từng nhãn. figflow (loại 11) CHẶN khi còn lỗi, trừ khi figplan `nhan_cho_phep: {"chuỗi nhãn": "lý do"}`.
"""
import re, sys, shutil, subprocess, pathlib, argparse

K = 3          # độ phân giải = K × ảnh gốc
CACH_NET = 0.30   # chữ phải cách nét ≥ 30% chiều cao chữ (≈ 0,7 mm ở cỡ \\small — 15% nhìn vẫn như dính, người dùng nhận xét 2026-11-06)
LAP = 0.80        # [06k] lấp khe giữa các ký tự (≤ 0,45 chiều cao chữ): nét chui qua KHE giữa hai chữ của một nhãn ("y|= cos x") cũng là đè
TRAN = 0.6       # [06k] tổng độ dời một nhãn ≤ TRAN × chiều cao chữ; xa hơn -> sửa vị trí/cỡ trong script (máy không tự đẩy nhãn đi xa)
CACH_NHAN = 0.50  # hai nhãn khác nhau cách nhau ≥ nửa chiều cao chữ (khoảng cách giữa hai từ ≈ 0,3 — ít hơn trông như dính: "−1O")
# [23a] từ khóa node: `\node …` hoặc `… node …` trong đường vẽ; KHÔNG lấy khóa kiểu `every node/.style`, `node font=`, `node distance=`
_TU = re.compile(r'(?:\\node|(?<![\\\w/])node)(?![\w/@*])(?=\s*[\[({]|\s+at\b|\s*$)', re.M)
_SO = re.compile(r'\(\s*([^,(){}]+?)\s*,\s*([^(){}]+?)\s*\)$')
_TRUOC = re.compile(r'\(\s*(-?[\d.]+)(?:pt)?\s*,\s*(-?[\d.]+)(?:pt)?\s*\)\s*$')


def _ngoac(s, i):
    """vị trí ngay sau ngoặc đóng ứng với ngoặc mở s[i] (đếm lồng nhau, bỏ \\{ \\}); None nếu không đóng"""
    mo = s[i]; dong = {'[': ']', '(': ')', '{': '}'}[mo]; d = 0; k = i
    while k < len(s):
        c = s[k]
        if c == '\\': k += 2; continue
        if c == '{' and mo != '{':            # nhóm {…} trong tùy chọn/tọa độ: nhảy qua, ngoặc bên trong không tính
            k = _ngoac(s, k)
            if k is None: return None
            continue
        if c == mo: d += 1
        elif c == dong:
            d -= 1
            if d == 0: return k + 1
        k += 1
    return None


def tach_node(tex):
    r"""[23a] mọi node có chữ của hình -> ([(x, y, chữ, vị trí chữ)], số node KHÔNG đọc được).
    Đọc mọi cách đặt: `at (1,2)`, `at (A)`, `at ($(A)!.5!(B)$)`, `at (30:2)`, `(A) node[right] {…}`, tùy chọn lồng ngoặc.
    x, y = chuỗi số như trong file; None khi vị trí là tên điểm / biểu thức (vẫn kiểm được, chỉ không ghi được nhan_doi.yaml).
    Trước đây dùng một biểu thức chỉ khớp tọa độ số: hình đặt nhãn theo tên điểm bị bỏ qua mà vẫn báo ĐẠT."""
    s = re.sub(r'(?<!\\)%[^\n]*', lambda m: ' ' * len(m.group(0)), tex)      # bỏ chú thích, giữ nguyên vị trí ký tự
    ra, hong = [], 0
    for m in _TU.finditer(s):
        k = m.end(); xy = None; ok = True
        while True:
            while k < len(s) and s[k].isspace(): k += 1
            if k >= len(s): ok = False; break
            if s[k] in '[(':                                                  # tùy chọn hoặc (tên node)
                k = _ngoac(s, k)
                if k is None: ok = False; break
            elif re.match(r'at\b', s[k:]):
                k += 2
                while k < len(s) and s[k].isspace(): k += 1
                e = _ngoac(s, k) if k < len(s) and s[k] == '(' else None
                if e is None: ok = False; break
                xy = _SO.match(s[k:e]); k = e
            else: break
        e = _ngoac(s, k) if ok and s[k] == '{' else None
        if e is None: hong += 1; continue
        if xy is None: xy = _TRUOC.search(s, max(0, m.start() - 80), m.start())
        ra.append((xy.group(1) if xy else None, xy.group(2) if xy else None, tex[k + 1:e - 1], k + 1))
    return ra, hong


def _U(pkg, f):
    from PIL import Image
    og = next((pkg / 'media' / 'fig').glob(f'{f}.*'), None)
    if og is None: return 1.25
    W = Image.open(og).size[0]
    m = re.search(r'rectangle \(([\d.]+)pt', (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8'))
    return float(m.group(1)) / W if m else (1.25 if 'mdb' in (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8')[:400] else 1.0)


def norm(t): return re.sub(r'[{}\s]', '', t)


def sh(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=180)
    return p.returncode, p.stdout + p.stderr


def preamble(pkg):
    pre = (pkg / 'main.tex').read_text(encoding='utf-8').split('\\begin{document}')[0].split('\n')
    keep = [l for l in pre if not l.startswith('%[') and not l.startswith('\\documentclass')
            and not re.search(r'fancy|geometry|pagestyle|setlength|titleformat', l)]
    if not any('{tikz}' in l for l in keep): keep.append('\\usepackage{tikz}\\usetikzlibrary{arrows.meta,calc}')
    return '\n'.join(keep)


def render(pkg, f, td, mode, W, H, color=False):
    style = {'net': r'\tikzset{every node/.append style={text opacity=0}}',
             'chu': ''}[mode]   # [28a] bản chữ dựng ĐỦ hình; mặt nạ chữ = chỗ khác nhau với bản ẩn chữ
    ten = f + ('_mau' if color else '_an' if (td / 'fig' / f'{f}_an.tex').exists() else '')
    (td / f'{mode}.tex').write_text('\\documentclass[border=0pt]{standalone}\n' + preamble(pkg) +
                                    '\n\\begin{document}' + style + '\\input{fig/%s}\\end{document}\n' % ten, encoding='utf-8')
    rc, o = sh(['xelatex', '-interaction=nonstopmode', f'{mode}.tex'], td)
    if not (td / f'{mode}.pdf').exists(): raise RuntimeError('biên dịch lỗi: ' + o[-300:])
    sh(['pdftoppm', '-r', '900', '-scale-to-x', str(W * K), '-scale-to-y', str(H * K), '-png', '-singlefile', f'{mode}.pdf', mode], td)
    import numpy as np
    from PIL import Image
    im = Image.open(td / f'{mode}.png').convert('RGB').resize((W * K, H * K))
    if color: return np.array(im)
    return np.array(im.convert('L')) < 160


def check(pkg, f, out=None, cho_phep=None, he=1.0):
    """he < 1: nới khoảng hở (hình lấy từ kho đã duyệt, [29a] he = 0,4: chạm nhẹ không báo, đè thật vẫn báo).
    -> list[dict(nhan, loai, px)] ; ghi ảnh out/F_nhan.png"""
    import numpy as np, cv2
    from PIL import Image
    pkg = pathlib.Path(pkg); cho_phep = cho_phep or {}
    tex = (pkg / 'fig' / f'{f}.tex').read_text(encoding='utf-8')
    og = next((pkg / 'media' / 'fig').glob(f'{f}.*'), None)   # [11f] ảnh gốc có thể là .jpeg; [23a] hình tài liệu học không có ảnh gốc
    if og is None and 'KHUNG = ảnh gốc' in tex: raise RuntimeError(f'thiếu ảnh gốc media/fig/{f}.*')
    W, H = Image.open(og).size if og else (10, 10)
    out = pathlib.Path(out or pkg / 'QA' / 'figflow' / 'work' / f); out.mkdir(parents=True, exist_ok=True)
    td = out / 'nhan'; shutil.rmtree(td, ignore_errors=True); td.mkdir()
    for d in ('fig', 'media'):
        if (pkg / d).exists(): shutil.copytree(pkg / d, td / d)
    for p in pkg.glob('*.sty'): shutil.copy(p, td)            # [23a] gói lệnh riêng của tài liệu (trước chỉ chép mathdb.sty -> hình không biên dịch được)
    shutil.copy(pkg / 'mathdb.sty' if (pkg / 'mathdb.sty').exists() else pathlib.Path(__file__).with_name('mathdb.sty'), td)
    for p in td.glob('*.sty'):   # [28a] gói đặt lề trang (geometry) đẩy hình ra khỏi khung khi dựng riêng -> nhãn rơi ngoài ảnh
        s = p.read_text(encoding='utf-8')
        s2 = re.sub(r'\\(?:RequirePackage|usepackage)\s*(?:\[[^\]]*\])?\s*\{geometry\}', '', s)
        if s2 != s: p.write_text(s2, encoding='utf-8')
    nodes, spans, dai = [], [], []
    ds, hong = tach_node(tex)
    if hong: raise RuntimeError(f'{hong} node không đọc được cú pháp -> chưa kiểm hết nhãn')   # [23a] không đọc được thì không được báo ĐẠT
    vt = []
    for x, y, t, bd in ds:
        txt = re.sub(r'\\(?:small|footnotesize|scriptsize|normalsize|large|tiny|bfseries|itshape)\b|\\fontsize\{[^}]*\}\{[^}]*\}\\selectfont', '', t).strip()
        if not txt.strip('{} '): continue
        def _f(v):
            if v is None: return 0.0
            try: return float(re.sub(r'pt$', '', v.strip()))
            except ValueError: return 0.0   # [14c] tọa độ biến (\\foreach): vẫn tô màu để thấy chữ; chỉ gợi ý dời là không chính xác
        nodes.append((_f(x), _f(y), txt)); spans.append(bd); dai.append(len(t)); vt.append(x is not None)
    if not nodes: return []
    # mỗi node một màu (sắc độ khác nhau, xen kẽ để hai node liền nhau khác xa màu) -> biết chắc mảnh chữ thuộc node nào
    import colorsys
    N = len(nodes); order = [(i * 7) % max(N, 1) for i in range(N)] if N % 7 else list(range(N))
    hues = {i: (order[i] / N) * 0.9 for i in range(N)}
    col = {i: '%02X%02X%02X' % tuple(int(255 * c) for c in colorsys.hsv_to_rgb(hues[i], 1, (0.85, 0.5)[order[i] % 2])) for i in range(N)}
    t2 = tex
    for i in sorted(range(N), key=lambda k: -spans[k]):
        ruot = re.sub(r'\\color(?:\[[^\]]*\])?\{[^{}]*\}', '', t2[spans[i]:spans[i] + dai[i]])   # [29a] màu riêng trong nhãn che màu đánh dấu -> gán nhầm nhãn
        t2 = t2[:spans[i]] + '\\color[HTML]{%s}' % col[i] + ruot + t2[spans[i] + dai[i]:]
    (td / 'fig' / f'{f}_mau.tex').write_text(t2, encoding='utf-8')
    an = tex   # [28a] ẩn chữ NGAY TRONG node: `every node/.style` của hình ghi đè được kiểu thêm từ ngoài
    for s_ in sorted(spans, reverse=True):
        an = an[:s_] + '\\pgfsetfillopacity{0}\\pgfsetstrokeopacity{0}' + an[s_:]
    (td / 'fig' / f'{f}_an.tex').write_text(an, encoding='utf-8')
    if 'KHUNG = ảnh gốc' not in tex:   # [06l] hình kiểu SGK (sgk_tikz): khung là chính hình, không theo cỡ ảnh gốc -> 1 "px" = 1,25 pt
        render(pkg, f, td, 'net', 10, 10)
        o_ = sh(['pdfinfo', 'net.pdf'], td)[1]; m_ = re.search(r'Page size:\s*([\d.]+) x ([\d.]+)', o_)
        W, H = max(10, round(float(m_.group(1)) / 1.25)), max(10, round(float(m_.group(2)) / 1.25))
    net = render(pkg, f, td, 'net', W, H); rgb = render(pkg, f, td, 'chu', W, H, color=True)
    o = sh(['pdfinfo', 'chu.pdf'], td)[1]; m = re.search(r'Page size:\s*([\d.]+) x ([\d.]+)', o)
    sx = W * K / float(m.group(1)); sy = H * K / float(m.group(2))
    Upt = float(m.group(1)) / W                                   # pt trên 1 px ảnh gốc (tay.Hinh: U)
    if 'KHUNG = ảnh gốc' in tex: goc = [(round(x / Upt, 1), round(-y / Upt, 1)) for x, y, _ in nodes]   # tâm node theo px ảnh gốc (khóa nhan_doi.yaml)
    else: goc = [(round(x, 4), round(y, 4)) for x, y, _ in nodes]       # [06l] sgk_tikz: khóa = tọa độ toán của điểm neo; dời tính theo 1 px = 1,25 pt
    nodes = [(x * sx, -y * sy, t) for x, y, t in nodes]
    f32 = rgb.astype(np.float32) / 255
    mx, mn = f32.max(2), f32.min(2); sat = (mx - mn) / np.maximum(mx, 1e-6)
    an_im = np.array(Image.open(td / 'net.png').convert('RGB').resize((W * K, H * K))).astype(np.int16)
    # [29a] NỀN TÔ không phải nét: chữ nằm trên miền tô đọc được. Nét = mực mảnh hơn ~7 pt (chênh với nền quanh nó); vùng rất đậm vẫn tính (chữ đen không đọc được)
    xam = an_im.astype(np.float32) @ np.array([.299, .587, .114], np.float32); xam = xam.astype(np.uint8); kn = max(9, int(round(7 * sx))) | 1
    manh = cv2.morphologyEx(xam, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kn, kn))) > 30
    net = net & (manh | (xam < 60))
    chu = np.abs(rgb.astype(np.int16) - an_im).max(2) > 60
    # [29a] mảnh chữ thuộc nhãn nào: lõi = điểm ảnh đúng màu đánh dấu; điểm viền (pha màu với nền tô) theo lõi GẦN NHẤT — xét sắc độ từng điểm thì viền chữ trên nền màu bị gán cho nhãn khác
    mdd = np.array([[int(col[i][k:k + 2], 16) for k in (0, 2, 4)] for i in range(N)], np.int16); idx = np.full(chu.shape, -1, np.int32); gan = np.full(chu.shape, 45, np.int16)
    for i in range(N):
        d_ = np.abs(rgb.astype(np.int16) - mdd[i]).max(2); m_ = chu & (d_ < gan); idx[m_] = i; gan[m_] = d_[m_]
    loi_ = idx >= 0
    if loi_.any():
        dt_, lb_ = cv2.distanceTransformWithLabels((~loi_).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        bang = np.full(int(lb_.max()) + 1, -1, np.int32); bang[lb_[loi_]] = idx[loi_]; m_ = chu & ~loi_ & (dt_ <= 4); idx[m_] = bang[lb_[m_]]
    k_, cc = cv2.connectedComponents(chu.astype(np.uint8), connectivity=8)   # một mảnh chữ liền (một chữ cái) thuộc MỘT nhãn, trừ khi hai nhãn dính vào nhau thật (nhãn thứ hai ≥ 25% mảnh)
    dem = np.bincount(cc[idx >= 0] * N + idx[idx >= 0], minlength=k_ * N).reshape(k_, N); tong = dem.sum(1); nhat = dem.argmax(1)
    chac = (tong > 0) & (dem[np.arange(k_), nhat] > 0.75 * tong); chac[0] = False; m_ = chac[cc] & (idx >= 0); idx[m_] = nhat[cc[m_]]
    if N > 1:                                                     # mảnh nhỏ nằm RỜI XA phần chính của nhãn i = gán nhầm màu -> thuộc nhãn gần nó nhất
        kc_, goc_ = 1.2 * max(8.0, float(np.median([h for h in (np.ptp(np.nonzero(cc == q)[0]) + 1 for q in np.unique(cc[idx >= 0])) if h] or [8.0]))), idx.copy()
        for i in range(N):
            m_ = goc_ == i
            if not m_.any(): continue
            gop, nc = cv2.connectedComponents((cv2.distanceTransform((~m_).astype(np.uint8), cv2.DIST_L2, 5) <= kc_ / 2).astype(np.uint8)); dem_ = np.bincount(nc[m_], minlength=gop)
            for q in range(1, gop):
                if 0 < dem_[q] < 0.35 * dem_.max():
                    xa_ = m_ & (nc == q); kh = goc_.copy(); kh[m_] = -1; ys_, xs_ = np.nonzero(xa_); yk, xk = np.nonzero(kh >= 0)
                    if len(yk): j_ = int(np.argmin((yk - ys_.mean()) ** 2 + (xk - xs_.mean()) ** 2)); idx[xa_] = kh[yk[j_], xk[j_]]
    masks = [chu & (idx == i) for i in range(N)]   # [28a] chữ không nhận màu đánh dấu không gán cho nhãn nào
    if not chu.any(): raise RuntimeError('bản chữ trắng dù hình có nhãn -> chưa kiểm được nhãn')   # [28a] không được báo ĐẠT
    ker = np.ones((3, 3), np.uint8)
    errs = []
    vis = np.full(chu.shape + (3,), 255, np.uint8); vis[net] = (170, 170, 170); vis[chu] = (60, 110, 230)
    hs = []
    for mk in masks:
        ys = np.nonzero(mk.any(1))[0]; hs.append((ys.max() - ys.min() + 1) if len(ys) else 0)
    hmed = float(np.median([h for h in hs if h])) if any(hs) else 10.0   # cỡ chữ điển hình (chiều cao chữ số) của hình
    def grow(mk, r): return cv2.dilate(mk.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0
    rn = max(1, int(round(he * CACH_NET * hmed))); rl = max(1, int(round(he * CACH_NHAN * hmed / 2)))
    grown = [grow(mk, rl) if mk.any() else mk for mk in masks]
    def _khoi(mk, h):   # cả cụm chữ của nhãn thành một khối; khe lấp theo cỡ chữ CỦA NHÃN ĐÓ (nhãn to có khe to)
        r_ = max(1, int(round(LAP * min(h, 2.5 * hmed) / 2)))
        return cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_ + 1, 2 * r_ + 1))) > 0
    khoi = [_khoi(mk, hs[i]) if mk.any() else mk for i, mk in enumerate(masks)]
    du = chu & (idx < 0)                     # [28a] chữ đen/xám (không nhận màu): vẫn xét đè nét
    for m_ in masks: du &= ~grow(m_, 2)
    du = cv2.erode(du.astype(np.uint8), ker) > 0
    if du.any():
        h_ = grow(du, rn) & net & ~chu
        if int(h_.sum()) > 12:
            errs.append({'nhan': '(chữ không tô màu được)', 'loai': 'NHÃN ĐÈ NÉT', 'px': int(h_.sum()), '_i': 0}); vis[grow(h_, 1)] = (230, 0, 0)
    for i, (a, b, txt) in enumerate(nodes):
        mk = masks[i]
        if not mk.any(): continue
        hit = grow(khoi[i], rn) & net & ~mk
        c = int(hit.sum())
        if c > max(3, 0.002 * mk.sum()):   # [06k] gần như tuyệt đối: một vạch mảnh xuyên qua nhãn to cũng là lỗi
            errs.append({'nhan': txt, 'loai': 'NHÃN ĐÈ NÉT', 'px': c, '_i': i}); vis[grow(hit, 1)] = (230, 0, 0)
        for j in range(i + 1, len(nodes)):
            if not masks[j].any(): continue
            h2 = grown[i] & grown[j]
            if h2.sum() > 2:
                errs.append({'nhan': f'{txt} + {nodes[j][2]}', 'loai': 'NHÃN DÍNH NHAU', 'px': int(h2.sum()), '_i': j, '_j': i}); vis[h2] = (255, 140, 0)
    # [06k] gợi ý dời: dịch nhỏ nhất (px ảnh gốc) để chữ cách nét ≥ CACH_NET và cách nhãn khác ≥ CACH_NHAN; ghi được vào cfg/nhan_doi.yaml
    Hh, Ww = net.shape
    def search(i, Rmax):
        oth = np.zeros_like(chu)
        for j in range(len(nodes)):
            if j != i: oth |= masks[j]
        forb = grow(net, rn) | grow(oth, 2 * rl)
        mk = khoi[i]; edge = mk & ~(cv2.erode(mk.astype(np.uint8), ker) > 0)
        ys, xs = np.nonzero(edge)
        for r in range(1, Rmax + 1):
            na = max(8, int(2 * np.pi * r / 2))
            for k in range(na):
                t = 2 * np.pi * k / na; dx, dy = int(round(r * np.cos(t))), int(round(r * np.sin(t)))
                X, Y = xs + dx, ys + dy
                if X.min() < 0 or Y.min() < 0 or X.max() >= Ww or Y.max() >= Hh: continue
                if not forb[Y, X].any(): return (dx, dy)
        return None
    for e in errs:
        cands = [e['_i']] + ([e['_j']] if e.get('_j') is not None else [])
        best = None
        for Rm in (int(0.5 * hmed), int(TRAN * hmed)):      # [06k] chỉ dời GẦN (≤ TRAN × chiều cao chữ): nhãn phải ở cạnh vật nó ghi
            sols = [(i, search(i, Rm)) for i in cands]; sols = [(i, d) for i, d in sols if d]
            if sols: best = min(sols, key=lambda z: z[1][0] ** 2 + z[1][1] ** 2); break
        if best:
            i, d = best; e['tai'] = list(goc[i]); e['ten'] = nodes[i][2]; e['doi'] = [round(d[0] / K, 1), round(d[1] / K, 1)]
            e['tran'] = round(TRAN * hmed / K, 1); e['co_vt'] = vt[i]     # False: nhãn đặt theo tên điểm -> dời tay (xshift/yshift), không ghi nhan_doi.yaml
        else:
            e['tai'] = list(goc[e['_i']]); e['ten'] = nodes[e['_i']][2]; e['doi'] = None
        if 'KHUNG = ảnh gốc' not in tex: e['sgk'] = True
    Image.fromarray(vis).save(out / f'{f}_nhan.png')
    keep = [e for e in errs if not any(norm(k) in norm(e['nhan']) for k in cho_phep)]
    return keep


def muot(tex, U=None):
    """[06k] đường cong MẤP MÔ: nét \\draw có ≥ 12 đỉnh mà tại một đỉnh giữa hai đoạn NGẮN (< 8 px ảnh gốc) hướng gãy > 18°
    (đường trơn lấy mẫu dày chỉ đổi hướng vài độ mỗi đỉnh). Góc của đoạn dài (cạnh thẳng, trục) không tính.
    -> list[(chỉ số nét, số chỗ gãy, góc lớn nhất)]"""
    import math
    m = re.search(r'rectangle \(([\d.]+)pt', tex)
    sc = re.search(r'tikzpicture\}\[[^\]]*\bx=([\d.]+)cm,y=([\d.]+)cm', tex)        # [06l] sgk_tikz: tọa độ toán -> pt
    kx, ky = (float(sc.group(1)) * 28.4528, float(sc.group(2)) * 28.4528) if sc else (1.0, 1.0)
    if sc and U is None: U = 1.25
    out = []
    for k, d in enumerate(re.finditer(r'\\draw(?:\[[^\]]*\])?\s*((?:\(\s*-?[\d.]+(?:pt)?\s*,\s*-?[\d.]+(?:pt)?\s*\)\s*--\s*){11,}\(\s*-?[\d.]+(?:pt)?\s*,\s*-?[\d.]+(?:pt)?\s*\))', tex)):
        P = [(float(a) * kx, float(b) * ky) for a, b in re.findall(r'\(\s*(-?[\d.]+)(?:pt)?\s*,\s*(-?[\d.]+)(?:pt)?\s*\)', d.group(1))]
        u = U or 1.0
        gay, gmax = 0, 0.0
        for i in range(1, len(P) - 1):
            a, b, c = P[i - 1], P[i], P[i + 1]
            l1, l2 = math.dist(a, b) / u, math.dist(b, c) / u
            if l1 < 1e-6 or l2 < 1e-6 or l1 > 8 or l2 > 8: continue
            t = abs(math.degrees(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])))
            t = min(t, 360 - t)
            if t > 18: gay += 1; gmax = max(gmax, t)
        if gay: out.append((k, gay, round(gmax))); continue
        # [06k] LƯỢN SÓNG: hai điểm uốn cách nhau < 45 px (theo cung) — đường phác/quét bị gợn (đường cong toán học hiếm khi đổi chiều uốn liên tiếp gần thế)
        if len(P) >= 30:
            tr, sa = [], [0.0]
            for i in range(1, len(P) - 1):
                a, b, c = P[i - 1], P[i], P[i + 1]
                t = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
                t = (t + math.pi) % (2 * math.pi) - math.pi; tr.append(t); sa.append(sa[-1] + math.dist(a, b) / u)
            w = 4; sm = [sum(tr[max(0, i - w):i + w + 1]) / len(tr[max(0, i - w):i + w + 1]) for i in range(len(tr))]
            thr = math.radians(0.6); sg = [(i, 1 if v > thr else -1) for i, v in enumerate(sm) if abs(v) > thr]
            inf = [sa[sg[j][0]] for j in range(1, len(sg)) if sg[j][1] != sg[j - 1][1]]
            gan = [round(b_ - a_) for a_, b_ in zip(inf, inf[1:]) if b_ - a_ < 45]
            if gan: out.append((k, len(gan), 'lượn'))
    return out


def ghi_doi(cfg, f, errs, doi=None):
    """[06k] cộng gợi ý dời vào CFG/nhan_doi.yaml; tổng dời của một nhãn vượt trần -> KHÔNG ghi (trả về nhãn cần sửa tay)"""
    import yaml
    fp = pathlib.Path(cfg) / 'nhan_doi.yaml'
    if doi is None: doi = (yaml.safe_load(fp.read_text(encoding='utf-8')) or {}) if fp.exists() else {}
    tay_ = []; n = 0
    for x in errs:
        g = x.get('doi')
        if not g or x.get('co_vt') is False: tay_.append(x); continue
        lst = doi.setdefault(f, []); key = norm(x.get('ten') or x['nhan'])
        tl = 2e-3 if x.get('sgk') else 2                      # [06l] khóa sgk = tọa độ toán (chính xác)
        old_ = next((d for d in lst if d['nhan'] == key and abs(d['tai'][0] - x['tai'][0]) < tl and abs(d['tai'][1] - x['tai'][1]) < tl), None)
        tot = [round((old_['doi'][0] if old_ else 0) + g[0], 1), round((old_['doi'][1] if old_ else 0) + g[1], 1)]
        if (tot[0] ** 2 + tot[1] ** 2) ** 0.5 > x.get('tran', 99): tay_.append(x); continue
        if old_: old_['doi'] = tot
        else: lst.append({'nhan': key, 'tai': x['tai'], 'doi': tot})
        n += 1
    if n:
        fp.write_text('# [06k] nhancheck: dời nhãn (px ảnh gốc, y xuống), mỗi nhãn ≤ 1 chiều cao chữ; tay.Hinh tự áp dụng khi chạy script\n'
                      + yaml.safe_dump(doi, allow_unicode=True, sort_keys=True, default_flow_style=None), encoding='utf-8')
    return n, tay_


def co_nhan(tex):
    """[28a] hình có nhãn chữ mà máy đọc được (node không rỗng) không"""
    ds, hong = tach_node(tex)
    return bool(hong) or any(t.strip('{} ') for _, _, t, _ in ds)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('pkg'); ap.add_argument('figs'); ap.add_argument('--out')
    ap.add_argument('--ghi', metavar='CFG', help='ghi gợi ý dời vào CFG/nhan_doi.yaml (tay.Hinh tự áp dụng khi chạy lại script)')
    ap.add_argument('--cho-phep', metavar='CFG', help='đọc CFG/figplan.yaml nhan_cho_phep')
    a = ap.parse_args()
    import yaml
    plan = {}
    if a.cho_phep and (pathlib.Path(a.cho_phep) / 'figplan.yaml').exists():
        plan = yaml.safe_load((pathlib.Path(a.cho_phep) / 'figplan.yaml').read_text(encoding='utf-8')) or {}
    doi = {}
    if a.ghi and (pathlib.Path(a.ghi) / 'nhan_doi.yaml').exists():
        doi = yaml.safe_load((pathlib.Path(a.ghi) / 'nhan_doi.yaml').read_text(encoding='utf-8')) or {}
    tot = 0; chua = []; khong_nhan = []
    for f in a.figs.split(','):
        try:
            e = check(a.pkg, f, a.out and pathlib.Path(a.out) / f, ((plan.get(f) or {}).get('nhan_cho_phep') or {}))
        except Exception as ex:
            print(f'{f}: KHÔNG KIỂM ĐƯỢC ({ex})'); chua.append(f); continue
        tot += len(e)
        trong = not e and not co_nhan((pathlib.Path(a.pkg) / 'fig' / f'{f}.tex').read_text(encoding='utf-8'))
        if trong: khong_nhan.append(f)   # [28a] chữ vẽ bằng nét / hình không nhãn: máy không kiểm được chữ
        print(f'{f}: ' + ('KHÔNG CÓ NHÃN MÁY ĐỌC ĐƯỢC — xem bằng mắt' if trong else 'ĐẠT' if not e else f'{len(e)} LỖI'))
        for x in e:
            g = x.get('doi')
            print(f"   LỖI {x['loai']}: {x['nhan']} ({x['px']} px)" + (f" -> gợi ý dời {g} px ảnh gốc (nhãn tại {x.get('tai')})" if g else ' -> không tìm được chỗ trống gần: dời tay / đổi cỡ chữ'))
        if a.ghi and e:
            n, tay_ = ghi_doi(a.ghi, f, e, doi)
            if n: print(f'   -> ghi {n} gợi ý dời vào {a.ghi}/nhan_doi.yaml')
            for x in tay_: print(f"   -> SỬA TAY trong script: {x['nhan']} (dời quá xa / không có chỗ trống gần)")
        tex = (pathlib.Path(a.pkg) / 'fig' / f'{f}.tex').read_text(encoding='utf-8')
        for k, n, g in muot(tex, _U(pathlib.Path(a.pkg), f)):
            tot += 1; print(f'   LỖI MẤP MÔ: nét \\draw thứ {k + 1} ' + (f'gãy {n} chỗ (tới {g}°)' if g != 'lượn' else f'lượn sóng ({n} cặp điểm uốn sát nhau)') + ' -> tay.tron(..., lech=2–3) cho điểm bám, hoặc vẽ từ hàm')
    if khong_nhan: print(f'nhancheck: {len(khong_nhan)} hình không có nhãn máy đọc được ({", ".join(khong_nhan)}) -> xem bằng mắt')
    print(f'nhancheck: {tot} lỗi' + (f', {len(chua)} hình KHÔNG KIỂM ĐƯỢC ({", ".join(chua)}) — chưa được coi là đạt' if chua else ''))
    if chua: sys.exit(1)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
