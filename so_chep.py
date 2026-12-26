#!/usr/bin/env python3
r"""so_chep.py — [26b] bản gõ lại có ĐÚNG NHƯ BẢN GỐC không: so chữ, số, tên điểm, dấu, ngoặc THEO THỨ TỰ; bản gốc là ảnh quét thì đọc bằng OCR.

  python3 so_chep.py GOC.pdf BANGO.pdf [--trang 1-2] [--khai chep.yaml] [--out QA_CHEP]
  python3 so_chep.py dotbien GOC.pdf BANGO.pdf [--trang 1-2]     # cài lỗi giả vào bản gõ, đo tỉ lệ bắt được

Đọc bản gốc nhiều lượt (lớp chữ nếu có + 3 lượt tesseract khác cấu hình); chỗ có MỘT lượt khớp bản gõ thì coi là khớp,
trừ khi hai lượt OCR khác cùng đọc ra một ký hiệu khác.
Bản gõ luôn đọc từ lớp chữ PDF; nên dùng bản học sinh (bản có lời giải: phần "Lời giải" tự bỏ, hình trong đó vẫn bị đếm). Hình (cụm nét lớn) được che, xếp cặp ở cuối SOI.png.
Kết quả: vài dòng trên màn hình + OUT/SOI.png (gốc | bản gõ, chỉ các dòng cần nhìn). Model chỉ mở MỘT ảnh này:
  LỆCH   chưa lượt nào khớp -> nhìn SOI.png: chép sai -> sửa bản gõ; máy đọc nhầm -> khai ĐÚNG dòng đó vào chep.yaml ("khóa": "lý do")
  MŨ     dòng có số mũ/chỉ số OCR không đọc được -> nhìn SOI.png (máy không kết luận)
Không có cách khai bỏ cả câu. Lỗi toán sẵn có trong đề KHÔNG xét ở đây (kiem_de.py) và không tự sửa: báo người dùng.
Mã thoát: 0 = không còn LỆCH chưa khai · 1 = còn LỆCH · 4 = không so được (thiếu tesseract/tiếng Việt, bản gõ không có chữ).
"""
import argparse, collections, concurrent.futures as cf, csv, difflib, io, pathlib, re, shutil, subprocess, sys, tempfile, unicodedata

RX_TOK = re.compile(r'\d+(?:,\d+)?|[^\W\d_]+|[=<>≤≥≠≈∈∉⊂∪∩+\-()\[\]{}%/⊥]')
RX_NHAN = re.compile(r'^\W?(Câu|Bài)\s*(\d+)\s*[.:]')
RX_LG = re.compile(r'^(?:Lời\s+giải|LỜI\s+GIẢI|Hướng\s+dẫn\s+(?:giải|chấm))\b|(?:Lời giải|LỜI GIẢI)\W*$')
RX_PHAN = re.compile(r'^(?:PHẦN|Phần)\s+(?:IV|III|II|I)\b')
SYMBOL = {0xA3: '≤', 0xB3: '≥', 0xB9: '≠', 0xCE: '∈', 0xCF: '∉', 0xC8: '∪', 0xC7: '∩', 0xCC: '⊂', 0xBB: '≈', 0x5E: '⊥'}   # phông Symbol của MathType
LUOT = [(300, 4), (300, 6), (400, 4)]
Tu = collections.namedtuple('Tu', 't chuan trang hop mu')          # hop = (x0, y0, x1, y1) điểm pt


def chuan(w):
    """khóa so: bỏ dấu thanh, hoa/thường của TỪ (OCR hay nhầm dấu); ký hiệu, số, tên điểm giữ nguyên"""
    if len(w) >= 2 and any(c.islower() for c in w):
        return ''.join(c for c in unicodedata.normalize('NFD', w.lower().replace('đ', 'd')) if not unicodedata.combining(c))
    return w


def tach(s):
    s = unicodedata.normalize('NFC', re.sub('[ˆ˜˙→]', '', ''.join(SYMBOL.get(ord(c) - 0xF000, chr(ord(c) - 0xF000)) if 0xF020 <= ord(c) <= 0xF0FF else c for c in s)))
    for a, b in (('−', '-'), ('–', '-'), ('—', '-'), ('∥', '//'), ('||', '//'), ('⩽', '≤'), ('⩾', '≥')): s = s.replace(a, b)
    if re.fullmatch(r'[a-d][.)]', s): s = s[0]                      # nhãn ý: a) = a.
    return RX_TOK.findall(re.sub(r'-{2,}', ' ', s))


def gop(ts):
    """tên hình rời chữ (M NP Q) -> MNPQ: chỉ gộp các cụm CHỮ HOA dính sát nhau"""
    out = []
    for w in ts:
        if out and re.fullmatch('[A-Z]+', w.t) and re.fullmatch('[A-Z]+', out[-1].t) and w.trang == out[-1].trang \
                and abs(w.hop[1] - out[-1].hop[1]) < 4 and w.hop[0] - out[-1].hop[2] < 2.2:
            p = out.pop(); t = p.t + w.t; out.append(Tu(t, chuan(t), p.trang, (p.hop[0], min(p.hop[1], w.hop[1]), w.hop[2], max(p.hop[3], w.hop[3])), False))
        else: out.append(w)
    return out


# ---------------------------------------------------------------- hình
def khung_hinh(anh, dpi):
    """cụm nét lớn (không phải chữ, gạch phân số, ngoặc hệ, bảng kẻ) -> [(x0,y0,x1,y1)] pt"""
    import cv2, numpy as np
    k = dpi / 72; b = (anh < 150).astype('uint8'); H, W = b.shape
    n, _, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8); hop = []
    for x, y, w, h, _ in st[1:]:
        if w > .93 * W or h > .9 * H or h < 28 * k or w < 22 * k: continue
        o = b[y:y + h, x:x + w]
        ngang = cv2.morphologyEx(o, cv2.MORPH_OPEN, np.ones((1, max(3, int(.8 * w))), 'uint8')); doc = cv2.morphologyEx(o, cv2.MORPH_OPEN, np.ones((max(3, int(.8 * h)), 1), 'uint8'))
        dem = lambda v: int(((v[1:] > 0) & (v[:-1] == 0)).sum() + (v[0] > 0))
        if dem(ngang.max(1)) >= 2 and doc.max(0)[int(.08 * w):int(.9 * w)].any(): continue                   # bảng kẻ: chữ trong bảng VẪN so
        hop.append([x / k, y / k, (x + w) / k, (y + h) / k])
    doi = True
    while doi:
        doi = False
        for i in range(len(hop)):
            for j in range(i + 1, len(hop)):
                a, c = hop[i], hop[j]
                if not (a[2] + 20 < c[0] or c[2] + 20 < a[0] or a[3] + 20 < c[1] or c[3] + 20 < a[1]):
                    hop[i] = [min(a[0], c[0]), min(a[1], c[1]), max(a[2], c[2]), max(a[3], c[3])]; del hop[j]; doi = True; break
            if doi: break
    return sorted(([x0, y0, x1, y1] for x0, y0, x1, y1 in hop), key=lambda h: (h[1], h[0]))


def trong(h, hop, le=0): return any(o[0] - le <= (h[0] + h[2]) / 2 <= o[2] + le and o[1] - le <= (h[1] + h[3]) / 2 <= o[3] + le for o in hop)


def noi_nhan(hop, tu):
    """nới khung ra các nhãn ngắn đứng riêng (tên điểm, số đo, tên trục) quanh hình"""
    for o in hop:
        for _ in range(2):
            for w in tu:
                h = w.hop
                if trong(h, [o]) or not trong(h, [o], 24): continue
                day, moi = [w], True                               # cụm chữ liền nhau: quá 2 từ là dòng văn bản, không phải nhãn
                while moi and len(day) <= 2:
                    moi = [u for u in tu if u not in day and any(abs((u.hop[1] + u.hop[3]) / 2 - (d.hop[1] + d.hop[3]) / 2) < 5 and (-1 <= d.hop[0] - u.hop[2] < 8 or -1 <= u.hop[0] - d.hop[2] < 8) for d in day)]
                    day += moi
                if len(day) <= 2 and len(w.t) <= 5: o[:] = [min(o[0], h[0]), min(o[1], h[1]), max(o[2], h[2]), max(o[3], h[3])]
    return hop


# ---------------------------------------------------------------- đọc
def anh_trang(pdf, trang, dpi, td):
    import cv2
    f = pathlib.Path(td) / ('%s_%d_%d' % (pathlib.Path(pdf).stem[:20].replace(' ', '_'), dpi, trang))
    if not f.with_suffix('.png').exists():
        subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(trang), '-l', str(trang), '-gray', '-png', '-singlefile', str(pdf), str(f)], check=True)
    return cv2.imread(str(f) + '.png', 0)


def ocr(anh, trang, dpi, psm, hop):
    import cv2
    a = anh.copy(); k = dpi / 72
    for o in hop: cv2.rectangle(a, (int(o[0] * k) - 3, int(o[1] * k) - 3), (int(o[2] * k) + 3, int(o[3] * k) + 3), 255, -1)
    r = subprocess.run(['tesseract', '-', '-', '-l', 'vie', '--psm', str(psm), '--dpi', str(dpi), 'tsv'], input=cv2.imencode('.png', a)[1].tobytes(), capture_output=True)
    out = []; dong = {}
    for d in csv.DictReader(io.StringIO(r.stdout.decode('utf-8', 'ignore')), delimiter='\t', quoting=csv.QUOTE_NONE):
        if d['level'] != '5' or not (d['text'] or '').strip(): continue
        x, y, w, h = (int(d[c]) / k for c in ('left', 'top', 'width', 'height'))
        out.append((d['text'], trang, (x, y, x + w, y + h), (d['block_num'], d['par_num'], d['line_num'])))
    for t, _, h, l in out: dong.setdefault(l, []).append((t, h))
    return [(trang, ' '.join(t for t, _ in v), v) for v in dong.values()]


def lop_chu(pdf, trang, hop):
    """-> dòng chữ từ lớp chữ PDF; số mũ/chỉ số tách riêng (cỡ chữ < 80% cỡ của trang)"""
    import pdfplumber
    with pdfplumber.open(pdf) as d: pg = d.pages[trang - 1]; ws = pg.extract_words(x_tolerance=1.5, extra_attrs=['size', 'fontname']); H = float(pg.height)
    ws = [w for w in ws if not re.search('CMEX|MTExtra|MT-?Extra', w['fontname'])]            # mảnh ngoặc lớn, mũi tên
    if not ws: return []
    co = collections.Counter(round(w['size']) for w in ws for _ in w['text']).most_common(1)[0][0]; dong = []
    for w in sorted(ws, key=lambda w: (w['size'] < .8 * co, w['bottom'])):
        h = (w['x0'], w['top'], w['x1'], w['bottom'])
        if trong(h, hop) or h[1] > .945 * H or h[3] < .04 * H: continue
        nho = w['size'] < .8 * co; giua = (h[1] + h[3]) / 2
        l = min((l for l in dong if abs(l[0] - giua) <= (9 if nho else 3.5)), key=lambda l: abs(l[0] - giua), default=None)
        if l is None: l = [giua, []]; dong.append(l)
        l[1].append((w['text'], h, nho))
    out = []
    for _, v in sorted(dong, key=lambda l: l[0]):
        gach = lambda x: re.fullmatch(r'[−\-–→]+', x[0])                       # mũi tên vectơ ghép từ −, →: nằm CHỒNG trên chữ (dấu trừ thật thì không)
        v = [(re.sub(r'\(cid:\d+\)', '', x[0]), *x[1:]) for x in v if not (gach(x) and ('→' in x[0] or any(not gach(u) and u[1][0] < x[1][2] - .5 and x[1][0] < u[1][2] - .5 for u in v)))]
        v = [x for x in v if x[0]]
        if not v: continue
        v.sort(key=lambda x: x[1][0]); g = []
        for x in v:                                        # số thập phân bị tách vì dấu phẩy khác phông: 2 | , | 4
            if g and g[-1][2] == x[2] and re.search(r'\d,?$', g[-1][0]) and re.match(r'[\d,]', x[0]) and x[1][0] - g[-1][1][2] < 1:
                u = g.pop(); x = (u[0] + x[0], (u[1][0], min(u[1][1], x[1][1]), x[1][2], max(u[1][3], x[1][3])), x[2])
            g.append(x)
        out.append((trang, ' '.join(x[0] for x in g), g))
    return out


def thanh_cau(dong, bo_lg):
    """dòng -> [(nhãn, [Tu])] theo thứ tự; phần trước câu đầu có nhãn 'đầu đề'"""
    cau = [('đầu đề', [])]; lg = False
    for trang, s, v in dong:
        m = RX_NHAN.match(s.strip())
        if m: cau.append(('%s %s' % (m.group(1), m.group(2)), [])); lg = False
        elif RX_PHAN.match(s.strip()): lg = False
        elif bo_lg and RX_LG.search(s.strip()): lg = True
        if lg: continue
        for x in v:
            for t in tach(x[0]): cau[-1][1].append(Tu(t, chuan(t), trang, x[1], len(x) > 2 and x[2]))
    return [(n, gop(ts)) for n, ts in cau]


def doc(goc, ban, trang, td):
    """-> (các lượt đọc gốc, bản gõ, hình gốc, hình bản)"""
    import pdfplumber
    with pdfplumber.open(goc) as d: tg = trang or list(range(1, len(d.pages) + 1)); co_chu = {p: len(d.pages[p - 1].extract_words()) > 15 for p in tg}
    with pdfplumber.open(ban) as d: nb = len(d.pages)
    ha, hb = {}, {}; tho = lambda dong: [Tu(x[0], x[0], p, x[1], False) for p, _, v in dong for x in v]
    for p in range(1, nb + 1): hb[p] = noi_nhan(khung_hinh(anh_trang(ban, p, 150, td), 150), tho(lop_chu(ban, p, [])))
    db = [l for p in range(1, nb + 1) for l in lop_chu(ban, p, hb[p])]
    lap = collections.Counter((s, round(v[0][1][1])) for _, s, v in db)                  # đầu/chân trang: cùng chữ, cùng chỗ ở ≥ 2 trang
    B = thanh_cau([l for l in db if lap[(l[1], round(l[2][0][1][1]))] < 2], True)
    def mot(p):
        a = anh_trang(goc, p, 300, td); h = khung_hinh(a, 300)
        ha[p] = noi_nhan(h, tho(ocr(a, p, 300, 11, []))) if h else h
        return p, [ocr(anh_trang(goc, p, d, td), p, d, m, ha[p]) for d, m in LUOT] + ([lop_chu(goc, p, ha[p])] if co_chu[p] else [])
    with cf.ThreadPoolExecutor(2) as ex: kq = dict(ex.map(mot, tg))
    A = []
    for i in range(len(LUOT) + 1):
        d = [l for p in tg if i < len(kq[p]) for l in kq[p][i]]
        if d: A.append(thanh_cau(d, True))
    return A, B, ha, hb


# ---------------------------------------------------------------- so
def canh(A, B):
    """một lượt đọc ↔ bản gõ: -> (tập chỉ số B khớp, {chỗ trước B[j]: từ gốc thừa}, {j: từ gốc gần nhất}); so trong từng câu khi nhãn hai bên trùng nhau"""
    fb = [w for _, ts in B for w in ts]; khop, thua, gan, thay = set(), {}, {}, set()
    sa = lambda s: [n.split()[-1] for n, _ in s]
    if sa(A) == sa(B): cap = [(a[1], b[1]) for a, b in zip(A, B)]
    else: cap = [([w for _, ts in A for w in ts], fb)]
    goc = 0
    for a, b in cap:
        for op, i, j, k, l in difflib.SequenceMatcher(None, [w.chuan for w in a], [w.chuan for w in b], autojunk=False).get_opcodes():
            for t in range(k, l): gan[goc + t] = a[min(i + (t - k), max(i, j - 1), len(a) - 1)] if a else None
            if op == 'replace' and j - i == l - k: thay.update(range(goc + k, goc + l))
            if op == 'equal': khop.update(range(goc + k, goc + l))
            elif i < j:
                x, y = a[i:j], b[k:l]                    # chữ dính/tách (mứcTốt | mức Tốt), dấu thanh: ghép lại mà bằng nhau -> khớp
                if ''.join(chuan(w.t.lower() + 'a')[:-1] for w in x) == ''.join(chuan(w.t.lower() + 'a')[:-1] for w in y): khop.update(range(goc + k, goc + l))
                else: thua[goc + k] = (x, goc + l)
        goc += len(b)
    return khop, thua, gan, thay


def cung_loai(a, b):
    k = lambda t: 'số' if t[0].isdigit() else 'tên' if re.fullmatch('[A-Z]{1,5}', t) else 'từ' if t.isalpha() else 'dấu'
    return k(a) == k(b)


def so(A, B):
    """-> (lệch [(khóa, câu, gốc, bản, Tu gốc, Tu bản)], dòng số mũ [(câu, Tu gốc, Tu bản)])"""
    kq = [canh(a, B) for a in A]; fb = [w for _, ts in B for w in ts]; ten = [n for n, ts in B for _ in ts]
    khop = set().union(*(k[0] for k in kq))
    for j in list(khop):                                  # một lượt OCR đọc nhầm TRÙNG với lỗi chép (E -> F): hai lượt khác cùng đọc ra ký hiệu khác -> vẫn báo
        co = [i for i, x in enumerate(kq) if j in x[0]]
        if len(co) == 1 and co[0] < len(LUOT) and len(kq) >= len(LUOT):
            khac = collections.Counter(x[2][j].chuan for i, x in enumerate(kq) if i != co[0] and j in x[3] and x[2].get(j) and cung_loai(x[2][j].t, fb[j].t))
            if khac and khac.most_common(1)[0][1] >= 2: khop.discard(j)
    lech, mu = [], []; j = 0
    while j < len(fb):
        if j in khop: j += 1; continue
        k = j
        while k < len(fb) and k not in khop and ten[k] == ten[j]: k += 1
        if ten[j] != 'đầu đề':
            that = [w for w in fb[j:k] if not w.mu]
            g = next((x[2][j] for x in kq if x[2].get(j)), None); goc = []
            for x in kq:
                for vt, (ts, ket) in x[1].items():
                    if vt < k and ket > j or vt == j: goc = goc or ts
            if that: lech.append((ten[j], ' '.join(w.t for w in goc), ' '.join(w.t for w in fb[max(0, j - 1):j]) + ' «' + ' '.join(w.t for w in fb[j:k]) + '»', goc[0] if goc else g, fb[j]))
            else: mu.append((ten[j], g, fb[j]))
        j = k
    # gốc có mà bản gõ thiếu: mọi lượt OCR (hoặc lớp chữ) đều có từ thừa ở cùng chỗ, bản gõ không có gì
    for vt, (ts, ket) in kq[0][1].items():
        if vt != ket or vt >= len(ten) + 1: continue
        chung = [w for w in ts if (len(w.t) > 1 or w.t in '<>≤≥=+-' or w.t.isalnum()) and all(any(w.chuan == u.chuan for v2, (t2, _) in x[1].items() if abs(v2 - vt) <= 1 for u in t2) for x in kq[1:])]
        c = ten[min(vt, len(ten) - 1)] if vt == 0 or vt >= len(ten) else ten[vt - 1]
        if chung and c != 'đầu đề': lech.append((c, ' '.join(w.t for w in chung), 'thiếu sau «%s»' % ' '.join(w.t for w in fb[max(0, vt - 3):vt]), chung[0], fb[max(0, vt - 1)]))
    lech = [('%s | %s | %s' % (c, g or '∅', b.strip()), c, g, b, x, y) for c, g, b, x, y in lech]
    return lech, mu


# ---------------------------------------------------------------- ảnh soi
def to_soi(goc, ban, lech, mu, ha, hb, out, td):
    import cv2, numpy as np
    R = 110; k = R / 72; hang, da = [], set(); RONG = 700
    def dai(pdf, p, y0, y1, x0=0, x1=None):
        a = anh_trang(pdf, p, R, td); v = a[max(0, int(y0 * k)):int(y1 * k) + 1, int(x0 * k):int(x1 * k) if x1 else None]
        cot = np.where(v.min(0) < 150)[0]
        if len(cot): v = v[:, max(0, cot[0] - 6):cot[-1] + 8]
        if v.shape[1] > RONG: v = cv2.resize(v, (RONG, max(1, int(v.shape[0] * RONG / v.shape[1]))), interpolation=cv2.INTER_AREA)
        return v
    def ghep(nh, a, b):
        h = max(a.shape[0], b.shape[0], 16) + 4; c = np.full((h, 2 * RONG + 80), 255, 'uint8')
        c[2:2 + a.shape[0], 60:60 + a.shape[1]] = a; c[2:2 + b.shape[0], RONG + 74:RONG + 74 + b.shape[1]] = b
        c[:, RONG + 66] = 0; c[-1] = 200; cv2.putText(c, nh, (2, 15), cv2.FONT_HERSHEY_SIMPLEX, .42, 0, 1); hang.append(c)
    trong_ = np.full((16, 10), 255, 'uint8')
    for loai, ds in (('L', [(i + 1, x[4], x[5]) for i, x in enumerate(lech)]), ('mu', [(0, x[1], x[2]) for x in mu])):
        for i, x, y in ds:
            kh = (y.trang, round((y.hop[1] + y.hop[3]) / 12))
            if loai == 'mu' and (kh in da or (kh[0], kh[1] - 1) in da or (kh[0], kh[1] + 1) in da): continue
            if loai == 'L' and kh in da: continue                     # nhiều chỗ lệch cùng dòng: một ảnh
            da.add(kh); f = lambda pdf, w: dai(pdf, w.trang, (w.hop[1] + w.hop[3]) / 2 - 13, (w.hop[1] + w.hop[3]) / 2 + 13) if w else trong_
            ghep('L%d' % i if i else 'mu', f(goc, x), f(ban, y))
    fa, fb = ([(p, o) for p in sorted(h) for o in h[p]] for h in (ha, hb))
    for i in range(max(len(fa), len(fb))):
        c = lambda pdf, L: dai(pdf, L[i][0], L[i][1][1] - 14, L[i][1][3] + 14, max(0, L[i][1][0] - 14), L[i][1][2] + 14) if i < len(L) else trong_
        ghep('H%d' % (i + 1), c(goc, fa), c(ban, fb))
    if hang: cv2.imwrite(str(out), np.vstack(hang))
    return len(fa), len(fb), sum(1 for _ in hang)


def chay(goc, ban, trang=None, khai=None, out=None, anh=True):
    """-> {'lech': [khóa chưa khai], 'khai': n, 'mu': n, 'tong': số câu, 'hinh': (gốc, bản)}"""
    if not shutil.which('tesseract') or 'vie' not in subprocess.run(['tesseract', '--list-langs'], capture_output=True, text=True).stdout.split():
        return {'loi': 'thiếu tesseract hoặc gói tiếng Việt (apt install tesseract-ocr tesseract-ocr-vie)'}
    with tempfile.TemporaryDirectory() as td:
        A, B, ha, hb = doc(goc, ban, trang, td)
        if sum(len(t) for _, t in B) < 10 or not A: return {'loi': 'không đọc được chữ (bản gõ phải có lớp chữ)'}
        lech, mu = so(A, B); kh = {re.sub(r'\s+', ' ', str(k)).strip() for k in (khai or {})}
        con = [x for x in lech if x[0] not in kh]; r = {'lech': [x[0] for x in con], 'khai': len(lech) - len(con), 'mu': len(mu), 'tong': len(B) - 1, 'tu': sum(len(t) for _, t in B),
                                                       'thua_khai': sorted(kh - {x[0] for x in lech}), 'hinh': (sum(map(len, ha.values())), sum(map(len, hb.values())))}
        na, nb = [n.split()[-1] for n, _ in A[0][1:]], [n.split()[-1] for n, _ in B[1:]]
        if na != nb and all([n.split()[-1] for n, _ in a[1:]] != nb for a in A): r['nhan'] = (na, nb)
        if out and anh: out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); to_soi(goc, ban, con, mu, ha, hb, out / 'SOI.png', td); r['anh'] = str(out / 'SOI.png')
    return r


# ---------------------------------------------------------------- đo bằng lỗi giả
def dot_bien(B):
    """sinh lỗi giả có hệ thống (cố định, không ngẫu nhiên) -> [(nhóm, vị trí, bản hỏng)]"""
    DOI = {'lớn': 'nhỏ', 'nhỏ': 'lớn', 'nhiều': 'ít', 'ít': 'nhiều', 'trung': 'trọng', 'vuông': 'nhọn', 'nhọn': 'vuông', 'cân': 'đều', 'thoi': 'vuông', 'không': 'có', 'dương': 'âm', 'âm': 'dương', 'đúng': 'sai', 'sai': 'đúng', 'phân': 'trung', 'song': 'vuông'}
    KH = {'<': '>', '>': '<', '≤': '<', '≥': '>', '+': '-', '-': '+', '(': '[', '[': '(', '∈': '∉', '∪': '∩', '∩': '∪', '⊂': '∈'}
    fl = [(c, i) for c, (n, ts) in enumerate(B) if n != 'đầu đề' for i in range(len(ts))]; ra, dem = [], collections.Counter()
    def them(nh, c, i, moi, n=1, toi_da=15):
        if dem[nh] >= toi_da: return
        dem[nh] += 1; X = [(m, list(ts)) for m, ts in B]; w = X[c][1][i]; X[c][1][i:i + n] = [Tu(t, chuan(t), w.trang, w.hop, w.mu) for t in moi]; ra.append((nh, c, i, X))
    for c, i in fl:
        w = B[c][1][i]; t = w.t
        if w.mu: them('số mũ', c, i, [str(int(t) + 1)] if t.isdigit() else ['9'])
        elif t.lower() in DOI: them('chữ', c, i, [DOI[t.lower()]]); them('bỏ chữ', c, i, [])
        elif re.fullmatch(r'\d+(,\d+)?', t): them('số', c, i, [t[:-1] + str((int(t[-1]) + 1) % 10)])
        elif re.fullmatch('[A-Z]{1,4}', t): them('tên điểm', c, i, [t[:-1] + ('H' if t[-1] != 'H' else 'K')])
        elif t in KH: them('dấu', c, i, [KH[t]])
    return ra


def lam_dotbien(goc, ban, trang):
    with tempfile.TemporaryDirectory() as td:
        A, B, _, _ = doc(goc, ban, trang, td)
    nen = collections.Counter(x[0] for x in so(A, B)[0]); kq = collections.OrderedDict()
    for nh, c, i, X in dot_bien(B):
        r = kq.setdefault(nh, [0, 0]); r[0] += 1; r[1] += bool(collections.Counter(x[0] for x in so(A, X)[0]) - nen)
    print('báo động nền: %d · ' % sum(nen.values()) + ' · '.join('%s %d/%d' % (k, v[1], v[0]) for k, v in kq.items()))
    return kq


def selftest(thay):
    """thay = [[cũ, mới], ...]: PDF nhỏ -> ảnh quét; bản gõ đúng, rồi từng bản gõ sai -> câu có lệch"""
    from PIL import Image
    than = r"""\textbf{Câu 1.} Một mảnh vườn hình chữ nhật có chu vi bằng 60 mét. Tìm chiều dài để diện tích đạt giá trị lớn nhất.

\textbf{Câu 2.} Cho tam giác nhọn $ABC$ có $AB<AC$, đường phân giác $AD$. Qua $D$ kẻ đường thẳng song song với $AC$ cắt $AB$ tại $E$.

\textbf{Câu 3.} Biết $AM = 2{,}4$ m và $MC = 2{,}9$ m. Tính độ dài đoạn thẳng $AC$, không làm tròn kết quả.
"""
    dau = r"\documentclass[12pt,a4paper]{article}\usepackage[margin=2cm]{geometry}\usepackage{fontspec,amsmath}\setlength{\parindent}{0pt}\setlength{\parskip}{8pt}\pagestyle{empty}\begin{document}"
    out = []
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        def dung(ten, t):
            (td / (ten + '.tex')).write_text(dau + t + r'\end{document}', encoding='utf-8')
            subprocess.run(['xelatex', '-interaction=nonstopmode', ten + '.tex'], cwd=td, stdout=subprocess.DEVNULL); return td / (ten + '.pdf')
        g = dung('goc', than); subprocess.run(['pdftoppm', '-r', '200', '-png', '-singlefile', str(g), str(td / 'q')], check=True); Image.open(td / 'q.png').convert('L').save(td / 'quet.pdf', resolution=200)
        def lech(ten, t):
            r = chay(td / 'quet.pdf', dung(ten, t), anh=False); return collections.Counter(x for x in r['lech']) if 'loi' not in r else r['loi']
        nen = lech('dung', than)
        if isinstance(nen, str): return nen
        out.append('nền %s' % ('sạch' if len(nen) <= 2 else 'NHIỀU BÁO GIẢ %d' % len(nen)))
        for i, (a, b) in enumerate(thay):
            assert a in than, a
            out.append('%s -> %s: %s' % (a, b or '∅', ','.join(sorted({x.split(' | ')[0] for x in lech('sai%d' % i, than.replace(a, b, 1)) - nen})) or 'LỌT'))
    return ' | '.join(out)


def trang_so(s):
    if not s: return None
    r = []
    for p in s.split(','): a, _, b = p.partition('-'); r += range(int(a), int(b or a) + 1)
    return r


def main():
    db = sys.argv[1:2] == ['dotbien']
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('goc'); ap.add_argument('ban'); ap.add_argument('--trang'); ap.add_argument('--khai'); ap.add_argument('--out', default='QA_CHEP')
    a = ap.parse_args(sys.argv[2:] if db else None)
    if db: lam_dotbien(a.goc, a.ban, trang_so(a.trang)); return
    khai = {}
    if a.khai and pathlib.Path(a.khai).exists():
        import yaml; khai = yaml.safe_load(pathlib.Path(a.khai).read_text(encoding='utf-8')) or {}
    r = chay(a.goc, a.ban, trang_so(a.trang), khai, a.out)
    if 'loi' in r: print('so_chep KHÔNG SO ĐƯỢC: ' + r['loi']); sys.exit(4)
    if 'nhan' in r: print('NHÃN CÂU KHÁC: gốc %s | bản gõ %s' % tuple(' '.join(x) for x in r['nhan']))
    if r['hinh'][0] != r['hinh'][1]: print('SỐ HÌNH: gốc %d | bản gõ %d (xem SOI.png)' % r['hinh'])
    for i, x in enumerate(r['lech'], 1): print('L%d  %s' % (i, x))
    for x in r['thua_khai']: print('KHAI THỪA (không còn lệch, xóa đi): ' + x)
    print('so_chep: %d câu, %d từ/ký hiệu, %d LỆCH, %d đã khai, %d chỗ số mũ/chỉ số xem mắt, %d hình -> %s' % (r['tong'], r['tu'], len(r['lech']), r['khai'], r['mu'], r['hinh'][1], r.get('anh')))
    sys.exit(1 if r['lech'] else 0)


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    main()
