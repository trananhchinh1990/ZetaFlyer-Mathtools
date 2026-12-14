"""Chuan hoa mot file LaTeX da duyet thanh file database theo SKILL V3.2 (muc 8).

- Ap format-fix (danh sach thu cong + tu dong them dau cach quanh cong thuc), ghi log.
- Boc ly thuyet (\\begin{lythuyet}) va tung cau (\\begin{ex}) kem metadata.
- Kiem tra: toan file dau ra (bo dong boc) == nguon + format-fix; lint sach.

Dung: python3 mathdb_convert.py <config.py>
"""
import difflib, hashlib, importlib.util, json, pathlib, re, shutil, sys

LETTER = r'[A-Za-zÀ-ỹĐđ]'
SPACE_AFTER = re.compile(r'(\\\))(?=' + LETTER + ')')
SPACE_BEFORE = re.compile('(?<=' + LETTER + r')(\\\()')
JOINED = re.compile(r'\\\)\\\(')
# dau phay ngan cach trong cong thuc (khong phai dau phay thap phan giua hai chu so)
MATH_SEG = re.compile(r'\\\((.*?)\\\)')
SEP_COMMA = re.compile(r'(?<!\d)\\text\{,\}|\\text\{,\}(?!\d)')


TOKEN = re.compile(r'\\left\s*(?:\\[a-zA-Z]+|.)|\\right\s*(?:\\[a-zA-Z]+|.)|\\text\{;\}|\\forall')


def _DACHON(C, _c={}):
    """[06k] cau nhom 2 nguoi dung da chon A: QA/source_fixes.json 'nhom2_da_chon' (fix_source ghi)"""
    if 'v' not in _c:
        p = pathlib.Path(C.OUT_DIR) / 'QA' / 'source_fixes.json'
        try: _c['v'] = set(json.loads(p.read_text(encoding='utf-8')).get('nhom2_da_chon', []))
        except Exception: _c['v'] = set()
    return _c['v']


def _fix_math(m):
    """Phay ngan cach: them cach. ';' o muc ngoai cung (khong nam trong \\left..\\right): them cach.
    Truoc \\forall dinh lien: them '\\ '."""
    t = SEP_COMMA.sub(r'\\text{, }', m.group(1))
    out, depth, pos = [], 0, 0
    for tk in TOKEN.finditer(t):
        out.append(t[pos:tk.start()]); g = tk.group(0); pos = tk.end()
        if g.startswith(r'\left'): depth += 1
        elif g.startswith(r'\right'): depth = max(0, depth - 1)
        elif g == r'\text{;}' and depth == 0: g = r'\text{; }'
        elif g == r'\forall':
            before = ''.join(out)
            ok = before.endswith(('\\ ', ',', '(', '{', '\\,', '\\quad ', '\\quad')) or before.rstrip() == ''
            if not ok:
                out = [before.rstrip(' ')]; g = r'\ \forall'
        out.append(g)
    out.append(t[pos:])
    return r'\(' + ''.join(out) + r'\)'


def space_commas(line):
    return MATH_SEG.sub(_fix_math, line)
LINT = {
    'space_around_math': re.compile(r'\\\)(?=' + LETTER + r')|(?<=' + LETTER + r')\\\(|\\\)\\\('),
    'math_as_text': re.compile(r'\\ensuremath|\\textquotesingle|\\text(?:less|greater)\{\}|\{\[\}'),
    'space_after_comma_in_math': re.compile(r'(?<!\d)\\text\{,\}|\\text\{,\}(?!\d)'),
    'backslash_artifact': re.compile(r'\\textbackslash\\\{\\\}'),
    'forall_joined': re.compile(r'[0-9a-zA-Z}]\\forall'),
}
TYPE_CODE = {'Ví dụ': 'VD', 'Bài': 'B', 'Câu': 'C', 'Bài tập': 'BT'}   # [22a] + 'Bài tập N:' (tài liệu GV Phan Nhật Linh)


# ---- [2026-10-19 opt] nhan dang tong quat: Word hay tach nhan in dam thanh nhieu \textbf{} lien nhau ----
def norm_bold(l):
    """'\\textbf{Bài~}\\textbf{8.}' -> '\\textbf{Bài~8.}' (chi de NHAN DANG, khong sua noi dung)."""
    while True:   # [24l] Word long \textbf{\textbf{...}} (vd. tieu de PHAN)
        n = re.sub(r'\\textbf\{\\textbf\{([^{}]*)\}\}', r'\\textbf{\1}', l)
        if n == l: break
        l = n
    return l.replace('}\\textbf{', '')


class _Rec:
    """Nhan bat dau cau: Ví dụ N / Bài N / Câu N (dau cach thuong hoac ~, nhan co the bi tach thanh nhieu \\textbf)."""
    PAT = re.compile(r'\\textbf\{(Ví[~ ]dụ|Bài[~ ]tập|Bài|Câu)[~ ]?(\d+)\}?[.:]')   # [22a] + Bài tập N

    def match(self, l):
        if not l.startswith('\\textbf{'): return None
        return self.PAT.match(norm_bold(l[:200]))


REC_START = _Rec()
_SOL_RX = re.compile(r'^(\{\\centering (?:\\q?quad\s*|\\hspace\{[^}]*\}\s*|~\s*)*)?\\textbf\{[~ ]*Lời\}?[~ ]*(?:\\textbf\{)?[~ ]*giải')


class _Sol:
    """[31h] nhan 'Lời giải' tren dong DA GOP \\textbf lien nhau (Word tach run: \\textbf{Lời}\\textbf{~}\\textbf{giải})."""
    def match(self, l):
        if 'Lời' not in l[:120]: return None
        return _SOL_RX.match(norm_bold(l[:200]))


SOL_LINE = _Sol()   # [23a] '\quad Lời giải' (Word thụt bằng tab) · [24l] 'Lời~giải', '~Lời giải', 'Lời}~\textbf{giải'
DEFAULT_OPT_RES = (r'\\textbf\{(\\uline\{)?A\}?\.', r'\\textbf\{(\\uline\{)?D\}?\.')
DEFAULT_ANSWER_RE = (r'(?m)(?:Đáp[~ ]án[~ ]đúng[~ ]là:?[~ ]*(?:\\\()?([A-D])'   # [31c] + 'Chọn B' cuối dòng (\\textbf{Chọn~}\\textbf{B}, \\textbf{Chọn~B})
                     r'|Chọn(?:~|\\textbf\{~\}| )*\}?(?:\\textbf\{|\\underline\{)*([A-D])\.?\}*\.?[~ ]*$)')
UNDERLINE_RE = r'\\uline\{([A-D])\}|\\underline\{(?:\\textbf\{)?([A-D])'
QTYPE_OF_KIND = {'DS': 'dung_sai', 'TLN': 'tra_loi_ngan', 'TN': 'trac_nghiem_4pa', 'TL': 'tu_luan'}
KIND_KEYS = (('ĐÚNG SAI', 'DS'), ('ĐÚNG/SAI', 'DS'), ('TRẢ LỜI NGẮN', 'TLN'), ('ĐIỀN ĐÁP ÁN', 'TLN'), ('ĐIỀN KẾT QUẢ', 'TLN'), ('TỰ LUẬN', 'TL'), ('NHIỀU LỰA CHỌN', 'TN'), ('TRẮC NGHIỆM', 'TN'))


# ---- [24l] ID_SCHEME = 'by_kind': loai cau theo tieu de muc, so thu tu rieng tung loai, tu ghep ban trung ----
def kind_from_section(sec):
    for part in reversed(sec.upper().split(' > ')):   # tieu de sau nhat co tu khoa
        part = re.sub(r'ĐÚNG\W{0,5}SAI', 'ĐÚNG SAI', part)   # [11d] "đúng – sai", "đúng-sai", "đúng / sai"
        for w, k in KIND_KEYS:
            if w in part: return k
    return None


def _stem_key(body, m, sol):
    t = '\n'.join(body[:sol] if sol is not None else body)[m.end():]
    return re.sub(r'\s|~|\\quad|\\leavevmode|\\newline', '', t)


def assign_by_kind(C, fixed, exb, section, rec_start, sol_line, opt_re):
    """-> (RID {dong bat dau: id}, INFO {id: {k, dup, n}}). Cau khong loi giai trung noi dung (>= DUP_MIN, mac dinh 0.85)
    voi mot cau co loi giai cung loai -> ban phu: id = <prefix>.DB_<id ban chinh>, canonical no, duplicate_of."""
    recs = []
    for _, a, b in exb:
        m = rec_start.match(fixed[a]); body = fixed[a:b]; text = '\n'.join(body)
        sol = next((x for x, l in enumerate(body) if sol_line.match(l)), None)
        lab = m.group(1).replace('~', ' ')
        if lab == 'Ví dụ': k = 'VD'
        elif lab == 'Bài': k = 'B'
        elif lab == 'Bài tập': k = kind_from_section(section[a]) or 'TL'   # [22a] Bài tập N: (tự luận) -> theo tiêu đề mục, mặc định TL
        else: k = kind_from_section(section[a]) or ('TN' if all(re.search(o, text, re.M) for o in opt_re) else 'TL')
        recs.append(dict(a=a, k=k, n=int(m.group(2)), sol=sol is not None, stem=_stem_key(body, m, sol)))
    lim = getattr(C, 'DUP_MIN', 0.85); used = set()
    for r in recs:
        if r['sol']: continue
        best, bq = None, 0.0
        for s_ in sorted((x for x in recs if x['sol'] and x['k'] == r['k'] and x['a'] not in used), key=lambda x: x['n'] != r['n']):
            sm = difflib.SequenceMatcher(None, r['stem'][:2000], s_['stem'][:2000], autojunk=False)
            if sm.quick_ratio() < lim: continue
            q = sm.ratio()
            if q > bq: best, bq = s_, q
            if s_['n'] == r['n'] and q >= 0.95: break
        if best and bq >= lim: r['dup'] = best; r['q'] = bq; used.add(best['a'])
    cnt, RID = {}, {}
    for r in recs:
        if 'dup' in r: continue
        cnt[r['k']] = cnt.get(r['k'], 0) + 1
        RID[r['a']] = '%s.%s%02d' % (C.ID_PREFIX, r['k'], cnt[r['k']])
    pre = getattr(C, 'DUP_PREFIX', 'DB_')
    for r in recs:
        if 'dup' in r:
            can = RID[r['dup']['a']]; RID[r['a']] = '%s.%s%s' % (C.ID_PREFIX, pre, can[len(C.ID_PREFIX) + 1:])
    info = {RID[r['a']]: dict(k=r['k'], n=r['n'], sol=r['sol'], dup=RID[r['dup']['a']] if 'dup' in r else '',
                              sim=round(r.get('q', 0), 3)) for r in recs}
    return RID, info


def install_kind_defaults(C, info):
    g = lambda rid: info.get(rid, {})
    if not hasattr(C, 'qtype_for'): C.qtype_for = lambda rid, d: QTYPE_OF_KIND.get(g(rid).get('k'), d)
    if not hasattr(C, 'dup_info'): C.dup_info = lambda rid: ('no', g(rid)['dup']) if g(rid).get('dup') else ('yes', '')
    if not hasattr(C, 'role_for'): C.role_for = lambda rid, m: {'VD': 'vi_du', 'B': 'bai_tap'}.get(g(rid).get('k'), 'de_luyen')
    if not hasattr(C, 'no_solution_expected'): C.no_solution_expected = lambda rid: bool(g(rid).get('dup'))


# ---- [24l] dap an doc tu loi giai khi nguon khong gach chan ----
def _mnorm(t):
    t = t.replace('~', ' ').replace('\\text{;}', ';').replace('\\text{,}', ',').replace('\\text{.}', '.')
    t = re.sub(r'\\left|\\right|\\\(|\\\)|\\quad|\\,|\\ |\s', '', t)
    return t


_TLN_LAB = re.compile(r'(?m)^[^\n]{0,40}?(?:Đáp số|Đáp án|Trả lời)\s*:\s*\}*\s*(.+?)\s*$')


def tln_answer(text):
    """[31h] dap an tra loi ngan tu dong 'Đáp án:/Đáp số:/Trả lời:' (o DE hoac LOI GIAI), bo boc \\textit/\\textbf.
    -> chuoi LaTeX gon (khong \\( \\), khong \\left/\\right) hoac None. Ngoac khong can bang -> None (de nguoi xem)."""
    for m in _TLN_LAB.finditer(text.replace('~', ' ')):
        v = m.group(1)
        for _ in range(3): v = re.sub(r'\\text(?:it|bf)\{([^{}]*)\}', r'\1', v)
        v = re.sub(r'\\text\{\s*([;,.])\s*\}', r'\1', v)
        v = _mnorm(v.strip().lstrip('}')).strip().rstrip('.').strip()
        v = re.sub(r'\\text(?:bf|it)\{\}', '', v)
        while v.endswith('}') and v.count('}') > v.count('{'): v = v[:-1].rstrip()   # [11d] cả dòng bọc \textbf{Đáp án: 10}
        v = v.rstrip('.').strip()
        if v and len(v) <= 220 and v.count('{') == v.count('}'): return v
    return None


_DS_TU = r'(?:mệnh đề|khẳng định|phát biểu|ý|câu)'


def ds_ket_luan(sol):
    """[11d] đáp án Đúng/Sai từ KẾT LUẬN viết trong lời giải (không suy từ phép tính):
      - bảng đáp án: dòng `\\textbf{A} & Đúng \\\\` (A–D hoặc a–d);
      - câu kết luận: 'mệnh đề a đúng', 'khẳng định b là sai', 'suy ra c sai', 'd) Đúng' (chữ ý có thể in đậm).
    Chỉ trả đáp án khi ĐỦ 4 ý và mỗi ý không có hai kết luận trái nhau; ngược lại None (để người xem). -> 'a)Đ b)S c)S d)Đ'"""
    got = {}
    def them(x, v):
        got.setdefault(x.lower(), set()).add('Đ' if v.lower().startswith('đ') else 'S')
    for x, v in re.findall(r'(?m)^\s*(?:\\textbf\{)?\s*([A-Da-d])\s*[.)]?\s*\}?\s*&\s*(?:\\textbf\{)?\s*(Đúng|Sai|Đ|S)\s*\}?\s*(?:\\\\|&)', sol): them(x, v)
    if len(got) < 4:
        s = re.sub(r'\\\(.*?\\\)', ' § ', sol, flags=re.S)                 # bỏ công thức (chữ a, b trong công thức không phải tên ý)
        for _ in range(3): s = re.sub(r'\\text(?:bf|it)\{([^{}]*)\}', r' \1 ', s)
        s = re.sub(r'[{}]', ' ', s); s = re.sub(r'\s+', ' ', s)
        for x, v in re.findall(r'(?i)(?<![0-9A-Za-zÀ-ỹ\\])(?:' + _DS_TU + r'\s+)?([a-d])\s*[.)]?\s+(?:là\s+)?(đúng|sai)(?![A-Za-zÀ-ỹ])', s):
            if x.islower(): them(x, v)
    if sorted(got) == list('abcd') and all(len(v) == 1 for v in got.values()):
        return ' '.join('%s)%s' % (x, next(iter(got[x]))) for x in 'abcd')
    return None


def answer_from_solution(qtype, stem, sol):
    """-> (dap an, nguon) hoac None. DS: 'a) Đúng.' x4; TLN: 'Đáp số/Đáp án: ...'; TN: dung MOT phuong an xuat hien trong loi giai."""
    s2 = sol.replace('~', ' ')
    if qtype == 'dung_sai':
        got = {}
        for x, v in re.findall(r'(?m)^\s*(?:\\quad\s*)?(?:\\textbf\{)?([a-d])\)\}?\s*[.:]?\s*(?:\\textbf\{)?(Đúng|Sai)\b', s2): got.setdefault(x, v)
        if len(got) == 4: return ' '.join('%s)%s' % (x, 'Đ' if got[x] == 'Đúng' else 'S') for x in 'abcd'), 'loigiai'
        r = ds_ket_luan(s2)   # [11d] kết luận rải trong lời giải / bảng đáp án A–D
        if r: return r, 'loigiai_ket_luan'
    elif qtype == 'tra_loi_ngan':
        r = tln_answer(stem + '\n' + sol)
        if r: return r, 'loigiai'
    elif qtype == 'trac_nghiem_4pa':
        st = stem.replace('\\uline{', '')
        pos = [(mm.start(), mm.end(), mm.group(1)) for mm in re.finditer(r'\\textbf\{([A-D])\.\}', st)]
        if [p[2] for p in pos] != list('ABCD'): return None
        opts = {}
        for i, (a, b, x) in enumerate(pos):
            e = pos[i + 1][0] if i + 1 < 4 else len(st)
            opts[x] = _mnorm(st[b:e]).rstrip('.')
        ns = _mnorm(sol)
        hit = [x for x, v in opts.items() if len(v) >= 3 and v in ns]
        hit = [x for x in hit if not any(y != x and opts[x] in opts[y] and opts[y] in ns for y in hit)]   # bo phuong an la chuoi con cua phuong an khac cung khop
        if len(hit) == 1: return hit[0], 'loigiai_khop_phuong_an'
    return None
_HEAD = re.compile(r'^(\{\\centering )?\\textbf\{(PHẦN|CHƯƠNG|CHỦ~ĐỀ|[A-H]\.|[IVX]+\.|Dạng~?\d|\d+\.)')


def _bold_only(l):
    n = norm_bold(l)
    rest = re.sub(r'\\textbf\{[^{}]*\}', '', n).replace('{\\centering', '').replace('\\par}', '').replace('~', '').strip()
    return len(rest) <= 3


class _Heading:
    """Tieu de muc mac dinh: dong chi gom chu in dam, bat dau bang PHẦN / CHƯƠNG / A. / I. / Dạng 1 / 1.;
    hoac dong in dam CHU HOA can giua (dong noi tiep cua tieu de phia tren, vd. 'CÁC BÀI TOÁN THỰC TIỄN')."""
    def match(self, l):
        if not (l.startswith('\\textbf{') or l.startswith('{\\centering \\textbf{')): return None
        if re.match(r'^(\{\\centering )?\\textbf\{(PHẦN|Phần)~([IVX]+|\d+)\s*[.:]', l): return True   # [31c; 11d: Phần 1. / PHẦN II: (số Ả Rập, dấu hai chấm)] đề thi: PHẦN I. … (dòng hướng dẫn in thường phía sau)
        n = norm_bold(l)
        if _HEAD.match(n) and _bold_only(l): return True
        if l.startswith('{\\centering') and _bold_only(l):
            t = default_heading_text(l)
            if len(t) >= 4 and t == t.upper() and any(c.isalpha() for c in t): return True
        return None


def default_heading_text(l):
    t = re.sub(r'\\[a-zA-Z]+', '', l); t = re.sub(r'[{}]', '', t).replace('~', ' ')
    return re.sub(r'\s+', ' ', t).strip()


def default_heading_level(l):
    """0: PHẦN/CHƯƠNG/CHỦ ĐỀ; 1: A., B.; 2: I., II., Dạng N; 3: 1., 2.; None: dong noi tiep (chu hoa) cua tieu de truoc."""
    t = default_heading_text(l)
    if re.match(r'(PHẦN|Phần|CHƯƠNG|CHỦ ĐỀ)\b', t): return 0
    if re.match(r'[A-H]\.', t): return 1
    if re.match(r'([IVX]+\.|Dạng ?\d)', t): return 2
    if re.match(r'\d+\.', t): return 3
    return None


def _header_meta(lines):
    meta = {}
    for l in lines[:40]:
        m = re.match(r'%\[([a-z_0-9]+): (.*)\]$', l)
        if m: meta.setdefault(m.group(1), m.group(2))
    return meta


def _nse(C):
    """[11d] no_solution_expected: hàm (rid) -> bool, HOẶC danh sách/tập ID (đủ 'L12.C4.X.TN01' hay đuôi 'TN01')."""
    f = getattr(C, 'no_solution_expected', None)
    if f is None: return lambda _rid: False
    if callable(f): return f
    if isinstance(f, str): f = [f]
    ds = {str(x) for x in f}
    return lambda rid: rid in ds or rid.split('.')[-1] in ds


def load(p):
    spec = importlib.util.spec_from_file_location('cfg', p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def resolve_cfg(cfg_path):
    """[2026-10-19 opt] Doc cfg va dien gia tri mac dinh. cfg toi thieu chi can: ID_PREFIX, GRADE, CHAPTER.
    Goi = thu muc cha cua QA/ chua cfg (hoac B / OUT_DIR neu cfg ghi ro). Duong dan trong cfg nen la tuong doi."""
    C = load(cfg_path)
    here = pathlib.Path(cfg_path).resolve().parent
    pkg = pathlib.Path(getattr(C, 'OUT_DIR', None) or getattr(C, 'B', None) or (here.parent if here.name == 'QA' else here))
    if not pkg.is_absolute():   # cfg cu ghi duong dan tuong doi theo thu muc chay lenh; cfg moi: theo vi tri cfg
        pkg = pkg.resolve() if pkg.exists() else (here / pkg).resolve()
    C.OUT_DIR = str(pkg)
    if not getattr(C, 'SOURCE_TEX', None):
        C.SOURCE_TEX = str(pkg / 'QA' / 'main_fixsource.tex')
    st = pathlib.Path(C.SOURCE_TEX)
    if not st.is_absolute():
        st = st.resolve() if st.exists() else pkg / st
        C.SOURCE_TEX = str(st)
    if not st.exists():   # lan chay dau: main.tex cua goi (ban fix-source / format-fix) la nguon
        shutil.copy(pkg / 'main.tex', st)
    src_head = _header_meta(st.read_text(encoding='utf-8').split('\n'))
    if not getattr(C, 'LATEX_BASE', None): C.LATEX_BASE = str(st.relative_to(pkg)) if st.is_relative_to(pkg) else st.name
    if not getattr(C, 'SOURCE_FILE', None): C.SOURCE_FILE = src_head.get('source_file', '?')
    if not getattr(C, 'SOURCE_SHA256', None) and not getattr(C, 'SOURCE_DOCX_SHA_FROM', None):
        C.SOURCE_SHA256 = src_head.get('source_sha256', '?')
    if not getattr(C, 'MODE', None): C.MODE = src_head.get('mode', 'strict')
    if not getattr(C, 'CONVERTER', None):
        C.CONVERTER = src_head.get('converter', '?') + ' + mathdb_convert.py'
    if not getattr(C, 'BUILT_AT', None):
        import datetime; C.BUILT_AT = datetime.date.today().isoformat()
    if not hasattr(C, 'FIXES'): C.FIXES = []
    if not hasattr(C, 'HEADING'): C.HEADING = _Heading()
    if not hasattr(C, 'heading_text'): C.heading_text = default_heading_text
    if not hasattr(C, 'heading_level'): C.heading_level = default_heading_level
    if not hasattr(C, 'FORMAT_FIXES_MD'): C.FORMAT_FIXES_MD = 'FORMAT_FIXES_DB.md'   # khong ghi de log buoc 1
    C._auto = {k: not hasattr(C, k) for k in ('SOURCE_FIX_IDS', 'EXTRA_FLAGS', 'PRIOR_FORMAT_FIXES')}
    if not hasattr(C, 'SOURCE_FIX_IDS'): C.SOURCE_FIX_IDS = set()
    if not hasattr(C, 'EXTRA_FLAGS'): C.EXTRA_FLAGS = {}
    # [25j] mathdb.sty dat canh main.tex (khong con lib/): \usepackage{mathdb} dung ten \ProvidesPackage, goi giao tu bien dich
    shutil.copy(pathlib.Path(__file__).resolve().parent / 'mathdb.sty', pkg / 'mathdb.sty')
    return C


def _rid(C, m, section=''):
    if hasattr(C, 'make_id'): return C.make_id(m, section)
    return f"{C.ID_PREFIX}.{TYPE_CODE[m.group(1).replace('~', ' ')]}{int(m.group(2)):02d}"


def split_midline_records(lines, rec_start, body_start):
    """Cau bat dau GIUA dong (sau \\leavevmode\\newline, Word dinh cuoi cau truoc): doi ngat dong do thanh ngat doan.
    Tra ve (dong moi, log [(dong_nguon, 'record_split', truoc, sau)], ban do chi so nguon -> [chi so moi])."""
    out, log, mp = [], [], {}
    pat = re.compile(r'\\leavevmode\\newline (?=\\textbf\{)')
    for i, l in enumerate(lines):
        pieces, cur = [], l
        if i >= body_start:
            while True:
                hit = None
                for mm in pat.finditer(cur):
                    if mm.start() > 0 and rec_start.match(cur[mm.end():]): hit = mm; break
                if not hit: break
                pieces.append(cur[:hit.start()]); cur = cur[hit.end():]
        if pieces:
            mp[i] = []
            for p in pieces + [cur]:
                mp[i].append(len(out)); out.append(p); out.append('')
            out.pop()
            log.append((mp[i][-1] + 1, 'record_split', '\\leavevmode\\newline ' + cur[:60], '(ngắt đoạn) ' + cur[:60]))
        else:
            mp[i] = [len(out)]; out.append(l)
    return out, log, mp


def _record_starts_in_line(l, rec_start):
    """Cac vi tri (cot) bat dau cau trong mot dong: dau dong va sau \\leavevmode\\newline."""
    res = []
    m = rec_start.match(l)
    if m: res.append((0, m))
    for mm in re.finditer(r'\\leavevmode\\newline (?=\\textbf\{)', l):
        m2 = rec_start.match(l[mm.end():])
        if m2: res.append((mm.end(), m2))
    return res


def auto_prior_format_fixes(C, pkg, rec_start, order=None):
    """Gan so cho format-fix buoc 1 (QA/FORMAT_FIXES.md, theo dong cua QA/main_strict.tex) vao tung cau.
    Dong co nhieu cau (cau bat dau giua dong): dua vao vi tri chuoi 'truoc' trong dong."""
    ffp, stp = pkg / 'QA' / 'FORMAT_FIXES.md', pkg / 'QA' / 'main_strict.tex'
    if not (ffp.exists() and stp.exists()): return {}
    L = stp.read_text(encoding='utf-8').split('\n')
    starts = []   # (dong, cot, rid)
    for i, l in enumerate(L):
        for col, m in _record_starts_in_line(l, rec_start): starts.append((i + 1, col, _rid(C, m) if order is None else None, m.group(0)))
    if order is not None:   # [24l] gan id theo can hang nhan cau (chiu duoc cau da bo o buoc sua nguon)
        sm = difflib.SequenceMatcher(None, [s_[3] for s_ in starts], [o[0] for o in order], autojunk=False)
        mp = {}
        for a_, b_, n_ in sm.get_matching_blocks():
            for t in range(n_): mp[a_ + t] = order[b_ + t][1]
        starts = [(s_[0], s_[1], mp.get(i_, '(da_bo)')) for i_, s_ in enumerate(starts)]
    out = {}
    for row in ffp.read_text(encoding='utf-8').split('\n'):
        m = re.match(r'\|\s*(\d+)\s*\|\s*([a-z_]+)\s*\|\s*`(.*?)`\s*\|', row)
        if not m: continue
        n, old = int(m.group(1)), m.group(3).replace('\\|', '|')
        col = L[n - 1].find(old) if 0 < n <= len(L) else -1
        own = [s for s in starts if (s[0], s[1]) <= (n, max(col, 0))]
        k_ = own[-1][2] if own else '(lythuyet)'   # [2.1B] format-fix o phan ly thuyet truoc cau dau tien
        out[k_] = out.get(k_, 0) + 1
    return out


def changed_lines(before, after, whole_record_deleted=None):
    """Chi so dong (trong after) bi doi so voi before (difflib); dong bi xoa -> gan cho dong dung truoc.
    [2B] whole_record_deleted(lines) -> True: khoi bi xoa la ca record (bo cau trung) -> khong gan co cho record dung truoc."""
    import difflib
    sm = difflib.SequenceMatcher(None, before, after, autojunk=False)
    ch = set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ('replace', 'insert'): ch.update(range(j1, j2))
        elif tag == 'delete':
            if whole_record_deleted and whole_record_deleted(before[i1:i2]): continue
            ch.add(max(j1 - 1, 0))
    return ch


def figure_regions(lines):
    """{FIGnnn: (dong_dau, dong_cuoi)} cho cac hinh ve lai (dau '%[source_fix_applied: FIGnnn]' -> het moi truong)."""
    reg = {}
    for i, l in enumerate(lines):
        m = re.match(r'%\[source_fix_applied: (FIG\d+)\]', l)
        if not m: continue
        depth, seen, j = 0, False, i + 1
        while j < len(lines):
            depth += len(re.findall(r'\\begin\{(tikzpicture|tabular)\}', lines[j])) - len(re.findall(r'\\end\{(tikzpicture|tabular)\}', lines[j]))
            seen = seen or 'begin{' in lines[j]
            if seen and depth <= 0: break
            j += 1
        reg[m.group(1)] = (i, min(j, len(lines) - 1))
    return reg


def main(cfg_path):
    C = resolve_cfg(cfg_path)
    src_tex = pathlib.Path(C.SOURCE_TEX)
    src = src_tex.read_text(encoding='utf-8').split('\n')
    out_dir = pathlib.Path(C.OUT_DIR); out_dir.mkdir(parents=True, exist_ok=True)
    rec_start = getattr(C, 'REC_START', REC_START)
    sol_line = getattr(C, 'SOL_LINE', SOL_LINE)

    # ---- 0. [opt] tach cau bat dau giua dong ---------------------------
    b0 = next(i for i, l in enumerate(src) if l.startswith(r'\begin{document}')) + 1
    src_split, split_log, smap = split_midline_records(src, rec_start, b0)

    # ---- 1. format-fix ------------------------------------------------
    fixed = list(src_split); log = list(split_log)
    for n, old, new, code in C.FIXES:   # n: dong trong SOURCE_TEX (truoc khi tach cau)
        k = next((j for j in smap[n - 1] if fixed[j].count(old) == 1), None)
        assert k is not None, ('khong khop', n, old)
        fixed[k] = fixed[k].replace(old, new)
        log.append((k + 1, code, old, new))
    body_start = next(i for i, l in enumerate(fixed) if l.startswith(r'\begin{document}')) + 1
    for i in range(body_start, len(fixed)):
        l = fixed[i]
        nl = JOINED.sub(r'\\) \\(', SPACE_BEFORE.sub(r' \1', SPACE_AFTER.sub(r'\1 ', l)))
        if nl != l:
            log.append((i + 1, 'space_around_math', l, nl)); fixed[i] = nl
        l = fixed[i]; nl = l.replace(r'\text{\textbackslash\{\}}', r'\backslash ')
        if nl != l:
            # loi converter cu: \textbackslash{} bi thoat ngoac 2 lan -> in ra "\{}" thay vi dau "\"
            log.append((i + 1, 'converter_fixed', l, nl)); fixed[i] = nl
        l = fixed[i]; nl = space_commas(l)
        if nl != l:
            log.append((i + 1, 'space_in_math', l, nl)); fixed[i] = nl

    # ---- 2. phan doan -------------------------------------------------
    end_doc = max(i for i, l in enumerate(fixed) if l.startswith(r'\end{document}'))
    heads = {i for i in range(body_start, end_doc) if C.HEADING.match(fixed[i])}
    starts = [i for i in range(body_start, end_doc) if rec_start.match(fixed[i])]
    section = {}
    path = []
    for i in range(body_start, end_doc):
        if i in heads:
            lvl = C.heading_level(fixed[i]); txt = C.heading_text(fixed[i])
            pj = i - 1
            while pj > body_start and not fixed[pj].strip(): pj -= 1
            if lvl is None and path and pj in heads: path[-1] = path[-1] + ' ' + txt   # [opt] dong noi tiep tieu de
            else: lvl = 1 if lvl is None else lvl; path = path[:lvl] + [txt]
        section[i] = ' > '.join(path)

    # [31o] cfg.renumber_label(line, seq, section) -> dong nhan moi (danh so 1..N toan tai lieu + ghi chu SGK); ghi log 'renumber'; nhan goc giu o %[source_label]
    C._orig_label = {}
    if hasattr(C, 'renumber_label'):
        for seq, i in enumerate(starts, 1):
            mm = re.match(r'^\\textbf\{(Ví~dụ|Ví dụ|Bài|Câu)[~ ]+(\d+(?:\.\d+)*)', norm_bold(fixed[i]))
            if mm: C._orig_label[i] = '%s %s' % (mm.group(1).replace('~', ' '), mm.group(2))
            new = C.renumber_label(fixed[i], seq, section[i])
            if new != fixed[i]:
                log.append((i + 1, 'renumber', fixed[i], new)); fixed[i] = new

    def block_end(i):
        j = i + 1
        while j < end_doc and j not in heads and j not in starts:
            j += 1
        while fixed[j - 1].strip() == '':
            j -= 1
        return j  # exclusive

    blocks = []  # (kind, start, end)
    for s in starts:
        blocks.append(('ex', s, block_end(s)))
    # ly thuyet: doan sau heading, truoc record dau tien / heading ke
    for h in sorted(heads):
        j = h + 1
        while j < end_doc and fixed[j].strip() == '':
            j += 1
        if j < end_doc and j not in heads and j not in starts:
            blocks.append(('lt', j, block_end(j)))
    blocks.sort(key=lambda b: b[1])
    opt_re = getattr(C, 'OPTION_RES', DEFAULT_OPT_RES)
    RID = {}
    if getattr(C, 'ID_SCHEME', '') == 'by_kind' and not hasattr(C, 'make_id'):
        RID, C._kind_info = assign_by_kind(C, fixed, [b for b in blocks if b[0] == 'ex'], section, rec_start, sol_line, opt_re)
        install_kind_defaults(C, C._kind_info)
    rid_of = lambda s_: RID.get(s_) or _rid(C, rec_start.match(fixed[s_]), section[s_])

    # ---- 2b. [opt] tu suy co: source_fix_applied, figures_redrawn, format-fix buoc 1 ----
    def rid_at(idx):
        own = [b for b in blocks if b[0] == 'ex' and b[1] <= idx < b[2]]
        if not own: return None
        return rid_of(own[0][1])
    pkg = pathlib.Path(C.OUT_DIR); auto_info = {}
    if C._auto['SOURCE_FIX_IDS'] or C._auto['EXTRA_FLAGS']:
        regs = figure_regions(fixed)
        fig_rec = {f: rid_at(a) for f, (a, b) in regs.items()}
        # [1B] bang so lieu ve lai bang tabular (tab_tex.py): khong tinh la 'sua nguon'; gan co table_redrawn cho record chua bang
        tab_lines, tab_recs = set(), set()
        for i_, l_ in enumerate(fixed):
            if l_.startswith(r'{\centering \renewcommand{\arraystretch}{1.3}%'):
                j_ = i_
                while j_ < len(fixed) and not fixed[j_].rstrip().endswith(r'\end{tabular}\par}'): j_ += 1
                k_ = j_ + 1
                while True:   # dòng nguồn (note, căn phải) / tên bảng (caption, căn giữa) ngay sau bảng, có thể cách 1 dòng trống [2B]
                    nx = k_ + 1 + (k_ + 1 < len(fixed) and fixed[k_ + 1].strip() == '')
                    if nx < len(fixed) and fixed[nx].startswith((r'{\raggedleft \textit{', r'{\centering \textit{')): k_ = nx
                    else: break
                tab_lines.update(range(i_, k_ + 1))
                r_ = rid_at(i_)
                if r_: tab_recs.add(r_)
        if C._auto['EXTRA_FLAGS']:
            for r_ in sorted(tab_recs): C.EXTRA_FLAGS.setdefault(r_, []).append('table_redrawn')
        if C._auto['EXTRA_FLAGS']:
            for f, r in fig_rec.items():
                if r and 'figures_redrawn' not in C.EXTRA_FLAGS.setdefault(r, []): C.EXTRA_FLAGS[r].append('figures_redrawn')
        ffp = pkg / 'QA' / 'main_formatfix.tex'
        if C._auto['SOURCE_FIX_IDS'] and C.MODE == 'fix-source' and ffp.exists():
            before = ffp.read_text(encoding='utf-8').split('\n')
            inv = {j: i for i, js in smap.items() for j in js}
            in_fig = set()
            for (a, b) in regs.values(): in_fig.update(range(a, b + 1))
            in_fig |= tab_lines
            ch_src = changed_lines(before, src, lambda ls: any(rec_start.match(l) for l in ls))
            ch = {j for i in ch_src for j in smap.get(i, [])}
            ch = {j for j in ch if j >= body_start and j not in in_fig and fixed[j].strip()}   # [2B] bỏ dòng trống (ranh giới bảng vẽ lại)
            ids = {rid_at(j) for j in ch} - {None}
            corr = set()
            sj = pkg / 'QA' / 'source_fixes.json'
            if sj.exists(): corr = set(json.load(open(sj, encoding='utf-8')).get('figure_corrections', {}))
            ids |= {fig_rec[f] for f in corr if fig_rec.get(f)}
            C.SOURCE_FIX_IDS = ids
            # [2B] sua trong khoi ly thuyet (vd. bo chu le) hop le; chi bao dong sua khong thuoc record/ly thuyet nao
            in_lt = lambda j: any(b[0] != 'ex' and b[1] <= j < b[2] for b in blocks)
            outside = sorted(j + 1 for j in ch if rid_at(j) is None and not in_lt(j) and fixed[j].strip() and j not in heads)   # [1B] dong tieu de muc khong phai noi dung record
            auto_info['source_fix_lines_outside_records'] = outside
    if C._auto['PRIOR_FORMAT_FIXES']:
        C.PRIOR_FORMAT_FIXES = auto_prior_format_fixes(C, pkg, rec_start,
                                                       [(rec_start.match(fixed[b[1]]).group(0), rid_of(b[1])) for b in blocks if b[0] == 'ex'])

    # ---- 3. dung file dau ra -----------------------------------------
    out, records, seen, lt_n = [], [], set(), 0
    sha = hashlib.sha256(pathlib.Path(C.SOURCE_DOCX_SHA_FROM).read_bytes()).hexdigest() \
        if getattr(C, 'SOURCE_DOCX_SHA_FROM', None) else C.SOURCE_SHA256
    header = [f'%[source_file: {C.SOURCE_FILE}]', f'%[source_sha256: {sha}]',
              f'%[latex_base: {C.LATEX_BASE}]', f'%[converter: {C.CONVERTER}]',
              f'%[mode: {C.MODE}]', '%[record_format: mathdb.sty v1.1 (SKILL V3.2 muc 8)]',
              f'%[format_fixes_total: {len(log) + sum(getattr(C, "PRIOR_FORMAT_FIXES", {}).values())}]', f'%[built_at: {C.BUILT_AT}]']
    pre = [l for l in fixed[:body_start] if not l.startswith('%[')]
    pre.insert(next(k for k, l in enumerate(pre) if l.startswith(r'\begin{document}')),
               r'\usepackage{mathdb}')
    out += header + pre
    k = body_start; bi = 0
    fix_lines = {}
    for n, code, *_ in log:
        fix_lines.setdefault(n, []).append(code)
    while k < len(fixed):
        if bi < len(blocks) and blocks[bi][1] == k:
            kind, a, b = blocks[bi]; bi += 1
            nfix = sum(len(fix_lines.get(x + 1, [])) for x in range(a, b))
            if kind == 'lt':
                lt_n += 1
                rid = f'{C.ID_PREFIX}.LT{lt_n:02d}'
                out += [r'\begin{lythuyet}{%s}' % rid, f'%[id: {rid}]',
                        f'%[source_lines: {a + 1}-{b}]', f'%[section: {section[a]}]',
                        f'%[format_fixes: {nfix}]']
                out += fixed[a:b] + [r'\end{lythuyet}']
                records.append(dict(id=rid, kind='lythuyet', section=section[a],
                                    source_lines=f'{a + 1}-{b}', format_fixes=nfix,
                                    stem_tex='\n'.join(fixed[a:b]), solution_tex=''))
                k = b; continue
            m = rec_start.match(fixed[a])
            label = f"{m.group(1).replace('~', ' ')} {m.group(2)}"   # [3.2B] nhan go '~' (Ví~dụ)
            label = C._orig_label.get(a, label)   # [31o] nhan goc cua nguon (vd 'Bài 4.5') khi da danh so lai
            rid = rid_of(a)
            assert rid not in seen, ('trung id', rid); seen.add(rid)
            body = fixed[a:b]
            sol = [x for x, l in enumerate(body) if sol_line.match(l)]
            text = '\n'.join(body)
            has_opts = all(re.search(o, text, re.M) for o in opt_re)
            qtype = 'trac_nghiem_4pa' if has_opts else 'tu_luan'
            ans, ans_from = '', 'none'
            mu = re.search(UNDERLINE_RE, text)
            md = re.search(getattr(C, 'ANSWER_RE', DEFAULT_ANSWER_RE), text)
            ans_md = (md.group(1) or md.group(2)) if md else ''
            ans_mu = (mu.group(1) or mu.group(2)) if mu else ''
            if md: ans, ans_from = ans_md, 'loigiai'
            elif mu: ans, ans_from = ans_mu, 'underline'
            if hasattr(C, 'answer_for'):   # [3.2B] hook: dap an gach chan dang \underline{\textbf{X}}, 'Đáp án: ...'
                r_ = C.answer_for(rid, text)
                if r_: ans, ans_from = r_
            _A = getattr(C, 'ANSWERS', None) or {}   # [11d] db.py: ANSWERS = {'TLN01': '10', 'DS02': 'a)Đ b)S c)Đ d)S'} (khóa = ID đủ hoặc đuôi ID)
            _v = _A.get(rid, _A.get(rid.split('.')[-1]))
            if _v: ans, ans_from = (_v if isinstance(_v, (tuple, list)) else (str(_v), 'loigiai'))
            if hasattr(C, 'qtype_for'): qtype = C.qtype_for(rid, qtype)
            inferred = False
            if not ans and qtype == 'tra_loi_ngan' and getattr(C, 'AUTO_ANSWER', True):   # [31h] dap an TLN o phan de
                v_ = tln_answer(text)
                if v_: ans, ans_from = v_, 'loigiai'
            if not ans and sol and getattr(C, 'AUTO_ANSWER', True):   # [24l]
                r_ = answer_from_solution(qtype, '\n'.join(body[:sol[0]]), '\n'.join(body[sol[0]:]))
                if r_: ans, ans_from = r_; inferred = ans_from in ('loigiai_khop_phuong_an', 'loigiai_ket_luan')
            nfix += getattr(C, 'PRIOR_FORMAT_FIXES', {}).get(rid, 0)   # [4B] format-fix da lam o buoc truoc (format_fix.py)
            imgs = [pathlib.Path(x).name for x in re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]*)\}', text)]
            flags = []
            if nfix: flags.append('format_fix_applied')
            if rid in C.SOURCE_FIX_IDS: flags.append('source_fix_applied')
            flags += C.EXTRA_FLAGS.get(rid, [])
            if inferred: flags.append('answer_inferred')
            if ans_md and ans_mu and ans_md != ans_mu: flags.append('answer_conflict'); print(f'CẢNH BÁO {rid}: lời giải chọn {ans_md}, gạch chân {ans_mu} (answer_conflict)')
            no_sol_ok = _nse(C)(rid)
            if not sol and not no_sol_ok: flags.append('needs_user_check')
            if sol and not no_sol_ok and not any(l.strip() and not l.lstrip().startswith('%') and '\\end{loigiai}' not in l
                                                 for l in body[sol[0] + 1:]):
                flags.append('loi_giai_rong')   # [31h] chi co tieu de 'Lời giải', khong co noi dung
            if qtype == 'dung_sai' and not ans and 'dung_sai_thieu_ket_luan' not in flags: flags.append('dung_sai_thieu_ket_luan')   # [V4] khong tu suy dap an
            meta = dict(id=rid, source_file=C.SOURCE_FILE, source_label=label,
                        source_lines=f'{a + 1}-{b}', section=section[a], grade=C.GRADE,
                        chapter=C.CHAPTER, question_type=qtype,
                        role='vi_du' if m.group(1).replace('~', ' ') == 'Ví dụ' else 'bai_tap',
                        answer=ans, answer_from=ans_from, images=', '.join(imgs), mode=C.MODE,
                        format_fixes=nfix, status='complete' if (sol or no_sol_ok) else 'incomplete',
                        canonical='yes', qa_flags=','.join(flags))
            if hasattr(C, 'dup_info'):
                can, dup = C.dup_info(rid)
                meta['canonical'] = can
                if dup:
                    meta = {**{k: v for k, v in meta.items() if k not in ('status', 'canonical', 'qa_flags')},
                            'status': meta['status'], 'canonical': can, 'duplicate_of': dup, 'qa_flags': meta['qa_flags']}
            if hasattr(C, 'role_for'):
                meta['role'] = C.role_for(rid, m)
            _dp = getattr(C, 'DEPENDS_ON', None) or {}   # [16f] db.py: DEPENDS_ON = {'TN01': 'LT01 (dữ kiện chung)', ...} (khóa = ID đủ hoặc đuôi ID; giá trị bắt đầu bằng đuôi ID thì máy thêm ID_PREFIX) -> %[depends_on: ID (lý do)]
            _dv = _dp.get(rid) or _dp.get(rid.split('.')[-1])
            if _dv: meta['depends_on'] = re.sub(r'(^|, )([A-Z]+\d+(?:_\d+)?)(?=[ ,)]|$)', lambda m_: m_.group(1) + C.ID_PREFIX + '.' + m_.group(2), str(_dv))
            # [V4 2026-10-23c] muc cho quyet / loi nguon ghi ngay trong record (thay QA/REPORT.md): cfg SOURCE_ISSUES = {'TN01': 'mo ta', ...}
            _si = getattr(C, 'SOURCE_ISSUES', {}) or {}
            _v = _si.get(rid) or _si.get(rid.split('.')[-1])
            if _v and (rid in _DACHON(C) or rid.split('.')[-1] in _DACHON(C)): _v = None   # [06k] nguoi dung da chon A (spec nhom2)
            if _v: meta['source_issue'] = _v
            out.append(r'\begin{ex}{%s}' % rid)
            out += [f'%[{key}: {val}]' for key, val in meta.items()]
            if sol:
                s0 = sol[0]
                out += body[:s0] + [r'\begin{loigiai}'] + body[s0:] + [r'\end{loigiai}']
            else:
                out += body
            out.append(r'\end{ex}')
            records.append(dict(meta, kind='ex', stem_tex='\n'.join(body[:sol[0]] if sol else body),
                                solution_tex='\n'.join(body[sol[0]:]) if sol else ''))
            k = b; continue
        out.append(fixed[k]); k += 1

    (out_dir / 'main.tex').write_text('\n'.join(out), encoding='utf-8')
    (out_dir / 'tools').mkdir(exist_ok=True)   # [opt] provenance: ban cong cu da dung
    for n_ in ('mathdb_convert.py', 'check_db.py', 'pack.py', 'mathdb.sty'):
        f_ = pathlib.Path(__file__).resolve().parent / n_
        if f_.exists() and f_.resolve() != (out_dir / 'tools' / n_).resolve(): shutil.copy(f_, out_dir / 'tools' / n_)

    # ---- 4. kiem tra --------------------------------------------------
    wrap = re.compile(r'^(\\begin\{(ex|lythuyet|loigiai)\}|\\end\{(ex|lythuyet|loigiai)\}|%\[[a-z_0-9]+: .*\]$|\\usepackage\{(?:lib/)?mathdb\})')
    stripped = [l for l in out if not wrap.match(l)]
    expect = [l for l in fixed if not l.startswith('%[')]
    same = stripped == expect
    lint = {}
    for i, l in enumerate(fixed[body_start:end_doc], body_start + 1):
        for code, pat in LINT.items():
            if pat.search(l): lint.setdefault(code, []).append(i)
    n_math_src = sum(l.count(r'\(') for l in src)
    n_math_out = sum(l.count(r'\(') for l in fixed)
    n_img_src = sum(l.count(r'\includegraphics') for l in src)
    n_img_out = sum(l.count(r'\includegraphics') for l in out)
    rep = dict(records=sum(r['kind'] == 'ex' for r in records),
               theory_blocks=sum(r['kind'] == 'lythuyet' for r in records),
               body_equals_source_plus_fixes=same, lint_remaining=lint,
               inline_math_source=n_math_src, inline_math_output=n_math_out,
               images_source=n_img_src, images_output=n_img_out,
               format_fixes=len(log),
               prior_format_fixes=sum(getattr(C, 'PRIOR_FORMAT_FIXES', {}).values()),
               auto_derived=[k for k, v in C._auto.items() if v], **auto_info,
               source_fix_records=sorted(C.SOURCE_FIX_IDS),
               figures_redrawn_records=sorted(r for r, f in C.EXTRA_FLAGS.items() if 'figures_redrawn' in f),
               format_fixes_by_code={c: sum(1 for x in log if x[1] == c) for c in sorted({x[1] for x in log})})
    (out_dir / 'QA').mkdir(exist_ok=True)
    json.dump(rep, open(out_dir / 'QA' / 'check_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(out_dir / 'QA' / getattr(C, 'FORMAT_FIXES_MD', 'FORMAT_FIXES.md'), 'w', encoding='utf-8') as fh:
        fh.write(f'# FORMAT FIXES — {C.SOURCE_FILE}\n\nSửa lỗi soạn thảo theo SKILL V3.2 mục 3; không đổi nội dung toán.\n'
                 f'Số dòng là số dòng trong `{C.LATEX_BASE}`.\n\n| # | Dòng | Mã | Trước | Sau |\n|---|---|---|---|---|\n')
        for idx, (n, code, old, new) in enumerate(sorted(log, key=lambda x: x[0]), 1):
            e = lambda t: t.replace('|', '\\|')
            fh.write(f'| {idx} | {n} | `{code}` | `{e(old)}` | `{e(new)}` |\n')
    json.dump([{k2: v for k2, v in r.items()} for r in records],
              open(out_dir / 'records.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return rep


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main(sys.argv[1])
