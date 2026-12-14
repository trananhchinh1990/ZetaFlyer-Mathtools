"""Vẽ lại BIỂU ĐỒ CỘT (histogram số liệu ghép nhóm) bằng TikZ thuần, tự kiểm tra số liệu. [2026-10-21, thí điểm 1B Bài 8]

    import hist_tikz as H
    tex = H.hist_src(bars=[(1, 6, 14), (6, 11, 30), (11, 16, 25), (16, 21, 18), (21, 26, 5)], n=92,
                     title='Số lượt khách hàng đặt bàn trực tuyến', ylabel='Số ngày', xlabel='Số lượt đặt bàn',
                     ymax=35, ystep=5, x0=-3)

- Mỗi cột là (đầu mút trái, đầu mút phải, tần số); các cột liền nhau (đầu mút phải = đầu mút trái cột sau).
- Nhãn trục hoành ở các đầu mút (kiểu SGK), nhãn tần số ngay trên cột, lưới ngang theo `ystep`.
- Chiều cao cột LUÔN lấy từ tần số khai báo (không đọc từ ảnh); `n` = cỡ mẫu trong lời giải → máy kiểm tổng.
- Trả về Tikz (chuỗi) có .issues, fix_source gom vào QA/FIG_CHECK.md (LỖI chặn đóng gói).
- Giữ đúng những gì có trên hình gốc (tiêu đề, nhãn trục, số); không thêm điểm/chú thích mới.
- Chạy độc lập:  python3 hist_tikz.py hist.py OUT.tex  (hist.py khai HISTS = {'FIGnnn': dict(bars=..., n=..., ...)})
  → in .issues, ghi OUT.tex (biên dịch được) và OUT.pdf.
"""
try:                                   # trong bộ mathdb_tools: dùng chung lớp Tikz để fix_source gom .issues
    from graph_tikz import Tikz
except Exception:                      # chạy độc lập (skill): lớp tương đương
    class Tikz(str):
        """Chuỗi TikZ kèm danh sách mục kiểm tra (.issues)."""
        issues = ()


def issue(level, code, msg):
    return {'level': level, 'code': code, 'msg': msg}


def _fmt(v):
    return ('%g' % v).replace('.', ',')


def hist_src(bars, n=None, title='', ylabel='', xlabel='', ymax=35, ystep=5, x0=None, xend_pad=2.2,
             xu=0.36, yu=0.17, color='4B5A9E'):
    iss = []
    bars = [tuple(b) for b in bars]
    for i, (a, b, f) in enumerate(bars):
        if b <= a: iss.append(issue('LỖI', 'bar_order', 'cột %d: đầu mút phải %s ≤ trái %s' % (i + 1, b, a)))
        if i and bars[i - 1][1] != a: iss.append(issue('LỖI', 'bar_gap', 'cột %d không liền cột trước (%s ≠ %s)' % (i + 1, bars[i - 1][1], a)))
        if f > ymax: iss.append(issue('LỖI', 'bar_over', 'cột %d cao %s vượt trục (ymax %s)' % (i + 1, f, ymax)))
    tot = sum(f for _, _, f in bars)
    if n is not None and tot != n: iss.append(issue('LỖI', 'sum_n', 'tổng tần số %d ≠ n = %d' % (tot, n)))
    if n is not None and tot == n: iss.append(issue('GHI CHÚ', 'sum_n', 'tổng tần số %d = n' % tot))
    a0, a1 = bars[0][0], bars[-1][1]
    x0 = a0 - 4 if x0 is None else x0
    xe = a1 + xend_pad + 2
    o = [r'\begin{tikzpicture}[x=%.3fcm,y=%.3fcm,font=\small]' % (xu, yu),
         r'\definecolor{histblue}{HTML}{%s}' % color]
    for y in range(ystep, ymax + 1, ystep):
        o.append(r'\draw[gray!55,line width=0.4pt] (%g,%g)--(%g,%g);' % (x0, y, a1 + 3, y))
    for a, b, f in bars:
        o.append(r'\filldraw[fill=histblue,draw=histblue!70!black,line width=0.4pt] (%g,0) rectangle (%g,%g);' % (a, b, f))
    for a, b, f in bars:
        o.append(r'\node[above=1pt] at (%g,%g) {%d};' % ((a + b) / 2, f, f))
    o.append(r'\draw[-{Stealth[length=2.2mm]},line width=0.7pt,color=histblue!60!black] (%g,0)--(%g,%g);' % (x0, x0, ymax + 3.2))
    o.append(r'\draw[-{Stealth[length=2.2mm]},line width=0.7pt,color=histblue!60!black] (%g,0)--(%g,0);' % (x0, xe))
    for y in range(0, ymax + 1, ystep):
        o.append(r'\node[left=2pt] at (%g,%g) {$%d$};' % (x0, y, y))
    xs = [bars[0][0]] + [b for _, b, _ in bars]
    for v in xs:
        o.append(r'\node[below=2pt] at (%g,0) {$%s$};' % (v, _fmt(v)))
    if ylabel: o.append(r'\node[anchor=south west] at (%g,%g) {%s};' % (x0 - 3.2, ymax + 3.6, ylabel))
    if xlabel: o.append(r'\node[anchor=north west] at (%g,%g) {%s};' % (xe - 6.5, -2.6, xlabel))
    if title: o.append(r'\node[anchor=south,font=\bfseries] at (%g,%g) {%s};' % ((a0 + a1) / 2 + 2, ymax + 3.6, title))
    o.append(r'\end{tikzpicture}')
    t = Tikz('\n'.join(o)); t.issues = iss
    return t


def bars_src(cats, series, n=None, title='', ylabel='', xlabel='', ymax=10, ystep=1, ylabel_step=None,
             style='excel', bar_w=0.32, slot=2.2, yu=0.42, grid_color='gray!35', legend=None, title_bold=False):
    """[2026-10-21, 2B] BIỂU ĐỒ CỘT theo hạng mục (Word/Excel chart, hoặc cột kép hai trường A/B kiểu SGK).

    cats   : nhãn dưới mỗi nhóm cột (LaTeX), vd. ['[150;155)', ...]
    series : [dict(name='Học sinh trường A', values=[4,5,3,4,2], color='D7E4A1'), ...] (1 hoặc nhiều dãy)
    n      : cỡ mẫu từng dãy (số hoặc list) lấy từ đề/lời giải -> máy kiểm tổng
    style  : 'excel' = lưới ngang, không mũi tên, cột tách rời (bar_w = bề rộng cột / slot);
             'sgk'   = trục có mũi tên, các cột LIỀN nhau (cột kép), chú thích ô màu (legend='ne').
    Chiều cao cột LUÔN lấy từ values; không thêm số trên cột (giữ như hình gốc).
    """
    iss = []
    k = len(cats); ns = n if isinstance(n, (list, tuple)) else [n] * len(series)
    for si, se in enumerate(series):
        v = se['values']
        if len(v) != k: iss.append(issue('LỖI', 'len', 'dãy %d có %d giá trị, %d nhóm' % (si + 1, len(v), k)))
        for j, f in enumerate(v):
            if f < 0 or f > ymax: iss.append(issue('LỖI', 'bar_over', 'dãy %d nhóm %d: %s ngoài [0;%s]' % (si + 1, j + 1, f, ymax)))
        if ns[si] is not None:
            t = sum(v)
            iss.append(issue('LỖI' if t != ns[si] else 'GHI CHÚ', 'sum_n', '%s: tổng %s %s n = %s' % (se.get('name') or 'dãy %d' % (si + 1), t, '≠' if t != ns[si] else '=', ns[si])))
    m = len(series); ylabel_step = ylabel_step or ystep
    o = [r'\begin{tikzpicture}[x=1cm,y=%.3fcm,font=\small]' % yu]
    for si, se in enumerate(series):
        o.append(r'\definecolor{bar%s}{HTML}{%s}' % ('abcdefgh'[si], se.get('color', '4472C4')))
    W = k * slot
    if style == 'excel':
        y = 0
        while y <= ymax + 1e-9:
            o.append(r'\draw[%s,line width=0.5pt] (0,%g)--(%g,%g);' % (grid_color, y, W, y))
            if abs(y / ylabel_step - round(y / ylabel_step)) < 1e-9: o.append(r'\node[left=3pt] at (0,%g) {%g};' % (y, y))
            y += ystep
        o.append(r'\draw[gray!60,line width=0.6pt] (0,0)--(%g,0);' % W)
        bw = slot * bar_w / m
        for j in range(k):
            cx = (j + 0.5) * slot
            for si, se in enumerate(series):
                x0 = cx - m * bw / 2 + si * bw
                o.append(r'\fill[bar%s] (%g,0) rectangle (%g,%g);' % ('abcdefgh'[si], x0, x0 + bw, se['values'][j]))
            o.append(r'\node[below=4pt] at (%g,0) {%s};' % (cx, cats[j]))
        if ylabel: o.append(r'\node[rotate=90,anchor=south] at (-0.75,%g) {%s};' % (ymax * 0.82, ylabel))
        if xlabel: o.append(r'\node[anchor=north] at (%g,%g) {%s};' % (W / 2, -1.0 / yu, xlabel))
        if title: o.append(r'\node[anchor=south,font=\large%s] at (%g,%g) {%s};' % (r'\bfseries' if title_bold else '', W / 2, ymax + 0.6, title))
    else:   # 'sgk': cột liền nhau, trục mũi tên
        bw = slot / m
        y = ystep
        while y <= ymax + 1e-9:
            o.append(r'\draw[%s,line width=0.6pt] (0,%g)--(%g,%g);' % (grid_color, y, W + 0.3, y)); y += ystep
        for j in range(k):
            for si, se in enumerate(series):
                x0 = j * slot + si * bw
                o.append(r'\filldraw[fill=bar%s,draw=black,line width=0.6pt] (%g,0) rectangle (%g,%g);' % ('abcdefgh'[si], x0, x0 + bw, se['values'][j]))
            o.append(r'\node[below=3pt] at (%g,0) {%s};' % ((j + 0.5) * slot, cats[j]))
        o.append(r'\draw[-{Stealth[length=2.4mm]},line width=0.7pt] (0,0)--(0,%g);' % (ymax + 0.9))
        o.append(r'\draw[-{Stealth[length=2.4mm]},line width=0.7pt] (0,0)--(%g,0);' % (W + 0.9))
        y = 0
        while y <= ymax + 1e-9:
            o.append(r'\draw[line width=0.6pt] (-0.08,%g)--(0,%g); \node[left=3pt] at (0,%g) {%g};' % (y, y, y, y)); y += ystep
        if ylabel: o.append(r'\node[anchor=south west] at (-1.1,%g) {%s};' % (ymax + 0.75, ylabel))
        if xlabel: o.append(r'\node[anchor=west] at (%g,-0.35) {%s};' % (W + 1.0, xlabel))
        if title: o.append(r'\node[anchor=south,font=\bfseries] at (%g,%g) {%s};' % (W / 2 + 0.5, ymax + 1.6, title))
        if legend:
            lx, ly = W - 3.6, ymax - 1.0
            for si, se in enumerate(series):
                yy = ly - si * 1.4
                o.append(r'\filldraw[fill=bar%s,draw=black,line width=0.5pt] (%g,%g) rectangle (%g,%g);' % ('abcdefgh'[si], lx, yy - 0.25, lx + 0.45, yy + 0.25 * 0 + 0.45))
                o.append(r'\node[anchor=west,fill=white,inner sep=1pt] at (%g,%g) {%s};' % (lx + 0.55, yy + 0.1, se['name']))
    o.append(r'\end{tikzpicture}')
    t = Tikz('\n'.join(o)); t.issues = iss
    return t


def _cli():
    import sys, runpy, pathlib, subprocess, tempfile, shutil
    spec, out = sys.argv[1], pathlib.Path(sys.argv[2])
    H = runpy.run_path(spec)['HISTS']; bad = 0; parts = []
    for fig, kw in H.items():
        t = hist_src(**kw)
        for i in t.issues:
            print('%s: %s %s %s' % (fig, i['level'], i['code'], i['msg'])); bad += i['level'] == 'LỖI'
        parts.append('%% ' + fig + '\n{\\centering ' + str(t) + '\\par}\n')
    if bad: raise SystemExit('%d LỖI — sửa số liệu rồi chạy lại' % bad)
    tex = ('\\documentclass[12pt,a4paper]{article}\n\\usepackage[margin=1.5cm]{geometry}\\usepackage{fontspec}\n'
           '\\IfFontExistsTF{Times New Roman}{\\setmainfont{Times New Roman}}{\\setmainfont{Liberation Serif}}\n'
           '\\usepackage{amsmath,tikz}\\usetikzlibrary{arrows.meta}\n\\begin{document}\n' + '\n\\bigskip\n'.join(parts) + '\\end{document}\n')
    out.write_text(tex, encoding='utf8')
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'x.tex').write_text(tex, encoding='utf8')
    r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 'x.tex'], cwd=d, capture_output=True, text=True)
    if r.returncode: raise SystemExit('xelatex lỗi:\n' + r.stdout[-1500:])
    shutil.move(str(d / 'x.pdf'), str(out.with_suffix('.pdf'))); shutil.rmtree(d, ignore_errors=True)
    print('ghi', out, 'và', out.with_suffix('.pdf'))


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    _cli()
