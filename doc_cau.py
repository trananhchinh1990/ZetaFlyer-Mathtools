#!/usr/bin/env python3
r"""doc_cau.py — [30c] BỘ ĐỌC CÂU dùng chung: một record MathDB (LaTeX) -> đề, phương án / ý, đáp án, lời giải, mức độ, hình.

  python3 doc_cau.py GOI/main.tex [--id MẪU]      # in JSON từng câu (kiểm nhanh máy hiểu câu thế nào)
  import doc_cau; doc_cau.doc(ma, than, mac_dinh)  # than = nội dung giữa \begin{ex}{ID} và \end{ex}

Luật tách phương án, ý, mức độ lấy từ nhap_mathdb.py (repo ZetaFly-Soan-thao-tai-lieu). Nhãn nhận được:
  phương án  \textbf{A.} · \textbf{A}\textbf{.} · \underline{\textbf{A}}\textbf{.} · \textbf{\underline{A}.} · \choice{…}{…}{…}{…} có nhãn bên trong
  ý          a)–d) hoặc e)–h) (đổi về a–d, `nhan_dau` giữ chữ đầu của nguồn), gạch chân hay không
  mức độ     [1] · [Mức độ 2] · (Mức độ 3) · [MĐ 2] · [NB] [TH] [VD] [VDC] đứng đầu đề hoặc đầu ý
  bản giao kiểu mới [30d]: \mdphuongan{…}{…}{…}{…} · \mdmenhde{…}{…}{…}{…} · \mdchigv{dòng chỉ in ở bản giáo viên}
Chỉ ĐỌC, không sửa. Không tách được -> phuong_an / y = None (không đoán); đáp án chỉ lấy từ %[answer].
"""
import fnmatch, json, pathlib, re, sys

META = re.compile(r'%\[([a-z_0-9]+): (.*)\]\s*$')
MUC = {'NB': '1', 'TH': '2', 'VD': '3', 'VDC': '4'}
LOAI_MA = {'TN': 'trac_nghiem_4pa', 'DS': 'dung_sai', 'TLN': 'tra_loi_ngan', 'TL': 'tu_luan'}


def dong(t, i):
    """vị trí ngay sau dấu } đóng nhóm mở tại t[i]=='{'; -1 nếu lệch"""
    d, k = 0, i
    while k < len(t):
        if t[k] == '\\': k += 2; continue
        d += (t[k] == '{') - (t[k] == '}'); k += 1
        if d == 0: return k
    return -1


LENH = {'mdphuongan': ('ABCD', '\\textbf{%s.} '), 'mdmenhde': ('abcd', '\\textbf{%s)} ')}


def tham_so(t, i, n):
    """n nhóm {…} liền nhau từ vị trí i -> ([nội dung], vị trí sau) hoặc None"""
    a = []
    for _ in range(n):
        while i < len(t) and t[i].isspace(): i += 1
        k = dong(t, i) if i < len(t) and t[i] == '{' else -1
        if k < 0: return None
        a.append(t[i + 1:k - 1]); i = k
    return a, i


def mo_lenh(t, dap_an=''):
    """[30d] lệnh kiểu mới -> chữ có nhãn như kiểu cũ (gạch chân nhãn đúng theo dap_an nếu có), để mọi bộ đọc cũ dùng được"""
    i = 0
    while True:
        m = re.compile(r'\\(mdphuongan|mdmenhde|mdchigv)(?![A-Za-z])\s*').search(t, i)
        if not m: return t
        x = tham_so(t, m.end(), 1 if m[1] == 'mdchigv' else 4)
        if not x: i = m.end(); continue
        if m[1] == 'mdchigv': moi = x[0][0]
        else:
            ten, _ = LENH[m[1]]; d = {dap_an.strip()} if m[1] == 'mdphuongan' else {c for c, v in y_dung(dap_an).items() if v}; cham = '.' if m[1] == 'mdphuongan' else ')'
            moi = '\n\n'.join(('\\underline{\\textbf{%s}}\\textbf{%s} ' if c in d else '\\textbf{%s%s} ') % (c, cham) + y.strip() for c, y in zip(ten, x[0]))
        t = t[:m.start()] + moi + t[x[1]:]; i = m.start() + len(moi)


def bo_lenh(t, ten):
    """bỏ hẳn \\ten{…} cùng nội dung"""
    while (m := re.search(r'\\%s(?![A-Za-z])\s*' % ten, t)):
        x = tham_so(t, m.end(), 1)
        if not x: return t
        t = t[:m.start()] + t[x[1]:]
    return t


def mo_goi(tex):
    """[30d] cả main.tex: mở lệnh kiểu mới trong từng record theo %[answer] của chính record đó"""
    if '\\mdphuongan' not in tex and '\\mdmenhde' not in tex and '\\mdchigv' not in tex: return tex
    def f(m):
        a = re.search(r'(?m)^%\[answer: (.*)\]\s*$', m[0]); return mo_lenh(m[0], a[1] if a else '')
    return re.sub(r'\\begin\{ex\}\{[^}]*\}.*?\\end\{ex\}', f, tex, flags=re.S)


_MUC = re.compile(r'\s*(?:\\textbf\{)?(?:\[\s*(?:(?:[Mm]ức độ|MĐ|M)\s*)?([1-4]|NB|TH|VDC?)\s*\]|\(\s*(?:[Mm]ức độ|MĐ)\s*([1-4])\s*\))\s*(\})?\.?\s*')


def muc(t):
    """nhãn mức độ đứng đầu -> (nhãn như nguồn '1'…'4' | 'NB'… | '', phần còn lại)"""
    m = _MUC.match(t)
    if not m or (m[0].lstrip().startswith('\\textbf{') and not m[3]): return '', t
    return m[1] or m[2], t[m.end():]


def so_muc(x):
    """nhãn mức độ -> '1'…'4' (để so: NB = 1, TH = 2, VD = 3, VDC = 4)"""
    return MUC.get((x or '').strip().upper(), (x or '').strip())


_PA = re.compile(r'(\\underline\{\\textbf\{([A-D])\.?\}\}|\\textbf\{\\underline\{([A-D])\}\.?\}|\\textbf\{([A-D])(?:\.\}|\}(?=\\textbf\{\.\})))(?:\\textbf\{\.\})?\.?[~ ]*')


def _gon(x):
    """bỏ khoảng trống cuối và gạch chân sót (dấu đáp án của nguồn) ngoài công thức"""
    x = re.sub(r'(?:\s|\\quad|\\qquad|\\\\)+$', '', x.strip()); i = 0
    while True:
        m = re.compile(r'\\(?:underline|uline)\{').search(x, i)
        if not m: return x
        k = dong(x, m.end() - 1)
        if k < 0 or x[:m.start()].count('\\(') > x[:m.start()].count('\\)'): i = m.end(); continue
        x = x[:m.start()] + x[m.end():k - 1] + x[k:]


def phuong_an(t):
    """(đề, [4 phương án], chữ được gạch chân, phần sau phương án D) hoặc None"""
    m = re.search(r'\\choice(?![A-Za-z])', t)
    if m:
        i, a = m.end(), []
        for _ in range(4):
            while i < len(t) and t[i].isspace(): i += 1
            k = dong(t, i) if i < len(t) and t[i] == '{' else -1
            if k < 0: return None
            a.append(t[i + 1:k - 1]); i = k
        g, b = [], []
        for x in a:
            n = _PA.match(x.strip())
            if not n: return None
            if n[2] or n[3]: g.append(n[2] or n[3])
            b.append(_gon(x.strip()[n.end():]))
        return t[:m.start()], b, g, t[i:].strip()
    N = list(_PA.finditer(t)); chu = lambda n: n[2] or n[3] or n[4]
    for s in range(len(N) - 4, -1, -1):
        if [chu(n) for n in N[s:s + 4]] == list('ABCD'):
            q = N[s:s + 4]; moc = [n.start() for n in q[1:]] + [N[s + 4].start() if s + 4 < len(N) else len(t)]
            b = [t[n.end():e] for n, e in zip(q, moc)]; d, _, du = b[3].partition('\n\n'); b[3] = d
            return t[:q[0].start()], [_gon(x) for x in b], [n[2] or n[3] for n in q if n[2] or n[3]], du.strip()
    return None


_Y = r'(?:\\underline\{\\textbf\{([a-h])\}\}\\textbf\{\s*\)|\\textbf\{\s*\\underline\{([a-h])\}\s*\)|(?P<u>\\underline\{)?\\textbf\{\s*([a-h])\s*\))\s*((?:\[[^\]]*\])?)\s*\}(?(u)\})\s*'


def y_dung_sai(t, tho=False):
    """tho=True: ý giữ nguyên nhãn mức độ như nguồn (ban_giao). (đề, [4 ý], chữ a–d được gạch chân, chữ đầu của nguồn 'a'|'e', [mức độ từng ý]) hoặc None"""
    chu = lambda m: m[1] or m[2] or m[4]
    for mau in (r'(?:(?<=\n)|^)\s*' + _Y, _Y):
        N = list(re.finditer(mau, t))
        if len(N) == 4 and ''.join(map(chu, N)) in ('abcd', 'efgh'): break
    else: return None
    b, md = [], []
    for m, e in zip(N, [m.start() for m in N[1:]] + [len(t)]):
        x = _gon(t[m.end():e]); k = muc(m[5])[0] if m[5] else ''
        if tho and m[5]: x = '\\textbf{' + m[5] + '} ' + x
        elif not m[5]: k, x = (muc(x)[0], x) if tho else muc(x)
        b.append(x); md.append(k)
    return t[:N[0].start()], b, ['abcd'['abcdefgh'.index(chu(m)) % 4] for m in N if m[1] or m[2] or m['u']], chu(N[0]), md


_DAP = re.compile(r'(?m)^[ \t]*(?:\\(?:textit|textbf|underline)\{\s*)*(?:Đáp án|Đáp số|ĐS|KQ)\s*:.*$')


def doc(ma, than, mac_dinh=None, kind='ex'):
    """một record -> dict. mac_dinh: trường khai ở đầu file (record kế thừa); mục lý thuyết KHÔNG kế thừa loại câu"""
    rieng = {m[1]: m[2] for l in than.split('\n') if (m := META.match(l))}
    md = dict(mac_dinh or {})
    if kind != 'ex': md.pop('question_type', None)
    meta = {**md, **rieng}
    t = mo_lenh('\n'.join(l for l in than.split('\n') if not META.match(l)).strip(), meta.get('answer', ''))
    de, _, giai = t.partition('\\begin{loigiai}'); giai, _, sau = giai.partition('\\end{loigiai}')
    de = (de.strip() + ('\n\n' + sau.strip() if sau.strip() else '')).strip()
    r = {'id': ma, 'kind': kind, 'meta': meta, 'loai': '', 'nhan': '', 'muc_do': '', 'de': de, 'phuong_an': None, 'y': None, 'nhan_dau': '',
         'muc_do_y': None, 'gach_chan': [], 'dap_an': meta.get('answer', '').strip(),
         'loi_giai': re.sub(r'^\s*\{\\centering\s*\\textbf\{Lời giải\.?\}\s*\\par\}\s*', '', giai).strip(),
         'hinh': re.findall(r'\\input\{(fig/[^}]+)\}|\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', t)}
    r['hinh'] = [a or b for a, b in r['hinh']]
    if kind != 'ex': return r
    r['loai'] = meta.get('question_type') or LOAI_MA.get(re.sub(r'\d+$', '', ma.split('.')[-1]), '')
    m = re.match(r'\\textbf\{((?:Câu|Bài|Ví dụ)[~ ]*[\w.]*?)[.:]?\}\.?\s*(?:\\quad)?\s*', de)
    if m: r['nhan'] = m[1].replace('~', ' ').strip(); de = de[m.end():]
    r['muc_do'], de = muc(de)
    if r['loai'] == 'trac_nghiem_4pa':
        p = phuong_an(de)
        if p: de, r['phuong_an'], r['gach_chan'] = p[0] + ('\n\n' + p[3] if p[3] else ''), p[1], p[2]
    elif r['loai'] == 'dung_sai':
        p = y_dung_sai(de)
        if p: de, r['y'], r['gach_chan'], r['nhan_dau'], r['muc_do_y'] = p
    elif r['loai'] == 'tra_loi_ngan': de = _DAP.sub('', de)   # [30d] dòng "Đáp án: …" nằm trong đề
    r['muc_do'] = r['muc_do'] or meta.get('muc_do', '')
    r['de'] = de.strip()
    return r


def y_dung(dap_an):
    """'a)Đ b)S c)Đ d)S' -> {'a': True, …}; thiếu ý nào thì không có khóa đó"""
    return {c: v == 'Đ' for c, v in re.findall(r'([a-d])\)\s*(Đ|S)(?!\w)', dap_an or '')}


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    import hienthi
    p = pathlib.Path(sys.argv[1]); p = p / 'main.tex' if p.is_dir() else p
    mau = sys.argv[sys.argv.index('--id') + 1] if '--id' in sys.argv else '*'
    t = hienthi.ve_dong(p.read_text(encoding='utf-8')); dau = {m[1]: m[2] for l in t.split('\\begin{document}')[0].split('\n') if (m := META.match(l))}
    for k, i, b in re.findall(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}\n(.*?)\\end\{\1\}', t, re.S):
        if fnmatch.fnmatch(i, mau):
            r = doc(i, b, dau, k); r['meta'] = {x: y for x, y in r['meta'].items() if not dau.get(x) == y}; print(json.dumps(r, ensure_ascii=False, indent=1))
