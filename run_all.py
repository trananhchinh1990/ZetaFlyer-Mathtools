#!/usr/bin/env python3
"""run_all.py — chay tron quy trinh Word (MathType) -> LaTeX cho MathDB (SKILL V3.2).

Dung:
  python3 run_all.py SRC.docx WORDPRINT.pdf OUTDIR [--name TEN_GOI] [--config cfg.json] [--approve]

  WORDPRINT.pdf : ban in tu chinh Word (Microsoft Print to PDF), nen kho A4.
  --config      : (tuy chon) JSON:
      {"override":     {"FIG056": {"image": "anh.png", "crop": [x0,y0,x1,y1], "width_pt": 270}},
       "manual_boxes": {"FIG068": [15, [314,393,488,531]]},          # toa do pt tren trang in
       "bbt_tex":      "bbt_tex.py"}                                   # module co BBT={FIG: tikz}, FIXES=[...]
  --approve     : sau khi DA XEM het trang so sanh cong thuc, ghi cac mau cau truc moi vao approved_features.json

Dau ra trong OUTDIR/<TEN_GOI>/ : main.tex, main.pdf, media/fig, QA/ (REPORT.md la bao cao chinh), tools/;
OUTDIR/review/ : trang so sanh cong thuc moi (cmp_XX.png), contact sheet hinh va BBT.
"""
import argparse, csv, difflib, hashlib, json, os, pathlib, re, shutil, subprocess, sys, zipfile
from collections import Counter

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import mtef_conv as M          # noqa: E402
import wmf_mtef as WM          # noqa: E402
import walk                    # noqa: E402
import pdfclips                # noqa: E402
import numpy as np             # noqa: E402
from PIL import Image, ImageDraw   # noqa: E402
from lxml import etree         # noqa: E402
from pypdf import PdfReader    # noqa: E402

NS = dict(walk.NS)
W = '{%s}' % NS['w']; MC = '{%s}' % NS['mc']; RID = '{%s}id' % NS['r']
WPG = '{%s}wgp' % NS['wpg']
DPI = 300; S = DPI / 72


def log(*a):
    print('[run_all]', *a, flush=True)


# ---------------------------------------------------------------- 1. cong thuc: dac trung cau truc
def formula_items(docx):
    """Moi doi tuong Equation.DSMT4 (bo Fallback): (stt, ole, nguon, anh xem truoc, mtef, trong_nhom)."""
    z = zipfile.ZipFile(docx)
    x = etree.fromstring(z.read('word/document.xml'))
    rels = {r.get('Id'): 'word/' + r.get('Target') for r in etree.fromstring(z.read('word/_rels/document.xml.rels'))}
    items = []
    for ob in x.iter(W + 'object'):
        if any(a.tag == MC + 'Fallback' for a in ob.iterancestors()): continue
        ole = ob.find('.//o:OLEObject', NS)
        if ole is None or ole.get('ProgID') != 'Equation.DSMT4': continue
        im = ob.find('.//v:imagedata', NS)
        pv = rels.get(im.get(RID)) if im is not None else None
        data = z.read(rels[ole.get(RID)])
        try: d = M.eqbody(data) if len(data) and 'Equation Native' in M.CFB(data).streams() else None
        except Exception: d = None
        src = 'ole'
        if d is None:
            if pv and pv.lower().endswith('.emf') and walk.emf_blank(z.read(pv)):
                items.append({'k': len(items) + 1, 'ole': rels[ole.get(RID)], 'src': 'empty', 'preview': pv, 'mtef': None,
                              'in_group': False, 'empty': True}); continue
            d = WM.wmf_mtef(z.read(pv)) if pv else None; src = 'wmf'
        items.append({'k': len(items) + 1, 'ole': rels[ole.get(RID)], 'src': src, 'preview': pv, 'mtef': d,
                      'in_group': any(a.tag == WPG for a in ob.iterancestors())})
    return z, items


def features(ast):
    f = set()
    def rec(n):
        if n.tag == M.RT.TMPL: f.add('T%d:%d' % (n.value['selector'], n.value.get('variation', 0)))
        elif n.tag == M.RT.EMBELL: f.add('E%d' % n.value.get('embell', -1))
        elif n.tag == M.RT.PILE: f.add('PILE')
        elif n.tag == M.RT.MATRIX: f.add('MATRIX%dx%d' % (n.value.get('rows', 0), n.value.get('cols', 0)))
        elif n.tag == M.RT.CHAR:
            cp = n.value.get('mtcode')
            if cp is not None and cp > 127: f.add('C%04X' % cp)
            tf = n.value.get('typeface', 0)
            if tf < 128: f.add('F%d' % tf)
            if n.value.get('opt', 0) & 0x08: f.add('NUDGE')
        for c in n.children: rec(c)
    rec(ast)
    return f


def render_pairs(z, items, out):
    """Trang so sanh [anh Word | LaTeX] cho danh sach cong thuc."""
    out = pathlib.Path(out); (out / 'prev').mkdir(parents=True, exist_ok=True); (out / 'tex').mkdir(exist_ok=True)
    if not items: return 0
    for i, it in enumerate(items, 1):
        it['i'] = i
        (out / 'prev' / f'{i:03d}.{it["preview"].split(".")[-1]}').write_bytes(z.read(it['preview']))
    pre = (r'\documentclass{article}\usepackage[paperwidth=17cm,paperheight=4cm,margin=2mm]{geometry}'
           r'\usepackage{fontspec}\setmainfont{Liberation Serif}\usepackage{amsmath,amssymb,mathtools}'
           r'\pagestyle{empty}\setlength{\parindent}{0pt}\begin{document}' '\n')
    (out / 'all.tex').write_text(pre + '\n'.join(r'\(%s\)\newpage' % it['tex'] for it in items) + '\n\\end{document}\n', encoding='utf8')
    subprocess.run(['xelatex', '-interaction=nonstopmode', 'all.tex'], cwd=out, stdout=subprocess.DEVNULL)
    subprocess.run(['pdftoppm', '-r', '110', '-png', 'all.pdf', 'tex/t'], cwd=out)
    prev = sorted(p for p in (out / 'prev').iterdir() if p.suffix in ('.wmf', '.emf'))
    for _ in range(10):
        miss = [p.name for p in prev if not p.with_suffix('.png').exists()][:120]
        if not miss: break
        subprocess.run(['soffice', '--headless', '--convert-to', 'png'] + miss, cwd=out / 'prev',
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    nd = len(str(len(items)))

    def crop(p):
        im = Image.open(p).convert('L'); a = np.array(im); ys, xs = np.where(a < 190)
        return im if len(xs) == 0 else im.crop((max(0, xs.min() - 3), max(0, ys.min() - 3), xs.max() + 4, ys.max() + 4))

    def fit(im, w, h):
        s = min(w / im.width, h / im.height, 1.6); return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
    rows = []
    for it in items:
        i = it['i']
        p = fit(crop(out / 'prev' / f'{i:03d}.png'), 420, 72); t = fit(crop(out / 'tex' / f't-{i:0{nd}d}.png'), 420, 72)
        h = max(p.height, t.height) + 8
        R = Image.new('RGB', (900, h), 'white'); dr = ImageDraw.Draw(R); dr.text((2, 2), str(it['k']), fill='red')
        R.paste(p.convert('RGB'), (40, 4)); R.paste(t.convert('RGB'), (480, 4))
        dr.line([(470, 0), (470, h)], fill=(180, 180, 180)); dr.line([(0, h - 1), (900, h - 1)], fill=(220, 220, 220))
        rows.append(R)
    n = 0
    for n, s in enumerate(range(0, len(rows), 50), 1):
        part = rows[s:s + 50]; half = (len(part) + 1) // 2; cols = [part[:half], part[half:]]
        sh = Image.new('RGB', (1810, max(sum(r.height for r in c) for c in cols)), (120, 120, 120))
        for ci, c in enumerate(cols):
            y = 0
            for r in c: sh.paste(r, (ci * 910, y)); y += r.height
        sh.save(out / f'cmp_{n:02d}.png')
    return n


# ---------------------------------------------------------------- 2. hinh: dinh vi tren ban in
def align(exp, cands, cost, skip_c, skip_f):
    """Quy hoach dong: ghep danh sach hinh (theo thu tu tai lieu) voi ung vien (theo thu tu doc)."""
    n, m = len(exp), len(cands); INF = 1e18
    D = [[INF] * (m + 1) for _ in range(n + 1)]; B = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] == INF: continue
            if i < n and j < m:
                v = D[i][j] + cost(exp[i], cands[j])
                if v < D[i + 1][j + 1]: D[i + 1][j + 1] = v; B[i + 1][j + 1] = ('M', i, j)
            if j < m and D[i][j] + skip_c < D[i][j + 1]: D[i][j + 1] = D[i][j] + skip_c; B[i][j + 1] = ('C', i, j)
            if i < n and D[i][j] + skip_f < D[i + 1][j]: D[i + 1][j] = D[i][j] + skip_f; B[i + 1][j] = ('F', i, j)
    i, j = n, m; pairs = {}; miss = []
    while (i, j) != (0, 0):
        t, pi, pj = B[i][j]
        if t == 'M': pairs[pi] = pj
        elif t == 'F': miss.append(pi)
        i, j = pi, pj
    return pairs, miss


def contains(a, b, tol=1.0):
    return a[0] <= b[0] + tol and a[1] <= b[1] + tol and a[2] >= b[2] - tol and a[3] >= b[3] - tol


def gap(a, b):
    dx = max(0, max(a[0], b[0]) - min(a[2], b[2])); dy = max(0, max(a[1], b[1]) - min(a[3], b[3]))
    return max(dx, dy)


def figure_candidates(pages):
    """Khung clip ngoai cung >= 60 pt + khung ghep tu cac manh clip ke nhau (hinh khong co khung ngoai)."""
    cands = []
    for o in pages:
        u = []
        for c in o['clips']:
            w, h = c[2] - c[0], c[3] - c[1]
            if w >= 30 and h >= 30 and w < 560 and h < 760:
                r = [round(v, 1) for v in c]
                if not any(all(abs(r[i] - q[i]) < 1.5 for i in range(4)) for q in u): u.append(r)
        outer = [r for r in u if not any(q is not r and contains(q, r) and (q[2] - q[0]) * (q[3] - q[1]) > (r[2] - r[0]) * (r[3] - r[1]) for q in u)]
        # cum cac manh sat nhau (khe <= 10 pt)
        groups = [[r] for r in outer if (r[2] - r[0]) >= 60 and (r[3] - r[1]) >= 60]   # chi ghep manh hinh, khong ghep khung cong thuc
        merged = True
        while merged:
            merged = False
            for a in range(len(groups)):
                for b in range(a + 1, len(groups)):
                    if any(gap(p, q) <= 10 for p in groups[a] for q in groups[b]):
                        groups[a] += groups[b]; groups.pop(b); merged = True; break
                if merged: break
        for r in outer:   # khung rieng le (>= 60 pt)
            w, h = r[2] - r[0], r[3] - r[1]
            if w >= 60 and h >= 60: cands.append({'page': o['page'], 'box': r, 'w': w, 'h': h, 'composite': False})
        for g in groups:  # khung ghep: chi la ung vien BO SUNG, quy hoach dong tu chon
            if len(g) < 2: continue
            box = [min(r[0] for r in g), min(r[1] for r in g), max(r[2] for r in g), max(r[3] for r in g)]
            w, h = box[2] - box[0], box[3] - box[1]
            if w >= 60 or h >= 60: cands.append({'page': o['page'], 'box': box, 'w': w, 'h': h, 'composite': True})
    cands.sort(key=lambda c: (c['page'], round(c['box'][1] / 20), c['box'][0]))
    return cands


def stroke_clusters(o, exclude, G=5):
    st = [s for s in o['strokes'] if (s[2] - s[0]) < 560 and not any(contains(b, s, 2) for b in exclude)]
    cl = [list(s) for s in st]
    changed = True
    while changed:
        changed = False
        for i in range(len(cl)):
            for j in range(i + 1, len(cl)):
                a, b = cl[i], cl[j]
                if not (a[0] > b[2] + G or a[2] < b[0] - G or a[1] > b[3] + G or a[3] < b[1] - G):
                    cl[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]; cl.pop(j); changed = True; break
            if changed: break
    return cl


def group_info(docx):
    """Nhom hinh wpg (BBT) theo thu tu tai lieu: kich thuoc + o cong thuc kem toa do (quy ve he toa do nhom ngoai cung,
    ghep phep bien doi off/ext/chOff/chExt qua tung grpSp long nhau)."""
    z = zipfile.ZipFile(docx)
    x = etree.fromstring(z.read('word/document.xml'))
    rels = {r.get('Id'): 'word/' + r.get('Target') for r in etree.fromstring(z.read('word/_rels/document.xml.rels'))}
    A = '{%s}' % NS['a']; WPGN = '{%s}' % NS['wpg']; WPS = '{%s}' % NS['wps']

    def latex_of(ob):
        ole = ob.find('.//o:OLEObject', NS)
        if ole is None: return None
        data = z.read(rels[ole.get(RID)])
        try:
            if len(data) and 'Equation Native' in M.CFB(data).streams(): return M.convert_formula(data)[0]
            im = ob.find('.//v:imagedata', NS); return WM.wmf_to_latex(_tmp(z, rels[im.get(RID)]))[0]
        except Exception: return None

    def child_tf(g, tf):
        xf = g.find(WPGN + 'grpSpPr/' + A + 'xfrm')
        if xf is None: return tf
        gv = lambda tag, k: int(xf.find(A + tag).get(k)) if xf.find(A + tag) is not None else None
        ox, oy, ex, ey = gv('off', 'x'), gv('off', 'y'), gv('ext', 'cx'), gv('ext', 'cy')
        cx, cy, cex, cey = gv('chOff', 'x'), gv('chOff', 'y'), gv('chExt', 'cx'), gv('chExt', 'cy')
        if None in (ox, oy, ex, ey, cx, cy) or not cex or not cey: return tf
        sx, sy = ex / cex, ey / cey
        loc = (sx, sy, ox - cx * sx, oy - cy * sy)
        return (tf[0] * loc[0], tf[1] * loc[1], tf[0] * loc[2] + tf[2], tf[1] * loc[3] + tf[3])

    def walk_group(g, tf, cells):
        tf2 = child_tf(g, tf)
        for ch in g:
            tag = ch.tag
            if tag == WPGN + 'grpSp': walk_group(ch, tf2, cells)
            elif tag == WPS + 'wsp':
                xf = ch.find(WPS + 'spPr/' + A + 'xfrm')
                off = xf.find(A + 'off') if xf is not None else None; ext = xf.find(A + 'ext') if xf is not None else None
                if off is None: continue
                X = tf2[0] * int(off.get('x')) + tf2[2]; Y = tf2[1] * int(off.get('y')) + tf2[3]
                H = tf2[1] * int(ext.get('cy')) if ext is not None else 0
                for ob in ch.iter(W + 'object'):
                    if any(a.tag == MC + 'Fallback' for a in ob.iterancestors()): continue
                    cells.append({'x': X, 'y': Y, 'h': H, 'tex': latex_of(ob)})

    out = []
    for d in x.iter(W + 'drawing'):
        wg = d.find('.//wpg:wgp', NS)
        if wg is None or any(a.tag == MC + 'Fallback' for a in d.iterancestors()): continue
        ext = d.find('.//wp:extent', NS)
        cells = []
        walk_group(wg, (1.0, 1.0, 0.0, 0.0), cells)
        out.append({'w': int(ext.get('cx')) / 12700, 'h': int(ext.get('cy')) / 12700, 'cells': cells})
    return out


_TMPD = None
def _tmp(z, name):
    global _TMPD
    import tempfile
    if _TMPD is None: _TMPD = tempfile.mkdtemp()
    p = os.path.join(_TMPD, os.path.basename(name)); open(p, 'wb').write(z.read(name)); return p


def tex_value(t):
    """Gia tri so cua mot o BBT (de kiem tra hang x tang dan); None neu khong phai so."""
    if t is None: return None
    s = t.replace(' ', '')
    if s in (r'-\infty',): return -1e18
    if s in (r'+\infty', r'\infty'): return 1e18
    m = re.fullmatch(r'(-?)\\frac\{(\d+)\}\{(\d+)\}', s)
    if m: return (-1 if m.group(1) else 1) * int(m.group(2)) / int(m.group(3))
    m = re.fullmatch(r'-?\d+(\.\d+)?', s)
    if m: return float(s)
    return None


def check_bbt_xrow(g):
    """Hang x cua BBT phai tang chat. Tra ve (cac o hang x theo thu tu trai->phai, loi hay khong)."""
    lab = [c for c in g['cells'] if c['tex'] and c['tex'].strip() == 'x']
    if not lab: return None, False
    yc = lambda c: c['y'] + c['h'] / 2
    y0 = yc(lab[0]); tol = max(lab[0]['h'] * 0.5, 1)
    row = sorted([c for c in g['cells'] if c is not lab[0] and abs(yc(c) - y0) <= tol], key=lambda c: c['x'])
    vals = [tex_value(c['tex']) for c in row]
    nums = [v for v in vals if v is not None]
    bad = any(b <= a for a, b in zip(nums, nums[1:]))
    return [c['tex'] for c in row], bad


# ---------------------------------------------------------------- 3. dung ban cuoi
def remove_bg(img):
    a = np.asarray(img.convert('RGB')).astype(float)
    vals, cnt = np.unique(a.reshape(-1, 3).astype(int), axis=0, return_counts=True)
    bg = vals[cnt.argmax()].astype(float)
    v = np.clip((a / np.maximum(bg, 1)).min(2), 0, 1)
    r_bg = np.abs(a - v[..., None] * bg).max(2); vw = a.min(2) / 255.0; r_w = np.abs(a - vw[..., None] * 255).max(2)
    colored = int(((r_bg > 45) & (r_w > 45)).sum())
    if colored > 50: return img, tuple(int(x) for x in bg), colored
    return Image.fromarray((v * 255).round().astype(np.uint8), 'L'), tuple(int(x) for x in bg), colored


def header_footer(docx):
    z = zipfile.ZipFile(docx)
    x = etree.fromstring(z.read('word/document.xml'))
    rels = {r.get('Id'): 'word/' + r.get('Target') for r in etree.fromstring(z.read('word/_rels/document.xml.rels'))}
    sect = x.find(W + 'body/' + W + 'sectPr')
    res = {}
    for kind in ('header', 'footer'):
        ref = [r for r in sect.findall(W + kind + 'Reference') if r.get(W + 'type') in ('default', None)]
        if not ref: continue
        hx = etree.fromstring(z.read(rels[ref[0].get(RID)]))
        parts = []; jc = 'L'; state = None; instr = ''
        _WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
        _ph = int(sect.find(W + 'pgSz').get(W + 'h')) * 635   # twip -> EMU
        def _skip(p):   # [22a] chu lap / chu cu trong dau-chan trang: nhanh mc:Fallback (ban VML trung lap)
            for a in p.iterancestors():   # va khung neo lech > nua trang (nam ngoai vung dau/chan trang, khong in ra)
                if a.tag == MC + 'Fallback': return True
                if a.tag == _WP + 'anchor':
                    v = a.find(_WP + 'positionV/' + _WP + 'posOffset')
                    if v is not None and abs(int(v.text or 0)) > _ph // 2: return True
            return False
        for p in hx.iter(W + 'p'):
            if _skip(p): continue
            j = p.find(W + 'pPr/' + W + 'jc')
            if j is not None: jc = {'center': 'C', 'right': 'R', 'end': 'R'}.get(j.get(W + 'val'), 'L')
            for r in p.iter(W + 'r'):
                if next(r.iterancestors(W + 'p'), None) is not p: continue   # [22a] run cua doan long (textbox) -> xu ly o doan do, khong lap
                fc = r.find(W + 'fldChar')
                if fc is not None:
                    t = fc.get(W + 'fldCharType')
                    if t == 'begin': state = 'instr'; instr = ''
                    elif t == 'separate':
                        state = 'result'
                        f = instr.strip().split()[0].upper() if instr.strip() else ''
                        bold = r.find(W + 'rPr/' + W + 'b') is not None
                        val = {'PAGE': r'\thepage', 'NUMPAGES': r'\pageref*{LastPage}'}.get(f, '')
                        if val: parts.append(r'\textbf{%s}' % val if bold else val)
                    elif t == 'end': state = None
                    continue
                it = r.find(W + 'instrText')
                if it is not None and state == 'instr': instr += it.text or ''; continue
                if state == 'result': continue
                for t in r.findall(W + 't'):
                    s = walk.Conv.esc(t.text or '')
                    if r.find(W + 'rPr/' + W + 'b') is not None and s.strip(): s = r'\textbf{%s}' % s
                    parts.append(s)
        txt = ''.join(parts).strip()
        if txt: res[kind] = (jc, txt)
    pg = sect.find(W + 'pgSz'); mar = sect.find(W + 'pgMar')
    tw = lambda v: int(v) / 567
    res['geometry'] = (r'paperwidth=%.2fcm,paperheight=%.2fcm,top=%.2fcm,bottom=%.2fcm,left=%.2fcm,right=%.2fcm,'
                       r'headheight=15pt,headsep=4pt,footskip=16pt') % (
        tw(pg.get(W + 'w')), tw(pg.get(W + 'h')), tw(mar.get(W + 'top')), tw(mar.get(W + 'bottom')),
        tw(mar.get(W + 'left')), tw(mar.get(W + 'right')))
    res['page_pt'] = (int(pg.get(W + 'w')) / 20, int(pg.get(W + 'h')) / 20)
    return res


def text_diff(docx, tex):
    x = etree.fromstring(zipfile.ZipFile(docx).read('word/document.xml'))
    FIGTAGS = (MC + 'Fallback', WPG, '{%s}wpc' % NS['wpc'], '{urn:schemas-microsoft-com:vml}group')
    bia = lambda a: a.tag == W + 'sdt' and any(g.get(W + 'val') == 'Cover Pages' for g in a.findall(W + 'sdtPr/' + W + 'docPartObj/' + W + 'docPartGallery'))   # [26a] trang bìa bỏ có chủ ý
    bad = lambda e: any(a.tag in FIGTAGS or bia(a) for a in e.iterancestors())   # chu trong hinh (cat tu ban in) khong tinh
    paras = []
    for p in x.iter(W + 'p'):
        if bad(p): continue
        hid = lambda e: e.getparent() is not None and e.getparent().find(W + 'rPr/' + W + 'vanish') is not None   # [3.2B] chu an
        paras.append(''.join(e.text or '' for e in p.iter(W + 't') if not bad(e) and not hid(e) and [a for a in e.iterancestors() if a.tag == W + 'p'][0] is p))
    split = lambda t: re.sub(r'(?<=[a-zà-ỹđ])(?=[A-ZÀ-ỸĐ])|(?<=\d)(?=[^\W\d_])|(?<=[^\W\d_])(?=\d)', ' ', t)
    src_txt = ' '.join(paras).replace('ℝ', 'R')   # [4B] walk.esc: ℝ -> \mathbb{R}, ①.. -> \textcircled{n}
    src_txt = re.sub('[\u2460-\u2473]', lambda m: ' %d ' % (ord(m.group(0)) - 0x245F), src_txt)
    Sw = re.findall(r'[^\W_]+', split(src_txt).lower())   # [V3.1D] tinh ca chu so
    body = tex[tex.index('\\begin{document}'):]
    b = re.sub(r'\\\(.*?\\\)', ' ', body, flags=re.S); b = re.sub(r'\\includegraphics\[[^\]]*\]\{[^}]*\}', ' ', b)
    b = re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', ' ', b, flags=re.S)
    b = re.sub(r'(?m)^%.*$', ' ', b)
    b = re.sub(r'\\(textbf|textit|underline)\{', '', b); b = re.sub(r'\\[a-zA-Z]+\*?(\[[^\]]*\])?', ' ', b)
    b = b.replace('{', '').replace('}', '')
    O = re.findall(r'[^\W_]+', split(b).lower())
    sm = difflib.SequenceMatcher(None, Sw, O, autojunk=False)
    miss = [' '.join(Sw[a:bb]) for t, a, bb, c, d in sm.get_opcodes() if t in ('delete', 'replace')]
    return len(Sw), miss


HARMLESS_UNKNOWN = {'sym_decoded', 'hidden_empty_drawing', 'vanish_text_skipped', 'body/bookmarkEnd', 'body/bookmarkStart', 'body/sectPr', 'p/bookmarkStart', 'field_includepicture', 'field_empty', 'banner_heading', 'header_dedup'}   # [22a]


def _words(t):
    t = re.sub(r'\\\(.*?\\\)', ' ', t, flags=re.S)
    t = re.sub(r'\\[a-zA-Z]+\*?(\[[^\]]*\])?', ' ', t)
    return [w for w in re.findall(r'[^\W\d_]{2,}', t.lower())]


def _pdf_words(pdf):
    """[24l] chu tung trang bang poppler `pdftotext -bbox` (~0.1 s/33 trang; pdfplumber ~10 s). -> [(w, h, [word dict])]"""
    import html as _h
    t = subprocess.run(['pdftotext', '-bbox', str(pdf), '-'], capture_output=True, text=True, check=True).stdout
    out = []
    for pm in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', t, re.S):
        ws = [{'text': _h.unescape(m.group(5)), 'x0': float(m.group(1)), 'top': float(m.group(2)),
               'x1': float(m.group(3)), 'bottom': float(m.group(4))}
              for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pm.group(3))]
        out.append((float(pm.group(1)), float(pm.group(2)), ws))
    return out


def print_questions(pdf):
    """Nhan 'Cau N' (canh trai) tren ban in: [(label, page, top)] + chu tung trang (words)."""
    qs, pw = [], {}
    for i, (W, H, ws) in enumerate(_pdf_words(pdf), 1):
        pw[i] = ws
        for k, w in enumerate(ws[:-1]):
            if w['text'] in ('Câu', 'Bài') and w['x0'] < 0.3 * W and re.match(r'^\d', ws[k + 1]['text']):
                qs.append((w['text'] + ' ' + ws[k + 1]['text'].rstrip(':.'), i, w['top']))
            elif w['text'] == 'Bài' and k + 2 < len(ws) and ws[k + 1]['text'] == 'tập' and w['x0'] < 0.3 * W \
                    and re.match(r'^\d', ws[k + 2]['text']):   # [22a] 'Bài tập N:'
                qs.append(('Bài tập ' + re.match(r'\d+', ws[k + 2]['text']).group(0), i, w['top']))
            elif w['text'] == 'Ví' and k + 2 < len(ws) and ws[k + 1]['text'] == 'dụ' and w['x0'] < 0.3 * W \
                    and re.match(r'^\d', ws[k + 2]['text']):   # [4B] tai lieu 'Ví dụ N' / 'Bài N'
                qs.append(('Ví dụ ' + ws[k + 2]['text'].rstrip(':.'), i, w['top']))
    return qs, pw


def locate(qs, page, top):
    best = None
    for q in qs:
        if (q[1], q[2]) <= (page, top + 2): best = q
    return best


def context_score(tex, fid, words_page, box):   # (khong dung de chan: hinh neo noi lam diem thap gia)
    """So khop chu ngay truoc hinh trong docx voi chu ngay tren khung cat trong ban in (bat loi cat nham trang)."""
    i = tex.find('[' + fid + ' ')
    if i < 0: return None
    tw = _words(tex[max(0, i - 400):i])[-12:]
    if len(tw) < 3: return None
    pw = [w['text'].lower() for w in words_page if box[1] - 60 <= w['bottom'] <= box[1] + 2]
    pw = set(re.findall(r'[^\W\d_]{2,}', ' '.join(pw)))
    if not pw: return None
    return sum(1 for w in set(tw) if w in pw) / len(set(tw))


def question_bundles(qs, pimg, pdf_h, figs_pos, outdir, pkgqa, all_ids=()):
    """Moi cau mot anh (cat tu ban in, tu nhan Cau N den nhan ke tiep) + QA/QUESTIONS.md."""
    outdir.mkdir(parents=True, exist_ok=True)
    num = lambda k: int(re.sub(r'\D', '', k) or 0)
    fq = {fid: locate(qs, fp, ft) for fid, (fp, ft) in figs_pos.items() if locate(qs, fp, ft)}
    fq_guess = {}
    known = sorted(fq, key=num)
    for fid in all_ids:   # hinh raster (khong cat tu ban in): suy tu hai hinh da dinh vi ke ben
        if fid in fq: continue
        prv = [k for k in known if num(k) < num(fid)]; nxt = [k for k in known if num(k) > num(fid)]
        if prv and nxt and fq[prv[-1]] == fq[nxt[0]]: fq[fid] = fq[prv[-1]]
        elif prv: fq_guess[fid] = fq[prv[-1]]
    rows = ['# Bảng tra câu ↔ trang ↔ hình (theo bản in Word)', '', 'Ghi chú: `FIGnnn(?)` = hình raster, suy vị trí từ hình kề bên, có thể thuộc câu sau.', '', '| Câu | Trang | Hình | Ảnh rà soát |', '|---|---|---|---|']
    for n, (lab, pg, top) in enumerate(qs):
        nxt = qs[n + 1] if n + 1 < len(qs) else (None, pg + 1 if pg < 999 else pg, 0)
        parts, p, y0 = [], pg, top - 4
        while True:
            img = pimg(p)
            if img is None: break
            y1 = (nxt[2] - 4) if p == nxt[1] else pdf_h
            if y1 > y0 + 5: parts.append(img.crop((0, int(y0 * S), img.width, int(y1 * S))))
            if p >= nxt[1] or p - pg > 4: break
            p += 1; y0 = 30
        figs_in = [fid for fid, q in fq.items() if q == (lab, pg, top)]
        figs_in += [fid + '(?)' for fid, q in fq_guess.items() if q == (lab, pg, top)]
        fn = '%03d_%s.png' % (n + 1, re.sub(r'[^\w-]+', '_', lab))
        if parts:
            w = 1000; ims = [im.resize((w, max(1, int(im.height * w / im.width)))) for im in parts]
            st = Image.new('RGB', (w, sum(i.height for i in ims)), 'white'); y = 0
            for im in ims: st.paste(im, (0, y)); y += im.height
            st.save(outdir / fn)
        last = p if parts else pg
        rows.append(f'| {lab} | {pg}' + (f'–{last}' if last != pg else '') + f' | {", ".join(sorted(figs_in))} | `review/by_question/{fn}` |')
    (pkgqa / 'QUESTIONS.md').write_text('\n'.join(rows) + '\n', encoding='utf8')


def sheet(images, path, w=8, tw=200, th=170):
    tiles = []
    for name, im in images:
        t = im.convert('RGB'); t.thumbnail((tw, th))
        T = Image.new('RGB', (tw + 10, th + 20), 'white'); T.paste(t, (5, 3))
        ImageDraw.Draw(T).text((5, th + 5), name, fill='red'); tiles.append(T)
    if not tiles: return
    rows = (len(tiles) + w - 1) // w
    sh = Image.new('RGB', (w * (tw + 10), rows * (th + 20)), 'white')
    for i, t in enumerate(tiles): sh.paste(t, ((i % w) * (tw + 10), (i // w) * (th + 20)))
    sh.save(path)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('docx'); ap.add_argument('pdf'); ap.add_argument('outdir')
    ap.add_argument('--name'); ap.add_argument('--config'); ap.add_argument('--approve', action='store_true')
    ap.add_argument('--no-format-fix', action='store_true')
    ap.add_argument('--features', default=str(TOOLS / 'approved_features.json'))
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding='utf8')) if a.config else {}
    out = pathlib.Path(a.outdir); work = out / '_work'; review = out / 'review'
    for d in (work, review): d.mkdir(parents=True, exist_ok=True)
    name = a.name or re.sub(r'[^\w.-]+', '_', pathlib.Path(a.docx).stem)
    pkg = out / name
    if pkg.exists(): shutil.rmtree(pkg)
    (pkg / 'media/fig').mkdir(parents=True); (pkg / 'QA').mkdir()
    decisions = []   # danh sach can nguoi dung quyet
    report = {}

    # 1. doc docx -> LaTeX tho
    log('1/7 doc docx')
    walk.main(a.docx, str(work / 'walk'))
    tex = (work / 'walk/main.tex').read_text(encoding='utf8')
    figs = json.load(open(work / 'walk/figures_pending.json', encoding='utf8'))
    eq_rows = list(csv.reader(open(work / 'walk/equations.csv', encoding='utf-8-sig')))[1:]
    report['formulas'] = len(eq_rows); report['formula_src'] = dict(Counter(r[4] for r in eq_rows))
    report['formula_errors'] = sum(1 for r in eq_rows if r[4] not in ('ole', 'wmf_preview', 'wmf_image', 'omml', 'empty'))
    unk = json.load(open(work / 'walk/unknown_tags.json', encoding='utf8'))
    unk_bad = {k: v for k, v in unk.items() if k not in HARMLESS_UNKNOWN}
    report['unknown_elements'] = unk_bad
    po = json.load(open(work / 'walk/preview_override.json', encoding='utf8')) if (work / 'walk/preview_override.json').exists() else []
    report['ole_stale_preview_used'] = len(po)
    if po:
        decisions.append('Công thức OLE khác ảnh xem trước (Word in theo ảnh) — đã dùng ảnh xem trước: '
                         + '; '.join(f'#{n}: `{a}` → `{b}`' for n, a, b in po))
    if unk_bad:
        decisions.append(f'**CHẶN** — phần tử Word chưa xử lý (có thể mất nội dung): {unk_bad}. Phải sửa walk.py/omml.py trước khi giao.')

    # 2. cong thuc: chi dua ra xem cac mau cau truc moi
    log('2/7 kiem tra cong thuc')
    z, items = formula_items(a.docx)
    approved = set(json.load(open(a.features))) if os.path.exists(a.features) else set()
    new = []; allf = set()
    for it in items:
        if it.get('empty'): it['tex'] = ''; it['new'] = []; continue
        _t = M.tex_input(it['mtef']) if it['mtef'] else None
        if _t is not None:
            it['tex'] = _t; it['new'] = []; continue
        ast = M.Parser(it['mtef']).parse().ast()
        it['tex'] = M.clean(M.latex(ast)); f = features(ast); allf |= f
        it['new'] = sorted(f - approved)
        if it['new'] or '⟦' in it['tex']: new.append(it)
    nsheets = render_pairs(z, new, review / 'formulas')
    report['formulas_new_pattern'] = len(new); report['formula_sheets'] = nsheets
    json.dump([{'k': it['k'], 'ole': it['ole'], 'new': it['new'], 'tex': it['tex']} for it in new],
              open(review / 'formulas_new.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    if new:
        decisions.append(f'Xem {nsheets} trang `review/formulas/cmp_*.png` ({len(new)} công thức có mẫu cấu trúc mới). '
                         'Khớp hết → chạy lại với `--approve` để ghi nhận mẫu.')
    if a.approve:
        json.dump(sorted(approved | allf), open(a.features, 'w'), indent=0)
        log('   da ghi nhan', len(allf - approved), 'mau moi vao', a.features)

    # 3. dinh vi hinh tren ban in Word
    log('3/7 dinh vi hinh')
    hf = header_footer(a.docx)
    rd = PdfReader(a.pdf)
    pdf_w, pdf_h = float(rd.pages[0].mediabox.width), float(rd.pages[0].mediabox.height)
    K = min(pdf_w / hf['page_pt'][0], pdf_h / hf['page_pt'][1], 1.0)
    report['print_scale'] = round(K, 4)
    if K < 0.99:
        decisions.append(f'Bản in PDF khác khổ giấy của Word (tỉ lệ {K:.3f}); nên in lại khổ A4 cho lần sau.')
    pages = [{'page': i + 1, **dict(zip(('clips', 'strokes'), pdfclips.scan(p, float(p.mediabox.height))))}
             for i, p in enumerate(rd.pages)]
    # [24l] hieu suat: render song song theo nua so trang (2 tien trinh), cache anh trang da giai ma
    npg = len(rd.pages); half = (npg + 1) // 2
    procs = [subprocess.Popen(['pdftoppm', '-r', str(DPI), '-png', '-f', str(f), '-l', str(l), a.pdf, str(work / 'p')])
             for f, l in ((1, half), (half + 1, npg)) if f <= l]
    for pr in procs:
        if pr.wait(): raise SystemExit('pdftoppm loi')
    _pfiles = sorted(work.glob('p-*.png'))
    import functools
    @functools.lru_cache(maxsize=6)
    def _pimg(pg): return Image.open(_pfiles[pg - 1]).convert('RGB')
    pimg = lambda pg: _pimg(pg).copy()

    exp = [f for f in figs if f['kind'] in ('GraphFile', 'PICTURE')]
    cands = figure_candidates(pages)

    def fcost(f, c):
        if not f.get('size_pt'): return 30
        w, h = f['size_pt']; ew, eh = K * w, K * h
        if c['composite']:
            return 8 if c['w'] <= ew + 6 and c['h'] <= eh + 6 else 200
        return abs(ew - c['w']) + abs(eh - c['h'])
    pairs, miss = align(exp, cands, fcost, 25, 80)
    boxes = {}; fig_flags = {}
    for i, j in pairs.items():
        f, c = exp[i], cands[j]; b = list(c['box'])
        if c['composite'] and f.get('size_pt'):
            b = [b[0], b[1], b[0] + K * f['size_pt'][0], b[1] + K * f['size_pt'][1]]
            fig_flags[f['id']] = 'composite_frame'
        cst = fcost(f, c)
        if cst > 20: fig_flags[f['id']] = 'size_mismatch_%d' % cst
        boxes[f['id']] = (c['page'], [b[0] - 0.3, b[1] - 0.3, b[2] + 0.3, b[3] + 0.3], 'figure')
    for i in miss: fig_flags[exp[i]['id']] = 'not_found'
    # [11d] hình vectơ (EMF/VML) không có khung clip: tìm theo CỤM NÉT trên các trang giữa hình đứng trước và hình đứng sau,
    # chọn cụm có cỡ khớp cỡ hình trong Word (lệch <= 15% mỗi chiều, và rõ hơn cụm thứ nhì); không chắc -> vẫn not_found
    _man = cfg.get('manual_boxes', {})   # [10e] khung tay cũng chặn khoảng trang (trước: chỉ khung đã ghép -> tìm nhầm sang trang 3/21, LT12)
    def _pgof(fid): return _man[fid][0] if fid in _man else (boxes[fid][0] if fid in boxes else None)
    def _pg_range(k):
        prv = [p for p in (_pgof(exp[j]['id']) for j in range(k)) if p is not None]
        nxt = [p for p in (_pgof(exp[j]['id']) for j in range(k + 1, len(exp))) if p is not None]
        return (max(prv) if prv else 1), (min(nxt) if nxt else len(pages))
    for i in sorted(miss):
        f = exp[i]
        if not f.get('size_pt') or f['id'] in cfg.get('manual_boxes', {}): continue
        ew, eh = K * f['size_pt'][0], K * f['size_pt'][1]; p0, p1 = _pg_range(i); best = []
        for o in pages[p0 - 1:p1]:
            used = [b for (pg, b, _) in boxes.values() if pg == o['page']]
            for G in (5, 12, 25):
                for c in stroke_clusters(o, used, G):
                    w, h = c[2] - c[0], c[3] - c[1]
                    d = max(abs(w - ew) / ew, abs(h - eh) / eh)
                    if d <= 0.15: best.append((d, o['page'], c))
        best.sort(key=lambda x: x[0])
        uniq = [b for b in best if not (b[1] == best[0][1] and contains([v + s for v, s in zip(best[0][2], (-8, -8, 8, 8))], b[2]))] if best else []
        if best and (not uniq or uniq[0][0] > best[0][0] + 0.05):
            d, pg, c = best[0]
            boxes[f['id']] = (pg, [c[0] - 3, c[1] - 3, c[2] + 3, c[3] + 3], 'figure'); fig_flags[f['id']] = 'auto_stroke_box'
            decisions.append(f"{f['id']}: khung cắt TỰ TÌM theo cụm nét (hình vectơ không có khung clip), trang {pg}, lệch cỡ {d:.0%} — xem `review/figures_contact.png`; sai thì khai `manual_boxes`.")

    # BBT
    groups = group_info(a.docx)
    wpg = [f for f in figs if f['kind'] == 'WPG_GROUP']
    figboxes = {}
    for fid, (pg, b, _) in boxes.items(): figboxes.setdefault(pg, []).append(b)
    bc = []
    for o in pages:
        for c in stroke_clusters(o, figboxes.get(o['page'], [])):
            w, h = c[2] - c[0], c[3] - c[1]
            if 150 < w < 420 and 40 < h < 160: bc.append({'page': o['page'], 'box': c, 'w': w, 'h': h})
    bc.sort(key=lambda c: (c['page'], c['box'][1]))
    gexp = [{'id': f['id'], 'w': g['w'], 'h': g['h']} for f, g in zip(wpg, groups)]
    bpairs, bmiss = align(gexp, bc, lambda g, c: abs(K * g['w'] - c['w']) + 0.5 * abs(K * g['h'] - c['h']), 40, 120)
    for i, j in bpairs.items():
        b = bc[j]['box']
        boxes[gexp[i]['id']] = (bc[j]['page'], [b[0] - 4, b[1] - 1.5, b[2] + 6, min(b[3] + 3, pdf_h) - 2], 'bbt')
        if b[3] + 3 > pdf_h - 25: fig_flags[gexp[i]['id']] = 'bbt_near_page_bottom'
    for i in bmiss: fig_flags[gexp[i]['id']] = 'not_found'
    for fid, (pg, b) in cfg.get('manual_boxes', {}).items():
        kind = 'bbt' if any(f['id'] == fid for f in wpg) else 'figure'
        boxes[fid] = (pg, b, kind); fig_flags[fid] = 'manual_box'

    plain = re.sub(r'\\textbf\{([^{}]*)\}', r'\1', tex)
    def cau_of(fid):
        i = plain.find('[' + fid + ' ')
        m = list(re.finditer(r'(Câu|Bài[~\s]*tập|Bài|Ví~?\s*dụ)[~\s]*(\d+)', plain[:i])) if i >= 0 else []   # [4B] Bài / Ví dụ
        return (m[-1].group(1).replace('~', ' ') + ' ' + m[-1].group(2)) if m else '?'
    for f in figs: f['cau'] = cau_of(f['id'])
    # [V3.1D] so khop chu quanh khung cat + gan so Cau theo ban in
    qs, pwords = print_questions(a.pdf)
    for f in figs:
        if f['id'] in boxes:
            pg_, b_, _ = boxes[f['id']]; q = locate(qs, pg_, b_[1])
            if q: f['cau'] = f'{q[0]}, tr.{pg_}'
    # thu tu trang phai tang theo thu tu hinh trong docx (bat loi khung tay sai trang, vd. 10b FIG122)
    order = sorted(boxes, key=lambda k: int(re.sub(r'\D', '', k) or 0))
    for k_, fid in enumerate(order):
        pg_ = boxes[fid][0]
        prv = max((boxes[o][0] for o in order[:k_]), default=0)
        nxt = min((boxes[o][0] for o in order[k_ + 1:]), default=10 ** 6)
        if not (prv <= pg_ <= nxt):
            tag = '**CHẶN** — ' if fid in cfg.get('manual_boxes', {}) else ''
            decisions.append(f'{tag}{fid}: khung cắt ở trang {pg_} nhưng hình trước ở trang {prv}, hình sau ở trang {nxt} — sai thứ tự, có thể cắt nhầm trang.')
    # 4. kiem tra BBT voi hang x
    log('4/7 kiem tra BBT')
    bbt_check = {}
    for f, g in zip(wpg, groups):
        row, bad = check_bbt_xrow(g)
        bbt_check[f['id']] = {'cau': f['cau'], 'x_row': row, 'x_not_increasing': bad}
        if row is None:
            decisions.append(f'{f["id"]} ({f["cau"]}): không tìm thấy nhãn "x" trong BBT — bảng có thể hỏng trong nguồn, cần xem bằng mắt.')
        if bad:
            decisions.append(f'{f["id"]} ({f["cau"]}): hàng x của BBT không tăng ({", ".join(row)}) — thứ tự lấy từ XML, có thể chỉ là báo động giả: XEM HÌNH trước khi kết luận lỗi nguồn.')
        if fig_flags.get(f['id']) == 'bbt_near_page_bottom':
            decisions.append(f'{f["id"]}: BBT sát/tràn chân trang trong bản in — kiểm tra có bị cắt không (có thể gửi ảnh thay thế).')

    # 5. dung ban cuoi
    log('5/7 dung ban cuoi')
    bbt_tex = {}; fixes = []
    if cfg.get('bbt_tex'):
        import importlib.util
        spec = importlib.util.spec_from_file_location('bbt_tex', cfg['bbt_tex']); mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod); bbt_tex = mod.BBT; fixes = getattr(mod, 'FIXES', [])
    override = cfg.get('override', {})
    bg_log = {}; imgs = []; colored_figs = []
    # anh raster goc (png/jpg) trong docx: dung nguyen ban (quy uoc nguoi dung), khong cat tu ban in
    zsrc = zipfile.ZipFile(a.docx); raster = {}
    for f in figs:
        if f['kind'] == 'PICTURE' and (f.get('source') or '').lower().endswith(('.png', '.jpg', '.jpeg')) \
                and f['id'] not in override and f['id'] not in cfg.get('manual_boxes', {}):
            ext = f['source'].rsplit('.', 1)[-1].lower()
            if f.get('crop'):     # [02h] Word cắt vùng hiển thị (srcRect): media/fig = vùng hiển thị (đúng như bản in); ảnh nguyên gốc giữ ở media/goc/
                (pkg / 'media/goc').mkdir(exist_ok=True); (pkg / 'media/goc' / f'{f["id"]}.{ext}').write_bytes(zsrc.read(f['source']))
                _im = Image.open(pkg / 'media/goc' / f'{f["id"]}.{ext}'); _l, _t, _r, _b = f['crop']
                _im.crop((round(_l * _im.width), round(_t * _im.height), round((1 - _r) * _im.width), round((1 - _b) * _im.height))).save(pkg / 'media/fig' / f'{f["id"]}.png')
                ext = 'png'
                decisions.append(f'{f["id"]}: Word cắt vùng hiển thị của ảnh (trái {_l:.1%}, trên {_t:.1%}, phải {_r:.1%}, dưới {_b:.1%}) — media/fig giữ vùng hiển thị, ảnh nguyên gốc ở media/goc/.')
            else:
                (pkg / 'media/fig' / f'{f["id"]}.{ext}').write_bytes(zsrc.read(f['source']))
            if ext == 'png':   # [22b] PNG có trong suốt (RGBA/LA/palette + tRNS): nền trong suốt -> TRẮNG như bản in Word
                _fp = pkg / 'media/fig' / f'{f["id"]}.png'; _im = Image.open(_fp)   # (trước: các công cụ convert('RGB') ra nền ĐEN)
                if _im.mode in ('RGBA', 'LA') or 'transparency' in _im.info:
                    (pkg / 'media/goc').mkdir(exist_ok=True)
                    if not (pkg / 'media/goc' / f'{f["id"]}.png').exists(): (pkg / 'media/goc' / f'{f["id"]}.png').write_bytes(zsrc.read(f['source']))
                    _rgba = _im.convert('RGBA'); _bg = Image.new('RGB', _rgba.size, 'white'); _bg.paste(_rgba, mask=_rgba.split()[3])
                    _bg.save(_fp); bg_log.setdefault('transparent_to_white', []).append(f['id'])
            raster[f['id']] = (f'{f["id"]}.{ext}', f['size_pt'][0] if f.get('size_pt') else None)
            imgs.append((f'{f["id"]} raw', Image.open(pkg / 'media/fig' / f'{f["id"]}.{ext}')))
    report['raster_as_is'] = len(raster)
    for fid, (pg, b, kind) in boxes.items():
        if fid in bbt_tex or fid in raster: continue
        if fid in override:
            o = override[fid]; img = Image.open(o['image']).convert('RGB').crop(tuple(o['crop']))
        else:
            img = pimg(pg).crop(tuple(int(round(v * S)) for v in b))
        im2, bg, colored = remove_bg(img)
        bg_log[fid] = {'background': bg, 'colored_px': colored, 'removed': im2.mode == 'L' and bg != (255, 255, 255)}
        im2.save(pkg / 'media/fig' / f'{fid}.png', dpi=(DPI, DPI)); imgs.append((f'{fid} p{pg}', im2))
        if colored > 50: colored_figs.append(fid)
    if colored_figs: decisions.append(f'Hình có nét màu thật (giữ màu, không bỏ nền): {", ".join(sorted(colored_figs))} — chỉ cần xem nếu muốn in đen trắng.')
    missing = []

    def rep(m):
        fid = m.group(1)
        if fid in drop: return ''
        if fid in bbt_tex:
            return '%[source_fix_applied: ' + fid + ', xem QA/SOURCE_FIXES.md]\n' + bbt_tex[fid]
        if fid in raster:
            fn, wpt = raster[fid]
            return r'\includegraphics[%svalign=t]{media/fig/%s}' % (('width=%.1fpt,' % wpt) if wpt else '', fn)
        if fid not in boxes: missing.append(fid); return m.group(0)
        w = override[fid]['width_pt'] if fid in override else (boxes[fid][1][2] - boxes[fid][1][0]) / K   # bu ti le in (K<1 khi in A4 ra Letter)
        return r'\includegraphics[width=%.1fpt,valign=t]{media/fig/%s.png}' % (w, fid)
    # [config] span_patches: thay mot doan (tu moc dau den moc cuoi) bang noi dung moi; doan cu giu lai dang chu thich %
    for sp in cfg.get('span_patches', []):
        i0 = tex.index(sp['start']); i1 = tex.index(sp['end'], i0) + len(sp['end'])
        old = tex[i0:i1]
        tex = tex[:i0] + '\n'.join('% ' + ln for ln in old.splitlines()).replace('FIG', 'fig') + '\n' + sp['new'] + tex[i1:]
    drop = set(cfg.get('drop', []))
    tex = re.sub(r'\\textit\{\[(FIG\d{3}) [^\]]*\]\}', rep, tex)
    sha = hashlib.sha256(pathlib.Path(a.docx).read_bytes()).hexdigest()
    mode = 'fix-source' if fixes else 'strict'
    tex = tex.replace('%[mode: strict]\n', f'%[source_sha256: {sha}]\n%[mode: {mode}]\n' + (f'%[source_fixes: {len(fixes)}]\n' if fixes else ''), 1)
    pre = [r'\usepackage[%s]{geometry}' % hf['geometry'], r'\usepackage{fancyhdr,lastpage}',
           r'\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{0pt}']
    # [22d] người dùng (2026-11-22): file là DỮ LIỆU — bỏ hẳn đầu/chân trang của Word (tên tác giả, SĐT, tên chương mẫu); chỉ giữ số trang
    pre.append(r'\fancyfoot[C]{\thepage}')
    if hf.get('header') or hf.get('footer'): report['header_footer_removed'] = True   # QA: đã bỏ đầu/chân trang Word
    if bbt_tex: pre.append(r'\usepackage{tkz-tab}')
    tex = tex.replace(r'\usepackage[margin=2cm]{geometry}', '\n'.join(pre), 1)
    (pkg / 'main.tex').write_text(tex, encoding='utf8')
    if not a.no_format_fix:
        import format_fix
        shutil.copy(pkg / 'main.tex', pkg / 'QA/main_strict.tex')
        ffr = cfg.get('format_fix_rules')   # [4B] luat format-fix rieng cua file (duong dan tuong doi theo file cfg)
        if ffr and not os.path.isabs(ffr): ffr = os.path.join(os.path.dirname(os.path.abspath(a.config)), ffr)
        if ffr: shutil.copy(ffr, pkg / 'QA' / os.path.basename(ffr))
        report['format_fixes'] = format_fix.run(str(pkg / 'main.tex'), str(pkg / 'QA/FORMAT_FIXES.md'), ffr)

    # QA files
    shutil.copy(work / 'walk/equations.csv', pkg / 'QA/equations.csv')
    json.dump({k: {'page': v[0], 'box_pt': [round(x, 1) for x in v[1]], 'kind': v[2], 'flag': fig_flags.get(k)}
               for k, v in sorted(boxes.items())}, open(pkg / 'QA/fig_crops.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    json.dump(bg_log, open(pkg / 'QA/background_removed.json', 'w'), indent=1)
    json.dump(bbt_check, open(pkg / 'QA/bbt_check.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    with open(pkg / 'QA/BBT_SOURCE_FORMULAS.md', 'w', encoding='utf8') as fh:
        fh.write('# Công thức MathType bên trong các BBT (mục 6.5)\n\n')
        for f in [f for f in figs if f['kind'] in ('WPG_GROUP', 'WPC_CANVAS', 'VML_GROUP')]:
            fh.write(f'## {f["id"]} ({f["kind"]}, {f["cau"]})\n\n' + ''.join(f'- `{t}`\n' for t in f.get('formulas', [])) + '\n')
    if fixes:
        with open(pkg / 'QA/SOURCE_FIXES.md', 'w', encoding='utf8') as fh:
            fh.write('# SOURCE FIXES — sửa nguồn theo yêu cầu rõ của người dùng (mục 3.1)\n\n'
                     '| # | Hình | Câu | Trước | Sau | Căn cứ | QA_FLAG |\n|---|---|---|---|---|---|---|\n')
            for i, (fid, cau, before, after, why) in enumerate(fixes, 1):
                fh.write(f'| {i} | {fid} | {cau} | {before} | {after} | {why} | `source_fix_applied` |\n')
    sheet(imgs, review / 'figures_contact.png')

    # 6. bien dich + kiem tra
    log('6/7 bien dich')
    for _ in range(2):
        subprocess.run(['xelatex', '-interaction=nonstopmode', 'main.tex'], cwd=pkg, stdout=subprocess.DEVNULL)
    lg = (pkg / 'main.log').read_text(errors='ignore')
    report['compile_errors'] = lg.count('\n!'); report['overfull'] = lg.count('Overfull')
    report['pages'] = len(PdfReader(str(pkg / 'main.pdf')).pages) if (pkg / 'main.pdf').exists() else 0
    report['source_pages'] = len(rd.pages)
    nw, miss_words = text_diff(a.docx, tex)
    report['text_words'] = nw; report['text_missing'] = len(miss_words)
    if miss_words: decisions.append(f'Text-diff: thiếu {len(miss_words)} khối chữ, ví dụ: {miss_words[:3]}')
    missing = [m_ for m_ in missing if m_ not in drop]
    if missing: decisions.append(f'Chưa có vị trí cắt cho: {missing} — cần khung tay (`manual_boxes`).')
    for fid, fl in sorted(fig_flags.items()):
        if fl and fl not in ('manual_box',) and fid not in bbt_tex and fid not in raster and fid not in drop:
            decisions.append(f'{fid} ({next((f["cau"] for f in figs if f["id"] == fid), "?")}): `{fl}` — xem `review/figures_contact.png`.')
    body = (pkg / 'main.tex').read_text(encoding='utf8'); body = body[body.index('\\begin{document}'):]
    report['lint'] = {'space_around_math': len(re.findall(r'\\\)(?=[A-Za-zÀ-ỹĐđ])|(?<=[A-Za-zÀ-ỹĐđ])\\\(', body)),
                      'math_joined': body.count(r'\)\('), 'sym_unknown': body.count('[SYM ')}
    for ext in ('aux', 'log', 'out'): (pkg / f'main.{ext}').unlink(missing_ok=True)

    # rà soát theo câu: mỗi câu một ảnh cắt từ bản in
    def pimg_safe(pg):
        try: return pimg(pg)
        except IndexError: return None
    figs_pos = {fid: (v[0], v[1][1]) for fid, v in boxes.items()}
    question_bundles(qs, pimg_safe, pdf_h, figs_pos, review / 'by_question', pkg / 'QA', [f['id'] for f in figs])
    report['questions'] = len(qs)

    # 7. dong goi + bao cao
    log('7/7 dong goi')
    final_tex = (pkg / 'main.tex').read_text(encoding='utf8')
    for f in sorted((pkg / 'media/fig').iterdir()):
        if f.name not in final_tex:   # anh khong duoc dung (vd. ban sao/hinh bi loai) -> QA/raw_unused
            (pkg / 'QA/raw_unused').mkdir(exist_ok=True); shutil.move(str(f), pkg / 'QA/raw_unused' / f.name)
    # [V4 2026-10-23c] khong chep tools/ vao goi, khong zip trung gian (goi giao do pack.py dong)
    rep_md = ['# REPORT — ' + name, '', f'Nguồn: `{pathlib.Path(a.docx).name}` · SHA-256 `{sha[:16]}…` · chế độ **{mode}**', '',
              '## Số liệu', '', '| Mục | Giá trị |', '|---|---|']
    rep_md += [f'| {k} | {v} |' for k, v in report.items()]
    rep_md += ['', '## Cần bạn quyết / xem lại', '']
    decisions.sort(key=lambda d: 0 if d.startswith('**CHẶN**') else 1)
    rep_md += [f'{i}. {d}' for i, d in enumerate(decisions, 1)] or ['(không có)']
    (pkg / 'QA/REPORT.md').write_text('\n'.join(rep_md) + '\n', encoding='utf8')
    # thu bien dich lai main.tex + media o thu muc sach (khong tao zip)
    clean = out / '_cleantest'
    if clean.exists(): shutil.rmtree(clean)
    cp = clean / name; cp.mkdir(parents=True)
    shutil.copy(pkg / 'main.tex', cp / 'main.tex'); shutil.copytree(pkg / 'media', cp / 'media')
    for _ in range(2): subprocess.run(['xelatex', '-interaction=nonstopmode', 'main.tex'], cwd=cp, stdout=subprocess.DEVNULL)
    clean_ok = (cp / 'main.pdf').exists() and (cp / 'main.log').read_text(errors='ignore').count('\n!') == 0
    log('XONG:', json.dumps({**report, 'clean_build_ok': clean_ok, 'decisions': len(decisions)}, ensure_ascii=False))
    print('\n'.join(rep_md[rep_md.index('## Cần bạn quyết / xem lại'):]))


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
