#!/usr/bin/env python3
r"""hienthi.py — [18a] công thức đứng RIÊNG một dòng, căn giữa -> công thức hiển thị thật của LaTeX (SKILL mục 8).

  {\centering \(X\).\par}                ->  \[X.\]
  nhiều dòng như vậy liền nhau           ->  \begin{align*} … \end{align*}, thẳng hàng tại dấu quan hệ đầu tiên của mỗi dòng

pack.py tự gọi trên BẢN GIAO (zip + main.pdf); main.tex trong thư mục làm việc giữ dạng \(…\) vì các bước kiểm (eqcheck, pacheck,
lint, dấu phẩy thập phân…) đọc dạng đó. Công cụ đọc gói đã giao gọi `ve_dong` để đưa về dạng \(…\) trước khi đọc.
Gói cũ: `python3 pack.py GOI/` (đóng gói lại là xong). Chỉ có main.tex:
  python3 hienthi.py main.tex [--thu] [--ra F.tex]     # --thu: chỉ báo, không ghi; mặc định ghi tại chỗ

CHỈ đổi khi chắc: cả dòng là MỘT công thức (có thể kèm dấu . , ; :), nằm ngoài bảng/danh sách/hình, và vừa bề rộng dòng (đo bằng
xelatex với preamble của chính file; không đo được -> không đổi gì). Công thức dài hơn dòng giữ dạng cũ vì \[…\] không tự xuống hàng.
Sau khi đổi, máy đưa ngược về dạng cũ và so: khác -> LỖI, không ghi. Danh sách chỗ gộp align* in ra để người dùng duyệt.
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile

_F = re.compile(r'^\{\\centering\s*(?:\\q?quad(?![A-Za-z])|~|\s)*\\\(((?:(?!\\[()]).)+)\\\)(?:~|\s)*([.,;:]?)(?:\\q?quad(?![A-Za-z])|~|\s)*\\par\}\s*$')
_TOK = re.compile(r'\\left(?![A-Za-z])\s*(?:\\[A-Za-z]+|\\.|.)|\\right(?![A-Za-z])\s*(?:\\[A-Za-z]+|\\.|.)|\\begin\{[^}]*\}|\\end\{[^}]*\}|\\[A-Za-z]+|\\.|.', re.S)
_REL = set(r'= < > \le \leq \leqslant \ge \geq \geqslant \ne \neq \not \approx \simeq \sim \equiv \cong \Leftrightarrow \Rightarrow \Leftarrow '
           r'\iff \implies \in \notin \subset \subseteq \supset \parallel \perp \to \rightarrow \mapsto'.split())
_ENV_OK = {'document', 'ex', 'lythuyet', 'loigiai', 'mdbkhung'}   # môi trường khác (tabular, itemize, minipage, tikzpicture…) -> giữ dạng cũ
_DUOI = re.compile(r'(?<!\\)([.,;:])\s*$')
LE_KHUNG = 14   # pt: lề trong của mdbkhung
COT = 4         # pt: dự phòng khi so với bề rộng dòng
CUM_TOI_DA = 6  # số dòng mỗi align*: align* không ngắt trang, cụm dài hơn chia thành nhiều align* (không bị cắt ở cuối trang)
_KY_HIEU_CHONG = {r'\overset', r'\underset', r'\stackrel', r'\xrightarrow', r'\xleftarrow', r'\mathrel', r'\mathbin', r'\mathop'}   # tham số của lệnh: không chen & vào


def _ngat_hang(x):
    r"""có `\\` ngoài mọi ngoặc/môi trường -> \[…\] làm mất chỗ xuống hàng: không đổi"""
    d = 0
    for m in _TOK.finditer(x):
        k = m.group(0)
        if k.startswith('\\begin{') or k == '{': d += 1
        elif k.startswith('\\end{') or k == '}': d = max(0, d - 1)
        elif k in ('\\\\', '&') and d == 0: return True
    return False


def _le(x):
    """kết thúc bằng `\\ ` (khoảng cách) -> bỏ dấu cách sẽ hỏng lệnh: không đổi"""
    s = x.rstrip(); return (len(s) - len(s.rstrip('\\'))) % 2 == 1


def moc(x):
    """vị trí dấu quan hệ đầu tiên ở ngoài mọi ngoặc / \\left…\\right / môi trường; None nếu không có"""
    d = 0
    for m in _TOK.finditer(x):
        k = m.group(0)
        if d == 0 and k in _KY_HIEU_CHONG: return None
        if re.match(r'\\left(?![A-Za-z])|\\begin\{', k): d += 1
        elif re.match(r'\\right(?![A-Za-z])|\\end\{', k): d = max(0, d - 1)
        elif k in '([{': d += 1
        elif k in ')]}': d = max(0, d - 1)
        elif d == 0 and k in _REL: return m.start()
    return None


def _tach_dau(x):
    """X. -> (X, '.'); không đụng `\\right.` / `\\left.` và khoảng cách `\\,` `\\;`"""
    x = x.strip(); m = _DUOI.search(x)
    if not m or re.search(r'\\(?:left|right)\s*[.,;:]$', x): return x, ''
    return x[:m.start()].rstrip(), m.group(1)


def _chuan(t):
    """dạng so sánh: bỏ dòng trống; dòng chỉ có một công thức căn giữa -> một cách viết"""
    out = []
    for l in t.split('\n'):
        if not l.strip(): continue
        m = _F.match(l)
        if m:
            x, p = _tach_dau(m.group(1)); l = '{\\centering \\(%s\\)%s\\par}' % (x, m.group(2) or p)
        out.append(l.rstrip())
    return '\n'.join(out)


def _hang_may_ghi(hs):
    """các hàng của một align* đúng kiểu công cụ này ghi? (mỗi hàng một công thức trọn vẹn, đúng một dấu &, không \nonumber/\tag/\\[4pt])"""
    for n, h in enumerate(hs):
        x = re.sub(r' \\\\$', '', h)
        if (x != h) != (n < len(hs) - 1) or re.search(r'\\(?:nonumber|notag|tag|intertext|label)\b', x): return False
        k = moc_va(x)
        if k is None or _ngat_hang(x[:k] + x[k + 1:]): return False
        if len(re.findall(r'\\begin\{', x)) != len(re.findall(r'\\end\{', x)) or len(re.findall(r'(?<!\\)\{', x)) != len(re.findall(r'(?<!\\)\}', x)): return False
    return bool(hs)


def ve_dong(t, dong=None):
    r"""ngược lại: \[X\] / align* DO CÔNG CỤ NÀY GHI (mỗi công thức một dòng) -> {\centering \(X\)\par}; align* viết tay khác kiểu -> giữ nguyên.
    dong: list rỗng -> được điền số dòng gốc (1-based) của từng dòng kết quả (để công cụ kiểm báo đúng dòng của file)"""
    L = t.split('\n'); so = []; out = []
    def ghi(l, i): out.append(l); so.append(i + 1)
    def them(x, i):
        x, p = _tach_dau(x)
        if out and out[-1].strip(): ghi('', i)
        ghi('{\\centering \\(%s\\)%s\\par}' % (x, p), i); ghi('', i)
    i = 0
    while i < len(L):
        l = L[i]
        if l == '\\begin{align*}' and '\\end{align*}' in L[i:]:
            e = L.index('\\end{align*}', i); hs = L[i + 1:e]
            if _hang_may_ghi(hs):
                for n, h in enumerate(hs):
                    x = re.sub(r' \\\\$', '', h); k = moc_va(x); them(x[:k] + x[k + 1:], i + 1 + n)
            else:
                for n in range(i, e + 1): ghi(L[n], n)
            i = e + 1; continue
        m = re.fullmatch(r'\\\[((?:(?!\\\]).)+)\\\]', l)
        if m and not _ngat_hang(m.group(1)): them(m.group(1), i)
        elif l.strip() or not out or out[-1].strip() or (i and not L[i - 1].strip()): ghi(l, i)
        i += 1
    if dong is not None: dong[:] = so
    return '\n'.join(out)


def moc_va(x):
    """vị trí dấu & thẳng hàng (ngoài mọi ngoặc/môi trường)"""
    d = 0
    for m in _TOK.finditer(x):
        k = m.group(0)
        if k.startswith('\\begin{') or k == '{': d += 1
        elif k.startswith('\\end{') or k == '}': d = max(0, d - 1)
        elif k == '&' and d == 0: return m.start()
    return None


def _do(t, ds, goi=None):
    """(bề rộng dòng, [bề rộng pt | None]) đo bằng xelatex với preamble của file; công thức gây lỗi -> None (chỉ công thức đó giữ dạng cũ); không chạy được -> None"""
    if '\\begin{document}' not in t: return None
    td = pathlib.Path(tempfile.mkdtemp(prefix='hienthi_'))
    try:
        shutil.copy(pathlib.Path(__file__).resolve().parent / 'mathdb.sty', td / 'mathdb.sty')
        pre = t[:t.index('\\begin{document}')].replace('{lib/mathdb}', '{mathdb}')
        b = ['\\begin{document}', '\\typeout{HTLW \\the\\linewidth}']
        for k, x in enumerate(ds): b += ['\\typeout{HTB %d}' % k, '\\setbox0=\\hbox{$\\displaystyle %s$}' % x, '\\typeout{HTW %d \\the\\wd0}' % k]
        (td / 'do.tex').write_text(pre + '\n'.join(b) + '\n\\end{document}\n', encoding='utf-8')
        env = {**os.environ, 'TEXINPUTS': os.pathsep.join(['.', str(pathlib.Path(goi).resolve()) if goi else '.', os.environ.get('TEXINPUTS', '')])}
        subprocess.run(['xelatex', '-interaction=nonstopmode', '-no-pdf', 'do.tex'], cwd=td, env=env, capture_output=True, timeout=180)
        log = (td / 'do.log').read_text(encoding='utf-8', errors='replace')
    except (OSError, subprocess.SubprocessError): return None
    finally: shutil.rmtree(td, ignore_errors=True)
    lw = re.search(r'HTLW ([\d.]+)pt', log)
    if not lw: return None
    w = {int(m.group(1)): float(m.group(3)) for m in re.finditer(r'^HTB (\d+)$(.*?)^HTW \1 (-?[\d.]+)pt', log, re.S | re.M) if '\n!' not in m.group(2)}
    return float(lw.group(1)), [w.get(k) for k in range(len(ds))]


def chuyen(t, do=_do, goi=None):
    """-> (main.tex mới, {'rieng': số \\[…\\], 'gop': [[công thức…]…], 'dai': số giữ dạng cũ vì dài hơn dòng / không đo được, 'loi': str|None})"""
    kq = {'rieng': 0, 'gop': [], 'dai': 0, 'loi': None}
    L = t.split('\n'); env = []; ung = {}
    for i, l in enumerate(L):
        if l.startswith('%'): continue
        m = _F.match(l)
        if m and not (set(env) - _ENV_OK) and not _le(m.group(1)) and not _ngat_hang(m.group(1)):
            ung[i] = (m.group(1).strip(), m.group(2), 'mdbkhung' in env); continue
        for a, e in re.findall(r'\\(begin|end)\{([^}]*)\}', l):
            if a == 'begin': env.append(e)
            elif e in env: del env[len(env) - 1 - env[::-1].index(e)]
    if not ung: return t, kq
    ds = []
    for x, p, _ in ung.values():
        k = moc(x) or 0; ds += [x + p, (x[:k] + '{}') if k else '{}', '{}' + x[k:] + p]
    w = do(t, ds, goi)
    if w is None: kq['loi'] = 'không đo được bề rộng công thức (xelatex) -> giữ dạng cũ'; return t, kq
    lw, w = w; cum = []; truoc = None
    for n, (i, (x, p, khung)) in enumerate(ung.items()):
        han = lw - COT - (LE_KHUNG if khung else 0)
        if w[3 * n] is None or w[3 * n] > han: kq['dai'] += 1; truoc = None; continue
        it = {'i': i, 'x': x, 'p': p, 'k': moc(x) if None not in w[3 * n:3 * n + 3] else None, 'tr': w[3 * n + 1], 'ph': w[3 * n + 2]}
        g = cum[-1] if cum else None
        if (g and len(g) < CUM_TOI_DA and truoc is not None and not any(s.strip() for s in L[truoc + 1:i]) and it['k'] is not None and g[-1]['k'] is not None
                and max(q['tr'] for q in g + [it]) + max(q['ph'] for q in g + [it]) <= han):
            g.append(it)
        else: cum.append([it])
        truoc = i
    thay = {}; bo = set()
    for g in cum:
        if len(g) == 1: thay[g[0]['i']] = ['\\[%s%s\\]' % (g[0]['x'], g[0]['p'])]; kq['rieng'] += 1
        else:
            thay[g[0]['i']] = ['\\begin{align*}'] + [q['x'][:q['k']] + '&' + q['x'][q['k']:] + q['p'] + (' \\\\' if q is not g[-1] else '') for q in g] + ['\\end{align*}']
            bo |= set(range(g[0]['i'] + 1, g[-1]['i'] + 1)); kq['gop'].append([q['x'] for q in g])
    out = []
    for i, l in enumerate(L):
        if i in bo: continue
        if i in thay:
            j = len(out)
            while j and not out[j - 1].strip(): j -= 1
            tr = out[j - 1] if j else ''   # dòng trống trước công thức: bỏ khi đứng sau đoạn chữ / công thức hiển thị (không chen thêm một dòng rỗng)
            if tr in ('\\end{align*}',) or tr.endswith('\\]') or (tr and not tr.startswith(('%', '{', '\\begin', '\\end', '\\mdtab', '\\input', '\\choice', '\\includegraphics')) and not tr.endswith('\\par}')): del out[j:]
            out += thay[i]
        else: out.append(l)
    moi = '\n'.join(out)
    if _chuan(ve_dong(moi)) != _chuan(ve_dong(t)): return t, {'rieng': 0, 'gop': [], 'dai': kq['dai'], 'loi': 'đưa ngược về dạng cũ không khớp -> giữ dạng cũ'}
    return moi, kq


def tom_tat(kq):
    return '%d công thức riêng dòng -> \\[…\\], %d cụm -> align*, %d giữ dạng cũ (dài hơn dòng / không đo được)%s' % (
        kq['rieng'], len(kq['gop']), kq['dai'], ('; LỖI: ' + kq['loi']) if kq['loi'] else '')


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('tex'); ap.add_argument('--thu', action='store_true'); ap.add_argument('--ra'); a = ap.parse_args()
    p = pathlib.Path(a.tex); moi, kq = chuyen(p.read_text(encoding='utf-8'), goi=p.parent)
    print('hienthi:', tom_tat(kq))
    for n, g in enumerate(kq['gop'], 1): print('  cụm %d (xem có đúng là một chuỗi không):' % n); print('\n'.join('    ' + x[:160] for x in g))
    if kq['loi']: print('MODEL_CAN_LAM: cài xelatex / sửa lỗi biên dịch preamble rồi chạy lại'); sys.exit(1)
    if not a.thu: pathlib.Path(a.ra or p).write_text(moi, encoding='utf-8')
