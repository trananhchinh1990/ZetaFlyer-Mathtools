"""dung.py — [12a; 12c: goi_y bỏ qua BBT/bảng/biểu đồ, tự điền figplan `cat: dung`; 12d: nhận ảnh chụp -> loại 10] DỰNG HÌNH THEO ĐỀ (QUY_TAC G20): model chỉ KHAI tham số lấy từ đề bài trong CFG/dung.yaml, máy làm phần còn lại.

    python3 tools/dung.py goi_y GOI --cfg CFG [--docx SRC.docx]   # máy đọc main.tex: in đề của từng hình + khung khai báo; đo cỡ in từ docx
    python3 tools/dung.py ve    GOI --cfg CFG [FIG001,FIG003]     # dựng fig/F.tex + tự kiểm + QA/dung/SO_SANH_F.png (cỡ in thật)

Mẫu (`mau_hinh`):  phang (hình học phẳng: tam giác, đường tròn, tứ giác — khai bước dựng, đầu phang.py)  ·  do_thi (đồ thị, miền tô/gạch)  ·  khoi_td (đáy elip + thiết diện vuông góc Ox)  ·  tron_xoay (bình, thùng: R(x))
Máy tự làm: cỡ in (docx), gốc tọa độ + đơn vị (khớp đường của ĐỀ vào ảnh gốc), khung nhìn, kiểu + góc + bước gạch, đặt nhãn không đè nét,
phép chiếu khối, màu, kiểm quan hệ, diện tích/thể tích so đáp án, so ĐỀ với GỐC (lệch -> QA "gốc khác đề", vẫn vẽ theo đề).
Model chỉ khai: hàm/số đo của đề, điểm chấm, số ghi trên trục, tên điểm. Không đo pixel, không viết Python.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import bieuthuc as BT   # [12g] tính biểu thức an toàn
import sys, os, re, math, json, pathlib, hashlib, subprocess, zipfile
import numpy as np, yaml

T_ = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(T_))
PT = 28.3465            # pt / cm
NS = {k: getattr(math, k) for k in ('sqrt', 'sin', 'cos', 'tan', 'exp', 'log', 'pi', 'e', 'asin', 'acos', 'atan')}
NS.update(abs=abs, max=max, min=min, ln=math.log)
QA = []                 # dòng QA của hình đang dựng


def die(s): raise SystemExit('dung: ' + s)
def qa(f, s): QA.append(f'{f} QA {s}'); print(f'  QA: {s}')
def ham(expr, fns):
    c = BT.bien_dich(str(expr).replace('^', '**'), '<dung>')
    def f(x):
        try: return float(BT.chay(c, dict(NS, x=float(x), **fns)))   # [29a] float(x): số numpy chia cho 0 chỉ cảnh báo (KeyError '__import__'), hàm phân thức làm máy dừng
        except (ValueError, ZeroDivisionError, OverflowError, TypeError): return float('nan')
    return f
def nhan_so(f, x):
    """[29a] số trên trục -> chữ LaTeX: 1,5 · 2π/3 · 1/3 · √2 (không in 3,14159)"""
    from fractions import Fraction
    tp = lambda t: ('$%g$' % t).replace('.', '{,}')
    if abs(x - round(x, 3)) < 1e-9: return tp(round(x, 3))
    am = '-' if x < 0 else ''; a = abs(x)
    def ps(q, chu): t = chu if q.numerator == 1 and chu else f'{q.numerator}{chu}'; return f'${am}{t}$' if q.denominator == 1 else f'${am}\\frac{{{t}}}{{{q.denominator}}}$'
    for he, chu, ms in ((math.pi, '\\pi', (1, 2, 3, 4, 6, 12)), (1.0, '', range(1, 13))):
        for m in ms:
            k = round(a / he * m)
            if 0 < k <= 48 and abs(a - k * he / m) < 5e-5: return ps(Fraction(k, m), chu)
    for m in range(1, 7):
        n = round((a * m) ** 2)
        if n <= 200 and abs(a - math.sqrt(n) / m) < 5e-5:
            k = max(i for i in range(1, 15) if n % (i * i) == 0); q = Fraction(k, m); return ps(q, f'\\sqrt{{{n // k ** 2}}}')
    qa(f, f'số {x:g} trên trục không rõ dạng viết -> in số thập phân; đề ghi dạng khác thì khai {{tai: {x:g}, nhan: "$…$"}}'); return tp(x)


def muc_so(f, s, cho=None):
    """[29a] một mục so_x/so_y/diem -> (giá trị, chữ): số | biểu thức "pi/2", "$\\pi$" | {tai: 1.5, nhan: "$a$"}"""
    def gt(t):
        if isinstance(t, (int, float)): return float(t)
        u = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', str(t).strip().strip('$').replace('{,}', '.')); u = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', u)
        u = re.sub(r'(?<=[\d)])\s*(?=pi|sqrt|\()', '*', u.replace('\\pi', 'pi').replace('^', '**'))
        try: return float(BT.tinh(u, dict(NS, **(cho or {}))))
        except Exception: die(f'{f}: `{t}` không phải số — chữ của đề (a, b, m…) thì khai {{tai: <chỗ đặt>, nhan: "${str(t).strip("$ ")}$"}}')
    if isinstance(s, dict):
        if 'tai' not in s or 'nhan' not in s: die(f'{f}: mục số trên trục dạng {{tai: 1.5, nhan: "$a$"}}')
        return gt(s['tai']), str(s['nhan'])
    x = gt(s); return x, nhan_so(f, x)


def anh(png):
    from PIL import Image
    im = Image.open(png).convert('RGBA'); w = Image.new('RGBA', im.size, 'white'); w.alpha_composite(im); return np.array(w.convert('RGB'))
def goc_png(pkg, f):
    ps = sorted((pkg / 'media' / 'fig').glob(f + '.*'))
    if not ps: die(f'{f}: không có ảnh gốc {pkg}/media/fig/{f}.* (số hiệu hình sai hoặc gói thiếu media/)')   # [12g]
    return ps[0]


# ---------------------------------------------------------------- cỡ in (docx) + đề bài của hình (main.tex)
def kich_thuoc(pkg, cfg, docx=None):
    fp = cfg / 'kich_thuoc.yaml'
    if docx:
        if not zipfile.is_zipfile(docx): docx_ok = False   # [09a] nguồn PDF (pdf_nguon): cỡ in chỉ lấy từ QA/fig_crops.json
        else: docx_ok = True
        z = zipfile.ZipFile(docx) if docx_ok else None
        doc = z.read('word/document.xml').decode('utf8') if z else ''; rel = z.read('word/_rels/document.xml.rels').decode('utf8') if z else ''
        rid = {m.group(1): m.group(2) for m in re.finditer(r'<Relationship\b[^>]*?Id="([^"]+)"[^>]*?Target="(media/[^"]+)"', rel)}
        rid.update({m.group(2): m.group(1) for m in re.finditer(r'<Relationship\b[^>]*?Target="(media/[^"]+)"[^>]*?Id="([^"]+)"', rel)})
        sz = {}
        for b in re.finditer(r'<w:drawing>.*?</w:drawing>', doc, re.S):
            e = re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', b.group(0)); r = re.search(r'r:embed="([^"]+)"', b.group(0))
            if e and r and r.group(1) in rid:
                sz[hashlib.sha1(z.read('word/' + rid[r.group(1)])).hexdigest()] = (int(e.group(1)) / 12700, int(e.group(2)) / 12700)
        out = {}
        for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')):
            h = hashlib.sha1(p.read_bytes()).hexdigest()
            if h in sz:
                from PIL import Image
                W, H = Image.open(p).size; w, c = sz[h]
                out[p.stem] = dict(rong_pt=round(w, 1), cao_pt=round(c, 1), px=[W, H], meo=round((w / c) / (W / H), 3))
        fc = pkg / 'QA' / 'fig_crops.json'                              # [25b] hình cắt từ PDF in (vector, không có ảnh trong docx): cỡ in = khung cắt
        if fc.exists():
            import json
            from PIL import Image
            for k, e in json.loads(fc.read_text(encoding='utf-8')).items():
                b_ = e.get('box_pt'); pp = next(iter(sorted((pkg / 'media' / 'fig').glob(k + '.*'))), None)
                if k in out or not b_ or pp is None: continue
                W, H = Image.open(pp).size; w, c = b_[2] - b_[0], b_[3] - b_[1]
                out[k] = dict(rong_pt=round(w, 1), cao_pt=round(c, 1), px=[W, H], meo=round((w / c) / (W / H), 3), nguon='fig_crops')
        fp.write_text(yaml.safe_dump(out, sort_keys=True), encoding='utf-8'); print(f'kich_thuoc: {len(out)} hình lấy cỡ in từ docx -> {fp}')
    kt = (yaml.safe_load(fp.read_text(encoding='utf-8')) or {}) if fp.exists() else {}
    mt = (pkg / 'main.tex').read_text(encoding='utf-8') if (pkg / 'main.tex').exists() else ''
    for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')):              # [12e] ảnh không khớp mã băm (bị cắt trong Word, .doc đổi qua LibreOffice): lấy bề rộng in ghi trong main.tex
        if p.stem in kt: continue
        m = re.search(r'\\includegraphics\[[^\]]*width=([\d.]+)pt[^\]]*\]\{(?:media/)?fig/%s\.' % p.stem, mt)
        if m:
            from PIL import Image
            W, H = Image.open(p).size; w = float(m.group(1)); kt[p.stem] = dict(rong_pt=w, cao_pt=round(w * H / W, 1), px=[W, H], meo=1.0, nguon='main.tex')
    return kt


def khung_in(kt, f, W, H):
    """(pt/px) để hình vừa khung in của Word, GIỮ tỉ lệ ảnh gốc (Word kéo méo -> QA)"""
    k = kt.get(f)
    if not k: qa(f, 'không có cỡ in từ docx (chạy goi_y --docx) -> dùng 0,75 pt/px'); return 0.75
    if abs(k['meo'] - 1) > 0.05: qa(f, f"Word kéo méo ảnh gốc (tỉ lệ rộng/cao lệch {k['meo']:.2f} lần) -> giữ tỉ lệ đúng, thu vừa khung in Word")
    return min(k['rong_pt'] / W, k['cao_pt'] / H)


HEAD = r'\\textbf\{(?:Câu|Bài|Ví~dụ|Ví dụ)[~ ]*\d+'          # [12c] tiêu đề câu trong main.tex THÔ (onepass --scan, chưa bọc \begin{ex})


def khoi_cau(tex):
    r"""[(mã, đầu, cuối)] các câu: \begin{ex}{ID}…\end{ex}; main.tex thô -> theo tiêu đề "Câu N." (mã = PHẦN#.Câu N)"""
    ks = [(m.group(1), m.start(), m.end()) for m in re.finditer(r'\\begin\{ex\}\{([^}]*)\}.*?\\end\{ex\}', tex, re.S)]
    if ks: return ks
    hs = [(m.start(), re.sub(r'\\textbf\{|~', ' ', m.group(0)).strip()) for m in re.finditer(HEAD, tex)]; phan = [m.start() for m in re.finditer(r'PHẦN', tex)]
    return [(f'P{sum(1 for q in phan if q < a_)}.{t}', a_, hs[i + 1][0] if i + 1 < len(hs) else len(tex)) for i, (a_, t) in enumerate(hs)]


def de_bai(pkg):
    """{FIG: (mã câu, đáp án, đoạn đề)} đọc từ main.tex (đã bọc record, hoặc thô khi --scan)"""
    tex = (pkg / 'main.tex').read_text(encoding='utf-8'); out = {}
    for ma, a_, b_ in khoi_cau(tex):
        b = tex[a_:b_]; a = re.search(r'%\[answer: ([^\]]*)\]', b)
        de = re.split(r'\\begin\{loigiai\}|\\textbf\{Lời[~ ]?giả', b)[0]
        de = re.sub(r'%\[[^\n]*\n', '', re.sub(r'^\\begin\{ex\}\{[^}]*\}|\\end\{ex\}', '', de)); de = re.sub(r'\s+', ' ', re.sub(r'\\input\{[^}]*\}|\\includegraphics(\[[^\]]*\])?\{[^}]*\}|\{\\centering|\\par\}|~', ' ', de)).strip()
        for f in set(re.findall(r'fig/(FIG\d+)', b)): out[f] = (ma, a.group(1) if a else None, de)
    return out


def so_dap_an(f, ten, v, de):
    a = (de.get(f) or (0, None, 0))[1]
    try: s = float(str(a).replace(',', '.'))
    except (TypeError, ValueError): print(f'  {ten} = {v:.4g}'); return
    ok = abs(v - s) <= 0.006 * abs(s) or round(v) == s
    print(f'  {ten} = {v:.4g}' + (f' — KHỚP đáp án {a}' if ok else f' (đáp án câu: {a}; không so trực tiếp được)'))


# ---------------------------------------------------------------- TikZ + đặt nhãn tự động
def _trong(c, pg):
    k = False
    for (x1, y1), (x2, y2) in zip(pg, pg[1:] + pg[:1]):
        if (y1 > c[1]) != (y2 > c[1]) and c[0] < x1 + (c[1] - y1) * (x2 - x1) / (y2 - y1): k = not k
    return k


class Ve:
    def __init__(s, f, ghi_chu):
        s.f, s.gc, s.B, s.L, s.N, s.obs, s.box, s.soc, s.co, s.tag = f, ghi_chu, [], [], [], [], [], [], 9.0, []
        s.chat = False                                                    # [25b] True (mẫu oxyz): đặt nhãn cùng ngưỡng nhancheck, thêm hướng/khoảng cách; mẫu cũ giữ nguyên hành vi
        s.neo = []                                                        # [12f] điểm neo của MỌI nhãn (đỉnh, chấm): nhãn không được gần điểm neo khác hơn điểm của mình (tránh đọc nhầm B'/h, D/O)
    @staticmethod
    def p(q): return f'({q[0]:.3f},{q[1]:.3f})'
    def pl(s, pts): return ' -- '.join(s.p(q) for q in pts)
    def can(s, pts, d=0.04, the=None):
        """ghi nét làm vật cản cho nhãn (điểm mẫu cách nhau d cm); the = tên đường (để nhãn công thức tránh xa đường KHÁC)"""
        for a, b in zip(pts[:-1], pts[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / d)); s.obs += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]; s.tag += [the] * (n + 1)
    def net(s, pts, kieu='mdb canh', can=True, them='', the=None):
        if len(pts) < 2: return
        s.L.append(f'\\draw[{kieu}{them}] {s.pl(pts)};')
        if can: s.can(pts, the=the)
    def xa_khac(s, bx, the):
        """khoảng cách (cm) từ hộp nhãn tới nét KHÔNG thuộc đường `the` và tới các nhãn đã đặt"""
        O = np.array([o for o, t in zip(s.obs, s.tag) if t != the]) if s.obs else np.zeros((0, 2)); x0, x1, y0, y1 = bx
        kh = float(np.hypot(np.maximum(np.maximum(x0 - O[:, 0], O[:, 0] - x1), 0), np.maximum(np.maximum(y0 - O[:, 1], O[:, 1] - y1), 0)).min()) if len(O) else 9.0
        for b in s.box: kh = min(kh, max(x0 - b[1], b[0] - x1, y0 - b[3], b[2] - y1))
        return kh
    def thu(s, q, txt, uu, co, xa):
        """thử lần lượt hướng × khoảng cách quanh điểm neo q -> (độ hở cm, tâm, hộp) của chỗ đầu tiên không đè nét/nhãn, hoặc chỗ thoáng nhất"""
        t = re.sub(r'\\[a-zA-Z]+|[${}^_\\!,\s]', '', txt.replace('\\pi', 'n')); n = (len(t) + 1.6 * len(re.findall(r'[=+\-<>]', t)) if len(t) > 3 else len(t)) or 1
        if s.chat: n += 0.4 * len(re.findall(r'[MWNQOGDHUVmw]', t))       # [25b] chữ rộng (M, W, N…): ước lượng hẹp làm nhãn chạm nét bên cạnh
        w, h = (0.52 * n + 0.25) * co / PT, (1.9 if '\\frac' in txt else 0.95) * co / PT
        D = {'below': (0, -1), 'above': (0, 1), 'left': (-1, 0), 'right': (1, 0), 'below left': (-1, -1), 'below right': (1, -1), 'above left': (-1, 1), 'above right': (1, 1)}
        for g in range(0, 360, 15):                                     # [25b] 24 hướng lệch: khe giữa các nét hội tụ (chỗ 4 nét gặp nhau) thường không nằm đúng 8 hướng chuẩn
            if g % 45 and s.chat: D[f'_g{g}'] = (math.cos(math.radians(g)) * 1.15, math.sin(math.radians(g)) * 1.15)
        O = np.array(s.obs) if s.obs else np.zeros((0, 2)); best = None; dat = (max(1.0, 0.32 * co) if s.chat else 1.0) / PT
        if not s.chat and tuple(xa) == (2.5, 4.0, 5.5, 8.0, 11.0): xa = (2.5, 5.0, 8.0)   # mẫu cũ: dải khoảng cách mặc định như trước 25b
        for d in xa:
            for u in list(uu) + ([k for k in D if k.startswith('_g')] if len(uu) > 1 else []):
                if best is not None and best[0] >= dat: break
                dx, dy = D[u]; c = (q[0] + dx * (w / 2 + d / PT), q[1] + dy * (h / 2 + d / PT))
                x0, x1, y0, y1 = c[0] - w / 2, c[0] + w / 2, c[1] - h / 2, c[1] + h / 2
                gx = np.maximum(np.maximum(x0 - O[:, 0], O[:, 0] - x1), 0); gy = np.maximum(np.maximum(y0 - O[:, 1], O[:, 1] - y1), 0)
                kh = float(np.hypot(gx, gy).min()) if len(O) else 9.0
                for b in s.box: kh = min(kh, max(x0 - b[1], b[0] - x1, y0 - b[3], b[2] - y1) + 0.8 / PT)   # hai nhãn chỉ cần không chồng nhau
                do = math.hypot(max(x0 - q[0], 0, q[0] - x1), max(y0 - q[1], 0, q[1] - y1))
                for p_ in s.neo:
                    if math.hypot(p_[0] - q[0], p_[1] - q[1]) < 1e-6: continue
                    gd = math.hypot(max(x0 - p_[0], 0, p_[0] - x1), max(y0 - p_[1], 0, p_[1] - y1))
                    kh = min(kh, gd - 1.6 * do - 1.0 / PT)                  # nhãn phải gần điểm của mình rõ hơn điểm khác
                if best is None or kh > best[0] + 1e-9: best = (kh, c, (x0, x1, y0, y1))
                if kh >= dat: break                                        # [25b] cùng ngưỡng nhancheck (hở ≥ 30% chiều cao chữ): trước chỉ 1 pt -> máy tự đặt rồi tự chặn
            if best is not None and best[0] >= dat: break
        return best
    def nhan(s, q, txt, uu=('below', 'below right', 'below left', 'above', 'above right', 'above left', 'right', 'left'), co=None, xa=(2.5, 4.0, 5.5, 8.0, 11.0), bat=False, nen_trang=False):
        """đặt nhãn quanh điểm neo q; hết chỗ -> chỗ thoáng nhất + QA; nhãn rơi vào miền gạch sọc -> nền trắng (G19)"""
        co = co or s.co; kh, c, bx = s.thu(q, txt, uu, co, xa)
        if kh < (0.32 * co if s.chat else 0.6) / PT and not bat: qa(s.f, f'nhãn {txt} không còn chỗ trống quanh điểm neo (hở {kh * PT:.1f} pt) — xem ảnh so sánh')
        s.box.append(bx); fs = f'font=\\fontsize{{{co:.1f}}}{{{co * 1.2:.1f}}}\\selectfont,' if abs(co - 9.0) > 0.05 else ''
        nen = ('fill=white,inner sep=2.5pt' if nen_trang else   # [24e] khai `nen: true`: nền trắng, hở ≥ 30% cỡ chữ như nhancheck đòi
               'fill=white,inner sep=1pt' if any(_trong(c, pg) for pg in s.soc) else 'inner sep=0pt')
        s.N.append(f'\\node[{fs}{nen}] at {s.p(c)} {{{txt}}};')
    def tex(s):
        return f'% {s.f} | dựng theo ĐỀ (dung.py, QUY_TAC G20) | {s.gc}\n\\begin{{tikzpicture}}[mdb,x=1cm,y=1cm]\n' + '\n'.join(s.B + s.L + s.N) + '\n\\end{tikzpicture}%\n'


# ---------------------------------------------------------------- mẫu do_thi
def _chay_dai(m):
    """hàng có đoạn mực liền dài nhất -> (chỉ số hàng, đầu, cuối)"""
    best = (0, 0, 0, 0)
    for i, r in enumerate(m):
        d = np.diff(np.concatenate([[0], r.astype(np.int8), [0]])); a = np.nonzero(d == 1)[0]; b = np.nonzero(d == -1)[0]
        if len(a):
            k = int(np.argmax(b - a))
            if b[k] - a[k] > best[0]: best = (int(b[k] - a[k]), i, int(a[k]), int(b[k]))
    return best


def khop_truc(a, fs, v):
    """gốc O (px), đơn vị (px) mỗi trục: trục = nét xám/đen thẳng dài nhất; đơn vị = giá trị làm ĐƯỜNG CỦA ĐỀ trùng mực gốc nhiều nhất"""
    import cv2
    H, W = a.shape[:2]; mn = a.min(axis=2).astype(int); mx = a.max(axis=2).astype(int)
    tr = ((mx - mn < 45) & (mx < 150)).astype(np.uint8); ink = (mn < 170).astype(np.uint8)
    lien = tr | (ink & (mx - mn >= 45)).astype(np.uint8)                 # chấm/đường MÀU cắt ngang trục không làm đứt trục
    lx, oy, xa, xb = _chay_dai(lien); ly, ox, ya, yb = _chay_dai(lien.T)
    if v.get('goc_px'): ox, oy = v['goc_px']
    elif lx < 0.4 * W or ly < 0.3 * H: return None
    day = cv2.blur(ink.astype(np.float32), (15, 15)); it = (ink & (day < 0.33)).astype(np.uint8)      # bỏ vùng gạch dày (không dùng để khớp)
    it[max(0, oy - 2):oy + 3, :] = 0; it[:, max(0, ox - 2):ox + 3] = 0                                # bỏ chính hai trục
    dt = cv2.distanceTransform(1 - it, cv2.DIST_L2, 3); px = np.arange(0, W, 2.0)
    def diem(ux, uy, tach=False):
        out = []
        for f in fs:
            y = np.array([f((p - ox) / ux) for p in px]); py = oy - uy * y; ok = np.isfinite(py) & (py >= 0) & (py <= H - 1)
            iy, ix = np.round(py[ok]).astype(int), px[ok].astype(int)
            if tach:                                                     # báo cáo: chỉ tính điểm ngoài vùng gạch dày và ngoài hai trục
                g = (day[iy, ix] < 0.33) & (abs(iy - oy) > 3) & (abs(ix - ox) > 3); iy, ix = iy[g], ix[g]
            out.append((float((dt[iy, ix] <= 2.5).sum()), len(iy)))
        return out if tach else sum(h for h, _ in out) / (len(px) * len(fs))
    if v.get('don_vi_px'): ux, uy = v['don_vi_px']
    else:
        us = np.geomspace(max(6, W / 40), max(W, H) / 1.2, 56); best = (-1, 0, 0)
        for ux in us:
            ys = [np.array([f((p - ox) / ux) for p in px]) for f in fs]
            for uy in us:
                sc = 0.0
                for y in ys:
                    py = oy - uy * y; ok = np.isfinite(py) & (py >= 0) & (py <= H - 1)
                    sc += float((dt[np.round(py[ok]).astype(int), px[ok].astype(int)] <= 2.0).sum())
                if sc > best[0]: best = (sc, ux, uy)
        _, ux, uy = best
        for buoc in (0.03, 0.008, 0.002):                               # tinh chỉnh quanh nghiệm thô
            c = [(diem(ux * (1 + i * buoc), uy * (1 + j * buoc)), ux * (1 + i * buoc), uy * (1 + j * buoc)) for i in range(-4, 5) for j in range(-4, 5)]
            _, ux, uy = max(c)
        if abs(ux / uy - 1) < 0.04 and diem((ux + uy) / 2, (ux + uy) / 2) >= 0.97 * diem(ux, uy): ux = uy = (ux + uy) / 2    # hai trục cùng đơn vị
    kv = []                                                              # [12b] khoảng x mà mỗi đường THỰC SỰ được vẽ trên gốc (hàm chỉ cho trên một đoạn)
    for f in fs:
        y = np.array([f((p - ox) / ux) for p in px]); py = oy - uy * y; ok = np.isfinite(py) & (py >= 0) & (py <= H - 1)
        hit = np.zeros(len(px), bool); hit[ok] = dt[np.round(py[ok]).astype(int), px[ok].astype(int)] <= 2.5
        ii = np.nonzero(hit)[0]; kv.append(None)
        if len(ii) > 8:
            a_, b_ = ii[0], ii[-1]; trong_ = ok[a_:b_ + 1]; ngoai = int(ok[:a_].sum() + ok[b_ + 1:].sum())
            if hit[a_:b_ + 1][trong_].mean() >= 0.85 and ngoai >= 6: kv[-1] = ((px[a_] - ox) / ux, (px[b_] - ox) / ux)
    return dict(O=(float(ox), float(oy)), u=(float(ux), float(uy)), truc=((xa, xb), (ya, yb)), khop=diem(ux, uy, True), ink=ink, kv=kv)


def do_gach(a, poly_px):
    """kiểu tô của miền trên ảnh gốc: ('soc', góc ảnh (độ, y xuống), bước px) | ('xam', mức, 0) | (None, 0, 0)"""
    import cv2
    m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(np.array(poly_px)).astype(np.int32)], 1)
    m = cv2.erode(m, np.ones((5, 5), np.uint8))
    if m.sum() < 60: return (None, 0, 0, 0)
    g = a.min(axis=2); dk = (g < 150) & (m > 0); ti = dk.sum() / m.sum(); ys, xs = np.nonzero(dk)
    if ti < 0.08:
        L = float(np.median(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)[m > 0])); return ('xam', L, 0, 0) if L < 246 else (None, 0, 0, 0)
    best = (-1, 0, None)
    for ang in np.arange(0, 180, 1.0):
        t = math.radians(ang); pr = -xs * math.sin(t) + ys * math.cos(t); hgm = np.bincount(np.round(pr - pr.min()).astype(int)).astype(float)
        if hgm.var() / (hgm.mean() + 1e-9) > best[0]: best = (hgm.var() / (hgm.mean() + 1e-9), ang, hgm)
    hgm = best[2] - best[2].mean(); F = np.abs(np.fft.rfft(hgm, 4 * len(hgm))); F[:8] = 0; k = int(np.argmax(F))
    return ('soc', float(best[1]), float(4 * len(hgm) / max(k, 1)), float(ti))


def mau_do_thi(pkg, f, v, kt, de):
    a = anh(goc_png(pkg, f)); H, W = a.shape[:2]; fns = {}
    for k, e in (v.get('ham') or {}).items(): fns[k] = ham(e, fns)
    if not fns: die(f'{f}: do_thi cần `ham: {{f: "biểu thức theo x"}}`')
    kh = khop_truc(a, list(fns.values()), v); U = khung_in(kt, f, W, H) / PT          # cm / px
    toa = lambda d: tuple(muc_so(f, {'tai': t, 'nhan': ''})[0] for t in d)      # [29a] tọa độ nhận cả "pi/2"
    diem = [toa(d) for d in v.get('diem', [])]; v = dict(v, giong=[dict(g, tai=toa(g['tai'])) for g in v.get('giong') or []], doan=[dict(s, tu=toa(s['tu']), den=toa(s['den'])) for s in v.get('doan') or []])
    sx, sy = ([muc_so(f, s) for s in v.get(k) or []] for k in ('so_x', 'so_y'))
    mien = v.get('mien') or []; mien = [mien] if isinstance(mien, dict) else mien
    if kh:
        (ox, oy), (ux, uy) = kh['O'], kh['u']; (xa, xb), (ya, yb) = kh['truc']; print(f'  máy đo gốc: O = ({ox:.0f}; {oy:.0f}) px, đơn vị = ({ux:.1f}; {uy:.1f}) px')
        for (k, _), (hit, n) in zip(fns.items(), kh['khop']):
            tl = hit / max(n, 1); print(f'  khớp ĐỀ–GỐC đường {k}: {tl:.0%} điểm của đề nằm trên nét gốc')
            if tl < 0.6:
                qa(f, f'GỐC KHÁC ĐỀ: đường {k} của đề chỉ trùng {tl:.0%} nét gốc (gốc vẽ phác/sai tỉ lệ) — đã vẽ ĐÚNG ĐỀ')
                kh['kv'][list(fns).index(k)] = None                          # [12c] không cắt khoảng vẽ theo nét gốc khi gốc khác đề
        if all(h / max(n, 1) < 0.6 for h, n in kh['khop']) and not v.get('don_vi_px') and not 0.5 <= ux / uy <= 2:
            ux = uy = math.sqrt(ux * uy); kh['u'] = (ux, uy); print(f'  gốc khác đề: đơn vị đo được vô nghĩa -> hai trục cùng đơn vị {ux:.1f} px (khai `don_vi_px` nếu cần)')
        x0, x1, y0, y1 = (xa - ox) / ux, (xb - ox) / ux, (oy - yb) / uy, (oy - ya) / uy
    else:
        qa(f, 'không tìm thấy hệ trục trên gốc -> khung nhìn theo nội dung khai báo (khai `goc_px`, `don_vi_px` nếu cần bố cục như gốc)')
        xs = [d[0] for d in diem] + [x for m in mien for x in m['x']] or [-1, 1]; x0, x1 = min(xs) - 1, max(xs) + 1
        ys = [fn(x) for fn in fns.values() for x in np.linspace(x0, x1, 60)]; ys = [y for y in ys if math.isfinite(y)]; y0, y1 = min(ys + [0]) - 0.5, max(ys + [0]) + 0.5
        ux = uy = W / (x1 - x0); ox, oy = -x0 * ux, y1 * uy
    # [12b] đường của đề chạm Ox / hết miền xác định ngay ngoài mép khung (trục gốc vẽ ngắn hơn) -> nới khung để đường CHẠM trục, không treo lơ lửng
    mg = 0.08 * (x1 - x0); pad = 0.03 * (x1 - x0)
    for fn in fns.values():
        for lo, hi, ben in ((x0 - mg, x0, 0), (x1, x1 + mg, 1)):
            xs_ = np.linspace(lo, hi, 60); ys_ = [fn(t) for t in xs_]
            for t1_, t2_, a_, b_ in zip(xs_[:-1], xs_[1:], ys_[:-1], ys_[1:]):
                if math.isfinite(a_) != math.isfinite(b_) or (math.isfinite(a_) and math.isfinite(b_) and a_ * b_ <= 0 and abs(a_ - b_) < 0.5 * (y1 - y0)):
                    if ben == 0: x0 = min(x0, t1_ - pad)
                    else: x1 = max(x1, t2_ + pad)
    if v.get('khung'): x0, x1 = v['khung']['x']; y0, y1 = v['khung']['y']
    for m in mien:                                                       # khung phải chứa trọn miền (đề cao hơn hình phác của gốc)
        for x in np.linspace(m['x'][0], m['x'][1], 80):
            for e in (m.get('tren', 0), m.get('duoi', 0)):
                y = ham(e, fns)(x)
                if math.isfinite(y): y0, y1 = min(y0, y - 0.25), max(y1, y + 0.45)
    k = kt.get(f)
    if k: U = min(k['rong_pt'] / ((x1 - x0) * ux), k['cao_pt'] / ((y1 - y0) * uy)) / PT        # khung nhìn (đã nới theo đề) vừa khung in Word
    Ux, Uy = ux * U, uy * U; P = lambda x, y: (x * Ux, y * Uy); V = Ve(f, f'do_thi; O=({ox:.0f};{oy:.0f}) px, đơn vị=({ux:.1f};{uy:.1f}) px')
    xs_them = sorted({d[0] for d in diem} | {x for m in mien for x in m['x']})
    def duong(fn, a_, b_, n=240):
        xs = sorted(set(np.linspace(a_, b_, n)) | {x for x in xs_them if a_ <= x <= b_}); runs, cur = [], []
        ok = lambda x: math.isfinite(fn(x)) and y0 - 1e-9 <= fn(x) <= y1 + 1e-9
        def bien(a1, b1):                                                # a1 vẽ được, b1 không: chia đôi tìm mép (miền xác định / mép khung)
            for _ in range(40):
                m_ = (a1 + b1) / 2; a1, b1 = (m_, b1) if ok(m_) else (a1, m_)
            return a1
        tr = None
        for x in xs:
            if ok(x):
                if not cur and tr is not None:                           # vào miền vẽ được: thêm điểm dày dần về mép (tiếp tuyến đứng không gãy)
                    xb_ = bien(x, tr); cur += [P(t_, fn(t_)) for t_ in (xb_ + (x - xb_) * 2.0 ** -k_ for k_ in range(10, 0, -1)) if ok(t_)]
                cur.append(P(x, fn(x)))
            else:
                if cur: xb_ = bien(tr, x); cur += [P(t_, fn(t_)) for t_ in (xb_ + (tr - xb_) * 2.0 ** -k_ for k_ in range(1, 11)) if ok(t_)]
                if len(cur) > 1: runs.append(cur)
                cur = []
            tr = x
        runs = runs + ([cur] if len(cur) > 1 else []); inv = lambda q: q[0] / Ux
        def min_(run, sau=0):                                            # [12b] chỗ cong gắt (tiếp tuyến gần đứng): chèn điểm giữa tới khi gãy < 6°
            out = [run[0]]; doi = False
            for a_, b_, c_ in zip(run[:-2], run[1:-1], run[2:]):
                g_ = abs(math.atan2(c_[1] - b_[1], c_[0] - b_[0]) - math.atan2(b_[1] - a_[1], b_[0] - a_[0])); g_ = min(g_, 2 * math.pi - g_)
                if g_ > 0.105 and sau < 7:
                    for u_, w_ in ((a_, b_), (b_, c_)):
                        xm = (inv(u_) + inv(w_)) / 2
                        if ok(xm) and out[-1] != P(xm, fn(xm)) and abs(inv(u_) - inv(w_)) > 1e-9:
                            if u_ is b_: out.append(b_)
                            out.append(P(xm, fn(xm))); doi = True
                    if out[-1] != b_ and b_ not in out[-3:]: out.append(b_)
                else: out.append(b_)
            out.append(run[-1]); out = sorted(set(out), key=lambda q: q[0]) if all(q2[0] > q1[0] for q1, q2 in zip(run[:-1], run[1:])) else out
            return min_(out, sau + 1) if doi else out
        return [min_(r_) for r_ in runs]
    if v.get('luoi'):
        b = float(v['luoi'])
        for x in np.arange(math.ceil(x0 / b) * b, x1 + 1e-9, b): V.B.append(f'\\draw[black!22,line width=0.25pt] {V.p(P(x, y0))} -- {V.p(P(x, y1))};')
        for y in np.arange(math.ceil(y0 / b) * b, y1 + 1e-9, b): V.B.append(f'\\draw[black!22,line width=0.25pt] {V.p(P(x0, y))} -- {V.p(P(x1, y))};')
    for m in mien:                                                       # miền tô: kiểu/góc/bước ĐO TRÊN GỐC
        ft, fd = ham(m.get('tren', 0), fns), ham(m.get('duoi', 0), fns); xa_, xb_ = m['x']
        xs = sorted(set(np.linspace(xa_, xb_, 200)) | {x for x in xs_them if xa_ <= x <= xb_})
        poly = [(x, ft(x)) for x in xs] + [(x, fd(x)) for x in reversed(xs)]; S = float(np.trapezoid([abs(ft(x) - fd(x)) for x in xs], xs))
        so_dap_an(f, 'diện tích miền tô', S, de)
        kieu, g1, g2, g3 = (m['kieu'], m.get('goc', 45), m.get('buoc_px', 6), 0.25) if m.get('kieu') else do_gach(a, [(ox + x * ux, oy - y * uy) for x, y in poly]) if kh else ('xam', 0, 0, 0)
        cm = [P(*q) for q in poly]
        if kieu == 'soc':
            t = math.radians(g1); dx, dy = math.cos(t), -math.sin(t); nx, ny = -dy, dx; d = g2 * U
            cx = sum(q[0] for q in cm) / len(cm); cy = sum(q[1] for q in cm) / len(cm); R = max(math.hypot(q[0] - cx, q[1] - cy) for q in cm) + 0.1
            seg = ''.join(f'\\draw {V.p((cx + nx * k * d - dx * R, cy + ny * k * d - dy * R))} -- {V.p((cx + nx * k * d + dx * R, cy + ny * k * d + dy * R))};' for k in range(-int(R / d) - 1, int(R / d) + 2))
            V.B.append(f'\\begin{{scope}}[line width={max(0.3, min(0.8, g3 * d * PT)):.2f}pt,black!85]\\clip {V.pl(cm)} -- cycle;{seg}\\end{{scope}}')
            V.soc.append(cm); print(f'  miền tô: gạch sọc đo trên gốc — góc {g1:.0f}°, bước {g2:.1f} px')
        elif kieu == 'xam': V.B.append(f'\\fill[mdb xam] {V.pl(cm)} -- cycle;')
        else: qa(f, 'khai `mien` nhưng hình gốc KHÔNG tô miền đó -> máy không vẽ miền (xóa dòng `mien`, hoặc khai thêm `kieu: soc|xam` trong `mien` nếu chắc chắn cần tô)'); continue
        for x in (xa_, xb_):                                             # biên đứng của miền (hai đường không gặp nhau tại cận)
            if abs(ft(x) - fd(x)) > 1e-6 and abs(x) > 1e-9: V.net([P(x, fd(x)), P(x, ft(x))], 'mdb canh')
    ve = v.get('ve') or [{'ham': k} for k in fns]; kv = dict(zip(fns, kh['kv'])) if kh else {}; moc = sorted(xs_them + [0.0])
    for it in ve:
        it = {'ham': it} if isinstance(it, str) else it; r = it.get('x')
        if not r and kv.get(it['ham']):                                  # không khai khoảng: lấy khoảng nét gốc, bắt vào mốc đã khai gần nhất (điểm, cận miền, 0)
            r = [min(moc, key=lambda t: abs(t - e)) if moc and min(abs(t - e) for t in moc) < 0.25 else e for e in kv[it['ham']]]
            print(f"  đường {it['ham']}: gốc chỉ vẽ trên [{r[0]:.3g}; {r[1]:.3g}] -> vẽ đúng khoảng đó (khai `ve` nếu muốn khác)")
        r = r or (x0, x1)
        for run in duong(fns[it['ham']], max(r[0], x0), min(r[1], x1)): V.net(run, 'mdb dothi', the=it['ham'])
    for s in v.get('doan', []): V.net([P(*s['tu']), P(*s['den'])], 'mdb ' + s.get('kieu', 'canh'))
    for g in v.get('giong', []):
        x, y = g['tai']; t = g.get('truc', 'xy')
        if 'x' in t and abs(y) > 1e-9: V.net([P(x, 0), P(x, y)], 'mdb phu')
        if 'y' in t and abs(x) > 1e-9: V.net([P(0, y), P(x, y)], 'mdb phu')
    # kiểm: mọi điểm chấm / điểm gióng phải thuộc một đường của đề hoặc một trục
    for (x, y) in diem + [tuple(g['tai']) for g in v.get('giong', [])]:
        if not (abs(y) < 1e-9 or abs(x) < 1e-9 or any(abs(fn(x) - y) < 1e-6 * max(1, abs(y)) for fn in fns.values())):
            die(f'{f}: điểm ({x:g}; {y:g}) KHÔNG thuộc đường nào của đề ({", ".join(f"{k}({x:g})={fn(x):.4g}" for k, fn in fns.items())}) — sửa `diem`/`giong`/`ham`')
    tr = v.get('truc', ['$x$', '$y$']); mt = 'mdb truc'; V.co = 9.0 if min(Ux, Uy) >= 0.55 else 7.5
    duoi = {g['tai'][0] for g in v.get('giong', []) if g['tai'][1] < 0}; trai = {g['tai'][1] for g in v.get('giong', []) if g['tai'][0] < 0}
    V.net([P(x0, 0), P(x1, 0)], mt); V.net([P(0, y0), P(0, y1)], mt)
    for d in diem: V.L.append(f'\\fill[mdb diem] {V.p(P(*d))} circle (1.5pt);'); V.can([P(d[0] - 0.01, d[1]), P(d[0] + 0.01, d[1])])
    if tr[0]: V.nhan(P(x1, 0), tr[0], ('below left', 'above left'), xa=(3.5, 6))
    if tr[1]: V.nhan(P(0, y1), tr[1], ('below left', 'below right'), xa=(3.5, 6))
    if v.get('goc', '$O$'): V.nhan(P(0, 0), v.get('goc', '$O$'), ('below left', 'below right', 'above left'))
    BX = ('below', 'below right', 'below left'); AX = ('above', 'above right', 'above left')
    for x, t_ in sx: V.nhan(P(x, 0), t_, ('above right', 'above left', 'above') + BX if x in duoi else BX + AX)
    LY = ('left', 'above left', 'below left'); RY = ('right', 'above right', 'below right')
    for y, t_ in sy: V.nhan(P(0, y), t_, RY + LY if y in trai else LY + RY)
    for k, txt in (v.get('nhan_ham') or {}).items():                    # nhãn công thức: máy chọn chỗ thoáng nhất dọc đường
        pts = [q for run in duong(fns[k], x0, x1, 60) for q in run]; best = None
        for q in pts[2:-2:2]:
            for u in ('right', 'left', 'above right', 'above left', 'below right', 'below left'):
                kh_, c, bx = V.thu(q, txt, (u,), 8.0, (4.0,))
                if kh_ < 1.0 / PT or not (x0 * Ux < bx[0] and bx[1] < x1 * Ux and y0 * Uy < bx[2] and bx[3] < y1 * Uy): continue
                kh_ = V.xa_khac(bx, k)                                       # nhãn sát đường của nó, XA đường khác nhất (không gây nhầm đường nào)
                if best is None or kh_ > best[0]: best = (kh_, q, u)
        if best: V.nhan(best[1], txt, (best[2],), co=8.0, xa=(4.0,))
    return V.tex()


# ---------------------------------------------------------------- mẫu khoi_td (đáy elip, thiết diện vuông góc Ox) — nét đen trắng từ MÔ HÌNH
def mau_khoi_td(pkg, f, v, kt, de):
    import cv2, khoi_td as KT
    png = goc_png(pkg, f); a = anh(png); H, W = a.shape[:2]; M = KT.MoHinh(v['a'], v['b'], v.get('td', 'deu')); cfg = pathlib.Path(os.environ['MATHDB_CFG'])
    key = hashlib.sha1((json.dumps({k: v.get(k) for k in ('a', 'b', 'td')}, sort_keys=True) + str(png.stat().st_size)).encode()).hexdigest()[:12]
    dp = cfg / 'dung_do' / f'{f}.yaml'; cu = cfg / 'do' / f'{f}.yaml'; kq = None
    for p in (dp, cu):
        if p.exists():
            o = yaml.safe_load(p.read_text(encoding='utf-8'))
            if p == cu or o.get('key') == key: kq = o['kq']; break
    if not kq:                                                           # [12b] bóng vật đối xứng -> nhiều phép chiếu cùng bóng: chọn nghiệm có TRỤC trùng nét trục gốc ngoài vật
        print('  khớp phép chiếu vào gốc (lần đầu, 1–2 phút) …'); mk = KT.mat_na(a); g_ = a.min(axis=2)
        ng = cv2.dilate(((g_ < 150) & (cv2.dilate(mk, np.ones((7, 7), np.uint8)) == 0)).astype(np.uint8), np.ones((3, 3), np.uint8))
        def truc_ngoai(k_):
            th_ = np.array(k_['th'], float); n_ = 0.0
            for i_ in (2, 4):
                e_ = th_[i_:i_ + 2]; L_ = 0.75 * max(a.shape[:2]) / (np.hypot(*e_) + 1e-9); best_ = 0
                for sg_ in (1, -1):
                    P_ = th_[0:2] + sg_ * np.linspace(0, L_, 240)[:, None] * e_; xi = np.round(P_[:, 0]).astype(int); yi = np.round(P_[:, 1]).astype(int)
                    ok_ = (xi >= 0) & (xi < a.shape[1]) & (yi >= 0) & (yi < a.shape[0]); best_ = max(best_, int(ng[yi[ok_], xi[ok_]].sum()))
                n_ += min(best_, 40) / 40
            return n_ / 2
        ung = [KT.khop(a, M, seed=sd) for sd in (0, 1, 2)]; im_ = max(u_['iou'] for u_ in ung)
        kq = max((u_ for u_ in ung if u_['iou'] >= im_ - 0.02), key=lambda u_: truc_ngoai(u_) + u_['iou'])
        print('  ' + ' · '.join(f"hạt {i_}: bóng {u_['iou']:.0%}, trục {truc_ngoai(u_):.0%}" for i_, u_ in enumerate(ung)))
    if 'td' not in kq: kq['td'] = [list(t) for t in KT.tim_td(a, M, np.array(kq['th'], float))] if not kq['luoi'] else []
    dp.parent.mkdir(exist_ok=True); dp.write_text(yaml.safe_dump({'key': key, 'kq': json.loads(json.dumps(kq))}, allow_unicode=True, sort_keys=False), encoding='utf-8')
    print(f'  khớp ĐỀ–GỐC: bóng mô hình (đáy elip {M.a:g}×{M.b:g}, thiết diện {v.get("td", "deu")}) trùng bóng gốc {kq["iou"]:.0%}')
    if kq['iou'] < 0.9: qa(f, f'GỐC KHÁC ĐỀ: bóng mô hình theo đề chỉ trùng {kq["iou"]:.0%} bóng gốc — đã vẽ ĐÚNG ĐỀ, bố cục gần gốc nhất')
    Vt = float(sum(M.kh * M.Y(x) ** 2 for x in np.linspace(-M.a, M.a, 4001)) * 2 * M.a / 4000); so_dap_an(f, 'thể tích theo đề', Vt, de)
    th = np.array(kq['th'], float); U = khung_in(kt, f, W, H) / PT; V = Ve(f, f'khoi_td a={M.a:g} b={M.b:g}; phép chiếu khớp gốc {kq["iou"]:.0%}')
    C = lambda P3: [(float(q[0]) * U, -float(q[1]) * U) for q in KT.chieu(th, P3)]; c1 = lambda p3: C([p3])[0]
    S = 4; mm = KT.mat_mh(M, th, (H * S, W * S), 96, S); cs, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); ct = max(cs, key=cv2.contourArea)
    vien = [(float(q[0][0]) / S * U, -float(q[0][1]) / S * U) for q in cv2.approxPolyDP(ct, 0.9, True)]
    tren_vien = lambda p3: abs(cv2.pointPolygonTest(ct, tuple(float(t) * S for t in KT.chieu(th, [p3])[0]), True)) < 1.6 * S
    trong = lambda q2: cv2.pointPolygonTest(ct, (float(q2[0]) * S, float(q2[1]) * S), False) > 0
    vv = np.cross([th[2], th[4], th[6]], [th[3], th[5], th[7]]); vv = -vv if vv[2] < 0 else vv
    def thay(x, sg, u):                                                  # mặt bên phía sg tại (x, u) có quay về người nhìn không
        Y = M.Y(x); dY = -M.b ** 2 * x / (M.a ** 2 * max(Y, 1e-6)); N = np.cross([1, sg * dY * (1 - u), M.kh * dY * u], [0, -sg * Y, M.kh * Y])
        if N[1] * sg < 0 or (abs(N[1]) < 1e-12 and N[2] < 0): N = -N
        return float(N @ vv) > 0
    def chay(pts3, test):                                                # tách dãy điểm thành các đoạn liên tiếp theo test
        runs, cur, k0 = [], [], None
        for p in pts3:
            k = bool(test(p))
            if k != k0 and cur: runs.append((k0, cur + [p])); cur = []
            cur.append(p); k0 = k
        return runs + ([(k0, cur)] if len(cur) > 1 else [])
    V.B.append(f'\\fill[black!9] {V.pl(vien)} -- cycle;')
    tds = kq.get('td') or []
    if kq['luoi'] or v.get('luoi'):                                      # mặt có lưới: họ thiết diện + họ đường dọc trên mặt nhìn thấy
        for x in M.a * np.sin(np.linspace(-1.35, 1.35, 15)):
            for sg in (1, -1):
                for k, r in chay([M.pt(x, sg, u) for u in np.linspace(0, 1, 13)], lambda p, x=x, sg=sg: thay(x, sg, 0.5)):
                    if k: V.net(C(r), 'black!60,line width=0.3pt', can=False)
        for u in (0.25, 0.5, 0.75):
            for sg in (1, -1):
                xs = M.a * np.sin(np.linspace(-1.5, 1.5, 60))
                for k, r in chay([(x, sg, u) for x in xs], lambda t: thay(*t)):
                    if k: V.net(C([M.pt(*t) for t in r]), 'black!60,line width=0.3pt', can=False)
    for x, kieu, *_ in tds:
        B_, A_, C_ = M.tg(x)
        if kieu == 'to':
            V.B.append(f'\\fill[black!30] {V.pl(C([A_, B_, C_]))} -- cycle;')
            V.net(C([A_, B_]), 'mdb phu'); V.net(C([A_, C_]), 'mdb canh' if thay(x, -1, 0.5) else 'mdb phu'); V.net(C([B_, C_]), 'mdb canh' if thay(x, 1, 0.5) else 'mdb phu')
            for ten, p3 in zip(v.get('dinh', []), (A_, B_, C_)):
                g = (A_ + B_ + C_) / 3; q, qg = c1(p3), c1(g); d = np.array([q[0] - qg[0], q[1] - qg[1]]); d = d / (np.hypot(*d) + 1e-9)
                u = ('above' if d[1] > 0.35 else 'below' if d[1] < -0.35 else '') + (' right' if d[0] > 0.35 else ' left' if d[0] < -0.35 else '')
                V._dinh = getattr(V, '_dinh', []) + [(q, f'${ten}$', u.strip())]
        else: V.net(C([A_, B_, C_, A_]), 'mdb phu')
    day = [np.array([M.a * math.cos(t), M.b * math.sin(t), 0.0]) for t in np.linspace(0, 2 * math.pi, 181)]
    for k, r in chay(day, tren_vien):
        if not k: V.net(C(r), 'mdb phu')
    song = [np.array([x, 0.0, M.kh * M.Y(x)]) for x in M.a * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 121))]
    for k, r in chay(song, tren_vien):
        if not k and len(r) > 12: V.net(C(r), 'line width=0.4pt')
    V.net(vien + vien[:1], 'mdb canh')
    for nm, i in (('x', 2), ('y', 4)):                                   # trục: trong vật nét đứt, ngoài vật nét liền, mũi tên ở chiều dương
        t0, t1, mui = kq['truc'][nm]; e = th[i:i + 2]; ts = np.linspace(t0, t1, 200); pts = [th[0:2] + t * e for t in ts]; runs = chay(pts, trong)
        for j, (k, r) in enumerate(runs):
            cm = [(float(q[0]) * U, -float(q[1]) * U) for q in (r[0], r[-1])]
            V.net(cm, 'mdb phu' if k else ('mdb truc' if (j == len(runs) - 1 and mui) else 'mdb canh'))
        E = pts[-1]; n = np.array([-e[1], e[0]]) / np.hypot(*e); n = n if (n[1] > 0 if nm == 'x' else n[0] < 0) else -n
        V.nhan(((E[0] + n[0] * 0) * U, -(E[1]) * U), f'${nm}$', ('below left', 'below') if nm == 'x' else ('above left', 'left'), xa=(4, 7))
    for q, t, u in getattr(V, '_dinh', []): V.nhan(q, t, tuple(x for x in (u, 'right', 'above right', 'below right', 'left') if x), xa=(3, 6))
    if v.get('goc'): V.nhan(c1([0, 0, 0]), v['goc'], ('below left', 'below right', 'above left'), xa=(4, 7))
    if v.get('dau_mut'):
        so = lambda t: ('$%g$' % t).replace('.', '{,}')
        V.nhan(c1([-M.a, 0, 0]), so(-M.a), ('below left', 'left'), xa=(4, 7)); V.nhan(c1([M.a, 0, 0]), so(M.a), ('below right', 'below'), xa=(4, 7))
    return V.tex()


# ---------------------------------------------------------------- mẫu tron_xoay (trục đứng): bình hoa, thùng — biên dạng R(x) của ĐỀ
def mau_tron_xoay(pkg, f, v, kt, de):
    import cv2
    a = anh(goc_png(pkg, f)); H, W = a.shape[:2]; R = ham(v['R'], {}); t0, t1 = map(float, v['x']); k = float(v.get('nghieng', 0.17))
    ts = np.linspace(t0, t1, 161); rs = np.array([R(t) for t in ts])
    if not np.isfinite(rs).all() or rs.min() <= 0: die(f'{f}: R(x) phải dương trên [{t0:g}; {t1:g}] (min = {np.nanmin(rs):.3g}) — kiểm lại biểu thức `R`')
    so_dap_an(f, 'thể tích π∫R²dx theo đề', float(math.pi * np.trapezoid(rs ** 2, ts)), de)
    es = v.get('elip_sinh'); rmax = float(es['b']) if es else float(rs.max()); cao = (2 * float(es['a'])) if es else (t1 - t0) + k * (rs[0] + rs[-1])
    kk = kt.get(f); bw, bh = (kk['rong_pt'], kk['cao_pt']) if kk else (W * 0.75, H * 0.75)
    if not kk: qa(f, 'không có cỡ in từ docx -> dùng 0,75 pt/px')
    u = min(bw / (2 * rmax), bh / cao) / PT * 0.98; tm = (t0 + t1) / 2; P = lambda r, t: (r * u, (t - tm) * u)
    # so ĐỀ với GỐC: bóng biên dạng của đề đặt vào khung bóng vật trên ảnh gốc
    m = (a.min(axis=2) < 235).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        m = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0; cv2.drawContours(m, cs, -1, 1, -1)
        ys, xs = np.nonzero(m); bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max(); md = np.zeros_like(m)
        full = (t1 - t0) + k * (rs[0] + rs[-1]); s = (by1 - by0) / full; cx = (bx0 + bx1) / 2
        prof = [(cx + r * s, by1 - (k * rs[0] + (t - t0)) * s) for r, t in zip(rs, ts)]; pol = prof + [(2 * cx - x, y) for x, y in reversed(prof)]
        cv2.fillPoly(md, [np.round(np.array(pol)).astype(np.int32)], 1)
        for r, t in ((rs[0], t0), (rs[-1], t1)): cv2.ellipse(md, (int(round(cx)), int(round(by1 - (k * rs[0] + (t - t0)) * s))), (int(round(r * s)), max(1, int(round(k * r * s)))), 0, 0, 360, 1, -1)
        iou = float((m & md).sum()) / max(1, int((m | md).sum())); print(f'  khớp ĐỀ–GỐC: bóng biên dạng R(x) của đề trùng bóng vật gốc {iou:.0%}')
        if iou < 0.85: qa(f, f'GỐC KHÁC ĐỀ: biên dạng R(x) của đề chỉ trùng {iou:.0%} bóng vật trên gốc (gốc là hình minh họa) — đã vẽ ĐÚNG ĐỀ')
        col = np.median(a[(m > 0) & (a.min(axis=2) > 90)], axis=0)
    else: col = np.array([225, 225, 225.0])
    toan = v.get('mau', 'minh_hoa') == 'toan'; c = lambda q: '{rgb,255:red,%d;green,%d;blue,%d}' % tuple(int(np.clip(t, 0, 255)) for t in q)
    than, dam, net = ('black!10', 'black!22', 'black') if toan else (c(col * 0.35 + 255 * 0.65), c(col * 0.75 + 255 * 0.25), c(col * 0.5))
    V = Ve(f, f'tron_xoay R(x) trên [{t0:g};{t1:g}], nghiêng {k:g}'); el = lambda r, t, a0, a1, n=49: [(r * u * math.cos(x), (t - tm) * u + k * r * u * math.sin(x)) for x in np.linspace(a0, a1, n)]
    ph = [P(r, t) for r, t in zip(rs, ts)]; tr = [P(-r, t) for r, t in zip(rs, ts)]; day_tr = el(rs[0], t0, math.pi, 2 * math.pi)
    body = tr[::-1][-1:] + day_tr + ph + el(rs[-1], t1, 0, math.pi) + tr[::-1]
    if es: V.B.append(f'\\draw[black!45,line width=0.5pt] (0,0) ellipse ({float(es["b"]) * u:.3f} and {float(es["a"]) * u:.3f});')
    V.B.append(f'\\fill[fill={than}] {V.pl(day_tr + ph + el(rs[-1], t1, 0, math.pi) + tr[::-1])} -- cycle;')
    if v.get('kieu') == 'thung':                                         # trang trí đơn giản hóa: ván dọc + đai
        for phi in np.linspace(-1.25, 1.25, int(v.get('van', 9))): V.net([(math.sin(phi) * r * u, (t - tm) * u - k * r * u * math.cos(phi)) for r, t in zip(rs, ts)], f'draw={net},line width=0.25pt', can=False)
        for d in v.get('dai', [0.07, 0.3, 0.7, 0.93]):
            t = t0 + d * (t1 - t0); V.net(el(R(t) * 1.0, t, math.pi, 2 * math.pi), 'black!55,line cap=butt,line width=2.2pt', can=False); V.net(el(R(t), t, math.pi, 2 * math.pi), 'black!20,line cap=butt,line width=0.8pt', can=False)
    cuc = [i for i in range(1, len(ts) - 1) if rs[i] > rs[i - 1] and rs[i] >= rs[i + 1]] if v.get('kieu') != 'thung' else []   # chỉ chỗ PHÌNH (đường tròn lớn nhất), như hình SGK
    for i in cuc:                                                        # đường tròn tại chỗ phình/thắt (máy tự tìm cực trị của R)
        V.net(el(rs[i], ts[i], math.pi, 2 * math.pi), f'draw={net},line width=0.4pt'); V.net(el(rs[i], ts[i], 0, math.pi), f'draw={net},mdb phu')
    V.L.append(f'\\filldraw[fill={dam},draw={net},line width=0.6pt] {V.pl(el(rs[-1], t1, 0, 2 * math.pi, 97))} -- cycle;')
    V.net(el(rs[0], t0, 0, math.pi), f'draw={net},mdb phu'); V.net(day_tr, f'draw={net},mdb canh'); V.net(ph, f'draw={net},mdb canh'); V.net(tr, f'draw={net},mdb canh')
    return V.tex()


def mau_quay_ox(pkg, f, v, kt, de):
    import quay_ox; return quay_ox.ve(sys.modules[__name__], pkg, f, v, kt, de)


def mau_khoi_dd(pkg, f, v, kt, de):
    import khoi_dd; return khoi_dd.ve(sys.modules[__name__], pkg, f, v, kt, de)


def mau_oxyz(pkg, f, v, kt, de):
    import oxyz; return oxyz.ve(sys.modules[__name__], pkg, f, v, kt, de)


def mau_phang(pkg, f, v, kt, de):   # [24c] hình học phẳng theo các bước dựng của đề
    import phang; return phang.ve(sys.modules[__name__], pkg, f, v, kt, de)


def mau_don_(pkg, f, v, kt, de):   # [29a]
    import mau_don; return mau_don.ve(sys.modules[__name__], pkg, f, v, kt, de)


MAU = {**dict.fromkeys(('truc_so', 'so_do_cay', 'ven', 'oxy'), mau_don_), 'phang': mau_phang, 'khoi_tron': mau_phang, 'oxyz': mau_oxyz, 'khoi_dd': mau_khoi_dd, 'do_thi': mau_do_thi, 'khoi_td': mau_khoi_td, 'tron_xoay': mau_tron_xoay, 'quay_ox': mau_quay_ox}
TU_KHOA = [('oxyz', r'(?s)(?=.*Oxyz)(?=(?:.*?[A-Z]\'?\s*\\?(?:left)?\(\s*-?[^;()]+;[^;()]+;[^;()]+\)){2})'), ('quay_ox', r'(?s)quay.{0,220}?(quanh|quang)\W+(trục\W*)?(\\\(\s*)?(Ox|hoành)'), ('khoi_dd', r'(?s)^(?!.*(trung\s+điểm|hình\s+chiếu|khoảng\s+cách|góc\s+giữa))(?=.*thể\s*tích).*(lăng\s*trụ|khối\s+hộp|chóp\s+cụt|khối\s+chóp|\blều\b)'), ('khoi_dd', r'(?s)(?=.*thể\s*tích)(?=.*(hình\s+trụ|khối\s+trụ|cốc|khối\s+gỗ)).*(đường\s+kính\s+(của\s+)?(một\s+)?đáy|\bnêm\b)'), ('tron_xoay', r'(?s)(?=.*(thể\s*tích|dung\s*tích|tròn\s*xoay|chứa\s+được)).*(tròn xoay|bình hoa|thùng|chum|lọ)'), ('khoi_td', r'(?is)^(?!.*(hình\s+chóp|khối\s+chóp|lăng\s*trụ|tứ\s*diện|hình\s+hộp|lập\s+phương)).*thiết\s+diện'), ('do_thi', r'diện tích|hình phẳng|đồ thị|parabol|tiếp tuyến')]
KHOI = r'tứ\s*diện|hình\s+hộp|hình\s+chóp|khối\s+chóp|lăng\s+trụ|lập\s+phương|hình\s+nón|hình\s+trụ|mặt\s+cầu|khối\s+cầu|Oxyz|\\vec|\\overrightarrow|vect(ơ|or)|\blực\b|t[oọ][aạ]\s*độ|hệ\s+trục|điện\s+trường'   # [12i] + \overrightarrow, vector, lực, tọa/toạ độ (bài vectơ/Oxyz/vật lý)   # [12c] hình khối/vectơ: chưa có mẫu
KHUNG_KHOI_DD = """mau_hinh: khoi_dd        # khối của bài THỂ TÍCH bằng tích phân. CHÉP CHỮ/SỐ CỦA ĐỀ (a, h, 2*a, a*sqrt(2)…): chữ đề không cho số -> cứ để chữ, máy tự lấy để vẽ
  kieu: lang_tru           # lang_tru (cả hình hộp) | chop (chóp đỉnh O, trục Ox qua tâm đáy; chóp cụt = chóp + thiết diện) | vom (lều parabol) | nem (nêm cắt từ trụ qua ĐƯỜNG KÍNH đáy)
  day: {hinh: vuong, canh: 1}   # lang_tru/chop: đáy THEO ĐỀ: tam_giac_vuong_can{canh} | tam_giac_vuong{a,b} | tam_giac_deu{canh} | tam_giac{a,b,goc} | vuong{canh}
                           #   | chu_nhat{a,b} | hinh_thoi{canh,goc} | binh_hanh{a,b,goc} | deu{n,canh} | danh sách đỉnh [[x,y],…]
  h: 1                     # lang_tru: chiều cao; chop: đáy lớn tại x = h (chóp cụt a ≤ x ≤ b -> h: b); vom: chiều cao đỉnh lều
  # rong: 3 / dai: 6       # CHỈ vom (bỏ day): bề rộng nền theo x (O giữa mép trước), chiều dài theo y
  # R: 6 / goc: 30 | cao: 10 / tru: 10   # CHỈ nem (bỏ day, h): bán kính đáy; góc mặt cắt–đáy (độ) HOẶC độ cao mặt cắt ở mép đáy; gốc vẽ cả trụ -> chiều cao trụ
  # ten: [A, B, C, D]      # tên đỉnh đáy dưới như gốc, theo vòng quanh đáy (lăng trụ: máy tự thêm A', B'…). Lệch gốc -> xoay vòng danh sách
  # thiet_dien: x          # thiết diện gốc vẽ: chữ của đề (x) hoặc danh sách [a, x, b] — máy tự đặt đúng chỗ gốc vẽ; có số thì ghi số
  # ten_td: [M, N, P]      # CHỈ nem: tên 3 đỉnh thiết diện: đỉnh trên đường kính, đỉnh trên đường tròn (góc vuông), đỉnh trên mặt cắt
  # nhan_goc: $\\alpha$    # CHỈ nem: gốc ghi góc α ở thiết diện
  # diem: {A: [-R, 0, 0], O: [0, 0, 0]}   # CHỈ nem: điểm có tên trên gốc (đường kính trên Ox, tâm O)
  # nhan_td: $S(x)$        # nhãn thiết diện; nhiều: {$S_0$: {x: a, chi: true}, $S(x)$: x, $S_1$: b} (chi = nhãn dưới + mũi tên)
  # nhan_truc: {$O$: 0, $x$: x, $h$: h}   # chữ + chấm trên trục Ox (lăng trụ, chóp) tại hoành độ
  # he_truc: xyz           # trục gốc vẽ (chóp, vòm, nêm): xyz | xy. Máy tự ghi O, x, y, z, độ dài trục theo gốc
  # huong_truc: {x: duoi_phai, y: phai, z: len}   # (nên có khi gốc vẽ trục) hướng MŨI TÊN từng trục trên gốc: phai | tren_phai | len | tren_trai | trai | duoi_trai | xuong | duoi_phai
  # mat_phang: day         # CHỈ nem: gốc vẽ tấm phẳng: day | cat | true
  # dung: true             # đề nói lăng trụ ĐỨNG mà gốc vẽ xiên -> vẽ đứng (bỏ -> giữ dáng gốc + QA)
  # chu: {$S$: [u, v, z]}  # chữ khác trên gốc, tọa độ mô hình
  # Máy tự lo: phép chiếu + hướng theo gốc, nét khuất, tô mặt/thiết diện (xám|gạch), chỗ đặt thiết diện, nhãn không đè/không nhầm điểm, đối chiếu thể tích"""
KHUNG = {'phang': None, 'oxyz': """mau_hinh: oxyz          # hình trong hệ Oxyz, dựng từ TỌA ĐỘ của đề (oxyz.py đầu file: cú pháp đủ)
  diem: {O: [0, 0, 0], A: [… , …, …]}   # chép tọa độ như đề; điểm dựng: {trung_diem: [A, B]} | {chan_mp: [S, A, B, C]} …
  canh: [A-B]               # đoạn thẳng
  vecto: []                 # mũi tên gốc-ngọn
  khoi: []                  # đỉnh khối lồi (máy tự vẽ nét khuất)
  huong_truc: {x: duoi_trai, y: phai, z: len}   # nhìn gốc
""", 'khoi_dd': KHUNG_KHOI_DD, 'do_thi': """mau_hinh: do_thi
  ham: {f: "…"}            # MỌI đường của đề, mỗi đường một tên: {f: "x**2-4*x+4", g: "4*x-12"}. Cú pháp Python theo x: ** là mũ, sqrt, sin, cos, exp, log, abs, max, min, pi;
                           #   hàm từng khúc: "7-4*x**3 if x<=1 else 4-x**2"; gọi hàm khác: "max(0, g(x))"
  # ve: [{ham: f, x: [0, 3]}]   # CHỈ khi đề cho hàm trên một đoạn: khoảng vẽ. Bỏ dòng này -> máy vẽ hết khung và tự cắt theo nét gốc
  mien: {tren: "f(x)", duoi: "0", x: [a, b]}   # miền tô/gạch của hình gốc: biên trên, biên dưới (biểu thức), từ x=a tới x=b. Gốc không tô -> XÓA dòng này
  diem: [[0, 0]]           # mọi CHẤM TRÒN hình gốc có (kể cả chấm trên trục), tọa độ theo đề
  giong: [{tai: [x, y], truc: xy}]   # đường gióng NÉT ĐỨT từ điểm (x; y): truc x = gióng đứng xuống Ox, y = gióng ngang sang Oy, xy = cả hai. Không có -> []
  # doan: [{tu: [1, 0], den: [1, 3]}]   # đoạn thẳng NÉT LIỀN khác có trên gốc (nếu có)
  so_x: []                 # MỌI số hình gốc ghi dọc trục Ox (kể cả số không gắn chấm nào); không ghi số 0 ở đây
  so_y: []                 # MỌI số hình gốc ghi dọc trục Oy
  goc: "$O$"               # chữ ghi tại gốc tọa độ đúng như hình gốc: "$O$" hoặc "$0$"; "" = gốc không ghi
  truc: ["$x$", "$y$"]     # tên trục như hình gốc; trục nào gốc không ghi tên -> null, vd [null, null]
  nhan_ham: {}             # hình gốc có ghi công thức cạnh đường: {f: "$y=x^{2}-4x+4$"} (máy tự chọn chỗ đặt)
  # luoi: 1                # hình gốc có lưới ô vuông: bước lưới (đơn vị toán)""",
         'quay_ox': """mau_hinh: quay_ox        # khối tròn xoay sinh ra khi quay miền y = f(x), a ≤ x ≤ b quanh trục Ox (trục x nằm ngang). Máy tự lo: trục z xiên, elip, nét khuất, hình phẳng bên trái nếu gốc có
  ham: {f: "…"}            # bán kính = biên trên của miền theo x, đúng công thức của ĐỀ (cú pháp Python: **, sqrt, tan…); được dùng chữ của đề: "tan(al)*x", "r+(R-r)*x/h"
  x: [a, b]                # đoạn quay theo đề; được dùng chữ: [0, "h"], ["R-h", "R"]
  # tham_so: {h: 1, r: [0.1, 0.9]}   # CHỈ khi ham/x dùng chữ: đề cho số -> ghi số; đề KHÔNG cho số -> [nhỏ, lớn] (khoảng hợp lý), máy lấy giá trị theo hình gốc. Khi MỌI độ dài đều là chữ (đề chỉ cho hình dạng), đặt đúng một độ dài = 1
  diem: {}                 # MỌI chữ ghi trên gốc (tên điểm; chữ ghi cạnh như r, R, h, 6) -> tọa độ của CHỖ CHỮ GẮN VÀO theo đề (đỉnh B; trung điểm cạnh có chữ h); máy tự đặt chữ sát chỗ đó, không đè nét. Dùng được chữ của đề, f(…), số âm: {"$O$": [0, 0], "$B$": ["h", "f(h)"], "$h$": ["h/2", 0]}
  # cham: true             # gốc vẽ chấm tròn tại các điểm có tên
  # doan: [{tu: ["h", 0], den: ["h", "f(h)"]}]   # đoạn thẳng LIỀN có trên gốc ngoài biên dạng (vd. cạnh AB, đường kéo dài tới D); nét đứt: thêm kieu: phu
  # giong: [{tai: ["c", "f(c)"], truc: xy}]       # đường gióng nét ĐỨT từ điểm xuống Ox (x), sang Oy (y), cả hai (xy)
  # cung: [{tai: [0, 0], tu: 0, den: "al", nhan: "$\\alpha$"}]   # cung góc trên gốc: tại điểm, từ góc tu tới góc den (radian, theo đề), chữ ghi góc
  # thiet_dien: x0          # gốc vẽ một thiết diện tròn tại x = x0
  # ve_them: [{ham: "sqrt(R**2-x**2)", x: [0, "R"]}]   # đường khác của đề có trên gốc (vd. cung tròn ngoài phần quay), đoạn x như gốc vẽ; kieu: canh nếu gốc vẽ liền
  # mien: false            # gốc KHÔNG tô miền phẳng (mặc định: tô miền giữa f và Ox trên [a, b])
  # nhan_ham: {f: "$y=\\sqrt{x}$"}   # gốc ghi công thức cạnh đường cong
  # so_x: [1]              # số ghi trên trục Ox
  truc: ["$x$", "$y$", "$z$"]   # tên trục như gốc (null = gốc không ghi tên trục đó)""",
         'khoi_td': """mau_hinh: khoi_td        # vật thể đáy elip x²/a²+y²/b²=1, thiết diện vuông góc Ox (đề nói thiết diện là tam giác đều / vuông cân). Hình gốc nhìn giống nón/vòm đều dùng mẫu này
  a: …                     # BÁN trục đáy theo Ox (trục lớn 6 -> a: 3)
  b: …                     # BÁN trục đáy theo Oy
  td: deu                  # deu | vuong_can
  dinh: []                 # tên 3 đỉnh thiết diện tô màu nếu hình gốc ghi, theo thứ tự [đỉnh đáy phía y âm, đỉnh đáy phía y dương, đỉnh trên]: [A, B, C]
  goc: ""                  # chữ ghi tại gốc tọa độ đúng như hình gốc: "$O$" hoặc "$0$"; "" = không ghi
  dau_mut: false           # true nếu hình gốc ghi số −a, a ở hai đầu vật""",
         'tron_xoay': """mau_hinh: tron_xoay      # vật tròn xoay trục thẳng đứng (bình, lọ, thùng)
  R: "…"                   # bán kính thiết diện theo x, đúng công thức của đề (cú pháp Python: **, sqrt…)
  x: [a, b]                # đoạn x của đề, đầu a = đáy dưới, b = miệng trên (đề đặt gốc ở đâu khai y như thế, vd [0, 2.5] hoặc [-4, 4])
  kieu: binh               # binh (trơn) | thung (thùng gỗ: có đai, ván)
  # elip_sinh: {a: 5, b: 3}  # CHỈ khi đề nói biên dạng là một phần elip VÀ hình gốc vẽ cả đường elip bao quanh: bán trục dọc trục quay (a), ngang (b)
  # dai: [0.07, 0.3, 0.7, 0.93]   # CHỈ kieu thung và khi số đai của gốc khác 4: vị trí từng đai, 0 = đáy, 1 = miệng
  mau: minh_hoa            # minh_hoa (giữ một màu của gốc) | toan (đen trắng)"""}


# [12c] hình KHÔNG thuộc dung.py: công thức/bảng/biểu đồ/BBT có công cụ riêng (QUY_TAC mục 3, loại 1–4) -> goi_y bỏ qua, ghi gợi ý vào figplan
LOAI_RIENG = [('4', 'BBT / bảng xét dấu: bbt_tikz qua fix_source (skill mathdb-bang-bien-thien)', r'bảng\s+biến\s+thiên|bảng\s+xét\s+dấu|\bBBT\b'),
              ('3', 'biểu đồ: hist_tikz (skill mathdb-ve-bang-bieu-do-cot)', r'biểu\s+đồ(?!\s+Ven)'),
              ('2', 'bảng số liệu: tab_tex -> tabular (skill mathdb-ve-bang-bieu-do-cot)', r'bảng\s+(số\s+liệu|tần\s+số|thống\s+kê|phân\s+bố|ghép\s+nhóm|sau)|cho\s+bảng|theo\s+bảng')]
CAT_KHAC = {'1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', 'sgk', 'co_san', 'tay', 'bo', 'kho'}


def ngu_canh(pkg):
    """{FIG: ~220 ký tự chữ ngay TRƯỚC chỗ chèn hình (cả trong lời giải)} — câu dẫn kiểu "có bảng biến thiên như sau:" """
    tex = (pkg / 'main.tex').read_text(encoding='utf-8'); out = {}
    for m in re.finditer(r'fig/(FIG\d+)', tex):
        t = tex[:m.start()]; t = t[max(max((h.start() for h in re.finditer(HEAD, t)), default=0), t.rfind('\\begin{ex}'), t.rfind('\\end{ex}'), len(t) - 600, 0):]     # chỉ trong câu đang xét
        t = re.sub(r'\\begin\{ex\}\{[^}]*\}', ' ', t); t = re.sub(r'\\(includegraphics|input)(\[[^\]]*\])?\{[^}]*\}?', ' ', t); t = re.sub(r'%[^\n]*', '', t); t = re.sub(r'\\[a-zA-Z]+|[{}$\\~]', ' ', t)
        out.setdefault(m.group(1), re.sub(r'\s+', ' ', t).strip()[-220:])
    return out


def la_bang(im):
    """ảnh là BẢNG (khung kẻ đen: ≥ 3 đường ngang dài + ≥ 2 đường dọc dài, không phải lưới dày) -> True"""
    H, W = im.shape[:2]; dk = im.min(axis=2) < 110
    if (im.mean(axis=2) > 235).mean() < 0.6: return False                # [12d] bảng có nền trắng; ảnh chụp có vạch dài không phải bảng
    def nhom(m, L):
        rs = [i for i, r in enumerate(m) if _chay_dai(r[None, :])[0] >= L]; return sum(1 for i, r in enumerate(rs) if i == 0 or r - rs[i - 1] > 2)
    nh, nv = nhom(dk, 0.6 * W), nhom(dk.T, 0.5 * H)
    return nh >= 3 and nv >= 2 and nh + nv <= 14


def la_anh_chup(im):
    """[12d] ảnh chụp / tranh màu: ít nền trắng (< 35%) và nhiều màu (≥ 200 màu lượng tử 16 mức) — hình vẽ toán có nền trắng, ít màu"""
    q = (im // 16).astype(np.int32).reshape(-1, 3)
    return float((im.mean(axis=2) > 235).mean()) < 0.35 and len(np.unique(q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2])) >= 200


def phan_loai(f, im, ctx, cat):
    """-> (None, mẫu dung gợi ý) | (loại khác, lý do). Thứ tự: figplan đã khai > câu dẫn ngay trước hình > dáng ảnh"""
    if str(cat) == 'dung': return None, None                              # người/model đã chốt dung -> không đoán lại
    if cat is not None and str(cat) in CAT_KHAC: return str(cat), f'figplan đã khai cat: {cat}'
    for k, ly, r in LOAI_RIENG:
        if re.search(r, ctx, re.I): return k, ly + f' — câu dẫn: «…{ctx[-70:]}»'
    if not re.search(r'đồ\s+thị|hình\s+phẳng|parabol|diện\s+tích|trục', ctx, re.I) and la_bang(im): return '2/4', 'ảnh là bảng kẻ khung (bảng số liệu -> tab_tex; BBT -> bbt_tikz)'
    return None, None


import phang as _PH; KHUNG['phang'] = _PH.KHUNG; KHUNG['khoi_tron'] = _PH.KHUNG_KT; import mau_don as _MD; KHUNG.update(_MD.KHUNG)   # noqa: E402
PHANG_CO = r'tam\s*giác|\\Delta|\\triangle|tứ\s*giác|đường\s+tròn|đường\s+kính|hình\s+(vuông|chữ\s+nhật|thoi|thang|bình\s+hành)|(ngũ|lục|bát|đa)\s*giác'
PHANG_KHONG = KHOI + r'|đồ\s+thị|hàm\s+số|parabol|\belip|\\int|quay\s+quanh|quay\s+.{0,40}trục|thể\s*tích|khối|thiết\s+diện|hình\s+phẳng|hoành|tung\s+độ|không\s+gian|(?<!nửa )mặt\s+phẳng'


TRON_CO = r'(hình|khối|chiếc)\s+(trụ|nón|cầu)|mặt\s+cầu|nửa\s+(hình|khối|mặt)\s+cầu|dạng\s+hình\s+(trụ|nón|cầu)'
TRON_KHONG = r'Oxyz|đồ\s+thị|hàm\s+số|parabol|\belip|\\int|tích\s+phân|thiết\s+diện|trục\s+(\\\()?\s*O[xyz]|tọa\s*độ|\\vec|\\overrightarrow|vect(ơ|or)|phương\s+trình\s+(mặt|đường)|nêm\b'


def la_khoi_tron(d):
    """[24c] đề THCS về hình trụ / nón / cầu (không tích phân, không tọa độ)"""
    return bool(re.search(TRON_CO, d, re.I)) and not re.search(TRON_KHONG, d, re.I)


def la_phang(d):
    """[24c] đề HÌNH HỌC PHẲNG thuần (điều kiện chặt: có vật thể phẳng, không chữ nào của đồ thị / khối / tọa độ)"""
    return bool(re.search(PHANG_CO, d, re.I)) and not re.search(PHANG_KHONG, d, re.I)


def de_xuat(f, im, ctx, d, cat=None, da_khai=False):
    """[12h] MỘT chỗ quyết định đường vẽ của một hình (goi_y và loai_hinh.py dùng chung).
    -> {'kieu': 'loai'|'co'|'ngoai'|'anh'|'dung', 'k', 'ly', 'mau', 'note', 'them', 'tu_khoa'}
       loai = công cụ riêng (BBT/bảng/biểu đồ) · co = đã có trong dung.yaml · ngoai = ngoài mẫu · anh = ảnh chụp · dung = có mẫu `mau`.
       tu_khoa = True khi mẫu do TỪ KHÓA của đề quyết (không phải đoán theo dáng ảnh) — loai_hinh chỉ chặn đường cũ trong trường hợp này."""
    k_, ly = phan_loai(f, im, ctx, cat)
    if k_: return {'kieu': 'loai', 'k': k_, 'ly': ly}
    if da_khai: return {'kieu': 'co'}
    import mau_don as MD                                             # [29a] trục số, sơ đồ cây, Ven, đường tròn/elip/hypebol trong Oxy: chỉ gợi ý (tu_khoa False -> không chặn hình đã vẽ đường khác)
    if MD.nhan_mau(d) and not la_anh_chup(im): return {'kieu': 'dung', 'mau': MD.nhan_mau(d), 'tu_khoa': False}
    if MD.la_do_thi_dinh_canh(d): return {'kieu': 'ngoai', 'them': ', đồ thị đỉnh–cạnh', 'note': '[dung.py] việc 5 — đồ thị gồm đỉnh và cạnh (không phải đồ thị hàm số): `cat: tay`'}
    mn_ = im.min(axis=2).astype(int); mx_ = im.max(axis=2).astype(int)
    tr_ = (((mx_ - mn_ < 45) & (mx_ < 150)) | ((mn_ < 170) & (mx_ - mn_ >= 45))).astype(np.uint8)
    co_truc = _chay_dai(tr_)[0] >= 0.4 * im.shape[1] and _chay_dai(tr_.T)[0] >= 0.3 * im.shape[0] and (im.min(axis=2) < 235).mean() < 0.3
    kw = next((k_ for k_, r in TU_KHOA[:-1] if re.search(r, d, re.I)), None); tu_khoa = kw is not None
    if kw: mau = kw
    elif re.search(KHOI, d, re.I) and not (co_truc and re.search(TU_KHOA[-1][1], d, re.I)): mau = 'ngoai_mau'   # [12i] chữ "đồ thị" chỉ giữ do_thi khi ảnh có hệ trục (bài đèn treo: ý b vẽ đồ thị nhưng hình là đèn)
    elif co_truc: mau = 'do_thi'; tu_khoa = bool(re.search(TU_KHOA[-1][1], d, re.I))
    else:
        mau = next((k_ for k_, r in TU_KHOA if re.search(r, d, re.I)), None); tu_khoa = mau is not None; mau = mau or 'ngoai_mau'   # [12i] không từ khóa, không trục -> NGOÀI MẪU (trước: do_thi đoán mò)
    if mau == 'do_thi' and re.search(r'Oxyz|mặt\s+phẳng\s*(\\\(|\(|\\left)|\(\s*-?[^;()]{1,12};[^;()]{1,12};[^;()]{1,12}\)', d):                    # [22b] đề KHÔNG GIAN (Oxyz / "mặt phẳng (P)" / điểm 3 tọa độ): mẫu do_thi (đồ thị phẳng Oxy) không hợp -> ngoài mẫu
        mau = 'ngoai_mau'                                            #       (C5 Bài 01: sân trường, quỹ đạo bóng trong mp có trục Oxyz bị gợi ý do_thi)
    if mau == 'ngoai_mau' and la_khoi_tron(d) and not la_anh_chup(im): return {'kieu': 'dung', 'mau': 'khoi_tron', 'tu_khoa': False}   # [24c] False: hình g0 đã giao không bị chặn
    if mau in ('do_thi', 'ngoai_mau') and la_phang(d) and not la_anh_chup(im): return {'kieu': 'dung', 'mau': 'phang', 'tu_khoa': True}   # [24c]
    if mau == 'quay_ox':                                             # [12d] quay quanh Ox: gốc phải là KHỐI (có trục + mực đối xứng dưới Ox); hình phẳng chưa quay -> ngoài mẫu
        toi_ = (((mn_ < 165) & (mx_ - mn_ < 60)) | (mx_ < 110)).astype(np.uint8)   # nét tối (bỏ miền tô màu)
        oy_ = int(np.argmax(np.convolve(toi_.sum(axis=1), [1, 1, 1], 'same'))); tren_, duoi_ = int(toi_[:max(oy_ - 4, 0)].sum()), int(toi_[oy_ + 5:].sum())
        co_truc_ = toi_.sum(axis=1).max() >= 0.2 * im.shape[1] and toi_.sum(axis=0).max() >= 0.25 * im.shape[0]   # có trục (tính cả hai hình cạnh nhau, miền tô màu)
        if not co_truc_ or duoi_ < 0.3 * max(tren_, 1):
            return {'kieu': 'ngoai', 'them': ', hình phẳng của bài quay', 'note': '[dung.py] việc 3 — NGOÀI MẪU: hình PHẲNG (miền trước khi quay, chưa có khối): chạy đúng dòng `lenh` (g0_dan, `g0: phang`)', 'g0': True}
    if mau not in ('tron_xoay', 'khoi_td', 'quay_ox', 'khoi_dd', 'oxyz') and not co_truc and str(cat) != 'dung' and la_anh_chup(im):   # [12d] ảnh chụp / tranh màu: không dựng theo đề
        return {'kieu': 'anh', 'note': '[dung.py] việc 4 — ảnh chụp/tranh màu: không yếu tố toán -> `{cat: 10, khong_yeu_to_toan: true}`; tranh phức tạp có lớp toán đọc rõ -> `{cat: 10, giu_goc: "lý do"}` (GIỮ ẢNH GỐC, G1); lớp toán mờ/sai đề -> 7/8/9'}
    if mau == 'ngoai_mau' and str(cat) != 'dung':                    # hình khối/vectơ: chưa có mẫu -> đường cũ (g0_dan.py / loại 6), không ghi khung
        return {'kieu': 'ngoai', 'them': '', 'note': '[dung.py] việc 3 — NGOÀI MẪU (hình khối/vectơ): chạy đúng dòng `lenh` (g0_dan dẫn từng bước, tự ghi figplan)', 'g0': True}   # [10a] một đường duy nhất
    return {'kieu': 'dung', 'mau': 'do_thi' if mau == 'ngoai_mau' else mau, 'tu_khoa': tu_khoa}


def cmd_goi_y(pkg, cfg, docx):
    """[12c] máy: cỡ in, phân loại từng hình, tự điền figplan (`cat: dung` | `cat: null` + goi_y), ghi khung dung.yaml CHỈ cho hình có mẫu"""
    kt = kich_thuoc(pkg, cfg, docx)
    import kho_hinh; kho_hinh.tra(pkg, cfg)                              # [25c] hình đã duyệt trước đây: lắp lại, không vẽ (sau cỡ in)
    de = de_bai(pkg); nc = ngu_canh(pkg); fp = cfg / 'dung.yaml'; import cfg_yaml; co = cfg_yaml.doc(fp)
    import cfg_yaml; pp = cfg / 'figplan.yaml'; plan = cfg_yaml.doc(pp)
    them, bo, ngoai, doi = [], [], [], 0
    def ghi(f, cat, note=None, lenh=None):
        nonlocal doi
        if (plan.get(f) or {}).get('cat') is None: plan[f] = {k: x for k, x in dict(plan.get(f) or {}, cat=cat, goi_y=note, lenh=lenh).items() if x is not None or k == 'cat'}; doi += 1
    for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')):
        f = p.stem
        if f not in de:                                                  # [24c] hình lý thuyết (ngoài câu): chữ ngay trước hình nói về hình phẳng / khối tròn -> gợi ý mẫu, model tự ghi khối khai
            c_ = nc.get(f, ''); g_ = 'phang' if la_phang(c_) else 'khoi_tron' if la_khoi_tron(c_) else None
            if g_ and not la_anh_chup(anh(p)): ghi(f, None, f'[dung.py] việc 1 — hình lý thuyết: `cat: dung` + khối `mau_hinh: {g_}` trong dung.yaml (đề: python3 tools/phang.py viec GOI {f})')
            continue
        cat = (plan.get(f) or {}).get('cat'); im = anh(p)
        if cat == 'kho': continue
        r = de_xuat(f, im, nc.get(f, ''), de[f][2], cat, f in co)
        if r['kieu'] == 'loai': bo.append(f"{f}: loại {r['k']} — {r['ly']}"); ghi(f, None, f"[dung.py] việc 2 — loại {r['k']}: {r['ly']}"); continue
        if r['kieu'] == 'co': ghi(f, 'dung'); continue
        ma, da, d = de[f]; k = kt.get(f, {})
        if r['kieu'] == 'ngoai': ngoai.append(f"{f} ({ma}{r['them']})"); ghi(f, None, r['note'], f'python3 tools/g0_dan.py {pkg} {f} --cfg {cfg}' if r.get('g0') else None); continue
        if r['kieu'] == 'anh': bo.append(f'{f}: loại 10 (hoặc 7/8/9) — ảnh chụp / tranh màu'); ghi(f, None, r['note']); continue
        ghi(f, 'dung'); mau = r['mau']; ghi_thu(cfg, f, mau)
        print(f'\n{f} · {ma} · in {k.get("rong_pt", "?")}×{k.get("cao_pt", "?")} pt · gợi ý mẫu: {mau}\n  ĐỀ: {d[:420]}')
        if mau == 'oxyz':   # [10a] máy điền sẵn tọa độ + khối từ đề (khoi_de.py); model chỉ xem lại
            import khoi_de; kh_, con_ = khoi_de.khung_oxyz(d, da or '')
            them.append(f'{f}:\n  {kh_}\n'); print(f'  máy điền sẵn khung oxyz từ đề' + (f' — còn {con_} dòng … phải tính từ lời giải' if con_ else ' — chỉ cần xem lại'))
        else: them.append(f'{f}:\n  {KHUNG[mau]}\n')
    import hashlib; _seen, trung = {}, []                            # [22b] hình TRÙNG BYTE trong gói (lý thuyết lặp lại trong khung Phương pháp…)
    for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')):
        _h = hashlib.md5(p.read_bytes()).hexdigest()
        if _h in _seen and (plan.get(p.stem) or {}).get('cat') is None:
            a_ = _seen[_h]; e_ = plan.setdefault(p.stem, {'cat': None}) or {}
            if 'TRÙNG BYTE' not in str(e_.get('goi_y', '')):
                e_['goi_y'] = (str(e_.get('goi_y') or '') + f' · TRÙNG BYTE với {a_}: vẽ {a_} trước rồi khai figplan {p.stem} giống hệt {a_} (cat: tay -> `file:` trỏ CÙNG file của {a_}; cat khác -> chép khối của {a_}), không vẽ/đo lại').strip(' ·')
                plan[p.stem] = e_; doi += 1
            trung.append(f'{p.stem}={a_}')
        else: _seen.setdefault(_h, p.stem)
    if trung: print('\nHÌNH TRÙNG BYTE (vẽ một lần, khai giống nhau): ' + ', '.join(trung))
    if doi:
        pp.write_text('# figflow plan: mỗi hình một khóa FIGnnn; hình chưa có loại -> chép giá trị ở dòng lenh của hình đó\n'
                      + yaml.safe_dump(plan, allow_unicode=True, sort_keys=True, width=200), encoding='utf-8')
    if bo: print('\nKHÔNG dựng bằng dung.py (công cụ riêng; nhầm thì khai hình đó trong dung.yaml + figplan `cat: dung`):\n  ' + '\n  '.join(bo))
    if ngoai: print(f'\nNGOÀI MẪU (hình khối/vectơ, chưa có mẫu dung.py — mỗi hình chạy dòng `lenh` trong figplan): {", ".join(ngoai)}')
    if them:
        with fp.open('a', encoding='utf-8') as o: o.write('\n'.join(them))
        print(f'\nMODEL_CAN_LAM: điền các dấu … trong {fp} bằng số liệu của ĐỀ (không đo ảnh). Hình không thuộc mẫu nào: `mau_hinh: ngoai_mau` + `ly_do`.\n'
              f'LỆNH TIẾP: python3 tools/dung.py ve {pkg} --cfg {cfg}')
    else: print('dung.yaml: không có hình mới cần khai.')
    try: import mau_kho; mau_kho.mau(pkg, cfg)                           # [31a] hình đã duyệt gần nhất làm mẫu + lời người dùng từng chê (chỉ gợi ý)
    except Exception as e: print(f'(không lấy được mẫu từ kho: {e})')


def so_sanh(pkg, f, kt):
    """trang gốc | bản dựng ở CỠ IN THẬT (200 dpi) -> QA/dung/SO_SANH_F.png"""
    from PIL import Image
    import tempfile, shutil
    wd = pkg / 'QA' / 'dung'; wd.mkdir(parents=True, exist_ok=True); bd = pathlib.Path(tempfile.mkdtemp(prefix='dung_'))   # [24c] biên dịch ở thư mục RIÊNG: gói lớn (QA/figflow hàng nghìn tệp) làm máy TeX từ chối chạy
    (bd / 'fig').mkdir(); shutil.copy(pkg / 'fig' / f'{f}.tex', bd / 'fig'); shutil.copy(next(x for x in (pkg / 'mathdb.sty', pathlib.Path(__file__).resolve().parent / 'mathdb.sty') if x.exists()), bd / 'mathdb.sty')   # [10a] gói V1 chưa có mathdb.sty
    (bd / f'{f}_thu.tex').write_text('\\documentclass[border=2pt]{standalone}\n\\usepackage{amsmath,amssymb,tikz}\\usepackage{mathdb}\n\\begin{document}\n\\input{fig/%s}\n\\end{document}\n' % f, encoding='utf-8')
    r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', f'{f}_thu.tex'], cwd=bd, capture_output=True, text=True)
    if r.returncode: die(f'{f}: biên dịch lỗi (tệp thử: {bd}):\n' + (r.stdout[-600:] or r.stderr[-600:]))
    shutil.copy(bd / f'{f}_thu.pdf', wd); shutil.rmtree(bd, ignore_errors=True)
    subprocess.run(['pdftoppm', '-r', '600', '-png', '-singlefile', str(wd / f'{f}_thu.pdf'), str(wd / f'{f}_moi')], check=True)
    b = Image.open(wd / f'{f}_moi.png').convert('RGB'); b = b.resize((max(1, b.width // 3), max(1, b.height // 3)), Image.LANCZOS);   # [24c] vẽ 600 dpi rồi thu: nét đều nhau (200 dpi làm nét ngang/đứng mảnh hẳn)
    g = Image.open(goc_png(pkg, f)).convert('RGB'); k = kt.get(f)
    if k: g = g.resize((max(1, round(k['rong_pt'] / 72 * 200)), max(1, round(k['cao_pt'] / 72 * 200))), Image.LANCZOS)
    else: g = g.resize((max(1, round(g.width * 0.75 / 72 * 200)), max(1, round(g.height * 0.75 / 72 * 200))), Image.LANCZOS)   # [12c] không có cỡ in: gốc cũng ở 0,75 pt/px như bản dựng
    c = Image.new('RGB', (g.width + b.width + 40, max(g.height, b.height) + 10), 'white'); c.paste(g, (5, 5)); c.paste(b, (g.width + 35, 5)); c.save(wd / f'SO_SANH_{f}.png')
    for e in ('_thu.pdf', '_moi.png'): (wd / (f + e)).unlink(missing_ok=True)
    if k and (b.width - 22 > 1.1 * g.width or b.height - 22 > 1.1 * g.height): qa(f, f'bản dựng lớn hơn khung in Word quá 10% ({b.width}×{b.height} so với {g.width}×{g.height} px ở 200 dpi)')


def goc_sai(v, qa):
    """[25e/25f] Lý do "hình gốc vẽ không đúng" khai tay trong dung.yaml (`goc_sai: "…"`) -> ket_qua.yaml.
    Lý do máy (QA gốc khác đề) do gocsai.ly_do gom lúc in PDF so sánh, cho MỌI đường vẽ."""
    return dict(goc_sai=str(v['goc_sai'])) if v.get('goc_sai') else {}


def ghi_thu(cfg, f, mau, kq=None):
    """[01b] CFG/thu_dung.yaml: hình nào máy thấy CÓ MẪU, đã thử dựng chưa, kết quả. loai_hinh đọc để chặn vẽ tay khi chưa thử."""
    p = cfg / 'thu_dung.yaml'; d = (yaml.safe_load(p.read_text(encoding='utf-8')) or {}) if p.exists() else {}
    cu = d.get(f) or {}; moi = {'mau': mau if mau != 'ngoai_mau' else cu.get('mau', mau), 'ket_qua': kq or cu.get('ket_qua')}
    if moi == cu: return
    d[f] = moi; p.write_text('# máy ghi (dung.py), không sửa tay: hình có mẫu dựng theo đề và kết quả lần thử cuối\n' + yaml.safe_dump(d, allow_unicode=True, sort_keys=True, width=200), encoding='utf-8')


def cmd_ve(pkg, cfg, figs):
    import cfg_yaml; os.environ['MATHDB_CFG'] = str(cfg.resolve()); plan = cfg_yaml.doc(cfg / 'dung.yaml')
    kt = kich_thuoc(pkg, cfg); de = de_bai(pkg); kqs = {}; hong = []
    for f in figs or sorted(plan):
        v = plan.get(f) or die(f'{f}: chưa khai trong dung.yaml'); QA.clear()
        if v.get('ke_thua') and not v.get('mau_hinh'): v['mau_hinh'] = 'phang'
        print(f'{f} [{v.get("mau_hinh")}]')
        if v.get('mau_hinh') == 'ngoai_mau': print(f'  NGOÀI MẪU ({v.get("ly_do", "thiếu ly_do")}) -> chờ model mạnh/người dùng vẽ'); kqs[f] = dict(trang_thai='cho_ve', ly_do=v.get('ly_do')); ghi_thu(cfg, f, 'ngoai_mau', 'KHÔNG KHAI ĐƯỢC: ' + str(v['ly_do']) if v.get('ly_do') else None); continue
        if re.search(r'…|\["a", "b"\]|\["x", "y"\]', json.dumps(v, ensure_ascii=False)): die(f'{f}: dung.yaml còn chỗ chưa điền (dấu …, [a, b], [x, y]) — điền số liệu của ĐỀ')
        if v.get('mau_hinh') not in MAU: die(f'{f}: mau_hinh phải là {" | ".join(MAU)} | ngoai_mau')
        import kho_hinh; goc_v = v; v = {k: x for k, x in v.items() if k not in kho_hinh.PHU}   # [25c]
        if goc_v.get('gan_trung'): qa(f, f"KHO GẦN TRÙNG (như {goc_v['gan_trung']}): đề khác bản đã duyệt — đọc lại đề, người dùng duyệt lại")
        k0 = kho_hinh.ma_chu(json.dumps(kho_hinh._sach(v), sort_keys=True))    # mã khai báo lấy TRƯỚC khi dựng (lúc dựng mẫu có thể ghi thêm vào v)
        dau = lambda t: dict(ma_khai=k0, ma_tex=kho_hinh.ma_chu(t))
        if goc_v.get('tu_kho'):                                            # ảnh + đề + khai báo đúng như đã duyệt -> dùng nguyên hình đó
            tex = kho_hinh.lay(pkg, f, goc_v, de)
            if tex:
                (pkg / 'fig').mkdir(exist_ok=True); (pkg / 'fig' / f'{f}.tex').write_text(tex, encoding='utf-8'); so_sanh(pkg, f, kt)
                kqs[f] = dict(trang_thai='dat', mau=v['mau_hinh'], qa=list(QA), **dau(tex), **goc_sai(v, QA)); print(f'  ĐẠT (kho, đã duyệt) -> fig/{f}.tex'); continue
        if v['mau_hinh'] in ('phang', 'khoi_tron'):                                    # [24c] chạy lô: hình phang lỗi không dừng cả lô
            try: tex = mau_phang(pkg, f, v, kt, de)
            except SystemExit as e: print(f'  CHƯA ĐẠT — {str(e).removeprefix("dung: ")}'); hong.append(f); kqs[f] = dict(trang_thai='loi', mau=v['mau_hinh'], qa=list(QA)); ghi_thu(cfg, f, v['mau_hinh'], 'LỖI: ' + str(e)[:200]); continue
        else:
            try: tex = MAU[v['mau_hinh']](pkg, f, v, kt, de)
            except SystemExit as e: ghi_thu(cfg, f, v['mau_hinh'], 'LỖI: ' + str(e)[:200]); raise      # khai sai cú pháp (lỗi khác) không tính là đã thử
        (pkg / 'fig').mkdir(exist_ok=True); (pkg / 'fig' / f'{f}.tex').write_text(tex, encoding='utf-8')
        so_sanh(pkg, f, kt); kqs[f] = dict(trang_thai='dat', mau=v['mau_hinh'], qa=list(QA), **dau(tex), **goc_sai(v, QA)); ghi_thu(cfg, f, v['mau_hinh'], 'DỰNG ĐƯỢC'); print(f'  ĐẠT -> fig/{f}.tex · xem QA/dung/SO_SANH_{f}.png')
    (pkg / 'QA' / 'dung').mkdir(parents=True, exist_ok=True); kp = pkg / 'QA' / 'dung' / 'ket_qua.yaml'
    cu = (yaml.safe_load(kp.read_text(encoding='utf-8')) or {}) if kp.exists() else {}; cu.update(kqs)
    kp.write_text(yaml.safe_dump(cu, allow_unicode=True, sort_keys=True), encoding='utf-8')
    n = sum(len(k.get('qa', [])) for k in kqs.values())
    if hong: die(f'{len(hong)}/{len(kqs)} hình CHƯA ĐẠT: {",".join(hong)} — sửa dung.yaml theo dòng CHƯA ĐẠT của từng hình rồi chạy lại đúng các hình đó')
    print(f'\ndung: {sum(k["trang_thai"] == "dat" for k in kqs.values())}/{len(kqs)} hình dựng xong, {n} dòng QA -> QA/dung/ket_qua.yaml')


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    if len(sys.argv) >= 3 and sys.argv[1] in ('lam', 'nhap', 'nap'):         # [25a] hình phẳng: máy đọc ảnh, model chỉ trả lời câu ngắn
        import viec_hinh; sys.modules['dung'] = sys.modules['__main__']; viec_hinh.main(); sys.exit(0)
    if len(sys.argv) < 3 or sys.argv[1] not in ('goi_y', 've'): die(__doc__)
    ar = sys.argv[2:]; g = lambda k: pathlib.Path(ar[ar.index(k) + 1]) if k in ar else None
    pkg = pathlib.Path(ar[0]); cfg = g('--cfg') or pkg / 'cfg'; rest = [x for i, x in enumerate(ar[1:], 1) if not x.startswith('--') and not ar[i - 1].startswith('--')]
    if sys.argv[1] == 'goi_y': cmd_goi_y(pkg, cfg, g('--docx'))
    else: cmd_ve(pkg, cfg, rest[0].split(',') if rest else None)
