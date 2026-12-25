#!/usr/bin/env python3
"""KHO HÌNH ĐÃ DUYỆT (kho_hinh/): gặp lại hình cũ thì dùng lại, không vẽ lại.
  python3 tools/kho_hinh.py tra  GOI --cfg CFG        (dung.py goi_y / lam tự gọi)
  python3 tools/kho_hinh.py them GOI --cfg CFG --nguon MÃ --duyet "<lời duyệt của người dùng>" [--bo FIG002,FIG005]   (chỉ sau khi NGƯỜI DÙNG duyệt)
Mọi đường vẽ đều lưu: dung.py -> khai báo + TikZ; đường khác -> chính bản TikZ/bảng (lắp lại bằng figplan `cat: kho`, chỉ khi đúng đề).
TRÙNG (ảnh gốc giống từng điểm ảnh VÀ đề giống) -> lắp đúng hình đã duyệt. GẦN TRÙNG (ảnh giống, đề khác) -> dựng lại từ khai báo cũ,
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
    KHO.mkdir(exist_ok=True); n = {'ve': 0, 'giu_goc': 0, 'tex': 0, 'anh_in': 0}; bo, gop, khong_khoa = [], [], []
    for p in sorted((khoa_pkg / 'media' / 'fig').glob('FIG*.*')):
        f = p.stem; v_fp = fp.get(f) or {}; giu = v_fp.get('giu_goc'); tex = pkg / 'fig' / f'{f}.tex'
        if f in loai_ra or v_fp.get('cat') == 'bo': continue
        muc = dict(de=khoa(f, de, nc), nguon=f'{nguon} {f}', duyet=duyet.strip()[:120])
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
        e['muc'] = [m for m in e['muc'] if not (m['de'] == muc['de'] and m['loai'] == muc['loai'] and (muc['de'] or m['nguon'] == muc['nguon']))] + [muc]
        (KHO / f'{ma}.yaml').write_text(yaml.safe_dump(e, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8'); n[muc['loai']] += 1
    print(f'kho: thêm {n["ve"]} hình vẽ theo khai báo, {n["tex"]} bản TikZ/bảng, {n["giu_goc"]} ảnh giữ gốc, {n["anh_in"]} ảnh làm sạch' + (f'; bỏ qua {len(bo)} (CHƯA vào kho): {", ".join(bo)}' if bo else '')
          + (f'; {len(khong_khoa)} hình không xác định được đề: có lưu, không tự lắp lại: {",".join(khong_khoa)}' if khong_khoa else '')
          + (f'; {len(gop)} hình trùng ảnh + đề gộp vào mục đã có (số mục trong kho ít hơn số hình): {",".join(gop)}' if gop else ''))


def tra(pkg, cfg):
    """lắp hình đã có trong kho. Không đụng hình đã khai trong dung.yaml / đã có fig/F.tex / đã chọn `cat` khác."""
    if not KHO.is_dir(): return
    import cfg_yaml; from viec_hinh import thay_khoi; DG = _dung()
    de = DG.de_bai(pkg); nc = chu_quanh(pkg); plan = cfg_yaml.doc(cfg / 'dung.yaml') or {}; fp = dict(cfg_yaml.doc(cfg / 'figplan.yaml') or {}); fp.update(cfg_yaml.doc(cfg / 'giu_goc.yaml') or {})
    khac = None; trung, gan, giu, na, them_k, them_p, tk = [], [], [], [], {}, {}, []
    for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')):
        f = p.stem
        if f in plan or (pkg / 'fig' / f'{f}.tex').exists() or (fp.get(f) or {}).get('cat') not in (None, 'dung') or (fp.get(f) or {}).get('giu_goc'): continue
        ma, dh, tl = ma_anh(p); e = doc(ma); d = khoa(f, de, nc)
        if not e:
            if khac is None: khac = [(q.stem, yaml.safe_load(q.read_text(encoding='utf-8'))) for q in sorted(KHO.glob('*.yaml'))]
            g = min(((bin(int(dh, 16) ^ int(x['dhash'], 16)).count('1'), k, x) for k, x in khac if x.get('muc') and abs(x['ti_le'] / tl - 1) <= 0.03), default=None, key=lambda z: z[:2])
            if g and g[0] <= 12: na.append(f'{f}~kho_hinh/{g[1]}.yaml ({g[2]["muc"][0]["nguon"]})')
            continue
        dung_de = [m for m in e['muc'] if d and m['de'] == d]; m = (dung_de or e['muc'])[-1]
        if m['loai'] == 'giu_goc':                                   # cũng chỉ áp dụng khi ĐÚNG đề
            if dung_de: them_p[f] = dict(cat=10, giu_goc=m['giu_goc']); giu.append(f)
            else: na.append(f'{f}~kho_hinh/{ma}.yaml ({m["nguon"]}, giữ ảnh gốc ở đề khác)')
            continue
        if m['loai'] == 'anh_in':
            if dung_de: them_p[f] = dict(m['figplan']); giu.append(f)
            continue
        if m['loai'] == 'tex':                                       # bản đã duyệt không có khai báo: chỉ lắp khi ĐÚNG đề
            if dung_de:
                (cfg / 'kho').mkdir(parents=True, exist_ok=True); (cfg / 'kho' / f'{f}.tex').write_text(m['tex'], encoding='utf-8')
                them_p[f] = dict(cat='kho', file=f'kho/{f}.tex', nguon=m['nguon']); tk.append(f)
            else: na.append(f'{f}~kho_hinh/{ma}.yaml ({m["nguon"]}, đề khác)')
            continue
        if (fp.get(f) or {}).get('cat') is None: them_p[f] = dict(fp.get(f) or {}, cat='dung')
        if dung_de: them_k[f] = dict(m['khai'], tu_kho=ma); trung.append(f)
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
    if gan: print(f'KHO GẦN TRÙNG (ảnh giống, ĐỀ KHÁC) — đọc lại đề, sửa số liệu/kiem, người dùng duyệt lại: {", ".join(gan)}')
    if na: print(f'KHO, ảnh na ná (KHÔNG lắp; mở tệp để tham khảo khai báo): {"; ".join(na)}')


def main():
    a = sys.argv[1:]; g = lambda k: a[a.index(k) + 1] if k in a else None
    if len(a) < 2 or a[0] not in ('tra', 'them') or not g('--cfg'): sys.exit(__doc__)
    pkg, cfg = pathlib.Path(a[1]), pathlib.Path(g('--cfg'))
    if a[0] == 'tra': tra(pkg, cfg)
    else: them(pkg, cfg, g('--nguon') or pkg.name, g('--duyet') or '', (g('--bo') or '').split(','))


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    main()
