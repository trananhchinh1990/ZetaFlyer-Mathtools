#!/usr/bin/env python3
r"""kiem_menh_de.py [24a, 24b: vectơ trong không gian] -- mệnh đề lý thuyết (⇔, ⇒, công thức) có đúng không: thử số, tìm PHẢN VÍ DỤ.

  python3 kiem_menh_de.py CFG/menh_de.yaml [--mau N]

Dùng cho tài liệu lý thuyết, sổ tay (đề bài có đáp số -> kiem_de.py). Model chép ĐÚNG câu trong tài liệu thành khai báo, không tự
thêm điều kiện tài liệu không ghi. Mỗi mệnh đề:
  noi:   "tr.42, 8.4.1"                     # vị trí (in kèm kết quả)
  bien:  {a: vec, b: vec, k: so}            # so | duong | nguyen | tu_nhien | goc (độ, 0..180) | goc_lg (góc lượng giác, độ)
                                            # | vec | diem (mặt phẳng) | vec3 | diem3 (không gian) | [danh sách giá trị]
  cho:   ["D = diem_chia(B, C, t)"]         # định nghĩa lần lượt (tùy chọn)
  neu:   ["dai(a) > 0"]                     # CHỈ giả thiết tài liệu có ghi (tùy chọn)
  trai:  "vh(a,b) > 0"   phai: "goc(a,b) < 90"   chieu: "<=>" (mặc định) hoặc "=>"
  hoặc   bang: ["sin(x+y)", "sin(x)*cos(y)+cos(x)*sin(y)"]     # công thức: hai vế bằng nhau
Vectơ, điểm: a+b, a-b, k*a, a[0], a[1] (không gian có a[2]); vec(A,B) vh(u,v) dai(u) kc(A,B) goc(u,v) thang_hang(A,B,C)
  diem_chia(A,B,t) = A + t(B-A). Riêng không gian: tch(u,v) = tích có hướng [u,v]; đồng phẳng: vh(tch(a,b),c) == 0;
  "[u,v] là vectơ pháp tuyến / chỉ phương": phai: "dai(tch(u,v)) > 0". Không trộn vec với vec3. Hàm số: sqrt abs min max sin cos tan (độ) ln log10 exp pi. So sánh: < <= > >= == !=, and or not.
Căn, log chỉ có nghĩa trên miền xác định: viết "A >= 0 and sqrt(A) > B".
Giả thiết là đẳng thức (a*a + b*b == 1): tham số hóa bằng `cho` (a = cos(t), b = sin(t)), nếu không sẽ ra CHƯA ĐỦ.
Kết quả: ĐẠT = không gặp phản ví dụ (KHÔNG phải chứng minh) · SAI = kèm phản ví dụ · THIẾU ĐIỀU KIỆN = có bộ số thỏa giả thiết
mà biểu thức không xác định (chia 0, góc với vectơ-không, căn số âm) · CHƯA ĐỦ = quá ít bộ số khác nhau để kết luận · KHAI SAI.
Tính bằng số chính xác cao; mọi phản ví dụ được tính lại ở 400 chữ số trước khi báo.
Mã thoát 0 = mọi mệnh đề ĐẠT; 1 = còn mệnh đề khác ĐẠT.
"""
import argparse, ast, math, pathlib, random, sys, time
from fractions import Fraction as F
import mpmath as mp
import bieuthuc as BT

THUONG, KY = 40, 400                                 # số chữ số khi quét / khi xác nhận phản ví dụ
LUOI = [F(x) for x in (-3, -2, -1, 0, 1, 2, 3)] + [F(-1, 2), F(1, 2)]
HAN = 90                                             # giây cho một mệnh đề


class ChuaXacDinh(Exception): pass
class QuaLon(Exception): pass                         # tràn cỡ số: bỏ bộ số này
class KhaiSai(Exception): pass


def _nguong(): return mp.mpf(10) ** (-int(mp.mp.dps * 0.4))
def _so(x):
    if isinstance(x, bool) or not isinstance(x, (int, mp.mpf)): raise KhaiSai('cần một số, nhận được ' + ('vectơ/điểm' if isinstance(x, Vec) else type(x).__name__))
    return mp.mpf(x)


class Vec:                                            # [24b] 2 hoặc 3 tọa độ
    __slots__ = ('c',)
    def __init__(s, *c): s.c = tuple(_so(x) for x in c)
    x = property(lambda s: s.c[0])
    y = property(lambda s: s.c[1])
    def _v(s, o):
        if not isinstance(o, Vec): raise KhaiSai('cộng, trừ, so sánh vectơ/điểm với số')
        return _cung(s, o)
    def __add__(s, o): s._v(o); return Vec(*(a + b for a, b in zip(s.c, o.c)))
    def __sub__(s, o): s._v(o); return Vec(*(a - b for a, b in zip(s.c, o.c)))
    def __radd__(s, o): s._v(o)
    __rsub__ = __radd__
    def __neg__(s): return Vec(*(-a for a in s.c))
    def __pos__(s): return s
    def __mul__(s, k):
        if isinstance(k, Vec): raise KhaiSai('tích hai vectơ: dùng vh(u,v), tích có hướng: tch(u,v)')
        return Vec(*(a * _so(k) for a in s.c))
    __rmul__ = __mul__
    def __getitem__(s, i):
        if i not in range(len(s.c)): raise KhaiSai('tọa độ chỉ có [0], [1]' + (', [2]' if len(s.c) == 3 else ''))
        return s.c[int(i)]


def _cung(u, v):
    if len(u.c) != len(v.c): raise KhaiSai('trộn vectơ/điểm phẳng (vec, diem) với không gian (vec3, diem3)')
    return v
def _v(u):
    if not isinstance(u, Vec): raise KhaiSai('cần vectơ/điểm, nhận được số')
    return u
def _bang(a, b):
    if isinstance(a, Vec) or isinstance(b, Vec):
        if not (isinstance(a, Vec) and isinstance(b, Vec)): raise KhaiSai('so sánh vectơ/điểm với số')
        _cung(a, b); return all(_bang(p, q) for p, q in zip(a.c, b.c))
    a, b = _so(a), _so(b); return abs(a - b) <= _nguong() * max(1, abs(a), abs(b))
def _nho(a, b): a, b = _so(a), _so(b); return a < b and not _bang(a, b)
def _chia(a, b):
    b = _so(b)
    if abs(b) <= _nguong(): raise ChuaXacDinh('chia cho 0')
    return a * (1 / b) if isinstance(a, Vec) else _so(a) / b
def _du(a, b):
    a, b = _so(a), _so(b)
    if abs(b) <= _nguong(): raise ChuaXacDinh('chia lấy dư cho 0')
    if a != mp.floor(a) or b != mp.floor(b): raise KhaiSai('% chỉ dùng cho số nguyên')
    return a % b
def _mu(a, b):
    a, b = _so(a), _so(b); nguyen = b == mp.floor(b)
    if abs(a) <= _nguong():
        if b <= 0: raise ChuaXacDinh('0 mũ số không dương')
        return mp.mpf(0)
    if a < 0 and not nguyen: raise ChuaXacDinh('lũy thừa không nguyên của số âm')
    if abs(b) > 10 ** 6 or abs(b * mp.log10(abs(a))) > 150: raise QuaLon()
    return a ** int(b) if nguyen else a ** b
def _can(x):
    x = _so(x)
    if x < 0:
        if x < -_nguong(): raise ChuaXacDinh('căn của số âm')
        return mp.mpf(0)
    return mp.sqrt(x)
def _log(f):
    def g(x):
        x = _so(x)
        if x <= _nguong(): raise ChuaXacDinh('log của số không dương')
        return f(x)
    return g
def _exp(x):
    x = _so(x)
    if abs(x) > 300: raise QuaLon()
    return mp.exp(x)
def _sin(x): return mp.sinpi(_so(x) / 180)
def _cos(x): return mp.cospi(_so(x) / 180)
def _tan(x):
    c = _cos(x)
    if abs(c) <= _nguong(): raise ChuaXacDinh('tan không xác định')
    return _sin(x) / c
def vh(u, v): _cung(_v(u), _v(v)); return sum(a * b for a, b in zip(u.c, v.c))
def dai(u): _v(u); return mp.sqrt(sum(a ** 2 for a in u.c))
def _th(u, v): (a, b, c), (d, e, f) = u.c, v.c; return Vec(b * f - c * e, c * d - a * f, a * e - b * d)
def tch(u, v):
    _cung(_v(u), _v(v))
    if len(u.c) != 3: raise KhaiSai('tch (tích có hướng) chỉ dùng cho vec3, diem3')
    return _th(u, v)
def goc(u, v):
    _cung(_v(u), _v(v))
    if dai(u) <= _nguong() or dai(v) <= _nguong(): raise ChuaXacDinh('góc với vectơ-không')
    return mp.atan2(dai(_th(u, v)) if len(u.c) == 3 else abs(u.x * v.y - u.y * v.x), vh(u, v)) * 180 / mp.pi
def thang_hang(A, B, C):
    u, v = _v(B) - _v(A), _v(C) - _v(A); n = len(u.c)
    return all(_bang(u.c[i] * v.c[j], u.c[j] * v.c[i]) for i in range(n) for j in range(i + 1, n))
def _nhieu(f): return lambda *a: f(_so(x) for x in a)


HAM = {'vec': lambda A, B: _v(B) - _v(A), 'vh': vh, 'dai': dai, 'goc': goc, 'kc': lambda A, B: dai(_v(B) - _v(A)), 'thang_hang': thang_hang, 'tch': tch,
       'diem_chia': lambda A, B, t: _v(A) + (_v(B) - _v(A)) * t, 'cong': lambda u, v: _v(u) + _v(v), 'nhan': lambda k, u: _v(u) * k,
       'sqrt': _can, 'abs': lambda x: abs(_so(x)), 'min': _nhieu(min), 'max': _nhieu(max), 'ln': _log(mp.log), 'log10': _log(mp.log10),
       'exp': _exp, 'sin': _sin, 'cos': _cos, 'tan': _tan}
NOI = {'__bang': _bang, '__nho': _nho, '__chia': _chia, '__du': _du, '__mu': _mu, '__so': lambda s: mp.mpf(s)}


class _Dich(ast.NodeTransformer):   # so sánh có dung sai; chia, lũy thừa báo chỗ không xác định; hằng số chính xác
    def _goi(self, f, *x): return ast.Call(ast.Name(f, ast.Load()), list(x), [])
    def visit_Compare(self, n):
        self.generic_visit(n); ve = [n.left] + n.comparators; ra = []; khong = lambda e: ast.UnaryOp(ast.Not(), e); g = self._goi
        for op, a, b in zip(n.ops, ve, ve[1:]):
            t = type(op)
            if t is ast.Lt: ra.append(g('__nho', a, b))
            elif t is ast.Gt: ra.append(g('__nho', b, a))
            elif t is ast.Eq: ra.append(g('__bang', a, b))
            elif t is ast.NotEq: ra.append(khong(g('__bang', a, b)))
            elif t is ast.LtE: ra.append(khong(g('__nho', b, a)))
            elif t is ast.GtE: ra.append(khong(g('__nho', a, b)))
            else: raise KhaiSai('chỉ so sánh bằng < <= > >= == !=')
        return ra[0] if len(ra) == 1 else ast.BoolOp(ast.And(), ra)
    def visit_BinOp(self, n):
        self.generic_visit(n); f = {ast.Div: '__chia', ast.Mod: '__du', ast.Pow: '__mu'}.get(type(n.op))
        if isinstance(n.op, ast.FloorDiv): raise KhaiSai('không dùng //')
        return self._goi(f, n.left, n.right) if f else n
    def visit_Subscript(self, n): n.value = self.visit(n.value); return n
    def visit_Constant(self, n):
        if type(n.value) not in (int, float): raise KhaiSai(f'hằng `{n.value}` không phải số')
        return self._goi('__so', ast.Constant(repr(n.value)))


class BT_:   # một biểu thức đã dịch: .ten (tên dùng), .hang (hằng số), .chay(E)
    def __init__(s, chu, logic):
        if not isinstance(chu, str): raise KhaiSai(f'biểu thức phải là chuỗi: {chu!r}')
        s.chu, s.logic = chu.strip(), logic; BT.bien_dich(s.chu); cay = ast.parse(s.chu, mode='eval')
        for n in ast.walk(cay):
            if isinstance(n, (ast.Attribute, ast.keyword, ast.Tuple, ast.List, ast.Slice)): raise KhaiSai(f'`{s.chu}`: không dùng {type(n).__name__}')
        s.ten = {n.id for n in ast.walk(cay) if isinstance(n, ast.Name)}
        s.hang = {F(repr(n.value)) for n in ast.walk(cay) if isinstance(n, ast.Constant) and type(n.value) in (int, float)}
        s.luong_giac = [{m.id for x in n.args for m in ast.walk(x) if isinstance(m, ast.Name)} for n in ast.walk(cay)
                        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ('sin', 'cos', 'tan')]
        s.ma = compile(ast.fix_missing_locations(_Dich().visit(cay)), '<menh_de>', 'eval')
    def chay(s, E):
        r = BT.chay(s.ma, E)
        if s.logic and not isinstance(r, bool): raise KhaiSai(f'`{s.chu}` không phải mệnh đề đúng/sai')
        if not s.logic and isinstance(r, bool): raise KhaiSai(f'`{s.chu}` là mệnh đề, cần biểu thức')
        return r


# --- lấy mẫu: mỗi giá trị là "công thức" chính xác, đổi ra số theo độ chính xác đang dùng
def thuc(g):
    if isinstance(g, F): return mp.mpf(g.numerator) / g.denominator
    if g[0] == 'can': return g[1] * mp.sqrt(thuc(g[2]))
    if g[0] == 'v': return Vec(*(thuc(x) for x in g[1:]))
    u, c, s = thuc(g[1]), _cos(thuc(g[3])), _sin(thuc(g[3])); return Vec(u.x * c - u.y * s, u.x * s + u.y * c) * thuc(g[2])   # quay, co giãn


def _dac_biet(hang):   # giá trị suy từ hằng số trong mệnh đề: mốc nghiệm hay nằm ở đây
    H = sorted(abs(h) for h in hang if abs(h) <= 10 ** 4)[:12]; ra = set()
    for c in H:
        ra |= {c, -c, c + 1, c - 1, 1 - c, -c - 1, c / 2, -c / 2}
        if c > 0: ra |= {('can', 1, c), ('can', -1, c)}
        for d in H:
            if d: ra |= {c / d, -c / d}
    return sorted(ra, key=str)


def _lay3(loai, R, truoc, luoi):                      # [24b] vec3, diem3: tọa độ phân số chính xác, hay rơi vào vị trí đặc biệt
    D = [v[1:] for t, v in truoc.values() if t == 'diem3']; V = [v[1:] for t, v in truoc.values() if t == 'vec3']
    so = lambda: R.choice(LUOI) if luoi else F(R.uniform(-5, 5))
    he = lambda: R.choice((F(1), F(-1), F(2), F(-1, 2), F(R.uniform(-3, 3))))
    tru = lambda a, b: tuple(x - y for x, y in zip(a, b)); cong = lambda a, b, k: tuple(x + k * y for x, y in zip(a, b))
    phuong = V + [tru(b, a) for i, a in enumerate(D) for b in D[i + 1:]]            # phương đã có: vectơ và hiệu hai điểm
    p = R.random()
    if loai == 'diem3' and D and p < 0.55:
        A = R.choice(D)
        if p < 0.08 or not phuong: return ('v', *A)                                  # trùng điểm cũ
        A = cong(A, R.choice(phuong), he())                                          # thẳng hàng / theo phương đã có
        return ('v', *(A if p < 0.35 else cong(A, R.choice(phuong), he())))          # đồng phẳng
    if loai == 'vec3' and phuong and p < 0.6:
        u = R.choice(phuong)
        if p < 0.3: k = he(); return ('v', *(k * x for x in u))                      # cùng phương
        if p < 0.45: return ('v', *cong(u, R.choice(phuong), he()))   # đồng phẳng
        w = (so(), so(), so()); return ('v', u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])   # vuông góc
    return ('v', F(0), F(0), F(0)) if 0.97 < p else ('v', so(), so(), so())


def _lay(loai, R, truoc, db, luoi):
    if isinstance(loai, list): return R.choice(loai)
    if loai in ('vec3', 'diem3'): return _lay3(loai, R, truoc, luoi)
    cu = [v for t, v in truoc.values() if t == loai]
    ngau = lambda a, b: F(R.uniform(a, b))
    if loai in ('vec', 'diem'):
        if cu and R.random() < 0.3:
            u = R.choice(cu); k = R.choice((F(1), F(2), F(1, 2), ngau(0.1, 3)))
            return ('q', u, k, F(R.choice((0, 180, 90, 270, 15 * R.randrange(24)))))
        x = lambda: R.choice(LUOI) if luoi else ngau(-5, 5)
        return ('v', x(), x())
    if cu and R.random() < 0.2:                       # bằng nhau, đối nhau, gấp đôi, bù, phụ
        g = R.choice(cu)
        if isinstance(g, F):
            g = R.choice((g, g, -g, 2 * g) if loai not in ('goc', 'goc_lg') else (g, g, 180 - g, 90 - g, -g))
            if loai in ('so', 'goc_lg') or (loai == 'duong' and g > 0) or (loai == 'goc' and 0 <= g <= 180) or loai == 'nguyen' or (loai == 'tu_nhien' and g >= 0): return g
    p = R.random()
    if loai in ('so', 'duong'):
        d = [x for x in db if loai == 'so' or (x > 0 if isinstance(x, F) else x[1] > 0)]
        if luoi: g = R.choice(LUOI)
        elif d and p < 0.3: return R.choice(d)
        elif p < 0.45: g = F(R.randint(-12, 12))
        elif p < 0.85: g = ngau(-6, 6)
        elif p < 0.92: g = ngau(-1, 1)
        else: g = ngau(-100, 100)
        return g if loai == 'so' else (abs(g) or F(1))
    if loai in ('nguyen', 'tu_nhien'):
        d = [x for x in db if isinstance(x, F) and x.denominator == 1]
        g = R.choice(d) if d and p < 0.25 else F(R.randint(-6, 6) if p < 0.6 else R.randint(-30, 30) if p < 0.85 else R.randint(-200, 200))
        return g if loai == 'nguyen' else abs(g)
    if loai == 'goc': return F(15 * R.randint(0, 12)) if luoi or p < 0.3 else ngau(0, 180)
    if loai == 'goc_lg': return F(15 * R.randint(-48, 48)) if luoi or p < 0.3 else ngau(-720, 720)
    raise KhaiSai(f'loại biến `{loai}` không có')


def _in(x): return '(%s)' % '; '.join(mp.nstr(a, 12) for a in x.c) if isinstance(x, Vec) else mp.nstr(x, 12)
def _chu(g):
    if isinstance(g, F): return str(g) if g.denominator <= 1000 else mp.nstr(thuc(g), 12)
    return _in(thuc(g))


def _doc(m):
    if not isinstance(m, dict): raise KhaiSai('mỗi mệnh đề là một nhóm khóa noi, bien, trai, phai…')
    la = set(m) - {'noi', 'bien', 'cho', 'neu', 'trai', 'phai', 'chieu', 'bang'}
    if la: raise KhaiSai(f'khóa lạ {sorted(map(str, la))}')
    for k in ('cho', 'neu', 'bang'):
        if k in m and not (isinstance(m[k], list) and all(isinstance(x, str) for x in m[k])): raise KhaiSai(f'`{k}` phải là danh sách chuỗi')
    la_bang = 'bang' in m
    if la_bang and ('trai' in m or 'phai' in m or 'chieu' in m or len(m['bang']) != 2): raise KhaiSai('`bang` gồm đúng hai vế và không đi cùng trai, phai, chieu')
    if not la_bang and not ('trai' in m and 'phai' in m): raise KhaiSai('thiếu `trai` + `phai` hoặc `bang`')
    if m.get('chieu', '<=>') not in ('<=>', '=>'): raise KhaiSai(f'chieu `{m["chieu"]}` không có')
    bien = m.get('bien')
    if not isinstance(bien, dict) or not bien: raise KhaiSai('thiếu `bien`')
    da = set(HAM) | {'pi'}; b2 = {}
    for t, l in bien.items():
        if not isinstance(t, str) or not t.isidentifier() or t.startswith('_') or t in da: raise KhaiSai(f'tên biến `{t}` không dùng được')
        if isinstance(l, list):
            if not l or not all(type(x) in (int, float) for x in l): raise KhaiSai(f'`{t}`: danh sách giá trị phải là số')
            l = sorted({F(repr(x)) for x in l})
        elif l not in ('so', 'duong', 'nguyen', 'tu_nhien', 'goc', 'goc_lg', 'vec', 'diem', 'vec3', 'diem3'): raise KhaiSai(f'loại biến `{l}` không có')
        b2[t] = l; da.add(t)
    T, P = [BT_(x, not la_bang) for x in (m['bang'] if la_bang else (m['trai'], m['phai']))]
    if ast.dump(ast.parse(T.chu, mode='eval')) == ast.dump(ast.parse(P.chu, mode='eval')): raise KhaiSai('hai vế viết giống hệt nhau')
    cho = []
    for d in m.get('cho') or []:
        t, dau, b = d.partition('='); t = t.strip()
        if not dau or b.startswith('=') or not t.isidentifier() or t.startswith('_'): raise KhaiSai(f'`cho` viết dạng "D = biểu thức": {d}')
        if t in da: raise KhaiSai(f'`cho` đặt lại tên đã có: {t}')
        da.add(t); cho.append((t, BT_(b, False)))
    neu = [BT_(x, True) for x in m.get('neu') or []]; moi = [T, P] + neu + [c for _, c in cho]
    dung = set().union(*(x.ten for x in moi))
    if dung - da: raise KhaiSai(f'tên chưa khai: {sorted(dung - da)}')
    if set(b2) - dung: raise KhaiSai(f'biến khai mà không dùng: {sorted(set(b2) - dung)}')
    for x in moi:
        for ten in x.luong_giac:
            lo = {b2[t] for t in ten if t in b2 and isinstance(b2[t], str)}
            if lo & {'so', 'duong'} and not lo & {'goc', 'goc_lg'}: raise KhaiSai(f'`{x.chu}`: góc trong sin, cos, tan tính bằng độ, khai biến loại goc_lg (góc lượng giác) hoặc goc')
    tenc = {t for t, _ in cho}; truoc = [x for x in neu if not x.ten & tenc]; sau = [x for x in neu if x.ten & tenc]
    return la_bang, b2, T, P, cho, truoc, sau, _dac_biet(set().union(*(x.hang for x in moi))), m.get('chieu', '<=>')


def _thu(env, d, dps):
    """-> ('bo',) | ('neu',) giả thiết không xác định | ('thieu', lý do) | ('co', trái, phải)"""
    la_bang, bien, T, P, cho, truoc, sau, _, _ = d
    with mp.workdps(dps):
        E = {**HAM, **NOI, 'pi': +mp.pi}; E.update((t, thuc(g)) for t, (_, g) in env.items())
        try:
            for x in truoc:
                if not x.chay(E): return ('bo',)
        except ChuaXacDinh: return ('neu',)
        try:
            for t, c in cho: E[t] = c.chay(E)
        except ChuaXacDinh as e: return ('thieu', str(e))
        try:
            for x in sau:
                if not x.chay(E): return ('bo',)
        except ChuaXacDinh: return ('neu',)
        try: a, b = T.chay(E), P.chay(E)
        except ChuaXacDinh as e: return ('thieu', str(e))
        return ('co', a, b, _bang(a, b) if la_bang else a == b)


def mot(m, mau=12000, hat=20261224):
    """-> (kết luận, chi tiết)"""
    d = _doc(m); la_bang, bien, T, P, _, _, _, db, chieu = d
    R = random.Random(hat); thay, dung, sai = set(), set(), set(); neu_hong = 0; thieu = None; het = time.time() + HAN; quet = 0
    for i in range(mau):
        if i % 200 == 0 and time.time() > het: break
        quet += 1; env = {}; luoi = i % 3 == 0
        for t, l in bien.items(): env[t] = (l if isinstance(l, str) else t, _lay(l, R, env, db, luoi))
        khoa = tuple(g for _, g in env.values())
        if khoa in thay: continue
        try:
            r = _thu(env, d, THUONG)
            hong = r[0] == 'thieu' or (r[0] == 'co' and not r[3] and (la_bang or chieu == '<=>' or r[1]))
            if hong: r = _thu(env, d, KY)             # xác nhận bằng 400 chữ số
        except QuaLon: continue
        if r[0] == 'bo': continue
        if r[0] == 'neu': neu_hong += 1; continue
        thay.add(khoa); bo = ', '.join(f'{t} = {_chu(g)}' for t, (_, g) in env.items())
        if r[0] == 'thieu': thieu = thieu or f'{bo}: {r[1]}'; continue
        _, a, b, khop = r
        if la_bang:
            if not khop: return 'SAI', f'{bo}: vế trái {_in(a)}, vế phải {_in(b)}'
            continue
        (dung if a else sai).add(khoa)
        if a and not b: return 'SAI', f'chiều ⇒: {bo} thỏa `{T.chu}` nhưng không thỏa `{P.chu}`'
        if b and not a and chieu == '<=>': return 'SAI', f'chiều ⇐: {bo} thỏa `{P.chu}` nhưng không thỏa `{T.chu}`'
    if thieu: return 'THIẾU ĐIỀU KIỆN', thieu
    so = f'{len(thay)} bộ số khác nhau' + ('' if la_bang else f', vế trái đúng {len(dung)}, sai {len(sai)}') + (f'; bỏ {neu_hong} bộ vì giả thiết không xác định' if neu_hong else '')
    huu = math.prod(len(l) if isinstance(l, list) else 10 ** 9 for l in bien.values())
    if len(thay) < min(200, huu): return 'CHƯA ĐỦ', so + ' (giả thiết quá chặt: tham số hóa bằng `cho`, hoặc tính tay)'
    if not la_bang and huu > 200 and (len(dung) < 20 or (chieu == '<=>' and len(sai) < 20)): return 'CHƯA ĐỦ', so + ' (tham số hóa, thu hẹp loại biến, hoặc tính tay)'
    return 'ĐẠT', so + ('' if quet == mau else f' (dừng ở {quet}/{mau} do hết giờ)')


def chay(d, mau=12000, hat=20261224):
    if not isinstance(d, dict) or not d: return ['kiem_menh_de: 0 ĐẠT, tệp khai không có mệnh đề nào'], 1
    ra, hong = [], 0
    for k, m in d.items():
        try: kl, ct = mot(m, mau, hat)
        except (KhaiSai, ValueError, TypeError, NameError, SyntaxError) as e: kl, ct = 'KHAI SAI', str(e)
        except RecursionError: kl, ct = 'KHAI SAI', 'biểu thức lồng quá sâu'
        hong += kl != 'ĐẠT'
        ra.append(f'{kl} {k}' + (f' [{m["noi"]}]' if isinstance(m, dict) and m.get('noi') else '') + f': {ct}')
    ra.append(f'kiem_menh_de: {len(d) - hong} ĐẠT, {hong} cần xem')
    return ra, (1 if hong else 0)


def doc_yaml(chu):
    import yaml
    class L(yaml.SafeLoader): pass
    def nhom(l, n, deep=False):
        thay = set()
        for k, _ in n.value:
            t = l.construct_object(k, deep=True)
            if t in thay: raise KhaiSai(f'dòng {k.start_mark.line + 1}: khóa `{t}` viết hai lần')
            thay.add(t)
        return yaml.SafeLoader.construct_mapping(l, n, deep=True)
    L.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, nhom)
    try: return yaml.load(chu, L)
    except yaml.YAMLError as e: raise KhaiSai('YAML sai cú pháp: ' + ' '.join(str(e).split())[:200]) from None


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('yaml'); ap.add_argument('--mau', type=int, default=12000); a = ap.parse_args(); f = pathlib.Path(a.yaml)
    try:
        if not f.is_file(): raise KhaiSai(f'không có tệp {f}')
        ra, ma = chay(doc_yaml(f.read_text(encoding='utf-8')), a.mau)
    except KhaiSai as e: ra, ma = [f'KHAI SAI: {e}'], 1
    print('\n'.join(ra)); sys.exit(ma)
