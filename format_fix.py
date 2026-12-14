#!/usr/bin/env python3
"""format-fix (SKILL V3.2 muc 3): sua loi soan thao (khong doi noi dung). Dung: format_fix.py main.tex QA/FORMAT_FIXES.md
Ma: space_around_math, math_as_text, part_heading, ds_label_bold, dot_mul (31d; 16d: so thap phan 0.7 / 0,7.0,8 / 52%.85%), loi_giai_bold (16d), indent_normalize + label_norm (31n), differential_upright (31o).
[25z+ 2026-10-31] Phan Dung/Sai: dau moi y luon la \textbf{a)} \textbf{b)} \textbf{c)} \textbf{d)} (in dam, chu thuong); nhan A./B./C./D. cua nguon -> a) b) c) d);
\"Cau A sai\" -> \"Cau a) sai\"; hang tieu de bang dap an A B C D -> a) b) c) d). Tieu de \"Phan III.\" -> \"PHAN III.\" (in dam). Khong con luat label_bold_removed."""
import unicodedata
import re, sys
LET = 'A-Za-zÀ-ỹĐđ'

# [31d] dot_mul (mac dinh, nguoi dung duyet 2026-10-31): dau cham lam dau nhan trong cong thuc -> \cdot.
#   Doi: a.b, \vec{a}.\vec{b}, 2.10.10\sqrt{3}, |a|.|b|, \sqrt{6}.\sqrt{6}, 1.\vec{k}, (..).(..).
#   Giu: dau cham cuoi cau (truoc \) hoac \quad), ten khoi ABCD.A'B'C'D' / S.ABCD (hai ben la chu IN HOA).
#   so.so (vd 5.22) de nham so thap phan: chi doi khi cong thuc co phep nhan khac (dau cham nhan, \cdot, chuoi a.b.c);
#   khong thi GIU + ghi dot_ambiguous (nguoi dung quyet).
_DOT = '\\text{.}'
_SP = re.compile(r'(?:\\,|\\;|\\ |\s)*')
def _L(f, k): return re.sub(r'(?:\\,|\\;|\\ |\s)+$', '', f[:k])   # [16k] ben trai dau cham, bo \, \;
def _R(f, k):
    R = f[k + len(_DOT):]; return R[_SP.match(R).end():]
def _thousands(f, i):
    """[14b] dấu chấm ngăn nghìn (4.508.000, 1.000.000): nhóm đầu 1–3 chữ số, các nhóm sau đúng 3 chữ số, ≥ 2 dấu chấm -> không phải phép nhân."""
    ml = re.search(r'(\d+(?:' + re.escape(_DOT) + r'\d+)*)$', f[:i]); mr = re.match(r'\d+(?:' + re.escape(_DOT) + r'\d+)*', f[i + len(_DOT):])
    if not ml or not mr: return False
    g = ml.group(1).split(_DOT) + mr.group(0).split(_DOT)
    return len(g) >= 3 and 1 <= len(g[0]) <= 3 and all(len(x) == 3 for x in g[1:])
def _dot_kind(f, i):
    L = re.sub(r'(?:\\,|\\;|\\ |\s)+$', '', f[:i]); R = f[i + len(_DOT):]; R2 = R[_SP.match(R).end():]   # [16k] L cũng bỏ \, \; trước dấu chấm (\frac{3}{5}\,\text{.}\,\frac{1}{2})
    if not L or not R2 or R2.startswith('\\)') or R2.startswith('\\quad') or R2.startswith('\\]'): return 'keep'
    if re.search(r"[A-Z]'*(?:\^\{\\prime\})*$", L) and re.match(r'[A-Z]', R2): return 'keep'      # ABCD.A'B'C'D'
    if re.search(r'\d$', L) and re.match(r'\d', R2): return 'keep' if _thousands(f, i) else 'num'   # [14b] 4.508.000 = dấu chấm ngăn nghìn
    if re.search(r'[\d}\)|a-z]$|\\right[|\)\]]$', L) and re.match(r'[\d(a-zA-Z]|\\(?:vec|overrightarrow|left|sqrt|frac|dfrac|tfrac|mathrm)', R2): return 'mul'
    return 'keep'
def _num_mul(f, k, comma):
    """[06j] so.so van la phep nhan khi: ve phai la 10^ (dang khoa hoc 2,6596.10^{-5}), hoac cong thuc da dung phay
    thap phan (\\text{,}) ma hai ben khong co dang so thap phan (ve trai la 0 / ve phai bat dau bang 0 -> giu)."""
    R = _R(f, k)
    if re.match(r'10\^', R): return True
    Ld = re.search(r'(\d+)$', _L(f, k)).group(1)
    if Ld == '0' or R.startswith('0'): return False
    return comma
_COM = re.compile(r'(?:\\text\{,\}|\{,\})')
_NUMRX = r'\d+(?:(?:\\text\{,\}|\{,\})\d+)?'
def _num_arith(f, k):
    """[16k] so.so ma ve phai la '= kq' (6.6=36): doc la phep nhan khi a*b == kq con a.b != kq (tinh bang so, khong doan)."""
    ml = re.search(r'(' + _NUMRX + r')$', _L(f, k)); mr = re.match(r'(' + _NUMRX + r')\s*=\s*(' + _NUMRX + r')(?![\d,]|\\text\{\.\}|\.)', _R(f, k))
    if not ml or not mr: return False
    if re.search(r'(?:\\text\{[.,]\}|\{,\}|[.,])$', _L(f, k)[:ml.start()]) or re.match(r'(?:\\text\{[.,]\}|\{,\})', _R(f, k)[mr.end():]): return False   # thanh phan nam trong so thap phan lon hon (0\text{.}8\cdot 0\text{.}7=...)
    n = lambda t: float(_COM.sub('.', t))
    try:
        a, b, c = n(ml.group(1)), n(mr.group(1)), n(mr.group(2)); dec = float(ml.group(1).replace('{,}', '.').replace('\\text{,}', '.') + '.' + mr.group(1).replace('{,}', '.').replace('\\text{,}', '.'))
    except ValueError: return False
    return abs(a * b - c) < 1e-9 and abs(dec - c) > 1e-9
def _num_dec(f, idx, kinds, comma):
    """[16d] so.so: xet tung dau cham tu trai sang phai. Thap phan neu so ben trai la dung "0" (0.7 — 0·7 vo nghia) va chua co dau thap phan;
    nhan neu so ben trai da co dau thap phan (0,7.0,8; 0.2.0.9) hoac so ben phai co phay thap phan rieng (7.0,8). Con lai: None (dung luat cu)."""
    dec = {}
    for k, kd in zip(idx, kinds):
        if kd != 'num': continue
        Lk = _L(f, k); m = re.search(r'(\d+)$', Lk); pre = Lk[:m.start()]
        left_dec = bool(re.search(_COM.pattern + r'$', pre)) or (pre.endswith(_DOT) and dec.get(len(pre) - len(_DOT)) is True)
        R = _R(f, k); mr = re.match(r'\d+', R)
        right_dec = bool(mr and _COM.match(R[mr.end():]))
        if left_dec or right_dec or _num_arith(f, k): dec[k] = False
        elif mr and R[mr.end():].startswith('\\text{\\%}'): dec[k] = True     # [16e] 37.5\% / 62.5\%: so thap phan dung truoc dau %
        elif m.group(1) == '0':
            # [16e] tích vô hướng 1.4+3.2+0.3 (0 là thành phần, không phải 0,3): có dấu chấm 'num' khác cách bởi + / − với hai bên là chữ số nguyên khác 0 -> phép nhân
            tong = False
            nd = [kk for kk, kd3 in zip(idx, kinds) if kd3 == 'num']
            if any(re.fullmatch(r'\d+', f[a + len(_DOT):b]) for a, b in zip(nd, nd[1:])): nd = []   # có chuỗi chấm liền (0.2.0.9): luật cũ
            for k2, kd2 in zip(idx, kinds):
                if not nd: break
                if k2 == k or kd2 != 'num': continue
                lo, hi = (k, k2) if k < k2 else (k2, k)
                m2 = re.search(r'(\d+)$', f[:k2]); r2 = re.match(r'\d+', f[k2 + len(_DOT):])
                if re.search(r'[+\-]', f[lo + len(_DOT):hi]) and m2 and r2 and m2.group(1) not in ('0',) and len(m2.group(1)) == 1 and len(r2.group(0)) == 1 and not m2.group(1).startswith('0'):
                    tong = True; break
            if not tong: dec[k] = True
    return dec
def _eval_choice(f, ks):
    """[22d] công thức số thuần (chữ số, + - ( ) =, dấu chấm mơ hồ ở ks): thử đọc mọi dấu chấm ở ks là NHÂN rồi là THẬP PHÂN;
    -> 'mul' khi chỉ cách nhân làm mọi dấu '=' đúng (1-2.1+6-5=0 · 0-2.1-1=-3), 'dec' ngược lại, None khi không quyết được."""
    body = f[2:-2] if f.startswith(('\\(', '\\[')) else f
    def build(op):
        t = body
        for k in sorted(ks, reverse=True):
            k2 = k - 2 if f.startswith(('\\(', '\\[')) else k
            t = t[:k2] + op + t[k2 + len(_DOT):]
        t = re.sub(r'\\left|\\right|\\,|\\cdot|\s', lambda m: '*' if m.group(0) == '\\cdot' else '', t)
        t = _COM.sub('.', t).rstrip('.')
        return re.split(r'\\(?:ne|neq|le|leq|ge|geq|approx|Rightarrow|Leftrightarrow)|[<>]', t)[0]   # '=-2\\ne 0' -> chỉ xét phần đẳng thức

    ok = {}
    for name, op in (('mul', '*'), ('dec', '.')):
        t = build(op)
        if '=' not in t: return None
        sides = [x for x in t.split('=') if re.fullmatch(r'[\d.*+\-()]+', x)]   # vế có chữ (a-2b+c) bỏ qua; cần >= 2 vế số
        if len(sides) < 2 or not any(op in x for x in sides): return None
        try:
            vals = [eval(x, {'__builtins__': {}}) for x in sides]   # chỉ chữ số và + - * ( ) .
        except Exception:
            ok[name] = False; continue
        ok[name] = all(abs(v - vals[0]) < 1e-9 for v in vals)
    if ok.get('mul') and not ok.get('dec'): return 'mul'
    if ok.get('dec') and not ok.get('mul'): return 'dec'
    return None
def _eval_nghiem(f, ks):
    """[23c] phương trình một ẩn có nghiệm ghi ngay sau: '2.3+a-2.2a+6=0 \\Leftrightarrow a=4' -> thế nghiệm vào cả hai cách đọc
    (NHÂN / THẬP PHÂN) dấu chấm ở ks; chỉ cách nào làm phương trình đúng thì chọn cách đó ('mul' | 'dec' | None)."""
    body = f[2:-2] if f.startswith(('\\(', '\\[')) else f
    off = 2 if f.startswith(('\\(', '\\[')) else 0
    m = re.search(r'\\(?:Leftrightarrow|Rightarrow)\s*([a-z])\s*=\s*(-?\d+(?:[.,]\d+)?)\s*\.?\s*$', body)
    if not m: return None
    x, c = m.group(1), m.group(2).replace(',', '.')
    ok = {}
    for name, op in (('mul', '*'), ('dec', '.')):
        t = body
        for k in sorted(ks, reverse=True): t = t[:k - off] + op + t[k - off + len(_DOT):]
        t = re.split(r'\\(?:Leftrightarrow|Rightarrow)', t)[-2]   # vế ngay trước '⇔ x=c'
        t = re.sub(r'\\left|\\right|\\,|\s', '', t).replace('\\cdot', '*')
        t = re.sub(r'(?<=[\d)])(?=[a-z(])', '*', t)
        if t.count('=') != 1 or set(re.findall(r'[a-z]', t)) != {x}: return None
        t = t.replace(x, '(%s)' % c)
        if not re.fullmatch(r'[\d.*+\-()=]+', t): return None
        a_, b_ = t.split('=')
        try: ok[name] = abs(eval(a_, {'__builtins__': {}}) - eval(b_, {'__builtins__': {}})) < 1e-9
        except Exception: return None
    if ok.get('mul') and not ok.get('dec'): return 'mul'
    if ok.get('dec') and not ok.get('mul'): return 'dec'
    return None
_PCT = re.compile(r'\\text\{\\%\.\}(?=\s*(?:\d|\(|\\left\())')   # [16e] thêm \left(
_DOTPAR = re.compile(r'(?<=[\d)}|a-zA-Z])((?:\\,|\s)*)\\text\{\.\(\}')   # [23a] MathType "2.(−1)" -> 2\cdot (−1)
def _dist_ctx(f, k):
    """[23a] dấu chấm số.số nằm trong tử |…| của \\frac{\\left| … \\right|}{\\sqrt…} (công thức khoảng cách điểm–mặt phẳng): phép nhân."""
    s = f.rfind('\\frac{\\left|', 0, k)
    if s < 0 or '\\frac{' in f[s + 6:k] or '\\right|' in f[s:k]: return False
    e = f.find('\\right|', k)
    if e < 0 or '\\left|' in f[k:e]: return False
    return re.match(r'\s*\}\s*\{\s*\\sqrt', f[e + 7:]) is not None
def _x_cham_0(f, k):
    """[23a] "2.0" (vế phải đúng một chữ số 0, không có phần sau): không ai viết số thập phân 2,0 -> phép nhân (thế tọa độ 0)."""
    return re.match(r'0(?![\d]|\\text\{,\}|\{,\})', _R(f, k)) is not None and re.search(r'(?:^|[^\d,}])[1-9]\d*$', _L(f, k)) is not None

# [23a] unicode_math: ký tự Unicode toán trong công thức (font PDF thiếu -> ô trống, logcheck LỖI "Missing character") -> lệnh LaTeX
UNI = {'∽': '\\sim', '∼': '\\sim', '≅': '\\cong', '∥': '\\parallel', '⊥': '\\perp', '≠': '\\ne', '≤': '\\le', '≥': '\\ge',
       '∈': '\\in', '∉': '\\notin', '⊂': '\\subset', '⇒': '\\Rightarrow', '⇔': '\\Leftrightarrow', '∞': '\\infty',
       '∠': '\\angle', '∆': '\\Delta', '−': '-', '×': '\\times', '·': '\\cdot', '√': '\\surd',
       '∅': '\\varnothing'}   # [10e] ∅ (tập rỗng, biến cố không thể): font chữ lẫn font toán đều thiếu glyph
# [10e] chữ Hy Lạp gõ Unicode trong công thức (δ_a sai số tương đối): cmmi không có glyph -> lệnh
UNI.update({c: '\\' + n for c, n in zip('αβγδεζηθικλμνξπρστυφχψω', 'alpha beta gamma delta varepsilon zeta eta theta iota kappa lambda mu nu xi pi rho sigma tau upsilon varphi chi psi omega'.split())})
UNI.update({c: '\\' + n for c, n in zip('ΓΘΛΞΠΣΦΨ', 'Gamma Theta Lambda Xi Pi Sigma Phi Psi'.split())})
_UNIRX = re.compile('[' + ''.join(UNI) + ']')
# [10e] chữ Việt (có dấu, đ) trong công thức: font toán không có glyph (S_{đ}, C_{đ} -> ô trống) -> \text{…}
_VIET = r'[A-Za-z]*[\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f\u1e00-\u1eff][A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f\u1e00-\u1eff]*'
_VIET_TOK = re.compile(r'(\\(?:text|textbf|textit|mathrm|mbox|operatorname)\{[^{}]*\}|\\[A-Za-z]+)|(?<![A-Za-z])(' + _VIET + ')')

def viet_in_math(f):
    """[10e] bọc chữ Việt trần trong công thức bằng \\text{} (bỏ qua chữ đã nằm trong \\text{…}/lệnh)."""
    return _VIET_TOK.sub(lambda m: m.group(1) if m.group(1) else '\\text{' + m.group(2) + '}', f)
def unicode_math(line):
    parts = re.split(r'(\\\(.*?\\\)|\\\[.*?\\\])', line)
    for k in range(len(parts)):
        if k % 2: parts[k] = viet_in_math(parts[k])
        if not _UNIRX.search(parts[k]): continue
        if k % 2:   # trong công thức: \sim + dấu cách khi sau là chữ
            parts[k] = _UNIRX.sub(lambda m: UNI[m.group(0)] + ('' if UNI[m.group(0)] == '-' else ' '), parts[k])
        elif not parts[k].lstrip().startswith('%'):
            parts[k] = re.sub('[∽∼≅∥⊥∈∉⊂⇒⇔∞∠∅]', lambda m: '\\(' + UNI[m.group(0)] + '\\)', parts[k])
    return ''.join(parts)

def dot_mul(line):
    """tra (dong moi, so cho doi, [cho mo ho])"""
    out, n, amb, pos = [], 0, [], 0
    for m in re.finditer(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', line):
        f = m.group(0)
        f, npc = _PCT.subn(r'\\text{\\%}\\cdot ', f); n += npc      # [16d] 52\text{\%.}85\text{\%} -> 52\text{\%}\cdot 85\text{\%}
        f, npp = _DOTPAR.subn(r'\1\\cdot (', f); n += npp; npc += npp   # [23a]
        idx = [k for k in range(len(f)) if f.startswith(_DOT, k)]
        if not idx:
            if npc: out.append(line[pos:m.start()] + f); pos = m.end()
            continue
        kinds = [_dot_kind(f, k) for k in idx]
        chain = any(kinds[j] == kinds[j + 1] == 'num' and idx[j + 1] - idx[j] <= len(_DOT) + 4 for j in range(len(idx) - 1))
        ok_num = 'mul' in kinds or '\\cdot' in f or chain
        comma = re.search(r'\d(?:\\text\{,\}|\{,\})\d', f) is not None
        dec = _num_dec(f, idx, kinds, comma)
        pend = [k for k, kd in zip(idx, kinds) if kd == 'num' and k not in dec and not (ok_num or _num_mul(f, k, comma))]
        if pend and (_eval_choice(f, pend) == 'mul' or _eval_nghiem(f, pend) == 'mul'):   # [23c] + phương trình có nghiệm ghi sau ⇔   # [22d] cả công thức là phép tính số có '=': chỉ cách đọc NHÂN cho đẳng thức đúng
            for k in pend: dec[k] = False
        pend = [k for k in pend if k not in dec]
        if pend and any(_dist_ctx(f, k) or _x_cham_0(f, k) for k in pend):   # [23a] |a.x+b.y+c.z+d|/√… hoặc "2.0" (thế tọa độ 0) -> nhân;
            for k in pend: dec[k] = False                                     #       cả công thức đã có phép nhân -> các số.số còn lại cũng là nhân (như luật ok_num)
        g = f
        for k, kd in sorted(zip(idx, kinds), reverse=True):
            if kd == 'num' and k in dec: kd = 'mul' if dec[k] is False else 'dec'     # [16d]
            if kd == 'mul' or (kd == 'num' and (ok_num or _num_mul(f, k, comma))):
                g = g[:k] + '\\cdot ' + g[k + len(_DOT):]; n += 1
            elif kd == 'num':
                amb.append(f[max(0, k - 12):k + len(_DOT) + 8])
        out.append(line[pos:m.start()] + g); pos = m.end()
    if not out: return line, 0, []
    return ''.join(out) + line[pos:], n, amb
_BB = re.compile(r'\\textbf\{([^{}\n]*)\}(?:\\textbf\{([^{}\n]*)\})+')


def merge_bold(body, log, off):
    """[31h] label_merge: gop \\textbf{..}\\textbf{..} lien nhau (Word tach run) -> mot \\textbf (hien thi y het).
    Chay SAU luat ff.py cua tung file (luat cu viet theo dang tach van khop). Bo qua dong chu thich va trong cong thuc."""
    lines = body.split('\n'); n = 0
    for i, l in enumerate(lines):
        if '}\\textbf{' not in l or l.lstrip().startswith('%'): continue
        parts = re.split(r'(\\\(.*?\\\)|\\\[.*?\\\])', l)
        for k in range(0, len(parts), 2):
            parts[k] = _BB.sub(lambda m: '\\textbf{' + ''.join(re.findall(r'\\textbf\{([^{}\n]*)\}', m.group(0))) + '}', parts[k])
        nl = ''.join(parts)
        if nl != l:
            log.append((off + i, 'label_merge', l.strip()[:110], nl.strip()[:110])); lines[i] = nl; n += 1
    return '\n'.join(lines), n


# [31o] differential_upright: trong cong thuc co \int, chu d cua vi phan viet thang (\mathrm{d}) nhu SGK: dx, dt, du, dv, dF, d\left(...\right).
_DTOK = re.compile(r'(\\[A-Za-z]+|\\text\{[^{}]*\}|\\mathrm\{[^{}]*\})|(?<![\\{])d(?=(?:[xtuvyzsFGH])(?![A-Za-z])|\\left\()')
_SMT_NUM = re.compile(r'\\textbf\{(\d{1,2})\.?\}|(\d{1,2})')
_SMT_BAD = re.compile(r'^(?:\\\(|\\\[|\\begin|\\end|\\mdtab|\\includegraphics|\\input|\{\\centering|\\textbf\{(?:Dạng|DẠNG|Lời|(?:Câu|Bài|Ví~dụ)[~ ]*\d))')
def so_muc_tach(body, log, off):
    """[10e] so_muc_tach: số mục và tên mục là HAI đoạn Word riêng (đoạn số tô nền "2" + đoạn "Chia đa thức", tài liệu lý thuyết
    L10/L11/L12) -> một tiêu đề `\\textbf{2.~Chia đa thức}` như banner_heading. Điều kiện chặt: dòng CHỈ gồm \\textbf{N} (1-2 chữ số; số trần N chỉ khi tên mục là cả dòng in đậm),
    cách tối đa 2 dòng trống là dòng tên: cả dòng \\textbf{…} hoặc chữ trần ≤ 120 ký tự (ngoài công thức), bắt đầu chữ hoa,
    có từ ≥ 3 chữ cái, không có &, \\\\, không kết thúc bằng . : ; — sai một điều kiện thì giữ nguyên."""
    L = body.split('\n'); out = []; i = 0
    while i < len(L):
        m = _SMT_NUM.fullmatch(L[i].strip())
        if m:
            j = i + 1
            while j < len(L) and j <= i + 3 and not L[j].strip(): j += 1
            t = L[j].strip() if j < len(L) else ''
            mb = re.fullmatch(r'\\textbf\{([^{}]*(?:\\\(.*?\\\)[^{}]*)*)\}', t)
            ti = mb.group(1).strip() if mb else t
            chu = re.sub(r'\\\(.*?\\\)', '', ti)
            so = m.group(1) or m.group(2)
            if m.group(2) and not mb: so = None   # số trần chỉ gộp khi tên mục là cả dòng in đậm
            if (so and j <= i + 3 and ti and not _SMT_BAD.match(t) and '&' not in t and '\\\\' not in t and not re.search(r'[.:;]\s*$', ti)
                    and len(chu) <= 120 and (ti[0].isupper() or ti.startswith('\\(')) and re.search(r'[^\W\d_]{3,}', chu)
                    and '%' not in t):
                nl = '\\textbf{%s.~%s}' % (so, ti)
                log.append((off + i, 'so_muc_tach', (L[i].strip() + ' | ' + t)[:110], nl[:110]))
                out.append(nl); i = j + 1; continue
        out.append(L[i]); i += 1
    return '\n'.join(out)


def differential_upright(line):
    def seg(m):
        f = m.group(0)
        if '\\int' not in f: return f
        return _DTOK.sub(lambda k: k.group(1) if k.group(1) else '\\mathrm{d}', f)
    return re.sub(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', seg, line)

# [31n] indent_normalize + label_norm (nguoi dung yeu cau 2026-10-31): thut le dong nhat, nhan cau dong nhat.
_QUAD = re.compile(r'^(?:\\quad\s*|~|\s)+')
def indent_normalize(l):
    """Bo \\quad/~/khoang trang dau dong (Word dung de thut le/can giua). Tieu de "Loi giai" gom >= 2 \\quad -> {\\centering ...} (nhu cac cau khac)."""
    m = _QUAD.match(l)
    if not m or m.end() >= len(l): return l
    rest = l[m.end():]
    if l.lstrip().startswith('%') or rest.startswith('&') or rest.startswith('\\hline') or rest.startswith('\\\\'): return l
    plain = re.sub(r'\\textbf\{([^{}]*)\}', r'\1', rest).replace('~', ' ').strip()
    if m.group(0).count('\\quad') >= 2 and re.fullmatch(r'Lời\s*giải', plain): return '{\\centering \\textbf{Lời~giải}\\par}'
    return rest

_LAB = re.compile(r'^\\textbf\{(Ví~dụ|Ví dụ|Bài|Câu)[~ ]+(\d+(?:\.\d+)*)([^}]*)\}(.*)$')
_LV = re.compile(r'\[\s*([^\]]*?)\s*\]')
def label_norm(l):
    """Nhan cau ve mot dang: \\textbf{Cau~N.}\\quad \\textbf{[Muc~do~k]}~noi dung  (Cau 1: / Cau 1.[ Muc do 2] / Bai 4.4 [ Muc do 2]\\quad ... -> cung dang).
    Giu so cau cua nguon; chi doi dau cau (:, .), khoang trang trong nhan va vi tri [Muc do]. Khong doi noi dung de bai."""
    m = _LAB.match(l)
    if not m: return l
    kind, num, inner, rest = m.groups(); kind = kind.replace(' ', '~')
    lv = _LV.search(inner)
    tail_inner = _LV.sub('', inner) if lv else inner
    tail_inner = re.sub(r'[~\s]', '', tail_inner.replace('~', ' ')) if not re.search(r'[A-Za-zÀ-ỹ]', tail_inner) else tail_inner
    text_bold = ''
    if re.search(r'[A-Za-zÀ-ỹ]', tail_inner):      # "Bai 1:~Tim ho nguyen ham ...:" -> nhan + chu in dam
        text_bold = re.sub(r'^[.:]?[~\s]*', '', tail_inner).rstrip('~ ')
        if not text_bold: return l
    elif tail_inner.strip('.: ~') != '': return l   # dang la khong nhan ra: giu nguyen
    if not lv:
        m2 = re.match(r'^(?:\\quad|~|\s)*\\textbf\{\s*~?\s*\[\s*([^\]]*?)\s*\]~?\s*\}(.*)$', rest)
        if m2: lv, rest = m2, m2.group(2)
        else: rest = rest
    lvl = re.sub(r'[~\s]+', '~', lv.group(1).strip().strip('~')) if lv else ''
    rest = re.sub(r'^(?:\\quad|~|\s|\.)+', '', rest)
    out = '\\textbf{%s~%s.}\\quad ' % (kind, num)
    if text_bold: out += '\\textbf{%s}~' % text_bold
    if lvl: out += '\\textbf{[%s]}~' % lvl
    return (out + rest) if rest else out.rstrip('~ ')


def run(path, logpath, rules=None):
    src = open(path, encoding='utf-8').read()
    head, sep, body = src.partition('\\begin{document}')
    lines = body.split('\n'); log = []
    off = head.count('\n') + 1
    def rec(i, code, a, b): log.append((off + i, code, a.strip()[:110].replace('\n', ' '), b.strip()[:110].replace('\n', ' ')))
    ds = False
    LAB = re.compile(r'^(?:\\textbf\{([a-dA-D])[.)]~?\}(?:\\textbf\{~\})?~?|([a-dA-D])[.)](?:~|(?=[^\W\d_])))')
    for i, l in enumerate(lines):
        if l.lstrip().startswith('%'): continue
        o = l
        # [11d] author_credit_removed (SKILL mục 3: file là dữ liệu): dòng CHỈ gồm tên tác giả / FB (không công thức, ≤ 90 ký tự chữ)
        if '\\(' not in l and '\\includegraphics' not in l and '\\input' not in l:
            pl = l
            for _ in range(4): pl = re.sub(r'\\(?:textit|textbf|uline|emph)\{([^{}]*)\}', r'\1', pl)
            pl = re.sub(r'\\hfill|\\quad|\{\\centering|\\par\}|[{}]', ' ', pl).replace('~', ' ').strip()
            if len(pl) <= 90 and re.match(r'(?i)^(?:(?:fb|facebook)\b\s*(?:tác giả)?\s*:?\s*\S|(?:tác giả|người soạn|biên soạn|sưu tầm)\s*:)', pl):
                rec(i, 'author_credit_removed', o, ''); lines[i] = ''; continue
        # [31n] indent_normalize + label_norm (dau dong)
        # [14h] unicode_nfc: nguon Word co doan go Unicode to hop (NFD: chu + dau roi) -> dung san (NFC) de tim kiem/so khop dung
        if not unicodedata.is_normalized('NFC', l):
            l = unicodedata.normalize('NFC', l); rec(i, 'unicode_nfc', o, l); o = l
        # [15a] unicode_math: Ω và ∣ (U+2223) gõ Unicode TRONG công thức: font toán không có glyph -> ô trống trong PDF
        if '\\(' in l:
            l = re.sub(r'\\\((.*?)\\\)', lambda m: '\\(' + m.group(1).replace('Ω', '\\Omega ').replace('∣', '\\text{|}') + '\\)', l)
            if l != o: rec(i, 'unicode_math', o, l); o = l
        l = indent_normalize(l)
        if l != o: rec(i, 'indent_normalize', o, l); o = l
        # [16d] loi_giai_bold: tieu de "Loi giai" can giua nhung khong in dam ({\centering Lời~giải\par}) -> in dam nhu cac cau khac (may moi nhan ra moc loi giai)
        if re.fullmatch(r'(?:\{\\centering )?Lời[~ ]giải(?:\\par\})?', l.strip()): l = '{\\centering \\textbf{Lời~giải}\\par}'   # [16e] cả dòng "Lời giải" trần (căn trái, thụt lề, màu xanh)
        if l != o: rec(i, 'loi_giai_bold', o, l); o = l
        # part_heading: "Phan III." -> "PHAN III." (in dam nhu anh mau)
        l = re.sub(r'^(\\textbf\{)Phần(~[IVX]+\.)', lambda m: m.group(1) + 'PHẦN' + m.group(2), l)
        if l != o: rec(i, 'part_heading', o, l); o = l
        # ds_label_bold: trong phan Dung/Sai
        if re.match(r'^\\textbf\{PHẦN~[IVX]+\.', l): ds = 'đúng sai' in l.lower().replace('~', ' ')
        if ds:
            m = LAB.match(l)
            if m:
                l = '\\textbf{%s)}~' % (m.group(1) or m.group(2)).lower() + l[m.end():]
            if re.match(r'^\{\\centering \\textbf\{A\}\\par\} & ', l):
                l = re.sub(r'\\textbf\{([A-D])\}', lambda k: '\\textbf{%s)}' % k.group(1).lower(), l)
            l = re.sub(r'Câu~([A-D])~(đúng|sai)', lambda k: 'Câu~%s)~%s' % (k.group(1).lower(), k.group(2)), l)
            if l != o: rec(i, 'ds_label_bold', o, l); o = l
            # [19b] ds_sai_upper: ô đáp án bảng Đúng/Sai "a) s" -> "a) S" (viết hoa như "Đ"); chỉ ở dòng bảng (có &)
            if '&' in l: l = re.sub(r'(?<![\w\\])([a-d]\)\}?[~ ]*)s(?=\s*(?:&|\\\\|\}))', r'\1S', l)
            if l != o: rec(i, 'ds_sai_upper', o, l); o = l
        # math_as_text: dap an A/B/C/D go dang chu
        l = re.sub(r'(\\textbf\{[A-D]\. \}|\\textbf\{\. \})(\d+)(\.?)(?=\\quad|\s*$)', lambda m: m.group(1) + '\\(' + m.group(2) + '\\)' + m.group(3), l)
        l = l.replace('Hàm số u có', 'Hàm số \\(u\\) có')
        if l != o: rec(i, 'math_as_text', o, l); o = l
        l = unicode_math(l)
        if l != o: rec(i, 'unicode_math', o, l); o = l
        # dot_mul [31d]
        l, nd, amb = dot_mul(l)
        if l != o: rec(i, 'dot_mul', o, l); o = l
        for a_ in amb: rec(i, 'dot_ambiguous', a_, '(giữ — số.số có thể là số thập phân; người dùng quyết)')
        l = differential_upright(l)
        if l != o: rec(i, 'differential_upright', o, l); o = l
        # space_around_math
        l = l.replace('\\)\\(', '\\) \\(')
        l = re.sub(r'\\\)(?=[%s])' % LET, '\\\\) ', l)
        def pre(m):
            s = m.string[:m.start()]
            if re.search(r'\\[A-Za-z]+$', s): return m.group(0)
            return m.group(1) + ' \\('
        l = re.sub(r'([%s])\\\(' % LET, pre, l)
        if l != o: rec(i, 'space_around_math', o, l)
        lines[i] = l
    body = '\n'.join(lines)
    # [4B] luat rieng cua tung file (cfg 'format_fix_rules': file .py co RULES=[(cu, moi[, ma])]): chuoi cu khop DUNG 1 lan
    if rules:
        import runpy
        R = runpy.run_path(rules)['RULES'] if isinstance(rules, str) else rules
        bad = []
        for r in R:
            old, new = r[0], r[1]; code = r[2] if len(r) > 2 and r[2] else 'math_as_text'
            want = r[3] if len(r) > 3 else 1          # so lan khop mong doi; None hoac '*' = >= 1
            if want == '*': want = None
            if old.startswith('re:'):
                # regex chi ap dung NGOAI cong thuc \( \) va \includegraphics; moi cho sua ghi 1 dong log
                rx = re.compile(old[3:]); hits = []
                parts = re.split(r'(\\\(.*?\\\)|\\includegraphics\[[^\]]*\]\{[^}]*\})', body)
                pos = 0
                for k, seg in enumerate(parts):
                    if k % 2 == 0:
                        def sub(m, base=pos):
                            out = m.expand(new) if isinstance(new, str) else new(m)
                            hits.append((base + m.start(), m.group(0), out)); return out
                        parts[k] = rx.sub(sub, seg)
                    pos += len(seg)
                if (want is None and not hits) or (want is not None and len(hits) != want):
                    bad.append((len(hits), old, want)); continue
                for at, a_, b_ in hits: log.append((off + body[:at].count('\n'), code, a_, b_))
                body = ''.join(parts); continue
            n = body.count(old)
            if want == '*': want = None
            if (want is None and n < 1) or (want is not None and n != want): bad.append((n, old, want)); continue
            ln = body[:body.index(old)].count('\n')
            body = body.replace(old, new); log.append((off + ln, code, old, new))
        if bad:   # [31h] khong dung ca luot: bo qua luat do, ghi canh bao (luat khong ap dung = nguon giu nguyen)
            import os
            msg = '\n'.join('  khớp %d (cần %s): %r' % (n_, w_ if w_ is not None else '>=1', o_[:90]) for n_, o_, w_ in bad)
            print('format_fix CẢNH BÁO: %d luật ff.py bỏ qua (số lần khớp khác):\n%s' % (len(bad), msg), file=sys.stderr)
            print('MODEL_CAN_LAM: sửa ff.py — chép lại chuỗi cũ từ QA/main_strict.tex hoặc đặt số lần (phần tử thứ 4; None = mọi chỗ)', file=sys.stderr)
            warn_path = os.path.join(os.path.dirname(os.path.abspath(logpath)), 'FF_SKIPPED.txt')
            open(warn_path, 'w', encoding='utf-8').write(msg + '\n')
    body, nb = merge_bold(body, log, off)
    body = so_muc_tach(body, log, off)
    # [23a] heading_out_of_box: tiêu đề "Dạng N: …" / "PHẦN …" là hàng đầu của khung MỘT ô -> đưa ra ngoài khung
    #       (máy nhận tiêu đề mục + khối lý thuyết; trước: nội dung khung tính là "dòng ngoài record")
    def _hob(m):
        log.append((off + body[:m.start()].count('\n'), 'heading_out_of_box', m.group(2)[:60], '(tiêu đề ra ngoài khung 1 ô)'))
        return m.group(2) + '\n\n' + m.group(1)
    body = re.sub(r'(\\begin\{tabular\}\{\|p\{[^\n]*\}\|\}\n\\hline\n)(\{\\centering \\textbf\{(?:Dạng|DẠNG|PHẦN|Phần|Chủ~đề|CHỦ~ĐỀ)~?[^\n]*?\\par\})[ ]*\\\\[ ]*\\hline\n',
                  _hob, body)
    _ls = body.split('\n')                       # [31n] label_norm SAU khi gop \textbf lien nhau (Word tach run nhan)
    for i, l in enumerate(_ls):
        if l.lstrip().startswith('%'): continue
        nl = label_norm(l)
        if nl != l: log.append((off + i, 'label_norm', l.strip()[:110], nl.strip()[:110])); _ls[i] = nl
    body = '\n'.join(_ls)
    log.sort(key=lambda t: t[0])
    open(path, 'w', encoding='utf-8').write(head + sep + body)
    with open(logpath, 'w', encoding='utf-8') as f:
        f.write('# FORMAT_FIXES\n\nQA_FLAG: format_fix_applied · %d dòng sửa\n\n| dòng main.tex (strict) | mã | trước | sau |\n|---|---|---|---|\n' % len(log))
        for n, c, a, b in log: f.write('| %d | %s | `%s` | `%s` |\n' % (n, c, a.replace('|', '\\|').replace('\n', ' '), b.replace('|', '\\|').replace('\n', ' ')))   # [3B] luat nhieu dong (word_linebreak) khong lam vo dong log
    return len(log)
if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    print(run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
