#!/usr/bin/env python3
"""taomau.py — [31l] TẠO CA KIỂM NHỎ từ đề vừa chuyển (kho kiểm thử lớn dần theo mỗi đề, không giữ cả file).

Tầng 1 (kiemthu/nho/<tên>/): một câu của docx -> docx NHỎ (chỉ các đoạn của câu đó + ảnh/OLE nó dùng, vài chục KB)
        + chuan.tex = kết quả walk.py + format_fix (đã được người dùng duyệt qua gói giao).
        hoặc ca hàm (kiemthu/nho/<tên>.json): đầu vào chữ -> đầu ra (tln_answer, sol_line).
Tầng 2 (kiemthu/hinh/<tên>/): ảnh gốc + spec đã nắn (spec_r.yaml của figflow) + chuan.tex = TikZ geo_tikz dựng ra.

Dùng (máy chọn ca, model không viết tay):
  python3 taomau.py tudong --docx SRC.docx --goi OUT/<tên>_V2 --ma 4_4      # sau khi người dùng duyệt gói
     chọn: câu có sửa nguồn (source_fix_applied), câu có cờ lạ, câu có nhãn MathType nổi, câu đầu mỗi loại (TN/DS/TLN/VD/B…),
           mọi hình loại 6; ca hàm: dòng đáp án TLN, các dạng tiêu đề "Lời giải". Bỏ ca trùng (cùng mã băm kết quả).
  python3 taomau.py doan --docx SRC.docx --tu 'chữ đầu đoạn' [--so 3] --ten TÊN      # một ca tay (hiếm khi cần)
  python3 taomau.py gon                                                             # [24b] ảnh giữ chỗ cho ca tầng 1 cũ
Mỗi ca ghi `loai` tài liệu (de_thi / ly_thuyet / bai_tap — scan.loai_tai_lieu). Chạy: kiemthu.py.
"""
import argparse, copy, hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile, zipfile

from lxml import etree as ET

T = pathlib.Path(__file__).resolve().parent
K = T / 'kiemthu'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKGR = '{http://schemas.openxmlformats.org/package/2006/relationships}'
START = re.compile(r'^\s*(Câu|Bài tập|Bài|Ví dụ)\s*(\d+)\s*[:.]')   # [22a] + Bài tập N
HEAD = re.compile(r'^\s*(PHẦN|Phần|DẠNG|Dạng|[IVX]+\.)\s')


def ptext(e): return ''.join(t.text or '' for t in e.iter(W + 't')).replace('\xa0', ' ')


def mini_docx(src, idx, dst):
    """docx chỉ giữ các phần tử thân idx (đoạn/bảng) + sectPr; bỏ ảnh/OLE không dùng."""
    z = zipfile.ZipFile(src)
    doc = ET.fromstring(z.read('word/document.xml')); body = doc.find(W + 'body'); kids = list(body)
    sect = kids[-1] if kids and kids[-1].tag == W + 'sectPr' else None
    keep = [copy.deepcopy(kids[i]) for i in idx]
    for c in list(body): body.remove(c)
    for c in keep: body.append(c)
    if sect is not None: body.append(copy.deepcopy(sect))
    refs = {v for e in doc.iter() for k, v in e.attrib.items() if k.startswith('{%s}' % RNS)}
    rel_p = 'word/_rels/document.xml.rels'
    rels = ET.fromstring(z.read(rel_p))
    for r in list(rels):
        typ = r.get('Type', '')
        if any(t in typ for t in ('/image', '/oleObject', '/package', '/hyperlink', '/chart')) and r.get('Id') not in refs:
            rels.remove(r)
    used = set()
    for name in z.namelist():                     # mọi đích còn được rels nào đó trỏ tới
        if not name.endswith('.rels'): continue
        R = rels if name == rel_p else ET.fromstring(z.read(name))
        base = pathlib.PurePosixPath(name).parent.parent
        for r in R:
            if r.get('TargetMode') == 'External': continue
            used.add(str((base / r.get('Target', '')).as_posix()).replace('/./', '/'))
    norm = lambda p: re.sub(r'[^/]+/\.\./', '', p)
    used = {norm(u) for u in used}
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as o:
        for it in z.infolist():
            n = it.filename
            if n.startswith(('word/media/', 'word/embeddings/')) and n not in used: continue
            data = ET.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True) if n == 'word/document.xml' else \
                ET.tostring(rels, xml_declaration=True, encoding='UTF-8', standalone=True) if n == rel_p else z.read(n)
            o.writestr(it, data)


RIENG = ('word/document.xml', 'word/_rels/document.xml.rels', '[Content_Types].xml')


def tach_khung(mini, d):
    """[31l] tách phần chung (styles, numbering, settings, theme, font, header/footer…) thành kiemthu/khung/<băm>.zip dùng chung
    cho mọi ca cắt từ cùng đề; ca chỉ giữ document.xml + rels + ảnh/OLE của chính nó (mau.zip)."""
    z = zipfile.ZipFile(mini)
    own = [i for i in z.infolist() if i.filename in RIENG or i.filename.startswith(('word/media/', 'word/embeddings/'))]
    sh = sorted((i for i in z.infolist() if i not in own), key=lambda i: i.filename)
    key = hashlib.sha256(b''.join(i.filename.encode() + z.read(i.filename) for i in sh)).hexdigest()[:16]
    kp = K / 'khung' / f'{key}.zip'
    if not kp.exists():
        kp.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(kp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as o:
            for i in sh: o.writestr(i.filename, z.read(i.filename))
    with zipfile.ZipFile(d / 'mau.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as o:
        for i in own: o.writestr(i.filename, anh_giu_cho(i.filename, z.read(i.filename)))
    return key


ANH = ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tif', '.tiff', '.svg')


def anh_giu_cho(n, b):
    """[24b] Ảnh raster/SVG trong ca tầng 1 -> ảnh GIỮ CHỖ cùng định dạng, cùng cỡ, cùng mode (một màu).
    walk.py + format_fix không đọc điểm ảnh (chỉ tên file + kích thước khai trong document.xml), nên chuan.tex không đổi;
    ca nhỏ đi 10–100 lần. Ảnh hình thật để kiểm vẽ hình nằm ở tầng 2 (kiemthu/hinh/). WMF/EMF/OLE giữ nguyên (chứa MTEF)."""
    ext = pathlib.PurePosixPath(n).suffix.lower()
    if not n.startswith('word/media/') or ext not in ANH or len(b) < 2048: return b
    import io
    try:
        if ext == '.svg':
            m = re.search(rb'<svg\b[^>]*>', b)
            if not m: return b
            keep = b' '.join(re.findall(rb'\b(?:width|height|viewBox)="[^"]*"', m.group(0)))
            return b'<svg xmlns="http://www.w3.org/2000/svg" ' + keep + b'/>'
        from PIL import Image
        im = Image.open(io.BytesIO(b)); fmt = im.format; mode = im.mode
        if mode == 'P': mode = 'L'
        fill = {'1': 1, 'L': 255, 'LA': (255, 255), 'RGB': (255, 255, 255), 'RGBA': (255, 255, 255, 255), 'CMYK': (0, 0, 0, 0)}.get(mode)
        if fill is None: return b
        out = io.BytesIO(); kw = {'optimize': True} if fmt in ('PNG', 'JPEG') else {}
        if 'dpi' in im.info: kw['dpi'] = im.info['dpi']
        Image.new(mode, im.size, fill).save(out, fmt, **kw)
        return out.getvalue() if out.tell() < len(b) else b
    except Exception:
        return b


def gon(a):
    """[24b] Áp ảnh giữ chỗ cho ca tầng 1 đã có; ca nào chuan.tex không tái lập được thì giữ bản cũ."""
    tot0 = tot1 = 0; hong = []
    for d in sorted(p for p in (K / 'nho').iterdir() if (p / 'mau.zip').exists()):
        z0 = (d / 'mau.zip').read_bytes(); tot0 += len(z0)
        zi = zipfile.ZipFile(d / 'mau.zip'); tmp = d / 'mau.zip.moi'
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as o:
            for i in zi.infolist(): o.writestr(i.filename, anh_giu_cho(i.filename, zi.read(i.filename)))
        if tmp.stat().st_size >= len(z0): tmp.unlink(); tot1 += len(z0); continue
        bak = d / 'mau.zip.cu'; (d / 'mau.zip').rename(bak); tmp.rename(d / 'mau.zip')
        try: ok = run_doan(ghep(d)) == (d / 'chuan.tex').read_text(encoding='utf-8')
        except Exception: ok = False
        if ok: bak.unlink()
        else: (d / 'mau.zip').unlink(); bak.rename(d / 'mau.zip'); hong.append(d.name)
        tot1 += (d / 'mau.zip').stat().st_size
    print(f'tầng 1: {tot0 / 2**20:.1f} MB -> {tot1 / 2**20:.1f} MB' + (f'; giữ bản cũ (không tái lập): {", ".join(hong)}' if hong else ''))
    gon_khung()
    gon_hinh()


HF = re.compile(r'^word/(header|footer)\d*\.xml$')


def gon_khung():
    """[24b] Khung tầng 1: đầu/chân trang Word (walk.py không đọc; run_all bỏ hẳn) -> phần tử rỗng. Tự kiểm mọi ca dùng khung."""
    W_ = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    ca = {}
    for d in (K / 'nho').iterdir():
        if (d / 'ca.json').exists(): ca.setdefault(json.loads((d / 'ca.json').read_text(encoding='utf-8')).get('khung'), []).append(d)
    for kp in sorted((K / 'khung').glob('*.zip')):
        z = zipfile.ZipFile(kp); ns = [n for n in z.namelist() if HF.match(n) and len(z.read(n)) > 600]
        if not ns: continue
        tmp = kp.with_suffix('.moi')
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as o:
            for i in z.infolist():
                tag = 'hdr' if 'header' in i.filename else 'ftr'
                o.writestr(i.filename, (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:{tag} xmlns:w="{W_}"><w:p/></w:{tag}>').encode()
                           if i.filename in ns else z.read(i.filename))
        bak = kp.with_suffix('.cu'); kp.rename(bak); tmp.rename(kp)
        try: ok = all(run_doan(ghep(d)) == (d / 'chuan.tex').read_text(encoding='utf-8') for d in ca.get(kp.stem, []))
        except Exception: ok = False
        if ok: bak.unlink()
        else: kp.unlink(); bak.rename(kp); print('khung giữ nguyên (không tái lập):', kp.name)


CHUNG = K / 'chung'


def gon_hinh():
    """[24b] Tầng 2: file lớn (≥ 8 KB) trùng byte giữa các ca -> một bản trong kiemthu/chung/<băm>.<đuôi>; ca ghi `_chung.json`
    {đường dẫn tương đối: tên file chung}. kiemthu.py chép lại trước khi chạy ca và xóa sau (kiemthu.chung_vao).
    PNG còn lại nén không mất (oxipng, nếu có): giữ nguyên điểm ảnh, mode, kích thước, dpi — tự kiểm từng file."""
    import collections
    H = K / 'hinh'; nhom = collections.defaultdict(list); n0 = n1 = 0
    for f in sorted(H.rglob('*')):
        if f.is_file() and f.name != '_chung.json':
            n0 += f.stat().st_size
            if f.stat().st_size >= 8192 and not f.name.startswith(('chuan.', 'ca.json')):   # chuẩn (--cap-nhat ghi lại) không dùng chung
                nhom[hashlib.sha256(f.read_bytes()).hexdigest()[:16]].append(f)
    for k, fs in nhom.items():
        if len(fs) < 2: continue
        CHUNG.mkdir(exist_ok=True); ten = k + fs[0].suffix
        if not (CHUNG / ten).exists(): shutil.copy(fs[0], CHUNG / ten)
        for f in fs:
            ca = next(p for p in f.parents if p.parent == H); jp = ca / '_chung.json'
            m = json.loads(jp.read_text(encoding='utf-8')) if jp.exists() else {}
            m[f.relative_to(ca).as_posix()] = ten; jp.write_text(json.dumps(m, ensure_ascii=False, indent=1, sort_keys=True), encoding='utf-8'); f.unlink()
    for f in [*H.rglob('*.png'), *(CHUNG.glob('*.png') if CHUNG.exists() else [])]:
        nen_png(f)
    for f in [*H.rglob('*'), *(CHUNG.glob('*') if CHUNG.exists() else [])]:
        if f.is_file(): n1 += f.stat().st_size
    print(f'tầng 2: {n0 / 2**20:.1f} MB -> {n1 / 2**20:.1f} MB (kể cả kiemthu/chung/)')


def nen_png(f):
    """Nén PNG không mất; chỉ thay khi điểm ảnh/mode/cỡ/dpi giống hệt. Không có oxipng -> bỏ qua."""
    try: import oxipng
    except ImportError: return
    import io
    from PIL import Image
    b = f.read_bytes()
    try:
        nb = oxipng.optimize_from_memory(b, level=4, bit_depth_reduction=False, color_type_reduction=False,
                                         palette_reduction=False, grayscale_reduction=False)
    except Exception: return
    if len(nb) >= len(b) * 0.98: return
    a, c = Image.open(io.BytesIO(b)), Image.open(io.BytesIO(nb))
    if (a.mode, a.size, a.info.get('dpi'), a.info.get('transparency')) != (c.mode, c.size, c.info.get('dpi'), c.info.get('transparency')): return
    if a.tobytes() != c.tobytes() or (a.mode == 'P' and a.getpalette() != c.getpalette()): return
    f.write_bytes(nb)


def ghep(d):
    """ca + khung -> docx tạm (để walk.py đọc)."""
    key = json.loads((d / 'ca.json').read_text(encoding='utf-8'))['khung']
    out = pathlib.Path(tempfile.mkdtemp(prefix='tmg_')) / 'mau.docx'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as o:
        for src in (d / 'mau.zip', K / 'khung' / f'{key}.zip'):
            z = zipfile.ZipFile(src)
            for n in z.namelist(): o.writestr(n, z.read(n))
    return out


def run_doan(mini):
    """walk.py + format_fix -> thân main.tex (không dòng %[…]); dùng cho tạo chuẩn và cho kiemthu."""
    td = pathlib.Path(tempfile.mkdtemp(prefix='tm_'))
    r = subprocess.run([sys.executable, str(T / 'walk.py'), str(mini), str(td / 'o')], capture_output=True, text=True)
    if r.returncode: raise RuntimeError('walk.py lỗi: ' + (r.stdout + r.stderr)[-600:])
    sys.path.insert(0, str(T)); import format_fix
    m = td / 'o' / 'main.tex'
    format_fix.run(str(m), str(td / 'log.md'))
    t = m.read_text(encoding='utf-8')
    body = t.split('\\begin{document}', 1)[-1].split('\\end{document}')[0]
    body = re.sub(r'media/[^}]*?/', 'media/', body)
    shutil.rmtree(td, ignore_errors=True)
    return body.strip() + '\n'


def h(s): return hashlib.sha256(s.encode()).hexdigest()[:16]


def known_hashes():
    out = set()
    for p in (K / 'nho').glob('*/chuan.tex'): out.add(h(p.read_text(encoding='utf-8')))
    for p in (K / 'nho').glob('*.json'): out.add(json.loads(p.read_text(encoding='utf-8')).get('hash', ''))
    for p in (K / 'hinh').glob('*/chuan.tex'): out.add(h(p.read_text(encoding='utf-8')))
    return out


def save_doan(src, idx, name, loai, mo_ta, seen):
    d = K / 'nho' / name; tmp = pathlib.Path(tempfile.mkdtemp(prefix='tmd_')) / 'mau.docx'
    mini_docx(src, idx, tmp)
    out = run_doan(tmp)
    if h(out) in seen: return 'trùng'
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    key = tach_khung(tmp, d); (d / 'chuan.tex').write_text(out, encoding='utf-8')
    (d / 'ca.json').write_text(json.dumps({'kieu': 'doan', 'loai': loai, 'mo_ta': mo_ta, 'khung': key}, ensure_ascii=False), encoding='utf-8')
    if run_doan(ghep(d)) != out: shutil.rmtree(d); return 'LỖI: ghép khung không tái lập được'
    seen.add(h(out)); return '%d KB (khung %s dùng chung)' % ((d / 'mau.zip').stat().st_size // 1024 + 1, key[:6])


def save_ham(name, ham, vao, loai, seen):
    import kiemthu
    ra = kiemthu.HAM[ham](vao)
    key = h(ham + '\x00' + vao)
    if key in seen: return 'trùng'
    (K / 'nho').mkdir(parents=True, exist_ok=True)
    (K / 'nho' / f'{name}.json').write_text(json.dumps({'kieu': 'ham', 'ham': ham, 'vao': vao, 'ra': ra, 'loai': loai, 'hash': key},
                                                       ensure_ascii=False, indent=1), encoding='utf-8')
    seen.add(key); return f'-> {ra!r}'


def save_hinh(goi, f, name, loai, seen):
    wd = goi / 'QA' / 'figflow' / 'work' / f
    sp, img = wd / 'spec_r.yaml', goi / 'media' / 'fig' / f'{f}.png'
    if not (sp.exists() and img.exists()): return 'bỏ (không phải loại 6 hoặc thiếu spec_r)'
    import yaml
    d = K / 'hinh' / name
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    y = yaml.safe_load(sp.read_text(encoding='utf-8')); y['image_dir'] = '.'
    y['figures'] = {f: y['figures'][f]}
    (d / 'spec.yaml').write_text(yaml.safe_dump(y, allow_unicode=True, sort_keys=False), encoding='utf-8')
    shutil.copy(img, d / f'{f}.png')
    import kiemthu
    out = kiemthu.build_fig(d, f)
    if h(out) in seen: shutil.rmtree(d); return 'trùng'
    (d / 'chuan.tex').write_text(out, encoding='utf-8')
    (d / 'ca.json').write_text(json.dumps({'kieu': 'hinh', 'fig': f, 'loai': loai}, ensure_ascii=False), encoding='utf-8')
    seen.add(h(out)); return '%d KB' % (sum(p.stat().st_size for p in d.iterdir()) // 1024 + 1)


def tudong(a):
    src, goi = pathlib.Path(a.docx).resolve(), pathlib.Path(a.goi).resolve()
    recs = json.loads((goi / 'records.json').read_text(encoding='utf-8'))
    sys.path.insert(0, str(T)); import scan
    loai = scan.loai_tai_lieu(recs)
    z = zipfile.ZipFile(src); doc = ET.fromstring(z.read('word/document.xml'))
    kids = [k for k in doc.find(W + 'body') if k.tag != W + 'sectPr']
    txt = [ptext(k).strip() for k in kids]
    lv = {}                                        # (numId, ilvl) -> lvlText: nhãn Câu/Bài do Word tự đánh số
    if 'word/numbering.xml' in z.namelist():
        nb = ET.fromstring(z.read('word/numbering.xml'))
        absn = {a.get(W + 'abstractNumId'): {l.get(W + 'ilvl'): (l.find(W + 'lvlText').get(W + 'val') if l.find(W + 'lvlText') is not None else '')
                                              for l in a.findall(W + 'lvl')} for a in nb.findall(W + 'abstractNum')}
        for n in nb.findall(W + 'num'):
            an = n.find(W + 'abstractNumId')
            for il, t in absn.get(an.get(W + 'val') if an is not None else None, {}).items(): lv[(n.get(W + 'numId'), il)] = t
    def label(k):
        pr = k.find(f'{W}pPr/{W}numPr')
        if pr is None: return ''
        ni, il = pr.find(W + 'numId'), pr.find(W + 'ilvl')
        return lv.get((ni.get(W + 'val') if ni is not None else None, il.get(W + 'val') if il is not None else '0'), '').replace('%1', '1')
    is_start = [bool(START.match(label(k)) or START.match(txt[i])) for i, k in enumerate(kids)]
    starts = [i for i, b in enumerate(is_start) if b]
    ex = [r for r in recs if r['kind'] == 'ex']
    rng = {}
    if len(starts) != len(ex):
        print(f'CẢNH BÁO: {len(starts)} đầu câu trong docx ≠ {len(ex)} record — bỏ ca cắt câu (ca hàm, ca hình vẫn tạo)')
    else:
        for n, (r, j) in enumerate(zip(ex, starts)):  # thứ tự docx = thứ tự record
            nxt = next((i for i in range(j + 1, len(kids)) if is_start[i] or HEAD.match(txt[i])), len(kids))
            rng[r['id']] = list(range(j, nxt))
    float_ids = {rid for rid, idx in rng.items()
                 if any('position:absolute' in (s.get('style') or '').replace(' ', '') and 'Equation' in ET.tostring(kids[i]).decode()
                        for i in idx for s in kids[i].iter('{urn:schemas-microsoft-com:vml}shape'))}
    pick, why = [], {}
    def add(rid, w):
        if rid in rng and rid not in why: pick.append(rid); why[rid] = w
    skip = {'format_fix_applied', 'figures_redrawn', 'table_redrawn', ''}
    for r in ex:
        fl = [f for f in (r.get('qa_flags') or '').split(',') if f not in skip]
        if 'source_fix_applied' in fl: add(r['id'], 'có sửa nguồn')
        elif fl: add(r['id'], 'cờ ' + ','.join(fl))
    for rid in sorted(float_ids): add(rid, 'nhãn MathType nổi trên ảnh')
    seen_k = set()
    for r in ex:
        k = re.match(r'[A-Z_]+?(?=\d)', r['id'].split('.')[-1]).group(0)
        if k not in seen_k: seen_k.add(k); add(r['id'], f'câu đầu loại {k}')
    seen = known_hashes(); ma = a.ma
    print(f'loại tài liệu: {loai}')
    for rid in pick[:a.toi_da]:
        tail = rid.split('.')[-1]
        print(f'  nho/{ma}_{tail}: {why[rid]} · ' + save_doan(src, rng[rid], f'{ma}_{tail}', loai, f'{ma} {tail}: {why[rid]}', seen))
    import kiemthu
    for r in ex:                                   # ca hàm: đáp án TLN, tiêu đề "Lời giải"
        if r.get('question_type') == 'tra_loi_ngan':
            m = re.search(r'(?m)^.*(?:Đáp~?án|Đáp~?số|Trả~?lời)\s*:.*$', (r.get('stem_tex', '') + '\n' + r.get('solution_tex', '')))
            if m: print(f"  nho/{ma}_tln_{r['id'].split('.')[-1]}.json · " + save_ham(f"{ma}_tln_{r['id'].split('.')[-1]}", 'tln_answer', m.group(0), loai, seen))
    v1 = goi.parent / goi.name.replace('_V2', '_V1') / 'main.tex'
    if v1.exists():
        sols = sorted({l for l in v1.read_text(encoding='utf-8').split('\n') if 'Lời' in l[:120] and 'giải' in l[:200] and len(l) < 200})
        for i, l in enumerate(sols):
            print(f'  nho/{ma}_sol{i}.json · ' + save_ham(f'{ma}_sol{i}', 'sol_line', l, loai, seen))
    plan = goi.parent.parent / 'cfg'
    for f in sorted(p.name for p in (goi / 'QA' / 'figflow' / 'work').iterdir()) if (goi / 'QA' / 'figflow' / 'work').exists() else []:
        print(f'  hinh/{ma}_{f}: ' + save_hinh(goi, f, f'{ma}_{f}', loai, seen))


def doan(a):
    src = pathlib.Path(a.docx).resolve(); z = zipfile.ZipFile(src)
    doc = ET.fromstring(z.read('word/document.xml')); kids = [k for k in doc.find(W + 'body') if k.tag != W + 'sectPr']
    i = next((i for i, k in enumerate(kids) if a.tu in ptext(k)), None)
    if i is None: print('LỖI: không thấy đoạn chứa', repr(a.tu)); sys.exit(1)
    print(save_doan(src, list(range(i, min(i + a.so, len(kids)))), a.ten, a.loai, a.mo_ta, known_hashes()))


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('tudong'); p.add_argument('--docx', required=True); p.add_argument('--goi', required=True)
    p.add_argument('--ma', required=True); p.add_argument('--toi-da', type=int, default=12)
    p = sub.add_parser('doan'); p.add_argument('--docx', required=True); p.add_argument('--tu', required=True)
    p.add_argument('--so', type=int, default=1); p.add_argument('--ten', required=True)
    p.add_argument('--loai', default='?'); p.add_argument('--mo-ta', default='')
    sub.add_parser('gon')                          # [24b] ảnh giữ chỗ cho ca tầng 1 cũ (tự kiểm tái lập)
    a = ap.parse_args()
    sys.path.insert(0, str(T))
    {'tudong': tudong, 'doan': doan, 'gon': gon}[a.cmd](a)


if __name__ == '__main__': main()
