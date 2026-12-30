#!/usr/bin/env python3
"""[31c] Bản đọc gọn của main.tex để RÀ TOÁN (SKILL mục 7) — tiết kiệm token, không dùng để sửa file.
Đáp án gạch chân hiện là _B_. Dùng: python3 review_view.py OUT/<gói>_V1/main.tex [> QA/REVIEW_VIEW.txt]
- Bỏ phần đầu (preamble), dòng trống thừa; '~' -> ' '; \\text{;} -> ;  \\left( -> (  …; công thức viết trong $…$; nhãn hình -> [FIGnnn].
- Mỗi câu mở đầu bằng dòng '## <nhãn> · dòng N' (N = dòng trong main.tex) để chép old/new cho fixes.yaml từ main.tex.
- CHỈ để đọc: old/new trong fixes.yaml phải chép nguyên văn từ main.tex (dùng số dòng in ra), không chép từ bản này.
"""
import re, sys

SUBS = [
    (r'\\text\{([;,.:])\}', r'\1'), (r'\\text\{ \}', ' '), (r'\\left([(\[|.])', r'\1'), (r'\\right([)\]|.])', r'\1'),
    (r'\\left\\\{', '{'), (r'\\right\\\}', '}'), (r'\\left\\langle', '⟨'), (r'\\right\\rangle', '⟩'),
    (r'\\,', ''), (r'\\quad ?', '   '), (r'\\(?:textbf|textit)\{(~?)\}', r'\1'),
    (r'\{\\centering \\textbf\{Lời~giải\}\\par\}', '--- Lời giải'),
    (r'\{\\centering (.*?)\\par\}', r'\1'), (r'\\noindent\\hspace\*\{[\d.]+pt\}', ''),
    (r'\\includegraphics\[[^\]]*\]\{(?:media/)?fig/(FIG\d+)\.\w+\}', r'[\1]'), (r'\\input\{fig/(FIG\d+)\}', r'[\1]'),
    (r'\\textbf\{([^{}]*)\}', r'*\1*'), (r'\*\*', ''), (r'~', ' '), (r'[ \t]+', ' '),
    (r'\\underline\{\*([A-D])\*\}\*\. ?\*', r'_\1_.'), (r'\*([A-D])\. ?\*', r'\1.'), (r'\\textit\{([^{}]*)\}', r'\1'), (r'[ \t]+', ' '),
]
# [30g] rút thêm token, CHỈ đổi cách viết (mkfix.gon nhận đủ các dạng này): khoảng trắng trong ngoặc, \\mathrm{d}x -> dx, x^{2} -> x^2, \\( \\) -> $, khung bảng
GON = [(r'\\begin\{(longtable|tabular\*?|tabularx)\}.*', r'[bảng]'), (r'\\end\{(longtable|tabular\*?|tabularx)\}', r'[/bảng]'), (r'\\(?:hline|endhead|endfirsthead)(?![A-Za-z])', ''),
       (r'\\mathrm ?\{([A-Za-z]+)\}', r'\1'), (r"\^\{\\prime ?\}|\^\\prime(?![A-Za-z])", "'"), (r'(?<=[(\[{]) +| +(?=[)\]}^_])', ''), (r'([\^_])\{([A-Za-z0-9])\}(?!\d)', r'\1\2'),
       (r'\*?\[Mức độ (\d)\]\*?', r'[M\1]'), (r'\*([a-h]\))\*', r'\1'), (r'\\[()]', '$')]
LAB = re.compile(r'^\*?(Câu|Bài tập|Bài|Ví dụ) ?(\d+)')   # [22b] + Bài tập N


def view(path):
    src = open(path, encoding='utf-8').read().split('\n')
    try: start = next(i for i, l in enumerate(src) if l.startswith('\\begin{document}')) + 1
    except StopIteration: start = 0
    out, blank = [], False
    for n, l in enumerate(src[start:], start + 1):
        if l.startswith('\\end{document}') or l.startswith('%'): continue
        for a, b in SUBS: l = re.sub(a, b, l)
        lab = LAB.match(l.strip())
        for a, b in GON: l = re.sub(a, b, l)
        l = l.strip()
        if not l:
            blank = True; continue
        if lab:
            out.append(f'\n## {lab.group(0).strip("*")} · dòng {n}'); l = re.sub(r'^\*?(?:Câu|Bài tập|Bài|Ví dụ) ?\d+\*?[.:]?\*? ?', '', l)   # nhãn đã có ở dòng ##
            blank = False
            if not l: continue
        elif blank and out: pass
        blank = False; out.append(l)
    return '\n'.join(out).strip() + '\n'


def with_meta(path, t):
    """[31h] chen dong '» đáp án … · cờ …' (máy đọc, như records) ngay sau tiêu đề mỗi câu -> rà toán + rà đáp án một lần đọc."""
    import pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    try:
        import scan
        ex = [r for r in scan.analyze(pathlib.Path(path).resolve().parent) if r['kind'] == 'ex']
    except Exception as e:
        return t + f'\n(review_view: không đọc được đáp án máy: {e})\n'
    parts = re.split(r'(?m)^(## .*)$', t)
    heads = [i for i in range(1, len(parts), 2)]
    if len(heads) != len(ex):
        return t + f'\n(review_view: {len(heads)} tiêu đề câu ≠ {len(ex)} record — bỏ dòng đáp án)\n'
    skip = {'format_fix_applied', 'source_fix_applied', ''}
    for i, r in zip(heads, ex):
        fl = [f for f in (r.get('qa_flags') or '').split(',') if f not in skip]
        parts[i] += f"\n» {r['id'].split('.')[-1]} · đáp án: {r.get('answer') or '—'} ({r.get('answer_from')})" + (' · cờ: ' + ', '.join(fl) if fl else '')
    return ''.join(parts)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    t = view(sys.argv[1])
    if '--no-meta' not in sys.argv: t = with_meta(sys.argv[1], t)
    # [22c] --phan N: chia bản gọn thành phần <= ~60 000 ký tự (~20k token, vừa một lần đọc), cắt ở ranh giới câu
    if '--phan' in sys.argv:
        k = int(sys.argv[sys.argv.index('--phan') + 1]); LIM = 60000
        blocks_, cur = [], ''
        for b in re.split(r'(?m)(?=^## )', t):
            if cur and len(cur) + len(b) > LIM: blocks_.append(cur); cur = ''
            cur += b
        if cur: blocks_.append(cur)
        if not 1 <= k <= len(blocks_): sys.exit(f'review_view: có {len(blocks_)} phần (1..{len(blocks_)})')
        t = blocks_[k - 1] + f'\n(review_view: phần {k}/{len(blocks_)}' + (f' — tiếp: --phan {k + 1})\n' if k < len(blocks_) else ' — hết)\n')
    sys.stdout.write(t)
    o = open(sys.argv[1], encoding='utf-8').read()
    sys.stderr.write(f'review_view: {len(o)} -> {len(t)} ký tự ({100 - 100 * len(t) // max(len(o), 1)}% ít hơn)\n')
    if '--phan' not in sys.argv and len(t) > 60000: sys.stderr.write('review_view: bản gọn > 60 000 ký tự -> đọc từng phần: thêm `--phan 1`, `--phan 2`, … (máy in số phần ở cuối mỗi phần)\n')   # [22c]
