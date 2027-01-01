#!/usr/bin/env python3
"""loai_hinh.py — [12h] BẢNG TRẠNG THÁI các đường vẽ hình + gỡ dần đường chồng lấn (QUY_TAC_VE_HINH mục 3.0).

Mỗi hình đi MỘT đường. Đường có ba trạng thái:
  chinh      đường chuẩn cho loại hình của nó (dung, công cụ bảng/BBT/biểu đồ, ảnh minh họa 7–10)
  ngoai_mau  chỉ dùng khi hình KHÔNG có mẫu dựng theo đề (dung.py); có mẫu thì thành đường cũ cho hình đó
  cu         đã có đường thay thế; chỉ còn để chạy lại gói đã giao. Mã giữ tới khi `thong_ke` báo 0 lượt dùng.

figflow gate gọi `kiem()`: hình đi đường cũ -> CHẶN, trừ khi
  - hình đã duyệt trong gói giao (CFG/CHECKLIST_duyet.yaml có hình đó)  -> chỉ QA, lần sửa hình tới thì chuyển đường;
  - figplan khai `giu_loai_cu: "lý do"` (vd. đồ thị phác, đề không cho hàm)  -> chỉ QA, lý do vào REVIEW.

    python3 tools/loai_hinh.py bang                                # in bảng trạng thái
    python3 tools/loai_hinh.py kiem GOI --cfg CFG                  # như gate, chỉ phần đường cũ
    python3 tools/loai_hinh.py thong_ke KHO.zip|GOI|CFG …          # đếm lượt dùng từng đường trong kho gói đã giao -> điều kiện gỡ mã
"""
import argparse, collections, io, pathlib, re, sys, zipfile
import yaml

T = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(T))

# đường -> (trạng thái, thay bằng, ghi chú)
BANG = {
    'dung':              ('chinh', None, 'dựng theo đề (G20): do_thi, khoi_td, tron_xoay, quay_ox, khoi_dd (+ nêm), oxyz (13f), truc_so, so_do_cay, ven, oxy (29a)'),
    '1':                 ('chinh', None, 'công thức là ảnh -> giải MTEF'),
    '2':                 ('chinh', None, 'bảng số liệu -> tab_tex'),
    '3':                 ('chinh', None, 'biểu đồ -> hist_tikz'),
    '4':                 ('chinh', None, 'BBT / bảng xét dấu -> bbt_tikz'),
    '5':                 ('chinh', None, 'đồ thị KHÔNG có ảnh gốc -> graph_tikz'),
    '7':                 ('chinh', None, 'ảnh có vật trong bộ icon -> scene_icons'),
    '8':                 ('chinh', None, 'ảnh có hệ trục/điểm, vật ngoài bộ icon -> scene_tikz'),
    '9':                 ('chinh', None, 'ảnh ghép ảnh chụp | sơ đồ'),
    '10':                ('chinh', None, 'ảnh chụp thuần -> imgprint'),
    '6':                 ('ngoai_mau', None, 'hình học nét theo điểm (phẳng/không gian, Oxyz) -> geo_tikz'),
    'sgk':               ('ngoai_mau', None, 'đồ thị/hình phẳng có ảnh gốc mà dung chưa có mẫu (đồ thị phác, đề không cho hàm)'),
    'sgk:g0:khoi':       ('ngoai_mau', None, 'hình khối G0 (g0_dan / g0_spec / script mohinh3d)'),
    'sgk:g0:phang':      ('ngoai_mau', None, 'hình phẳng minh họa G0 có tô/gạch'),
    'sgk:g0:luoi':       ('ngoai_mau', None, 'hình lưới G0 (luoi_tamgiac)'),
    '11':                ('ngoai_mau', None, 'sơ đồ/clipart vẽ tay (tay.py, vec_tikz)'),
    '11:imgprint':       ('ngoai_mau', None, 'không vẽ được: giữ ảnh đã làm sạch (bắt buộc ly_do)'),
    '11:may:thiet_dien': ('cu', 'cat: dung, mau_hinh: khoi_td', '11g `may:` — cùng máy khoi_td.py, nay đi qua dung.py'),
    '11:may:thung':      ('cu', 'cat: dung, mau_hinh: tron_xoay', '11g `may:` — vật tròn xoay, nay là mẫu tron_xoay của dung.py'),
    'co_san':            ('chinh', None, 'hình từ lượt trước, không chạy lại'),
    'tay':               ('ngoai_mau', None, '[14c] TikZ vẽ tay lưu ở CFG (G21), máy chép + nhancheck mỗi lượt'),
    'bo':                ('chinh', None, 'ảnh thuộc phần đã bỏ'),
    'kho':               ('chinh', None, 'bản đã duyệt lắp lại từ kho_hinh/'),
}
# đường `ngoai_mau` bị coi là CŨ cho một hình khi máy (dung.de_xuat) tìm được mẫu bằng TỪ KHÓA của đề.
# Loại 6 không nằm đây: hình học theo điểm/Oxyz dung chưa dựng được, từ khóa ("diện tích", "thiết diện") dễ báo nhầm.
CU_KHI_CO_MAU = {'sgk', 'sgk:g0:khoi', 'sgk:g0:phang', 'sgk:g0:luoi', '11', 'tay'}
# [25b] `tay` (TikZ vẽ tay, G21) cũng bị chặn khi ĐỀ có hệ Oxyz + ≥ 2 điểm/vectơ tọa độ số: mẫu `oxyz` dựng được (mặt cầu, giao đường–cầu,
#       mặt phẳng tiếp xúc/cắt cầu từ 25b) — vẽ tay để lọt lỗi quan hệ/nét khuất (L12_C5_3_3 FIG002, FIG007).
TOA_DO = re.compile(r'\(\s*(?:\\left\(\s*)?-?[\d{},.\\a-z]{1,14}\s*(?:\\text\{;\}|;)\s*-?[\d{},.\\a-z]{1,14}\s*(?:\\text\{;\}|;)\s*-?[\d{},.\\a-z]{1,14}\s*(?:\\right)?\)')


def oxyz_de(d):
    """[25b] đề không gian có ≥ 2 bộ tọa độ số (điểm/vectơ) -> mẫu oxyz dựng được"""
    return bool(re.search(r'Oxyz', d)) and len(TOA_DO.findall(d)) >= 2


def duong(v):
    """khai báo figplan của một hình -> tên đường trong BANG"""
    v = v or {}; cat = str(v.get('cat'))
    if cat == '11' and isinstance(v.get('may'), dict): return '11:may:' + str(v['may'].get('kieu', '?'))
    if cat == '11' and v.get('fallback') == 'imgprint': return '11:imgprint'
    if cat == 'sgk' and v.get('g0'): return 'sgk:g0:' + str(v['g0'])
    return cat


def danh_gia(f, v, dx=None, duyet_cu=False):
    """-> (mức, thông báo): mức '' (đạt) | 'QA' | 'CHAN'.  dx = kết quả dung.de_xuat của hình (None nếu không xét)."""
    v = v or {}; d = duong(v); tt, thay, _ = BANG.get(d, ('chinh', None, ''))
    if dx and 'thu' in dx:                                               # [01b] hình tay mà máy có mẫu: phải thử dựng, rồi nói bản dựng hỏng ở đâu
        l, mau = str(v.get('giu_loai_cu') or '').strip(), dx['mau']
        if not dx['thu']: return 'CHAN', (f'{f}: CHƯA THỬ MẪU — máy có mẫu `{mau}` mà hình đi thẳng đường vẽ tay. Điền CFG/dung.yaml rồi chạy `dung.py ve GOI {f} --cfg CFG`; '
                                          f'đề không đủ dữ liệu để khai -> dung.yaml `{f}: {{mau_hinh: ngoai_mau, ly_do: "thiếu gì"}}` rồi chạy lệnh đó')
        if len(l) < 15: return 'CHAN', f'{f}: đã thử mẫu `{mau}` ({dx["thu"]}) nhưng chưa nói vì sao bỏ: figplan `giu_loai_cu: "bản dựng hỏng ở đâu"`'
        if dx.get('chung'): return 'CHAN', f'{f}: LÝ DO CHUNG — `{l}` dùng cho nhiều hình; ghi riêng bản dựng của hình này hỏng ở đâu (nét, điểm, nhãn nào)'
        return 'QA', f'{f} VẼ TAY DÙ CÓ MẪU `{mau}` ({dx["thu"]}): {l}'
    if tt == 'cu': ly = f'đường {d} đã gỡ dần (thay bằng `{thay}`)'
    elif tt == 'ngoai_mau' and d in CU_KHI_CO_MAU and dx and dx.get('kieu') == 'dung' and dx.get('tu_khoa'):
        thay = f"cat: dung, mau_hinh: {dx['mau']}"; ly = f'hình có mẫu dựng theo đề `{dx["mau"]}` mà đang đi đường {d} (ngoài mẫu)'
    else: return '', ''
    if v.get('giu_loai_cu'): return 'QA', f'{f} QA giữ đường cũ {d}: {v["giu_loai_cu"]} — ({ly})'
    if duyet_cu: return 'QA', f'{f} QA {ly}; hình đã duyệt ở gói giao nên giữ — lần sửa hình tới chuyển sang `{thay}`'
    return 'CHAN', (f'{f}: LOẠI CŨ — {ly}. Đổi figplan thành `{thay}` rồi khai CFG/dung.yaml (`dung.py goi_y GOI --cfg CFG` in khung), '
                    f'hoặc giữ đường cũ có lý do: figplan `giu_loai_cu: "…"` (vd. đề không cho hàm, mẫu không dựng được)')


def co_mau(cfg):
    """[01b] hình máy thấy CÓ MẪU dựng theo đề -> {FIG: {mau, ket_qua}} (CFG/thu_dung.yaml do dung.py ghi + khung còn trong dung.yaml)"""
    def doc(n): p = pathlib.Path(cfg) / n; return (yaml.safe_load(p.read_text(encoding='utf-8')) or {}) if p.exists() else {}
    m = {f: {'mau': (v or {}).get('mau_hinh') or 'phang', 'ket_qua': None} for f, v in doc('dung.yaml').items() if re.fullmatch(r'FIG\d+', str(f))}
    m.update(doc('thu_dung.yaml')); return m


def tay_co_mau(cfg, plan, duyet=()):
    """[01b] vẽ tay hình CÓ MẪU chỉ được khi đã thử dựng và nói rõ mẫu hỏng ở đâu (QUY_TAC G21) -> (errs, [(FIG, mẫu, kết quả thử, lý do)])"""
    import tay_kiem; cfg = pathlib.Path(cfg); errs, ds, M = [], [], co_mau(cfg)
    for f in sorted(M):
        v = plan.get(f) or {}; p = cfg / str(v.get('file'))
        if str(v.get('cat')) != 'tay' or not p.is_file() or tay_kiem.la_bang(p.read_text(encoding='utf-8')): continue       # bảng, BBT: có công cụ riêng
        ds.append((f, M[f]['mau'], M[f].get('ket_qua'), str(v.get('giu_loai_cu') or '').strip()))
    gon = lambda l: re.sub(r'\W+', ' ', l.lower()).strip()
    dung_chung = collections.defaultdict(set)
    for f, *_, l in ds: dung_chung[gon(l)].add(plan[f].get('file'))                                     # hình trùng (cùng file) được chung lý do
    for f, mau, kq, l in ds:
        if f in duyet: continue
        muc, t = danh_gia(f, plan[f], {'thu': kq or '', 'mau': mau, 'chung': len(dung_chung[gon(l)]) > 1})
        if muc == 'CHAN': errs.append(t)
    return errs, ds


def kiem(pkg, cfg, plan=None):
    """-> (errs, qas) cho mọi hình trong figplan"""
    pkg, cfg = pathlib.Path(pkg), pathlib.Path(cfg)
    if plan is None:
        pp = cfg / 'figplan.yaml'; plan = (yaml.safe_load(pp.read_text(encoding='utf-8')) or {}) if pp.exists() else {}
    ck = cfg / 'CHECKLIST_duyet.yaml'; duyet = set((yaml.safe_load(ck.read_text(encoding='utf-8')) or {}).keys()) if ck.exists() else set()
    errs, qas, de, nc = [], [], None, None
    for f in sorted(plan):
        v = plan[f] or {}; d = duong(v); dx = None
        if d in CU_KHI_CO_MAU and not v.get('giu_loai_cu') and (pkg / 'main.tex').exists():
            ps = sorted((pkg / 'media' / 'fig').glob(f + '.*'))
            if ps:
                import dung
                if de is None: de, nc = dung.de_bai(pkg), dung.ngu_canh(pkg)
                if f in de and d == 'tay':
                    if oxyz_de(de[f][2]): dx = {'kieu': 'dung', 'mau': 'oxyz', 'tu_khoa': True}
                elif f in de:
                    try: dx = dung.de_xuat(f, dung.anh(ps[0]), nc.get(f, ''), de[f][2], None, False)
                    except Exception as e: qas.append(f'{f} QA loai_hinh: không xét được mẫu dựng theo đề ({type(e).__name__}: {e})')
        muc, s = danh_gia(f, v, dx, f in duyet)
        if muc == 'CHAN': errs.append(s)
        elif muc == 'QA': qas.append(s)
    e2, ds = tay_co_mau(cfg, plan, duyet); errs += e2
    qas += [f'{f} VẼ TAY DÙ CÓ MẪU `{m}` ({k or "chưa thử"}): {l or "không ghi lý do"}' for f, m, k, l in ds]
    return errs, qas


def _plans(paths):
    """-> [(tên gói, figplan dict, tập hình đã duyệt)] từ thư mục CFG, thư mục gói (cfg/), hoặc zip (mọi */cfg/figplan.yaml, zip lồng 1 tầng)"""
    out = []
    def tu_zip(z, ten):
        names = set(z.namelist())
        for n in sorted(names):
            if n.endswith('cfg/figplan.yaml'):
                ck = n[:-len('figplan.yaml')] + 'CHECKLIST_duyet.yaml'
                dv = set((yaml.safe_load(z.read(ck)) or {}).keys()) if ck in names else set()
                out.append((f'{ten}:{n[:-len("/cfg/figplan.yaml")] or "."}', yaml.safe_load(z.read(n)) or {}, dv))
            elif n.endswith('.zip'):
                try: tu_zip(zipfile.ZipFile(io.BytesIO(z.read(n))), f'{ten}:{n}')
                except zipfile.BadZipFile: pass
    for p in map(pathlib.Path, paths):
        if p.suffix == '.zip': tu_zip(zipfile.ZipFile(p), p.name); continue
        for fp in ([p / 'figplan.yaml'] if (p / 'figplan.yaml').exists() else sorted(p.rglob('cfg/figplan.yaml'))):
            ck = fp.parent / 'CHECKLIST_duyet.yaml'
            out.append((str(fp.parent), yaml.safe_load(fp.read_text(encoding='utf-8')) or {}, set((yaml.safe_load(ck.read_text(encoding='utf-8')) or {}).keys()) if ck.exists() else set()))
    return out


def cmd_bang(_):
    print(f'{"đường":20} {"trạng thái":10} thay bằng / ghi chú')
    for d, (tt, thay, gc) in BANG.items(): print(f'{d:20} {tt:10} {("-> " + thay + " · ") if thay else ""}{gc}')
    print('\nngoai_mau thành CŨ cho một hình khi dung.py có mẫu theo từ khóa của đề: ' + ', '.join(sorted(CU_KHI_CO_MAU)))


def cmd_kiem(a):
    errs, qas = kiem(a.pkg, a.cfg)
    for s in qas: print(s)
    for s in errs: print('CHẶN  ', s)
    print('loai_hinh:', 'ĐẠT' if not errs else f'{len(errs)} hình đi đường cũ')
    sys.exit(1 if errs else 0)


def cmd_thong_ke(a):
    plans = _plans(a.duong); dem = collections.Counter(); cu = []
    for ten, plan, dv in plans:
        for f, v in plan.items():
            d = duong(v) if (v or {}).get('cat') is not None else 'chưa phân loại'; dem[d] += 1
            if BANG.get(d, ('chinh',))[0] == 'cu': cu.append(f'{ten} {f} ({d}{", đã duyệt" if f in dv else ""})')
    print(f'{len(plans)} gói, {sum(dem.values())} hình')
    for d, n in dem.most_common(): print(f'  {d:20} {BANG.get(d, ("?",))[0]:10} {n}')
    print(f'đường CŨ còn dùng: {len(cu)} hình' + (':\n  ' + '\n  '.join(cu) if cu else ''))
    print('ĐIỀU KIỆN GỠ MÃ đường cũ: 0 hình ở kho gói giao (chạy lại các hình đó theo đường mới) và ca kiemthu của đường đó đã chuyển/bỏ.')


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('bang').set_defaults(fn=cmd_bang)
    k = sp.add_parser('kiem'); k.add_argument('pkg'); k.add_argument('--cfg', required=True); k.set_defaults(fn=cmd_kiem)
    t = sp.add_parser('thong_ke'); t.add_argument('duong', nargs='+'); t.set_defaults(fn=cmd_thong_ke)
    a = ap.parse_args(); a.fn(a)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
