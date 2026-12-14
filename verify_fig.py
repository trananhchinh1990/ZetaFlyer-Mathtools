"""Kiem tra SO LIEU hinh ve lai theo ham so (2026-10-19 opt) — thay cho viec tinh lai bang tay.

    import verify_fig as V
    V.tex2num(r'$1+\\frac{\\sqrt{7}}{8}$')      # -> 1 + sqrt(7)/8 (sympy) ; None neu khong doc duoc (vd. S(r))
    V.check_bbt(fn, xs, rows, bars)            # bbt_tikz.table(..., fn=...) goi tu dong
    V.check_graph(...)                         # graph_tikz.graph_src goi tu dong

Moi muc loi: {'level': 'LỖI'|'CẢNH BÁO'|'GHI CHÚ', 'code': ..., 'msg': ...}
"""
import math, re
import sympy as sp

X = sp.symbols('x')


def issue(level, code, msg):
    return {'level': level, 'code': code, 'msg': msg}


# ------------------------------------------------------------------ LaTeX -> so
def _brace(s, i):
    """s[i] == '{' -> (noi dung, chi so sau '}')"""
    d = 0
    for j in range(i, len(s)):
        if s[j] == '{': d += 1
        elif s[j] == '}':
            d -= 1
            if d == 0: return s[i + 1:j], j + 1
    raise ValueError('ngoac')


def _conv(s):
    s = s.strip()
    out, i = '', 0
    while i < len(s):
        if s.startswith(('\\frac', '\\dfrac', '\\tfrac'), i):
            i = s.index('{', i); a, i = _brace(s, i)
            while s[i] == ' ': i += 1
            b, i = _brace(s, i); out += '((%s)/(%s))' % (_conv(a), _conv(b)); continue
        if s.startswith('\\sqrt', i):
            i += 5; n = '2'
            if i < len(s) and s[i] == '[':
                j = s.index(']', i); n = s[i + 1:j]; i = j + 1
            if i < len(s) and s[i] == '{': a, i = _brace(s, i)
            else: a, i = s[i], i + 1
            out += '(root((%s),(%s)))' % (_conv(a), _conv(n)); continue
        if s[i] == '^':
            i += 1
            if s[i] == '{': a, i = _brace(s, i)
            else: a, i = s[i], i + 1
            out += '**(%s)' % _conv(a); continue
        if s[i] == '{':
            a, i = _brace(s, i); out += '(%s)' % _conv(a); continue
        out += s[i]; i += 1
    return out


def tex2num(t):
    """Nhan LaTeX -> gia tri sympy (so, +-oo). Khong doc duoc (co chu, ham ten) -> None."""
    if t is None: return None
    s = str(t).strip()
    if not s: return None
    s = s.replace('$', '')
    s = re.sub(r'\\(left|right|displaystyle|mathrm|text|,|;|!|quad)\b', ' ', s)
    s = s.replace('\\,', '').replace('{,}', '.').replace('\\cdot', '*').replace('\\times', '*')
    s = s.replace('\\pi', '(pi)').replace('\\infty', 'oo').replace('−', '-').replace('\u2009', '').replace('~', '')
    s = re.sub(r'(?<=\d)\s+(?=\d{3}\b)', '', s)   # 1 200 -> 1200
    s = re.sub(r'(?<=\d),(?=\d)', '.', s)          # 0,75 -> 0.75
    s = s.replace('\\', ' \\')
    try:
        e = _conv(s.replace(' \\', '\\'))
    except Exception:
        return None
    if re.search(r'\\|[A-Za-zÀ-ỹ]', re.sub(r'\b(root|pi|oo|sqrt)\b', '', e)): return None
    from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
    try:
        v = parse_expr(e.replace(' ', ''), transformations=standard_transformations + (implicit_multiplication_application,),
                       local_dict={'root': sp.root, 'pi': sp.pi, 'oo': sp.oo})
        v = sp.nsimplify(v) if v.is_number else None
        return v
    except Exception:
        return None


def same(a, b, rel=1e-6):
    if a is None or b is None: return None
    if a in (sp.oo, -sp.oo) or b in (sp.oo, -sp.oo): return a == b
    try: fa, fb = float(a), float(b)
    except Exception: return None
    return abs(fa - fb) <= rel * max(1.0, abs(fa), abs(fb))


def fmt(v):
    if v is None: return '?'
    if v in (sp.oo, -sp.oo): return '+∞' if v == sp.oo else '−∞'
    try: return ('%.6g' % float(v)).replace('.', ',')
    except Exception: return str(v)


# ------------------------------------------------------------------ BBT
def _var(fn):
    fs = list(sp.sympify(fn).free_symbols)
    return fs[0] if len(fs) == 1 else X


def _val(fn, v, a, side=None):
    """gia tri / gioi han cua fn tai a (side '+' / '-' / None)."""
    if a in (sp.oo, -sp.oo): return sp.limit(fn, v, a)
    if side is None:
        try:
            r = fn.subs(v, a)
            if r.is_finite: return sp.nsimplify(sp.simplify(r))
        except Exception: pass
        l, r = sp.limit(fn, v, a, '-'), sp.limit(fn, v, a, '+')
        return l if l == r else None
    return sp.limit(fn, v, a, side)


def _sgn(e):
    try:
        f = float(e)
        return '+' if f > 1e-12 else ('-' if f < -1e-12 else '0')
    except Exception:
        return None


def _probe(a, b):
    if a == -sp.oo and b == sp.oo: return 0
    if a == -sp.oo: return b - 1 - abs(b)
    if b == sp.oo: return a + 1 + abs(a)
    return (a + b) / 2


def check_bbt(fn, xs, rows, bars=()):
    """Kiem tra bang bien thien so voi ham so fn: dau dao ham tung khoang, so 0 cua dao ham, gia tri / gioi han tai cac moc,
    chieu mui ten. fn: bieu thuc sympy (1 bien)."""
    fn = sp.sympify(fn); v = _var(fn); d = sp.diff(fn, v); iss = []
    P = [tex2num(t) for t in xs]
    for t, p in zip(xs, P):
        if p is None: iss.append(issue('CẢNH BÁO', 'x_unparsed', f'không đọc được mốc x "{t}" — bỏ qua cột này'))
    n = len(xs)
    sign_row = next((r for r in rows if r['type'] == 'sign'), None)
    var_row = next((r for r in rows if r['type'] == 'var'), None)
    exp_sign = {}
    for k in range(n - 1):
        a, b = P[k], P[k + 1]
        if a is None or b is None: continue
        exp_sign[k] = _sgn(d.subs(v, _probe(a, b)))
    if sign_row:
        cells = [c.replace('$', '').strip() for c in sign_row['cells']]
        for i, c in enumerate(cells):
            if i % 2:   # khoang
                k = i // 2; e = exp_sign.get(k)
                if c in '+-' and c and e and c != e:
                    iss.append(issue('LỖI', 'sign', f"dấu {sign_row['label']} trên khoảng ({xs[k]}; {xs[k + 1]}) ghi {c}, tính ra {e}"))
            else:
                k = i // 2; a = P[k]
                if a is None or a in (sp.oo, -sp.oo): continue
                dv = _val(d, v, a) if k not in bars else None
                if c == '0' and (dv is None or not same(dv, 0)):
                    root = None
                    try:
                        root = sp.nsolve(d, v, float(a))
                        root = root if abs(float(root) - float(a)) <= 0.02 * max(1.0, abs(float(a))) else None
                    except Exception: pass
                    if root is not None:   # nguon ghi moc lam tron (vd. t ~ 18): chi ghi chu
                        iss.append(issue('GHI CHÚ', 'approx_root', f"{sign_row['label']} = 0 tại x ≈ {fmt(root)} (bảng ghi làm tròn {xs[k]})"))
                    else:
                        iss.append(issue('LỖI', 'sign_zero', f"ô {sign_row['label']} tại x = {xs[k]} ghi 0, tính ra {fmt(dv)}"))
                if c == '' and dv is not None and same(dv, 0) and 0 < k < n - 1:
                    iss.append(issue('CẢNH BÁO', 'sign_zero_missing', f"{sign_row['label']} = 0 tại x = {xs[k]} nhưng ô trống"))
    if var_row:
        pts = var_row['cells']; seq = []   # (k, level, value_expected, text) theo thu tu mui ten
        for k, c in enumerate(pts):
            if c is None or P[k] is None: continue
            a = P[k]
            if c[0] == '|':
                for side, (lv, tt) in (('-', c[1]), ('+', c[2])):
                    if tt is None: continue
                    seq.append((k, lv, _val(fn, v, a, side), tt, side))
                continue
            lv, tt = c
            side = '+' if k == 0 else ('-' if k == n - 1 else None)
            ev = _val(fn, v, a, None if a in (sp.oo, -sp.oo) else None)
            if ev is None or (ev.is_number and not ev.is_finite and a not in (sp.oo, -sp.oo)):
                ev = _val(fn, v, a, side) if side else ev
            seq.append((k, lv, ev, tt, None))
        for (k, lv, ev, tt, side) in seq:
            if not tt or tt.strip('$') in ('', r'\phantom{0}'): continue
            g = tex2num(tt)
            if g is None:
                iss.append(issue('GHI CHÚ', 'y_unparsed', f'không đọc được giá trị "{tt}" tại x = {xs[k]} (máy không kiểm tra ô này; tính ra {fmt(ev)})'))
                continue
            ok = same(g, ev)
            if ok is False or ev is None:
                where = f'x = {xs[k]}' + (f' (bên {"trái" if side == "-" else "phải"})' if side else '')
                iss.append(issue('LỖI', 'value', f"{var_row['label']} tại {where} ghi {tt}, tính ra {fmt(ev)}"))
        lvnum = lambda lv: {'+': 0, '-': 1, 'm': 0.5}.get(lv, lv if isinstance(lv, (int, float)) else None)
        for (k1, l1, e1, t1, s1), (k2, l2, e2, t2, s2) in zip(seq, seq[1:]):
            if k1 == k2: continue   # hai phia mot vach gian doan: khong co mui ten
            a1, a2 = lvnum(l1), lvnum(l2)
            if a1 is None or a2 is None or a1 == a2: continue
            arrow = '+' if a2 < a1 else '-'   # len (muc nho hon = cao hon) -> dong bien
            es = {exp_sign.get(k) for k in range(k1, k2)} - {None, '0'}
            if len(es) == 1 and arrow not in es:
                iss.append(issue('LỖI', 'arrow', f"mũi tên {var_row['label']} từ x = {xs[k1]} đến {xs[k2]} {'đi lên' if arrow == '+' else 'đi xuống'}, "
                                 f"nhưng đạo hàm {'dương' if '+' in es else 'âm'} trên khoảng đó"))
    return iss


# ------------------------------------------------------------------ do thi
def _on_curve(fn_num, x, y, tol):
    try: return abs(fn_num(x) - y) <= tol
    except Exception: return False


def check_graph(f, xr, yr, xt, yt, dots, guides, labels, asym, xmul=1, ymul=1, offcurve=()):
    """Kiem tra so lieu do thi: nhan vach dung gia tri (x xmul / y ymul), diem cham va diem gióng nam tren duong cong,
    nhan toa do '(a; b)' dung vi tri, tiem can dung la tiem can cua ham."""
    f = sp.sympify(f); v = _var(f); fnum = sp.lambdify(v, f, 'math'); iss = []
    tol = 0.004 * (yr[1] - yr[0])
    ff = lambda q: float(sp.N(q))
    scale_bad = False
    for ax, ticks, mul in (('x', xt, xmul), ('y', yt, ymul)):   # nhan truc ghi theo don vi khac (x1000, x100): goi y xmul/ymul
        rs = set()
        for (val, t) in ticks:
            g = tex2num(t)
            if g is not None and abs(float(sp.nsimplify(val))) > 1e-12 and not same(g, sp.nsimplify(val) * mul, 1e-4):
                rs.add(round(float(g) / float(sp.nsimplify(val)), 6))
        if len(rs) == 1 and len([1 for _ in ticks]) >= 2:
            r = rs.pop()
            iss.append(issue('LỖI', 'tick_scale', f'mọi nhãn trục {ax} = tọa độ × {r:g}: nếu trục cố ý ghi theo đơn vị này, thêm {ax}mul={r:g} (hiện {ax}mul={mul})'))
            scale_bad = True
    for (val, t) in ([] if scale_bad else xt):
        g = tex2num(t)
        if g is not None and not same(g, sp.nsimplify(val) * xmul, 1e-4):
            iss.append(issue('LỖI', 'tick_x', f'vạch x tại {fmt(val)} ghi "{t}", phải là {fmt(sp.nsimplify(val) * xmul)}' + ('' if xmul == 1 else f' (xmul={xmul})')))
    for (val, t) in ([] if scale_bad else yt):
        g = tex2num(t)
        if g is not None and not same(g, sp.nsimplify(val) * ymul, 1e-4):
            iss.append(issue('LỖI', 'tick_y', f'vạch y tại {fmt(val)} ghi "{t}", phải là {fmt(sp.nsimplify(val) * ymul)}' + ('' if ymul == 1 else f' (ymul={ymul})')))
    off = {(round(ff(a), 6), round(ff(b), 6)) for a, b in offcurve}
    dset = set()
    for p in dots:
        px, py = ff(p[0]), ff(p[1]); dset.add((round(px, 6), round(py, 6)))
        if (round(px, 6), round(py, 6)) in off: continue
        if not _on_curve(fnum, px, py, tol):
            try: fy = fnum(px)
            except Exception: fy = float('nan')
            iss.append(issue('LỖI', 'dot_off_curve', f'điểm chấm ({fmt(px)}; {fmt(py)}) không nằm trên đồ thị: f({fmt(px)}) = {fmt(fy)}'
                             ' (nếu cố ý: thêm vào offcurve=)'))
    for g in guides:
        gx, gy = ff(g[1]), ff(g[2])
        if (round(gx, 6), round(gy, 6)) in off | dset: continue
        if not _on_curve(fnum, gx, gy, tol):
            iss.append(issue('CẢNH BÁO', 'guide_off_curve', f'đường gióng tới ({fmt(gx)}; {fmt(gy)}) — điểm không nằm trên đồ thị'))
    for (lx, ly, t) in labels:
        m = re.match(r'^\$?\s*\(\s*(.+?)\s*[;]\s*(.+?)\s*\)\s*\$?$', t.replace('\\left', '').replace('\\right', ''))
        if not m: continue
        a, b = tex2num(m.group(1)), tex2num(m.group(2))
        if a is None or b is None or scale_bad: continue
        if not (same(a, sp.nsimplify(lx) * xmul, 1e-4) and same(b, sp.nsimplify(ly) * ymul, 1e-4)):
            iss.append(issue('LỖI', 'label_coord', f'nhãn "{t}" đặt tại ({fmt(sp.nsimplify(lx) * xmul)}; {fmt(sp.nsimplify(ly) * ymul)}) — lệch với tọa độ ghi trên nhãn'))
        elif not _on_curve(fnum, ff(lx), ff(ly), tol):
            iss.append(issue('CẢNH BÁO', 'label_off_curve', f'điểm "{t}" không nằm trên đồ thị'))
    for a in asym:
        if a[0] == 'h':
            b = sp.nsimplify(a[1])
            lims = {sp.limit(f, v, sp.oo), sp.limit(f, v, -sp.oo)}
            if not any(same(L, b) for L in lims):
                iss.append(issue('CẢNH BÁO', 'asym_h', f'y = {fmt(b * ymul)} không phải tiệm cận ngang (lim = {", ".join(fmt(L) for L in lims)})'))
            lab = a[2] if len(a) > 2 else None
            if lab:
                g = tex2num(lab.split('=')[-1])
                if g is not None and not same(g, b * ymul): iss.append(issue('LỖI', 'asym_label', f'nhãn tiệm cận "{lab}" ≠ {fmt(b * ymul)}'))
        elif a[0] == 'v':
            c = sp.nsimplify(a[1])
            l1, l2 = sp.limit(f, v, c, '-'), sp.limit(f, v, c, '+')
            if not (l1.is_infinite or l2.is_infinite):
                iss.append(issue('CẢNH BÁO', 'asym_v', f'x = {fmt(c * xmul)} không phải tiệm cận đứng'))
            lab = a[2] if len(a) > 2 else None
            if lab:
                g = tex2num(lab.split('=')[-1])
                if g is not None and not same(g, c * xmul): iss.append(issue('LỖI', 'asym_label', f'nhãn tiệm cận "{lab}" ≠ {fmt(c * xmul)}'))
        elif a[0] == 'o':
            m_, c_ = sp.nsimplify(a[1]), sp.nsimplify(a[2])
            ok = any(sp.limit(f - (m_ * v + c_), v, s) == 0 for s in (sp.oo, -sp.oo))
            if not ok: iss.append(issue('CẢNH BÁO', 'asym_o', f'y = {fmt(m_)}x + {fmt(c_)} không phải tiệm cận xiên'))
    return iss
