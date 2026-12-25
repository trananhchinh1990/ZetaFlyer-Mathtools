#!/usr/bin/env python3
"""tab_tex.py — vẽ lại BẢNG SỐ LIỆU (ảnh raster) thành LaTeX `tabular` + kiểm tra + trang so sánh.  [2026-10-20, thí điểm 1B]

Dùng (2 chế độ):
  A. Độc lập:   python3 tab_tex.py tables.py --tex OUT.tex [--img DIR_ANH] [--ocr]
     → kiểm tra cứng, ghi OUT.tex (mọi bảng, biên dịch được bằng XeLaTeX) và, nếu có --img, OUT_so_sanh.pdf (ảnh gốc | bảng mới).
       Ảnh gốc tìm theo tên <fig>.png trong DIR_ANH.
  B. Trong gói MathDB:  python3 tab_tex.py tables_<mã>.py PKG_V1_DIR [--ocr]
  - tables_<mã>.py khai TABLES = [dict(fig='FIG002', header=[...], rows=[[...],...], ...)] (mẫu: mau/tables_3B_example.py)
  - đọc PKG/QA/main_formatfix.tex, tìm dòng `{\\centering \\includegraphics[...]{media/fig/FIGnnn.png}\\par}`
  - ghi  PKG/QA/spec_tables_<mã>.yaml   (mục fix-source: thay dòng includegraphics bằng tabular)
  - ghi  PKG/QA/TABLES_CHECK.md          (kiểm tra tổng tần số / tích lũy / OCR)
  - ghi  PKG/QA/BANG_GOC_VS_MOI.pdf      (ảnh gốc | bảng mới, để xem một lượt)
Kiểm tra cứng (dừng nếu sai): tổng tần số = n khai trong lời giải; tần số tích lũy = tổng dồn.
Kiểm tra mềm (--ocr, cảnh báo): mọi số trong bảng mới phải xuất hiện trong OCR ảnh gốc.

Ô: '' rỗng · '@...' LaTeX thô · '[a;b)' khoảng · số ('8,4', '15') → công thức · còn lại là chữ.
Bảng: header (hàng đầu, chữ đậm nếu bold_header), rows, first='l'|'c' (căn cột đầu), border=True|False,
      note='(Theo …)' dòng nguồn dưới bảng (căn phải, nghiêng), diag=('trái-dưới','phải-trên') cho ô chéo (diag_w, diag_h = rộng, cao ô chéo; ô chéo rỗng cần diag_h để đường chéo không bị ngang).
"""
import re, sys, os, pathlib, subprocess, collections, runpy

NUM = re.compile(r'^-?\d+(,\d+)?$')
INT = re.compile(r'^([\[(])\s*([^;]+?)\s*;\s*([^;)\]]+?)\s*([)\]])$')


def _n(x):
    return x.replace(',', r'\text{,}')


def esc(s):
    return s.replace('&', r'\&').replace('%', r'\%').replace('#', r'\#').replace('_', r'\_')


def cell(s, bold=False):
    s = str(s)
    if s == '': return ''
    if s.startswith('@'): return s[1:]
    m = INT.match(s)
    if m:
        l = r'\left[' if m.group(1) == '[' else r'\left('
        r = r'\right)' if m.group(4) == ')' else r'\right]'
        return r'\(%s %s\text{;}%s %s\)' % (l, _n(m.group(2)), _n(m.group(3)), r)
    if NUM.match(s): return r'\(%s\)' % _n(s)
    return (r'\textbf{%s}' % esc(s)) if bold else esc(s)


def numbers_of(s):
    s = str(s)
    if s.startswith('@'): s = s[1:]
    return re.findall(r'\d+(?:,\d+)?', re.sub(r'\\text\{,\}', ',', s))


def diag_size(t, a, b):
    """[16g] Ô chéo đầu bảng: cao 1,1 cm (hai nhãn mỗi nhãn một dòng); rộng = nhãn trái-dưới + nhãn phải-trên + 1,4 cm (≈ 0,19 cm/ký tự),
    không nhỏ hơn chữ dài nhất của cột đầu + 0,6 cm. diag_w / diag_h khai tay chỉ khi cần (không cao quá 1,3 cm)."""
    cw = lambda s: 0.19 * len(str(s))
    first = max([cw(r[0]) for r in t['rows'] if str(r[0]) and not str(r[0]).startswith('@')] or [0]) + 0.6
    w = t.get('diag_w') or '%.1fcm' % max(cw(a) + cw(b) + 1.4, first, 3.0)
    return w, t.get('diag_h') or '1.1cm'


def render(t):
    hdr, rows = t.get('header'), t['rows']
    ncol = len(hdr) if hdr else len(rows[0])
    first = t.get('first', 'l'); border = t.get('border', True)
    bar = '|' if border else ''
    spec = bar + first + bar + (('c' + bar) * (ncol - 1))
    if not border: spec = first + 'c' * (ncol - 1)
    hl = r'\hline' if border else ''
    out = [r'{\centering \renewcommand{\arraystretch}{1.3}%', r'\begin{tabular}{%s}' % spec]
    if border: out.append(hl)
    if hdr:
        cs = []
        for j, c in enumerate(hdr):
            if j == 0 and t.get('diag'):
                a, b = t['diag']; dw, dh = diag_size(t, a, b); cs.append(r'\diagbox[width=%s,height=%s]{%s}{\raisebox{2.5pt}{%s}}' % (dw, dh, esc(a), esc(b)))   # [16g] quy tắc ô chéo: SKILL mục 5
            else: cs.append(cell(c, bold=t.get('bold_header', True)))
        out.append(' & '.join(cs) + r' \\ ' + hl)
    for r in rows:
        assert len(r) == ncol, (t['fig'], 'số cột lệch', r)
        out.append(' & '.join(cell(c) for c in r) + r' \\ ' + hl)
    out.append(r'\end{tabular}\par}')
    if t.get('note'):
        out.append('')
        out.append(r'{\raggedleft \textit{%s}\par}' % esc(t['note']))
    if t.get('caption'):   # [2B] tên bảng dưới bảng, căn giữa, nghiêng (vd. 'Bảng 18')
        out.append('')
        out.append(r'{\centering \textit{%s}\par}' % esc(t['caption']))
    return '\n'.join(out)


def all_numbers(t):
    cs = list(t.get('header') or []) + [c for r in t['rows'] for c in r]
    return [x for c in cs for x in numbers_of(c)]


def ocr_tokens(img):
    from PIL import Image
    import tempfile
    im = Image.open(img).convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3])
    bg = bg.convert('L'); bg = bg.resize((bg.width * 3, bg.height * 3))
    tmp = tempfile.mktemp(suffix='.png'); bg.save(tmp)
    toks = collections.Counter()
    for psm in ('6', '11'):
        o = subprocess.run(['tesseract', tmp, '-', '--psm', psm], capture_output=True, text=True).stdout
        c = collections.Counter(x.replace('.', ',') for x in re.findall(r'\d+(?:[,.]\d+)?', o))
        for k, v in c.items(): toks[k] = max(toks[k], v)
    os.remove(tmp)
    return toks


PREAMBLE = r'''\documentclass[10pt,a4paper]{article}
\usepackage[margin=1cm]{geometry}\usepackage{fontspec}
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{Liberation Serif}}
\usepackage{amsmath,amssymb,graphicx,xcolor,array,booktabs,diagbox}\usepackage[export]{adjustbox}
\setlength{\parindent}{0pt}\def~{ }
\begin{document}
'''


COMPARE_PREAMBLE = r'''\documentclass[12pt,a4paper]{article}
\usepackage[margin=1cm]{geometry}\usepackage{fontspec}
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\setmainfont{Liberation Serif}}
\usepackage{graphicx,xcolor,array,booktabs,diagbox}\usepackage[export]{adjustbox}
\usepackage{mathdb}
\setlength{\parindent}{0pt}
\begin{document}
'''


def _xelatex(tex, workdir, out_pdf):
    import shutil, tempfile
    d = pathlib.Path(tempfile.mkdtemp(prefix='tabtex_'))
    (d / 'x.tex').write_text(tex, encoding='utf8')
    sty = pathlib.Path(__file__).resolve().parent / 'mathdb.sty'
    if sty.exists(): shutil.copy(sty, d / 'mathdb.sty')   # [16i] trang so sánh dùng đúng kiểu bảng của gói giao
    r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 'x.tex'], cwd=d, capture_output=True, text=True)
    if r.returncode: raise SystemExit('xelatex lỗi:\n' + r.stdout[-1500:])
    shutil.move(str(d / 'x.pdf'), str(out_pdf)); shutil.rmtree(d, ignore_errors=True)


def compare_pdf(pkg, tables, img_of=None, out_pdf=None):
    """Trang so sánh ảnh gốc | bảng mới. img_of(fig) -> đường dẫn ảnh (tuyệt đối); mặc định PKG/media/fig/<fig>.png."""
    img_of = img_of or (lambda f: (pathlib.Path(pkg) / 'media/fig' / (f + '.png')).resolve())
    out_pdf = out_pdf or (pathlib.Path(pkg) / 'QA' / 'BANG_GOC_VS_MOI.pdf')
    body = []
    for t in tables:
        body.append(r'\noindent\textbf{\textcolor{red}{%s}}\\[2pt]' % t['fig'])
        im = img_of(t['fig'])
        left = r'\includegraphics[max width=\linewidth]{%s}' % pathlib.Path(im).as_posix() if im and pathlib.Path(im).exists() else '(không có ảnh gốc)'
        body.append(r'\noindent\begin{minipage}[t]{0.46\linewidth}%s\end{minipage}\hfill' % left)
        tab = re.search(r'\\begin\{tabular\}.*?\\end\{tabular\}', render(t), re.S).group(0)
        body.append(r'\begin{minipage}[t]{0.52\linewidth}\mdtabbegin' + '\n' + tab + '\n' + r'\mdtabend\end{minipage}\par\medskip\hrule\medskip')   # [16i] đúng \mdtabbegin của main.tex (không \scriptsize)
    _xelatex(COMPARE_PREAMBLE + '\n'.join(body) + '\n\\end{document}\n', None, out_pdf)


def compare_from_main(pkg, tables, out_pdf=None):
    """[16j] PDF so sánh: bảng MỚI được TRÍCH NGUYÊN VĂN từ main.tex của gói giao (khối \\mdtabbegin…\\mdtabend), không dựng lại bằng đường khác.
    Không tìm thấy bảng trong main.tex -> dừng (không lặng lẽ dựng bản khác)."""
    pkg = pathlib.Path(pkg); mt = (pkg / 'main.tex').read_text(encoding='utf-8')
    blocks = re.findall(r'\\mdtabbegin\s*\n(.*?)\n\\mdtabend', mt, re.S)
    out_pdf = out_pdf or (pkg / 'QA' / 'BANG_GOC_VS_MOI.pdf'); body = []
    for t in tables:
        key = [c for c in (t['rows'][0] if t['rows'] else []) if c and not str(c).startswith('@')]
        key = esc(str(key[0])) if key else None
        hit = [b for b in blocks if key and key in b]
        if len(hit) != 1:
            raise SystemExit('so sánh: không tìm đúng 1 bảng %s trong main.tex (khóa %r, thấy %d) — không dựng bảng khác thay thế' % (t['fig'], key, len(hit)))
        im = pkg / 'media' / 'fig' / (t['fig'] + '.png')
        left = r'\includegraphics[max width=\linewidth]{%s}' % im.resolve().as_posix() if im.exists() else '(không có ảnh gốc)'
        body.append(r'\noindent\textbf{\textcolor{red}{%s}}\\[2pt]' % t['fig'])
        body.append(r'\noindent\begin{minipage}[t]{0.46\linewidth}%s\end{minipage}\hfill' % left)
        body.append(r'\begin{minipage}[t]{0.52\linewidth}\mdtabbegin' + '\n' + hit[0] + '\n' + r'\mdtabend\end{minipage}\par\medskip\hrule\medskip')
    _xelatex(COMPARE_PREAMBLE + '\n'.join(body) + '\n\\end{document}\n', None, out_pdf)


def standalone(tables, out_tex, img_dir=None, use_ocr=False):
    """Chế độ A: không cần gói MathDB."""
    log, bad = ['# TABLES_CHECK', ''], 0
    for t in tables:
        for kind, fn in t.get('checks', []):
            msg = fn()
            if msg: log.append('LỖI %s: %s' % (t['fig'], msg)); bad += 1
        st = 'OK' if t.get('checks') else 'OK (không khai kiểm tra — đối chiếu bằng mắt)'
        if use_ocr and img_dir and (pathlib.Path(img_dir) / (t['fig'] + '.png')).exists():
            oc = ocr_tokens(pathlib.Path(img_dir) / (t['fig'] + '.png')); want = collections.Counter(all_numbers(t))
            miss = {k: v - oc[k] for k, v in want.items() if v > oc[k]}
            st += ' · OCR khớp %.0f%%' % (100 * (1 - sum(miss.values()) / max(1, sum(want.values()))))
        log.append('%s: %s' % (t['fig'], st))
    print('\n'.join(log))
    if bad: raise SystemExit('%d lỗi kiểm tra cứng — sửa số liệu (đối chiếu ảnh gốc/lời giải) rồi chạy lại' % bad)
    out_tex = pathlib.Path(out_tex)
    body = ['%% ' + t['fig'] + '\n' + render(t) + '\n' for t in tables]
    out_tex.write_text(PREAMBLE + '\n\\medskip\n'.join(body) + '\n\\end{document}\n', encoding='utf8')
    _xelatex(out_tex.read_text(encoding='utf8'), None, out_tex.with_suffix('.pdf'))
    print('ghi', out_tex, 'và', out_tex.with_suffix('.pdf'))
    if img_dir:
        cp = out_tex.with_name(out_tex.stem + '_so_sanh.pdf')
        compare_pdf(None, tables, img_of=lambda f: (pathlib.Path(img_dir) / (f + '.png')).resolve(), out_pdf=cp)
        print('ghi', cp)


def dong_anh(fig):   # [26a] thêm dạng `\noindent\hspace*{..}\includegraphics` (ảnh thụt lề)
    return r'^(?:\{\\centering (?:~| )*|\\hfill\s*|\\noindent\\hspace\*\{[^}]*\})?\\includegraphics\[[^\]]*\]\{media/fig/%s\.png\}(?:\\par\})?$' % fig


def main():
    av = sys.argv[1:]
    use_ocr = '--ocr' in av
    def opt(k):
        return av[av.index(k) + 1] if k in av and av.index(k) + 1 < len(av) else None
    vals = {opt('--tex'), opt('--img')}
    args = [a for a in av if not a.startswith('--') and a not in vals]
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    mod = runpy.run_path(args[0]); tables = mod['TABLES']
    if opt('--tex'):
        return standalone(tables, opt('--tex'), opt('--img'), use_ocr)
    pkg = pathlib.Path(args[1])
    code = mod.get('CODE', 'T')
    src = next(f for f in (pkg / 'QA' / 'main_formatfix.tex', pkg / 'main.tex') if f.exists()).read_text(encoding='utf8')
    log = ['# TABLES_CHECK', '']; fixes = []; bad = 0
    for t in tables:
        fig = t['fig']
        m = re.findall(dong_anh(fig), src, re.M)   # [4B] ảnh trần (không bọc centering) cũng được; [14h] `\hfill ` đứng trước ảnh (Word căn phải) cũng được
        if len(m) != 1:
            log.append('LỖI %s: tìm thấy %d dòng includegraphics' % (fig, len(m))); bad += 1; continue
        for kind, fn in t.get('checks', []):
            msg = fn();
            if msg: log.append('LỖI %s: %s' % (fig, msg)); bad += 1
        status = 'OK'
        if use_ocr:
            img = pkg / 'media/fig' / (fig + '.png')
            oc = ocr_tokens(img); want = collections.Counter(all_numbers(t))
            miss = {k: v - oc[k] for k, v in want.items() if v > oc[k]}
            frac = 1 - sum(miss.values()) / max(1, sum(want.values()))
            status = 'OCR khớp %.0f%%' % (100 * frac) + (' · không thấy trong OCR: %s' % miss if miss else '')
        log.append('%s: %s' % (fig, status))
        fixes.append('- code: %s_%s\n  desc: |-\n    Bảng %s vẽ lại bằng tabular (ảnh → công thức/chữ), số liệu đã kiểm tổng tần số\n  old: |-\n    %s\n  new: |-\n%s' % (
            code, fig, fig, m[0], '\n'.join('    ' + l if l else '' for l in render(t).split('\n'))))
    if bad:
        (pkg / 'QA' / 'TABLES_CHECK.md').write_text('\n'.join(log) + '\n', encoding='utf8'); print('\n'.join(log)); raise SystemExit(1)
    (pkg / 'QA' / ('spec_tables_%s.yaml' % code)).write_text('fixes:\n' + '\n'.join(fixes) + '\n', encoding='utf8')
    (pkg / 'QA' / 'TABLES_CHECK.md').write_text('\n'.join(log) + '\n\nTất cả kiểm tra cứng (tổng tần số, tích lũy): ĐẠT\n', encoding='utf8')
    compare_pdf(pkg, tables)
    print('\n'.join(log)); print('xong:', len(tables), 'bảng')


# ---- hàm kiểm tra dùng trong tables_*.py ----
def chk_sum(vals, n):
    v = [int(x) for x in vals]
    return None if sum(v) == n else 'tổng tần số %d ≠ n = %d' % (sum(v), n)


def chk_cum(freq, cum):
    c = 0; exp = []
    for x in freq: c += int(x); exp.append(c)
    return None if exp == [int(x) for x in cum] else 'tích lũy %s ≠ dồn %s' % (cum, exp)


def chk_mid(groups, mids):
    """[2B] giá trị đại diện = trung điểm nhóm. groups: ['[a;b)', ...] (dấu phẩy thập phân), mids: ['a+b/2', ...]"""
    f = lambda x: float(x.replace(',', '.'))
    bad = []
    for g, m in zip(groups, mids):
        a, b = [f(x) for x in re.findall(r'-?[\d,]+', g)[:2]]
        if abs((a + b) / 2 - f(m)) > 1e-9: bad.append('%s → %s (đúng %g)' % (g, m, (a + b) / 2))
    return 'giá trị đại diện sai: ' + '; '.join(bad) if bad else None


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
