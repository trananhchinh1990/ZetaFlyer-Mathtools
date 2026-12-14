#!/usr/bin/env python3
"""tabnorm.py — CHUẨN HOÁ HIỂN THỊ mọi bảng (tabular/longtable) trong main.tex  [2026-10-24]
KHÔNG đổi nội dung ô (chỉ bố cục). Một kiểu bảng duy nhất, đọc kiểu từ mathdb.sty (\\mdtabbegin/\\mdtabend):
  căn giữa trang · cột vừa nội dung (không p{..\\linewidth} theo % ảnh gốc) · giãn dòng 1,35 · đệm cột 6pt · cách chữ trên/dưới đều.
  Ô "chồng" (nhiều đoạn trong 1 ô, do Word gộp ô) → tách thành các dòng thật, thẳng hàng với cột khác.
  Cột đầu căn trái nếu là chữ, căn giữa nếu toàn số/khoảng. Bảng không viền (dữ liệu thô) giữ không viền, mọi cột căn giữa.
  Bảng có \\multicolumn/\\multirow/\\cline hoặc lồng nhau: BỎ QUA (giữ nguyên), in cảnh báo.
Chạy lại nhiều lần an toàn (idempotent).
Dùng:  python3 tabnorm.py IN.tex [OUT.tex]      (thiếu OUT = ghi đè IN)
       từ code: tabnorm.normalize(text) -> (text_mới, số_bảng_đã_chuẩn_hoá, [dòng_bỏ_qua])"""
import re, sys

def split_top(s, sep):
    """Tách theo sep (&, \\\\, \\par) ở độ sâu 0. [10e] Không tách TRONG công thức \\(…\\) / \\[…\\] hay trong môi trường
    \\begin…\\end (hệ \\begin{array} có \\\\ và & trong ô bảng: L11_LT "giới hạn đặc biệt" bị cắt đôi hàng -> 29 lỗi biên dịch)."""
    out, d, i, cur, mth, env = [], 0, 0, '', 0, 0
    while i < len(s):
        c = s[i]
        if c == '\\' and s[i:i+2] in ('\\{', '\\}', '\\&'):
            cur += s[i:i+2]; i += 2; continue
        if c == '\\' and s[i:i+2] in ('\\(', '\\[', '\\)', '\\]'):
            mth += 1 if s[i+1] in '([' else -1; cur += s[i:i+2]; i += 2; continue
        if c == '\\' and (s.startswith('\\begin{', i) or s.startswith('\\end{', i)):
            env += 1 if s[i+1] == 'b' else -1
        if c == '{': d += 1
        elif c == '}': d -= 1
        if d == 0 and mth <= 0 and env <= 0 and s.startswith(sep, i):
            out.append(cur); cur = ''; i += len(sep); continue
        cur += c; i += 1
    out.append(cur); return out

def parts(cell):
    """gỡ {\\centering ...\\par}; tách các đoạn xếp chồng trong 1 ô."""
    res = []
    for p in split_top(cell.strip(), '\\par'):
        p = p.strip()
        while p.startswith('{') and p.endswith('}') and len(split_top(p[1:-1], '\\par')) >= 1 and p[1:-1].count('{') == p[1:-1].count('}'):
            p = p[1:-1].strip()
            p = re.sub(r'^\\centering\s*', '', p)
            p = re.sub(r'\\par\s*$', '', p).strip()
        p = re.sub(r'^\\centering\s*', '', p)
        p = re.sub(r'\\par\s*$', '', p).strip()
        if p: res.append(p)
    return res or ['']

WRAP_CHARS = 60
def _rong(t):
    """[10e] độ rộng ước tính kể cả công thức: bỏ lệnh, ngoặc, dấu \\( \\)."""
    t = re.sub(r'\\[()\[\]]', '', t); t = re.sub(r'\\(?:left|right|text|mathrm|sqrt|frac)\b', '', t)
    t = re.sub(r'\\[A-Za-z]+', 'x', t); return re.sub(r'[{}\s^_]', '', t)
def plain(t):
    t = re.sub(r'\\\(.*?\\\)', 'M', t, flags=re.S)
    t = re.sub(r'\\[a-zA-Z]+\*?|[{}~]', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

def isnum(c):
    return c.strip() == '' or bool(re.fullmatch(r'\\\(.*\\\)', c.strip()))

def build(env_body):
    i = d = 0
    while True:                       # bỏ cột spec (cặp ngoặc đầu, cân bằng)
        c = env_body[i]
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: i += 1; break
        i += 1
    spec0, rest = env_body[:i], env_body[i:]
    borderless = '\\hline' not in rest
    was_box = '\\rule{0pt}{3.4ex}' in rest   # [02d] đã chuẩn hoá thành hộp 1 cột
    rest = re.sub(r'\\hline|\\endhead|\\endfirsthead|\\endfoot|\\endlastfoot', '', rest)
    rest = re.sub(r'\\noalign\{\\vskip[^}]*\}', '', rest); rest = re.sub(r'(?<=\\\\)\[\d+pt\]', '', rest); rest = rest.replace('\\rule{0pt}{3.4ex}', '').replace('\\rule[-1.8ex]{0pt}{0pt}', '')   # [02d] khoảng đệm hộp 1 cột
    grid = []; rows_raw = []
    for r in [r for r in split_top(rest, '\\\\') if r.strip()]:
        cs = [parts(c) for c in split_top(r, '&')]
        rows_raw.append(cs)
        for j in range(max(len(c) for c in cs)):
            grid.append([c[j] if j < len(c) else '' for c in cs])
    n = max(len(r) for r in grid)
    for r in grid: r += [''] * (n - len(r))
    # [14i] cột có ô chữ dài (lời giải/giải thích > WRAP_CHARS ký tự chữ ngoài công thức): cột xuống dòng (tabularx X) rộng đủ trang,
    #   các đoạn trong ô giữ trong ô (\par) — không tách thành hàng mới; cột ngắn vẫn vừa nội dung.
    wrapcols = [j for j in range(n) if any(len(plain(' '.join(rr[j]))) > WRAP_CHARS for rr in rows_raw if j < len(rr))]
    if wrapcols and not borderless:
        # [10e] cột còn lại có ô NHIỀU ĐOẠN mà dài khi tính cả công thức (bảng "biểu thức liên hợp": mỗi ô 4 công thức xếp chồng)
        #   -> cũng là cột X, giữ \par; trước: dồn thành một dòng trong cột c -> tràn lề (Overfull \hbox, L11_LT).
        wrapcols += [j for j in range(n) if j not in wrapcols and any(j < len(rr) and len(rr[j]) >= 2 and len(_rong(' '.join(rr[j]))) > WRAP_CHARS for rr in rows_raw)]
        texty0 = any(rr[0] and not isnum(rr[0][0]) for rr in rows_raw)
        spec = '|' + '|'.join(('>{\\raggedright\\arraybackslash}X' if j in wrapcols else ('l' if (j == 0 and texty0) else 'c')) for j in range(n)) + '|'
        L = ['\\mdtabbegin', '\\begin{tabularx}{\\linewidth}{%s}' % spec, '\\hline']
        for rr in rows_raw:
            cells = [(('\\par '.join(rr[j])) if j in wrapcols else ' '.join(rr[j])) if j < len(rr) else '' for j in range(n)]
            L.append(' & '.join(cells) + ' \\\\ \\hline')
        return '\n'.join(L + ['\\end{tabularx}', '\\mdtabend'])
    texty = any(r[0] and not isnum(r[0]) for r in grid)
    if borderless: spec = '*{%d}{c}' % n
    else:
        v = '|'; spec = v + ('l' if texty else 'c') + v + 'c|' * (n - 1)
    hl = '' if borderless else '\\hline'
    nrows_src = len([r for r in split_top(rest, '\\\\') if r.strip()])
    if n == 1 and not borderless and (nrows_src == 1 or was_box):   # [02d] hộp 1 cột (Word: khung chữ nhật, chữ xếp dòng): chỉ viền ngoài, không kẻ ngang giữa các dòng, đệm trên/dưới
        L = ['\\mdtabbegin', '\\begin{tabular}{|l|}', '\\hline']
        top, bot = '\\rule{0pt}{3.4ex}', '\\rule[-1.8ex]{0pt}{0pt}'   # đệm trên/dưới nằm TRONG ô để viền dọc liền nét
        L += [(top if i == 0 else '') + r[0] + (bot if i == len(grid) - 1 else '') + (' \\\\[7pt]' if i < len(grid) - 1 else ' \\\\') for i, r in enumerate(grid)]
        return '\n'.join(L + ['\\hline', '\\end{tabular}', '\\mdtabend'])
    L = ['\\mdtabbegin', '\\begin{tabular}{%s}' % spec] + ([hl] if hl else [])
    L += [' & '.join(r) + ' \\\\ ' + hl for r in grid]
    return '\n'.join(L + ['\\end{tabular}', '\\mdtabend'])

PAT = re.compile(r'(?:\{\\centering\s*\\renewcommand\{\\arraystretch\}\{[\d.]+\}%\s*\n|\\noindent)?'
                 r'\\begin\{(tabular|longtable)\}(.*?)\\end\{\1\}(?:\\par\})?', re.S)

BOX = re.compile(r'(?:\\begingroup\\setlength\{\\extrarowheight\}\{[\d.]+pt\}\\renewcommand\{\\arraystretch\}\{[\d.]+\})?'
                 r'\\begin\{tabular\}\{\|p\{\\dimexpr 1\.0+\\linewidth[^{}]*\}\|\}\s*\\hline\s*(.*?)\s*\\\\\s*\\hline\s*\\end\{tabular\}(?:\\endgroup)?', re.S)

BOX_HEAD = re.compile(r'(?:\\begingroup\\setlength\{\\extrarowheight\}\{[\d.]+pt\}\\renewcommand\{\\arraystretch\}\{[\d.]+\})?'
                      r'\\begin\{tabular\}\{\|p\{\\dimexpr 1\.0+\\linewidth[^{}]*\}\|\}\s*\\hline\s*')
TAB_TOK = re.compile(r'\\(begin|end)\{tabular\}')

def _top_split(s):
    """[25b] tách hàng `\\\\ \\hline` chỉ ở độ sâu 0 (bảng con lồng trong khung giữ nguyên)."""
    out, d, last = [], 0, 0
    for m in re.finditer(r'\\(begin|end)\{tabular\}|\s*\\\\\s*\\hline\s*', s):
        g = m.group(0)
        if g.startswith('\\begin'): d += 1
        elif g.startswith('\\end'): d -= 1
        elif d == 0: out.append(s[last:m.start()]); last = m.end()
    out.append(s[last:]); return out

def boxes(t):
    """[22e] Khung 1 ô rộng hết dòng (Word: bảng 1 cột làm khung "Phương pháp") -> \\begin{mdbkhung}[tiêu đề].
    Ô p{} của tabular KHÔNG ngắt trang được: khung cao hơn trang bị cắt mất nội dung (L12_C5_1_1 LT06, 207pt).
    Hàng đầu chỉ là một dòng in đậm -> thành tiêu đề khung; còn lại là thân khung (\\par -> xuống dòng).
    [25b] Tìm \\end{tabular} khớp theo độ sâu: khung chứa bảng con (L12_C5_3_3 LT01) không bị cắt ở \\end của bảng con."""
    n, out, pos = 0, [], 0
    while True:
        m = BOX_HEAD.search(t, pos)
        if not m: break
        d, end = 1, None
        for k in TAB_TOK.finditer(t, m.end()):
            d += 1 if k.group(1) == 'begin' else -1
            if d == 0: end = k; break
        if end is None: break
        inner = t[m.end():end.start()]
        tail = re.search(r'\s*\\\\\s*\\hline\s*$', inner)
        if not tail: out.append(t[pos:end.end()]); pos = end.end(); continue
        body_src = inner[:tail.start()]
        stop = end.end()
        g = re.match(r'\\endgroup', t[stop:])
        if g and m.group(0).startswith('\\begingroup'): stop += g.end()
        rows = _top_split(body_src)
        title = None
        if len(rows) >= 2:
            h = re.fullmatch(r'\{?\\centering\s*\\textbf\{([^{}]*)\}\\par\}?|\\textbf\{([^{}]*)\}', rows[0].strip())
            if h: title = h.group(1) or h.group(2); rows = rows[1:]
        body = '\n\n\\hrule\n\n'.join(r.strip().replace('\\par ', '\\par\n') for r in rows)
        n += 1
        out.append(t[pos:m.start()] + '\\begin{mdbkhung}' + ('[%s]' % title if title else '') + '\n' + body + '\n\\end{mdbkhung}')
        pos = stop
    out.append(t[pos:])
    return ''.join(out), n

_TSTART = re.compile(r'(?:\{\\centering\s*\\renewcommand\{\\arraystretch\}\{[\d.]+\}%\s*\n|\\noindent)?\\begin\{(tabular|longtable)\}')
class _M:
    def __init__(s, t, a, b, body): s.t, s.a, s.b, s.body = t, a, b, body
    def group(s, k=0): return s.t[s.a:s.b] if k == 0 else s.body
    def start(s): return s.a
def _sub_depth(f, t):
    """[10e] như PAT.sub nhưng \\end khớp theo ĐỘ SÂU: bảng bố cục chữ|hình chứa bảng con (L11_LT "Dấu của các giá trị
    lượng giác") không bị bọc \\begingroup…\\endgroup tới \\end của bảng con (trước: 48 lỗi biên dịch khi pack).
    Bảng không lồng: kết quả y hệt PAT.sub."""
    out, pos = [], 0
    while True:
        m = _TSTART.search(t, pos)
        if not m: break
        env = m.group(1); d, e = 1, None
        for k in re.finditer(r'\\(begin|end)\{%s\}' % env, t[m.end():]):
            d += 1 if k.group(1) == 'begin' else -1
            if d == 0: e = k; break
        if e is None: break
        b0 = m.end() + e.start(); b = m.end() + e.end()
        if t.startswith('\\par}', b): b += 5
        out.append(t[pos:m.start()]); out.append(f(_M(t, m.start(), b, t[m.end():b0]))); pos = b
    out.append(t[pos:])
    return ''.join(out)

def normalize(t):
    t, nbox = boxes(t)
    t = re.sub(r'\\mdtabbegin(?:\\small|\\footnotesize)?\s*\n(\\begin\{(tabular|longtable)\}.*?\\end\{\2\})\s*\n\\mdtabend', r'\1', t, flags=re.S)  # idempotent ([10e] + cỡ chữ, longtable giữ nguyên)
    cnt, skipped = 0, []
    def f(m):
        nonlocal cnt
        body = m.group(2)
        if re.search(r'\\input\{fig/|\\includegraphics', body):   # [02c] bảng bố cục chữ | hình (Word): giữ cột p{..} và \\par như nguồn
            g = re.sub(r'(?<!\\raisebox\{-\\height\}\{)(\\input\{fig/[^}]+\}|\\includegraphics(?:\[[^\]]*\])?\{[^}]+\})', r'\\raisebox{-\\height}{\1}', m.group(0))   # hình đứng đầu ô, chữ cạnh bên bắt đầu từ mép trên như Word
            if LW:   # [10e] ảnh rộng hơn ô (cỡ in Word > cột p{}) -> tràn lề phải: giới hạn ảnh bằng bề rộng ô (\linewidth trong ô = rộng cột)
                rong = _anh_rong(body, LW)
                #   khóa `max width` (adjustbox [export], preamble main.tex): giữ nguyên `width=Npt` cho imgprint/figflow dò cỡ in
                g = re.sub(r'\\includegraphics\[width=([\d.]+)pt(?![^\]]*max width)([^\]]*\]\{[^}]+\})', lambda k: k.group(0) if k.group(2).rsplit('{', 1)[1] not in rong else '\\includegraphics[width=%spt,max width=\\linewidth%s' % (k.group(1), k.group(2)), g)
                # ảnh lớn đi liền công thức (không có chỗ ngắt): công thức xuống dòng dưới ảnh, như khi ô đủ hẹp
                g = re.sub(r'(\\raisebox\{-\\height\}\{\\includegraphics\[width=([\d.]+)pt[^\]]*\]\{[^}]+\}\})(?=\\\()', lambda k: k.group(1) + ('\\par ' if float(k.group(2)) >= 100 else ''), g)
            if '\\hline' in body and 'extrarowheight' not in t[max(0, m.start() - 80):m.start()]:   # [02d] bảng có viền: đệm trên/dưới để chữ không sát đường kẻ
                g = '\\begingroup\\setlength{\\extrarowheight}{4pt}\\renewcommand{\\arraystretch}{1.3}' + g + '\\endgroup'
                if DO:   # [10e] kiểm sau: công thức trong ô rộng hơn cột -> thu nhỏ chữ bảng này
                    bo.append(g); return '\x00MDBBO%d\x00' % (len(bo) - 1)
            return g
        if re.search(r'\\multicolumn|\\multirow|\\cline|\\begin\{tabular\}', body):
            skipped.append(t.count('\n', 0, m.start()) + 1); return m.group(0)
        cnt += 1; g = build(body)
        if DO and re.match(r'\\mdtabbegin\n\\begin\{tabular\}', g) and 'p{' in m.group(1):   # [10e] đo sau (bảng thu về cột c/l có thể rộng hơn dòng)
            ung.append((g, '\\mdtabbegin\n' + m.group(0).strip() + '\n\\mdtabend', t.count('\n', 0, m.start()) + 1))
            return '\x00MDBTAB%d\x00' % (len(ung) - 1)
        return g
    ung, bo = [], []
    LW = _linewidth(t)
    DO = LW and '\\documentclass' in t   # [10e] đo bằng xelatex chỉ cho main.tex đầy đủ (đoạn kiểm thử: không)
    out = _sub_depth(f, t)
    if ung:   # [10e] bảng chuẩn hoá rộng hơn dòng -> giữ bảng Word (cột p{} theo tỉ lệ, chữ xuống dòng trong ô); đo bằng xelatex
        rong = _do_rong(t, [g for g, _, _ in ung])
        tran = [k for k, w in enumerate(rong) if w is not None and w > LW + 2]
        co, con = {}, list(tran)
        for cu, moi in (('', '\\small'), ('\\small', '\\footnotesize')):   # bảng Word vẫn có công thức rộng hơn cột (tràn TRONG ô) -> thu nhỏ chữ riêng bảng đó
            if not con: break
            x = _tran_trong_o(t, [_ve_tabular(ung[k][1]) for k in con], cu)
            con = [k for k, v in zip(con, x) if v]
            for k in con: co[k] = moi
        out = re.sub(r'\x00MDBTAB(\d+)\x00', lambda k: (ung[int(k.group(1))][1].replace('\\mdtabbegin\n', '\\mdtabbegin' + co.get(int(k.group(1)), '') + '\n', 1)) if int(k.group(1)) in tran else ung[int(k.group(1))][0], out)
        if tran: print('4c. tabnorm: %d bảng rộng hơn dòng -> giữ cột p{} của Word (dòng %s)%s' % (len(tran), [ung[k][2] for k in tran], ('; thu nhỏ chữ: %s' % {ung[k][2]: v for k, v in co.items()}) if co else ''))
    if bo:   # [10e] bảng bố cục chữ|hình: công thức/chữ không ngắt được rộng hơn cột -> \\small, rồi \\footnotesize
        cob, con = {}, list(range(len(bo)))
        for cu, moi in (('', '\\small'), ('\\small', '\\footnotesize')):
            if not con: break
            x = _tran_trong_o(t, [_ve_tabular(bo[k]) for k in con], cu)
            con = [k for k, v in zip(con, x) if v]
            for k in con: cob[k] = moi
        _pre = '\\renewcommand{\\arraystretch}{1.3}'
        out = re.sub(r'\x00MDBBO(\d+)\x00', lambda k: bo[int(k.group(1))].replace(_pre, _pre + cob.get(int(k.group(1)), ''), 1), out)
        if cob: print('4c. tabnorm: %d bảng bố cục có công thức rộng hơn cột -> thu nhỏ chữ' % len(cob))
    if LW:   # [10e] ảnh rộng hơn dòng (cỡ in Word > lề trang) -> max width (giữ width=Npt cho imgprint/figflow)
        out = re.sub(r'\\includegraphics\[width=([\d.]+)pt(?![^\]]*max width)', lambda k: k.group(0) + (',max width=\\linewidth' if float(k.group(1)) > LW else ''), out)
    if nbox: print('khung 1 ô -> mdbkhung: %d' % nbox)
    return out, cnt, skipped


def _ve_tabular(g):
    """bảng giữ nguyên (có thể là longtable) -> tabular để đặt trong hộp đo."""
    g = g[g.index('\\begin{'):g.rindex('\\end{')] + '\\end{tabular}'
    g = re.sub(r'\\includegraphics(?:\[[^\]]*\])?\{[^}]*\}|\\input\{fig/[^}]*\}', r'\\rule{0pt}{1pt}', g)   # đo không cần ảnh
    g = re.sub(r'^\\begin\{longtable\}', r'\\begin{tabular}', g)
    return re.sub(r'\\end(?:first)?head|\\endfoot|\\endlastfoot', '', g)


def _tran_trong_o(t, bangs, size):
    """[10e] True nếu bảng có Overfull \\hbox > 2pt khi dựng (công thức rộng hơn cột p{}). Lỗi đo -> False."""
    import shutil, subprocess, tempfile, pathlib
    pre = t[:t.index('\\begin{document}')]
    td = pathlib.Path(tempfile.mkdtemp(prefix='tabtran_'))
    sty = pathlib.Path(__file__).resolve().parent / 'mathdb.sty'
    if sty.exists(): shutil.copy(sty, td / 'mathdb.sty')
    L = (pre + '\\begin{document}\n').split('\n'); vung = []
    for g in bangs:
        a = len(L) + 1
        L += ['\\begingroup\\setlength{\\tabcolsep}{6pt}\\renewcommand{\\arraystretch}{1.35}' + size] + g.split('\n') + ['\\endgroup', '']
        vung.append((a, len(L)))
    L.append('\\end{document}')
    (td / 'tr.tex').write_text('\n'.join(L) + '\n', encoding='utf-8')
    try:
        subprocess.run(['xelatex', '-interaction=nonstopmode', '-no-pdf', 'tr.tex'], cwd=td, capture_output=True, timeout=120)
        log = (td / 'tr.log').read_text(encoding='utf-8', errors='replace')
    except (OSError, subprocess.SubprocessError): log = ''
    shutil.rmtree(td, ignore_errors=True)
    over = [(float(v), int(a)) for v, a in re.findall(r'Overfull \\hbox \(([\d.]+)pt too wide\) in (?:paragraph|alignment) at lines (\d+)', log)]
    return [any(v > 2 and lo <= a <= hi for v, a in over) for lo, hi in vung]


def _anh_rong(body, LW):
    """[10e] tên ảnh (kèm `}`) rộng hơn cột p{} chứa nó (cột = F·LW − 2·tabcolsep − 1pt)."""
    i = d = 0
    for i, c in enumerate(body):
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: break
    spec, rest = body[:i + 1], body[i + 1:]
    colw = [float(x) * LW - 13 for x in re.findall(r'p\{\\dimexpr\s*([\d.]+)\\linewidth', spec)]
    out = set()
    for r in split_top(rest, '\\\\'):
        for j, c in enumerate(split_top(r, '&')):
            if j >= len(colw) or '\\multicolumn' in c: continue
            out |= {f + '}' for w, f in re.findall(r'\\includegraphics\[width=([\d.]+)pt[^\]]*\]\{([^}]+)\}', c) if float(w) > colw[j]}
    return out


def _linewidth(t):
    """[10e] bề rộng dòng (pt) từ geometry của main.tex; đoạn không có preamble (ca kiểm thử) -> None (không đo, không giới hạn ảnh)."""
    if '\\begin{document}' not in t: return None
    m = re.search(r'\\usepackage\[([^\]]*)\]\{geometry\}', t)
    if not m: return None
    d = dict(re.findall(r'(\w+)=([\d.]+)cm', m.group(1)))
    try: return (float(d['paperwidth']) - float(d['left']) - float(d['right'])) * 72.27 / 2.54
    except (KeyError, ValueError): return None


def _do_rong(t, bangs):
    """[10e] đo bề rộng tự nhiên (pt) của từng bảng bằng xelatex với preamble của chính file (lỗi/thiếu xelatex -> None: giữ bản chuẩn hoá)."""
    import shutil, subprocess, tempfile, pathlib
    pre = t[:t.index('\\begin{document}')]
    td = pathlib.Path(tempfile.mkdtemp(prefix='tabdo_'))
    sty = pathlib.Path(__file__).resolve().parent / 'mathdb.sty'
    if sty.exists(): shutil.copy(sty, td / 'mathdb.sty')
    body = ['\\begin{document}']
    for k, g in enumerate(bangs):
        tab = g[g.index('\\begin{tabular}'):g.rindex('\\end{tabular}') + len('\\end{tabular}')]
        body.append('\\begingroup\\setlength{\\tabcolsep}{6pt}\\renewcommand{\\arraystretch}{1.35}\\setbox0=\\hbox{%s}\\typeout{MDBW %d \\the\\wd0}\\endgroup' % (tab, k))
    body.append('\\end{document}')
    (td / 'do.tex').write_text(pre + '\n'.join(body) + '\n', encoding='utf-8')
    try:
        subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-no-pdf', 'do.tex'], cwd=td, capture_output=True, timeout=120)
        log = (td / 'do.log').read_text(encoding='utf-8', errors='replace')
    except (OSError, subprocess.SubprocessError): log = ''
    shutil.rmtree(td, ignore_errors=True)
    w = {int(a): float(b) for a, b in re.findall(r'MDBW (\d+) ([\d.]+)pt', log)}
    return [w.get(k) for k in range(len(bangs))]

if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    src = open(sys.argv[1], encoding='utf8').read()
    out, n, sk = normalize(src)
    open(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1], 'w', encoding='utf8').write(out)
    print('bảng đã chuẩn hoá: %d%s' % (n, ('; BỎ QUA (multicolumn/lồng) ở dòng %s' % sk) if sk else ''))
