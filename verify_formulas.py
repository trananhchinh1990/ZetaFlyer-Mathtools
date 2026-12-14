"""Doi chieu TOAN BO cong thuc MathType voi anh xem truoc cua Word (SKILL V3.2 muc 6).

Dung: python3 verify_formulas.py src.docx outdir
- Lay moi doi tuong Equation.DSMT4 (bo nhanh mc:Fallback), giai MTEF (OLE hoac anh WMF neu OLE rong).
- Xuat anh xem trước (WMF/EMF) va dung LaTeX tung cong thuc (1 trang/cong thuc).
- Ghep cap [anh Word | LaTeX] thanh cac trang so sanh cmp_XX.png (50 cong thuc/trang) de xem bang mat.
Can: LibreOffice (soffice), XeLaTeX, poppler (pdftoppm), Pillow, numpy, lxml; mtef_conv.py, wmf_mtef.py cung thu muc.
"""
import sys, os, json, zipfile, subprocess, glob, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mtef_conv as M, wmf_mtef as WM
from lxml import etree
from PIL import Image, ImageDraw
import numpy as np

NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'mc': 'http://schemas.openxmlformats.org/markup-compatibility/2006',
      'o': 'urn:schemas-microsoft-com:office:office', 'v': 'urn:schemas-microsoft-com:vml',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
W = '{%s}' % NS['w']; MC = '{%s}' % NS['mc']; RID = '{%s}id' % NS['r']


def main(docx, out):
    out = pathlib.Path(out); (out / 'prev').mkdir(parents=True, exist_ok=True); (out / 'tex').mkdir(exist_ok=True)
    z = zipfile.ZipFile(docx)
    x = etree.fromstring(z.read('word/document.xml'))
    rels = {r.get('Id'): 'word/' + r.get('Target') for r in etree.fromstring(z.read('word/_rels/document.xml.rels'))}
    items = []
    for ob in x.iter(W + 'object'):
        if any(a.tag == MC + 'Fallback' for a in ob.iterancestors()): continue
        ole = ob.find('.//o:OLEObject', NS)
        if ole is None or ole.get('ProgID') != 'Equation.DSMT4': continue
        pv = rels[ob.find('.//v:imagedata', NS).get(RID)]
        data = z.read(rels[ole.get(RID)])
        try: d = M.eqbody(data) if len(data) and 'Equation Native' in M.CFB(data).streams() else None
        except Exception: d = None
        src = 'ole'
        if d is None: d = WM.wmf_mtef(z.read(pv)); src = 'wmf'
        tex = M.mtef_to_latex(d)[0]
        k = len(items) + 1
        (out / 'prev' / f'{k:03d}.{pv.split(".")[-1]}').write_bytes(z.read(pv))
        items.append({'k': k, 'ole': rels[ole.get(RID)], 'src': src, 'preview': pv, 'tex': tex})
    json.dump(items, open(out / 'items.json', 'w'), ensure_ascii=False, indent=0)
    pre = (r'\documentclass{article}\usepackage[paperwidth=17cm,paperheight=4cm,margin=2mm]{geometry}'
           r'\usepackage{fontspec}\setmainfont{Liberation Serif}\usepackage{amsmath,amssymb,mathtools}'
           r'\pagestyle{empty}\setlength{\parindent}{0pt}\begin{document}' '\n')
    (out / 'all.tex').write_text(pre + '\n'.join(r'\(%s\)\newpage' % it['tex'] for it in items) + '\n\\end{document}\n', encoding='utf8')
    subprocess.run(['xelatex', '-interaction=nonstopmode', 'all.tex'], cwd=out, stdout=subprocess.DEVNULL)
    subprocess.run(['pdftoppm', '-r', '110', '-png', 'all.pdf', 'tex/t'], cwd=out)
    prev = sorted(glob.glob(str(out / 'prev' / '*.wmf')) + glob.glob(str(out / 'prev' / '*.emf')))
    for _ in range(8):   # LibreOffice chi chuyen mot phan moi lan goi
        miss = [p for p in prev if not os.path.exists(os.path.splitext(p)[0] + '.png')][:120]
        if not miss: break
        subprocess.run(['soffice', '--headless', '--convert-to', 'png'] + [os.path.basename(m) for m in miss],
                       cwd=out / 'prev', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)

    def crop(p):
        im = Image.open(p).convert('L'); a = np.array(im); ys, xs = np.where(a < 190)
        return im if len(xs) == 0 else im.crop((max(0, xs.min() - 3), max(0, ys.min() - 3), xs.max() + 4, ys.max() + 4))

    def fit(im, Wd, H):
        s = min(Wd / im.width, H / im.height, 1.6); return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
    nd = len(str(len(items)))
    rows = []
    for it in items:
        k = it['k']
        p = fit(crop(out / 'prev' / f'{k:03d}.png'), 420, 72)
        t = fit(crop(out / 'tex' / f't-{k:0{nd}d}.png'), 420, 72)
        h = max(p.height, t.height) + 8
        R = Image.new('RGB', (900, h), 'white'); dr = ImageDraw.Draw(R); dr.text((2, 2), str(k), fill='red')
        R.paste(p.convert('RGB'), (40, 4)); R.paste(t.convert('RGB'), (480, 4))
        dr.line([(470, 0), (470, h)], fill=(180, 180, 180)); dr.line([(0, h - 1), (900, h - 1)], fill=(220, 220, 220))
        rows.append(R)
    for n, s in enumerate(range(0, len(rows), 50), 1):
        part = rows[s:s + 50]; half = (len(part) + 1) // 2; cols = [part[:half], part[half:]]
        sh = Image.new('RGB', (1810, max(sum(r.height for r in c) for c in cols)), (120, 120, 120))
        for ci, c in enumerate(cols):
            y = 0
            for r in c: sh.paste(r, (ci * 910, y)); y += r.height
        sh.save(out / f'cmp_{n:02d}.png')
    print(len(items), 'formulas;', n, 'comparison sheets in', out)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main(sys.argv[1], sys.argv[2])
