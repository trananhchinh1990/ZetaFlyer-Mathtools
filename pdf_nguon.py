#!/usr/bin/env python3
"""pdf_nguon.py — [09a] NGUỒN CHỈ CÓ PDF (không có .docx): PDF -> gói V1 như run_all, rồi onepass chạy tiếp như đường Word.

Ba lệnh (onepass tự gọi khi tham số nguồn là .pdf; gọi tay cũng được):
  quet SRC.pdf WORK                quét cấu trúc: khối đề (ĐỀ SỐ nn), PHẦN, Câu, Lời giải, bảng đáp án, hình
                                   -> WORK/QUET.md, WORK/cau/<KHOI>_<TN03>.png (ảnh từng câu, 200 dpi: ĐỌC CÔNG THỨC Ở ĐÂY),
                                      WORK/khung/<KHOI>.txt (khung nguon.txt: đáp án máy đọc + chữ thô `%%`), WORK/hinh.yaml,
                                      WORK/HINH.png (tờ ảnh mọi hình, tên in trên ảnh), WORK/cau.json
  v1   SRC.pdf CFG OUT/<tên>_V1    CFG/nguon.txt (model viết, cú pháp dưới) -> V1/main.tex (định dạng walk.py), media/fig/FIGnnn.png
                                   (cắt từ PDF 300 dpi), QA/fig_crops.json, QA/REPORT.md, main.pdf, QA/PDF_KIEM.md
  kiem SRC.pdf GOI --khoi KHOI     so TỪNG CÂU phần đề (số, dấu −, ≤ ≥ < > = ≠ ∈ ⊂ ∪ ∩ √ ∞ %) của PDF nguồn với GOI/main.pdf;
                                   chữ trong khung hình bị loại; đáp án so với bảng đáp án nguồn -> GOI/QA/PDF_KIEM.md

Cú pháp CFG/nguon.txt (một khối đề = một gói):
  #khoi 01                         khối trong QUET.md (bắt buộc)
  #tieude ĐỀ KIỂM TRA ... ĐỀ SỐ 01  dòng tiêu đề (có thể nhiều dòng #tieude)
  #S1 \\textbf{PHẦN I.} ...         dòng tiêu đề mục, in trước câu đầu tiên của loại tương ứng (S1 TN, S2 DS, S3 TLN, S4 TL)
  @TN 3 ans=B [change=A1:mô_tả]    câu (TN|DS|TLN|TL) số N; ans: TN chữ cái, DS 'ĐSĐS', TLN giá trị (phẩy thập phân viết 1,5)
  (đề, LaTeX, công thức $...$ hoặc $$...$$; đoạn cách nhau một dòng trống)
  @A ... @B ... @C ... @D ...      phương án (TN)   ·   @a ... @d ...  ý a)–d) (DS)
  @FIG ten                         hình (ten trong WORK/hinh.yaml) — đặt ở đề hoặc lời giải
  @T [cols=|c|c|]  …hàng a | b | c…  @/T    bảng
  @S                               bắt đầu lời giải (DS: mỗi ý kết luận "a) Đúng." / "b) Sai."; TN: "Chọn đáp án B.")
  %% ...                           chữ thô máy chép từ PDF — PHẢI xoá hết trước v1 (còn -> CHẶN)
Model ĐỌC ảnh WORK/cau/*.png, không chép chữ thô (pdftotext làm rơi chỉ số, mũi tên vectơ, căn).
"""
import argparse, collections, hashlib, json, pathlib, re, shutil, subprocess, sys

T = pathlib.Path(__file__).resolve().parent
KINDS = {'TN': ('S1', 'trac_nghiem_4pa'), 'DS': ('S2', 'dung_sai'), 'TLN': ('S3', 'tra_loi_ngan'), 'TL': ('S4', 'tu_luan')}
PART_KIND = {'I': 'TN', 'II': 'DS', 'III': 'TLN', 'IV': 'TL'}
SYM = '≤≥<>=≠∈∉⊂⊆∪∩∅∞π%−'
RX_KHOI = re.compile(r'(?:ĐỀ|Đề)\s+(?:SỐ|số)\s*(\d+)')
RX_PHAN = re.compile(r'^(?:PHẦN|Phần)\s+(IV|III|II|I)\b')
RX_CAU = re.compile(r'^[(\[{|]?\s*Câu\s*(\d+)\s*[.:]')
RX_BAI = re.compile(r'^\s*Bài\s*(\d+)\s*[.:]')     # [26b] đề THCS: "Bài 1." (chỉ dùng khi file không có nhãn "Câu")
RX_LG = re.compile(r'^(?:Lời\s+giải|LỜI\s+GIẢI|Hướng\s+dẫn\s+giải)\b')
RX_BANG = re.compile(r'BẢNG\s+ĐÁP\s+ÁN')
PRE = r'''\documentclass[12pt,a4paper]{article}
\usepackage[paperwidth=21.00cm,paperheight=29.70cm,top=1.50cm,bottom=1.50cm,left=1.50cm,right=1.50cm,headheight=15pt,headsep=4pt,footskip=16pt]{geometry}
\usepackage{fancyhdr,lastpage}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}
\fancyfoot[C]{\thepage}
\usepackage{fontspec}
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\IfFontExistsTF{Liberation Serif}{\setmainfont{Liberation Serif}}{\setmainfont{Latin Modern Roman}}}
\usepackage{amsmath,amssymb,mathtools,mathrsfs}
\usepackage{graphicx}
\usepackage{enumitem}
\usepackage[export]{adjustbox}
\usepackage{longtable,booktabs,array,calc,diagbox}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\setkeys{Gin}{max width=\linewidth,keepaspectratio}
\providecommand{\tightlist}{}
\begin{document}
'''


# ---------------------------------------------------------------- đọc PDF
def lines_of(page):
    """-> [(top, x0, text, words)] gộp từ theo dòng (sai lệch top ≤ 3 pt)"""
    ws = page.extract_words(x_tolerance=1.5, keep_blank_chars=False, use_text_flow=False)
    rows = []
    for w in sorted(ws, key=lambda w: (round(w['top']), w['x0'])):
        for r in rows:
            if abs(r[0] - w['top']) <= 3: r[3].append(w); break
        else: rows.append([w['top'], w['x0'], '', [w]])
    out = []
    for r in rows:
        r[3].sort(key=lambda w: w['x0'])
        out.append((r[0], r[3][0]['x0'], ' '.join(w['text'] for w in r[3]), r[3]))
    return sorted(out)


RX_CAUTRUC = re.compile(r'^(?:PHẦN|Phần)\b|Chọn\s*đáp\s*án|^KQ|Đáp\s*án\s*:|Lời\s*giải|Mã\s*đề|(?:\.\s?){6,}|…{3,}|BẢNG\s+ĐÁP')


def fig_boxes(page, L=None):
    """cụm nét vector + ảnh nhúng -> [{'box': [x0, top, x1, bottom], 'bang': bool}].
    Bỏ: gạch phân số/mũi tên vectơ/khung tiêu đề (cụm chỉ có nét ngang-dọc ngắn), đường phân cách dài; cụm lưới kẻ có chữ = bảng.
    Hình vector: nới thêm nhãn ngắn sát cụm (≤ 5 ký tự, cách ≤ 10 pt, nới tối đa 30 pt mỗi phía)."""
    W, H = float(page.width), float(page.height); objs = []
    bands = [(t - 8, max(wd['bottom'] for wd in ws_) + 8) for t, _, s, ws_ in (L or lines_of(page)) if RX_CAUTRUC.search(s)]
    for k in ('lines', 'curves', 'rects'):
        for o in getattr(page, k):
            w, h = o['x1'] - o['x0'], o['bottom'] - o['top']
            if w > 0.8 * W or (h < 0.8 and w > 0.45 * W) or (w < 0.8 and h > 0.6 * H): continue
            if o['top'] < 0.05 * H or o['bottom'] > 0.95 * H: continue                 # đầu/chân trang
            cy = (o['top'] + o['bottom']) / 2
            if h < 30 and any(b0 <= cy <= b1 for b0, b1 in bands): continue             # khung tiêu đề PHẦN, ô "Chọn đáp án", dòng chấm, chân "Mã đề"
            objs.append({'b': [o['x0'], o['top'], o['x1'], o['bottom']], 'k': k, 'w': w, 'h': h})
    # nét gạch sọc (≥ 8 đoạn song song cùng độ dài) thường bị cắt bởi clip-path: tọa độ thô vượt khỏi hình -> không dùng để tính khung
    import math
    fam = collections.Counter((round(math.degrees(math.atan2(o['h'], o['w']))), round(math.hypot(o['w'], o['h']) / 5)) for o in objs if o['k'] == 'lines' and o['w'] >= 3 and o['h'] >= 3)
    hatch = [o for o in objs if o['k'] == 'lines' and o['w'] >= 3 and o['h'] >= 3 and fam[(round(math.degrees(math.atan2(o['h'], o['w']))), round(math.hypot(o['w'], o['h']) / 5))] >= 8]
    objs = [o for o in objs if o not in hatch]
    for o in page.images:
        if o['x1'] - o['x0'] > 30 and o['bottom'] - o['top'] > 20:
            ppi = (o.get('srcsize') or (0, 0))[0] / max(1e-6, (o['x1'] - o['x0']) / 72)   # [09b] dpi gốc của ảnh nhúng
            objs.append({'b': [o['x0'], o['top'], o['x1'], o['bottom']], 'k': 'img', 'w': o['x1'] - o['x0'], 'h': o['bottom'] - o['top'], 'ppi': ppi})
    near = lambda a, b, g: not (b[2] < a[0] - g or b[0] > a[2] + g or b[3] < a[1] - g or b[1] > a[3] + g)
    uni = lambda a, b: [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
    cl = []
    for o in objs:
        for c in cl:
            if near(c['b'], o['b'], 12): c['b'] = uni(c['b'], o['b']); c['m'].append(o); break
        else: cl.append({'b': list(o['b']), 'm': [o]})
    ch = True
    while ch:
        ch = False
        for i in range(len(cl)):
            for j in range(i + 1, len(cl)):
                if near(cl[i]['b'], cl[j]['b'], 12):
                    cl[i]['b'] = uni(cl[i]['b'], cl[j]['b']); cl[i]['m'] += cl[j]['m']; del cl[j]; ch = True; break
            if ch: break
    for h_ in hatch:
        cx, cy = (h_['b'][0] + h_['b'][2]) / 2, (h_['b'][1] + h_['b'][3]) / 2
        for c in cl:
            if near(c['b'], [cx, cy, cx, cy], 20): c['m'].append(dict(h_, k='hatch')); break
    ws = page.extract_words(x_tolerance=1.5); out = []
    for c in cl:
        x0, y0, x1, y1 = c['b']; cw, chh = x1 - x0, y1 - y0
        # [09a] hình dẹt (trục số, điểm trên đường thẳng, đoạn thẳng): đường ngang dài + vạch chia / chấm điểm
        det = (any(o['k'] == 'lines' and o['w'] >= 25 and o['h'] < 1.5 for o in c['m'])
               and (sum(1 for o in c['m'] if o['k'] == 'lines' and o['w'] < 1.5 and o['h'] >= 3) >= 3
                    or sum(1 for o in c['m'] if o['k'] == 'curves' and 2 <= o['w'] <= 8 and 2 <= o['h'] <= 8) >= 1))
        if cw < 25 or (chh < 25 and not det) or (cw > 0.6 * W and chh < 45): continue
        img = any(o['k'] == 'img' for o in c['m'])
        xien = any((o['k'] in ('lines', 'hatch') and o['w'] >= 3 and o['h'] >= 3) or (o['k'] == 'curves' and (o['w'] >= 20 or o['h'] >= 20)) for o in c['m'])
        doc = any(o['h'] >= 10 for o in c['m'])
        if not img and not xien and not doc and not det: continue           # gạch phân số, khung tiêu đề, ô KQ
        ngang = sum(1 for o in c['m'] if o['w'] >= 0.8 * cw and o['h'] < 1.5 or (o['k'] == 'rects' and o['w'] >= 0.8 * cw))
        dung = sum(1 for o in c['m'] if o['h'] >= 0.8 * chh and o['w'] < 1.5 or (o['k'] == 'rects' and o['h'] >= 0.8 * chh))
        trong = [w for w in ws if x0 <= (w['x0'] + w['x1']) / 2 <= x1 and y0 <= (w['top'] + w['bottom']) / 2 <= y1]
        bang = not img and not xien and len(trong) >= 6                     # lưới kẻ có chữ = bảng (xét trước hình dẹt)
        if bang: det = False
        if not img and not bang and not xien and len(trong) > 25: continue   # khung chữ (đáp án đóng khung, ghi chú)
        b = list(c['b']); nhan = 0
        if not img and not bang:
            g = [x0 - 30, y0 - 30, x1 + 30, y1 + 30]
            for w in ws:
                wb = [w['x0'], w['top'], w['x1'], w['bottom']]
                le = any(u is not w and abs(u['top'] - w['top']) < 3 and (0 <= w['x0'] - u['x1'] < 6 or 0 <= u['x0'] - w['x1'] < 6) for u in ws)
                if le: continue                                                 # chữ nằm trong dòng văn bản (có từ kề sát) không phải nhãn hình
                if len(w['text']) <= 5 and near(c['b'], wb, 10) and g[0] <= wb[0] and wb[2] <= g[2] and g[1] <= wb[1] and wb[3] <= g[3]: b = uni(b, wb); nhan += 1
        if det and not (xien or doc or img) and nhan < 2: continue         # đường kẻ trang trí cuối đề (không nhãn điểm/số)
        r = {'box': [round(v, 1) for v in b], 'bang': bang}
        anh = [o for o in c['m'] if o['k'] == 'img']
        if anh and max(o['w'] * o['h'] for o in anh) >= 0.8 * cw * chh:      # [09b] hình là ẢNH NHÚNG (tranh màu): cắt đúng khung ảnh, dpi gốc
            o = max(anh, key=lambda o: o['w'] * o['h']); r.update(box=[round(v, 1) for v in o['b']], anh_goc=True, dpi=int(min(1200, max(300, o['ppi']))))
        out.append(r)
    return out


def scan(pdf_path):
    import pdfplumber
    ev, figs, pages = [], [], []
    with pdfplumber.open(pdf_path) as pdf:
        for pi, pg in enumerate(pdf.pages, 1):
            L = lines_of(pg); pages.append({'w': float(pg.width), 'h': float(pg.height), 'lines': [(t, x, s) for t, x, s, _ in L]})
            left = min([x for _, x, _, _ in L] or [0])
            for top, x0, s, _ in L:
                m = RX_KHOI.search(s)
                if m: ev.append((pi, top, 'khoi', m.group(1).zfill(2), s)); continue
                m = RX_PHAN.match(s)
                if m: ev.append((pi, top, 'phan', m.group(1), s)); continue
                m = RX_CAU.match(s)
                if m and x0 <= left + 25: ev.append((pi, top, 'cau', int(m.group(1)), s)); continue
                m = RX_BAI.match(s)
                if m and x0 <= left + 25: ev.append((pi, top, 'bai', int(m.group(1)), s)); continue
                if RX_LG.match(s.strip()): ev.append((pi, top, 'lg', None, s)); continue
                if RX_BANG.search(s): ev.append((pi, top, 'bang', None, s))
            for b in fig_boxes(pg, L): figs.append(dict(b, trang=pi))
    co_cau = any(e[2] == 'cau' for e in ev)
    ev = [e for e in ev if e[2] != 'bai' or not co_cau]
    return ev, figs, pages


def structure(ev):
    """-> list lần xuất hiện khối: {khoi, lan, cau: [{kind, n, start:(p,top), lg:(p,top)|None, end:(p,top)}], bang:(p,top)|None}"""
    occ, seen = [], collections.Counter()
    cur = None; kind = 'TN'; q = None; sau_bang = False
    def close(at):
        nonlocal q
        if q: q['end'] = at; q = None
    for p, top, typ, val, s in ev:
        at = (p, top)
        if typ == 'khoi':
            close(at); seen[val] += 1; sau_bang = False
            cur = {'khoi': val, 'lan': seen[val], 'cau': [], 'bang': None, 'trang': p}; occ.append(cur); kind = 'TN'; continue
        if cur is None:
            cur = {'khoi': '01', 'lan': 1, 'cau': [], 'bang': None, 'trang': p}; occ.append(cur); seen['01'] += 1
        if sau_bang: continue                       # nhãn "Câu 1." trong bảng đáp án không phải câu hỏi
        if typ == 'phan': close(at); kind = PART_KIND[val]; continue
        if typ == 'bang': close(at); cur['bang'] = at; sau_bang = True; continue
        if typ == 'bai': kind = 'TL'; typ = 'cau'
        if typ == 'cau':
            close(at); q = {'kind': kind, 'n': val, 'start': at, 'lg': None, 'end': None}; cur['cau'].append(q); continue
        if typ == 'lg' and q and not q['lg']: q['lg'] = at
    close((10 ** 6, 0))
    for o in occ: o['co_loi_giai'] = sum(1 for c in o['cau'] if c['lg']) >= max(1, len(o['cau']) // 2)
    return [o for o in occ if o['cau']]


def text_between(pages, a, b, skip_hf=True):
    out = []
    for pi in range(a[0], min(b[0], len(pages)) + 1):
        P = pages[pi - 1]
        for top, x, s in P['lines']:
            if (pi, top) < a or (pi, top) >= b: continue
            if skip_hf and (top < 0.05 * P['h'] or top > 0.95 * P['h']): continue
            out.append(s)
    return out


def answers_from(sol_lines, kind):
    t = ' '.join(sol_lines)
    if kind == 'TN':
        m = re.findall(r'(?:Chọn|chọn)\s*(?:đáp\s*án|phương\s*án)?\s*([A-D])\b', t); return m[-1] if m else ''
    if kind == 'DS':
        d = dict(re.findall(r'\b([a-d])\)\s*(Đúng|Sai)', t))
        return ''.join('Đ' if d.get(c) == 'Đúng' else 'S' for c in 'abcd') if len(d) == 4 else ''
    if kind == 'TLN':
        m = re.findall(r'(?:Đáp\s*án|Đáp\s*số|Trả\s*lời|KQ)\s*:\s*([-−]?[\d\s,.]+)', t)
        return re.sub(r'\s+', '', m[-1]).replace('−', '-').rstrip('.') if m else ''
    return ''


def bang_dap_an(pdf_path, pages, at, end):
    """bảng đáp án in ở cuối khối -> {('TN',1):'A', ('DS',1):'ĐĐSĐ', ('TLN',1):'-6'}; ô TLN đọc theo từ (dấu phẩy lệch dòng)"""
    if not at: return {}
    import pdfplumber
    out, kind = {}, 'TN'
    with pdfplumber.open(pdf_path) as pdf:
        for p in range(at[0], min(end[0], len(pages)) + 1):
            ws = sorted(pdf.pages[p - 1].extract_words(x_tolerance=1.5), key=lambda w: (round(w['top']), w['x0']))
            ws = [w for w in ws if (p, w['top']) >= (at[0], at[1] - 2) and (p, w['top']) < end]
            for top, x, s, L in lines_of(pdf.pages[p - 1]):
                if (p, top) < (at[0], at[1] - 2) or (p, top) >= end: continue
                m = RX_PHAN.match(s.strip())
                if m: kind = PART_KIND[m.group(1)]; s = s.strip()[m.end():]          # "Phần I. 1. A 2. B" cùng dòng
                if kind == 'TN':
                    for n, v in re.findall(r'\b(\d{1,2})\.\s*([A-D])\b', s): out[('TN', int(n))] = v
                elif kind == 'DS':
                    for n, a, b, c, d in re.findall(r'Câu\s*(\d+)\.\s*a\s*([ĐS])\s*b\s*([ĐS])\s*c\s*([ĐS])\s*d\s*([ĐS])', s): out[('DS', int(n))] = a + b + c + d
                elif kind == 'TLN':
                    labs = [(w, re.match(r'Câu\s*(\d+)', w['text'] + ' ' + (L[i + 1]['text'] if i + 1 < len(L) else ''))) for i, w in enumerate(L) if w['text'].startswith('Câu')]
                    labs = [(w, int(m.group(1))) for w, m in labs if m]
                    for j, (w, n) in enumerate(labs):
                        x1 = labs[j + 1][0]['x0'] if j + 1 < len(labs) else 1e9
                        cells = sorted([u for u in ws if w['x1'] < u['x0'] < x1 and top - 8 <= u['top'] <= top + 14], key=lambda u: u['x0'])
                        v = re.sub(r'^\d+\.', '', ''.join(u['text'] for u in cells))
                        v = re.sub(r'[^-−\d,]', '', v).replace('−', '-')
                        if v: out[('TLN', n)] = v
    return out


def render(pdf, page, box, out, dpi=200):
    x0, y0, x1, y1 = box; s = dpi / 72.0
    tmp = out.with_suffix('.tmp')
    subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi), '-png', '-singlefile',
                    '-x', str(int(x0 * s)), '-y', str(int(y0 * s)), '-W', str(max(1, int((x1 - x0) * s))), '-H', str(max(1, int((y1 - y0) * s))),
                    str(pdf), str(tmp)], check=True)
    pathlib.Path(str(tmp) + '.png').rename(out)


# ---------------------------------------------------------------- quet
def trang_anh(pdf_path):
    """[23b] trang ẢNH QUÉT: không có chữ nào và có ảnh phủ > 20% trang"""
    import pdfplumber
    with pdfplumber.open(pdf_path) as pdf:
        return [i for i, pg in enumerate(pdf.pages, 1) if not pg.extract_words()
                and sum((m['x1'] - m['x0']) * (m['bottom'] - m['top']) for m in pg.images) > 0.2 * float(pg.width) * float(pg.height)]


MAU_KHAI = """# Trang ảnh quét: khai tay vị trí từng câu và hình, tọa độ PIXEL đọc trên anh/Pnn.png (100 dpi). Xong: chép thành khai_anh.yaml
khoi: '01'
cau:            # [loại TN|DS|TLN|TL, số câu, trang, y mép trên câu] theo thứ tự đề
- [TN, 1, 1, 300]
het: [1, 1100]  # [trang, y] chỗ hết đề
hinh: {}        # ten: {trang: 2, box: [x0, y0, x1, y1]}
"""


def quet_anh(pdf_path, W, trang):
    """[23b] ảnh từng trang quét + mẫu khai; không ghi cau.json để onepass còn dừng ở đây"""
    (W / 'anh').mkdir(parents=True, exist_ok=True)
    for p in trang:
        subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', '100', '-png', '-singlefile', str(pdf_path), str(W / 'anh' / ('P%02d' % p))], check=True)
    (W / 'khai_anh.mau.yaml').write_text(MAU_KHAI, encoding='utf-8')
    print('PDF ẢNH QUÉT: %d trang không có lớp chữ (%s)' % (len(trang), ', '.join(map(str, trang))))
    print('MODEL_CAN_LAM: nhìn %s/anh/P*.png, viết %s/khai_anh.yaml theo khai_anh.mau.yaml, chạy `python3 tools/pdf_nguon.py khai %s %s`, rồi chạy lại onepass'
          % (W, W, pdf_path, W))


def cmd_khai(a):
    """[23b] khai_anh.yaml -> cau.json, hinh.yaml, cau/*.png, khung/D<nn>.txt, HINH.png"""
    import yaml
    W = pathlib.Path(a.work); d = yaml.safe_load((W / 'khai_anh.yaml').read_text(encoding='utf-8'))
    (W / 'cau').mkdir(exist_ok=True); (W / 'khung').mkdir(exist_ok=True)
    k = str(d.get('khoi', '01')).zfill(2); K = 0.72; q = d['cau']; allq = {}
    khung = ['#khoi %s' % k, '#tieude …']
    for s in ('S1', 'S2', 'S3', 'S4'): khung.append('#%s \\textbf{PHẦN %s.} …' % (s, ['I', 'II', 'III', 'IV'][int(s[1]) - 1]))
    import pdfplumber
    with pdfplumber.open(a.pdf) as pdf: kt = [(float(p.width), float(p.height)) for p in pdf.pages]
    for i, (kind, n, p, y) in enumerate(q):
        if kind not in KINDS: sys.exit('CHẶN: khai_anh.yaml loại câu lạ %r (TN|DS|TLN|TL)' % kind)
        ke = q[i + 1][2:] if i + 1 < len(q) else d['het']
        start, end = [p, y * K], [ke[0], ke[1] * K]
        if tuple(end) <= tuple(start): sys.exit('CHẶN: khai_anh.yaml %s %s: câu sau đứng trước câu này' % (kind, n))
        qid = 'D%s_%s%02d' % (k, kind, n)
        if qid in allq: sys.exit('CHẶN: khai_anh.yaml trùng câu %s' % qid)
        segs = []
        for t in range(start[0], end[0] + 1):
            y0 = start[1] - 4 if t == start[0] else 0.05 * kt[t - 1][1]
            y1 = end[1] - 2 if t == end[0] else 0.95 * kt[t - 1][1]
            if y1 - y0 > 8: segs.append((t, [0, max(0, y0), kt[t - 1][0], y1]))
        for j, (t, b) in enumerate(segs): render(a.pdf, t, b, W / 'cau' / ('%s%s.png' % (qid, '' if len(segs) == 1 else '_%d' % (j + 1))))
        allq[qid] = {'khoi': k, 'kind': kind, 'n': n, 'start': start, 'lg': None, 'end': end, 'trang': [t for t, _ in segs], 'dap_an_may': '', 'dap_an_bang': ''}
        khung.append('@%s %d' % (kind, n))
    hinh = {t: {'trang': h['trang'], 'box': [round(v * K, 1) for v in h['box']], 'pad': [0, 0, 0, 0], 'phan': h.get('phan', 'de')} for t, h in (d.get('hinh') or {}).items()}
    (W / 'hinh.yaml').write_text(yaml.safe_dump(hinh, allow_unicode=True, sort_keys=False, default_flow_style=None), encoding='utf-8')
    (W / 'cau.json').write_text(json.dumps(allq, ensure_ascii=False, indent=0), encoding='utf-8')
    (W / 'khung' / ('D%s.txt' % k)).write_text('\n'.join(khung) + '\n', encoding='utf-8')
    to_hinh(a.pdf, hinh, W)
    print('khai: %d câu, %d hình -> %s' % (len(allq), len(hinh), W))


def cmd_quet(a):
    W = pathlib.Path(a.work); (W / 'cau').mkdir(parents=True, exist_ok=True); (W / 'khung').mkdir(exist_ok=True)
    ev, figs, pages = scan(a.pdf)
    occ = structure(ev)
    anh = trang_anh(a.pdf)
    if anh and not any(o['cau'] for o in occ):
        quet_anh(a.pdf, W, anh); sys.exit(4)          # [23b] chỉ khi đường cũ không tách được câu nào trên trang quét
    cnt = collections.Counter(o['khoi'] for o in occ)
    giu = [o for o in occ if o['co_loi_giai'] or cnt[o['khoi']] == 1]
    trung = [o for o in occ if not o['co_loi_giai'] and cnt[o['khoi']] > 1]
    rep = ['# QUÉT PDF — %s' % pathlib.Path(a.pdf).name, '', '%d trang · %d khối đề có lời giải · %d phần ĐỀ không lời giải trùng' %
           (len(pages), len(giu), len(trung)), '']
    allq, hinh, ans_rows = {}, {}, []
    # gán hình vào câu: câu có nhãn đứng trước hình gần nhất (cùng trang hoặc trang trước)
    for o in giu:
        tag = 'D' + o['khoi']; bang = bang_dap_an(a.pdf, pages, o['bang'], (o['bang'][0] + 1, 0)) if o['bang'] else {}
        khung = ['#khoi %s' % o['khoi'], '#tieude ĐỀ SỐ %s' % o['khoi']]
        for k in ('S1', 'S2', 'S3', 'S4'): khung.append('#%s \\textbf{PHẦN %s.} …' % (k, ['I', 'II', 'III', 'IV'][int(k[1]) - 1]))
        lap = [k for k, v in collections.Counter((c['kind'], c['n']) for c in o['cau']).items() if v > 1]
        if lap: rep.append('  - CẢNH BÁO khối %s: nhãn câu lặp %s (nhãn thừa trong nguồn? xem ảnh cau/, gộp vào câu trước trong nguon.txt — ghi A#)' % (o['khoi'], ', '.join('%s %d' % k for k in lap)))
        dem = collections.Counter()
        for c in o['cau']:
            dem[(c['kind'], c['n'])] += 1
            qid = '%s_%s%02d' % (tag, c['kind'], c['n']) + ('' if dem[(c['kind'], c['n'])] == 1 else '_lap%d' % dem[(c['kind'], c['n'])])
            stem = text_between(pages, c['start'], c['lg'] or c['end']); sol = text_between(pages, c['lg'], c['end']) if c['lg'] else []
            may = answers_from(sol, c['kind']); bg = bang.get((c['kind'], c['n']), '')
            ans = may or bg
            if c['kind'] != 'TL': ans_rows.append((qid, may, bg))
            # ảnh từng câu (theo đoạn trang)
            segs, p = [], c['start'][0]
            while p <= min(c['end'][0], len(pages)):
                P = pages[p - 1]; y0 = c['start'][1] - 4 if p == c['start'][0] else 0.05 * P['h']
                y1 = c['end'][1] - 2 if p == c['end'][0] else 0.95 * P['h']
                if y1 - y0 > 8: segs.append((p, [0, y0, P['w'], y1]))
                p += 1
            for i, (p, b) in enumerate(segs):
                render(a.pdf, p, b, W / 'cau' / ('%s%s.png' % (qid, '' if len(segs) == 1 else '_%d' % (i + 1))))
            allq[qid] = {'khoi': o['khoi'], 'kind': c['kind'], 'n': c['n'], 'start': c['start'], 'lg': c['lg'], 'end': c['end'],
                         'trang': sorted({p for p, _ in segs}), 'dap_an_may': may, 'dap_an_bang': bg}
            fq = []
            for f in figs:
                fp = (f['trang'], f['box'][1])
                if c['start'] <= fp < c['end'] and 'ten' not in f:
                    f['ten'] = '%s%s' % (qid, '' if not fq else chr(ord('a') + len(fq))); fq.append(f['ten'])
                    hinh[f['ten']] = {'trang': f['trang'], 'box': f['box'], 'pad': [6, 6, 6, 6], 'phan': 'lg' if c['lg'] and fp >= c['lg'] else 'de'}
                    if f['bang']: hinh[f['ten']]['bang'] = True
                    if f.get('anh_goc'): hinh[f['ten']].update(pad=[0, 0, 0, 0], anh_goc=True, dpi=f['dpi'])
            khung.append('@%s %d%s   # trang %s%s' % (c['kind'], c['n'], (' ans=' + ans) if ans else '', ','.join(map(str, allq[qid]['trang'])),
                                                     ('   hình: ' + ', '.join(fq)) if fq else ''))
            khung += ['%% ' + s for s in stem]
            if sol: khung += ['@S'] + ['%% ' + s for s in sol]
        (W / 'khung' / ('%s.txt' % tag)).write_text('\n'.join(khung) + '\n', encoding='utf-8')
        rep.append('- Khối **%s** (trang %d): %s; khung `khung/%s.txt`' % (o['khoi'], o['trang'], ', '.join(
            '%s %d' % (k, v) for k, v in collections.Counter(c['kind'] for c in o['cau']).items()), tag))
    bo = [f for f in figs if 'ten' not in f]          # hình ngoài các câu giữ lại (phần ĐỀ trùng, tiêu đề, bảng đáp án) -> bỏ
    rep.append('Hình gán vào câu: %d · bỏ (ngoài câu giữ lại): %d' % (len(hinh), len(bo)))
    import yaml
    (W / 'hinh.yaml').write_text('# hình cắt từ PDF: trang, box [x0, top, x1, bottom] (pt), pad [trái, trên, phải, dưới]; sửa box/pad khi HINH.png thiếu nhãn/thừa chữ\n'
                                 + yaml.safe_dump(hinh, allow_unicode=True, sort_keys=False, default_flow_style=None), encoding='utf-8')
    (W / 'cau.json').write_text(json.dumps(allq, ensure_ascii=False, indent=0), encoding='utf-8')
    to_hinh(a.pdf, hinh, W)
    lech = [(q, m, b) for q, m, b in ans_rows if m and b and norm_ans(m) != norm_ans(b)]
    thieu = [q for q, m, b in ans_rows if not m and not b]
    rep += ['', '## Đáp án', '', 'Máy đọc từ lời giải: %d · có ở bảng đáp án: %d · lệch lời giải ↔ bảng: %d · chưa đọc được: %d' % (
        sum(1 for r in ans_rows if r[1]), sum(1 for r in ans_rows if r[2]), len(lech), len(thieu))]
    rep += ['- LỆCH %s: lời giải %s / bảng %s -> rà toán, nhóm 1/2' % r for r in lech]
    if thieu: rep.append('- chưa đọc được: ' + ', '.join(thieu))
    if trung:
        rep += ['', '## CÂU HỎI CHO NGƯỜI DÙNG', '', 'File có phần ĐỀ không lời giải trùng với phần có lời giải (khối %s, trang %s). Giữ hay bỏ? '
                '(mặc định đề xuất: BỎ, giữ bản có lời giải; quy tắc: hỏi và CHỜ trả lời)' % (', '.join(o['khoi'] for o in trung), ', '.join(str(o['trang']) for o in trung))]
    rep += ['', 'MODEL_CAN_LAM: mỗi khối: chép `khung/D<nn>.txt` thành `CFG_D<nn>/nguon.txt`, viết đề + lời giải bằng LaTeX khi NHÌN `cau/*.png` '
            '(xoá mọi dòng `%%`), xem `HINH.png` (khung hình đủ nhãn, không dính chữ; sửa `hinh.yaml`), đáp án kiểm lại bằng tính toán',
            'LỆNH TIẾP: python3 tools/onepass.py SRC.pdf SRC.pdf OUT --code D<nn> --dir CFG_D<nn> --prefix <TÊN>_D<nn> --scan --id-prefix <ID>.D<nn> --lop <lớp> --chuong <chương>']
    (W / 'QUET.md').write_text('\n'.join(rep) + '\n', encoding='utf-8')
    print('\n'.join(rep[:4 + len(giu) + 2]))
    print('-> %s' % (W / 'QUET.md'))
    if trung: print('CÂU HỎI CHO NGƯỜI DÙNG: giữ hay bỏ phần ĐỀ trùng (xem QUET.md)'); sys.exit(2)


def norm_ans(s): return re.sub(r'[\s{}$]', '', str(s)).replace('−', '-').replace('.', ',').rstrip(',')


def to_hinh(pdf, hinh, W):
    """WORK/hinh/<ten>.png (200 dpi) + tờ HINH.png có tên"""
    from PIL import Image, ImageDraw
    (W / 'hinh').mkdir(exist_ok=True); tiles = []
    for k, f in hinh.items():
        l, t, r, b = f.get('pad', [6, 6, 6, 6]); x0, y0, x1, y1 = f['box']
        o = W / 'hinh' / ('%s.png' % k); render(pdf, f['trang'], [max(0, x0 - l), max(0, y0 - t), x1 + r, y1 + b], o, 110)
        im = Image.open(o).convert('RGB'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 7 * len(k) + 4, 12], fill='yellow'); d.text((2, 0), k, fill='black')
        tiles.append(im)
    if not tiles: return
    Wd, x, y, rh, pos = 1500, 0, 0, 0, []
    for t in tiles:
        if x + t.width > Wd: x, y, rh = 0, y + rh + 6, 0
        pos.append((x, y)); x += t.width + 6; rh = max(rh, t.height)
    sh = Image.new('RGB', (Wd, y + rh + 6), 'white')
    for t, p in zip(tiles, pos): sh.paste(t, p)
    sh.save(W / 'HINH.png')


# ---------------------------------------------------------------- v1
def parse_nguon(path):
    meta = collections.defaultdict(list); recs = []; cur = None; mode = None; tho = []
    for i, l in enumerate(pathlib.Path(path).read_text(encoding='utf-8').split('\n'), 1):
        if l.startswith('%%'): tho.append(i); continue
        if l.startswith('#') and cur is None or re.match(r'#(khoi|tieude|S[1-4])\b', l):
            k, _, v = l[1:].partition(' '); meta[k].append(v.strip()); continue
        m = re.match(r'@(TN|DS|TLN|TL)\s+(\d+)(.*)', l)
        if m:
            opts = dict(re.findall(r'(\w+)=(\S+)', m.group(3).split('#')[0]))
            cur = dict(kind=m.group(1), n=int(m.group(2)), opts=opts, stem=[], items={}, sol=[]); recs.append(cur); mode = 'stem'; continue
        if cur is None: continue
        m = re.match(r'@([ABCD])\s+(.*)', l)
        if m and cur['kind'] == 'TN' and mode == 'stem': cur['items'][m.group(1)] = m.group(2); continue
        m = re.match(r'@([abcd])\s+(.*)', l)
        if m and mode == 'stem': cur['items'][m.group(1)] = m.group(2); cur['stem'].append('@ITEM ' + m.group(1)); continue
        if l.strip() == '@S': mode = 'sol'; continue
        (cur['stem'] if mode == 'stem' else cur['sol']).append(l)
    return meta, recs, tho


def m_inline(t):
    from v3_compact import dau_phay
    t = re.sub(r'\$\$(.+?)\$\$', lambda m: '\n\\[' + m.group(1).strip() + '\\]\n', t)
    t = re.sub(r'\\\[(.+?)\\\]', lambda m: '\\[' + dau_phay(m.group(1)) + '\\]', t, flags=re.S)
    return re.sub(r'\$([^$]+)\$', lambda m: '\\(' + dau_phay(m.group(1)) + '\\)', t)   # phẩy thập phân {,}


def blocks(lines, figref):
    out, cur, i = [], [], 0
    def flush():
        if cur: out.append(m_inline(' '.join(cur)).strip()); cur.clear()
    while i < len(lines):
        l = lines[i]
        if not l.strip(): flush(); i += 1; continue
        if l.startswith('@FIG '): flush(); out.append(figref(l.split()[1])); i += 1; continue
        if l.startswith('@T') and not l.startswith('@TN') and not l.startswith('@TL'):
            flush(); opts = dict(re.findall(r'(\w+)=(\S+)', l)); j = i + 1; rows = []
            while j < len(lines) and not lines[j].startswith('@/T'): rows.append(lines[j]); j += 1
            rows = [[c.strip() for c in r.split('|')] for r in rows if r.strip()]
            spec = opts.get('cols') or ('|' + 'c|' * len(rows[0]))
            out.append('\n'.join(['\\begin{tabular}{%s}' % spec, '\\hline'] +           # tabnorm (4c) tự căn giữa, chuẩn hoá hiển thị
                                 [' & '.join(m_inline(c) for c in r) + ' \\\\ \\hline' for r in rows] + ['\\end{tabular}']))
            i = j + 1; continue
        cur.append(l); i += 1
    flush(); return out


def cmd_v1(a):
    cfg = pathlib.Path(a.cfg); V1 = pathlib.Path(a.v1); src = cfg / 'nguon.txt'
    if not src.exists(): sys.exit('CHẶN: chưa có %s (chép từ WORK/khung/<khối>.txt, viết LaTeX)' % src)
    meta, recs, tho = parse_nguon(src)
    if tho: print('CHẶN: %s còn %d dòng chữ thô `%%%%` (dòng %s…) — viết lại bằng LaTeX khi nhìn ảnh câu, xoá dòng thô' % (src, len(tho), tho[:5])); sys.exit(1)
    work = pathlib.Path(a.work)
    import yaml
    hinh = yaml.safe_load((work / 'hinh.yaml').read_text(encoding='utf-8')) or {} if (work / 'hinh.yaml').exists() else {}
    if V1.exists(): shutil.rmtree(V1)
    (V1 / 'media' / 'fig').mkdir(parents=True); (V1 / 'QA').mkdir()
    fmap, crops, loi = {}, {}, []

    def figref(name):
        if name not in hinh or hinh[name].get('bang'): loi.append('hình %s không có trong hinh.yaml' % name); return '\\textit{[thiếu hình %s]}' % name
        if name not in fmap:
            fid = 'FIG%03d' % (len(fmap) + 1); fmap[name] = fid; f = hinh[name]
            l, t, r, b = f.get('pad', [6, 6, 6, 6]); x0, y0, x1, y1 = f['box']; box = [max(0, x0 - l), max(0, y0 - t), x1 + r, y1 + b]
            render(a.pdf, f['trang'], box, V1 / 'media' / 'fig' / ('%s.png' % fid), f.get('dpi', 300))   # ảnh nhúng: dpi gốc (09b)
            crops[fid] = {'page': f['trang'], 'box_pt': [round(v, 1) for v in box], 'kind': 'photo' if f.get('anh_goc') else 'figure', 'flag': None, 'ten_pdf': name}
        return '{\\centering \\includegraphics[width=%.1fpt,valign=t]{media/fig/%s.png}\\par}' % (crops[fmap[name]]['box_pt'][2] - crops[fmap[name]]['box_pt'][0], fmap[name])

    sha = hashlib.sha256(pathlib.Path(a.pdf).read_bytes()).hexdigest()
    out = ['%%[source_file: %s]' % pathlib.Path(a.pdf).name, '%[converter: pdf_nguon.py (nguồn PDF, model viết CFG/nguon.txt)]',
           '%%[source_sha256: %s]' % sha, '%[mode: strict]', PRE]
    for t in meta.get('tieude', []): out.append('{\\centering \\textbf{%s}\\par}\n' % m_inline(t))
    last = None; ans_log = {}
    for r in recs:
        sec = KINDS[r['kind']][0]
        if sec != last and meta.get(sec): out.append(re.sub(r'(PHẦN|Phần)\s+', r'\1~', m_inline(meta[sec][0]), count=1) + '\n')   # mathdb_convert nhận "PHẦN~I." như walk.py
        last = sec
        ans = r['opts'].get('ans', ''); ans_log['%s%02d' % (r['kind'], r['n'])] = ans
        lines = []
        for l in r['stem']:
            if l.startswith('@ITEM '):
                c = l[6:]; lines += ['', '@@\\textbf{%s)} %s' % (c, r['items'][c]), '']
            else: lines.append(l)
        bl = blocks([l[2:] if l.startswith('@@') else l for l in lines], figref)
        bl = bl or ['']
        bl[0] = '\\textbf{Câu %d.}\\quad %s' % (r['n'], bl[0])
        if r['kind'] == 'TN':
            for c in 'ABCD':
                if c not in r['items']: loi.append('Câu %d (TN): thiếu phương án %s' % (r['n'], c)); continue
                lab = ('\\underline{\\textbf{%s}}\\textbf{.} ' % c) if c == ans else ('\\textbf{%s.} ' % c)
                bl.append(lab + m_inline(r['items'][c]))
            if ans not in list('ABCD'): loi.append('Câu %d (TN): thiếu ans=A..D' % r['n'])
        out += [b + '\n' for b in bl]
        sol = blocks(r['sol'], figref)
        if r['kind'] == 'TLN':
            if not ans: loi.append('Câu %d (TLN): thiếu ans=' % r['n'])
            else: sol.append('\\textit{\\textbf{Đáp án:}} \\(%s\\).' % ans.replace(',', '{,}'))
        if r['kind'] == 'DS':
            st = ' '.join(r['sol']); d = dict(re.findall(r'\b([a-d])\)\W{0,12}(Đúng|Sai)', st))
            got = ''.join('Đ' if d.get(c) == 'Đúng' else 'S' for c in 'abcd') if len(d) == 4 else ''
            if len(ans) != 4: loi.append('Câu %d (DS): thiếu ans=ĐSĐS' % r['n'])
            elif got != ans: loi.append('Câu %d (DS): lời giải kết luận %s ≠ ans=%s (mỗi ý cần "a) Đúng."/"a) Sai.")' % (r['n'], got or '?', ans))
        if sol: out += ['{\\centering \\textbf{Lời giải}\\par}\n'] + [b + '\n' for b in sol]
    out.append('\\end{document}\n')
    (V1 / 'main.tex').write_text('\n'.join(out), encoding='utf-8')
    (V1 / 'QA' / 'fig_crops.json').write_text(json.dumps(crops, ensure_ascii=False, indent=1), encoding='utf-8')
    (V1 / 'QA' / 'pdf_nguon.json').write_text(json.dumps({'khoi': (meta.get('khoi') or ['01'])[0], 'hinh': fmap, 'dap_an': ans_log,
                                                          'nguon': pathlib.Path(a.pdf).name, 'work': work.name}, ensure_ascii=False, indent=1), encoding='utf-8')
    for _ in range(2): subprocess.run(['xelatex', '-interaction=nonstopmode', 'main.tex'], cwd=V1, stdout=subprocess.DEVNULL)
    lg = (V1 / 'main.log').read_text(errors='ignore') if (V1 / 'main.log').exists() else ''
    nerr = lg.count('\n!')
    if nerr: loi.append('biên dịch: %d lỗi LaTeX (xem main.log)' % nerr)
    kq = kiem(a.pdf, V1, (meta.get('khoi') or ['01'])[0], work, cfg / 'bo_qua.yaml')
    rep = ['# REPORT — %s' % V1.name, '', 'Nguồn: `%s` (PDF) · SHA-256 `%s…` · chế độ **strict** · %d câu · %d hình' % (pathlib.Path(a.pdf).name, sha[:16], len(recs), len(fmap)), '']
    rep += ['**CHẶN** — ' + x for x in loi] + ['**CHẶN** — ' + x for x in kq['chan']]
    rep += ['', 'Kiểm chép nguồn (QA/PDF_KIEM.md): %d câu so, %d khớp, %d đã khai bo_qua, %d lệch' % (kq['tong'], kq['khop'], kq['khai'], len(kq['chan']))]
    (V1 / 'QA' / 'REPORT.md').write_text('\n'.join(rep) + '\n', encoding='utf-8')
    print('XONG %s: %d câu, %d hình, %d CHẶN (QA/REPORT.md)' % (V1.name, len(recs), len(fmap), len(loi) + len(kq['chan'])))
    for x in loi + kq['chan']: print('  CHẶN:', x)


# ---------------------------------------------------------------- kiem
def toks(s):
    """từng chữ số, dấu phẩy thập phân (giữa hai chữ số), dấu trừ toán (−), ký hiệu quan hệ/tập hợp — không phụ thuộc chỉ số trên/dưới dính nhau"""
    s = re.sub(r'(?<=\d),(?=\d)', '⸴', s)
    return [c for c in s if c.isdigit() or c == '⸴' or c in SYM]


def q_words(pdf_path, start, end, lg, excl_boxes, de_only=True):
    """chữ của câu (từ nhãn Câu đến hết phần đề) trừ chữ nằm trong khung hình"""
    import pdfplumber
    stop = lg if (de_only and lg) else end; out = []
    with pdfplumber.open(pdf_path) as pdf:
        for p in range(start[0], min(stop[0], len(pdf.pages)) + 1):
            pg = pdf.pages[p - 1]; H = float(pg.height)
            boxes = excl_boxes.get(p, []) + [[i['x0'], i['top'], i['x1'], i['bottom']] for i in pg.images]
            for w in pg.extract_words():
                at = (p, w['top'])
                if at < (start[0], start[1] - 2) or at >= (stop[0], stop[1] - 2): continue
                if w['top'] < 0.05 * H or w['top'] > 0.95 * H: continue
                cx, cy = (w['x0'] + w['x1']) / 2, (w['top'] + w['bottom']) / 2
                if any(b[0] - 2 <= cx <= b[2] + 2 and b[1] - 2 <= cy <= b[3] + 2 for b in boxes): continue
                tx = w['text']
                if '(cid:' in tx or '→' in tx or re.fullmatch(r'[−-]+', tx): continue      # glyph không mã (căn…), mũi tên vectơ vẽ bằng −→
                if (p, abs(w['top'] - start[1]) < 3) == (start[0], True) and w['x0'] < 130 and re.fullmatch(r'Câu|Câu\d+[.:]|\d+[.:]', tx): continue   # nhãn "Câu N."
                if de_only and re.match(r'^[✓✔]?KQ', w['text']): return re.sub(r'^Câu\s*\d+\s*[.:]', '', ' '.join(out))   # ô KQ của đề in sẵn đáp án
                out.append(w['text'])
    return re.sub(r'^Câu\s*\d+\s*[.:]', '', ' '.join(out))


def kiem(src_pdf, goi, khoi, work, bo_qua_path):
    """so từng câu: token số/ký hiệu của phần đề nguồn vs bản dựng (main.pdf); chỉ BÁO, lệch chưa khai -> chan"""
    goi = pathlib.Path(goi); work = pathlib.Path(work)
    allq = json.loads((work / 'cau.json').read_text(encoding='utf-8'))
    import yaml
    hinh = yaml.safe_load((work / 'hinh.yaml').read_text(encoding='utf-8')) or {}
    excl = collections.defaultdict(list)
    for f in hinh.values():
        if f.get('bang'): continue                 # bảng (model dựng @T): chữ trong bảng VẪN so
        l, t, r, b = f.get('pad', [6, 6, 6, 6]); x0, y0, x1, y1 = f['box']; excl[f['trang']].append([x0 - l, y0 - t, x1 + r, y1 + b])
    bq = {}
    if bo_qua_path and pathlib.Path(bo_qua_path).exists(): bq = yaml.safe_load(pathlib.Path(bo_qua_path).read_text(encoding='utf-8')) or {}
    ev, _, _ = scan(goi / 'main.pdf')
    qb = {}
    for o in structure(ev):
        for c in o['cau']: qb[(c['kind'], c['n'])] = c
    figb = {}                                       # bản dựng: hình là ảnh nhúng (q_words tự loại pg.images)
    rows, n = [], collections.Counter()
    quet_ = set(trang_anh(src_pdf)); anh_ = sorted({t for q in allq.values() if q['khoi'] == khoi for t in q['trang'] if t in quet_})
    if anh_:                                        # [26b] trang quét: OCR + so theo thứ tự; khai TỪNG chỗ lệch ("CHEP <khóa>"), không khai cả câu
        import so_chep
        r = so_chep.chay(src_pdf, goi / 'main.pdf', anh_, {str(k)[5:]: v for k, v in bq.items() if str(k).startswith('CHEP ')}, goi / 'QA')
        if 'loi' in r: n['chan'] += 1; rows.append(('TRANG QUÉT', 'KHÔNG SO ĐƯỢC: ' + r['loi'], ''))
        else:
            for x in r['lech']: rows.append(('CHEP ' + x, 'xem QA/SOI.png', '')); n['chan'] += 1
            if 'nhan' in r: rows.append(('NHÃN CÂU', 'gốc %s / bản dựng %s' % tuple(' '.join(x) for x in r['nhan']), '')); n['chan'] += 1
            rows.append(('TRANG QUÉT %s' % anh_, '%d chỗ số mũ/chỉ số, hình %d|%d: NHÌN QA/SOI.png' % ((r['mu'],) + r['hinh']), 'đã đọc OCR')); n['khai'] += r['khai']
    for qid, q in allq.items():
        if q['khoi'] != khoi: continue
        if anh_ and set(q['trang']) <= set(anh_): n['tong'] += 1; n['khop'] += not any(x[0].startswith('CHEP ') and re.match(r'CHEP (?:Câu|Bài) %d \|' % q['n'], x[0]) for x in rows); continue
        k = (q['kind'], q['n']); n['tong'] += 1; key = 'KIEM %s%02d' % k
        if k not in qb: rows.append((qid, 'THIẾU trong bản dựng', '')); n['chan'] += 1; continue
        A = collections.Counter(toks(q_words(src_pdf, tuple(q['start']), tuple(q['end']), tuple(q['lg']) if q['lg'] else None, excl)))
        c = qb[k]; B = collections.Counter(toks(q_words(goi / 'main.pdf', c['start'], c['end'], c['lg'], figb)))
        thieu, thua = A - B, B - A
        if not thieu and not thua: n['khop'] += 1; continue
        mo = 'nguồn có mà bản dựng thiếu: %s · bản dựng thừa: %s' % (' '.join(thieu.elements()) or '∅', ' '.join(thua.elements()) or '∅')
        if any(re.sub(r'\s+', ' ', str(x)).strip() == key for x in bq): n['khai'] += 1; rows.append((qid, mo, 'đã khai: ' + str(bq.get(key)))); continue
        rows.append((qid, mo, '')); n['chan'] += 1
    L = ['# PDF_KIEM — so phần ĐỀ từng câu: nguồn PDF ↔ bản dựng (số, dấu −, ký hiệu quan hệ/tập hợp, √, %)', '',
         'Tổng %d câu: %d khớp, %d đã khai bo_qua, %d lệch chưa khai.' % (n['tong'], n['khop'], n['khai'], n['chan']), '',
         'Mỗi dòng lệch: MỞ ảnh `cau/<câu>.png` của nguồn và trang bản dựng; chép sai -> sửa nguon.txt; '
         'máy đọc lệch (chỉ số dính, nhãn hình ngoài khung, sửa nguồn A#) -> CFG/bo_qua.yaml `"KIEM TN03": "lý do"`.', '']
    L += ['- %s %s: %s' % ('ĐÃ KHAI' if x[2] else 'LỆCH', x[0], x[1]) + (' — ' + x[2] if x[2] else '') for x in rows]
    (goi / 'QA').mkdir(exist_ok=True); (goi / 'QA' / 'PDF_KIEM.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    return {'tong': n['tong'], 'khop': n['khop'], 'khai': n['khai'], 'chan': ['PDF_KIEM %s: %s' % (x[0], x[1]) for x in rows if not x[2]]}


def cmd_kiem(a):
    kq = kiem(a.pdf, a.goi, a.khoi, a.work, a.bo_qua)
    print('pdf kiem: %d câu, %d khớp, %d đã khai, %d lệch -> %s/QA/PDF_KIEM.md' % (kq['tong'], kq['khop'], kq['khai'], len(kq['chan']), a.goi))
    sys.exit(1 if kq['chan'] else 0)


SELF_TEX = r"""\documentclass[12pt,a4paper]{article}\usepackage[margin=2cm]{geometry}\usepackage{fontspec,amsmath,amssymb}\setlength{\parindent}{0pt}\pagestyle{empty}
\begin{document}
\begin{center}\textbf{ĐỀ SỐ 01}\end{center}
\textbf{PHẦN I. TRẮC NGHIỆM}

\textbf{Câu 1.} Nghiệm của phương trình $2x-6=0$ là

\textbf{A.} $x=3$.\quad \textbf{B.} $x=-3$.\quad \textbf{C.} $x=2$.\quad \textbf{D.} $x=6$.

\textbf{Lời giải}

$2x=6\Leftrightarrow x=3$. Chọn A.

\textbf{PHẦN III. TRẢ LỜI NGẮN}

\textbf{Câu 1.} Cho $A=\{1;2;5\}$ và $B=[2;7)$. Tính tổng các phần tử của $A\cap B$, biết $x\le 3{,}5$.

\textbf{Lời giải}

$A\cap B=\{2;5\}$, tổng bằng $7$. Đáp án: 7

\begin{center}\textbf{BẢNG ĐÁP ÁN}\end{center}
Phần I. 1. A

Phần III. Câu 1. 7
\end{document}
"""
SELF_NGUON = """#khoi 01
#tieude ĐỀ SỐ 01
#S1 \\textbf{PHẦN I.} TRẮC NGHIỆM
#S3 \\textbf{PHẦN III.} TRẢ LỜI NGẮN
@TN 1 ans=A
Nghiệm của phương trình $2x-6=0$ là
@A $x=3$.
@B $x=-3$.
@C $x=2$.
@D $x=6$.
@S
$2x=6\\Leftrightarrow x=3$. Chọn đáp án A.
@TLN 1 ans=7
Cho $A=\\{1;2;5\\}$ và $B=[2;7)$. Tính tổng các phần tử của $A\\cap B$, biết $x\\le SO$.
@S
$A\\cap B=\\{2;5\\}$, tổng bằng $7$.
"""


def selftest(in_kq=True):
    """[09a] PDF nhỏ tự sinh -> quet -> v1 hai lần (chép đúng: 0 lệch; chép sai 3,5 -> 3,6: bắt đúng câu TLN01). In một dòng kết quả."""
    import tempfile
    td = pathlib.Path(tempfile.mkdtemp(prefix='pdfng_'))
    (td / 's.tex').write_text(SELF_TEX, encoding='utf-8')
    subprocess.run(['xelatex', '-interaction=nonstopmode', 's.tex'], cwd=td, stdout=subprocess.DEVNULL)
    r = subprocess.run([sys.executable, __file__, 'quet', str(td / 's.pdf'), str(td / 'W')], capture_output=True, text=True)
    q = json.loads((td / 'W' / 'cau.json').read_text(encoding='utf-8'))
    kq = ['quet: %s; đáp án máy %s' % (','.join(sorted(q)), ','.join(q[k]['dap_an_may'] + '/' + q[k]['dap_an_bang'] for k in sorted(q)))]
    for so, ten in (('3{,}5', 'dung'), ('3{,}6', 'sai')):
        c = td / ('C_' + ten); c.mkdir()
        (c / 'nguon.txt').write_text(SELF_NGUON.replace('SO', so), encoding='utf-8')
        r = subprocess.run([sys.executable, __file__, 'v1', str(td / 's.pdf'), str(c), str(td / ('V_' + ten)), '--work', str(td / 'W')], capture_output=True, text=True)
        kq.append('%s: %s' % (ten, '; '.join(l.strip() for l in r.stdout.split('\n') if l.startswith(('XONG', '  CHẶN'))).replace(str(td), '')))
    shutil.rmtree(td, ignore_errors=True)
    out = ' | '.join(kq)
    if in_kq: print(out)
    return out


def main():
    if sys.argv[1:] == ['selftest']: selftest(); return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('quet'); q.add_argument('pdf'); q.add_argument('work')
    v = sp.add_parser('v1'); v.add_argument('pdf'); v.add_argument('cfg'); v.add_argument('v1'); v.add_argument('--work', required=True)
    k = sp.add_parser('kiem'); k.add_argument('pdf'); k.add_argument('goi'); k.add_argument('--khoi', required=True)
    k.add_argument('--work', required=True); k.add_argument('--bo-qua')
    h = sp.add_parser('khai'); h.add_argument('pdf'); h.add_argument('work')
    a = ap.parse_args()
    {'quet': cmd_quet, 'v1': cmd_v1, 'kiem': cmd_kiem, 'khai': cmd_khai}[a.cmd](a)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
