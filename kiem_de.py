#!/usr/bin/env python3
r"""kiem_de.py [23b] -- ĐỀ có đúng toán không: model chỉ KHAI dữ kiện, máy tự giải và chấm.

  python3 kiem_de.py CFG/kiem_de.yaml [--goi GOI]

--goi: đáp án lấy từ GOI/records.json (đáp án IN TRONG ĐỀ), liệt kê câu chưa khai. Không có --goi thì khai `da`.
Mỗi câu (khóa TN01, DS01, TLN01, TL01...):
  cho:  [ "a = 3", "B = (4, 0)", ... ]     # định nghĩa lần lượt (biểu thức sympy)
  an:   [x, y]    pt: [ "x+y == 3" ]   dk: [ "x > 0" ]     # ẩn, phương trình, điều kiện (tùy chọn)
  kiem: [ "kc(A,B) == 5" ]                  # dữ kiện thừa của đề phải khớp nhau
  trắc nghiệm:  tim: "bieu thuc"  pa: [p.án A, B, C, D]   hoặc   dung: / sai: [mệnh đề A..D]  (đề hỏi câu đúng / câu sai)
  đúng/sai:     y: [mệnh đề a, b, c, d]          da: "ĐSSĐ"
  trả lời ngắn / tự luận:  tim: "bt"  (hoặc [bt, ...])   da: giá trị
  phương trình:  an: [x]  pt: [...]  tap: [0, 5]     # [26b] TẬP nghiệm (đủ và đúng; vô nghiệm: [])
  bo: "lý do"                                # câu máy không tính được -> model xem một lần
Hàm: vec(A,B) vh(u,v) dai(u) kc(A,B) goc(u,v) [độ] goc3(A,B,C) td(A,B) dt(A,B,C) tg(a,b,c) sin cos tan (độ)
     ds(..) tb(L) tv(L) mot(L) ps(L) tu_vi(L)  sqrt Rational.
Mã thoát 0 = mọi câu khai ĐẠT; 1 = có câu LỖI.
"""
import argparse, ast, json, pathlib, re, sys
import sympy as sp
import yaml

S = sp.sympify
def _m(u): return sp.Matrix([S(x) for x in u])
def vec(A, B): return _m(B) - _m(A)
def vh(u, v): return _m(u).dot(_m(v))
def dai(u): return sp.sqrt(vh(u, u))
def kc(A, B): return dai(vec(A, B))
def goc(u, v): return sp.acos(vh(u, v) / (dai(u) * dai(v))) * 180 / sp.pi
def goc3(A, B, C): return goc(vec(B, A), vec(B, C))
def td(A, B): return (_m(A) + _m(B)) / 2
def dt(A, B, C):
    u, v = vec(A, B), vec(A, C); return sp.sqrt(vh(u, u) * vh(v, v) - vh(u, v) ** 2) / 2
def tg(a, b, c): return bool(a + b > c and b + c > a and c + a > b)
def ds(*x): return [S(i) for i in x]
def tb(L): return sp.Add(*L) / len(L)
def tv(L):
    L = sorted(L); n = len(L); return (L[(n - 1) // 2] + L[n // 2]) / 2
def mot(L):
    m = max(L.count(x) for x in L); r = [x for x in sorted(set(L)) if L.count(x) == m]; return r[0] if len(r) == 1 else sp.Tuple(*r)
def ps(L): return sum((x - tb(L)) ** 2 for x in L) / len(L)
def tu_vi(L):
    L = sorted(L); n = len(L); return (tv(L[:n // 2]), tv(L), tv(L[(n + 1) // 2:]))


def bang(a, b):
    if isinstance(a, (tuple, list, sp.MatrixBase, sp.Tuple)) or isinstance(b, (tuple, list, sp.MatrixBase, sp.Tuple)):
        a, b = list(a), list(b); return len(a) == len(b) and all(bang(x, y) for x, y in zip(a, b))
    return bool(abs(sp.N(S(a) - S(b), 40)) < sp.Float('1e-25'))


class _So(ast.NodeTransformer):   # a == b -> bang(a,b); số nguyên/thập phân -> số chính xác
    def visit_Compare(self, n):
        self.generic_visit(n)
        if len(n.ops) != 1 or not isinstance(n.ops[0], (ast.Eq, ast.NotEq)): return n
        c = ast.Call(ast.Name('bang', ast.Load()), [n.left, n.comparators[0]], [])
        return ast.UnaryOp(ast.Not(), c) if isinstance(n.ops[0], ast.NotEq) else c

    def visit_Constant(self, n):
        if type(n.value) in (int, float): return ast.Call(ast.Name('Rational', ast.Load()), [ast.Constant(str(n.value))], [])
        return n


G = {k: v for k, v in globals().items() if k in ('vec', 'vh', 'dai', 'kc', 'goc', 'goc3', 'td', 'dt', 'tg', 'ds', 'tb', 'tv', 'mot', 'ps', 'tu_vi', 'bang')}
G.update(sqrt=sp.sqrt, Rational=sp.Rational, pi=sp.pi, abs=abs, len=len, all=all, any=any, Abs=sp.Abs,
         sin=lambda d: sp.sin(d * sp.pi / 180), cos=lambda d: sp.cos(d * sp.pi / 180), tan=lambda d: sp.tan(d * sp.pi / 180), __builtins__={})


def tinh(e, env):
    t = ast.fix_missing_locations(_So().visit(ast.parse(str(e).strip(), mode='eval')))
    return eval(compile(t, 'kiem_de', 'eval'), {**G, **env})


def the(v, s):   # thế nghiệm vào cả bộ/danh sách lồng nhau
    if isinstance(v, (tuple, list, sp.Tuple)): return type(v)(the(x, s) for x in v) if not isinstance(v, sp.Tuple) else sp.Tuple(*[the(x, s) for x in v])
    return v.subs(s) if hasattr(v, 'subs') else v


def nghiem(c):
    """-> danh sách môi trường thỏa dữ kiện (rỗng = dữ kiện mâu thuẫn)"""
    an = c.get('an') or []
    env = {k: sp.Symbol(k, real=True) for k in an}
    for d in c.get('cho') or []:
        ten, bt = d.split('=', 1); env[ten.strip()] = tinh(bt, env)
    envs = [env]
    if an:
        eqs = []
        for p in c.get('pt') or []:
            l, r = p.split('=='); eqs.append(tinh(l, env) - tinh(r, env))
        sols = sp.solve(eqs, [env[k] for k in an], dict=True)
        envs = []
        for s in sols:
            e = {k: the(v, s) for k, v in env.items()}
            if all(e[k].is_number and e[k].is_real for k in an): envs.append(e)
    return [e for e in envs if all(tinh(d, e) for d in c.get('dk') or [])]


def cham(c, da):
    """-> '' nếu ĐẠT, không thì mô tả lỗi"""
    envs = nghiem(c)
    if 'tap' in c:                                     # [26b] tập nghiệm của MỘT ẩn
        co = [e[c['an'][0]] for e in envs]; de = [tinh(x, {}) for x in c['tap']]
        ok = all(any(bang(x, y) for y in de) for x in co) and all(any(bang(x, y) for x in co) for y in de)
        return '' if ok else 'máy giải tập nghiệm {%s}, đề ghi {%s}' % ('; '.join(map(str, co)), '; '.join(map(str, de)))
    if not envs: return 'dữ kiện mâu thuẫn: không có giá trị nào thỏa đề'
    for e in envs:
        sai = [k for k in c.get('kiem') or [] if not tinh(k, e)]
        if sai: return 'dữ kiện không khớp nhau: %s' % '; '.join(sai)

    def mot_kq(f):   # mọi nghiệm phải cho cùng kết quả
        v = [f(e) for e in envs]
        if isinstance(v[0], bool): return v[0] if all(x is v[0] for x in v) else None
        return v[0] if all(x == v[0] or bang(x, v[0]) for x in v) else None
    if 'y' in c:
        kq = [mot_kq(lambda e, m=m: bool(tinh(m, e))) for m in c['y']]
        if None in kq: return 'ý không xác định duy nhất'
        s = ''.join('Đ' if x else 'S' for x in kq)
        dung = ''.join(re.findall('[ĐS]', str(da)))
        return '' if s == dung else 'máy chấm %s, đề ghi %s' % (s, dung)
    if 'dung' in c or 'sai' in c:                      # "mệnh đề đúng" / "mệnh đề SAI": đúng một phương án
        kq = [mot_kq(lambda e, m=m: bool(tinh(m, e))) for m in c.get('dung', c.get('sai'))]
        if 'sai' in c: kq = [None if x is None else not x for x in kq]
    elif 'pa' in c:
        kq = [mot_kq(lambda e, p=p: bang(tinh(c['tim'], e), tinh(p, e))) for p in c['pa']]
    else:
        ts = c['tim'] if isinstance(c['tim'], list) else [c['tim']]
        v = [mot_kq(lambda e, t=t: tinh(t, e)) for t in ts]
        if any(x is None for x in v): return 'kết quả không duy nhất'
        d = da if isinstance(da, list) else [da]
        d = [tinh(str(x).replace('{,}', '.').replace(',', '.') if not isinstance(da, list) else x, envs[0]) for x in d]
        return '' if len(d) == len(v) and all(bang(a, b) for a, b in zip(v, d)) else 'máy tính %s, đề ghi %s' % (', '.join(map(str, v)), da)
    if None in kq: return 'phương án không xác định duy nhất'
    d = [ch for ch, ok in zip('ABCD', kq) if ok]
    if len(d) != 1: return 'số phương án thỏa yêu cầu = %d %s (phải đúng 1)' % (len(d), d)
    return '' if d[0] == str(da) else 'máy chấm %s, đề ghi %s' % (d[0], da)


def chay(spec, dap=None):
    """-> (dòng báo, số câu lỗi). dap = {khóa: đáp án in trong đề}"""
    out, loi, dat, bo = [], 0, 0, []
    for q, c in spec.items():
        if 'bo' in c: bo.append(q); continue
        try:
            da = dap.get(q) if dap and dap.get(q) else c.get('da')
            r = cham(c, da) if da not in (None, '') or 'tap' in c else 'thiếu đáp án (khai `da`)'
        except Exception as e:
            r = 'khai sai, không tính được: %s: %s' % (type(e).__name__, str(e)[:120])
        if r: loi += 1; out.append('LỖI %s: %s' % (q, r))
        else: dat += 1
    chua = [q for q in (dap or {}) if q not in spec]
    out.append('kiem_de: %d ĐẠT, %d LỖI, %d xem tay%s, %d chưa khai%s' % (
        dat, loi, len(bo), ' (%s)' % ' '.join(bo) if bo else '', len(chua), ' (%s)' % ' '.join(chua) if chua else ''))
    return out, loi


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec'); ap.add_argument('--goi')
    a = ap.parse_args()
    dap = None
    if a.goi:
        r = json.loads((pathlib.Path(a.goi) / 'records.json').read_text(encoding='utf-8'))
        dap = {x['id'].split('.')[-1]: x.get('answer') or '' for x in r if x.get('kind') == 'ex'}
    out, loi = chay(yaml.safe_load(pathlib.Path(a.spec).read_text(encoding='utf-8')), dap)
    print('\n'.join(out)); sys.exit(1 if loi else 0)


if __name__ == '__main__':
    main()
