#!/usr/bin/env python3
"""dau_goi.py — [30c] DẤU của gói: phát hiện chỗ NGƯỜI (hoặc model) sửa thẳng trong gói để onepass không xóa mất.

  python3 dau_goi.py GOI            # gói (thư mục _V2, hoặc gói giao đã giải nén) đã bị sửa ở câu/hình nào

Hai dấu, cùng dạng {khóa: mã băm}, khóa = mã câu, `ngoai_cau` (chữ ngoài các câu), `fig/<tệp>`:
  GOI/QA/DAU_GOI.json    bản LÀM VIỆC: onepass ghi khi dựng xong main.tex; mỗi công cụ chạy trên gói (bao_loi gọi `theo_doi`) tự ghi lại
                         phần do CHÍNH NÓ đổi, chỗ đã bị sửa tay trước đó vẫn giữ mã cũ nên vẫn bị báo.
  GOI/cfg/DAU_GOI.json   bản GIAO (công thức đã đổi dạng \\[…\\]): pack ghi khi onepass đóng gói; đi theo zip.
Không tính: QA/, media/, cfg/, PDF, dòng %[built_at], khoảng trắng cuối dòng. Gói cũ chưa có dấu -> None (không kết luận được).
"""
import hashlib, json, pathlib, re, shutil, sys

LAM_VIEC, GIAO = 'QA/DAU_GOI.json', 'cfg/DAU_GOI.json'
SUA = 'SUA_TAY'   # mã giả ghi vào bản giao cho chỗ đã sửa tay trước khi đóng gói: không bao giờ khớp -> luôn bị báo
CAU = re.compile(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}.*?\\end\{\1\}', re.S)
KHONG_THEO_DOI = {'onepass', 'mathdb_get', 'dau_goi', 'kiemthu', 'kichban', 'hoiquy'}   # mathdb_get edit = sửa tay


def _ma(b):
    return hashlib.sha256(b).hexdigest()[:16]


def khoi(tex):
    """main.tex -> {khóa: nội dung} (câu trùng mã: thêm #2, #3)"""
    t = '\n'.join(l.rstrip() for l in tex.replace('\r\n', '\n').split('\n') if not l.startswith('%[built_at')).strip()
    ra, ngoai, i = {}, [], 0
    for m in CAU.finditer(t):
        k, n = m.group(2), 2
        while k in ra: k = f'{m.group(2)}#{n}'; n += 1
        ra[k] = m.group(0); ngoai.append(t[i:m.start()]); i = m.end()
    ra['ngoai_cau'] = '\n'.join(ngoai + [t[i:]])
    return ra


def tinh(goi):
    goi = pathlib.Path(goi)
    d = {k: _ma(v.encode()) for k, v in khoi((goi / 'main.tex').read_text(encoding='utf-8')).items()}
    if (goi / 'fig').is_dir():
        for f in sorted((goi / 'fig').rglob('*')):
            if f.is_file(): d[f.relative_to(goi).as_posix()] = _ma(f.read_bytes())
    return d


def doc(goi, ten):
    try: return json.loads((pathlib.Path(goi) / ten).read_text(encoding='utf-8'))
    except (OSError, ValueError): return None


def lech(goi, ten=LAM_VIEC):
    """-> danh sách khóa khác dấu (đổi, thêm, mất); [] = nguyên; None = không có dấu / không có main.tex"""
    cu = doc(goi, ten)
    if cu is None or not (pathlib.Path(goi) / 'main.tex').is_file(): return None
    moi = tinh(goi)
    return [k for k in dict.fromkeys([*cu, *moi]) if cu.get(k) != moi.get(k)]


def ghi(goi, ten=LAM_VIEC, sua=(), cu=None):
    """ghi dấu theo hiện trạng; `sua` = khóa đã bị sửa tay: giữ mã cũ (cu) hoặc mã giả, để lần sau vẫn báo"""
    d = tinh(goi)
    for k in sua: d[k] = (cu or {}).get(k, SUA)
    p = pathlib.Path(goi) / ten; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding='utf-8')


def theo_doi(argv=None):
    """[bao_loi gọi] công cụ chạy trên gói có dấu: nhớ chỗ đã sửa tay lúc bắt đầu, lúc thoát ghi lại phần công cụ vừa đổi"""
    argv = sys.argv if argv is None else argv
    if not argv or pathlib.Path(argv[0]).stem in KHONG_THEO_DOI: return
    import atexit
    xong = set()
    for a in argv[1:]:
        try:
            p = pathlib.Path(a)
            if a.startswith('-') or not p.exists(): continue
            goi = next((q for q in (p.resolve(), *list(p.resolve().parents)[:2]) if (q / LAM_VIEC).is_file()), None)
        except (OSError, ValueError): continue
        if goi is None or goi in xong: continue
        xong.add(goi); cu = doc(goi, LAM_VIEC); sua = lech(goi)
        if sua is None: continue

        def _ghi(goi=goi, cu=cu, sua=sua):
            try:
                if (goi / LAM_VIEC).is_file() and lech(goi) != sua: ghi(goi, sua=sua, cu=cu)
            except (OSError, ValueError): pass
        atexit.register(_ghi)


def ten_cho(ks, n=12):
    return ', '.join('chữ ngoài các câu' if k == 'ngoai_cau' else k for k in ks[:n]) + (f' … (tổng {len(ks)})' if len(ks) > n else '')


def cat_giu(goi, noi):
    """chép main.tex + fig/ của gói sang `noi` (không ghi đè bản giữ trước: thêm _2, _3)"""
    goi, noi = pathlib.Path(goi), pathlib.Path(noi); p, n = noi, 2
    while p.exists(): p = noi.with_name(f'{noi.name}_{n}'); n += 1
    p.mkdir(parents=True); shutil.copy(goi / 'main.tex', p)
    if (goi / 'fig').is_dir(): shutil.copytree(goi / 'fig', p / 'fig')
    return p


def con_thieu(da_sua, moi, khoa):
    """sau khi chuyển lại: chỗ sửa tay (`khoa`) nào ở bản `da_sua` chưa có trong gói `moi` (so ở dạng công thức \\(…\\))"""
    import ban_giao, hienthi
    da_sua, moi = pathlib.Path(da_sua), pathlib.Path(moi)
    gon = lambda s: re.sub(r'\s+', '', re.sub(r'(?m)^%.*$', '', s))
    a, b = (khoi(ban_giao.chuyen(hienthi.ve_dong((g / 'main.tex').read_text(encoding='utf-8')))[0]) for g in (da_sua, moi)); ra = []
    for k in khoa:
        if k.startswith('fig/'):
            x, y = da_sua / k, moi / k
            if (x.read_bytes() if x.is_file() else b'') != (y.read_bytes() if y.is_file() else b''): ra.append(k)
        elif gon(a.get(k, '')) != gon(b.get(k, '')): ra.append(k)
    return ra


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    if len(sys.argv) != 2: print(__doc__); sys.exit(2)
    g = pathlib.Path(sys.argv[1]); r = lech(g) if (g / LAM_VIEC).is_file() else lech(g, GIAO)
    print('dau_goi: gói chưa có dấu (đóng trước bản 30c) — không biết đã sửa tay hay chưa' if r is None else
          'dau_goi: nguyên như lúc máy đóng gói' if not r else f'dau_goi: đã sửa tay {len(r)} chỗ: {ten_cho(r, 99)}')
