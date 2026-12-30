#!/usr/bin/env python3
"""KHO HÌNH ĐÃ DUYỆT (kho_hinh/): gặp lại hình cũ thì dùng lại, không vẽ lại.
  python3 tools/kho_hinh.py tra  GOI --cfg CFG        (dung.py goi_y / lam tự gọi)
  python3 tools/kho_hinh.py lap  GOI FIG005 --cfg CFG [--ma <mã kho>]       (ảnh cùng dáng, máy không chắc đề: model ĐÃ đọc, số liệu + tên điểm giống hệt -> lắp bản đã duyệt; vẫn phải qua so sánh)
  python3 tools/kho_hinh.py bac  GOI FIG005 --cfg CFG --loai nhan --loi "<lời người dùng>"   (người dùng chê hình: chạy TRƯỚC khi sửa; `them` tự ghép bản đã sửa -> kho_hinh/so_loi/)
  python3 tools/kho_hinh.py so_loi                                        (đếm lỗi theo loại, tỉ lệ hình lấy từ kho)
  python3 tools/kho_hinh.py vt                                            (bảo trì: điền vân tay dáng cho mục còn thiếu, tính từ bản vẽ đã duyệt)
  python3 tools/kho_hinh.py them GOI --cfg CFG --nguon MÃ --duyet "<lời duyệt của người dùng>" [--bo FIG002,FIG005]   (chỉ sau khi NGƯỜI DÙNG duyệt)
Mọi đường vẽ đều lưu: dung.py -> khai báo + TikZ; đường khác -> chính bản TikZ/bảng (lắp lại bằng figplan `cat: kho`, chỉ khi đúng đề).
TRÙNG (ảnh gốc giống từng điểm ảnh VÀ đề giống) -> lắp đúng hình đã duyệt. TRÙNG DÁNG (ảnh đã đổi cỡ / nén / cắt lề, đề giống, chỉ MỘT hình khớp) -> cũng lắp. GẦN TRÙNG (ảnh giống, đề khác) -> dựng lại từ khai báo cũ,
phải đọc lại đề và duyệt. Ảnh chỉ NA NÁ -> chỉ chỉ chỗ tham khảo, không lắp. Kho không chứa ảnh gốc, không chứa nguyên văn đề (đề chỉ lưu mã băm);
khai báo dựng hình và ghi chú goc_sai / bo_qua CÓ nhắc lại giả thiết."""
import sys, os, re, json, hashlib, pathlib, tempfile, yaml
from PIL import Image

H_ = pathlib.Path(__file__).resolve().parent
KHO = pathlib.Path(os.environ.get('MATHDB_KHO') or H_ / 'kho_hinh')


def _dung():
    m = sys.modules.get('__main__')
    if m is not None and str(getattr(m, '__file__', '')).endswith('dung.py'): return m
    import dung
    return dung


def van_tay(png):
    """(mã ảnh theo điểm ảnh, dhash 256 bit, tỉ lệ rộng/cao) — không đổi khi tệp được lưu lại"""
    im = Image.open(png).convert('RGBA'); nen = Image.new('RGBA', im.size, 'white'); nen.alpha_composite(im); im = nen.convert('RGB')
    ma = hashlib.sha256(f'{im.size}'.encode() + im.tobytes()).hexdigest()[:16]
    p = im.convert('L').resize((17, 16), Image.LANCZOS).tobytes()
    d = ''.join('1' if p[r * 17 + c] > p[r * 17 + c + 1] else '0' for r in range(16) for c in range(16))
    return ma, f'{int(d, 2):064x}', round(im.width / im.height, 3)


VT_N, VT_LAP, VT_GOI = 24, 0.75, 0.80     # cỡ vân tay dáng; ngưỡng lắp (kèm ĐÚNG đề); ngưỡng gợi ý khi đề khác


def van_dang(png):
    """vân tay DÁNG 'tỉ lệ:hex': chỉ nét lớn, cắt sát nét, 24×24 ô, 16 mức — không đổi khi ảnh đổi cỡ, nén JPEG, thêm/cắt lề. '' khi không có nét"""
    import numpy as np, cv2
    im = Image.open(png).convert('RGBA'); nen = Image.new('RGBA', im.size, 'white'); nen.alpha_composite(im)
    a = np.array(nen.convert('RGB')); s = 600 / max(a.shape[:2]); a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    m = (a.min(axis=2) < 170).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    lon = [i for i in range(1, n) if max(st[i, 2], st[i, 3]) >= 0.08 * max(m.shape)] or list(range(1, n))      # bỏ chữ, nhãn: đổi phông không ảnh hưởng
    y, x = np.nonzero(np.isin(lab, lon))
    if not lon or len(y) < 20: return ''
    c = np.isin(lab, lon).astype(np.uint8)[y.min():y.max() + 1, x.min():x.max() + 1]; tl = c.shape[1] / c.shape[0]
    c = cv2.dilate(cv2.resize(c * 255, (192, 192), interpolation=cv2.INTER_AREA), np.ones((3, 3), np.uint8))
    c = cv2.resize(c, (48, 48), interpolation=cv2.INTER_AREA).astype(np.float32); c = np.minimum(c / (c.max() + 1e-6) * 2, 1)
    c = np.round(cv2.resize(c, (VT_N, VT_N), interpolation=cv2.INTER_AREA) * 15).astype(int)
    return f'{tl:.3f}:' + ''.join(f'{v:x}' for v in c.ravel())


def _bang(m): return str(m.get('duong')) in ('2', '3', '4') or bool(re.search(r"\\begin\{(tabular|array)|\\infty[\s\S]*y'|y'[\s\S]*\\infty", m.get('tex', '')))


def _vec(vt):
    import numpy as np, cv2
    c = np.array([int(x, 16) for x in vt.split(':')[1]], np.float32).reshape(VT_N, VT_N); c = cv2.GaussianBlur(c, (0, 0), 1.0); c -= c.mean()
    return c.ravel() / (float(np.linalg.norm(c)) or 1)


def ca_kho():
    L = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)      # nhanh gấp ~9 lần: tra cả kho dưới 0,2 s
    return [(q.stem, e) for q in sorted(KHO.glob('*.yaml')) for e in [yaml.load(q.read_text(encoding='utf-8'), Loader=L)] if e and e.get('muc')]


def cung_dang(png, dh, tl, kho):
    """[(điểm 0–1, mã, mục kho)] giảm dần: vân tay dáng, hoặc dhash cũ (≤ 12 bit = 0,95)"""
    vt = van_dang(png); v = _vec(vt) if vt else None; r = float(vt.split(':')[0]) if vt else 0; out = []
    for k, e in kho:
        d = 0.0
        if v is not None and e.get('vt') and abs(float(e['vt'].split(':')[0]) / r - 1) <= 0.25: d = float(v @ _vec(e['vt']))
        if abs(e['ti_le'] / tl - 1) <= 0.03 and bin(int(dh, 16) ^ int(e['dhash'], 16)).count('1') <= 12: d = max(d, 0.95)
        out.append((d, k, e))
    return sorted(out, key=lambda z: (-z[0], z[1]))


def ma_anh(png):
    """(mã, dhash, tỉ lệ) để TRA: mã ảnh lúc quét; kho không có thì mã của bản nén như pack.nen_anh
    (bước đóng gói nén ảnh gốc ngay trong thư mục làm việc, nên mục nạp sau onepass mang mã của bản nén)"""
    ma, dh, tl = van_tay(png)
    if (KHO / f'{ma}.yaml').exists(): return ma, dh, tl
    import pack, shutil
    with tempfile.TemporaryDirectory() as td:
        d = pathlib.Path(td) / 'media' / 'fig'; d.mkdir(parents=True); shutil.copy(png, d / 'a.png'); pack.nen_anh(pathlib.Path(td))
        nen = van_tay(d / 'a.png')[0]
    return (nen if (KHO / f'{nen}.yaml').exists() else ma), dh, tl


def ma_de(s):
    """mã đề: chỉ bỏ nhãn câu đầu dòng, mức độ, lệnh trình bày, khoảng trắng; GIỮ chữ hoa/thường, ngoặc, mọi lệnh toán. Đề rỗng -> ''"""
    s = re.sub(r'^\s*(\\textbf\{)?\s*(Câu|Bài|Ví dụ|VD)[~ ]*[\d.]+\s*[.:]?\s*\}?', '', str(s or ''))
    s = re.sub(r'\[\s*Mức[~ ]độ[~ ]*\d\s*\]|\\(quad|qquad|displaystyle|par|centering|noindent)(?![a-zA-Z])|\\[,;:! ]|[~\s$]', '', s)
    return hashlib.sha256(s.encode()).hexdigest()[:12] if s else ''


def ma_de2(s):
    r"""mã đề NỚI (chịu được khác biệt trình bày giữa các bản công cụ / các file Word): bỏ in đậm, nghiêng, \text, ngoặc co giãn, dấu $ \( \), nhãn câu,
    nguồn đề trong ngoặc ở đầu, dấu câu cuối; GIỮ mọi số, tên điểm, từ, thứ tự"""
    import unicodedata
    s = unicodedata.normalize('NFC', str(s or '')); s = re.sub(r'\\[dt]frac(?![a-zA-Z])', r'\\frac', re.sub(r'\\(left|right)(?![a-zA-Z])', '', s)); cu = None
    while cu != s: cu, s = s, re.sub(r'\\(?:textbf|textit|text|emph|underline|mathrm|textnormal)\s*\{([^{}]*)\}', r'\1', s)
    s = re.sub(r'\\[()\[\]]|\\(quad|qquad|displaystyle|par|centering|noindent)(?![a-zA-Z])|\\[,;:! ]|\[\s*Mức[~ ]độ[~ ]*\d\s*\]|\$', ' ', s)
    s = re.sub(r'^[\s{}]*(Câu|Bài|Ví dụ|VD)[~\s]*\d+(\.\d+)*[\s{}]*[.:]?[\s{}]*', '', s)
    s = re.sub(r'^\s*[(\[][^()\[\]]{0,120}(THPT|THCS|Sở|SGD|Đề|KNTT|CTST|SGK|20\d\d)[^()\[\]]{0,120}[)\]]', '', s)
    s = re.sub(r'[~\s]', '', re.sub(r'[.:;\s]+$', '', s))
    return hashlib.sha256(s.encode()).hexdigest()[:12] if s else ''


def chu_quanh(pkg):
    """{FIG: TeX thô quanh chỗ chèn hình (600 ký tự trước + 200 sau, trong cùng câu/mục)} — khóa chữ cho hình ngoài câu"""
    DG = _dung(); tex = (pkg / 'main.tex').read_text(encoding='utf-8'); out = {}
    bo = lambda t: re.sub(r'\\(includegraphics|input)(\[[^\]]*\])?\{[^}]*\}|(?m:^%[^\n]*$)|\\begin\{ex\}\{[^}]*\}', '', t)
    for m in re.finditer(r'\\(?:includegraphics(?:\[[^\]]*\])?|input)\{(?:media/)?fig/(FIG\d+)[^}]*\}', tex):
        t = tex[:m.start()]; t = t[max(max((h.start() for h in re.finditer(DG.HEAD, t)), default=0), t.rfind('\\begin{ex}'), t.rfind('\\end{ex}'), 0):]
        sau = tex[m.end():m.end() + 600]; sau = re.split(r'\\(?:begin|end)\{ex\}|\\end\{document\}', sau)[0]
        out.setdefault(m.group(1), bo(t)[-600:] + '|' + bo(sau)[:200])
    return out


def khoa(f, de, nc):
    """mã chữ đi với hình: đề của câu; hình ngoài câu (lý thuyết) -> TeX quanh hình"""
    d = ma_de((de.get(f) or (0, 0, ''))[2])
    if d: return d
    return 'n' + ma_de(nc[f]) if nc.get(f, '|') != '|' else ''


def ma_chu(t): return hashlib.sha256(t.encode()).hexdigest()[:12]


def doc(ma):
    p = KHO / f'{ma}.yaml'
    e = yaml.safe_load(p.read_text(encoding='utf-8')) if p.exists() else None
    return e if e and e.get('muc') else None          # mục đã bị xóa hết (hình bị bác) -> coi như không có


PHU = ('tu_kho', 'gan_trung')
def _sach(v): return json.loads(json.dumps({k: x for k, x in v.items() if k not in PHU}, ensure_ascii=False, default=str))


def lay(pkg, f, v, de):
    """mục kho đúng cho hình `tu_kho` (ảnh + đề + khai báo chưa bị sửa) -> tex; khác -> None (dựng như thường)"""
    DG = _dung(); ma = ma_anh(DG.goc_png(pkg, f))[0]; e = doc(ma); d = khoa(f, de, chu_quanh(pkg))
    if not e or v.get('tu_kho') != ma or not d: return None
    return next((m['tex'] for m in e['muc'] if m['loai'] == 've' and m['de'] == d and m['khai'] == _sach(v)), None)


def cap_goi(pkg):
    """-> (gói lấy KHÓA ảnh + đề: _V1 như lúc quét, gói lấy BẢN VẼ đã duyệt: _V2); không đủ cặp thì cùng là pkg"""
    pkg = pathlib.Path(pkg).resolve(); m = re.fullmatch(r'(.*)_V[12]', pkg.name)
    if m:
        v1, v2 = (pkg.parent / f'{m.group(1)}_V{i}' for i in (1, 2))
        if (v1 / 'main.tex').exists() and (v2 / 'main.tex').exists(): return v1, v2
    return pkg, pkg


def khoi_thay(pkg, cfg, f):
    """bảng / BBT thay ảnh F ngay trong main.tex (fix_source): lấy khối `new` của mục fixes mà `old` CHỈ là dòng chèn ảnh F.
    -> (khối, dòng cũ) | (None, None)"""
    import cfg_yaml
    anh = r'\\includegraphics(?:\[[^\]]*\])?\{media/fig/%s\.\w+\}' % f
    for p in [cfg / 'fixes.yaml', cfg / 'spec.yaml'] + sorted((pkg / 'QA').glob('spec_*.yaml')):
        if not p.exists(): continue
        for x in (cfg_yaml.doc(p) or {}).get('fixes') or []:
            cu, moi = str(x.get('old') or ''), str(x.get('new') or '')
            if not re.search(anh, cu) or re.search(anh, moi) or x.get('cho_duyet'): continue
            if re.sub(anh + r'|\\centering|\\hfill|\\par(?![a-z])|[{}~\s]', '', cu): continue   # old còn chữ khác -> new có thể chứa chữ của đề
            if re.search(r'\\begin\{(tabular|tikzpicture|array)', moi): return moi.strip('\n'), cu
    return None, None


def ban_chu(t):   # bỏ chú thích (hay chép lại đề); cuối dòng giữ lại dấu % để khoảng cách TikZ không đổi
    return re.sub(r'(?<!\\)%[^\n]*', '%', re.sub(r'(?m)^[ \t]*%.*\n?', '', t))


def muc_khac(pkg, cfg, f, v, goc):
    """hình KHÔNG dựng bằng dung.py (hoặc TikZ đã sửa sau khi dựng) -> (mục kho, None) | (None, lý do không lưu được)"""
    cat = str(v.get('cat')); tex = pkg / 'fig' / f'{f}.tex'
    if cat == '10' or (cat == '11' and v.get('fallback') == 'imgprint'):   # ảnh làm sạch: chỉ lưu QUYẾT ĐỊNH, không lưu ảnh
        return dict(loai='anh_in', figplan={k: v[k] for k in ('cat', 'khong_yeu_to_toan', 'giu_goc', 'fallback', 'ly_do', 'mode') if k in v}), None
    if cat == 'tay' and v.get('file'): tex = cfg / v['file']              # nguồn của hình vẽ tay, không lấy bản cũ còn trong fig/
    t = tex.read_text(encoding='utf-8') if tex.exists() else khoi_thay(goc, cfg, f)[0]
    if not t: return None, 'chưa có bản vẽ'
    if '\\includegraphics' in t: return None, 'TikZ kèm tệp ảnh (kho công khai không chứa ảnh)'
    return dict(loai='tex', duong=cat if cat != 'None' else 'dung', tex=ban_chu(t)), None


def them(pkg, cfg, nguon, duyet, loai_ra=()):
    import cfg_yaml, phang; DG = _dung()
    if len(duyet.strip()) < 1 or duyet.startswith('<'): sys.exit('them: thiếu --duyet "<lời người dùng>" — chỉ lưu hình NGƯỜI DÙNG đã duyệt')
    plan = cfg_yaml.doc(cfg / 'dung.yaml') or {}; fp = dict(cfg_yaml.doc(cfg / 'figplan.yaml') or {}); fp.update(cfg_yaml.doc(cfg / 'giu_goc.yaml') or {})
    try: kq = yaml.safe_load((pkg / 'QA' / 'dung' / 'ket_qua.yaml').read_text(encoding='utf-8')) or {}
    except OSError: kq = {}
    khoa_pkg, pkg = cap_goi(pkg)
    co = {p.stem for p in (khoa_pkg / 'media' / 'fig').glob('FIG*.*')}
    loai_ra = {x.strip().upper() for x in loai_ra if x.strip()}
    if loai_ra - co: sys.exit(f'them: --bo có tên không khớp hình nào: {", ".join(sorted(loai_ra - co))} — chưa lưu gì')
    goc = (khoa_pkg / 'main.tex').read_text(encoding='utf-8'); day = goc   # bảng/BBT đã thay ngay trong main.tex: trả dòng ảnh về để lấy đúng đề
    for p in sorted((khoa_pkg / 'media' / 'fig').glob('FIG*.*')):
        if not re.search(r'fig/%s\b' % p.stem, day):
            k, cu = khoi_thay(khoa_pkg, cfg, p.stem)
            if k and k in day: day = day.replace(k, cu.strip('\n'), 1)
    if day != goc:
        with tempfile.TemporaryDirectory() as td:
            (pathlib.Path(td) / 'main.tex').write_text(day, encoding='utf-8'); de = DG.de_bai(pathlib.Path(td)); nc = chu_quanh(pathlib.Path(td))
    else: de = DG.de_bai(khoa_pkg); nc = chu_quanh(khoa_pkg)
    KHO.mkdir(exist_ok=True); da = {}; n = {'ve': 0, 'giu_goc': 0, 'tex': 0, 'anh_in': 0}; bo, gop, khong_khoa = [], [], []
    for p in sorted((khoa_pkg / 'media' / 'fig').glob('FIG*.*')):
        f = p.stem; v_fp = fp.get(f) or {}; giu = v_fp.get('giu_goc'); tex = pkg / 'fig' / f'{f}.tex'
        if f in loai_ra or v_fp.get('cat') == 'bo': continue
        d2 = ma_de2((de.get(f) or (0, 0, ''))[2])
        muc = dict(de=khoa(f, de, nc), **({'de2': d2} if d2 else {}), nguon=f'{nguon} {f}', duyet=duyet.strip()[:120])
        ve = None
        if giu: muc.update(loai='giu_goc', giu_goc=str(giu))
        else:
            if f in plan and tex.exists() and v_fp.get('cat') in (None, 'dung'):   # đã đổi đường vẽ -> bỏ qua khai báo cũ
                if plan[f].get('ke_thua'): plan[f].setdefault('mau_hinh', 'phang')   # cmd_ve cũng ghi vậy trước khi lấy mã
                k_ = kq.get(f) or {}
                if k_.get('trang_thai') != 'dat': bo.append(f'{f} (dựng chưa ĐẠT)'); continue
                # khai báo chỉ dùng lại được khi đúng là của lần dựng này; đã sửa TikZ/khai báo sau khi dựng -> lưu chính bản TikZ đã duyệt
                if k_.get('ma_khai') == ma_chu(json.dumps(_sach(plan[f]), sort_keys=True)) and k_.get('ma_tex') == ma_chu(tex.read_text(encoding='utf-8')):
                    v = phang.ke_thua(plan[f], plan, f, lambda k: DG.anh(DG.goc_png(khoa_pkg, k))) if plan[f].get('ke_thua') else dict(plan[f])
                    if plan[f].get('ke_thua'):                           # khai báo trong kho phải đứng một mình
                        for k in ('goc_sai', 'bo_qua'):
                            if plan[f].get(k): v[k] = plan[f][k]
                        v.setdefault('mau_hinh', 'phang')
                    ve = dict(loai='ve', khai=_sach(v), tex=tex.read_text(encoding='utf-8'))
            if not ve:
                ve, ly = muc_khac(pkg, cfg, f, v_fp, khoa_pkg)
                if not ve: bo.append(f'{f} ({ly})'); continue
            muc.update(ve)
        if not muc['de']: khong_khoa.append(f)
        ma, dh, tl = van_tay(p); e = doc(ma) or dict(dhash=dh, ti_le=tl, muc=[])
        if any(m['de'] == muc['de'] and m['loai'] == muc['loai'] and m['nguon'] != muc['nguon'] for m in e['muc']): gop.append(f)
        vt = van_dang(p)
        if vt: e['vt'] = vt                                                  # tính từ ảnh gốc (thay bản tính từ hình vẽ nếu có)
        e.pop('vt_tu', None); e['muc'] = [m for m in e['muc'] if not (m['de'] == muc['de'] and m['loai'] == muc['loai'] and (muc['de'] or m['nguon'] == muc['nguon']))] + [muc]
        (KHO / f'{ma}.yaml').write_text(yaml.safe_dump(e, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8'); n[muc['loai']] += 1; da[f] = muc
    print(f'kho: thêm {n["ve"]} hình vẽ theo khai báo, {n["tex"]} bản TikZ/bảng, {n["giu_goc"]} ảnh giữ gốc, {n["anh_in"]} ảnh làm sạch' + (f'; bỏ qua {len(bo)} (CHƯA vào kho): {", ".join(bo)}' if bo else '')
          + (f'; {len(khong_khoa)} hình không xác định được đề: có lưu, không tự lắp lại: {",".join(khong_khoa)}' if khong_khoa else '')
          + (f'; {len(gop)} hình trùng ảnh + đề gộp vào mục đã có (số mục trong kho ít hơn số hình): {",".join(gop)}' if gop else ''))
    if da: ghi_so(pkg, cfg, nguon, len(co), sum(1 for f in co if (fp.get(f) or {}).get('cat') == 'kho' or (plan.get(f) or {}).get('tu_kho')), da)


def tra(pkg, cfg):
    """lắp hình đã có trong kho. Không đụng hình đã khai trong dung.yaml / đã có fig/F.tex / đã chọn `cat` khác."""
    if not KHO.is_dir(): return
    import cfg_yaml; from viec_hinh import thay_khoi; DG = _dung()
    de = DG.de_bai(pkg); nc = chu_quanh(pkg); plan = cfg_yaml.doc(cfg / 'dung.yaml') or {}; fp = dict(cfg_yaml.doc(cfg / 'figplan.yaml') or {}); fp.update(cfg_yaml.doc(cfg / 'giu_goc.yaml') or {})
    khac = None; trung, gan, giu, na, them_k, them_p, tk = [], [], [], [], {}, {}, []; xet = 0
    for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')):
        f = p.stem
        if f in plan or (pkg / 'fig' / f'{f}.tex').exists() or (fp.get(f) or {}).get('cat') not in (None, 'dung') or (fp.get(f) or {}).get('giu_goc'): continue
        xet += 1; ma, dh, tl = ma_anh(p); e = doc(ma); d = khoa(f, de, nc); d2 = ma_de2((de.get(f) or (0, 0, ''))[2])
        dung = lambda m: bool(d and m['de'] == d or d2 and m.get('de2') == d2)
        if not e:
            if khac is None: khac = ca_kho()
            cd = cung_dang(p, dh, tl, khac); cl = [(s, k, m) for s, k, x in cd if s >= VT_LAP for m in x['muc'] if dung(m)]
            nd = lambda m: json.dumps([m.get(q) for q in ('tex', 'giu_goc', 'figplan')], ensure_ascii=False, default=str)   # cùng một bản vẽ nạp ở nhiều cỡ ảnh: tính là một
            if cl and all(cl[0][0] - s >= 0.1 for s, _, m in cl[1:] if nd(m) != nd(cl[0][2])):               # đúng đề + đúng MỘT hình cùng dáng: ảnh cũ đã đổi cỡ / nén / cắt lề
                m = cl[0][2]
                if m['loai'] == 'giu_goc': them_p[f] = dict(cat=10, giu_goc=m['giu_goc']); giu.append(f)
                elif m['loai'] == 'anh_in': them_p[f] = dict(m['figplan']); giu.append(f)
                else: them_p[f] = _chep(cfg, f, m); tk.append(f)
                continue
            g = next(((s, k, x) for s, k, x in cd if s >= VT_GOI and not _bang(x['muc'][-1])), None)   # bảng, BBT: cùng khung không có nghĩa cùng nội dung
            if g: na.append(f'{f}~{g[1]} ({g[2]["muc"][-1]["nguon"]}, giống {g[0]:.2f})')
            continue
        dung_de = [m for m in e['muc'] if dung(m)]; m = (dung_de or e['muc'])[-1]
        if m['loai'] == 'giu_goc':                                   # cũng chỉ áp dụng khi ĐÚNG đề
            if dung_de: them_p[f] = dict(cat=10, giu_goc=m['giu_goc']); giu.append(f)
            else: na.append(f'{f}~kho_hinh/{ma}.yaml ({m["nguon"]}, giữ ảnh gốc ở đề khác)')
            continue
        if m['loai'] == 'anh_in':
            if dung_de: them_p[f] = dict(m['figplan']); giu.append(f)
            continue
        if m['loai'] == 'tex':                                       # bản đã duyệt không có khai báo: chỉ lắp khi ĐÚNG đề
            if dung_de:
                them_p[f] = _chep(cfg, f, m); tk.append(f)
            else: na.append(f'{f}~kho_hinh/{ma}.yaml ({m["nguon"]}, đề khác)')
            continue
        if (fp.get(f) or {}).get('cat') is None: them_p[f] = dict(fp.get(f) or {}, cat='dung')
        if dung_de and m['de'] != d: them_p[f] = _chep(cfg, f, m); tk.append(f)      # đúng đề theo mã nới: lắp bản đã duyệt, không dựng lại
        elif dung_de: them_k[f] = dict(m['khai'], tu_kho=ma); trung.append(f)
        else: them_k[f] = dict(m['khai'], gan_trung=m['nguon']); gan.append(f'{f} (như {m["nguon"]})')
    if them_k or them_p:
        cfg.mkdir(parents=True, exist_ok=True)
        for ten, moi in (('dung.yaml', them_k), ('figplan.yaml', them_p)):
            if not moi: continue
            q = cfg / ten; t = q.read_text(encoding='utf-8') if q.exists() else ''
            for f, v in sorted(moi.items()): t = thay_khoi(t, f, yaml.safe_dump({f: v}, allow_unicode=True, sort_keys=False, width=200))
            q.write_text(t, encoding='utf-8')
    if them_k:                                                            # in gọn: chỉ dòng chưa đạt (tiết kiệm token)
        import io, contextlib; o = io.StringIO(); loi = None
        with contextlib.redirect_stdout(o):
            try: DG.cmd_ve(pkg, cfg, sorted(them_k))
            except SystemExit as ex: loi = str(ex)
        dong = o.getvalue().split('\n'); f_ = ''
        for l in dong:
            if re.match(r'FIG\d+ \[', l): f_ = l.split()[0]
            elif 'CHƯA ĐẠT' in l: print(f'KHO {f_}: {l.strip()[:300]}')
        if loi: print(loi)
    if tk: print(f'KHO: {len(tk)} hình TRÙNG (ảnh + đề) -> lắp bản đã duyệt (figplan cat: kho, chạy figflow run): {",".join(tk)}')
    if trung: print(f'KHO: {len(trung)} hình TRÙNG (ảnh + đề) -> lắp hình đã duyệt: {",".join(trung)}')
    if giu: print(f'KHO: {len(giu)} ảnh đã quyết giữ gốc / làm sạch: {",".join(giu)}')
    if gan: print(f'KHO GẦN TRÙNG (ảnh giống, ĐỀ KHÁC) — đọc lại đề, sửa số liệu/kiem, người dùng duyệt lại: {", ".join(gan)}\n  số liệu + tên điểm giống hệt (chỉ khác câu chữ, trình bày) -> lắp thẳng bản cũ: python3 tools/kho_hinh.py lap {pkg} FIG --cfg {cfg}')
    if na: print(f'KHO CÙNG DÁNG (máy CHƯA lắp vì chữ của đề khác): {"; ".join(na)}\n  số liệu + tên điểm giống hệt bản cũ -> python3 tools/kho_hinh.py lap {pkg} FIG --cfg {cfg} --ma <mã sau dấu ~>; khác -> vẽ như thường')
    if trung or tk or giu or gan or na: print(f'KHO: {len(trung) + len(tk) + len(giu)}/{xet} hình lấy từ kho, {len(gan) + len(na)} hình có bản gần giống')


def _chep(cfg, f, m):
    """chép bản đã duyệt vào CFG/kho -> mục figplan"""
    (cfg / 'kho').mkdir(parents=True, exist_ok=True); (cfg / 'kho' / f'{f}.tex').write_text(m['tex'], encoding='utf-8')
    return dict(cat='kho', file=f'kho/{f}.tex', nguon=m['nguon'])


def lap(pkg, cfg, f, ma):
    from viec_hinh import thay_khoi
    ma = pathlib.Path(ma or ma_anh(next(iter((pkg / 'media' / 'fig').glob(f'{f}.*')), None) or sys.exit(f'lap: gói không có {f}'))[0]).stem; e = doc(ma) or sys.exit(f'lap: kho không có mã {ma}'); m = next((x for x in reversed(e['muc']) if 'tex' in x), None) or sys.exit(f'lap: {ma} là ảnh giữ gốc, không có bản vẽ')
    if not list((pkg / 'media' / 'fig').glob(f'{f}.*')): sys.exit(f'lap: gói không có {f}')
    v = dict(_chep(cfg, f, m), ghi_chu='model xác nhận đề cùng số liệu')
    for ten, moi in (('figplan.yaml', v), ('dung.yaml', None)):
        q = cfg / ten; t = q.read_text(encoding='utf-8') if q.exists() else ''
        if moi: q.write_text(thay_khoi(t, f, yaml.safe_dump({f: moi}, allow_unicode=True, sort_keys=False, width=200)), encoding='utf-8')
        elif re.search(rf'(?m)^{f}:', t): print(f'LƯU Ý: {f} còn khối trong dung.yaml, không dùng nữa (figplan đã là cat: kho)')
    print(f'{f}: lắp bản đã duyệt của {m["nguon"]}. Nhãn trong hình: {" ".join(dict.fromkeys(re.findall(r"[{](.*?)[}];", chr(10).join(l for l in m["tex"].split(chr(10)) if "node" in l))))[:300]}\n  so từng nhãn, số với đề; khác -> bỏ, vẽ như thường. LỆNH TIẾP: figflow run, rồi gửi PDF so sánh cho người dùng')


LOAI_LOI = {'nhan': 'nhãn, số đo đặt sai chỗ / đè nét', 'net': 'nét liền/đứt, thiếu/thừa nét', 'truc': 'hệ trục', 'bo_cuc': 'hướng nhìn, tỉ lệ, hai nét trùng nhau, điểm trông thẳng hàng',
            'ky_hieu': 'góc vuông, vạch bằng nhau, mũi tên, điểm', 'mau': 'màu, miền tô', 'sai_de': 'hình không đúng đề / sai toán', 'khac': 'khác'}


def _bay_gio(pkg, cfg, f):
    """bản đang có của hình: {khai?, tex?}"""
    import cfg_yaml; v = (cfg_yaml.doc(cfg / 'dung.yaml') or {}).get(f) if cfg and (cfg / 'dung.yaml').exists() else None
    q = pkg / 'fig' / f'{f}.tex'; t = q.read_text(encoding='utf-8') if q.exists() else ''
    return {**({'khai': _sach(v)} if v else {}), **({'tex': ban_chu(t)} if t and '\\includegraphics' not in t else {})}


def tep_gui(pkg):
    pkg = pathlib.Path(pkg).resolve(); return pkg.parent / (re.sub(r'_V\d+$', '', pkg.name) + '_hinh_da_gui.json')


def ghi_gui(pkg, cfg, figs):
    """figflow sosanh gọi: chụp bản ĐANG GỬI người dùng xem (tối đa 4 bản khác nhau mỗi hình) — phòng khi model sửa trước rồi mới nhớ ghi lỗi"""
    q = tep_gui(pkg); d = json.loads(q.read_text(encoding='utf-8')) if q.exists() else {}
    for f in figs:
        b = _bay_gio(pathlib.Path(pkg), cfg, f)
        if b and (d.get(f) or [None])[-1] != json.loads(json.dumps(b, default=str)): d[f] = ((d.get(f) or []) + [b])[-4:]
    if d: q.write_text(json.dumps(d, ensure_ascii=False, default=str), encoding='utf-8')


def bac(pkg, cfg, f, loai, loi):
    if loai not in LOAI_LOI: sys.exit('bac: --loai phải là ' + ' | '.join(f'{k} ({v})' for k, v in LOAI_LOI.items()))
    if len(loi.strip()) < 3 or loi.startswith('<'): sys.exit('bac: thiếu --loi "<lời người dùng, chép nguyên>"')
    gui = json.loads(tep_gui(pkg).read_text(encoding='utf-8')) if tep_gui(pkg).exists() else {}
    truoc = (gui.get(f) or [None])[-1] or _bay_gio(pkg, cfg, f)
    if not truoc: sys.exit(f'bac: {f} chưa có bản vẽ nào để lưu')
    q = cfg / 'bac.yaml'; L = (yaml.safe_load(q.read_text(encoding='utf-8')) or []) if q.exists() else []
    if any(x['hinh'] == f and x['loi'] == loi.strip() for x in L): print(f'{f}: lỗi này đã ghi'); return
    L.append(dict(hinh=f, loai=loai, loi=loi.strip()[:300], truoc=truoc)); cfg.mkdir(parents=True, exist_ok=True)
    q.write_text(yaml.safe_dump(L, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
    print(f'{f}: đã lưu bản bị chê ({loai}). Giờ sửa hình, gửi lại; `them` tự ghép bản đã duyệt')
    try: import mau_kho; mau_kho.nhom(pkg, cfg, f, truoc.get('tex'))              # [31a] hình cùng nhóm: xem có cùng lỗi không, sửa một lượt
    except Exception as e: print(f'  (không tìm được hình cùng nhóm: {e})')


def thay_y_het(x, sau, ten):
    """[31a] bản vẽ trong kho Y HỆT bản bị chê (lỗi trình bày, không phải sai đề) -> thay bằng bản người dùng vừa duyệt. Mục có khai báo: không tự thay (khai báo của đề khác)"""
    t = (x.get('truoc') or {}).get('tex'); ra = []
    if x['loai'] in ('sai_de', 'khac') or not t or not t.strip() or not sau.get('tex') or sau['tex'] == t: return ra
    for k, e in ca_kho():
        co = [m for m in e['muc'] if m['loai'] == 'tex' and m['nguon'] != ten and ban_chu(m['tex']) == t]
        for m in co: m.update(tex=sau['tex'], thay_theo=ten); ra.append(m['nguon'])
        if co: (KHO / f'{k}.yaml').write_text(yaml.safe_dump(e, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
    return ra


def ghi_so(pkg, cfg, nguon, so_hinh, tu_kho, duyet):
    """`them` gọi sau khi nạp. duyet: {FIG: mục kho đã duyệt}. Ghép bản bị chê + bản được duyệt -> kho_hinh/so_loi/<nguồn>.yaml; hình còn treo giữ lại trong CFG/bac.yaml"""
    q = cfg / 'bac.yaml'; L = (yaml.safe_load(q.read_text(encoding='utf-8')) or []) if q.exists() else []; con, xong = [], []
    gui = json.loads(tep_gui(pkg).read_text(encoding='utf-8')) if tep_gui(pkg).exists() else {}; khac_ = lambda f, t: [b for b in gui.get(f) or [] if b.get('tex') and b['tex'] != t]
    for x in L:
        m = duyet.get(x['hinh'])
        if not m: con.append(x); continue
        sau = {k: m[k] for k in ('khai', 'tex', 'giu_goc') if k in m}
        if 'tex' in sau: sau['tex'] = ban_chu(sau['tex'])
        if x['truoc'].get('tex') and x['truoc']['tex'] == sau.get('tex'):    # ghi lỗi sau khi đã sửa và gửi lại: lấy bản gửi trước đó
            k = khac_(x['hinh'], sau['tex']); x = dict(x, truoc=k[-1] if k else {})
        xong.append(dict(x, sau=sau)); thay = thay_y_het(x, sau, f'{nguon} {x["hinh"]}')
        if thay: print(f'  kho: thay luôn {len(thay)} bản y hệt bản bị chê bằng bản vừa duyệt: {", ".join(thay)}')
    s = KHO / 'so_loi' / (re.sub(r'[^\w.-]', '_', nguon) + '.yaml'); s.parent.mkdir(parents=True, exist_ok=True)
    e = (yaml.safe_load(s.read_text(encoding='utf-8')) or {}) if s.exists() else {}
    cu = [x for x in e.get('loi') or [] if not any((x['hinh'], x['loi']) == (y['hinh'], y['loi']) for y in xong)]
    s.write_text(yaml.safe_dump(dict(nguon=nguon, so_hinh=so_hinh, tu_kho=tu_kho, loi=cu + xong), allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
    if q.exists(): q.write_text(yaml.safe_dump(con, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
    print(f'sổ lỗi: +{len(xong)} lỗi, {tu_kho}/{so_hinh} hình lấy từ kho' + (f'; còn treo (chưa duyệt): {",".join(x["hinh"] for x in con)}' if con else ''))
    quen = [f for f, m in duyet.items() if 'tex' in m and khac_(f, ban_chu(m['tex'])) and not any(x['hinh'] == f for x in L)]
    if quen: print(f'  hình đã đổi sau khi xuất PDF so sánh mà CHƯA ghi lý do: {",".join(quen)} -> người dùng chê thì chạy `bac` (máy còn giữ bản đã gửi) rồi `them` lại')


def so_loi():
    import collections; D = [yaml.safe_load(p.read_text(encoding='utf-8')) for p in sorted((KHO / 'so_loi').glob('*.yaml'))]
    n = collections.Counter(); tl = collections.defaultdict(set); vd = {}
    for d in D:
        for x in d.get('loi') or []: n[x['loai']] += 1; tl[x['loai']].add(d['nguon']); vd.setdefault(x['loai'], []).append(f'{d["nguon"]} {x["hinh"]}: {x["loi"]}')
    for k, c in n.most_common():
        print(f'{k} ({LOAI_LOI[k]}): {c} lần, {len(tl[k])} tài liệu' + ('  <- ĐỦ để xét thành quy tắc: đọc lại các lời dưới, lỗi có cùng một nguyên nhân không' if c >= 3 and len(tl[k]) >= 2 else ''))
        for v in vd[k][-5:]: print('   ' + v[:160])
    T = [d for d in D if d.get('so_hinh')]; a, b = sum(d['tu_kho'] for d in T), sum(d['so_hinh'] for d in T)
    print(f'dùng lại: {a}/{b} hình lấy từ kho ở {len(T)} tài liệu' + (f' ({100 * a / b:.0f}%)' if b else ' (chưa có số liệu)') + ('; đủ 10 tài liệu: người dùng quyết có nạp tiếp đại trà không (mốc 5%)' if len(T) >= 10 else ''))


def dien_vt():
    """điền `vt` cho mục cũ: biên dịch bản vẽ đã duyệt rồi lấy vân tay (kho không giữ ảnh gốc)"""
    import subprocess, shutil; n = 0
    for k, e in ca_kho():
        m = next((x for x in e['muc'] if 'tex' in x), None)
        if e.get('vt') or not m: continue
        with tempfile.TemporaryDirectory() as td:
            t = pathlib.Path(td); shutil.copy(H_ / 'mathdb.sty', t)
            (t / 'a.tex').write_text('\\documentclass[border=2pt]{standalone}\n\\usepackage{amsmath,amssymb,tikz}\\usepackage{mathdb}\n\\begin{document}\n' + m['tex'] + '\n\\end{document}\n', encoding='utf-8')
            subprocess.run(['xelatex', '-interaction=nonstopmode', 'a.tex'], cwd=t, capture_output=True)
            if not (t / 'a.pdf').exists(): print(f'vt: {k} không biên dịch được'); continue
            subprocess.run(['pdftoppm', '-r', '100', '-png', '-singlefile', 'a.pdf', 'a'], cwd=t, check=True); vt = van_dang(t / 'a.png')
        if vt:
            q = KHO / f'{k}.yaml'; q.write_text(re.sub(r'(?m)^muc:', f"vt: '{vt}'\nvt_tu: ban_ve\nmuc:", q.read_text(encoding='utf-8'), count=1), encoding='utf-8'); n += 1
    print(f'vt: điền {n} mục')


def main():
    a = sys.argv[1:]; g = lambda k: a[a.index(k) + 1] if k in a else None
    if a[:1] == ['vt']: return dien_vt()
    if a[:1] == ['so_loi']: return so_loi()
    if len(a) < 2 or a[0] not in ('tra', 'them', 'lap', 'bac') or not g('--cfg'): sys.exit(__doc__)
    pkg, cfg = pathlib.Path(a[1]), pathlib.Path(g('--cfg'))
    if a[0] == 'tra': tra(pkg, cfg)
    elif a[0] == 'bac': bac(pkg, cfg, a[2], g('--loai') or '', g('--loi') or '')
    elif a[0] == 'lap': lap(pkg, cfg, a[2], g('--ma'))
    else: them(pkg, cfg, g('--nguon') or pkg.name, g('--duyet') or '', (g('--bo') or '').split(','))


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    main()
