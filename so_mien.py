#!/usr/bin/env python3
"""so_mien.py — [14c] SỔ MIỄN TRỪ: đếm mọi chỗ một cửa kiểm bị miễn/hạ thành QA trong CFG của một gói.

Mục đích: cửa miễn không được mở thêm mà không ai thấy. onepass in 1 dòng `SỔ MIỄN: …` cuối lượt;
khoa_chuan.py báo khi danh mục MIEN dưới đây có thêm khóa (thêm khóa miễn mới = cần người dùng duyệt).

Dùng:  python3 so_mien.py CFG            # in 1 dòng: tổng + từng khóa
       python3 so_mien.py --danh-muc     # in danh mục khóa miễn
Thêm một khóa miễn mới vào công cụ → PHẢI thêm vào MIEN (kèm mô tả), không thì sổ không đếm.
"""
import json, pathlib, re, sys

MIEN = {   # khóa -> cửa kiểm bị miễn (chỉ khóa có tác dụng cho qua / hạ CHẶN thành QA)
    'bo_qua':            'bo_qua.yaml: lint, eqcheck, oxyz, PA, KIEM báo nhầm (mỗi dòng = 1 miễn)',
    'nen_xam':           'figflow: miền tô xám của gốc coi là nền',
    'fallback':          'figflow: hình để ảnh (imgprint) thay cho vẽ lại',
    'nhan_cho_phep':     'nhancheck: nhãn chạm nét được phép',
    'tay_cho_phep':      'taylint: lỗi trình bày hình vẽ tay được phép',
    'net_cho_phep':      'oxyz: cạnh được phép khác khai báo',
    'khong_yeu_to_toan': 'figflow: ảnh chụp không có yếu tố toán (không vẽ lại)',
    'giu_loai_cu':       'loai_hinh: dùng đường vẽ cũ/ngoài mẫu',
    'cautruc_mien':      'cautruc: không so cấu trúc nét',
    'kiemke_bo_vung':    'kiemke: vùng mực gốc không kiểm kê',
    'quan_he_mien':      'figflow: không kiểm quan hệ toán',
    'quan_he_goc_sai':   'g0check: gốc sai quan hệ, vẽ như gốc',
    'net_thieu_mien':    'figflow: nét gốc thiếu được phép',
    'chong_mien':        'figflow: không chồng hình với gốc',
    'nguoi_dung_giu_anh': 'figflow: người dùng chọn giữ ảnh',
    'nhan_duyet_giu':    'G0.6: nhãn đè giữ như gốc',
    'soi_ghi_chu':       'soi: ô khớp nét thấp có ghi chú',
    'ignore':            'geo_tikz/figflow: vùng che không xét',
    'giu_goc':           'mohinh3d/g0: điểm giữ như gốc, không nắn',
    'skip_edge_check':   'geo_tikz/figflow: cạnh không kiểm',
    'fig_allow':         'fix_source: hình lệch nguồn được cho phép (FIG_ALLOW trong spec .py)',
}
_PY = re.compile(r'\b(giu_goc|quan_he_goc_sai)\s*\(')
_FA = re.compile(r'(?s)\bFIG_ALLOW\s*=\s*\{(.*?)\}')


def _dem_yaml(x, c):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in MIEN and k != 'bo_qua' and v not in (None, False, [], {}, ''):
                c[k] = c.get(k, 0) + (len(v) if k == 'ignore' and isinstance(v, list) else 1)
            _dem_yaml(v, c)
    elif isinstance(x, list):
        for v in x: _dem_yaml(v, c)


def dem(cfg):
    """{khóa: số lần} trong thư mục CFG (yaml + script .py); bo_qua.yaml đếm theo số dòng khai."""
    cfg = pathlib.Path(cfg); c = {}
    if not cfg.is_dir(): return c
    import yaml
    for f in sorted(cfg.rglob('*')):
        if not f.is_file() or 'nhap' in f.relative_to(cfg).parts: continue
        if f.suffix in ('.yaml', '.yml'):
            try: y = yaml.safe_load(f.read_text(encoding='utf-8'))
            except Exception: c['(yaml lỗi, chưa đếm)'] = c.get('(yaml lỗi, chưa đếm)', 0) + 1; continue
            if f.name == 'bo_qua.yaml':
                n = len(y) if isinstance(y, (dict, list)) else 0
                if n: c['bo_qua'] = c.get('bo_qua', 0) + n
            else: _dem_yaml(y, c)
        elif f.suffix == '.py':
            t = f.read_text(encoding='utf-8', errors='ignore')
            for m in _PY.finditer(t): c[m.group(1)] = c.get(m.group(1), 0) + 1
            for m in _FA.finditer(t):
                n = len(re.findall(r"['\"]FIG\w+['\"]\s*:", m.group(1)))
                if n: c['fig_allow'] = c.get('fig_allow', 0) + n
    return c


def dong(cfg):
    c = dem(cfg)
    if not c: return 'SỔ MIỄN: 0'
    return f'SỔ MIỄN: {sum(c.values())} (' + ', '.join(f'{k} {v}' for k, v in sorted(c.items(), key=lambda t: -t[1])) + ')'


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--danh-muc':
        for k, v in MIEN.items(): print(f'{k:20s} {v}')
    elif len(sys.argv) > 1: print(dong(sys.argv[1]))
    else: print(__doc__)
