"""OMML (Word Equation, m:oMath) -> LaTeX. Cac cau truc thuong gap; phan tu la -> tra ve trong `unknown`.
Dung: tex, unknown = omml.convert(oMath_element)"""
from lxml import etree

M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
SYM = {'≤': r'\le ', '≥': r'\ge ', '≠': r'\ne ', '±': r'\pm ', '∓': r'\mp ', '×': r'\times ', '÷': r'\div ', '·': r'\cdot ',
       '∞': r'\infty ', '→': r'\to ', '⇒': r'\Rightarrow ', '⇔': r'\Leftrightarrow ', '∈': r'\in ', '∉': r'\notin ',
       '⊂': r'\subset ', '⊃': r'\supset ', '⊆': r'\subseteq ', '∪': r'\cup ', '∩': r'\cap ', '∅': r'\varnothing ',
       '∀': r'\forall ', '∃': r'\exists ', '∠': r'\angle ', '∆': r'\Delta ', 'Δ': r'\Delta ', 'π': r'\pi ', 'α': r'\alpha ',
       'β': r'\beta ', 'γ': r'\gamma ', 'φ': r'\varphi ', 'ω': r'\omega ', 'λ': r'\lambda ', 'μ': r'\mu ', 'θ': r'\theta ',
       '′': "'", '″': "''", '−': '-', '…': r'\ldots ', '⋯': r'\cdots ', '∥': r'\parallel ', '⊥': r'\perp ', '°': r'^{\circ}',
       'ℝ': r'\mathbb{R}', 'ℕ': r'\mathbb{N}', 'ℤ': r'\mathbb{Z}', 'ℚ': r'\mathbb{Q}', '{': r'\{', '}': r'\}', '%': r'\%',
       '#': r'\#', '&': r'\&', '_': r'\_'}
NARY = {'∑': r'\sum', '∏': r'\prod', '∫': r'\int', '∬': r'\iint', '∮': r'\oint', '⋃': r'\bigcup', '⋂': r'\bigcap'}
ACC = {'̂': r'\hat', '̃': r'\tilde', '̄': r'\bar', '⃗': r'\vec', '̇': r'\dot', '̈': r'\ddot', '→': r'\vec'}
FUNC = {'sin', 'cos', 'tan', 'cot', 'log', 'ln', 'lim', 'max', 'min', 'exp', 'arcsin', 'arccos', 'arctan', 'sup', 'inf'}


def _val(e, tag, default=None):
    p = e.find(M + tag)
    return p.get(M + 'val', default) if p is not None else default


def convert(om):
    unknown = {}

    def miss(t):
        unknown[t] = unknown.get(t, 0) + 1

    def seq(e):
        return ''.join(node(c) for c in e) if e is not None else ''

    def arg(e, tag):
        return seq(e.find(M + tag))

    def node(e):
        t = etree.QName(e).localname
        if t in ('rPr', 'ctrlPr', 'fPr', 'sSupPr', 'sSubPr', 'sSubSupPr', 'radPr', 'dPr', 'naryPr', 'funcPr', 'accPr',
                 'barPr', 'eqArrPr', 'mPr', 'limLowPr', 'limUppPr', 'groupChrPr', 'boxPr', 'borderBoxPr', 'sPrePr', 'argPr',
                 'oMathParaPr', 'phantPr'):
            return ''
        if t == 'r':
            txt = ''.join(x.text or '' for x in e.iter(M + 't'))
            nor = e.find(M + 'rPr/' + M + 'nor') is not None
            if nor or (len(txt) > 1 and txt.isalpha() and txt not in FUNC and any(ord(ch) > 127 for ch in txt)):
                return r'\text{' + txt + '}'
            if txt.strip() in FUNC:
                return '\\' + txt.strip() + ' '
            return ''.join(SYM.get(ch, ch) for ch in txt)
        if t == 'f':
            typ = _val(e.find(M + 'fPr') if e.find(M + 'fPr') is not None else e, 'type')
            n, d = arg(e, 'num'), arg(e, 'den')
            return (r'{%s}/{%s}' % (n, d)) if typ == 'lin' else (r'\binom{%s}{%s}' % (n, d) if typ == 'noBar' else r'\frac{%s}{%s}' % (n, d))
        if t == 'sSup':
            return '{%s}^{%s}' % (arg(e, 'e'), arg(e, 'sup'))
        if t == 'sSub':
            return '{%s}_{%s}' % (arg(e, 'e'), arg(e, 'sub'))
        if t == 'sSubSup':
            return '{%s}_{%s}^{%s}' % (arg(e, 'e'), arg(e, 'sub'), arg(e, 'sup'))
        if t == 'sPre':
            return '{}_{%s}^{%s}{%s}' % (arg(e, 'sub'), arg(e, 'sup'), arg(e, 'e'))
        if t == 'rad':
            pr = e.find(M + 'radPr'); hide = pr is not None and _val(pr, 'degHide') in ('1', 'on', 'true')
            deg = arg(e, 'deg')
            return (r'\sqrt[%s]{%s}' % (deg, arg(e, 'e'))) if deg and not hide else r'\sqrt{%s}' % arg(e, 'e')
        if t == 'd':
            pr = e.find(M + 'dPr')
            beg = _val(pr, 'begChr', '(') if pr is not None else '('
            end = _val(pr, 'endChr', ')') if pr is not None else ')'
            sep = _val(pr, 'sepChr', ',') if pr is not None else ','
            br = {'(': '(', ')': ')', '[': '[', ']': ']', '{': r'\{', '}': r'\}', '|': '|', '‖': r'\|', '⟨': r'\langle ',
                  '⟩': r'\rangle ', '⌊': r'\lfloor ', '⌋': r'\rfloor ', '⌈': r'\lceil ', '⌉': r'\rceil ', '': '.'}
            inner = sep.join(seq(x) for x in e.findall(M + 'e'))
            return r'\left%s %s \right%s' % (br.get(beg, beg), inner, br.get(end, end))
        if t == 'nary':
            pr = e.find(M + 'naryPr'); ch = _val(pr, 'chr', '∫') if pr is not None else '∫'
            op = NARY.get(ch, ch); s = op
            sub, sup = arg(e, 'sub'), arg(e, 'sup')
            if sub: s += '_{%s}' % sub
            if sup: s += '^{%s}' % sup
            return s + ' ' + arg(e, 'e')
        if t == 'func':
            fn = arg(e, 'fName').strip()
            fn = fn if fn.startswith('\\') else ('\\' + fn + ' ' if fn in FUNC else r'\operatorname{%s}' % fn)
            return fn + arg(e, 'e')
        if t == 'limLow':
            return r'\mathop{%s}\limits_{%s}' % (arg(e, 'e'), arg(e, 'lim'))
        if t == 'limUpp':
            return r'\mathop{%s}\limits^{%s}' % (arg(e, 'e'), arg(e, 'lim'))
        if t == 'acc':
            pr = e.find(M + 'accPr'); ch = _val(pr, 'chr', '̂') if pr is not None else '̂'
            return '%s{%s}' % (ACC.get(ch, r'\hat'), arg(e, 'e'))
        if t == 'bar':
            pr = e.find(M + 'barPr'); pos = _val(pr, 'pos', 'top') if pr is not None else 'top'
            return (r'\overline{%s}' if pos == 'top' else r'\underline{%s}') % arg(e, 'e')
        if t == 'groupChr':
            return r'\underbrace{%s}' % arg(e, 'e')
        if t == 'eqArr':
            return r'\begin{array}{l}' + r' \\ '.join(seq(x) for x in e.findall(M + 'e')) + r'\end{array}'
        if t == 'm':
            rows = [' & '.join(seq(c) for c in r.findall(M + 'e')) for r in e.findall(M + 'mr')]
            return r'\begin{matrix}' + r' \\ '.join(rows) + r'\end{matrix}'
        if t in ('box', 'borderBox', 'phant', 'e', 'oMath', 'num', 'den', 'sub', 'sup', 'deg', 'lim', 'fName'):
            return seq(e)
        miss(t)
        return ''.join(x.text or '' for x in e.iter(M + 't'))

    tex = seq(om)
    return tex.strip(), unknown
