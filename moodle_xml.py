#!/usr/bin/env python3
r"""moodle_xml.py — [31b] đề thi (gói MathDB hoặc LaTeX tự soạn, main.tex) -> file Moodle XML đúng cú pháp mẫu `mau/moodle_mau.xml`. CHỈ chạy khi người dùng yêu cầu.

  python3 moodle_xml.py GOI/main.tex -o DE.xml [--id 'L12.C5.*'] [--ten Q] [--dpi 200] [--rong-anh 250-400] [--khong-hinh]
  python3 moodle_xml.py --selftest               # mẫu sạch + khung thẻ máy sinh = khung mẫu (chạy sau MỖI lần sửa file này)
  python3 moodle_xml.py --kiem DE.xml            # kiểm file XML (cả file người dùng đưa): mã thoát 0 = sạch, 1 = có LỖI

Nguồn Word / PDF / ảnh: đi qua onepass (README) ra gói MathDB main.tex rồi chạy lệnh trên. Nguồn là .tex tự soạn (zetafly, ex_test:
\choice, \choiceTF, \shortans, \True, \loigiai) -> chạy THẲNG lệnh trên với main.tex đó, máy tự nhận (doc_tex).
Mã thoát 1 khi còn LỖI: thiếu hình, câu bị bỏ, LaTeX còn sót.

Ánh xạ loại câu (cú pháp mẫu, người dùng chốt 2026-12-31):
  trac_nghiem_4pa -> multichoice  single=true, shuffleanswers 0, answernumbering none, 4 answer (đúng fraction=100, sai fraction=0)
  dung_sai        -> matrix       4 row (a) … d)), 2 col True/False, weights-of-row 1,0 (Đúng) | 0,1 (Sai), grademethod standard, renderer matrix;
                                   generalfeedback mở đầu bằng bảng "a) Đúng | b) Sai …"
  tra_loi_ngan    -> shortanswer  usecase 0, answer fraction=100 format moodle_auto_format; số thập phân có CẢ dấu phẩy và dấu chấm (5,69 + 5.69);
                                   generalfeedback mở đầu "Đáp án: …"
  tu_luan         -> bỏ qua, báo (Moodle cần loại essay, chưa có trong mẫu)
Tên câu Q01, Q02, … (không nhãn "Câu N", không nhãn mức độ trong đề). Lời giải -> generalfeedback. Công thức \( … \) giữ nguyên (MathJax của Moodle);
\[ \] giữ; align*/gather* -> \[\begin{aligned}…\]; \vec, \mdbv -> \overrightarrow. Hình (\input{fig/…} TikZ, \includegraphics) -> PNG base64 trong
<div class="media-block">. tabular -> <table class="docx-table" data-table="1">. Lệnh LaTeX còn sót ngoài công thức -> cảnh báo (không đoán).
"""
import base64, hashlib, io, os, pathlib, re, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
import doc_cau as D

HERE = pathlib.Path(__file__).resolve().parent
OP, CL = '\ue000', '\ue001'          # bọc chỉ số công thức; OB, CB = khối (bảng, hình)
OB, CB = '\ue002', '\ue003'
IMG_STYLE = 'max-width:100%;height:auto;display:block;margin:10px auto;'
LENH_TOAN_OK = set('''frac dfrac tfrac sqrt left right int oint sum prod lim limsup liminf infty cdot cdots ldots dots vdots ddots times div pm mp le leq ge geq ne neq approx equiv
sim simeq cong propto to rightarrow leftarrow Rightarrow Leftarrow Leftrightarrow leftrightarrow Longrightarrow Longleftrightarrow Longleftarrow mapsto in notin ni subset subseteq supset supseteq cup cap
setminus emptyset varnothing forall exists neg land lor wedge vee overrightarrow overleftarrow overline underline widehat widetilde hat bar vec tilde dot ddot prime mathrm mathbf mathit mathbb mathcal
mathscr mathsf text textbf textit operatorname boldsymbol bm sin cos tan cot sec csc arcsin arccos arctan log ln lg exp max min sup inf det gcd lcm mod bmod pmod alpha beta gamma delta epsilon
varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi varpi rho varrho sigma varsigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega
begin end array aligned gathered cases matrix pmatrix bmatrix vmatrix Vmatrix hline cline displaystyle textstyle scriptstyle limits nolimits quad qquad space hspace phantom vphantom hphantom
angle widehat triangle square circ degree perp parallel nparallel cdotp ast star oplus otimes odot partial nabla binom choose over atop underbrace overbrace stackrel overset underset
mathbin mathrel mathop mathopen mathclose mathord colorbox color boxed bigl bigr Bigl Bigr biggl biggr Biggl Biggr big Big bigg Bigg lceil rceil lfloor rfloor langle rangle lvert rvert lVert rVert
ell hbar Re Im aleph imath jmath wp lbrace rbrace backslash vert Vert mid nmid not cancel lg tg cotg cos sinh cosh tanh coth Pr Delta nless ngtr ll gg prec succ asymp smallsetminus
sqcup uplus bigcup bigcap bigvee bigwedge coprod bigoplus bigotimes intercal tag notag nonumber label ref eqref ensuremath hfill lbrack rbrack'''.split())


# ----------------------------------------------------------------- LaTeX -> HTML
def _lenh(t, ten, f):
    """thay \\ten{X} bằng f(X), lặp tới hết (lệnh lồng nhau)"""
    pat = re.compile(r'\\' + ten + r'(?![A-Za-z])\s*\{')
    for _ in range(20):
        i, out, doi = 0, [], False
        while (m := pat.search(t, i)):
            k = D.dong(t, m.end() - 1)
            if k < 0: break
            out.append(t[i:m.start()]); out.append(f(t[m.end():k - 1])); i = k; doi = True
        out.append(t[i:]); t = ''.join(out)
        if not doi: break
    return t


def _bo_khoi(t, ten, n):
    """bỏ \\ten{…}…(n nhóm) cùng nội dung"""
    while (m := re.search(r'\\%s(?![A-Za-z])\s*' % ten, t)):
        x = D.tham_so(t, m.end(), n)
        if not x: t = t[:m.start()] + t[m.end():]; continue
        t = t[:m.start()] + t[x[1]:]
    return t


def esc(x): return x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def toan(c, kieu):
    """nội dung công thức TeX -> chuỗi \\( \\) / \\[ \\] đã thoát HTML"""
    c = re.sub(r'\\mdbv\{([^{}]*)\}', r'\\overrightarrow{\1}', c).replace('\\vec{', '\\overrightarrow{')
    c = re.sub(r'(?<!\\)%[^\n]*', '', c)
    c = re.sub(r'\s*\n\s*', ' ', c).strip()
    for ten, ngoac in (('heva', '\\{'), ('hoac', '[')):   # lệnh hệ / tuyển của ex_test: MathJax không có
        c = _lenh(c, ten, lambda x, n=ngoac: '\\left' + n + '\\begin{array}{l}' + re.sub(r'(?<!\\)&', '', x.replace('\\\\', '\ue006')).replace('\ue006', '\\\\ ') + '\\end{array}\\right.')
    return esc(('\\(' + c + '\\)') if kieu == 'i' else ('\\[' + c + '\\]'))


class Ngu:
    """ngữ cảnh một lần chuyển: gói, hình, cảnh báo"""
    def __init__(self, goi, dpi=200, hinh=True, main=None, rong=(250, 400)):
        self.goi = pathlib.Path(goi); self.dpi = dpi; self.rong = rong; self.hinh = hinh; self.n_anh = 0; self.canh_bao = []
        m = pathlib.Path(main) if main else self.goi / 'main.tex'
        t = m.read_text(encoding='utf-8') if m.exists() else ''
        self.pre = t.split('\\begin{document}')[0]
        self.cache = {}; self.hinh_loi = []

    def anh(self, ten, tep):
        """-> <img> html của hình (PNG base64), hoặc '' khi lỗi (đã cảnh báo)"""
        if not self.hinh: return ''
        try: png = self._png(ten, tep)
        except Exception as e:   # noqa: BLE001
            self.hinh_loi.append(tep[:60]); self.canh_bao.append(f'HÌNH {tep[:60]}: không dựng được ({str(e)[:120]})'); return ''
        self.n_anh += 1
        b = base64.b64encode(png).decode()
        from PIL import Image
        w = Image.open(io.BytesIO(png)).width   # cỡ hiển thị (người dùng chốt 250–400 px): hình càng rộng, nhiều chi tiết càng to; cỡ tự nhiên 300 -> 650 px (150 dpi)
        if ten != 'include' or tep.lower().endswith('.pdf'): w = w * 150 / self.dpi
        a, b2 = self.rong; w = round(a + (b2 - a) * min(1, max(0, (w - 300) / 350)))
        return f'<img alt="Ảnh minh họa {self.n_anh}" src="data:image/png;base64,{b}" style="width:{w}px;{IMG_STYLE}" />'

    def _png(self, ten, tep):
        k = (ten, tep)
        if k in self.cache: return self.cache[k]
        from PIL import Image, ImageOps
        if ten == 'include':
            p = self.goi / tep
            for e in ('', '.png', '.jpg', '.jpeg', '.pdf'):
                if (q := pathlib.Path(str(p) + e)).is_file(): p = q; break
            else: raise FileNotFoundError(tep)
            if p.suffix.lower() == '.pdf': im = self._pdf_png(p)
            else: im = Image.open(p).convert('RGB')
        else:   # \input{fig/FIG}: biên dịch riêng bằng chính phần mở đầu của gói
            with tempfile.TemporaryDirectory() as tmp:
                tex = re.sub(r'\\documentclass(\[[^\]]*\])?\{article\}', r'\\documentclass[12pt]{article}', self.pre) + \
                      '\\begin{document}\\pagestyle{empty}\\thispagestyle{empty}\n' + (tep if ten == 'tikz' else '\\input{' + tep + '}') + '\n\\end{document}\n'
                (pathlib.Path(tmp) / 'f.tex').write_text(tex, encoding='utf-8')
                env = dict(os.environ, TEXINPUTS=f'{self.goi.resolve()}:{HERE}:')
                r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-output-directory', tmp, str(pathlib.Path(tmp) / 'f.tex')],
                                   cwd=self.goi, env=env, capture_output=True, text=True, timeout=180)
                if r.returncode: raise RuntimeError('xelatex lỗi: ' + (re.findall(r'(?m)^! .*', r.stdout) or ['?'])[0])
                im = self._pdf_png(pathlib.Path(tmp) / 'f.pdf')
        g = ImageOps.invert(im.convert('L')).point(lambda v: 255 if v > 24 else 0).getbbox()
        if g: im = im.crop((max(0, g[0] - 8), max(0, g[1] - 8), min(im.width, g[2] + 8), min(im.height, g[3] + 8)))
        buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True); self.cache[k] = buf.getvalue(); return self.cache[k]

    def _pdf_png(self, pdf):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['pdftoppm', '-r', str(self.dpi), '-png', '-f', '1', '-l', '1', str(pdf), tmp + '/p'], check=True, capture_output=True)
            f = sorted(pathlib.Path(tmp).glob('p*.png'))[0]; return Image.open(f).convert('RGB').copy()


def bang(m, ngu, kho):
    """tabular -> <table class="docx-table" data-table="1">"""
    t = _lenh(m[2], 'mdo', lambda x: x.replace('\\\\', ' '))
    t = re.sub(r'\\(?:hline|toprule|midrule|bottomrule)(?![A-Za-z])|\\cline\{[^}]*\}', '', t)
    hang = [h for h in re.split(r'\\\\(?:\[[^\]]*\])?', t) if h.strip()]
    out = []
    for h in hang:
        o = []
        for c in re.split(r'(?<!\\)&', h):
            c = c.strip(); span = ''
            mm = re.match(r'\\multicolumn\{(\d+)\}\{[^}]*\}\s*\{(.*)\}\s*$', c, re.S)
            if mm: span = f' colspan="{mm[1]}"'; c = mm[2]
            c = re.sub(r'\\diagbox(?:\[[^\]]*\])?\{([^}]*)\}\{([^}]*)\}', r'\1 / \2', c)
            o.append(f'<td{span}>{ngu_inline(esc(c), ngu, kho)}</td>')
        out.append('<tr>' + ''.join(o) + '</tr>')
    return '<div class="media-block"><table class="docx-table" data-table="1"><tbody>' + ''.join(out) + '</tbody></table></div>'


_TEXT = [('textbf', lambda x: '<b>' + x + '</b>'), ('textit', lambda x: '<i>' + x + '</i>'), ('emph', lambda x: '<i>' + x + '</i>'),
         ('underline', lambda x: '<u>' + x + '</u>'), ('uline', lambda x: '<u>' + x + '</u>'), ('textsl', lambda x: '<i>' + x + '</i>'),
         ('texttt', lambda x: x), ('textrm', lambda x: x), ('textsf', lambda x: x), ('mbox', lambda x: x), ('text', lambda x: x), ('mathrm', lambda x: x), ('mdo', lambda x: x),
         ('textsuperscript', lambda x: '<sup>' + x + '</sup>'), ('textsubscript', lambda x: '<sub>' + x + '</sub>')]
_THAY = [(r'\\quad|\\qquad|\\,|\\;|\\:|\\ ', ' '), (r'\\textbullet(?![A-Za-z])\s*', '• '), (r'\\ldots|\\dots|\\textellipsis', '…'), (r'\\textdegree', '°'),
         (r'\\%', '%'), (r'\\_', '_'), (r'\\#', '#'), (r'\\\{', '{'), (r'\\\}', '}'), (r'\\backslash', '\\'), (r'---', '—'), (r'--', '–')]


def ngu_inline(s, ngu, kho):
    """đoạn văn (đã có token công thức) -> html nội tuyến"""
    for ten, f in _TEXT: s = _lenh(s, ten, f)
    s = re.sub(r'\\(?:textcolor|colorbox)\{[^}]*\}', '', s)
    s = re.sub(r'\\\\(?:\[[^\]]*\])?', '<br/>', s)   # trước _THAY: '\\\\ ' không được đọc thành '\\ '
    s = re.sub(r'(?<!\\)[{}]', '', s) if not re.search(r'\\[A-Za-z]+\s*\{', s) else s   # ngoặc nhóm trần {\centering …}
    for a, b in _THAY: s = re.sub(a, lambda _m, b=b: b, s)
    s = s.replace('~', '&nbsp;')
    return s


def _tra(s, maths):
    """trả công thức đã cất về TeX (cho hình TikZ viết ngay trong đề)"""
    s = re.sub(OP + r'(\d+)' + CL, lambda m: '$' + maths[int(m[1])][0] + '$', s)
    return s.replace('\ue004', '\\$').replace('\ue005', '\\&')


def tex2html(s, ngu):
    """LaTeX của một đề / phương án / lời giải -> html (nhiều <p>, khối bảng/hình)"""
    s = re.sub(r'(?m)^[ \t]*%[^\n]*\n?', '', s)
    s = re.sub(r'(?<![\\\n])%[^\n]*', '', s)   # chú thích cuối dòng
    s = re.sub(r'(?<!\\)\\\$', '\ue004', s)
    maths = []
    def giu(m):
        if m[1]: k, c = 'd', m[2]; b = {'align': 'aligned', 'gather': 'gathered', 'multline': 'aligned', 'eqnarray': 'aligned'}.get(m[1].rstrip('*'))
        elif m[3] is not None: k, c, b = 'd', m[3], None
        elif m[4] is not None: k, c, b = 'i', m[4], None
        elif m[5] is not None: k, c, b = 'd', m[5], None
        else: k, c, b = 'i', m[6], None
        if m[1]: c = ('\\begin{%s}%s\\end{%s}' % (b, c, b)) if b else c
        maths.append((c.replace('\ue004', '\\$'), k)); return f'{OP}{len(maths) - 1}{CL}'
    s = re.sub(r'\\begin\{(align\*?|gather\*?|equation\*?|multline\*?|eqnarray\*?)\}(.*?)\\end\{\1\}|(?<!\\)\\\[(.*?)(?<!\\)\\\]|(?<!\\)\\\((.*?)(?<!\\)\\\)|\$\$(.*?)\$\$|\$([^$]+)\$',
               giu, s, flags=re.S)
    s = re.sub(r'(?<!\\)\\&', '\ue005', s)   # SAU khi cất công thức: '\\\\&' trong hệ/cases phải còn nguyên
    for ten in ('mdchigv', 'mathdbid'): s = _bo_khoi(s, ten, 1)
    s = _bo_khoi(s, 'vspace', 1); s = _bo_khoi(s, 'Needspace', 1); s = re.sub(r'\\(vspace|hspace)\*?\{[^}]*\}', '', s)
    s = re.sub(r'\\(?:par|centering|noindent|medskip|bigskip|smallskip|hfill|newpage|clearpage|mdtabbegin|mdtabend|raggedright|small|footnotesize|large|Large|normalsize|relax)(?![A-Za-z])', '', s)
    s = re.sub(r'\\(?:begin|end)\{(?:center|flushleft|flushright|multicols|minipage|figure|table|tightlist)\}(?:\{[^}]*\})?', '', s)
    s = re.sub(r'(?m)^\s*\{\s*\}\s*$', '', s)
    s = re.sub(r'(?m)^\s*\{\s*(\\input\{[^}]*\})\s*\}\s*$', r'\1', s)
    while (m := re.search(r'\\(?:immini|mdgiua)(?![A-Za-z])\*?(?:\[[^\]]*\])?\s*(?=\{)', s)):   # \immini{chữ}{hình}, \mdgiua{…} -> bỏ vỏ
        x = D.tham_so(s, m.end(), 2 if 'immini' in m[0] else 1)
        if not x: break
        s = s[:m.start()] + '\n\n'.join(x[0]) + '\n\n' + s[x[1]:]
    khoi = []
    s = re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', lambda m: f'\n\n{OB}{khoi.append("<div class=\"media-block\">" + ngu.anh("tikz", _tra(m[0], maths)) + "</div>" if ngu.hinh else "") or len(khoi) - 1}{CB}\n\n', s, flags=re.S)
    def them(h): khoi.append(h); return f'\n\n{OB}{len(khoi) - 1}{CB}\n\n'
    s = re.sub(r'\\input\{([^}]*)\}', lambda m: them('<div class="media-block">' + ngu.anh('input', m[1]) + '</div>' if ngu.hinh else ''), s)
    s = re.sub(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}', lambda m: them('<div class="media-block">' + ngu.anh('include', m[1]) + '</div>' if ngu.hinh else ''), s)
    s = re.sub(r'\\begin\{(tabular\*?|longtable|mdbang)\}(?:\[[^\]]*\])?((?:\{(?:[^{}]|\{[^{}]*\})*\})?)(.*?)\\end\{\1\}', lambda m: them(bang((None, m[1], m[3]), ngu, None)), s, flags=re.S)
    def ds(m):
        t = 'ul' if m[1] == 'itemize' else 'ol'
        return them(f'<{t}>' + ''.join('<li>' + ngu_inline(esc(x.strip()), ngu, None) + '</li>' for x in re.split(r'\\item(?![A-Za-z])', m[2])[1:]) + f'</{t}>')
    s = re.sub(r'\\begin\{(itemize|enumerate)\}(.*?)\\end\{\1\}', ds, s, flags=re.S)
    s = esc(s)
    s = ngu_inline(s, ngu, None)
    ps = []
    for p in re.split(r'\n\s*\n', s):
        p = p.strip()
        if not p: continue
        if re.fullmatch(OB + r'\d+' + CB, p): ps.append(p)
        else: ps.append('<p>' + re.sub(r'\s*\n\s*', ' ', p) + '</p>')
    h = '\n'.join(ps)
    for _ in range(4): h = re.sub(OB + r'(\d+)' + CB, lambda m: khoi[int(m[1])], h)   # khối lồng nhau (hình trong ô bảng)
    h = re.sub(OP + r'(\d+)' + CL, lambda m: toan(*maths[int(m[1])]), h)
    h = h.replace('\ue004', '$').replace('\ue005', '&amp;')
    # cảnh báo: lệnh còn sót ngoài công thức
    ngoai = _ngoai(h)
    for c in sorted(set(re.findall(r'\\[A-Za-z]+', ngoai))): ngu.canh_bao.append(f'LỆNH CÒN SÓT ngoài công thức: {c} (…{h[max(0, h.find(c) - 25):h.find(c) + 30]!r})')
    for k, (c, _) in enumerate(maths):
        for c2 in set(re.findall(r'\\([A-Za-z]+)', c)):
            if c2 not in LENH_TOAN_OK and c2 not in ('heva', 'hoac') and not c2.startswith('md'): ngu.canh_bao.append(f'LỆNH LẠ trong công thức: \\{c2} (Moodle MathJax có thể không hiểu)')
            if c2.startswith('md') and c2 not in ('mdbv',): ngu.canh_bao.append(f'LỆNH MathDB trong công thức: \\{c2}')
    return h


# ----------------------------------------------------------------- XML
def _ngoai(h):
    """phần html nằm ngoài công thức và ảnh"""
    h = re.sub(r'src="data:[^"]*"', '', h)
    return re.sub(r'(?<!\\)\\\(.*?(?<!\\)\\\)|(?<!\\)\\\[.*?(?<!\\)\\\]', '', h, flags=re.S)


def cdata(x): return '<![CDATA[' + x.replace(']]>', ']]]]><![CDATA[>') + ']]>'


def _khung(ten, qh, fb, thuoc, than):
    return (f'  <question type="{ten}">\n    <name>\n      <text>{cdata(thuoc)}</text>\n    </name>\n'
            f'    <questiontext format="html">\n      <text>{cdata(qh)}</text>\n    </questiontext>\n'
            f'    <generalfeedback format="html">\n      <text>{cdata(chr(10) + fb)}</text>\n    </generalfeedback>\n'
            f'    <defaultgrade>1</defaultgrade>\n    <penalty>0</penalty>\n    <hidden>0</hidden>\n{than}  </question>\n')


def _dap(f, x, fmt='html'):
    return f'    <answer fraction="{f}" format="{fmt}">\n      <text>{cdata(x)}</text>\n      <feedback>\n        <text/>\n      </feedback>\n    </answer>\n'


_RONG = '      <description format="html">\n        <text/>\n      </description>\n      <feedback format="html">\n        <text/>\n      </feedback>\n'


def xml_multichoice(ten, qh, fb, pa, dung):
    than = '    <single>true</single>\n    <shuffleanswers>0</shuffleanswers>\n    <answernumbering>none</answernumbering>\n'
    than += ''.join(_dap(100 if i == dung else 0, x) for i, x in enumerate(pa))
    return _khung('multichoice', qh, fb, ten, than)


def xml_matrix(ten, qh, fb, hang, dung):
    than = '    <use_dnd_ui>0</use_dnd_ui>\n'
    for h in hang: than += f'    <row>\n      <shorttext>{cdata(h)}</shorttext>\n{_RONG}    </row>\n'
    for c in ('True', 'False'): than += f'    <col>\n      <shorttext>{c}</shorttext>\n{_RONG}    </col>\n'
    for d in dung: than += '    <weights-of-row>\n' + ''.join(f'      <weight-of-col>{w}</weight-of-col>\n' for w in ((1, 0) if d else (0, 1))) + '    </weights-of-row>\n'
    than += '    <grademethod>standard</grademethod>\n    <shuffleanswers>0</shuffleanswers>\n    <multiple>0</multiple>\n    <renderer>matrix</renderer>\n'
    return _khung('matrix', qh, fb, ten, than)


def xml_shortanswer(ten, qh, fb, dap_an):
    than = '    <usecase>0</usecase>\n' + ''.join(_dap(100, x, 'moodle_auto_format') for x in dap_an)
    return _khung('shortanswer', qh, fb, ten, than)


def dap_an_so(x):
    """'-2{,}5' | '2,5' | '2.5' -> ['-2,5', '-2.5'] (cả hai dấu); số nguyên -> một dạng"""
    x = re.sub(r'^\s*\$|\$\s*$|^\\\(|\\\)$', '', x.strip()).replace('{,}', ',').replace('−', '-').replace('–', '-').replace('\\,', '').replace(' ', '')
    if (m := re.fullmatch(r'(-?)\\[dt]?frac\{(-?\d+)\}\{(\d+)\}', x)): x = m[1] + m[2] + '/' + m[3]   # học sinh gõ được 1/3
    if re.fullmatch(r'-?\d+[.,]\d+', x): return [x.replace('.', ','), x.replace(',', '.')]
    return [x]


def build_quiz(cau, ngu=None, ten='Q'):
    """cau: danh sách dict {loai, de, phuong_an, y, dap_an, loi_giai} (đúng khóa của doc_cau.doc); -> (xml, [cảnh báo])"""
    ngu = ngu or Ngu('.', hinh=False); ngu.canh_bao = []; w = max(2, len(str(len(cau)))); out = ["<?xml version='1.0' encoding='UTF-8'?>\n<quiz>\n"]; bo = []
    for i, r in enumerate(cau, 1):
        n0 = len(ngu.canh_bao); tn = f'{ten}{i:0{w}d}'; qh = tex2html(r['de'], ngu); fb = tex2html(r['loi_giai'], ngu) if r.get('loi_giai') else ''
        if r['loai'] == 'trac_nghiem_4pa':
            if not r.get('phuong_an') or len(r['phuong_an']) != 4: bo.append(f'{r["id"]}: không tách đủ 4 phương án -> bỏ'); continue
            if r['dap_an'] not in list('ABCD'): bo.append(f'{r["id"]}: đáp án "{r["dap_an"]}" không phải A–D -> bỏ'); continue
            out.append(xml_multichoice(tn, qh, fb, [re.sub(r'^<p>(.*)</p>$', r'\1', tex2html(x, ngu), flags=re.S) for x in r['phuong_an']], 'ABCD'.index(r['dap_an'])))
        elif r['loai'] == 'dung_sai':
            v = D.y_dung(r['dap_an'])
            if not r.get('y') or len(r['y']) != 4 or len(v) != 4: bo.append(f'{r["id"]}: không đủ 4 ý / đáp án Đ-S -> bỏ'); continue
            dung = [v[c] for c in 'abcd']
            hang = [f'<p>{c}) ' + re.sub(r'^<p>(.*)</p>$', r'\1', tex2html(x, ngu), flags=re.S) + '</p>' for c, x in zip('abcd', r['y'])]
            bg = '<div class="media-block"><table class="docx-table" data-table="1"><tbody><tr>' + ''.join(f'<td>{c}) {"Đúng" if d else "Sai"}</td>' for c, d in zip('abcd', dung)) + '</tr></tbody></table></div>'
            out.append(xml_matrix(tn, qh, bg + ('\n' + fb if fb else ''), hang, dung))
        elif r['loai'] == 'tra_loi_ngan':
            if not r['dap_an'].strip(): bo.append(f'{r["id"]}: thiếu đáp án -> bỏ'); continue
            da = dap_an_so(r['dap_an'])
            if re.search(r'[\\a-zA-Z]', da[0]): ngu.canh_bao.append(f'đáp án "{da[0]}" không phải số thuần: shortanswer so khớp chữ, kiểm lại')
            out.append(xml_shortanswer(tn, qh, f'<p>Đáp án: {toan(da[0], "i") if chr(92) in da[0] else esc(da[0])}</p>' + ('\n' + fb if fb else ''), da))
        else: bo.append(f'{r["id"]}: loại "{r["loai"]}" chưa hỗ trợ -> bỏ'); continue
        for k in range(n0, len(ngu.canh_bao)): ngu.canh_bao[k] = f'{tn} ({r["id"]}): ' + ngu.canh_bao[k]
    out.append('</quiz>\n'); ngu.bo = bo; return ''.join(out), bo + ngu.canh_bao


def _gop_input(t, goc):
    """thay \\input{phần} bằng nội dung (trừ hình: tệp có tikzpicture)"""
    def f(m):
        q = goc / (m[1] if m[1].endswith('.tex') else m[1] + '.tex')
        if not q.is_file(): return m[0]
        x = q.read_text(encoding='utf-8'); return _gop_input(x, goc) if '\\begin{ex}' in x or '\\input' in x else m[0]
    return re.sub(r'\\input\{([^}]*)\}', f, t)


def doc_tex(main_tex, mau='*'):
    """LaTeX tự soạn (lớp zetafly, ex_test): \\begin{ex} có \\choice / \\choiceTF / \\shortans, đáp án đúng ghi \\True, \\loigiai{…} -> [dict câu]"""
    import fnmatch
    f = pathlib.Path(main_tex); t = re.sub(r'(?m)(?<!\\)%.*$', '', _gop_input(f.read_text(encoding='utf-8'), f.parent)); cau = []
    for n, b in enumerate(re.findall(r'\\begin\{ex\}(.*?)\\end\{ex\}', t, re.S), 1):
        m = re.match(r'\s*\{([\w.\-]+)\}', b); ma = m[1] if m else f'câu {n}'; b = b[m.end():] if m else re.sub(r'^\s*\[[^\]]*\]', '', b)
        r = dict(id=ma, loai='', de='', phuong_an=None, y=None, dap_an='', loi_giai='')
        if (m := re.search(r'\\loigiai\s*(?=\{)', b)) and (x := D.tham_so(b, m.end(), 1)): r['loi_giai'] = x[0][0].strip(); b = b[:m.start()] + b[x[1]:]
        b = D.bo_lenh(D.bo_lenh(b, 'mucdo'), 'nguon')
        m = re.search(r'\\(choiceTF|choice|shortans)(?![A-Za-z])\*?\s*(?:\[[^\]]*\])*\s*(?=\{)', b)
        if m:
            x = D.tham_so(b, m.end(), 1 if m[1] == 'shortans' else 4)
            if x:
                o, dung = [re.sub(r'\\True(?![A-Za-z])\s*', '', a).strip() for a in x[0]], ['\\True' in a for a in x[0]]
                b = b[:m.start()] + '\n\n' + b[x[1]:]
                if m[1] == 'shortans': r.update(loai='tra_loi_ngan', dap_an=o[0])
                elif m[1] == 'choice': r.update(loai='trac_nghiem_4pa', phuong_an=o, dap_an=''.join(c for c, d in zip('ABCD', dung) if d))
                else: r.update(loai='dung_sai', y=o, dap_an=' '.join(f'{c}){"Đ" if d else "S"}' for c, d in zip('abcd', dung)))
        r['loai'] = r['loai'] or 'tu_luan'; r['de'] = b.strip()
        if fnmatch.fnmatch(ma, mau): cau.append(r)
    return cau


def doc_goi(main_tex, mau='*'):
    """gói main.tex -> [dict câu] qua doc_cau (cùng bộ đọc với mọi công cụ khác)"""
    import fnmatch, hienthi
    t = D.mo_goi(hienthi.ve_dong(pathlib.Path(main_tex).read_text(encoding='utf-8')))
    dau = {m[1]: m[2] for l in t.split('\\begin{document}')[0].split('\n') if (m := D.META.match(l))}
    return [D.doc(i, b, dau, k) for k, i, b in re.findall(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}\n(.*?)\\end\{\1\}', t, re.S) if k == 'ex' and fnmatch.fnmatch(i, mau)]


# ----------------------------------------------------------------- kiểm
def kiem(path):
    """-> [(mức, thông điệp)]  mức LỖI | CẢNH BÁO"""
    r = []; L = lambda m: r.append(('LỖI', m)); W = lambda m: r.append(('CẢNH BÁO', m))
    try: root = ET.parse(path).getroot()
    except ET.ParseError as e: return [('LỖI', f'XML không đọc được: {e}')]
    if root.tag != 'quiz': L('gốc không phải <quiz>')
    tens = []
    for i, q in enumerate(root.findall('question'), 1):
        ty = q.get('type'); ten = (q.findtext('name/text') or '').strip(); tens.append(ten); ma = f'câu #{i} {ten}'
        if not re.fullmatch(r'Q\d+', ten): W(f'{ma}: tên không dạng Q01')
        qt = q.findtext('questiontext/text') or ''; fb = q.findtext('generalfeedback/text') or ''
        if re.search(r'(?<![\w])(Câu|CÂU)\s*\d+\s*[.:]', qt[:40]): L(f'{ma}: đề còn nhãn "Câu N" (bản không nhãn)')
        if not qt.strip(): L(f'{ma}: đề rỗng')
        for tx, nhan in ((qt, 'đề'), (fb, 'lời giải')):
            tk = re.sub(r'\\\\', '\ue006', tx)   # cất '\\\\' để '\\\\(' không bị đếm nhầm là mở công thức
            if tk.count('\\(') != tk.count('\\)') or tk.count('\\[') != tk.count('\\]'): L(f'{ma}: {nhan}: dấu mở/đóng công thức lệch')
            if '<div class="media-block"></div>' in tx: L(f'{ma}: {nhan}: thiếu hình (khối hình rỗng)')
            if (x := re.search('[\ue000-\ue005]', tx)): L(f'{ma}: {nhan}: còn ký tự tạm của công cụ')
            for m in re.finditer(r'\\\((.*?)\\\)', tx, re.S):
                c = m[1]
                if c.count('\\left') != c.count('\\right'): L(f'{ma}: {nhan}: \\left/\\right lệch trong \\({c[:50]}…\\)')
                if (lambda z: z.count('{') != z.count('}'))(re.sub(r'\\[{}]', '', c.replace('\\\\', ''))): L(f'{ma}: {nhan}: ngoặc nhóm lệch trong \\({c[:50]}…\\)')
                if re.search(r'<[a-zA-Z/]', c): L(f'{ma}: {nhan}: thẻ HTML nằm trong công thức \\({c[:40]}…\\)')
            if (x := re.findall(r'\\[A-Za-z]+', _ngoai(tx))): L(f'{ma}: {nhan}: LaTeX còn sót ngoài công thức {sorted(set(x))}')
            for m in re.finditer(r'<img [^>]*src="data:image/(\w+);base64,([^"]*)"', tx):
                try: base64.b64decode(m[2], validate=True)
                except Exception: L(f'{ma}: {nhan}: ảnh base64 hỏng')
        if ty == 'multichoice':
            f = [a.get('fraction') for a in q.findall('answer')]
            if len(f) != 4: L(f'{ma}: multichoice có {len(f)} đáp án (cần 4)')
            if f.count('100') != 1 or any(x not in ('0', '100') for x in f): L(f'{ma}: multichoice cần đúng 1 fraction=100, còn lại 0 (có {f})')
            if q.findtext('single') != 'true': L(f'{ma}: single phải true')
            if q.findtext('shuffleanswers') != '0': W(f'{ma}: shuffleanswers khác 0')
            if q.findtext('answernumbering') != 'none': W(f'{ma}: answernumbering khác none')
            for a in q.findall('answer'):
                if not (a.findtext('text') or '').strip(): L(f'{ma}: phương án rỗng')
        elif ty == 'matrix':
            rows, cols, w = q.findall('row'), q.findall('col'), q.findall('weights-of-row')
            if len(rows) != 4: L(f'{ma}: matrix có {len(rows)} hàng (cần 4 ý a–d)')
            if [c.findtext('shorttext') for c in cols] != ['True', 'False']: L(f'{ma}: cột phải là True, False')
            if len(w) != len(rows): L(f'{ma}: số weights-of-row ≠ số row')
            for k, x in enumerate(w):
                v = [e.text for e in x.findall('weight-of-col')]
                if v not in (['1', '0'], ['0', '1']): L(f'{ma}: weights-of-row {k + 1} = {v} (cần 1,0 hoặc 0,1)')
            for t in ('grademethod', 'shuffleanswers', 'multiple', 'renderer'):
                if q.find(t) is None: L(f'{ma}: thiếu <{t}>')
            if q.findtext('renderer') != 'matrix': L(f'{ma}: renderer phải là matrix')
            m = re.search(r'<td>([a-d])\) (Đúng|Sai)</td>', fb)
            dk = re.findall(r'<td>([a-d])\) (Đúng|Sai)</td>', fb[:1500])
            if len(dk) == 4 and len(w) == 4 and [(1 if x[1] == 'Đúng' else 0) for x in dk] != [int(x.findall('weight-of-col')[0].text) for x in w]: L(f'{ma}: bảng đáp án ở lời giải KHÁC weights-of-row')
        elif ty == 'shortanswer':
            a = q.findall('answer')
            if not a or any(x.get('fraction') != '100' for x in a): L(f'{ma}: shortanswer cần answer fraction=100')
            if q.findtext('usecase') is None: L(f'{ma}: thiếu <usecase>')
            vs = [(x.findtext('text') or '').strip() for x in a]
            if any(',' in v for v in vs) and not any(re.fullmatch(r'-?\d+\.\d+', v) for v in vs): W(f'{ma}: đáp án có dấu phẩy mà thiếu dạng dấu chấm {vs}')
            if any(re.search(r'[\\a-zA-Z]', v) for v in vs): W(f'{ma}: đáp án shortanswer không phải số thuần {vs}')
        else: L(f'{ma}: loại câu lạ "{ty}"')
    if len(set(tens)) != len(tens): L('tên câu trùng nhau')
    if not tens: L('không có câu nào')
    return r


def _dang(q):
    """bộ khung thẻ của một câu (gộp thẻ lặp liên tiếp) + định dạng answer, để so với file mẫu"""
    o = []
    for c in q:
        x = c.tag + (':' + c.get('format', '') if c.tag in ('answer', 'questiontext', 'generalfeedback') else '')
        if not o or o[-1] != x: o.append(x)
    return q.get('type'), o


def selftest():
    """mẫu của người dùng phải sạch; câu máy sinh phải CÓ CÙNG bộ khung thẻ với mẫu, mỗi loại"""
    mau = HERE / 'mau' / 'moodle_mau.xml'; ok = True
    k = kiem(mau); n = sum(m == 'LỖI' for m, _ in k); print(f'mẫu {mau.name}: {n} LỖI'); ok &= n == 0
    ref = {}
    for q in ET.parse(mau).getroot().findall('question'): ref.setdefault(q.get('type'), _dang(q)[1])
    cau = [dict(id='T1', loai='trac_nghiem_4pa', de='Tính \\(1+1\\).', phuong_an=['\\(1\\)', '\\(2\\)', '\\(3\\)', '\\(4\\)'], dap_an='B', loi_giai='Ta có \\(1+1=2\\).'),
           dict(id='T2', loai='dung_sai', de='Xét các ý:', y=['A $x<1$', 'B', 'C', 'D'], dap_an='a)Đ b)S c)S d)Đ', loi_giai='Giải.'),
           dict(id='T3', loai='tra_loi_ngan', de='Tính.', dap_an='5{,}69', loi_giai='Giải.')]
    xml, ghi = build_quiz(cau)
    with tempfile.NamedTemporaryFile('w', suffix='.xml', delete=False, encoding='utf-8') as f: f.write(xml)
    k = kiem(f.name); n = sum(m == 'LỖI' for m, _ in k); print(f'câu máy sinh: {n} LỖI'); ok &= n == 0
    for q in ET.parse(f.name).getroot().findall('question'):
        ty, d = _dang(q); sai = d != ref.get(ty); print(f'  khung {ty}: {"KHÁC mẫu" if sai else "đúng mẫu"}'); ok &= not sai
        if sai: print('    sinh:', d, '\n    mẫu: ', ref.get(ty))
    a = [x.findtext('text') for x in ET.parse(f.name).getroot().findall('question')[2].findall('answer')]
    print('  số 5{,}69 ->', a); ok &= a == ['5,69', '5.69']
    n = Ngu('.', hinh=False)
    for vao, ra in ((r'$\begin{cases}1\\&x\end{cases}$', r'<p>\(\begin{cases}1\\&amp;x\end{cases}\)</p>'), (r'$\heva{&x=1\\&y=2}$', r'<p>\(\left\{\begin{array}{l}x=1\\ y=2\end{array}\right.\)</p>'),
                    ('a\\\\ b', '<p>a<br/> b</p>'), (r'Giá \$5 % ghi chú', '<p>Giá $5</p>'), (r'{\centering chữ\par}', '<p>chữ</p>')):
        h = tex2html(vao, n).strip()
        if h != ra: ok = False; print('  SAI:', vao, '->', h)
    if '<td>a&lt;b</td><td>c</td>' not in tex2html(r'\begin{tabular}{|p{2cm}|c|}a<b & c\\\end{tabular}', n): ok = False; print('  SAI: bảng')
    with tempfile.TemporaryDirectory() as d:   # LaTeX tự soạn; câu hỏng và hình thiếu phải ra mã 1
        m = pathlib.Path(d) / 'main.tex'; m.write_text(r'''\documentclass{article}\begin{document}
\begin{ex}Đề \choice{$1$}{\True $2$}{$3$}{$4$}\loigiai{B}\end{ex}
\begin{ex}[2]Đề \choiceTF[t]{\True a}{b}{\True c}{d}\loigiai{x}\end{ex}
\begin{ex}Đề \shortans[oly]{$-0{,}5$}\loigiai{x}\end{ex}\end{document}''', encoding='utf-8')
        c = doc_tex(m)
        if [x['dap_an'] for x in c] != ['B', 'a)Đ b)S c)Đ d)S', '$-0{,}5$']: ok = False; print('  SAI: doc_tex', [x['dap_an'] for x in c])
    os.unlink(f.name); print('SELFTEST moodle_xml:', 'ĐẠT' if ok else 'KHÔNG ĐẠT'); return 0 if ok else 1


def main(a):
    if '--selftest' in a: return selftest()
    if '--kiem' in a:
        r = kiem(a[a.index('--kiem') + 1]); [print(m, x) for m, x in r]; n = sum(m == 'LỖI' for m, _ in r)
        print(f'KIỂM XML: {n} LỖI, {len(r) - n} CẢNH BÁO'); return 1 if n else 0
    if len(a) < 1 or a[0] in ('-h', '--help'): print(__doc__); return 2
    f = pathlib.Path(a[0]); f = f / 'main.tex' if f.is_dir() else f
    o = pathlib.Path(a[a.index('-o') + 1]) if '-o' in a else f.with_suffix('.xml')
    val = lambda k, d: a[a.index(k) + 1] if k in a else d
    ngu = Ngu(f.parent, dpi=int(val('--dpi', 200)), rong=tuple(map(int, val('--rong-anh', '250-400').split('-'))), hinh='--khong-hinh' not in a, main=f)
    mathdb = bool(re.search(r'(?m)^%\[(?:answer|record_format|question_type):', f.read_text(encoding='utf-8')))
    cau = (doc_goi if mathdb else doc_tex)(f, val('--id', '*'))
    if not cau: print('LỖI moodle_xml: không có câu nào khớp'); return 1
    xml, ghi = build_quiz(cau, ngu, val('--ten', 'Q')); o.write_text(xml, encoding='utf-8')
    print(f'moodle_xml: {len(cau)} câu -> {o} ({o.stat().st_size // 1024} KB, {ngu.n_anh} hình)')
    loai = {}
    for r in cau: loai[r['loai']] = loai.get(r['loai'], 0) + 1
    print('  loại câu:', ', '.join(f'{k} {v}' for k, v in loai.items()))
    for g in ghi: print('  CHÚ Ý', g)
    k = kiem(o); k += [('LỖI', f'câu bị bỏ — {b}') for b in ngu.bo] + [('LỖI', f'thiếu hình {h}') for h in ngu.hinh_loi]
    [print(' ', m, x) for m, x in k]; n = sum(m == 'LỖI' for m, _ in k)
    print(f'KIỂM XML: {n} LỖI, {len(k) - n} CẢNH BÁO; xuất {len(cau) - len(ngu.bo)}/{len(cau)} câu'); return 1 if n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
