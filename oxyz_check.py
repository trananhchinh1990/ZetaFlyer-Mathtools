#!/usr/bin/env python3
"""oxyz_check.py — [31i] KIỂM SỐ HỌC câu tọa độ Oxyz bằng sympy (thay phần tính tay khi rà toán, SKILL mục 7).

Dùng:  python3 oxyz_check.py OUT/<tên>_V1            (hoặc thư mục V2; ghi QA/OXYZ_CHECK.md)
Máy làm, theo từng câu (đề + lời giải):
  1. đọc tọa độ điểm  A(1;2;3), A=(1;2;3), B'(..)  và vectơ  \\vec{u}=(..)  (\\overrightarrow cũng được);
     điểm/vectơ định nghĩa ở ĐỀ được ưu tiên, lời giải chỉ thêm tên mới (phương án A./B./C./D. không được đọc);
  2. với mỗi chuỗi đẳng thức trong công thức (a = b = c …), vế đầu là biểu thức của các vectơ/điểm đã biết:
       \\vec{AB}, \\vec{u}, k\\vec{u} ± …, [\\vec{a},\\vec{b}] (tích có hướng), \\vec{a}\\cdot\\vec{b} (tích vô hướng),
       |\\vec{a}| (độ dài), AB (độ dài đoạn khi A, B là điểm đã biết)
     -> tính bằng sympy và so với MỌI vế sau là số / bộ (x;y;z) không chứa chữ;
  3. ghi KHỚP / KHÁC. Không đọc được thì bỏ qua (đếm), không đoán.
Chỉ BÁO (không sửa): KHÁC = lỗi nguồn hoặc biểu thức máy hiểu sai -> người/model đối chiếu rồi mkfix (nhóm 1) hoặc
SOURCE_ISSUES (nhóm 2, khi đổi đáp án/kết luận). Mã thoát luôn 0; dòng MODEL_CAN_LAM khi có KHÁC.
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import bieuthuc as BT   # [12g] tính biểu thức an toàn
import pathlib, re, sys

import sympy as sp

T = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(T))

PT = r"[A-Z](?:_\{?\d\}?)?'*"


class V:
    def __init__(self, xs): self.x = [sp.nsimplify(t) for t in xs]
    def __add__(s, o): return V([a + b for a, b in zip(s.x, o.x)])
    def __sub__(s, o): return V([a - b for a, b in zip(s.x, o.x)])
    def __neg__(s): return V([-a for a in s.x])
    def __mul__(s, o):
        if isinstance(o, V): return sp.simplify(sum(a * b for a, b in zip(s.x, o.x)))
        return V([a * o for a in s.x])
    __rmul__ = lambda s, o: s * o
    def __truediv__(s, o): return V([a / o for a in s.x])
    def __abs__(s): return sp.sqrt(sum(a ** 2 for a in s.x))
    def __repr__(s): return '(' + '; '.join(str(sp.simplify(a)) for a in s.x) + ')'


def cross(a, b):
    (a1, a2, a3), (b1, b2, b3) = a.x, b.x
    return V([a2 * b3 - a3 * b2, a3 * b1 - a1 * b3, a1 * b2 - a2 * b1])


def norm(t):
    """chuẩn hóa một công thức LaTeX về dạng gọn để so khớp."""
    t = t.replace('\\overrightarrow', '\\vec').replace('\\left', '').replace('\\right', '')
    t = re.sub(r'\\text\{([^{}]*)\}', r'\1', t)
    t = re.sub(r'\\(?:,|;|!|quad|qquad| )', '', t).replace('~', '')
    t = re.sub(r'\{,\}', '.', t)                      # 1{,}5 -> 1.5
    t = re.sub(r'(?<=\d),(?=\d)', '.', t)
    t = re.sub(r'\s+', '', t)
    t = t.replace('\\vec{', '\\vec{').replace('^{\\prime}', "'")
    return t


def num(s):
    """chuỗi LaTeX số (phân số, căn, ^) -> sympy, hoặc None nếu có chữ."""
    s = s.strip().rstrip('.')
    if not s or re.search(r'\\(?!frac|dfrac|tfrac|sqrt|cdot)[A-Za-z]+|[a-zA-Z](?![^{]*\})', re.sub(r'\\(frac|dfrac|tfrac|sqrt|cdot)', '', s)):
        if re.search(r'[A-Za-z]', re.sub(r'\\(frac|dfrac|tfrac|sqrt|cdot)', '', s)): return None
    e = s
    for _ in range(6):
        e = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', e)
        e = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', e)
        e = re.sub(r'\\sqrt(\d)', r'sqrt(\1)', e)
    e = e.replace('\\cdot', '*').replace('{', '(').replace('}', ')').replace('^', '**')
    if re.search(r'[A-Za-z\\]', e.replace('sqrt', '')): return None
    e = re.sub(r'(\d|\))\s*(sqrt|\()', r'\1*\2', e)
    try:
        return sp.nsimplify(sp.sympify(e))
    except Exception:
        return None


def tup(s):
    m = re.fullmatch(r'\(([^;()]*(?:\([^()]*\)[^;()]*)*);([^;]*);([^;]*)\)\.?', s)
    if not m: return None
    xs = [num(g) for g in m.groups()]
    return V(xs) if all(x is not None for x in xs) else None


def defs(text, P, W):
    """đọc điểm/vectơ có tọa độ số; không ghi đè tên đã có."""
    for m in re.finditer(r'(?<![A-Za-z\\{])(' + PT + r')=?(\([^()]*(?:\([^()]*\)[^()]*)*\))', text):
        v = tup(m.group(2))
        if v is not None: P.setdefault(m.group(1).replace('{', '').replace('}', ''), v)
    for m in re.finditer(r'\\vec\{([a-z]\'*)\}=(\([^()]*(?:\([^()]*\)[^()]*)*\))', text):
        v = tup(m.group(2))
        if v is not None: W.setdefault(m.group(1), v)


def to_py(lhs, P, W):
    """vế trái -> biểu thức Python trên V (None nếu có tên chưa biết)."""
    e = lhs
    def vec(m):
        n = m.group(1)
        if n in W: return f'W[{n!r}]'
        mm = re.fullmatch(r'(' + PT + r')(' + PT + r')', n)
        if mm and mm.group(1) in P and mm.group(2) in P: return f'(P[{mm.group(2)!r}]-P[{mm.group(1)!r}])'
        raise KeyError(n)
    e = re.sub(r'\[((?:[^\[\],]|\{[^{}]*\})+),((?:[^\[\],]|\{[^{}]*\})+)\]', r'cross(\1,\2)', e)   # tích có hướng TRƯỚC khi thay tên
    e = re.sub(r'\\vec\{([^{}]*)\}', vec, e)
    e = re.sub(r'\|([^|]+)\|', r'abs(\1)', e)
    for _ in range(4):
        e = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', e)
        e = re.sub(r'\\sqrt\{([^{}]*)\}', r'sp.sqrt(\1)', e)
    e = e.replace('\\cdot', '*').replace('{', '(').replace('}', ')')
    e = re.sub(r'(\d|\))\s*(?=[WP(c]|abs|sp\.)', r'\1*', e)
    if re.search(r'\\|[A-Za-z](?<!W)(?<!P)', re.sub(r"W\['[^']*'\]|P\['[^']*'\]|cross|abs|sp\.sqrt", '', e)): return None
    return e


def seg_len(lhs, P):
    m = re.fullmatch(r'(' + PT + r')(' + PT + r')', lhs)
    if m and m.group(1) in P and m.group(2) in P and m.group(1) != m.group(2): return abs(P[m.group(2)] - P[m.group(1)])
    return None


def split_top(t):
    """tách mệnh đề: \\Rightarrow…, và dấu , ; ở NGOÀI mọi ngoặc ( [ { (không cắt bộ tọa độ, tích có hướng)."""
    t = re.sub(r'\\(?:Rightarrow|Leftrightarrow|Leftarrow|forall|text\{và\}|quad)', '\x00', t)
    out, d, cur = [], 0, ''
    for ch in t:
        if ch in '([{': d += 1
        elif ch in ')]}': d -= 1
        if d == 0 and ch in ',;\x00':
            out.append(cur); cur = ''; continue
        cur += ch
    return out + [cur]


def same(a, b):
    try:
        if isinstance(a, V) != isinstance(b, V): return False
        if isinstance(a, V): return all(sp.simplify(x - y) == 0 for x, y in zip(a.x, b.x))
        return abs(float(sp.N(a - b))) < 1e-9
    except Exception:
        return False


def check_record(r):
    P, W = {}, {}
    stem, sol = r.get('stem_tex', ''), r.get('solution_tex', '')
    opts = re.compile(r'\\textbf\{[A-D][.)]')
    stem_q = '\n'.join(l for l in stem.split('\n') if not opts.search(l))    # bỏ dòng phương án
    maths = lambda t: [norm(x) for x in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', t, re.S) for x in x if x]
    for t in maths(stem_q): defs(t, P, W)
    sol_m = maths(sol)
    for t in sol_m: defs(t, P, W)
    # [23b] ý/dòng lời giải kết luận "Sai" (khẳng định sai CÓ CHỦ Ý, vd. 'Sai: u=(1;3;2) ...') -> đẳng thức lệch ở dòng đó không tính KHÁC (đếm riêng)
    SAI = re.compile(r'(?:\\textbf\{)?\b(?:Sai|SAI|Không đúng)\b\}?\s*[:.,]')
    sai_set = {t for ln in sol.split('\n') if SAI.search(ln) for t in maths(ln)}
    out, n_ok, n_skip, n_sai = [], 0, 0, 0
    for t in maths(stem_q) + sol_m:
        for part in split_top(t):
            sides = part.split('=')
            if len(sides) < 2: continue
            val, k0 = None, 0
            for k0 in range(len(sides) - 1):   # [22c] vế tính được ĐẦU TIÊN (trước: chỉ vế 0 -> '\vec n=[\vec{OA},\vec{OB}]=(…)' bị bỏ qua)
                lhs = sides[k0]
                try:
                    val = seg_len(lhs, P)
                    if val is None:
                        e = to_py(lhs, P, W)
                        if e is None or not re.search(r"W\[|P\[", e): val = None; continue
                        val = BT.tinh(e, {'W': W, 'P': P, 'cross': cross, 'abs': abs, 'sp': sp})
                except Exception:
                    val = None; continue
                if val is not None: break
            if val is None: n_skip += 1; continue
            for rhs in sides[k0 + 1:]:
                got = tup(rhs) if rhs.startswith('(') and rhs.count(';') == 2 else num(rhs)
                if got is None: continue
                if same(val, got): n_ok += 1
                elif t in sai_set: n_sai += 1
                else:
                    out.append((lhs, rhs, val))
    check_record.n_sai = n_sai
    return out, n_ok, n_skip, P, W


def main(pkg, bo_qua=None):
    pkg = pathlib.Path(pkg).resolve()
    bq = {}   # [22c] CFG/bo_qua.yaml dùng chung với eqcheck: {"chuỗi con của vế": "lý do"} -> dòng KHÁC chứa chuỗi đó không tính
    if bo_qua and pathlib.Path(bo_qua).exists():
        import cfg_yaml; bq = cfg_yaml.doc(bo_qua)
    n_bq = 0
    import scan
    recs = [r for r in scan.analyze(pkg) if r['kind'] == 'ex']
    lines = ['# OXYZ_CHECK — %s' % pkg.name, '', 'Máy tính lại bằng sympy các đẳng thức có vế trái là biểu thức vectơ/điểm đã biết tọa độ.', '']
    bad_total = ok_total = 0
    for r in recs:
        out, n_ok, n_skip, P, W = check_record(r); n_sai_t = globals().get('n_sai_t', 0) + check_record.n_sai; globals()['n_sai_t'] = n_sai_t
        if bq:
            _ns = lambda t: re.sub(r'\s+', '', str(t))   # [23c] khóa và vế so sau khi bỏ khoảng trắng (báo cáo in 'u = (…)', khóa chép nguyên văn vẫn khớp)
            keep = [x for x in out if not any(_ns(k) in _ns(norm(x[0] + '=' + x[1])) or _ns(k) in _ns(x[0] + '=' + x[1]) for k in bq)]
            n_bq += len(out) - len(keep); out = keep
        ok_total += n_ok; bad_total += len(out)
        if out:
            lines.append(f"## {r['source_label']} ({r['id'].split('.')[-1]}, dòng {r.get('source_lines', '?')})")
            for lhs, rhs, val in out:
                lines.append(f'- KHÁC: `{lhs} = {rhs}` — máy tính ra `{val}`')
            lines.append('')
    lines.append(f'Tổng: {ok_total} đẳng thức KHỚP, {bad_total} KHÁC.' + (f' ({n_bq} dòng đã khai bỏ qua trong bo_qua.yaml)' if n_bq else '') + (f' [23b] {globals().get("n_sai_t", 0)} đẳng thức lệch nằm ở dòng lời giải kết luận "Sai" (cố ý) — không tính KHÁC.' if globals().get('n_sai_t') else ''))
    txt = '\n'.join(lines) + '\n'
    (pkg / 'QA').mkdir(exist_ok=True); (pkg / 'QA' / 'OXYZ_CHECK.md').write_text(txt, encoding='utf-8')
    print(txt)
    if bad_total:
        print('MODEL_CAN_LAM: đối chiếu từng dòng KHÁC với nguồn: lỗi nguồn mà đáp án/kết luận không đổi -> mkfix.py (nhóm 1); '
              'đổi đáp án/kết luận -> SOURCE_ISSUES (nhóm 2); máy hiểu sai biểu thức -> khai CFG/bo_qua.yaml `"chuỗi con của vế": "lý do"` (dùng chung với eqcheck)')


def selftest():
    """lỗi thật đã gặp: 4.2 TLN4 (dấu √2), 4.4 DS2 (tích có hướng, thể tích), độ dài, tổ hợp vectơ."""
    R = lambda stem, sol: {'stem_tex': stem, 'solution_tex': sol}
    cases = [
        (R(r'Cho \(E\left( 1;2;3 \right)\), \(F\left( 3;2\sqrt{3}+2;3-2\sqrt{2} \right)\).',
           r'\(\vec{EF}=\left( 2;2\sqrt{3};-2\sqrt{2} \right)\) nên \(\frac{1}{2}\vec{EF}=\left( 1;\sqrt{3};\sqrt{2} \right)\)'), 1),
        (R(r'\(A\left( 0\text{;}1\text{;}1 \right)\text{,}B\left( -1\text{;}0\text{;}2 \right)\text{,}C\left( -1\text{;}1\text{;}0 \right)\text{,}D\left( 2\text{;}1\text{;}-2 \right)\)',
           r'\(\left[ \vec{BA}\text{,}\vec{BC} \right]=\left( -1\text{;}2\text{;}1 \right)\), \(\left[ \vec{BA}\text{,}\vec{BC} \right]\cdot \vec{BD}=-5\)'), 0),
        (R(r'\(A(1;0;1), B(0;-3;1)\)', r'\(AB=\sqrt{10}\), \(\vec{AB}=(-1;-3;1)\)'), 1),
        (R(r'\(A(1;0;1), B(0;-3;1)\)', 'a) Sai: \\(\\vec{AB}=(2;2;2)\\)\nb) Đúng: \\(\\vec{AB}=(-1;-3;0)\\)'), 0),   # [23b] dòng kết luận Sai: lệch cố ý
        (R(r'\(\overrightarrow{u}=( 1;8;6 ),\overrightarrow{v}=( -1;3;-2 )\)', r'\(\overrightarrow{u}-2\overrightarrow{v}=( 3;2;10 )\), \(|\vec{u}+\vec{v}|=\sqrt{137}\)'), 0),
    ]
    ok = True
    for i, (r, want) in enumerate(cases, 1):
        out, n_ok, *_ = check_record(r)
        good = len(out) == want and n_ok >= 1
        ok &= good
        print(('ĐẠT' if good else 'LỖI'), f'ca {i}: {len(out)} KHÁC (cần {want}), {n_ok} KHỚP')
    print('KẾT QUẢ:', 'ĐẠT' if ok else 'LỖI'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    selftest() if sys.argv[1:] == ['--selftest'] else main(sys.argv[1], sys.argv[sys.argv.index('--bo-qua') + 1] if '--bo-qua' in sys.argv else None)
