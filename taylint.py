#!/usr/bin/env python3
"""taylint.py — [14f] kiểm kiểu trình bày của hình TikZ vẽ tay (G21), rút từ góp ý người dùng đề 4DE3.

  python3 taylint.py FIG.tex            # in lỗi; mã thoát 1 nếu có
Luật (máy CHẶN; bắt buộc giữ thì figplan `tay_cho_phep: {MÃ: "lý do"}`):
  NEN_TRANG_TO   nhãn `fill=white` có đệm > 1,5pt (mặc định TikZ 3,33pt) -> ô trắng che miền gạch/nét. Dùng `inner sep≤1.5pt`.
  THIEU_VACH     trục có ≥ 2 nhãn số nhưng không vẽ vạch chia (đoạn ngắn cắt trục tại vị trí số).
  NHAN_DIEM_XA   nhãn điểm (A, B', O_1 …) cách điểm neo > 4pt (đệm + dời) -> nhãn phải sát giao điểm như gốc.
  VEC_DAI_1_CHU  nhãn vectơ MỘT chữ cái dùng \\vec / \\overrightarrow (mũi tên dài, bị tách khỏi chỉ số) -> dùng \\mdbv{u} (mathdb.sty 2.1: mũi tên ngắn đầu nhọn như gốc; hai chữ cái trở lên tự thành mũi tên dài).
  MAU_GOC        [23b, người dùng chốt 2026-11-23] hình gốc CÓ MÀU mà bản vẽ tay không có màu nào -> tái tạo màu gốc (xanh/đỏ/nền tô…); chỉ kiểm khi figflow báo `goc_co_mau`.
  CO_CHU_TO      hình có trục số mà chưa đặt cỡ chữ nhỏ (`every node/.style={font=\\footnotesize}` hoặc font= từng nhãn) — số trục to hơn gốc.
"""
import re, sys, pathlib

ISEP = 3.33  # pt, inner sep mặc định của TikZ
NODE = re.compile(r'\\node\s*(\[[^\]]*\])?\s*(?:\([^)]*\)\s*)?at\s*\(\s*([^,()]+)\s*,\s*([^()]+?)\s*\)\s*\{(.*?)\}\s*;')
NUM = re.compile(r'^\$\s*-?\d+(?:[.,]\d+)?\s*\$$')
PT = re.compile(r'^\$\s*[A-Z](?:\'|_\{?\w+\}?)*\s*\$$')


def opt(o, k):
    m = re.search(r'(?:^|[,\[])\s*%s\s*=\s*(-?[\d.]+)\s*pt' % re.escape(k), o or '')
    return float(m.group(1)) if m else None


def num(s):
    try: return float(s)
    except ValueError: return None


MAU_TEN = re.compile(r'(?<![A-Za-z])(red|blue|green|yellow|orange|purple|violet|cyan|magenta|brown|teal|pink|olive|lime)(?![A-Za-z])|rgb,255|\\definecolor|HTML')


def check(tex, allow=None, goc_co_mau=False):
    allow, out = allow or {}, []
    body = re.sub(r'(?m)%.*$', '', tex)
    for m in re.finditer(r'\\(?:vec|overrightarrow)\s*\{?\s*([A-Za-z]|\\[A-Za-z]+)\s*\}?(?![A-Za-z])', body):
        out.append(('VEC_DAI_1_CHU', m.group(0), 'vectơ một chữ cái: dùng \\mdbv{%s} (mũi tên ngắn)' % m.group(1)))
    if goc_co_mau and not MAU_TEN.search(body):
        out.append(('MAU_GOC', 'màu', 'hình gốc có màu nhưng bản vẽ tay không dùng màu nào'))
    nodes = [(m.group(1) or '', num(m.group(2)), num(m.group(3)), m.group(4).strip()) for m in NODE.finditer(body)]
    # 1. ô trắng to
    for o, x, y, t in nodes:
        if 'fill=white' in o.replace(' ', ''):
            s = opt(o, 'inner sep')
            if (ISEP if s is None else s) > 1.5: out.append(('NEN_TRANG_TO', t, f'đệm {ISEP if s is None else s}pt > 1,5pt'))
    # 2. vạch chia: nhãn số nằm gần trục (|y|<=1 trên Ox, |x|<=1 trên Oy)
    segs = re.findall(r'\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)\s*--\s*\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)', body)
    segs = [tuple(map(float, s)) for s in segs]
    tx = {round(a, 2) for a, b, c, d in segs if abs(a - c) < 1e-6 and abs(b + d) < 1e-6 and 0 < abs(b) <= 1}
    ty = {round(b, 2) for a, b, c, d in segs if abs(b - d) < 1e-6 and abs(a + c) < 1e-6 and 0 < abs(a) <= 1}
    xl = [(x, t) for o, x, y, t in nodes if NUM.match(t) and x is not None and y is not None and abs(y) <= 1 and abs(y) < abs(x)]
    yl = [(y, t) for o, x, y, t in nodes if NUM.match(t) and x is not None and y is not None and abs(x) <= 1 and abs(x) < abs(y)]
    for lab, ticks, ten in (((xl, tx, 'Ox'), (yl, ty, 'Oy')) if 'mdb truc' in body else ()):   # chỉ hình có trục (không xét BBT/bảng)
        miss = [t for v, t in lab if not any(abs(v - k) < 0.4 for k in ticks)]
        if len(lab) >= 2 and len(miss) >= 2:
            out.append(('THIEU_VACH', ten, 'không có vạch chia tại ' + ' '.join(miss)))
    # 3. nhãn điểm xa điểm neo
    for o, x, y, t in nodes:
        if not PT.match(t) or 'fill=white' in o: continue
        s = opt(o, 'inner sep'); s = ISEP if s is None else s
        d = 0.0
        for k in ('above', 'below', 'left', 'right', 'above left', 'above right', 'below left', 'below right'):
            v = opt(o, k)
            if v is not None: d = max(d, v)
        d += max(abs(opt(o, 'xshift') or 0), abs(opt(o, 'yshift') or 0))
        if s + d > 4.0: out.append(('NHAN_DIEM_XA', t, f'cách điểm neo ≈ {s + d:.1f}pt > 4pt (đặt `inner sep=1pt` + anchor, dời ≤ 2pt)'))
    # 4. cỡ chữ số trục
    if len(xl) + len(yl) >= 4 and 'font=' not in body:
        out.append(('CO_CHU_TO', 'trục', f'{len(xl) + len(yl)} nhãn số mà chưa đặt cỡ chữ nhỏ'))
    return [e for e in out if e[0] not in allow]


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    errs = check(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
    for e in errs: print('%s %s: %s' % e)
    sys.exit(1 if errs else 0)
