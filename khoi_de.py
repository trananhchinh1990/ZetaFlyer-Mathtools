#!/usr/bin/env python3
"""khoi_de.py — [10a] ĐỌC ĐỀ cho mẫu oxyz: tọa độ điểm + tên khối -> khung dung.yaml điền sẵn, và danh sách đỉnh/cạnh bắt buộc.

Máy làm (model chỉ xem lại, không chép tay tọa độ):
  1. toa_do(text): mọi `A(1;2;3)`, `A\\left( 2;\\,4;\\,0 \\right)`, `\\overrightarrow{OA}=(…)` -> {tên: [x, y, z]} (giữ chữ LaTeX của đề).
  2. khoi(text): tên khối trong đề -> (loại, đỉnh, cạnh):
       hình hộp / hình lập phương / hình hộp chữ nhật ABCD.A'B'C'D' · lăng trụ ABC.A'B'C' (n-giác) ·
       hình chóp S.ABCD / S.ABC · tứ diện ABCD.
  3. suy_dinh(...): hộp, lăng trụ — đỉnh chưa có tọa độ mà suy được từ các đỉnh đã cho (giải hệ tuyến tính, sympy) -> số.
  4. khung_oxyz(text): khối YAML cho dung.yaml (diem, canh, khoi, cham), dòng `# TÍNH TỪ LỜI GIẢI` cho đỉnh không suy được.
  5. thieu(text, diem, canh): đỉnh/cạnh của khối trong đề mà dung.yaml chưa khai -> oxyz CHẶN (`bo_khoi: "lý do"` để miễn).

  python3 khoi_de.py thu "<đoạn đề>"      # in khung
  python3 khoi_de.py selftest
"""
import re
import sys

TEN = r"[A-Z](?:'|_\{?\d+\}?)?"
_TD = re.compile(r"(?<![A-Za-z\\])(" + TEN + r")\s*\\?(?:left)?\(\s*([^;()]+?);\s*([^;()]+?);\s*([^;()]+?)\s*\\?(?:right)?\)")
_KHOI = [
    ('hop', r'hình\s+(?:hộp(?:\s+chữ\s+nhật)?|lập\s+phương)'),
    ('lang_tru', r'(?:hình\s+)?lăng\s+trụ(?:\s+(?:đứng|đều|tam\s+giác|tứ\s+giác))*'),
    ('chop', r'(?:hình\s+)?chóp(?:\s+(?:đều|tam\s+giác|tứ\s+giác))*'),
    ('tu_dien', r'(?:hình\s+)?tứ\s+diện(?:\s+đều)?'),
]


def _sach(t):
    t = re.sub(r'\\text\{([^{}]*)\}', r'\1', t or '')
    t = re.sub(r'\\[,;:!]|~|\\quad|\\qquad', ' ', t)
    return t.replace('{,}', ',')


def _gia_tri(s):
    s = re.sub(r'\s+', ' ', s.strip()).rstrip('.')
    try:
        f = float(s.replace(',', '.'))
        return int(f) if f == int(f) else f
    except ValueError:
        return s


def _la_so(s):
    """thành phần tọa độ là SỐ (được \\frac, \\sqrt, \\pi) — 'a', '2m', 'x+1' (ẩn của lời giải) -> False"""
    r = re.sub(r'\\(?:d|t)?frac|\\sqrt|\\pi|\\left|\\right', '', str(s))
    return not re.search(r'[A-Za-z]', r) and bool(re.search(r'\d', r))


def toa_do(text):
    """{tên: [x, y, z]} theo thứ tự xuất hiện (lần đầu thắng); bỏ bộ có ẩn chữ (D(a;b;c) của lời giải)"""
    out = {}
    for m in _TD.finditer(_sach(text)):
        k = m.group(1).replace('_{', '_').replace('}', '')
        if all(_la_so(m.group(i)) for i in (2, 3, 4)): out.setdefault(k, [_gia_tri(m.group(i)) for i in (2, 3, 4)])
    return out


def tach_de(text):
    """đoạn đề (trước 'Đáp án' / 'Lời giải') | phần còn lại (đáp án, lời giải)"""
    m = re.search(r'Đáp\W*án|Lời\W*giải|\\begin\{loigiai\}', text or '')
    return (text[:m.start()], text[m.start():]) if m else (text or '', '')


def _dinh(s):
    return [x.replace('_{', '_').replace('}', '') for x in re.findall(TEN, s)]


def khoi(text):
    """-> (loại, [đỉnh], [(a, b) cạnh]) của khối đầu tiên đề nêu, hoặc None"""
    t = re.sub(r'\$|\\\(|\\\)', ' ', _sach(text))
    for loai, pat in _KHOI:
        m = re.search(pat + r"\s*(" + r"(?:" + TEN + r")+" + r")(?:\s*\.\s*((?:" + TEN + r")+))?", t, re.I)
        if not m: continue
        a, b = _dinh(m.group(1)), _dinh(m.group(2) or '')
        if loai in ('hop', 'lang_tru'):
            if not b or len(a) != len(b) or len(a) < 3 or (loai == 'hop' and len(a) != 4): continue
            n = len(a); E = [(a[i], a[(i + 1) % n]) for i in range(n)] + [(b[i], b[(i + 1) % n]) for i in range(n)] + list(zip(a, b))
            return loai, a + b, E
        if loai == 'chop':
            if len(a) != 1 or len(b) < 3: continue
            n = len(b); E = [(b[i], b[(i + 1) % n]) for i in range(n)] + [(a[0], x) for x in b]
            return loai, a + b, E
        if loai == 'tu_dien':
            if len(a) != 4 or b: continue
            return loai, a, [(a[i], a[j]) for i in range(4) for j in range(i + 1, 4)]
    return None


def suy_dinh(loai, dinh, td):
    """hộp/lăng trụ: đỉnh suy được từ đỉnh đã cho -> {tên: [số, số, số]} (chuỗi sympy khi không nguyên)"""
    if loai not in ('hop', 'lang_tru'): return {}
    try:
        import sympy as sp
        sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
        import oxyz
    except Exception:
        return {}
    n = len(dinh) // 2; a, b = dinh[:n], dinh[n:]
    co = {}                     # mỗi đỉnh = tổ hợp tuyến tính của ẩn (mỗi thành phần tọa độ riêng)
    if loai == 'hop':           # A, u = AB, v = AD, w = AA'
        heso = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)]
        for i, (p, q) in enumerate(zip(a, b)):
            co[p] = (1,) + heso[i] + (0,); co[q] = (1,) + heso[i] + (1,)
        nghe = 4                # A, u, v, w
        bien = lambda h: [h[0], h[1], h[2], h[4]]   # noqa: E731
    else:                       # lăng trụ: P1..Pn, w
        for i, (p, q) in enumerate(zip(a, b)):
            e = [0] * (n + 1); e[i] = 1; co[p] = tuple(e); e2 = list(e); e2[n] = 1; co[q] = tuple(e2)
        nghe = n + 1
        bien = lambda h: list(h)   # noqa: E731
    try:
        da = {k: [sp.nsimplify(oxyz.so(c), [sp.sqrt(2), sp.sqrt(3), sp.sqrt(5)]) for c in td[k]] for k in dinh if k in td}
    except Exception:
        return {}
    if not da: return {}
    out = {k: [None] * 3 for k in dinh if k not in td}; khong = set()
    U = sp.symbols(f'u0:{nghe}')
    for j in range(3):
        nghiem = sp.linsolve([sum(c * u for c, u in zip(bien(co[k]), U)) - da[k][j] for k in da], U)
        if not nghiem: return {}           # đề mâu thuẫn với khối -> không suy, để model xem
        sol = list(nghiem)[0]
        for k in out:
            val = sp.simplify(sum(c * s_ for c, s_ in zip(bien(co[k]), sol)))
            if val.free_symbols: khong.add(k)
            else: out[k][j] = int(val) if val.is_integer else str(val)
    return {k: v for k, v in out.items() if k not in khong}


def _yaml_gt(x):
    return str(x) if isinstance(x, (int, float)) else '"%s"' % str(x).replace('\\', '\\\\')


def khung_oxyz(text, dap_an=''):
    """khối YAML (thụt 2) cho dung.yaml: điền sẵn từ đề; trả (chuỗi, số dòng còn phải điền)"""
    text, sau = tach_de(text); dap_an = (dap_an or '') + ' ' + sau
    td = toa_do(text); td_da = {k: v for k, v in toa_do(dap_an).items() if k not in td}
    kh = khoi(text) or khoi(sau); L = ['mau_hinh: oxyz          # [10a] MÁY ĐÃ ĐIỀN từ đề: kiểm lại; dòng ghi TÍNH TỪ LỜI GIẢI thì điền (cú pháp đủ: đầu oxyz.py)']
    dinh, E = (kh[1], kh[2]) if kh else ([], [])
    suy = suy_dinh(kh[0], dinh, td) if kh else {}
    L.append('  diem:')
    con = 0
    for k, v in td.items(): L.append(f'    "{k}": [{", ".join(_yaml_gt(c) for c in v)}]   # đề')
    for k in dinh:
        if k in td: continue
        if k in suy:
            lech = f' — ĐÁP ÁN/LỜI GIẢI ghi {td_da[k]}: KHÁC, kiểm (có thể nhóm 2)' if k in td_da and [str(x) for x in td_da[k]] != [str(x) for x in suy[k]] else ''
            L.append(f'    "{k}": [{", ".join(_yaml_gt(c) for c in suy[k])}]   # máy suy từ {"hình hộp" if kh[0] == "hop" else "lăng trụ"}{lech or " (kiểm)"}')
        elif k in td_da: L.append(f'    "{k}": [{", ".join(_yaml_gt(c) for c in td_da[k])}]   # từ đáp án/lời giải (kiểm)')
        else: L.append(f'    "{k}": [… , …, …]   # TÍNH TỪ LỜI GIẢI (đề không cho tọa độ)'); con += 1
    if not td and not dinh: L.append('    O: [0, 0, 0]\n    A: [… , …, …]   # chép tọa độ như đề'); con += 1
    if E:
        L.append('  canh: [' + ', '.join(f'"{p}-{q}"' for p, q in E) + ']   # đủ cạnh của khối trong đề')
        L.append('  khoi: [' + ', '.join(f'"{k}"' for k in dinh) + ']   # máy tự vẽ nét khuất')
    else:
        L.append('  canh: []               # đoạn thẳng gốc vẽ, dạng "A-B"')
    L += ['  vecto: []', '  huong_truc: {x: duoi_trai, y: phai, z: len}   # nhìn gốc']
    if kh: L.append(f'  # khối trong đề: {kh[0]} {"".join(dinh)} — thiếu đỉnh/cạnh nào oxyz sẽ CHẶN (miễn: bo_khoi: "lý do")')
    return '\n'.join(L), con


def thieu(text, diem, canh):
    """-> (đỉnh thiếu, cạnh thiếu) của khối đề nêu"""
    kh = khoi(text)
    if not kh: return [], []
    co = {tuple(sorted(str(e).split('-'))) for e in (canh or [])}
    return [k for k in kh[1] if k not in (diem or {})], [f'{p}-{q}' for p, q in kh[2] if tuple(sorted((p, q))) not in co]


def _phang(text):
    r"""chữ đề -> dạng phẳng để đọc quan hệ: bỏ \( \) $ \text{} ~, \left( -> ("""
    t = _sach(text)
    t = re.sub(r'\\left|\\right', '', t)
    t = re.sub(r'\\\(|\\\)|\$|\\\[|\\\]', ' ', t)
    t = t.replace('\\perp', ' ⊥ ').replace('\\bot', ' ⊥ ')
    return re.sub(r'\s+', ' ', t)


_DS = r"((?:" + TEN + r")+)"          # dãy tên điểm liền: ABC, A'B'C'
_D1 = r"(" + TEN + r")"


def quan_he(text, kh=None):
    """[10c] quan hệ hình học đề nói -> (quan_he_kiem theo cú pháp g0check, phép dựng điểm theo cú pháp g0_spec).
    Đọc: trung điểm, trọng tâm, hình chiếu/chân đường vuông góc, thuộc cạnh, X ⊥ (mp), đáy/tứ giác là hình bình hành|chữ nhật|vuông|thoi,
    cạnh bên song song của hình hộp/lăng trụ. Câu không khớp mẫu -> không đoán (model viết thêm)."""
    t = _phang(text); qh, dung_, da = [], [], set()
    def them(r):
        if r not in qh: qh.append(r)
    for m in re.finditer(r"((?:" + TEN + r"\s*(?:,|;|và)\s*)+" + TEN + r")\s+(?:lần\s+lượt\s+|theo\s+thứ\s+tự\s+)(?:là\s+)?trung\s+điểm\s+(?:của\s+)?(?:các\s+)?(?:đoạn\s+(?:thẳng\s+)?|cạnh\s+)?((?:" + TEN + r"){2}(?:\s*(?:,|;|và)\s*(?:" + TEN + r"){2})+)", t, re.I):
        a_, b_ = _dinh(m.group(1)), _dinh(m.group(2))          # [01b] "M, N lần lượt là trung điểm của AB, CD": ghép từng cặp (trước: N bị ghép với AB)
        for i, x in enumerate(a_[-(len(b_) // 2):] if len(b_) <= 2 * len(a_) else []):
            them(f'{x} trung_diem {b_[2 * i]} {b_[2 * i + 1]}')
            if x not in da: dung_.append({'ten': x, 'trung_diem': b_[2 * i:2 * i + 2]}); da.add(x)
        t = t.replace(m.group(0), ' ' * len(m.group(0)))
    for m in re.finditer(_D1 + r"\s+(?:là|lần lượt là)\s+trung\s+điểm\s+(?:của\s+)?(?:đoạn\s+(?:thẳng\s+)?|cạnh\s+)?" + _DS, t, re.I):
        d = _dinh(m.group(2))
        if len(d) == 2:
            them(f'{m.group(1)} trung_diem {d[0]} {d[1]}')
            if m.group(1) not in da: dung_.append({'ten': m.group(1), 'trung_diem': d}); da.add(m.group(1))
    for m in re.finditer(_D1 + r"\s+là\s+trọng\s+tâm\s+(?:của\s+)?(?:tam\s+giác|tứ\s+diện)\s+" + _DS, t, re.I):
        d = _dinh(m.group(2))
        if 3 <= len(d) <= 4:
            them(f'{m.group(1)} trong_tam ' + ' '.join(d))
            if m.group(1) not in da: dung_.append({'ten': m.group(1), 'trong_tam': d}); da.add(m.group(1))
    for m in re.finditer(_D1 + r"\s+là\s+(?:hình\s+chiếu(?:\s+vuông\s+góc)?|chân\s+đường\s+(?:vuông\s+góc|cao))\s+(?:của\s+(?:điểm\s+)?)?" + _D1
                         + r"\s+(?:lên|trên|xuống)\s+(?:mặt\s+phẳng\s+|mp\s+)?(\()?\s*" + _DS + r"\s*\)?", t, re.I):
        H, P, mp, d = m.group(1), m.group(2), bool(m.group(3)), _dinh(m.group(4))
        if mp and len(d) >= 3: them(f'{H} chan {P} mp ' + ' '.join(d[:3]))
        elif len(d) == 2: them(f'{H} chan {P} {d[0]} {d[1]}')
        else: continue
        if H not in da and len(d) == 2: dung_.append({'ten': H, 'chan_dt': [P, d[0], d[1]]}); da.add(H)
        elif H not in da and len(d) >= 3:
            ten_mp = 'mp_' + ''.join(d[:3]).replace("'", 'p')
            if not any(x.get('mp') == ten_mp for x in dung_): dung_.append({'mp': ten_mp, 'qua': d[:3]})
            dung_.append({'ten': H, 'chan_mp': [P, ten_mp]}); da.add(H)
    for m in re.finditer(_D1 + r"\s+(?:thuộc|nằm\s+trên)\s+(?:cạnh|đoạn(?:\s+thẳng)?|đường\s+thẳng)\s+" + _DS, t, re.I):
        d = _dinh(m.group(2))
        if len(d) == 2:
            them(f'{m.group(1)} thuoc {d[0]} {d[1]}')
            if m.group(1) not in da: dung_.append({'ten': m.group(1), 'tren_dt': d}); da.add(m.group(1))
    for m in re.finditer(_DS + r"\s*(?:⊥|vuông\s+góc\s+với)\s*(?:mặt\s+(?:phẳng\s+)?(?:đáy\s+)?|mp\s*)?\(\s*" + _DS + r"\s*\)", t, re.I):
        a_, b_ = _dinh(m.group(1)), _dinh(m.group(2))
        if len(a_) == 2 and len(b_) >= 3: them(f'{a_[0]} {a_[1]} vuong mp ' + ' '.join(b_[:3]))
    for m in re.finditer(_DS + r"\s*(?:⊥|vuông\s+góc\s+với)\s*(?:mặt\s+(?:phẳng\s+)?)?đáy\b", t, re.I):
        a_ = _dinh(m.group(1)); kh_ = kh or khoi(text)
        if len(a_) == 2 and kh_ and kh_[0] == 'chop': them(f'{a_[0]} {a_[1]} vuong mp ' + ' '.join(kh_[1][1:4]))
    tg = []   # (tứ giác, kiểu)
    for m in re.finditer(r"(?:tứ\s+giác\s+|đáy\s+)?" + _DS + r"\s+là\s+hình\s+(bình\s+hành|chữ\s+nhật|vuông|thoi)", t, re.I):
        d = _dinh(m.group(1))
        if len(d) == 4: tg.append((d, m.group(2)))
    kh_ = kh or khoi(text)
    if kh_ and kh_[0] == 'chop' and len(kh_[1]) == 5:
        m = re.search(r"đáy\s+(?:" + _DS + r"\s+)?là\s+hình\s+(bình\s+hành|chữ\s+nhật|vuông|thoi)", t, re.I)
        if m: tg.append((kh_[1][1:], m.group(2)))
    for d, k in tg:
        A, B, C, D = d; k = re.sub(r'\s+', ' ', k.lower())
        them(f'{A} {B} song_song {D} {C}'); them(f'{A} {D} song_song {B} {C}')
        if k in ('chữ nhật', 'vuông'): them(f'{A} {B} vuong {A} {D}')
        if k in ('vuông', 'thoi'): them(f'{A} {B} bang {A} {D}')
    if kh_ and kh_[0] in ('hop', 'lang_tru'):
        n = len(kh_[1]) // 2; a_, b_ = kh_[1][:n], kh_[1][n:]
        for i in range(1, n): them(f'{a_[0]} {b_[0]} song_song {a_[i]} {b_[i]}')
        if kh_[0] == 'hop': them(f'{a_[0]} {a_[1]} song_song {a_[3]} {a_[2]}'); them(f'{a_[0]} {a_[3]} song_song {a_[1]} {a_[2]}')
    return qh, dung_


def van_ban_hinh(pkg, F):
    """[10c] (mã câu, đề + lời giải của câu chứa FIG) từ main.tex của gói — quan hệ hay nằm ở lời giải ("Gọi M là trung điểm BC")"""
    import pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import dung
    tex = (pathlib.Path(pkg) / 'main.tex').read_text(encoding='utf-8')
    for ma, a, b in dung.khoi_cau(tex):
        if re.search(r'fig/' + re.escape(F) + r'\b', tex[a:b]):
            return ma, re.sub(r'%\[[^\n]*\n', '', tex[a:b])
    return None, ''


def khung_g0(text):
    """[10c] khối trong đề -> (khung, diem) cho file khai g0_spec: khung AFFINE dựng từ ảnh 3 cạnh xuất phát từ một đỉnh (máy đo đỉnh trên gốc),
    mọi đỉnh khác có tọa độ trong khung đó (hộp: {0,1}^3; lăng trụ, tứ diện, chóp). None nếu đề không nêu khối máy biết."""
    kh = khoi(text)
    if not kh: return None
    loai, v = kh[0], kh[1]; t = _phang(text)
    if loai == 'hop':
        A, B, C, D, A1, B1, C1, D1 = v
        K = {'goc': A, 'e1': [A, B, 1], 'e2': [A, D, 1], 'e3': [A, A1, 1]}
        X = [(A, [0, 0, 0]), (B, [1, 0, 0]), (C, [1, 1, 0]), (D, [0, 1, 0]), (A1, [0, 0, 1]), (B1, [1, 0, 1]), (C1, [1, 1, 1]), (D1, [0, 1, 1])]
    elif loai == 'lang_tru':
        n = len(v) // 2; a, b = v[:n], v[n:]
        K = {'goc': a[0], 'e1': [a[0], a[1], 1], 'e2': [a[0], a[-1], 1], 'e3': [a[0], b[0], 1]}
        X = [(a[0], [0, 0, 0]), (a[1], [1, 0, 0]), (a[-1], [0, 1, 0])]
        if n == 4:
            hbh = re.search(r"(?:đáy|" + ''.join(a) + r")\s+là\s+hình\s+(?:bình\s+hành|chữ\s+nhật|vuông|thoi)|lăng\s+trụ\s+(?:đứng\s+)?tứ\s+giác\s+đều", t, re.I)
            X.append((a[2], [1, 1, 0] if hbh else None))
        X += [(q, [*x[1][:2], 1]) if x[1] else (q, None) for q, x in zip(b, X[:1] + X[1:2] + ([X[3]] if n == 4 else []) + X[2:3])]
        X = [(q, c) for q, c in X]
    elif loai in ('chop', 'tu_dien'):
        if loai == 'tu_dien': S, d = v[0], v[1:]
        else: S, d = v[0], v[1:]
        K = {'goc': d[0], 'e1': [d[0], d[1], 1], 'e2': [d[0], d[-1], 1], 'e3': [d[0], S, 1]}
        X = [(d[0], [0, 0, 0]), (d[1], [1, 0, 0]), (d[-1], [0, 1, 0]), (S, [0, 0, 1])]
        if len(d) == 4:
            hbh = re.search(r"đáy\s+(?:" + ''.join(d) + r"\s+)?là\s+hình\s+(?:bình\s+hành|chữ\s+nhật|vuông|thoi)|chóp\s+tứ\s+giác\s+đều", t, re.I)
            X.append((d[2], [1, 1, 0] if hbh else None))
    else:
        return None
    return K, X, loai, v


def selftest():
    de = (r"Trong không gian với hệ tọa độ \(Oxyz\) cho hình hộp \(ABCD\text{.}A'B'C'D'\). Biết \(A\left( 2\text{;}\,4\text{;}\,0 \right)\), "
          r"\(B\left( 4\text{;}\,0\text{;}\,0 \right)\), \(C\left( -1\text{;}\,4\text{;}\,-7 \right)\) và \(D'\left( 6\text{;}\,8\text{;}\,10 \right)\). Tìm tọa độ điểm \(B'\).")
    ok = True
    td = toa_do(de); kh = khoi(de); sd = suy_dinh(kh[0], kh[1], td)
    for ten, got, want in [('tọa độ', td, {'A': [2, 4, 0], 'B': [4, 0, 0], 'C': [-1, 4, -7], "D'": [6, 8, 10]}),
                           ('khối', (kh[0], kh[1], len(kh[2])), ('hop', ['A', 'B', 'C', 'D', "A'", "B'", "C'", "D'"], 12)),
                           ('suy', sd, {'D': [-3, 8, -7], "A'": [11, 4, 17], "B'": [13, 0, 17], "C'": [8, 4, 10]}),
                           ('thiếu', thieu(de, {'A': 1, 'B': 1}, ['A-B']), (['C', 'D', "A'", "B'", "C'", "D'"], 11)),
                           ('chóp', (khoi(r'Cho hình chóp \(S.ABCD\) có đáy') or (0, 0, []))[2][:5], [('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A'), ('S', 'A')]),
                           ('lăng trụ', (khoi(r"lăng trụ \(ABC.A'B'C'\)") or (0, []))[1], ['A', 'B', 'C', "A'", "B'", "C'"]),
                           ('ẩn chữ bị bỏ', toa_do(r'Gọi \(D\left( a;b;c \right)\), \(E(1;2;3)\)'), {'E': [1, 2, 3]}),
                           ('phân số', toa_do(r'\(M\left( \frac{1}{2};-\sqrt{3};0 \right)\)'), {'M': ['\\frac{1}{2}', '-\\sqrt{3}', 0]})]:
        if ten == 'thiếu': got = (got[0], len(got[1]))
        print(('ĐẠT ' if got == want else 'SAI ') + ten + ('' if got == want else f': {got} ≠ {want}')); ok &= got == want
    print('KẾT QUẢ:', 'ĐẠT' if ok else 'SAI'); return 0 if ok else 1


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    if len(sys.argv) > 1 and sys.argv[1] == 'selftest': sys.exit(selftest())
    if len(sys.argv) > 2 and sys.argv[1] == 'thu': print(khung_oxyz(sys.argv[2])[0]); sys.exit(0)
    print(__doc__)
