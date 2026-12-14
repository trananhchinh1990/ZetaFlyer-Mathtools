#!/usr/bin/env python3
"""pacheck.py — [22d] SO PHƯƠNG ÁN A–D VỚI KẾT QUẢ LỜI GIẢI (câu trắc nghiệm 4 phương án). BẮT BUỘC trước khi giao
(người dùng quy định 2026-11-22; SKILL mục 1 bước 5 + mục 7).

Dùng:  python3 pacheck.py GOI [--bo-qua CFG/bo_qua.yaml] [--json GOI/QA/pa_check.json]   (GOI = <tên>_V1 hoặc _V2)
Máy làm, mỗi câu TN có đáp án X:
  1. tách 4 phương án của đề; phương án "toán thuần" (cả phương án là công thức) mới kiểm, phương án chữ -> bỏ qua (đếm);
  2. tìm phương án nào CÓ trong lời giải: (a) trùng chuỗi sau chuẩn hóa; (b) phương trình tương đương (sympy:
     hai vế trừ nhau tỉ lệ với nhau, vd. x+y-z=0 ~ 2x+2y-2z=0); (c) số bằng số (phân số, căn) ở công thức của lời giải;
  3. KHÁC khi: lời giải khớp phương án Y ≠ X; hoặc lời giải KHÔNG khớp phương án nào (kết quả lời giải khác cả 4 phương án,
     vd. lời giải ra 17z mà các phương án ghi 15z). Chỉ BÁO; model xử lý: lỗi nguồn nhóm 1 (mkfix) / nhóm 2 (SOURCE_ISSUES),
     máy đọc sai -> CFG/bo_qua.yaml `"PA <ID>": "lý do"` (ví dụ `"PA TN07": "phương án là khoảng, lời giải viết bất phương trình"`).
Mã thoát 0; in `pacheck: n KHỚP, k KHÁC, m bỏ qua`.
"""
import json, pathlib, re, sys

T = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(T))
import mathdb_convert as MC   # noqa: E402

try:
    import sympy as sp
    from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
    TR = standard_transformations + (implicit_multiplication_application,)
except Exception:   # sympy thiếu -> chỉ so chuỗi
    sp = None


def options(stem):
    stem = re.sub(r'\\choice\{', '', stem)                                          # [22e] \choice{A}{B}{C}{D} (choice_wrap) -> như dòng phương án thường
    stem = re.sub(r'\}\s*\{(?=\\(?:textbf|underline|uline)\{)', ' ', stem)
    st = re.sub(r'\\(?:u|under)line\{(\\textbf\{[A-D]\})\}', r'\1', stem)          # \underline{\textbf{B}}\textbf{.~} -> \textbf{B}\textbf{.~}
    st = re.sub(r'\\(?:u|under)line\{([A-D])\}', r'\1', st.replace('\\uline{', '\\uline{'))
    st = st.replace('}\\textbf{', '')                                                # -> \textbf{B.~}
    pos = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r'\\textbf\{(?:\\(?:u|under)line\{)?([A-D])\}?\.[~ ]?\}', st)]
    if [p[2] for p in pos] != list('ABCD'): return None
    out = {}
    for i, (a, b, x) in enumerate(pos):
        e = pos[i + 1][0] if i + 1 < 4 else len(st)
        out[x] = st[b:e].strip().rstrip('.').strip()
    return out


def pure_math(o):
    """phương án chỉ gồm MỘT công thức \\( … \\) (cho phép dấu chấm/khoảng trắng) -> nội dung công thức, không thì None."""
    t = re.sub(r'^(?:\\quad|~|\\,|\s|\})+|(?:\\quad|~|\\,|\s|\}|\.)+$', '', o)
    m = re.fullmatch(r'\\\((.*?)\\\)', t, re.S)
    if m and '\\(' not in m.group(1): return m.group(1)
    # nhiều công thức nối bằng ';' / ',' / 'và' (vd. hai phương trình): ghép bằng ';'
    fs = re.findall(r'\\\((.*?)\\\)', t, re.S)
    rest = re.sub(r'\\\(.*?\\\)', '', t, flags=re.S)
    if len(fs) >= 2 and re.fullmatch(r'(?:[;,]|và|\\text\{[;,]\s*\}|\s|~|\\quad|\.)*', rest): return ';'.join(fs)
    return None


def norm2(t):
    """chuẩn hóa để SO CHUỖI: _mnorm + \\overrightarrow -> \\vec, bỏ \\text{…}, ',' ≡ ';', bỏ tiền tố '(P):'."""
    t = MC._mnorm(t).replace('\\overrightarrow', '\\vec').replace('\\dfrac', '\\frac').replace('\\tfrac', '\\frac')
    t = re.sub(r'\\text\{([^{}]*)\}', r'\1', t).replace(',', ';').rstrip('.;')
    return t


def body(o):
    """bỏ tiền tố tên '(P):' / 'A:' của phương án."""
    return re.sub(r'^.{0,12}?:(?=.)', '', norm2(o)) if ':' in norm2(o)[:14] else norm2(o)


def to_sym(t):
    """LaTeX gọn -> sympy (None nếu không đọc được)."""
    if sp is None: return None
    e = MC._mnorm(t)
    e = re.sub(r'\\text\{([^{}]*)\}', r'\1', e).replace('\\cdot', '*').replace('\\times', '*')
    e = re.sub(r'\{,\}', '.', e); e = re.sub(r'(?<=\d),(?=\d)', '.', e)
    for _ in range(4):
        e = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', e)
        e = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', e)
    e = e.replace('{', '(').replace('}', ')').replace('^', '**')
    if re.search(r'\\|[;\[\]|]', e): return None
    try: return parse_expr(e, transformations=TR)
    except Exception: return None


def eq_poly(t):
    """'lhs=rhs' -> sympy lhs-rhs; None nếu không phải đúng một dấu =."""
    if t.count('=') != 1 or re.search(r'\\(?:le|ge|ne|in|Rightarrow|Leftrightarrow)|<|>', t): return None
    a, b = t.split('=')
    a = re.sub(r'\\text\{\s*:\s*\}', ':', a).split(':')[-1]   # '(P):2x+y-z' / '(P)\\text{:}2x…' -> '2x+y-z'
    A, B = to_sym(a), to_sym(b)
    if A is None or B is None: return None
    try: return sp.expand(A - B)
    except Exception: return None


def proportional(p, q):
    try:
        if p == 0 or q == 0 or not p.free_symbols or p.free_symbols != q.free_symbols: return False
        r = sp.simplify(p / q)
        return not r.free_symbols and r != 0
    except Exception:
        return False


def sol_maths(sol):
    xs = [MC._mnorm(x) for x in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', sol, re.S) for x in x if x]
    out = []
    for x in xs:   # tách chuỗi \Leftrightarrow / \Rightarrow / dấu ; , ở ngoài ngoặc
        out += [y for y in re.split(r'\\(?:Leftrightarrow|Rightarrow|Leftarrow)|\\text\{hay\}', x) if y]
    return out


def line_of(t):
    """[23c] phương trình đường thẳng (tham số {x=…, y=…, z=…} hoặc chính tắc (x-a)/u=(y-b)/v=(z-c)/w) -> (điểm, vectơ chỉ phương) sympy; None nếu không phải."""
    if sp is None: return None
    e = MC._mnorm(t)
    m = re.search(r'x=(.*?)\\{1,2}\s*y=(.*?)\\{1,2}\s*z=(.*?)\\end\{array\}', e)   # _mnorm có thể gộp '\\' thành '\'
    if m:
        ex = [re.sub(r'\\left|\\right', '', g).strip().rstrip('.') for g in m.groups()]
        ps = set(re.findall(r'(?<![\\a-zA-Z])([a-wA-W](?:_\{?\w+\}?)?)(?![a-zA-Z])', ' '.join(ex))) - {'x', 'y', 'z'}
        if len(ps) != 1: return None
        par = ps.pop(); ex = [x.replace(par, '(T)') for x in ex]
        v = [to_sym(x) for x in ex]
        if any(w is None for w in v): return None
        T = sp.Symbol('T')
        try:
            P = [sp.nsimplify(w.subs(T, 0)) for w in v]; U = [sp.nsimplify(sp.diff(w, T)) for w in v]
        except Exception: return None
        return (P, U) if any(U) and all(not w.free_symbols for w in P + U) else None
    m = re.fullmatch(r'\s*\\frac\{x([^{}]*)\}\{([^{}]*)\}=\\frac\{y([^{}]*)\}\{([^{}]*)\}=\\frac\{z([^{}]*)\}\{([^{}]*)\}\s*\.?\s*', e)
    if m:
        g = m.groups(); P, U = [], []
        for off, den in ((g[0], g[1]), (g[2], g[3]), (g[4], g[5])):
            a, b = to_sym('0' + off if off else '0'), to_sym(den)
            if a is None or b is None or a.free_symbols or b.free_symbols: return None
            P.append(-a); U.append(b)
        return P, U
    return None


def same_line(L1, L2):
    (P, U), (Q, V) = L1, L2
    cr = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    try:
        return all(sp.simplify(c) == 0 for c in cr(U, V) + cr(U, [Q[i] - P[i] for i in range(3)]))
    except Exception:
        return False


def bo_so(t):
    """[10a] '(1;2;2)' / 'A(1;2;2)' / '\\left( 1;-\\frac{1}{2};0 \\right)' -> [1, 2, 2] (2–3 số); None nếu không phải bộ số."""
    e = re.sub(r'\\left|\\right|\\text\{([^{}]*)\}', lambda m: m.group(1) or '', MC._mnorm(t)).strip().rstrip('.')
    m = re.fullmatch(r'(?:[A-Za-z](?:\'|_\{?\w+\}?)?\s*=?\s*)?\((.*)\)', e)
    if not m: return None
    xs = [x for x in re.split(r'[;,]', m.group(1)) if x.strip()]
    if not 2 <= len(xs) <= 3: return None
    v = [to_sym(x) for x in xs]
    if any(w is None or getattr(w, 'free_symbols', {1}) for w in v): return None
    return v


def he_so(sol):
    """[10a] hệ trong lời giải {a=1 \\\\ b=2 \\\\ c=2} -> [[1, 2, 2], …] (mỗi dòng 'biến = số')."""
    out = []
    for blk in re.findall(r'\\begin\{array\}\{[^}]*\}(.*?)\\end\{array\}', sol, re.S):
        rows = [r_.strip() for r_ in re.split(r'\\\\', blk) if r_.strip()]
        v = []
        for r_ in rows:
            m = re.fullmatch(r'[A-Za-z](?:_\{?\w+\}?)?\s*=\s*(.+?)[.;,]?', r_)
            w = to_sym(m.group(1)) if m else None
            if w is None or getattr(w, 'free_symbols', {1}): v = None; break
            v.append(w)
        if v and 2 <= len(v) <= 3: out.append(v)
    return out


def match(opt, sol_norm, maths, sol=''):
    """opt (LaTeX công thức) có trong lời giải? -> 'chuoi' | 'tuong_duong' | 'so' | None"""
    if sp is not None and sol:   # [10a] bộ tọa độ (1;2;2) = hệ {a=1, b=2, c=2} của lời giải (4_4 TN07 báo nhầm)
        bo = bo_so(opt)
        if bo is not None:
            for h in he_so(sol):
                try:
                    if len(h) == len(bo) and all(abs(float(sp.N(x - y))) < 1e-9 for x, y in zip(bo, h)): return 'he'
                except Exception: pass
    Lo = line_of(opt)   # [23c] cùng một đường thẳng, khác cách chọn điểm/tham số (TN34 2_2) -> khớp
    if Lo is not None:
        for m in maths:
            Lm = line_of(m)
            if Lm is not None and same_line(Lo, Lm): return 'cung_duong_thang'
    parts = [x for x in re.split(r';(?![^()]*\))', body(opt)) if x] if re.search(r'=.*;.*=', body(opt)) else [body(opt)]
    if len(parts) > 1:   # phương án gồm nhiều phương trình/giá trị: MỌI phần phải có trong lời giải
        ks = [match(x, sol_norm, maths) for x in parts]
        return 'nhieu_phan' if all(ks) else None
    o = parts[0]
    if len(o) >= 2 and o in sol_norm: return 'chuoi'
    if '=' in o:   # '\\vec{c}=(2;-6;-1)': vế phải (đủ dài, không chỉ là 0) có trong lời giải
        rhs = o.split('=')[-1]
        if len(rhs) >= 3 and rhs in sol_norm: return 've_phai'
    if sp is None: return None
    po = eq_poly(o)
    if po is not None:
        for m in maths:
            for part in re.split(r'(?<![<>!\\])[;,](?![^()]*\))', m):
                # phương trình dạng a=b trong lời giải; chuỗi a=b=c: mọi cặp kề
                sides = part.split('=')
                if len(sides) < 2: continue
                for i in range(len(sides) - 1):
                    q = eq_poly(sides[i] + '=' + sides[i + 1])
                    if q is not None and proportional(po, q): return 'tuong_duong'
        return None
    v = to_sym(o)
    if v is not None and not getattr(v, 'free_symbols', {1}):
        for m in maths:
            for side in re.split(r'=|\\approx', m)[1:]:
                w = to_sym(side.rstrip('.'))
                try:
                    if w is not None and not w.free_symbols and abs(float(sp.N(v - w))) < 1e-9: return 'so'
                except Exception: pass
    return None


def check_record(r):
    """-> ('KHOP'|'KHAC'|'BO_QUA', ghi chú)"""
    ans = (r.get('answer') or '').strip()
    if r.get('question_type') != 'trac_nghiem_4pa' or ans not in list('ABCD'): return 'BO_QUA', 'không phải TN / chưa có đáp án'
    ops = options(r.get('stem_tex') or '')
    if not ops: return 'BO_QUA', 'không tách được 4 phương án'
    pm = {x: pure_math(v) for x, v in ops.items()}
    if not all(pm.values()): return 'BO_QUA', 'phương án có chữ (không kiểm bằng máy)'
    sol = r.get('solution_tex') or ''
    if len(re.sub(r'\\textbf\{\s*Lời[\s~]giải\s*\}|\\centering|\\par|\\quad|[{}\s~.:]', '', sol)) < 3:   # [10a] chỉ còn tiêu đề "Lời giải" (4_4 TN05/06 báo nhầm)
        return 'BO_QUA', 'không có lời giải'
    ns, maths = norm2(sol), sol_maths(sol)
    m_ = re.findall(r'(?:phương\W+án|Chọn|chọn|đáp\W+án)\W{0,3}(?:\\textbf\{|\\underline\{)*([A-D])\b', sol.replace('~', ' '))
    hit = {x: match(v, ns, maths, sol) for x, v in pm.items()}
    # [23a] kết luận là MỘT công thức đứng riêng sau "bằng / là / được" (… đến mặt phẳng z=0 bằng \(2\)): phương án ngắn (1 ký tự) vẫn khớp
    _kl = [(norm2(f_), sol[max(0, m_k.start() - 40):m_k.start()].replace('~', ' ')) for m_k in re.finditer(r'\\\((.*?)\\\)', sol, re.S) for f_ in [m_k.group(1)]]
    for x, v in pm.items():
        if not hit[x] and any(f_ == body(v) and re.search(r'(?:bằng|là|được|=)\s*$', pre_) for f_, pre_ in _kl): hit[x] = 'ket_luan'
    hit = {x: k for x, k in hit.items() if k}
    # bỏ phương án là chuỗi con của phương án khác cũng khớp (như answer_from_solution)
    hit = {x: k for x, k in hit.items() if not any(y != x and MC._mnorm(pm[x]) in MC._mnorm(pm[y]) for y in hit)}
    if ans in hit: return 'KHOP', f'phương án {ans} có trong lời giải ({hit[ans]})'
    if not hit and m_ and set(m_) == {ans}: return 'KHOP', f'lời giải kết luận chọn {ans} (không tìm thấy công thức của phương án; xem nếu nghi)'
    if hit: return 'KHAC', f'đáp án {ans} nhưng lời giải khớp phương án {", ".join(sorted(hit))} ({"; ".join(f"{x}: {pm[x]}" for x in sorted(hit))})'
    return 'KHAC', f'kết quả lời giải không khớp phương án nào (đáp án {ans}: `{pm[ans]}`) — tính lại; khác cả 4 phương án thường là lỗi số liệu của đề/phương án'


def main(pkg, bo_qua=None, js=None):
    import scan
    pkg = pathlib.Path(pkg).resolve()
    bq = {}
    if bo_qua and pathlib.Path(bo_qua).exists():
        import cfg_yaml; bq = cfg_yaml.doc(bo_qua)
    rows, n = [], {'KHOP': 0, 'KHAC': 0, 'BO_QUA': 0, 'DA_KHAI': 0}
    ten = set(); dung_khoa = set()
    for r in scan.analyze(pkg):
        if r.get('kind') != 'ex': continue
        ten |= {f"PA {r['id'].split('.')[-1]}", f"PA {r['id']}"}
        k, note = check_record(r)
        if note.startswith('không phải TN'): continue
        tail = r['id'].split('.')[-1]
        if k == 'KHAC' and any(re.sub(r'\s+', ' ', str(key)).strip() in (f'PA {tail}', f'PA {r["id"]}') for key in bq):
            k = 'DA_KHAI'; dung_khoa |= {key for key in bq if re.sub(r'\s+', ' ', str(key)).strip() in (f'PA {tail}', f'PA {r["id"]}')}
        n[k] += 1
        if k == 'KHAC': rows.append({'id': r['id'], 'nhan': r.get('source_label', tail), 'ghi_chu': note})
    L = ['# PA_CHECK — so phương án A–D với kết quả lời giải (pacheck.py)', '',
         f"Tổng: {n['KHOP']} câu KHỚP, {n['KHAC']} KHÁC, {n['BO_QUA']} câu TN máy không kiểm được (phương án chữ, không tách được — model tự đối chiếu)"
         + (f", {n['DA_KHAI']} đã khai bo_qua" if n['DA_KHAI'] else '') + '.', '']
    L += [f"- KHÁC · {x['nhan']} ({x['id'].split('.')[-1]}): {x['ghi_chu']}" for x in rows]
    # [24e] khóa bo_qua gõ sai trước đây im lặng (L12_C5_2_4: khai cả ID dài sai mẫu -> cảnh báo vẫn hiện như chưa khai)
    sai_khoa = [str(k_) for k_ in bq if str(k_).startswith('PA') and re.sub(r'\s+', ' ', str(k_)).strip() not in ten]
    thua = [str(k_) for k_ in bq if str(k_).startswith('PA') and str(k_) not in sai_khoa and k_ not in dung_khoa]
    for k_ in sai_khoa: L.append(f'- KHÓA bo_qua KHÔNG KHỚP câu nào: "{k_}" — viết `"PA <đuôi ID>"`, ví dụ `"PA TN09"`'); print(f'pacheck: CẢNH BÁO khóa bo_qua không khớp câu nào: "{k_}" (viết "PA TN09")')
    for k_ in thua: L.append(f'- khóa bo_qua thừa (câu đã KHỚP): "{k_}" — xóa được'); print(f'pacheck: khóa bo_qua thừa (câu đã khớp): "{k_}"')
    (pkg / 'QA').mkdir(exist_ok=True); (pkg / 'QA' / 'PA_CHECK.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    (pathlib.Path(js) if js else pkg / 'QA' / 'pa_check.json').write_text(json.dumps({'tong': n, 'khac': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"pacheck: {n['KHOP']} KHỚP, {n['KHAC']} KHÁC, {n['BO_QUA']} bỏ qua" + (f", {n['DA_KHAI']} đã khai" if n['DA_KHAI'] else '') + ' -> QA/PA_CHECK.md')
    if rows: print('MODEL_CAN_LAM: xem từng dòng KHÁC trong QA/PA_CHECK.md, TÍNH LẠI: lỗi nguồn không đổi đáp án -> mkfix (nhóm 1); '
                   'đổi đáp án/phương án -> SOURCE_ISSUES (nhóm 2); máy đọc sai -> CFG/bo_qua.yaml `"PA <ID>": "lý do"`')
    return rows


def selftest():
    R = lambda stem, sol, a: {'question_type': 'trac_nghiem_4pa', 'answer': a, 'stem_tex': stem, 'solution_tex': sol}
    st = r'Hỏi? \textbf{A.}~\(x+y-z=0\). \textbf{B.}~\(2x-y=0\). \textbf{C.}~\(x-z+1=0\). \textbf{D.}~\(y=0\).'
    ca = [(R(st, r'Vậy \(\left( P \right):2x+2y-2z=0\).', 'A'), 'KHOP'),
          (R(st, r'Vậy \(\left( P \right):2x-y=0\).', 'A'), 'KHAC'),
          (R(st, r'Vậy \(\left( P \right):3x+y=0\).', 'A'), 'KHAC'),
          (R(r'\textbf{A.}~\(\frac{1}{2}\). \textbf{B.}~\(2\). \textbf{C.}~\(3\). \textbf{D.}~\(4\).', r'Ta có \(d=\frac{2}{4}\).', 'A'), 'KHOP'),
          (R(r'\textbf{A.}~Đúng. \textbf{B.}~Sai. \textbf{C.}~\(3\). \textbf{D.}~\(4\).', r'x', 'A'), 'BO_QUA')]
    ok = 0
    for i, (r, want) in enumerate(ca, 1):
        got = check_record(r)[0]; ok += got == want
        print(('ĐẠT' if got == want else 'SAI'), f'ca {i}: {got} (cần {want})')
    print('KẾT QUẢ:', 'ĐẠT' if ok == len(ca) else 'SAI'); sys.exit(0 if ok == len(ca) else 1)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    if sys.argv[1:] == ['--selftest']: selftest()
    a = sys.argv[1:]
    main(a[0], a[a.index('--bo-qua') + 1] if '--bo-qua' in a else None, a[a.index('--json') + 1] if '--json' in a else None)
