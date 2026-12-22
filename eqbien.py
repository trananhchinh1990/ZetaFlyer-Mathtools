#!/usr/bin/env python3
r"""eqbien.py — [22a-12] kiểm đẳng thức CÓ BIẾN trong LỜI GIẢI (eqcheck.py tự gọi; eqcheck chỉ so được vế là số).

Ba phép kiểm, mỗi phép chỉ kết luận khi máy đọc được TRỌN cả hai vế (không đoán):
  nguyen_ham : \int f dx = F + C            -> đạo hàm hai vế phải bằng nhau
  dong_nhat  : f(x) = A = B                 -> A, B là hai cách viết của một biểu thức (bỏ qua khi sau đó là \Leftrightarrow: phương trình)
  the_nghiem : hệ / A=B \Leftrightarrow x=số -> nghiệm thế ngược phải thỏa hệ / phương trình đứng trước
Không kiểm phần ĐỀ (ý Đúng/Sai cố ý sai); đẳng thức lời giải chép lại nguyên văn từ đề cũng bỏ qua.
"""
import random, re

import sympy as sp

import eqcheck as E

KH = {c: sp.Symbol(c) for c in 'xyztuabcmnkCD'}
BIEN = {KH[c] for c in 'xyztu'}
LOI = (E.Opaque, sp.SympifyError, TypeError, ValueError, ZeroDivisionError, RecursionError, AttributeError, KeyError, IndexError, OverflowError)


class P(E.P):
    """như eqcheck.P, thêm: tham số a b c m n k, hằng số C, nguyên hàm (tích phân không cận)"""
    TEN = KH; THAM = frozenset(KH.values()) - BIEN
    def atom(s):
        k, v = s.peek()
        if k == 'ch' and v in KH:
            s.take()
            if s.isv('_') or s.isv("'"): raise E.Opaque('chỉ số/đạo hàm')
            if s.isv('(') or (s.isv(r'\left') and s.isv('(', 1)):   # k(t), C(x) là hàm, không phải tích
                w = ''.join(x[1] for x in s.t[s.i:s.i + 6]).replace(r'\left', '').replace(r'\right', '')
                if v in 'uCD' or re.match(r'\([xyztu\d.]+\)', w): raise E.Opaque('hàm')
            return KH[v]
        if k == 'cmd' and v == r'\int' and not (s.isv('_', 1) or s.isv('^', 1)):
            s.take(); b = s.intbody(); d = s.take()
            if d[0] != 'diff' or d[1] not in KH: raise E.Opaque('vi phân')
            return sp.Integral(b, KH[d[1]])
        return super().atom()


def doc(t):
    try:
        p = P(E.tokenize(t.strip().rstrip('.').strip())); e = p.expr()
        return e if p.peek()[0] == 'eof' else None
    except LOI: return None


def _so(e, th):
    e = e.subs(th)
    return E.numval(e) if e.has(sp.Integral) else complex(sp.N(e))


def bang(a, b, long=1e-6):
    """thay số ngẫu nhiên: True / False / None (không tính được). Chỉ False khi sai ở MỌI điểm thử của cả hai miền:
    \\sqrt{x^2}=x, |x-1|=x-1 đúng trên miền của bài nên không báo; biểu thức sai thật thì sai hầu khắp nơi."""
    fs = sorted(a.free_symbols | b.free_symbols, key=str); rnd = random.Random(3); n = 0
    for lo, hi in ((.3, 2.7), (-5, 9)):
        for _ in range(8 if fs else 1):
            try: x, y = (_so(e, th) for th in [{v: sp.Float(rnd.uniform(lo, hi)) for v in fs}] for e in (a, b))
            except LOI: continue
            if x != x or y != y or abs(x.imag) > 1e-9 or abs(y.imag) > 1e-9 or abs(x) > 1e8: continue
            if abs(x - y) <= long * max(1, abs(x), abs(y)): return True
            n += 1
        if not fs: break
    return False if n >= (3 if fs else 1) else None


def _long(*t):
    """sai số tương đối cho phép: có số thập phân (làm tròn) -> nửa đơn vị cuối của số ghi thô nhất"""
    r = 1e-6
    for x in t:
        for m in re.finditer(r'(\d+)(?:\{,\}|,)(\d+)', x):
            v = float(m.group(1) + '.' + m.group(2)); r = max(r, 1e-2, .5 * 10 ** -len(m.group(2)) / v if v else 0)
    return min(r, .2)


HAM_DAU = re.compile(r'^\s*[A-Za-z]\s*(?:\\left)?\(\s*([xtuyz])\s*(?:\\right)?\)\s*$')


def chuoi(f, pt=False):
    """pt: chữ ngay cạnh công thức cho biết đây là phương trình (khi x = 3, ⇔ ở công thức sau) -> không xét đồng nhất thức"""
    out = []
    for seg, sau in E.top_split(f, E.SEP):
        if r'\approx' in seg: continue
        ve = [t for t, _ in E.top_split(seg, E.REL)]
        if len(ve) < 2: continue
        d = HAM_DAU.match(ve[0])
        if not d and r'\int' not in seg: continue
        gt = [doc(t) for t in ve]
        nh = {I.limits[0][0] for g in gt if g is not None for I in g.atoms(sp.Integral) if len(I.limits[0]) == 1}
        for (ta, a), (tb, b) in zip(zip(ve, gt), zip(ve[1:], gt[1:])):
            if a is None or b is None: continue
            if any(len(I.limits[0]) > 1 for I in a.atoms(sp.Integral) | b.atoms(sp.Integral)): continue
            if nh:
                if len(nh) != 1: continue   # đổi biến giữa chừng
                v = next(iter(nh)); loai = 'nguyen_ham'
                if v not in a.free_symbols | {I.limits[0][0] for I in a.atoms(sp.Integral)}: continue
                if v not in b.free_symbols | {I.limits[0][0] for I in b.atoms(sp.Integral)}: continue
                a, b = a.diff(v), b.diff(v)
                if a.has(sp.Integral) or b.has(sp.Integral): continue
            elif d:
                v = KH[d.group(1)]; loai = 'dong_nhat'
                if pt or sau in (r'\Leftrightarrow', r'\Rightarrow') or v not in a.free_symbols or v not in b.free_symbols: continue
            else: continue
            if (a.free_symbols ^ b.free_symbols) - {KH['C'], KH['D']}: continue   # hệ số chưa biết (ax²+bx+c), biến phụ thuộc (S(x)=xy=x(20-x))
            r = bang(a, b, _long(ta, tb))
            if r is not None: out.append((r, loai, ta, tb))
    return out


HE = re.compile(r'\\left\s*(\\\{|\[)\s*\\begin\{array\}\{[^}]*\}(.*?)\\end\{array\}\s*\\right\.', re.S)


def _dong(txt):
    """'a=b \\\\ c=d' -> [(vế trái, vế phải, chữ)]; None nếu có dòng không phải một đẳng thức"""
    out = []
    for r in re.split(r'\\\\', txt):
        c = E.clean(r).strip(); p = E.top_split(c, E.REL)
        if len(p) != 2 or p[0][1] != '=': return None
        out.append((doc(p[0][0]), doc(p[1][0]), c))
    return out


def _nghiem(eq):
    s = {}
    for a, b, _ in eq or []:
        if a is None or b is None or not a.is_Symbol or b.free_symbols or a in s: return None
        s[a] = b
    return s or None


def _the(s, chu_s, truoc):
    out = []; tp = E.decimals(chu_s)
    for a, b, t in truoc:
        if a is None or b is None: continue
        fs = (a - b).free_symbols
        if not fs or not fs <= set(s) or (a.is_Symbol and not b.free_symbols and tp is not None): continue
        if tp is not None:   # nghiệm làm tròn: hiệu hai vế đổi dấu trong khoảng làm tròn thì coi là đúng
            if len(fs) > 1: continue
            v = next(iter(fs)); h = sp.Float(.5001 * 10 ** -tp)
            try: g = [float(sp.N((a - b).subs(v, s[v] + k * h))) for k in (-1, 0, 1)]
            except LOI: continue
            r = min(g) <= 1e-9 and max(g) >= -1e-9
        else:   # phương trình có hệ số làm tròn hoặc mũ/π với nghiệm làm tròn tới số nguyên -> nới
            nd = E.decimals(t) is not None
            r = bang(a.subs(s), b.subs(s), max(.03, _long(t)) if nd else 1e-3 if (a - b).has(sp.pi) else 1e-6)
        if r is not None: out.append((r, 'the_nghiem', t, chu_s))
    return out


def the_nghiem(raw):
    f = raw.replace(r'\text{,}', '{,}').replace('~', ' ')
    f = re.sub(r'\\text\{\.\}\s*$', '', f)
    out = []
    if not HE.search(f):
        if 'array' in f or r'\approx' in f: return out
        ds = [_dong(x) for x in re.split(r'\\Leftrightarrow', f)]
        for e0, e1 in zip(ds, ds[1:]):
            s = _nghiem(e1) if e1 and len(e1) == 1 else None
            if s and e0: out += _the(s, e1[0][2], e0)
        return out
    if r'\approx' in f: return out
    truoc, cuoi = [], 0
    for m in HE.finditer(f):
        giua = re.sub(r'\\[,;! ]|\s', '', f[cuoi:m.start()]); cuoi = m.end()
        if giua not in (r'\Leftrightarrow', r'\Rightarrow'): truoc = []
        e = _dong(m.group(2)) if m.group(1) == r'\{' else None
        if e is None: truoc = []; continue
        s = _nghiem(e)
        if s:
            for t in truoc: out += _the(s, '; '.join(x[2] for x in e), t)
        truoc.append(e)
    return out


MOC = re.compile(r'(?:Lời|Hướng(?:[\s~{}]|\\textbf|\\textit)*dẫn)(?:[\s~{}]|\\textbf|\\textit)*giải|\\begin\{loigiai\}', re.I)   # cả \textbf{Lời}~\textbf{giải}


def kiem(body):
    """nội dung một câu (đề + lời giải) -> [(đúng?, loại, trái, phải, dòng trong câu)]"""
    m = MOC.search(body)
    if not m: return []
    bo = lambda t: re.sub(r'\s|~|\\[,;! ]', '', t)
    de = bo(E.clean(body[:m.start()])); l0 = body.count('\n', 0, m.start()); out, noi = [], []
    for i, l in enumerate(body[m.start():].split('\n')):
        if l.lstrip().startswith('%'): continue
        for k in re.finditer(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', l):
            if re.search(r'(?i)nếu(?:\s|~)+(?:viết|ghi|cho(?:\s|~)+rằng)|nhầm|sai(?:\s|~)+lầm', l[max(0, k.start() - 60):k.start()]): noi.append(None); continue   # trích lời giải sai để bác bỏ
            pt = bool(re.match(r'(?:[\s~.,]|\\text\{\.\})*(?:khi|tại|có(?:\s|~)+nghiệm|\\\(\s*\\(?:Leftrightarrow|Rightarrow))', l[k.end():])
                      or re.search(r'(?i)phương(?:\s|~)+trình[^\\]{0,25}$', l[:k.start()]))
            raw = k.group(1) if k.group(1) is not None else k.group(2)
            out += [r + (l0 + i,) for r in the_nghiem(raw)]
            if r'\begin{' in raw: noi.append(None); continue
            c = E.clean(raw).strip()
            if c.startswith('=') and noi and noi[-1]: noi[-1][1] += ' ' + c; noi[-1][2] |= pt   # chuỗi viết nhiều dòng
            else: noi.append([l0 + i, c, pt])
    for n in noi:
        if n: out += [r + (n[0],) for r in chuoi(n[1], n[2])]
    return [r for r in out if r[0] or not (bo(r[2]) + '=' + bo(r[3]).rstrip('.') in de)]
