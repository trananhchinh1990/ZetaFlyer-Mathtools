#!/usr/bin/env python3
r"""eqcheck.py — [06k] tính lại mọi chuỗi bằng nhau trong main.tex (sympy), báo chỗ hai vế liền nhau KHÁC nhau.

  python3 eqcheck.py GOI/main.tex [--out GOI/QA/EQ_CHECK.md] [--json GOI/QA/eq_check.json] [--bo-qua CFG/bo_qua.yaml]

Đọc được: số (phẩy thập phân {,} / \text{,}), \frac \dfrac \sqrt[n]{}, ^, \cdot \times, nhân ngầm, \pi, e,
\ln \log \sin \cos \tan \cot \exp, |..| \left| \right|, \int_a^b … \mathrm{d}x (tích phân xác định), \left. F \right|_a^b,
F\Big|_a^b, biến x t u y z. Chuỗi trong lời giải viết nhiều dòng (dòng sau bắt đầu bằng "=") được nối với công thức trước.
Một vế có ký hiệu máy không hiểu (f(x), S, C, x_0, f', °, tích phân không cận …) -> bỏ qua vế đó (không đoán).
So sánh: hai vế đều là số -> sai số theo số chữ số thập phân ghi trong vế (≈ thì nới theo chữ số làm tròn);
hai vế chứa biến -> eqbien.py (nguyên hàm, đồng nhất thức sau f(x)=, thế nghiệm; chỉ trong lời giải). Chỉ BÁO (mã thoát 0); dòng KHÁC là việc model phải xem:
lỗi nguồn -> mkfix (nhóm 1) / SOURCE_ISSUES (nhóm 2); máy đọc sai -> khai CFG/bo_qua.yaml {"chuỗi con": "lý do"}.
"""
import re, sys, json, argparse, pathlib, random
import sympy as sp

VARS = {v: sp.Symbol(v) for v in 'xtuyz'}
FUNCS = {'ln': sp.log, 'log': sp.log, 'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 'cot': sp.cot, 'exp': sp.exp}


class Opaque(Exception):
    pass


# ---------------------------------------------------------------- tiền xử lý
def clean(f):
    f = re.sub(r'\\text\s*\{\s*\(?\s*(?:đvdt|đvtt|đvd|đơn vị[^}]*|USD|triệu đồng|cm|m|km|năm)\s*\)?\.?\s*\}', ' ', f)
    f = re.sub(r'\\text\{\.\}\s*$', '', f.strip())
    f = f.replace(r'\text{,}', '{,}').replace(r'\text{;}', ';').replace(r'\text{.}', r'\DOT ')
    f = re.sub(r'\\text\s*\{\s*\|\s*\}', r'\\Big|', f)
    f = re.sub(r'(?<![\d.])(\d{1,3})((?:\\DOT\s*\d{3}){2,})(?![\d])', lambda m: m.group(1) + re.sub(r'\\DOT\s*', '', m.group(2)), f)   # [14d] dấu chấm hàng nghìn 4.508.000 (≥ 2 nhóm 3 chữ số) là MỘT số
    f = re.sub(r'(?<![\d.])0\\DOT\s*(?=\d)', '0{,}', f)   # [16d] 0\text{.}7 = số thập phân (0·7 vô nghĩa)
    f = re.sub(r'\\(?:displaystyle|limits|nolimits|,|;|!|quad|qquad| )', ' ', f)
    f = f.replace('~', ' ').replace('−', '-')
    f = re.sub(r'\\(?:begin|end)\{array\}(?:\{[a-z|]*\})?', ' ', f).replace('\\\\', ' ')
    f = re.sub(r'\\(?:Big|big|Bigg|bigg)(?=[|.])', r'\\Big', f)
    f = re.sub(r'\\(?:Big|big|Bigg|bigg)[lr]?(?=[()\[\]])', '', f)
    return f


TOK = re.compile(r'''
   (?P<num>\d+(?:\{,\}\d+|,\d+(?=\D|$)|\.\d+)?)
 | (?P<diff>\\mathrm\{d\}\s*(?P<dv>[a-z]))
 | (?P<cmd>\\[A-Za-z]+|\\[{}|])
 | (?P<ch>[A-Za-z])
 | (?P<sym>[-+*/^_(){}\[\]|=<>!,;.'°])
 | (?P<ws>\s+)
''', re.X)


def tokenize(f):
    out, i = [], 0
    while i < len(f):
        m = TOK.match(f, i)
        if not m:
            out.append(('other', f[i])); i += 1; continue
        i = m.end()
        k = m.lastgroup if m.lastgroup != 'dv' else 'diff'
        if m.group('ws'): continue
        if m.group('num'): out.append(('num', m.group('num').replace('{,}', '.').replace(',', '.')))
        elif m.group('diff'): out.append(('diff', m.group('dv')))
        elif m.group('cmd'): out.append(('cmd', m.group('cmd')))
        elif m.group('ch'): out.append(('ch', m.group('ch')))
        else: out.append(('sym', m.group(0)))
    return out


# ---------------------------------------------------------------- parser
class P:
    THAM = frozenset()
    TEN = VARS   # tên biến được nối vào đối số không ngoặc (\\sin 2x); eqbien thêm tham số
    def __init__(s, toks): s.t, s.i = toks, 0
    def peek(s, k=0): return s.t[s.i + k] if s.i + k < len(s.t) else ('eof', '')
    def take(s): tk = s.peek(); s.i += 1; return tk
    def isv(s, v, k=0): return s.peek(k)[1] == v
    def expect(s, v):
        if not s.isv(v): raise Opaque('cần ' + v)
        s.take()

    def group(s):
        """{...} hoặc một token"""
        if s.isv('{'):
            s.take(); e = s.expr(stop=('}',)); s.expect('}'); return e
        k, v = s.peek()
        if k == 'num' and len(v) > 1:   # [22a-12] \\frac12x, \\sin^22x: không ngoặc -> TeX chỉ lấy MỘT chữ số
            s.t[s.i] = ('num', v[1:]); return sp.Integer(v[0])
        return s.atom()

    def expr(s, stop=()):
        e = s.term(stop)
        while True:
            tk = s.peek()
            if tk[1] in stop or tk[0] == 'eof': return e
            if tk[1] == '+': s.take(); e = e + s.term(stop)
            elif tk[1] == '-': s.take(); e = e - s.term(stop)
            elif tk[1] == r'\pm': raise Opaque('±')
            else: return e

    def term(s, stop=()):
        sign = 1
        while s.peek()[1] in '+-' and s.peek()[0] == 'sym':
            sign *= -1 if s.take()[1] == '-' else 1
        e = s.factor(stop)
        while True:
            tk = s.peek()
            if tk[0] == 'eof' or tk[1] in stop or tk[1] in ('+', '-', '=', '}', ')', ']', r'\right', '|', ';', ',', r'\approx'):
                if tk[1] == '|' and s.closing_bar(): pass
                elif tk[1] == r'\Big' and s.isv('|', 1): pass
                else: break
            if tk[1] in (r'\cdot', r'\times', '*', r'\DOT'): s.take(); e = e * s.factor(stop); continue
            if tk[1] == '/': s.take(); e = e / s.factor(stop); continue
            if tk[1] == r'\Big' and s.isv('|', 1):        # F\Big|_a^b
                s.take(); s.take(); e = s.evalbar(e); continue
            if tk[1] in ('=', r'\approx', r'\Rightarrow', r'\Leftrightarrow', r'\le', r'\ge', '<', '>', r'\ne', r'\leq', r'\geq'): break
            if tk[0] == 'diff': break
            e = e * s.factor(stop)
        return sign * e

    def closing_bar(s): return False

    def evalbar(s, F):
        a = b = None
        for _ in range(2):
            if s.isv('_'): s.take(); a = s.group()
            elif s.isv('^'): s.take(); b = s.group()
        if a is None or b is None: raise Opaque('thanh cận thiếu cận')
        fs = [v for v in F.free_symbols if v in VARS.values()]
        if len(fs) != 1: raise Opaque('thanh cận: biến?')
        v = fs[0]
        return F.subs(v, b) - F.subs(v, a)

    def factor(s, stop=()):
        base = s.atom()
        while s.isv("'"): raise Opaque("đạo hàm f'")
        if s.isv('^'):
            s.take()
            if s.isv('°') or (s.isv('{') and s.isv('°', 1)): raise Opaque('độ')
            ex = s.group()
            if base is sp.E: return sp.exp(ex)
            if base.is_Number and ex == 0 and base >= 15 and base % 5 == 0: raise Opaque('độ')   # [22a-12] 30^{0} = 30 độ
            if ex.is_number and abs(ex.evalf(6)) > 2000: raise Opaque('lũy thừa quá lớn')   # [22a-12] 9^{9^{9}} làm treo
            return base ** ex
        if s.isv('_'): raise Opaque('chỉ số')
        return base

    def atom(s):
        tk = s.take(); k, v = tk
        if k == 'num': return sp.Rational(v) if '.' not in v else sp.Rational(v)
        if k == 'ch':
            if v == 'e': return sp.E
            if v in VARS:
                if s.isv('_') or s.isv("'"): raise Opaque('chỉ số/đạo hàm')
                return VARS[v]
            raise Opaque('ký hiệu ' + v)
        if k == 'sym':
            if v == '(':
                e = s.expr(stop=(')',)); s.expect(')'); return e
            if v == '[':
                e = s.expr(stop=(']',)); s.expect(']'); return e
            if v == '{':
                e = s.expr(stop=('}',)); s.expect('}'); return e
            if v == '|':
                e = s.expr(stop=('|',)); s.expect('|'); return sp.Abs(e)
            raise Opaque('dấu ' + v)
        if k == 'cmd':
            if v in (r'\frac', r'\dfrac', r'\tfrac'):
                a = s.group(); b = s.group(); return a / b
            if v == r'\sqrt':
                n = 2
                if s.isv('['):
                    s.take(); n = s.expr(stop=(']',)); s.expect(']')
                return s.group() ** (sp.Integer(1) / n)
            if v == r'\pi': return sp.pi
            if v == r'\infty': raise Opaque('∞')
            if v[1:] in FUNCS:
                fn = FUNCS[v[1:]]; pw = None
                if v == r'\log':   # [22a-12] \log x là cơ số 10 (SGK), \log _{a}x cơ số a — trước đây đọc nhầm thành ln
                    cs = sp.Integer(10)
                    if s.isv('_'): s.take(); cs = s.group()
                    fn = lambda z, cs=cs: sp.log(z) / sp.log(cs)
                if s.isv('^'): s.take(); pw = s.group()
                arg = s.factor()
                while not (arg.free_symbols - s.THAM) and (s.peek()[0] == 'ch' and s.peek()[1] in s.TEN or s.isv(r'\pi')):   # [14d] \cos 2x = cos(2x), \sin 3\pi x
                    arg = arg * s.factor()
                r = fn(arg)
                return r ** pw if pw is not None else r
            if v == r'\left':
                d = s.take()[1]
                if d == '.':
                    e = s.expr(stop=(r'\right',)); s.expect(r'\right')
                    if not s.isv('|'): raise Opaque(r'\left. ?')
                    s.take(); return s.evalbar(e)
                close = {'(': ')', '[': ']', '|': '|', r'\{': r'\}'}.get(d)
                if close is None: raise Opaque('\\left' + d)
                e = s.expr(stop=(r'\right',)); s.expect(r'\right')
                d2 = s.take()[1]
                if d2 == '|' and d != '|' and (s.isv('_') or s.isv('^')):   # \left( F \right|_a^b
                    return s.evalbar(e)
                if d2 != close: raise Opaque('ngoặc lệch')
                return sp.Abs(e) if d == '|' else e
            if v == r'\int':
                a = b = None
                for _ in range(2):
                    if s.isv('_'): s.take(); a = s.group()
                    elif s.isv('^'): s.take(); b = s.group()
                if a is None or b is None: raise Opaque('nguyên hàm')
                body = s.intbody()
                dv = s.take()
                if dv[0] != 'diff': raise Opaque('thiếu vi phân')
                return sp.Integral(body, (VARS.get(dv[1]) or sp.Symbol(dv[1]), a, b))
            raise Opaque('lệnh ' + v)
        raise Opaque('token ' + v)

    def intbody(s):
        """thân tích phân: tới \\mathrm{d}x cùng cấp"""
        e = None
        while s.peek()[0] != 'diff':
            if s.peek()[0] == 'eof' or s.peek()[1] in ('=', r'\approx', '}', r'\right'): raise Opaque('thiếu vi phân')
            if s.peek()[1] in ('+', '-') and e is not None:
                op = s.take()[1]; t = s.term(); e = e + t if op == '+' else e - t
            else:
                t = s.term(); e = t if e is None else e * t
        return e if e is not None else sp.Integer(1)


def parse(txt):
    p = P(tokenize(txt))
    e = p.expr()
    if p.peek()[0] != 'eof': raise Opaque('còn thừa: ' + ''.join(x[1] for x in p.t[p.i:p.i + 6]))
    return e


# ---------------------------------------------------------------- chuỗi quan hệ
REL = re.compile(r'(?<!\\left)(?<!\\right)(=|\\approx)')
SEP = re.compile(r',|\\Rightarrow|\\Leftrightarrow|\\Leftarrow|\\le(?:q)?\b|\\ge(?:q)?\b|<|>|\\ne\b|;|\\quad|\\text\{\s*(?:và|hay|hoặc|nên|suy ra)\s*\}')


def top_split(f, rx):
    """tách theo rx chỉ ở cấp ngoài cùng (không trong {} () [])"""
    parts, depth, last = [], 0, 0
    i = 0
    while i < len(f):
        c = f[i]
        if c == '\\' and f.startswith(('\\left', '\\right'), i):
            j = i + (5 if f.startswith('\\left', i) else 6)
            depth += 1 if f.startswith('\\left', i) else -1
            i = j + 1; continue
        if c in '{([': depth += 1
        elif c in '})]': depth -= 1
        elif depth == 0:
            m = rx.match(f, i)
            if m:
                parts.append((f[last:i], m.group(0))); last = i = m.end(); continue
        i += 1
    parts.append((f[last:], None))
    return parts


def decimals(txt):
    ds = [len(m.group(1)) for m in re.finditer(r'\d(?:\{,\}|,)(\d+)', txt)]
    return max(ds) if ds else None


def value(e):
    if e.free_symbols - set(VARS.values()): raise Opaque('ký hiệu lạ')
    return e


def _int1(f, v, a, b):
    """tích phân xác định: tách tại nghiệm thực của các đối số |..| trong (a, b) rồi tính đúng từng khúc (tránh sai số cầu phương ở chỗ gãy)"""
    a, b = sp.nsimplify(a), sp.nsimplify(b)
    lo, hi = (a, b) if float(a) <= float(b) else (b, a)
    pts = set()
    for g in f.atoms(sp.Abs):
        arg = g.args[0]
        try:
            rr = sp.Poly(arg, v).real_roots() if arg.is_polynomial(v) else sp.solveset(arg, v, sp.Interval(lo, hi))
            pts |= {r for r in rr if float(lo) < float(r) < float(hi)}
        except Exception:
            raise Opaque('|..| khó')
    cuts = [lo] + sorted(pts, key=float) + [hi]
    tot = 0
    for c0, c1 in zip(cuts, cuts[1:]):
        m = (c0 + c1) / 2
        g = f.replace(lambda z: isinstance(z, sp.Abs), lambda z: z.args[0] * (1 if float(z.args[0].subs(v, m)) >= 0 else -1))
        try:
            r = sp.integrate(g, (v, c0, c1))
            if r.has(sp.Integral): raise ValueError
        except Exception:
            import mpmath
            fn = sp.lambdify(v, g, 'mpmath'); r = sp.Float(mpmath.quad(fn, [float(c0), float(c1)]), 30)
        tot += r
    return tot if float(a) <= float(b) else -tot


def numval(e):
    e = e.replace(lambda z: isinstance(z, sp.Integral) and not z.free_symbols,
                  lambda z: _int1(z.function, z.limits[0][0], z.limits[0][1], z.limits[0][2]))
    return complex(sp.N(e, 30))


def close(a, b, ta, tb, approx):
    if a.free_symbols or b.free_symbols: return None   # phương trình cần giải / biểu thức có biến: không so (tránh báo nhầm)
    va, vb = numval(a), numval(b)
    if abs(va.imag) > 1e-9 or abs(vb.imag) > 1e-9: return None
    va, vb = va.real, vb.real
    d = [x for x in (decimals(ta), decimals(tb)) if x is not None]
    tol = 1e-9 * max(1, abs(va), abs(vb))
    if d: tol = max(tol, 0.5 * 10 ** (-min(d)) * (2.0 if approx else 1.0001))
    elif approx: tol = max(tol, 0.5 * max(1, abs(va)) * 0.01)
    if approx:   # [14d] ≈ là làm tròn: sai số theo vế THÔ hơn (251,33 ≈ 251 -> 0,5; 4508263,795 ≈ 4508000 -> 500)
        def _buoc(t):
            t = t.strip()
            dd = decimals(t)
            if dd is not None: return 10.0 ** (-dd)
            m = re.fullmatch(r'-?\s*(\d+)', re.sub(r'\\DOT\s*|\s', '', t))
            if not m: return None
            z = len(m.group(1)) - len(m.group(1).rstrip('0'))
            return 10.0 ** min(z, len(m.group(1)) - 1)
        bs = [x for x in (_buoc(ta), _buoc(tb)) if x is not None]
        if bs: tol = max(tol, 0.5 * max(bs) * 1.0001)
    return abs(va - vb) <= tol


def chains_of_record(body):
    """-> list[(dòng, chuỗi công thức đã nối)]; công thức bắt đầu bằng = / \\approx nối vào công thức trước"""
    out = []
    for li, l in enumerate(body.split('\n')):
        if l.lstrip().startswith('%'): continue
        for m in re.finditer(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', l):
            f = clean(m.group(1) if m.group(1) is not None else m.group(2)).strip()
            if re.match(r'(=|\\approx)', f) and out:
                out[-1][1].append(f)
            else:
                out.append((li, [f]))
    return [(li, ' '.join(fs)) for li, fs in out]


def check_chain(f):
    res = []
    for seg, _ in top_split(f, SEP):
        parts = top_split(seg, REL)
        if len(parts) < 2: continue
        vals = []
        for txt, rel in parts:
            t = txt.strip().rstrip('.').strip()
            try:
                vals.append((t, value(parse(t)) if t else None, rel))
            except (Opaque, sp.SympifyError, TypeError, ValueError, ZeroDivisionError, RecursionError, AttributeError):
                vals.append((t, None, rel))
        for (ta, a, rel), (tb, b, _) in zip(vals, vals[1:]):
            if a is None or b is None: continue
            try:
                ok = close(a, b, ta, tb, rel == r'\approx')
            except Exception:
                ok = None
            if ok is None: continue
            res.append((ok, ta, tb, a, b))
    return res


def fmt(e):
    try:
        if e.free_symbols: return str(sp.simplify(e))[:60]
        v = sp.N(e, 12)
        r = sp.nsimplify(v, rational=False, tolerance=1e-12)
        return (f'{float(v):.6g}' + (f' (= {r})' if r.is_Rational and r.q < 1000 and not r.is_Integer else '')).replace('.', ',')
    except Exception:
        return str(e)[:60]


LABEL = re.compile(r'^(?:\\textit\{)?\\textbf\{((?:Câu|Bài[~ ]tập|Bài|Ví[~ ]dụ|Vận[~ ]dụng|Luyện[~ ]tập)[~ ]?[0-9.]*[a-z]?)')


def do_la(src):
    """[26b] $…$ -> \\(…\\) (cùng dòng, bỏ $$ và \\$), để đọc được tài liệu soạn tay"""
    return re.sub(r'(?<![\\$])\$(?!\$)((?:[^$\\\n]|\\.)+)\$(?!\$)', lambda m: '\\(' + m.group(1) + '\\)', src)


def blocks(src):
    """-> [(id, nhãn, dòng đầu (1-based), nội dung)]: record \\begin{ex} của gói V2; V1 (chưa bọc record) -> cắt theo nhãn Câu/Bài/Ví dụ"""
    bl = []
    for m in re.finditer(r'\\begin\{(ex|lythuyet)\}(?:\[[^\n]*?\])?\{([^}\n]*)\}[^\n]*\n(.*?)\\end\{\1\}', src, re.S):
        lab = re.search(r'%\[source_label: ([^\]]*)\]', m.group(3))
        bl.append((m.group(2), lab.group(1) if lab else m.group(2), src.count('\n', 0, m.start(3)) + 1, m.group(3)))
    if bl: return bl
    body = src.split('\\begin{document}', 1)[-1]; off = src.count('\n', 0, len(src) - len(body))
    cur, start, buf = 'đầu tài liệu', off + 1, []
    for i, l in enumerate(body.split('\n')):
        m = LABEL.match(l.strip())
        if m and buf:
            bl.append((cur, cur, start, '\n'.join(buf))); buf = []
        if m: cur, start = m.group(1).replace('~', ' ').rstrip('.'), off + i + 1
        buf.append(l)
    if buf: bl.append((cur, cur, start, '\n'.join(buf)))
    return bl


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('tex'); ap.add_argument('--out'); ap.add_argument('--json'); ap.add_argument('--bo-qua')
    a = ap.parse_args()
    import hienthi; _dg = []; src = hienthi.ve_dong(do_la(pathlib.Path(a.tex).read_text(encoding='utf-8')), _dg)   # [18a] gói đã giao: \\[…\\]/align* -> \\(…\\)
    bq = {}
    if a.bo_qua and pathlib.Path(a.bo_qua).exists():
        import cfg_yaml; bq = cfg_yaml.doc(a.bo_qua)
    rows, nok, nbq = [], 0, 0
    VOLY = re.compile(r'v[ôo]\W*l[ýíyi]|không\W+thỏa|mâu\W+thuẫn|\(loại\)|\(sai\)', re.I)   # [22c] chuỗi SAI CÓ CHỦ Ý (phản chứng, ý sai của Đúng/Sai)
    nvl = nbien = 0
    import eqbien
    for rid, labtxt, line0, body in blocks(src):
        bl_ = body.split('\n')
        for li, f in chains_of_record(body):
            for ok, ta, tb, va, vb in check_chain(f):
                if ok: nok += 1; continue
                if 0 <= li < len(bl_) and VOLY.search(bl_[li]): nvl += 1; continue
                why = next((v for k, v in bq.items() if re.sub(r'\s+', '', str(k)) in re.sub(r'\s+', '', ta + '=' + tb)), None)   # [23c] bỏ khoảng trắng
                if why: nbq += 1; continue
                rows.append({'id': rid, 'nhan': labtxt, 'dong': _dg[line0 + li - 1] if _dg else line0 + li,
                             'trai': ta[-70:], 'phai': tb[:70], 'gia_tri_trai': fmt(va), 'gia_tri_phai': fmt(vb)})
        for ok, loai, ta, tb, li in eqbien.kiem(body):   # [22a-12] đẳng thức có biến trong lời giải
            if ok: nbien += 1; continue
            if 0 <= li < len(bl_) and VOLY.search(bl_[li]): nvl += 1; continue
            why = next((v for k, v in bq.items() if re.sub(r'\s+', '', str(k)) in re.sub(r'\s+', '', ta + '=' + tb)), None)
            if why: nbq += 1; continue
            rows.append({'id': rid, 'nhan': labtxt, 'dong': _dg[line0 + li - 1] if _dg else line0 + li, 'trai': ta[-70:], 'phai': tb[:70],
                         'gia_tri_trai': {'nguyen_ham': 'đạo hàm vế trái', 'dong_nhat': 'thay số vào vế trái', 'the_nghiem': 'thế nghiệm vào vế trái'}[loai], 'gia_tri_phai': 'vế phải'})
    nok += nbien
    L = ['# EQ_CHECK — tính lại chuỗi bằng nhau (eqcheck.py, sympy)', '',
         f'Tổng: {nok} cặp KHỚP ({nbien} có biến), {len(rows)} KHÁC' + (f', {nbq} đã khai bỏ qua (bo_qua.yaml)' if nbq else '') + (f', {nvl} sai có chủ ý (dòng ghi vô lý/loại/mâu thuẫn — không tính)' if nvl else '') + '.', '']
    if rows:
        L += ['| Câu | dòng | vế trái | vế phải | trái = | phải = |', '|---|---|---|---|---|---|']
        for r in rows:
            L.append(f"| {r['nhan']} ({r['id'].split('.')[-1]}) | {r['dong']} | `{r['trai']}` | `{r['phai']}` | {r['gia_tri_trai']} | {r['gia_tri_phai']} |".replace('\\|', '|'))
        L += ['', 'Mỗi dòng KHÁC: lỗi nguồn -> mkfix (nhóm 1, kết luận không đổi) hoặc SOURCE_ISSUES + bản sửa `cho_duyet` (nhóm 2); '
              'máy đọc sai -> CFG/bo_qua.yaml `"chuỗi con của vế": "lý do"`.']
    txt = '\n'.join(L) + '\n'
    if a.out: pathlib.Path(a.out).write_text(txt, encoding='utf-8')
    if a.json: pathlib.Path(a.json).write_text(json.dumps({'khop': nok, 'khac': rows, 'bo_qua': nbq}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'eqcheck: Tổng: {nok} cặp KHỚP ({nbien} có biến), {len(rows)} KHÁC' + (f', {nbq} bỏ qua' if nbq else ''))
    for r in rows[:30]:
        print(f"  KHÁC {r['nhan']} dòng {r['dong']}: {r['trai'][-40:]} = {r['phai'][:40]}  ({r['gia_tri_trai']} ≠ {r['gia_tri_phai']})")


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    random.seed(1)
    main()
