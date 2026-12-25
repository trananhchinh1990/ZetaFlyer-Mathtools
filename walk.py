"""Chuyen docx -> LaTeX bang cach doc truc tiep word/document.xml (khong dung pandoc).

- Giu thu tu: doan van, bang, textbox (nhanh mc:Choice), hinh.
- Cong thuc: OLE DSMT4 (co Equation Native) -> mtef_conv.convert_formula;
  OLE rong -> giai ma MTEF tu anh xem truoc WMF/EMF (wmf_mtef.wmf_to_latex).
- Hinh ve (pic, nhom wpg, GraphFile) -> placeholder de cat tu PDF in tu Word (buoc sau).
- Khong sua noi dung: chi doi dinh dang.
"""
import re, sys, json, pathlib, zipfile, tempfile
from lxml import etree
import mtef_conv as M
import wmf_mtef as WM
import omml as OMML

NS = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
    'wpg': 'http://schemas.microsoft.com/office/word/2010/wordprocessingGroup',
    'wps': 'http://schemas.microsoft.com/office/word/2010/wordprocessingShape',
    'wpc': 'http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'pic': 'http://schemas.openxmlformats.org/drawingml/2006/picture',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'v': 'urn:schemas-microsoft-com:vml',
    'o': 'urn:schemas-microsoft-com:office:office',
}
W = '{%s}' % NS['w']
MC = '{%s}' % NS['mc']
R_ID = '{%s}id' % NS['r']
R_EMBED = '{%s}embed' % NS['r']
R_ATTR_ID = '{%s}id' % NS['r']


def emf_blank(data):
    """[2B] Anh xem truoc EMF khong ve gi (chi header/clip/duong dan chua to) -> cong thuc rong, in ra giay trang."""
    import struct
    DRAW = set(range(2, 9)) | {43, 44, 45, 46, 47, 54, 55, 56, 62, 63, 64, 74, 76, 77, 78, 79, 80, 81, 83, 84,
                               85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97}
    PAINT_PATH = {62, 63, 64}
    i = 0; inpath = False
    try:
        while i < len(data):
            t, sz = struct.unpack_from('<II', data, i)
            if sz < 8: return False
            if t == 59: inpath = True
            elif t == 60: inpath = False
            elif t in PAINT_PATH: return False
            elif t in DRAW and not inpath: return False
            i += sz
    except Exception:
        return False
    return True


class Conv:
    def __init__(self, docx, workdir):
        self.z = zipfile.ZipFile(docx)
        self.work = pathlib.Path(workdir); self.work.mkdir(parents=True, exist_ok=True)
        rels = etree.fromstring(self.z.read('word/_rels/document.xml.rels'))
        self.rels = {r.get('Id'): 'word/' + r.get('Target') for r in rels}
        self.doc = etree.fromstring(self.z.read('word/document.xml'))
        self.eq_rows = []      # (num, source, latex, flags, status)
        self.figs = []         # placeholders for later cropping
        self.errors = []
        self.n_eq = 0
        self.unknown = {}
        self.fig_n = 0
        self.last_text = ''
        self.load_numbering()
        self.load_table_styles()

    # ---------- danh sach tu dong danh so (w:numPr) ----------
    def load_numbering(self):
        """[15B] Word auto-numbering (a), b), 1., •...) — truoc day bi bo qua lam mat nhan a) b) c) d)."""
        self.num_def = {}; self.num_count = {}
        try:
            n = etree.fromstring(self.z.read('word/numbering.xml'))
        except KeyError:
            return
        absd = {}
        for a in n.iter(W + 'abstractNum'):
            lv = {}
            for l in a.iter(W + 'lvl'):
                g = lambda t, d=None: (l.find(W + t).get(W + 'val') if l.find(W + t) is not None else d)
                rpr = l.find(W + 'rPr')
                bold = rpr is not None and rpr.find(W + 'b') is not None and rpr.find(W + 'b').get(W + 'val') not in ('0', 'false')
                lv[l.get(W + 'ilvl')] = {'fmt': g('numFmt', 'decimal'), 'text': g('lvlText', ''),
                                         'start': int(g('start', '1')), 'bold': bold}
            absd[a.get(W + 'abstractNumId')] = lv
        for num in n.iter(W + 'num'):
            a = num.find(W + 'abstractNumId')
            if a is None: continue
            lv = {k: dict(v) for k, v in absd.get(a.get(W + 'val'), {}).items()}
            for ov in num.findall(W + 'lvlOverride'):
                so = ov.find(W + 'startOverride')
                if so is not None and ov.get(W + 'ilvl') in lv:
                    lv[ov.get(W + 'ilvl')]['start'] = int(so.get(W + 'val'))
            self.num_def[num.get(W + 'numId')] = lv
        self.unknown_num = 0

    @staticmethod
    def _fmt_num(k, fmt):
        if fmt in ('lowerLetter', 'upperLetter'):
            s = ''; k0 = k
            while k0 > 0:
                k0 -= 1; s = chr(97 + k0 % 26) + s; k0 //= 26
            return s.upper() if fmt == 'upperLetter' else s
        if fmt in ('lowerRoman', 'upperRoman'):
            vals = [(1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]
            s = ''
            for v, r in vals:
                while k >= v: s += r; k -= v
            return s.upper() if fmt == 'upperRoman' else s
        return str(k)

    def list_label(self, ppr):
        if ppr is None: return ''
        np_ = ppr.find(W + 'numPr')
        if np_ is None: return ''
        nid = np_.find(W + 'numId'); il = np_.find(W + 'ilvl')
        nid = nid.get(W + 'val') if nid is not None else None
        il = il.get(W + 'val') if il is not None else '0'
        if not nid or nid == '0' or nid not in self.num_def: return ''
        lv = self.num_def[nid]
        if il not in lv: return ''
        cnt = self.num_count.setdefault(nid, {})
        cnt[il] = cnt.get(il, lv[il]['start'] - 1) + 1
        for k in list(cnt):
            if int(k) > int(il): del cnt[k]
        d = lv[il]
        if d['fmt'] == 'bullet':
            lab = r'\textbullet{}'
        elif d['fmt'] == 'none':
            return ''
        else:
            lab = d['text']
            for j in range(9):
                if '%%%d' % (j + 1) in lab:
                    jj = str(j); dj = lv.get(jj, d)
                    val = cnt.get(jj, dj['start'])
                    lab = lab.replace('%%%d' % (j + 1), self._fmt_num(val, dj['fmt']))
            lab = self.esc(lab).replace('~', ' ')
        self.n_labels = getattr(self, 'n_labels', 0) + 1
        return (r'\textbf{' + lab + '}' if d['bold'] else lab) + ' '

    # ---------- formulas ----------
    def floating_label(self, obj):
        """[31h] cong thuc MathType co v:shape 'position:absolute' nam trong doan co anh (w:drawing/v:imagedata khong phai
        cong thuc): Word ve no DE LEN anh (nhan diem O, A... cua hinh). Khong dua vao chu cua doan; ghi eq_rows
        'floating_label_dropped' (dem cong thuc van khop). Hinh ve lai se co nhan nay."""
        sh = obj.find('.//v:shape', NS)
        if sh is None or 'position:absolute' not in (sh.get('style') or '').replace(' ', ''): return False
        ole = obj.find('.//o:OLEObject', NS)
        if ole is None or not ole.get('ProgID', '').startswith('Equation'): return False
        par = next((a for a in obj.iterancestors() if a.tag == W + 'p'), None)
        if par is None or not list(par.iter(W + 'drawing')): return False
        self.n_eq += 1
        tex = ''
        try:
            tex, _ = M.convert_formula(self.z.read(self.rels[ole.get(R_ID)]))
        except Exception:
            pass
        self.eq_rows.append([self.n_eq, self.rels.get(ole.get(R_ID), ''), tex, 'floating_label_dropped', 'ole'])
        self.floating_labels = getattr(self, 'floating_labels', []) + [tex]
        return True

    def formula_from_object(self, obj):
        ole = obj.find('.//o:OLEObject', NS)
        progid = ole.get('ProgID', '') if ole is not None else ''
        img = obj.find('.//v:imagedata', NS)
        preview = self.rels.get(img.get(R_ID)) if img is not None else None
        if progid in ('GraphFile', 'PBrush') or ole is None:   # [02c] PBrush = ảnh Paint nhúng (không phải công thức)
            return self.figure(preview, 'GraphFile', self.vml_size(obj))
        target = self.rels[ole.get(R_ID)]
        self.n_eq += 1; num = self.n_eq
        data = self.z.read(target)
        try:
            if len(data) and 'Equation Native' in M.CFB(data).streams():
                tex, fl = M.convert_formula(data); src = 'ole'
                if not tex.strip(): raise ValueError('MTEF cho công thức rỗng')   # 14g: OLE có dữ liệu mà ra '' = máy không đọc được (vd Equation 3.0/MTEF v3), không được lặng lẽ để \(\)
            else:
                raise ValueError('empty OLE')
        except Exception:
            if not preview:
                self.eq_rows.append([num, target, '', 'conversion_failed', 'no preview']); self.errors.append(num)
                return r'\textbf{[LỖI CÔNG THỨC %d]}' % num
            if preview.lower().endswith('.emf') and emf_blank(self.z.read(preview)):
                # [2B] OLE rong + anh xem truoc EMF trong: doi tuong Equation rong (khong hien gi tren ban in)
                self.eq_rows.append([num, target + '|' + preview, '', 'empty_equation_dropped', 'empty'])
                return ''
            p = self.work / 'wmfprev' / pathlib.Path(preview).name
            p.parent.mkdir(exist_ok=True); p.write_bytes(self.z.read(preview))
            try:
                tex, fl = WM.wmf_to_latex(str(p)); src = 'wmf_preview'
                if tex is None: raise ValueError('no MTEF in preview')
            except Exception as e:
                self.eq_rows.append([num, target, '', 'conversion_failed', str(e)[:80]]); self.errors.append(num)
                return r'\textbf{[LỖI CÔNG THỨC %d]}' % num
        if src == 'ole' and preview and preview.lower().endswith('.wmf'):
            # [3.2B] doi chieu OLE voi MTEF trong anh xem truoc (cai Word hien thi/in ra). OLE co the bi cu (3.2B: OLE '0',
            # anh va ban in 'y=f(x)') -> dung ban xem truoc, gan co ole_stale_preview_used.
            try:
                d = WM.wmf_mtef(self.z.read(preview))
                if d is not None:
                    tp, fp = M.mtef_to_latex(d)
                    if re.sub(r'\s', '', tp) != re.sub(r'\s', '', tex):
                        self.preview_override = getattr(self, 'preview_override', []) + [(num, tex, tp)]
                        tex, fl, src = tp, list(fp) + ['ole_stale_preview_used'], 'wmf_preview'
            except Exception:
                pass
        self.eq_rows.append([num, target + ('|' + preview if src == 'wmf_preview' else ''), tex, ';'.join(fl), src])
        return r'\(' + tex + r'\)'

    def figure(self, name, kind, size=None):
        self.fig_n += 1
        code = f'FIG{self.fig_n:03d}'
        self.figs.append({'id': code, 'kind': kind, 'source': name, 'size_pt': size, 'context': self.last_text})
        return (r'\textit{[' + code + ' ' + kind.replace('_', r'\_') + ': '
                + self.esc(name or '') + ' — chờ cắt từ bản in PDF]}')

    # ---------- text ----------
    @staticmethod
    def esc(s):
        rep = {'\\': r'\textbackslash{}', '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#',
               '_': r'\_', '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
               ' ': '~'}
        # [4B] so khoanh tron (①②③, font Times khong co glyph) va ℝ go trong chu -> lenh LaTeX tuong duong
        for k in range(20): rep[chr(0x2460 + k)] = r'\textcircled{\footnotesize %d}' % (k + 1)
        rep['ℝ'] = r'\ensuremath{\mathbb{R}}'
        return ''.join(rep.get(c, c) for c in s)

    def run_children(self, run, out):
        """Duyet noi dung cua mot w:r; tra ve list cac (kind, text) theo thu tu."""
        rpr = run.find(W + 'rPr')
        fmt = set()
        if rpr is not None:
            b = rpr.find(W + 'b')
            if b is not None and b.get(W + 'val') not in ('0', 'false'): fmt.add('b')
            it = rpr.find(W + 'i')
            if it is not None and it.get(W + 'val') not in ('0', 'false'): fmt.add('i')
            u = rpr.find(W + 'u')
            if u is not None and u.get(W + 'val') not in ('none', None): fmt.add('u')
            va = rpr.find(W + 'vertAlign')   # [4B] chi so tren/duoi go bang chu (x3 -> x^3) truoc day bi mat
            if va is not None and va.get(W + 'val') in ('superscript', 'subscript'):
                fmt.add('sup' if va.get(W + 'val') == 'superscript' else 'sub')
            vn = rpr.find(W + 'vanish')
            if vn is not None and vn.get(W + 'val') not in ('0', 'false'):
                # [3.2B] chu an (w:vanish, khong in ra) - vd. chuoi danh dau '8jW|' mau trang: bo qua, dem lai
                if any(ch.tag == W + 't' and ch.text for ch in run):
                    self.unknown['vanish_text_skipped'] = self.unknown.get('vanish_text_skipped', 0) + 1
                    return
        for ch in run:
            tag = etree.QName(ch).localname
            if tag == 'rPr': continue
            if tag == 't':
                if ch.text: out.append(('text', ch.text, fmt))
            elif tag == 'tab':
                out.append(('raw', r'\quad ', fmt))
            elif tag == 'br':
                out.append(('raw', r'\leavevmode\newline ', fmt))   # [10b] \newline don le (doan trong) gay loi 'no line here to end'
            elif tag == 'object':
                if self.floating_label(ch):   # [31h] nhan MathType dat noi (position:absolute) de len anh cung doan -> la chu CUA HINH
                    continue
                out.append(('raw', self.formula_from_object(ch), fmt))
            elif tag == 'drawing':
                out.append(('raw', self.drawing(ch), fmt))
            elif tag == 'AlternateContent':
                choice = ch.find(MC + 'Choice')
                if choice is not None:
                    for d in choice.iter(W + 'drawing'):
                        # textbox (wps, khong phai nhom wpg) duoc xu ly o paragraph(), khong phai hinh
                        if d.find('.//wpg:wgp', NS) is None and d.find('.//wpc:wpc', NS) is None and d.find('.//w:txbxContent', NS) is not None:
                            break
                        out.append(('raw', self.drawing(d), fmt))
                        break
            elif tag == 'pict':
                out.append(('raw', self.pict(ch), fmt))
            elif tag in ('lastRenderedPageBreak', 'noBreakHyphen', 'softHyphen'):
                if tag == 'noBreakHyphen': out.append(('text', '-', fmt))
            elif tag == 'sym':
                ch_code = ch.get(W + 'char', '').upper()   # LibreOffice ghi chu thuong (f03d)
                font = ch.get(W + 'font', '')
                # ky hieu danh sach, da xac nhan bang ban in Word: Wingdings 9F = '•', Webdings 3D = '●'
                SYMMAP = {('Symbol', 'F0B7'): r'\textbullet{}',   # 10b: xac nhan ban in tr.11
                          ('Wingdings', 'F09F'): r'\textbullet{}', ('Wingdings', '009F'): r'\textbullet{}',
                          ('Wingdings 2', 'F096'): r'\textbullet{}',   # 2.1B: dau cham danh sach, xac nhan ban in tr.25
                          ('Wingdings 2', 'F097'): r'\textbullet{}',   # 10d LT10/11/12: dau cham dau dong (in la ⦁), xac nhan ban in L10 tr.9
                          ('Symbol', 'F044'): r'\(\Delta\)',   # 10d LT10: chu Delta trong van ban, xac nhan ban in tr.18 ('thay cho Δ')
                          ('Symbol', 'F0B9'): r'\(\neq\)',   # 10d LT10: dau khac, xac nhan ban in tr.30 ('ti so k ≠ 1')
                          ('Symbol', 'F0A5'): r'\(\infty\)',   # 10d LT11: dau vo cuc trong dang vo dinh, xac nhan ban in L11 tr.10
                          ('Wingdings', 'F0FC'): r'\(\checkmark\)',   # 10d LT12 (lint math_as_text cam \ensuremath): dau tich dau dong (✓), xac nhan ban in L12 tr.19
                          ('SymbolPS', 'F0DB'): r'\(\Leftrightarrow\)',   # 3.1.2: dau tuong duong ⇔, xac nhan ban in tr.33
                          ('Symbol', 'F0DB'): r'\(\Leftrightarrow\)',
                          ('Wingdings', 'F096'): '', ('Wingdings', 'F097'): '',   # 18.4: hoa văn trang trí hai bên chữ HẾT (không phải nội dung), xác nhận bản in tr.12
                          ('Wingdings', 'F077'): r'\(\blacklozenge\)',   # 19.3: dấu ◆ đầu dòng (Câu 16 d), xác nhận bản in tr.7
                          ('Webdings', 'F03D'): r'\ensuremath{\bullet}',
                          ('Webdings', 'F061'): r'\ensuremath{\checkmark}',
                          ('Wingdings', 'F0FE'): r'\(\mathrlap{\square}\mkern2mu\checkmark\)'}   # 4B: o tich (checked box), xac nhan ban in tr.10   # 1b VDC: dau tich, xac nhan ban in tr.42
                if (font, ch_code) in SYMMAP:
                    out.append(('raw', SYMMAP[(font, ch_code)], fmt))
                    self.unknown['sym_decoded'] = self.unknown.get('sym_decoded', 0) + 1
                else:
                    out.append(('raw', r'\textit{[SYM %s %s]}' % (font, ch_code), fmt))
                    self.unknown['sym_unknown'] = self.unknown.get('sym_unknown', 0) + 1
            elif tag in ('fldChar', 'instrText'):
                # [02c] truong Word: chi INCLUDEPICTURE (lien ket anh; ket qua = anh, duoc xu ly nhu run thuong) la vo hai;
                # truong khac (SEQ, EQ, TOC, ...) van bao unknown 'field/<TEN>' de run_all chan
                st = self.__dict__.setdefault('_fld', [])
                if tag == 'instrText':
                    if st: st[-1] += ch.text or ''
                else:
                    t = ch.get(W + 'fldCharType')
                    if t == 'begin': st.append('')
                    elif t == 'end' and st:
                        _ins = st.pop().strip().split()
                        name = (_ins or ['?'])[0].upper()
                        # [02i] truong rong (lenh chi co khoang trang, khong co gi de hien thi) la vo hai
                        k = 'field_includepicture' if name in ('INCLUDEPICTURE', 'QUOTE') else ('field_empty' if not _ins else 'field/' + name)
                        self.unknown[k] = self.unknown.get(k, 0) + 1
            else:
                self.unknown[tag] = self.unknown.get(tag, 0) + 1

    def pict(self, pc):
        """[V3.1C] Hinh VML (w:pict) dung rieng, khong thuoc nhanh mc:Fallback: placeholder + giai ma cong thuc nhan."""
        if any(a.tag == MC + 'Fallback' for a in pc.iterancestors()) or any(a.tag == W + 'object' for a in pc.iterancestors()):
            return ''
        # [25z+] w:pict chỉ có v:imagedata là ảnh WMF chứa MTEF (nhãn/công thức nội dòng): giải mã thành LaTeX, không tạo placeholder
        ims = pc.findall('.//v:imagedata', NS)
        if len(ims) == 1 and pc.find('.//{%s}OLEObject' % NS['o']) is None:
            fx = self.wmf_formula(self.rels.get(ims[0].get(R_ID), ''))
            if fx: return fx
        code = self.figure('vml', 'VML_GROUP')
        inner = []
        import copy
        for ole in pc.iter('{%s}OLEObject' % NS['o']):
            fake = etree.Element('x'); fake.append(copy.deepcopy(ole))
            inner.append(self.formula_from_object(fake))
        self.figs[-1]['formulas'] = inner
        return code

    def wmf_formula(self, tgt):
        """[V3.1C 7.3] Anh WMF chua MTEF (cong thuc MathType da bi chuyen thanh anh) -> LaTeX; None neu khong phai."""
        if not tgt.lower().endswith('.wmf'): return None
        p = self.work / 'wmfimg' / pathlib.Path(tgt).name
        p.parent.mkdir(exist_ok=True); p.write_bytes(self.z.read(tgt))
        try: tex, fl = WM.wmf_to_latex(str(p))
        except Exception: return None
        if not tex: return None
        self.n_eq += 1
        self.eq_rows.append([self.n_eq, tgt, tex, ';'.join((fl or []) + ['wmf_image']), 'wmf_image'])
        return r'\(' + tex + r'\)'

    _BAN_TOK = re.compile(r'^(CHƯƠNG|Chương|CHỦ ĐỀ|Chủ đề|PHẦN|Phần|BÀI|Bài|\d{1,2}|[A-H]|[IVX]{1,4})$')

    def banner_heading(self, d):
        """[22a] Nhom wpg CHI la bang tieu de trang tri (khung + chu, khong cong thuc, dai va det, vd. 'BÀI 01 | PHƯƠNG TRÌNH MẶT PHẲNG',
        'A | LÝ THUYẾT CẦN NHỚ', '1 | Vectơ pháp tuyến…' cua tai lieu GV Phan Nhat Linh) -> dong tieu de LaTeX, khong phai hinh.
        Dieu kien chat (mot dieu kien sai -> None, giu duong cu = hinh): khong w:object/canvas/duong cong tu do ve tay chua chu,
        rong/cao >= 3, dung MOT chu dai (>= 2 tu, >= 8 ky tu), cac chu con lai chi la tu khoa/so/chu cai danh muc."""
        g = d.find('.//wpg:wgp', NS)
        if g is None or d.find('.//wpc:wpc', NS) is not None: return None
        if any(True for ob in g.iter(W + 'object')): return None
        ext = d.find('.//wp:extent', NS)
        if ext is None or int(ext.get('cy') or 0) <= 0 or int(ext.get('cx')) / int(ext.get('cy')) < 3: return None
        texts = []
        for tb in g.iter(W + 'txbxContent'):
            if any(a.tag == MC + 'Fallback' for a in tb.iterancestors()): continue
            t = re.sub(r'\s+', ' ', ''.join(x.text or '' for x in tb.iter(W + 't'))).strip()
            if t: texts.append(t)
        longs = [t for t in texts if len(t) >= 8 and len(re.findall(r'[^\W\d_]{2,}', t)) >= 2]
        if not longs:   # [23b] tieu de NGAN '6 | Góc': dung MOT tu >= 3 chu cai + dung MOT so thu tu (1-2 chu so), <= 3 chu, khong tu khoa
            nums = [t for t in texts if re.match(r'^\d{1,2}$', t)]
            ws = [t for t in texts if re.match(r'^[^\W\d_]{3,14}$', t) and not self._BAN_TOK.match(t)]
            if len(texts) <= 3 and len(nums) == 1 and len(ws) == 1 and len(texts) == len(nums) + len(ws) + sum(1 for t in texts if t in ('|', '-', '–')):
                longs = ws
        if len(longs) != 1: return None
        title = longs[0]; toks = [t for t in texts if t != title]
        if not all(self._BAN_TOK.match(t) for t in toks): return None
        kw = next((t.upper() for t in toks if not re.match(r'^(\d{1,2}|[A-H]|[IVX]{1,4})$', t)), None)
        num = next((t for t in toks if re.match(r'^(\d{1,2}|[A-H]|[IVX]{1,4})$', t)), None)
        e = lambda x: self.esc(x)
        if kw in ('CHƯƠNG', 'CHỦ ĐỀ', 'PHẦN'):
            line = r'\textbf{%s}' % e(kw + (' ' + num if num else '') + '. ' + title)
        elif kw == 'BÀI':
            line = r'{\centering \textbf{%s}\par}' % e('BÀI' + (' ' + num if num else '') + '. ' + title)
        elif num:
            line = r'\textbf{%s}' % e(num + '. ' + title)
        else:
            line = r'{\centering \textbf{%s}\par}' % e(title)
        self.unknown['banner_heading'] = self.unknown.get('banner_heading', 0) + 1
        self.__dict__.setdefault('banner_log', []).append(' | '.join(texts) + '  ->  ' + line)
        return line

    def drawing(self, d):
        """Hinh: nhom wpg/pic -> placeholder. Textbox khong o day (xu ly o paragraph)."""
        bh = self.banner_heading(d)
        if bh is not None:   # [22a] bang tieu de trang tri -> dong tieu de rieng, dat TRUOC dong cua doan neo
            if getattr(self, 'banners', None) is not None: self.banners.append(bh); return ''
            return bh
        dp = d.find('.//wp:docPr', NS)
        if (dp is not None and dp.get('hidden') in ('1', 'true') and d.find('.//a:blip', NS) is None
                and d.find('.//wpg:wgp', NS) is None and d.find('.//wpc:wpc', NS) is None
                and d.find('.//w:txbxContent', NS) is None):
            self.unknown['hidden_empty_drawing'] = self.unknown.get('hidden_empty_drawing', 0) + 1   # 25u: hop chu an, rong (3.1.2) -> bo
            return ''
        anc = d.find('wp:anchor', NS)
        if anc is not None and getattr(self, 'floats', None) is not None:
            ph = anc.find('wp:positionH', NS)
            off = ph.findtext('wp:posOffset', namespaces=NS) if ph is not None else None
            dx = int(off) / 12700 if off else 0
            self.anchor_mode = True
            try:
                code = self.drawing_inner(d)
            finally:
                self.anchor_mode = False
            self.floats.append(r'\noindent\hspace*{%.1fpt}' % max(dx, 0) + code)
            return ''
        return self.drawing_inner(d)

    def drawing_inner(self, d):
        if d.find('.//wpc:wpc', NS) is not None:
            # [10b] canvas Word (BBT ve bang textbox + duong ke): la HINH, cat tu ban in; chu trong textbox luu o QA
            ext = d.find('.//wp:extent', NS)
            size = (int(ext.get('cx')) / 12700, int(ext.get('cy')) / 12700) if ext is not None else None
            code = self.figure('canvas', 'WPC_CANVAS', size)
            self.figs[-1]['formulas'] = ['textbox: ' + ''.join(t.text or '' for t in tb.iter(W + 't')).strip()
                                         for tb in d.iter(W + 'txbxContent')
                                         if not any(a.tag == MC + 'Fallback' for a in tb.iterancestors())]
            return code
        if d.find('.//wpg:wgp', NS) is not None:
            code = self.figure('group', 'WPG_GROUP')
            # cong thuc nam trong nhom hinh (nhanh Choice): giai ma de luu LaTeX cho bang bien thien / do thi
            inner = []
            for ob in d.iter(W + 'object'):
                if any(a.tag == MC + 'Fallback' for a in ob.iterancestors()):
                    continue
                inner.append(self.formula_from_object(ob))
            self.figs[-1]['formulas'] = inner
            return code
        blip = d.find('.//a:blip', NS)
        if blip is not None:
            tgt = self.rels.get(blip.get(R_EMBED), '')
            fx = self.wmf_formula(tgt)
            if fx is not None: return fx
            ext = d.find('.//wp:extent', NS)
            size = (int(ext.get('cx')) / 12700, int(ext.get('cy')) / 12700) if ext is not None else None
            code = self.figure(tgt, 'PICTURE', size)
            sr = d.find('.//a:srcRect', NS)       # [02h] Word cắt vùng hiển thị của ảnh (l,t,r,b = phần nghìn %): ghi lại để run_all cắt đúng
            if sr is not None:
                crop = tuple(int(sr.get(k, 0)) / 100000 for k in 'ltrb')
                if any(crop): self.figs[-1]['crop'] = crop
            return code
        return self.figure(None, 'DRAWING')

    @staticmethod
    def vml_size(obj):
        sh = obj.find('.//v:shape', NS)
        if sh is None: return None
        st = sh.get('style', '')
        unit = {'pt': 1.0, 'in': 72.0, 'cm': 72 / 2.54, 'mm': 72 / 25.4, 'px': 0.75, '': 1.0}
        def get(k):
            m = re.search(k + r':\s*([\d.]+)\s*(pt|in|cm|mm|px|)', st)
            return float(m.group(1)) * unit[m.group(2)] if m else None
        w, h = get('width'), get('height')
        return (w, h) if w and h else None

    def textboxes(self, element):
        """Tra ve danh sach paragraph element trong textbox (nhanh Choice), khong lay trong nhom wpg."""
        res = []
        for tb in element.iter(W + 'txbxContent'):
            if tb.getparent() is not None and any(a.tag == '{%s}wgp' % NS['wpg'] for a in tb.iterancestors()):
                continue
            # bo nhanh Fallback (ban VML trung lap)
            if any(a.tag == MC + 'Fallback' for a in tb.iterancestors()):
                continue
            res.append(tb)
        return res

    # [18a] đoạn CHỈ có công thức mà Word căn giữa không qua w:jc của đoạn: công thức dạng khối m:oMathPara (theo m:jc, w:jc không tác dụng), hoặc kiểu đoạn căn giữa
    _CHI_CT = re.compile(r'(?:\\\((?:(?!\\\)).)*\\\)|\\q?quad(?![A-Za-z])|[~\s.,;:])+')

    def _ct_can_giua(self, p, jc, style, line):
        if jc == 'center' or '\\(' not in line or not self._CHI_CT.fullmatch(line): return False
        if any(a.tag == W + 'tc' for a in p.iterancestors()): return False   # trong ô bảng: tabnorm lo căn cột
        M_ = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
        khoi = p.findall(M_ + 'oMathPara')
        if khoi:
            j = khoi[0].find(M_ + 'oMathParaPr/' + M_ + 'jc')
            if j is not None: return j.get(M_ + 'val') in ('center', 'centerGroup')
            if not hasattr(self, 'def_jc'):   # mặc định của tài liệu: settings.xml m:mathPr/m:defJc (không ghi = centerGroup)
                try: d = etree.fromstring(self.z.read('word/settings.xml')).find('.//' + M_ + 'defJc')
                except KeyError: d = None
                self.def_jc = d.get(M_ + 'val') if d is not None else 'centerGroup'
            return self.def_jc in ('center', 'centerGroup')
        return jc is None and self._style_jc(style) == 'center'

    def _style_jc(self, sid):
        if not hasattr(self, 'para_style'):
            self.para_style = {}
            try: st = etree.fromstring(self.z.read('word/styles.xml'))
            except KeyError: st = None
            for e in (st.iter(W + 'style') if st is not None else []):
                if e.get(W + 'type') != 'paragraph': continue
                j = e.find(W + 'pPr/' + W + 'jc'); b = e.find(W + 'basedOn')
                self.para_style[e.get(W + 'styleId')] = (j.get(W + 'val') if j is not None else None, b.get(W + 'val') if b is not None else None)
                if e.get(W + 'default') in ('1', 'true'): self.para_style[None] = self.para_style[e.get(W + 'styleId')]
        seen = set()
        while sid in self.para_style and sid not in seen:
            seen.add(sid); j, b = self.para_style[sid]
            if j: return j
            if b is None: return None
            sid = b
        return None

    def paragraph(self, p):
        """Tra ve (latex_line, [textbox_blocks])."""
        out = []
        boxes = []
        saved_floats = getattr(self, 'floats', None)
        self.floats = []
        saved_banners = getattr(self, 'banners', None); self.banners = []   # [22a]
        ppr = p.find(W + 'pPr')
        jc = None; style = None
        if ppr is not None:
            j = ppr.find(W + 'jc')
            if j is not None: jc = j.get(W + 'val')
            ps = ppr.find(W + 'pStyle')
            if ps is not None: style = ps.get(W + 'val')
        for ch in p:
            tag = etree.QName(ch).localname
            if tag == 'r':
                self.run_children(ch, out)
                # textbox nam trong run (mc:AlternateContent)
                for ac in ch.iter(MC + 'AlternateContent'):
                    choice = ac.find(MC + 'Choice')
                    if choice is None: continue
                    if choice.find('.//wpg:wgp', NS) is not None or choice.find('.//wpc:wpc', NS) is not None:
                        continue  # da xu ly nhu hinh (nhom wpg / canvas wpc)
                    tbs = [tb for tb in choice.iter(W + 'txbxContent')]
                    for tb in tbs:
                        boxes.append(tb)
            elif tag == 'hyperlink' or tag == 'fldSimple' or tag == 'smartTag' or tag == 'customXml':
                for r in ch.iter(W + 'r'):
                    self.run_children(r, out)
            elif tag in ('oMath', 'oMathPara'):
                # OMML (Word equation) -> LaTeX bang omml.py; phan tu chua ho tro -> unknown (run_all chan lai)
                M_ = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
                for om in (ch.iter(M_ + 'oMath') if tag == 'oMathPara' else [ch]):
                    tx, unk = OMML.convert(om)
                    for k, v in unk.items():
                        self.unknown['omml/' + k] = self.unknown.get('omml/' + k, 0) + v
                    self.eq_rows.append([len(self.eq_rows) + 1, 'omml', tx, 'omml_unknown' if unk else '', 'omml'])
                    out.append(('raw', '\\(' + tx + '\\)', ''))
            elif tag in ('bookmarkStart', 'bookmarkEnd', 'proofErr', 'pPr', 'commentRangeStart', 'commentRangeEnd', 'ins', 'del', 'permStart', 'permEnd'):
                continue
            else:
                self.unknown['p/' + tag] = self.unknown.get('p/' + tag, 0) + 1
        parts = []
        for kind, txt, fmt in out:
            s = txt if kind == 'raw' else self.esc(txt)
            if kind == 'text':
                if 'b' in fmt: s = r'\textbf{' + s + '}'
                if 'i' in fmt: s = r'\textit{' + s + '}'
                if 'u' in fmt: s = r'\underline{' + s + '}'
                if 'sup' in fmt: s = r'\textsuperscript{' + s + '}'
                if 'sub' in fmt: s = r'\textsubscript{' + s + '}'
            parts.append(s)
        line = ''.join(parts).replace('​', '')
        lab = self.list_label(ppr)
        if lab and line.strip(): line = lab + line.lstrip()
        if style and style.lower().startswith('heading') and line.strip():
            line = r'\textbf{' + line + '}'
        if self._ct_can_giua(p, jc, style, line): jc = 'center'   # [18a]
        if jc == 'center' and line.strip(): line = r'{\centering ' + line + r'\par}'
        elif jc in ('right', 'end') and line.strip(): line = r'\hfill ' + line
        box_blocks = list(self.floats)
        self.floats = saved_floats
        if self.banners:   # [22a] tieu de trang tri: dong rieng dung truoc noi dung doan neo
            box_blocks = ([line] if line.strip() else []) + box_blocks
            line = self.banners[0]; box_blocks = self.banners[1:] + box_blocks
        self.banners = saved_banners
        for tb in boxes:
            for bp in tb.findall(W + 'p'):
                l2, sub = self.paragraph(bp)
                box_blocks.append(l2)
                box_blocks.extend(sub)
        return line, box_blocks

    # ---------- [2B] vien bang: kieu bang (TableGrid...) + vien tung o ----------
    def load_table_styles(self):
        self.tbl_style_border = {}
        try:
            st = etree.fromstring(self.z.read('word/styles.xml'))
        except KeyError:
            return
        own = {}; base = {}
        for e in st.iter(W + 'style'):
            if e.get(W + 'type') != 'table': continue
            sid = e.get(W + 'styleId'); b = e.find(W + 'tblPr/' + W + 'tblBorders')
            own[sid] = b is not None and any(c.get(W + 'val') not in ('none', 'nil', None) for c in b)
            bo = e.find(W + 'basedOn'); base[sid] = bo.get(W + 'val') if bo is not None else None
        for sid in own:
            cur, seen, res = sid, set(), False
            while cur and cur not in seen:
                seen.add(cur)
                if own.get(cur): res = True; break
                cur = base.get(cur)
            self.tbl_style_border[sid] = res

    @staticmethod
    def _tc_has_border(tc):
        b = tc.find(W + 'tcPr/' + W + 'tcBorders')
        return b is not None and any(c.get(W + 'val') not in ('none', 'nil', None) for c in b)

    def table_bordered(self, tbl):
        tcs = [tc for tr in tbl.findall(W + 'tr') for tc in tr.findall(W + 'tc')]
        explicit = [tc for tc in tcs if tc.find(W + 'tcPr/' + W + 'tcBorders') is not None]
        visible = sum(self._tc_has_border(tc) for tc in explicit)
        b = tbl.find(W + 'tblPr/' + W + 'tblBorders')
        base = b is not None and any(e.get(W + 'val') not in ('none', 'nil', None) for e in b)
        sty = tbl.find(W + 'tblPr/' + W + 'tblStyle')
        if b is None and sty is not None and self.tbl_style_border.get(sty.get(W + 'val')): base = True   # tblBorders cua bang de len kieu bang
        if base:   # [2B] vien kieu bang co the bi vo hieu bang vien o ('nil') o MOI o
            return not (explicit and len(explicit) == len(tcs) and visible == 0)
        return bool(tcs) and visible * 2 >= len(tcs)

    def table(self, tbl):
        grid = [int(g.get(W + 'w', '0')) for g in tbl.findall(W + 'tblGrid/' + W + 'gridCol')]
        rows = []
        for tr in tbl.findall(W + 'tr'):
            cells = []
            for tc in tr.findall(W + 'tc'):
                span = tc.find(W + 'tcPr/' + W + 'gridSpan')
                n = int(span.get(W + 'val')) if span is not None else 1
                paras = []
                for ch in tc:
                    if ch.tag == W + 'p':
                        l, sub = self.paragraph(ch)
                        paras.append(l); paras.extend(sub)
                    elif ch.tag == W + 'tbl':      # [2B] bang long trong o (truoc day bi bo mat)
                        paras.append(self.table(ch))
                cells.append((n, '\\par '.join(x for x in paras if x.strip())))
            rows.append(cells)
        ncol = len(grid) or max((sum(n for n, _ in r) for r in rows), default=1)
        if ncol == 0: return ''
        # do rong cot theo ti le luoi Word, quy ve \linewidth (bang Word co the tran vao le)
        grid = grid or [1] * ncol
        tot = float(sum(grid))
        frac = [g / tot for g in grid]
        bordered = self.table_bordered(tbl)
        sub = r'-2\tabcolsep-1pt' if bordered else r'-2\tabcolsep'
        col = lambda f: r'p{\dimexpr %.4f\linewidth%s\relax}' % (f, sub)
        nested = any(a.tag == W + 'tc' for a in tbl.iterancestors())   # [2B] longtable khong long duoc trong o
        env = 'longtable' if (bordered and len(rows) > 4 and not nested) else 'tabular'
        if bordered:
            spec = '|' + '|'.join(col(f) for f in frac) + '|'
            lines = [r'\begin{%s}{%s}' % (env, spec), r'\hline']
        else:
            spec = ''.join(col(f) for f in frac)
            lines = [r'\noindent\begin{%s}{@{}%s@{}}' % (env, spec)]
        for cells in rows:
            cols = []; k = 0
            for n, content in cells:
                if n > 1:
                    f = sum(frac[k:k + n])
                    sp = (('|' if k == 0 else '') + col(f) + '|') if bordered else col(f)
                    cols.append(r'\multicolumn{%d}{%s}{%s}' % (n, sp, content))
                else:
                    cols.append(content)
                k += n
            lines.append(' & '.join(cols) + r' \\' + (r' \hline' if bordered else ''))
        lines.append(r'\end{%s}' % env)
        return '\n'.join(lines)

    def body(self):
        b = self.doc.find(W + 'body')
        blocks = []
        def khoi(cha):   # [26a] content control cấp thân: bỏ khối Trang bìa của Word, khối khác đọc phần trong
            for el in cha:
                if el.tag == W + 'sdt':
                    g = el.find(W + 'sdtPr/' + W + 'docPartObj/' + W + 'docPartGallery')
                    ct = el.find(W + 'sdtContent')
                    if (g is None or g.get(W + 'val') != 'Cover Pages') and ct is not None:
                        yield from khoi(ct)
                else:
                    yield el
        for el in khoi(b):
            tag = etree.QName(el).localname
            if tag == 'p':
                line, sub = self.paragraph(el)
                blocks.append(line); blocks.extend(sub)
            elif tag == 'tbl':
                blocks.append(self.table(el))
            elif tag == 'sectPr':
                continue
            else:
                self.unknown['body/' + tag] = self.unknown.get('body/' + tag, 0) + 1
        return blocks


def main(docx, outdir):
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    c = Conv(docx, out / '_work')
    blocks = c.body()
    text = '\n\n'.join(b for b in blocks)
    # Loi converter cu: \textbackslash bi thoat ngoac hai lan -> in "\{}" thay cho dau "\" (vi du R\{0})
    bs_fix = text.count(r'\text{\textbackslash\{\}}')
    text = text.replace(r'\text{\textbackslash\{\}}', r'\backslash ')
    for r in c.eq_rows:
        r[2] = r[2].replace(r'\text{\textbackslash\{\}}', r'\backslash ')
    print('backslash_fixes', bs_fix)
    (out / 'body.tex').write_text(text, encoding='utf8')
    head = (f'%[source_file: {pathlib.Path(docx).name}]\n'
            f'%[converter: walk.py (đọc document.xml trực tiếp) + mtef_conv + wmf_mtef]\n'
            f'%[mode: strict]\n')
    (out / 'main.tex').write_text(head + M.PRE + '\n' + text + '\n\\end{document}\n', encoding='utf8')
    with open(out / 'equations.csv', 'w', encoding='utf-8-sig', newline='') as f:
        import csv
        w = csv.writer(f); w.writerow(['stt', 'source', 'latex', 'qa_flags', 'status']); w.writerows(c.eq_rows)
    json.dump(c.figs, open(out / 'figures_pending.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    json.dump(c.unknown, open(out / 'unknown_tags.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    if getattr(c, 'banner_log', None):   # [22a] QA: bang tieu de trang tri da doi thanh tieu de
        (out / 'banner_headings.txt').write_text('\n'.join(c.banner_log) + '\n', encoding='utf8')
    ok = sum(1 for r in c.eq_rows if r[4] in ('ole', 'wmf_preview', 'wmf_image', 'omml'))
    json.dump(getattr(c, 'preview_override', []), open(out / 'preview_override.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps({'formulas': len(c.eq_rows), 'converted': ok, 'errors': len(c.errors),
                      'figures_pending': len(c.figs), 'unknown': c.unknown, 'floating_labels_dropped': getattr(c, 'floating_labels', [])}, ensure_ascii=False))


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main(sys.argv[1], sys.argv[2])
