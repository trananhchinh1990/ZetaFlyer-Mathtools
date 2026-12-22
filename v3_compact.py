r"""v3_compact.py — hậu xử lý main.tex theo quy ước gói gọn MathDB V3 (2026-10-21).

Chạy SAU mathdb_convert.py (và sau sửa nội dung đã duyệt). Không đổi nội dung toán/chữ.
  python v3_compact.py main.tex [-o main.tex] [--log QA/compact_log.json]

Quy tắc tự động (ghi log theo record). Sau đó chạy luôn v3_slim.py (S1–S6: tách hình ra fig/, mã section,
loại câu dung_sai/tra_loi_ngan + đáp án, figs, gộp \\textbf vụn); tắt bằng --no-slim.

  1. Gộp nhãn câu bị Word tách: \textbf{Câu~3.}\textbf{9.} -> \textbf{Câu 3.9.}; bỏ \textbf{~} lạc.
  2. Nhãn phương án thống nhất \textbf{A.}~ ; \underline{\textbf{A.}}~ .
  3. Cách sau nhãn ý đầu dòng: a)Về -> a) Về ; bỏ cách sau '(' và trước '?', ':' (chữ thường).
  3b. (25j) |a|·|b| converter lồng sai \left| a\left| \cdot \right|b \right| -> \left| a \right| \cdot \left| b \right| (abs_split).
  4. Danh sách trong công thức: \text{,....,} / \text{;...;} -> , \ldots, / ; \ldots;
     \text{; } \text{, } giữa phần tử -> ; / ,
  5. Gọn token toàn file: ~ -> dấu cách (bỏ \def~{ }), \text{,} -> {,}, \text{;} -> ;, gộp cách kép, bỏ dòng trống thừa.
  6. Metadata kế thừa: trường giống nhau ở MỌI record ex (trừ id/source_label/source_lines; khối lythuyet không khai
     thì kế thừa) chuyển lên đầu file; trường record trùng giá trị đầu file -> bỏ; %[id] trùng mã \begin{ex}{ID} -> bỏ;
     bỏ trường trống, 'none', format_fixes: 0. Thêm %[inherit: ...]. (25j: trước đây khối lythuyet chặn kế thừa.)
Chỉ LINT (không tự sửa, ghi vào log để người/AI quyết):
  - số hoặc phép tính đứng ngoài công thức trong record (ứng viên math_as_text)
  - ngắt dòng cứng giữa câu (dòng kết thúc không có dấu câu, dòng sau bắt đầu chữ thường hoặc chữ hoa giữa câu)
"""
import re, sys, json, argparse

META = re.compile(r'%\[([a-z_0-9]+): (.*)\]$')
KEEP_IN_RECORD = {'id', 'source_label', 'source_lines'}
FILE_ONLY = {'source_sha256', 'converter', 'record_format', 'format_fixes_total', 'built_at', 'version', 'inherit', 'latex_base'}

def rules_record(b, log, rid):
    def sub(code, pat, rep, s, flags=0):
        def f(m):
            new = rep(m) if callable(rep) else m.expand(rep)
            if new != m.group(0): log.append({'id': rid, 'ma': code, 'truoc': m.group(0), 'sau': new})
            return new
        return re.sub(pat, f, s, flags=flags)
    # 1. nhãn câu: chuỗi \textbf{..} liền nhau đầu dòng có chứa 'Câu'
    def merge(m):
        g = m.group(0)
        if 'Câu' not in g or g.count('\\textbf{') < 2: return g
        inner = re.sub(r'\}\\textbf\{', '', g)
        inner = re.sub(r'~\}$', '}', inner)
        if not m.string[m.end():].startswith('\\quad'): inner += '\\quad '
        log.append({'id': rid, 'ma': 'label_merge', 'truoc': g, 'sau': inner})
        return inner
    b = re.sub(r'^(?:\\textbf\{[^{}]*\})+', merge, b, flags=re.M)
    b = sub('stray_bold', r'\\quad \\textbf\{~\}', r'\\quad ', b)
    b = sub('stray_bold', r'\\textbf\{~\}(?=\n|$)', '', b, re.M)
    b = sub('label_space', r'(\\textbf\{Câu[~ ][0-9.]+[a-z]?\.)~\}(?!\\quad)', r'\1}\\quad ', b)
    # 2. phương án
    b = sub('option_label', r'\\textbf\{([A-D])\.~\}', r'\\textbf{\1.}~', b)
    b = sub('option_label', r'\\underline\{\\textbf\{([A-D])\.\}\}\\textbf\{~\}', r'\\underline{\\textbf{\1.}}~', b)
    # 3. dấu cách
    b = sub('space_after_label', r'^([a-d]\))(?=[^\s~])', r'\1~', b, re.M)
    b = sub('space_paren', r'\(~(?=[^\s~\\])', '(', b)
    b = sub('space_punct', r'(?<=[a-zà-ỹđ])~\?', '?', b)
    b = sub('space_paren', r'\\\)\((?=~?[a-zà-ỹđ])', r'\\) (', b)
    # 3b. [25j] |a|·|b| bị converter lồng sai: \left| a\left| \cdot \right|b \right| -> \left| a \right| \cdot \left| b \right|
    #     (hiển thị như nhau; chỉ khi phần giữa là phép toán/dấu câu: \cdot, +, -, ',', '=…;')
    b = sub('abs_split', r'\\left\| ([^|]{1,60}?)\\left\| ((?:\\cdot|\+|-|,|=)[^|]{0,40}?) \\right\|([^|]{1,60}?) \\right\|',
            lambda m: '\\left| %s \\right| %s \\left| %s \\right|' % (m.group(1).rstrip(), m.group(2), m.group(3)), b)
    # 4. danh sách trong công thức
    b = sub('space_in_math', r'\\,\\text\{;\}\\,', r'\\text{;}', b)
    b = sub('list_in_math', r'\\text\{([,;])\.{3,4}\1\}', r'\1 \\ldots\1 ', b)
    b = sub('list_in_math', r'\\text\{([,;]) \}(?=\\quad)', r'\1', b)
    b = sub('list_in_math', r'\\text\{([,;]) \}', r'\1 ', b)
    # 5b. [06j] eval_bar: thanh doc go bang chu \text{|}_{a}^{b} -> \Big|_{a}^{b}
    b = sub('eval_bar', r'\\text\{\|\}(?=_)', r'\\Big|', b)
    # 5c. [06j] space_punct: "2009).Giả" -> "2009). Giả"
    b = sub('space_punct', r'(?<=\))\.(?=[A-ZÀ-ỸĐ][a-zà-ỹđ])', '. ', b)
    # 5c2. [14d] text_punct_math: MathType gõ ngoặc/dấu trong \text ở công thức (`k(b-a\text{),}`, `s\text{'(}t)`) -> ký tự thường
    b = sub('text_punct_math', r"\\text\{([,;]?[()\[\]'+=][()\[\]'+=,;]*)\}", lambda m: m.group(1), b)
    # 5d. [06j] word_linebreak: đoạn Word bị ngắt cứng giữa câu (dòng trước không có dấu câu, đoạn sau bắt đầu chữ THƯỜNG) -> nối
    b = join_breaks(b, log, rid)
    return b

_LOW = re.compile(r'[a-zà-ỹđ]')
def join_breaks(b, log, rid):
    parts = b.split('\n\n'); out = [parts[0]]
    for c in parts[1:]:
        a_ = out[-1].rstrip(' ~'); c_ = c.lstrip(' ~')
        last = a_.split('\n')[-1].lstrip() if a_ else ''
        if (a_ and c_ and _LOW.match(c_) and a_[-1] not in '.:?!;})\\' and '&' not in last
                and not re.match(r'(?:[a-zà-ỹđ]|\d{1,2})\)', c_)   # [16f] nhãn ý a) b) 1) 2) là đoạn riêng, không nối
                and not last.startswith(('%', '{', '\\begin', '\\end', '\\hline', '\\input', '\\item'))
                and not re.search(r'\\begin\{(tabular|tikzpicture|array)', out[-1])):
            log.append({'id': rid, 'ma': 'word_linebreak', 'truoc': a_[-40:] + ' ¶ ' + c_[:40], 'sau': a_[-40:] + ' ' + c_[:40]})
            out[-1] = a_ + ' ' + c_
        else:
            out.append(c)
    return '\n\n'.join(out)

_TXT_BAD = re.compile(r'[()\[\]+=^]|^d[a-z]$')
def lint_math(rid, l, out):
    r"""[06j] dấu hiệu công thức hỏng/thiếu: \text{..} chứa phép toán/ngoặc (MathType gõ chữ), \int thiếu vi phân."""
    for m in re.finditer(r'\\\((.*?)\\\)', l):
        f = m.group(1)
        for t in re.finditer(r'\\text\{([^{}]*)\}', f):
            if _TXT_BAD.search(t.group(1).strip()):
                out.append({'id': rid, 'ma': 'lint_text_in_math', 'doan': f[max(0, t.start() - 25):t.end() + 25]})
        for s_ in re.split(r'\\int(?![a-z])', f)[1:]:
            s2 = re.split(r'(?<!\\left)(?<!\\right)=|\\approx|\\Rightarrow|\\Leftrightarrow', s_)[0]
            if '\\mathrm{d}' not in s2 and not re.search(r'(?<![A-Za-z\\])d\s*[a-z](?![a-z])', s2):
                out.append({'id': rid, 'ma': 'lint_int_no_d', 'doan': ('\\int' + s_)[:60]})

def _tieu_de(last):
    """[14d] dòng ngắn không công thức (≤ 5 từ) hoặc kết thúc bằng kết luận Đúng/Sai -> tiêu đề, không phải câu bị ngắt."""
    if '\\(' in last: return bool(re.search(r'(ĐÚNG|SAI|[Đđ]úng|[Ss]ai)\W*$', last))
    t = re.sub(r'\\[a-zA-Z]+\*?', ' ', last); t = re.sub(r'[{}~\[\]]', ' ', t).strip()
    return (len(t.split()) <= 5) or bool(re.search(r'(ĐÚNG|SAI|[Đđ]úng|[Ss]ai)\W*$', t))


def lint(rid, b, out):
    b = re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', '', b, flags=re.S)
    for l in b.split('\n'):
        if l.startswith('%') or '\\begin{tabular' in l or '\\renewcommand' in l or '&' in l or '\\input{fig/' in l: continue
        txt = re.sub(r'\\\(.*?\\\)', ' ', l)
        txt = re.sub(r'\\[a-zA-Z]+(\{[^}]*\})?', ' ', txt)
        for m in re.finditer(r'(?<![\w.])\d+(?:[.,]\d+)?(?:\s*[–=+\-]\s*\d+)*(?![\w)])', txt):
            out.append({'id': rid, 'ma': 'lint_math_as_text', 'doan': m.group(0), 'dong': l[:120]})
        lint_math(rid, l, out)
    for a, c in zip(b.split('\n\n'), b.split('\n\n')[1:]):
        a_ = a.rstrip(' ~\n\t\xa0'); c_ = c.lstrip(' ~\n\t\xa0')   # [23c] dòng trống thừa (\n\n\n) không làm mất dấu câu cuối đoạn
        last = a_.split('\n')[-1]
        if _tieu_de(last): continue   # [14d] dòng trước là tiêu đề / nhãn ý kèm kết luận (a) ĐÚNG, Phần giải chi tiết): xuống dòng chủ ý
        if a_ and c_ and not last.startswith(('%', '{', '\\begin', '\\end', '\\hline')) and a_[-1] not in '.:?!;”})' and re.match(r'[a-zà-ỹđA-ZÀ-ỸĐ]', c_) and not re.match(r'(?:[a-zà-ỹđ]|\d{1,2})\)', c_):   # [16f] kết thúc bằng ; hoặc ” và nhãn ý a) b) 1) là xuống dòng chủ ý
            out.append({'id': rid, 'ma': 'lint_word_linebreak' if not re.match(r'[A-ZÀ-ỸĐ]', c_) else 'lint_thieu_dau_cau', 'doan': a_[-40:] + ' ¶ ' + c_[:40]})   # [23c] đoạn sau viết HOA = câu mới, nguồn chỉ thiếu dấu chấm (chỉ báo, không phải ngắt dòng Word)

_PHAY = r'(?:,|\{,\}|\\text\{,\})'
CHUOI_PHAY = re.compile(r'(?<![\d,}])\d+(?:%s\d+){2,}(?!\d)' % _PHAY)
TAP = re.compile(r'\\\{((?:(?!\\\{|\\\}|\\begin|;).)*?)(?=\\right\s*\\\}|\\\})')   # {…} không lồng, không có dấu ; (có ; thì dấu phẩy là thập phân)


def _tap(m, ghi):
    s = m.group(0); k = re.findall(_PHAY, s)
    if len(k) < 2 or len({x for x in k if x != ','} | ({','} if re.search(r'\d,\d', s) else set())) > 1: return s
    if not re.search(r'\d%s\d' % _PHAY, s): return s
    t = re.sub(_PHAY, ',', s)
    if ghi is not None: ghi.append(t[2:])
    return t


def phay_liet_ke(f, ghi=None):
    """[22a-12] dấu phẩy LIỆT KÊ -> dấu phẩy thường: trong tập hợp \\{…\\} có ≥ 2 dấu phẩy; hoặc ≥ 3 số nguyên tăng dần (i=1,2,3).
    Dạng khác (1,5,2,5; 1,000,000) nhập nhằng -> giữ cách cũ."""
    def g(m):
        s = m.group(0); k = re.findall(_PHAY, s); n = re.split(_PHAY, s)
        if len(set(k)) > 1 or any(len(x) > 1 and x[0] == '0' for x in n): return s
        v = [int(x) for x in n]
        if not all(a < b for a, b in zip(v, v[1:])): return s
        t = ','.join(n)
        if ghi is not None and k[0] is not None: ghi.append(t)
        return t
    f = TAP.sub(lambda m: _tap(m, ghi), f); tap = [m.span() for m in TAP.finditer(f)]
    return CHUOI_PHAY.sub(lambda m: m.group(0) if any(a <= m.start() < b for a, b in tap) else g(m), f)


def dau_phay(f, ghi=None):
    """dấu phẩy giữa hai chữ số trong công thức -> {,} (thập phân), trừ dấu phẩy liệt kê (phay_liet_ke)"""
    f = phay_liet_ke(f, ghi); che = lambda m: re.sub(r'(?<=\d),(?=\d)', '\x00', m.group(0))
    f = TAP.sub(lambda m: che(m) if len(re.findall(_PHAY, m.group(0))) >= 2 else m.group(0), f)
    def h(m):
        n = m.group(0).split(',')
        return che(m) if all(x.isdigit() for x in n) and not any(len(x) > 1 and x[0] == '0' for x in n) and all(int(a) < int(b) for a, b in zip(n, n[1:])) else m.group(0)
    f = CHUOI_PHAY.sub(h, f)
    return re.sub(r'(?<=\d),(?=\d)', '{,}', f).replace('\x00', ',')


def compact(s):
    s = re.sub(r'\\\((.*?)\\\)', lambda m: '\\(' + phay_liet_ke(m.group(1)) + '\\)', s)   # [22a-12] trước khi \text{,} -> {,}
    s = re.sub(r'\\def~\{ \}%[^\n]*\n', '', s)
    s = s.replace('\\text{,}', '{,}').replace('\\text{;}', ';').replace('~', ' ')
    s = re.sub(r'(?<=\S) {2,}', ' ', s)
    s = re.sub(r'[ \t]+\n', '\n', s)
    return re.sub(r'\n{3,}', '\n\n', s)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('tex'); ap.add_argument('-o'); ap.add_argument('--log')
    ap.add_argument('--source-fixed', help='V3b: các câu có sửa nội dung thật (vd C03,C05); câu khác bỏ cờ source_fix_applied nếu chỉ do vẽ lại hình')
    ap.add_argument('--no-slim', action='store_true', help='không chạy bước gọn v3_slim (tách hình, mã section, loại câu, gộp textbf)')
    a = ap.parse_args()
    t = open(a.tex, encoding='utf-8').read()
    head, body = t.split('\\begin{document}', 1)
    blocks = list(re.finditer(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}\n(.*?)\\end\{\1\}', body, re.S))
    log, lints, metas = [], [], []
    for m in blocks:
        metas.append({mm.group(1): mm.group(2) for l in m.group(3).split('\n') if (mm := META.match(l))})
    hdr_meta = {mm.group(1): mm.group(2) for l in head.splitlines() if (mm := META.match(l))}
    common = {}
    # [25j] xet tren record ex (khoi lythuyet chi co id/section -> truoc day lam hong ke thua); khoi lythuyet
    # khong khai truong do thi coi nhu dong y (vd source_file, grade, chapter ap dung ca ly thuyet)
    exm = [md for m, md in zip(blocks, metas) if m.group(1) == 'ex'] or metas
    ltm = [md for m, md in zip(blocks, metas) if m.group(1) != 'ex']
    if exm:
        for k, v in exm[0].items():
            if k not in KEEP_IN_RECORD and all(md.get(k) == v for md in exm) and v.strip() not in ('', 'none') \
                    and all(md.get(k, v) == v for md in ltm):
                common[k] = v
    for k, v in hdr_meta.items():   # truong da khai o dau file, record ghi lai dung gia tri do -> bo
        if k not in KEEP_IN_RECORD and k not in FILE_ONLY and k not in common: common[k] = v
    out, pos = [], 0
    for m, md in zip(blocks, metas):
        out.append(body[pos:m.start()]); pos = m.end()
        rid = m.group(2)
        content = '\n'.join(l for l in m.group(3).split('\n') if not META.match(l))
        content = rules_record(content, log, rid)
        lint(rid, content, lints)
        keep = [f'%[{k}: {v}]' for k, v in md.items()
                if common.get(k) != v and not (v.strip() in ('', 'none') or (k == 'format_fixes' and v == '0'))
                and not (k == 'id' and v.strip() == rid)]   # [25j] %[id] trung ma trong \begin{ex}{ID} -> bo
        out.append('\\begin{%s}{%s}\n%s\n%s\\end{%s}' % (m.group(1), rid, '\n'.join(keep), content.lstrip('\n'), m.group(1)))
    out.append(body[pos:])
    add = [f'%[{k}: {v}]' for k, v in common.items() if hdr_meta.get(k) != v]
    if common and 'inherit' not in hdr_meta:
        add.append('%[inherit: record không khai báo trường nào thì lấy giá trị ở khối đầu file này; trường trống được lược bỏ]')
    lines = head.split('\n'); i = max((j for j, l in enumerate(lines) if META.match(l)), default=-1) + 1
    head = '\n'.join(lines[:i] + add + lines[i:])
    res = compact(head + '\\begin{document}' + ''.join(out))
    slog, nfig = [], 0
    if not a.no_slim:
        sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); import v3_slim
        if a.source_fixed is not None: v3_slim.SOURCE_FIXED = set(x.strip() for x in a.source_fixed.split(',') if x.strip())
        res, nfig = v3_slim.slim(a.o or a.tex, res, slog)
    open(a.o or a.tex, 'w', encoding='utf-8').write(res)
    if a.log:
        json.dump({'fixes': log, 'lint': lints, 'inherited': common, 'slim': slog}, open(a.log, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(f'record={len(blocks)} fixes={len(log)} lint={len(lints)} inherited={list(common)} chars {len(t)}->{len(res)}')
    if slog: print(f'slim: fig_tach={nfig} {dict(Counter(x["ma"] for x in slog))}')

if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
