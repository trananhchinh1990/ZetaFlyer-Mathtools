#!/usr/bin/env python3
"""kichban.py — [10c] tầng 5 kiểm thử: KỊCH BẢN MODEL CẤP THẤP trên ca đầy đủ hoiquy/4_4.

Chạy như một model yếu chỉ làm đúng MODEL_CAN_LAM / LỆNH TIẾP (sửa CFG theo khuôn cố định), kiểm phần HƯỚNG DẪN của công cụ:
  B1 onepass --scan            -> mã 1; đúng MỘT dòng MODEL_CAN_LAM; figplan có `lenh:` cho hình ngoài mẫu; dung.yaml oxyz FIG004 điền sẵn đủ 8 đỉnh
  B2 chạy lại chưa điền cat    -> mã 1 (CHẶN cat), không bước nào tự duyệt
  B3 g0_dan bước 1 (FIG001)    -> máy tự ghi dòng figplan: không `qa_da_bao`, quan_he_kiem đọc từ đề (M trung_diem B C)
  B4 mọi hình còn lại để ảnh   -> thiếu `da_thu` thì gate CHẶN (mã 1)
  B5 khai da_thu + qa_da_bao   -> mã 2 CHỜ NGƯỜI DÙNG: `LỆNH TIẾP: (không có`, lệnh duyệt chỉ ở LỆNH_NGƯỜI_DÙNG
  B6 figflow duyet thiếu --nguoi-dung -> từ chối; có -> nhận
  B7 onepass --hinh            -> mã 3 (còn lint) hoặc 2 (hình để ảnh chờ người dùng), không bao giờ 0 "XONG" khi còn việc
Mọi bước: không traceback; `LỆNH TIẾP:` không bao giờ chứa `duyet`; YAML khuôn mẫu không có `qa_da_bao: true` ghi sẵn.

  python3 kichban.py            # ~3–4 phút (5 lượt onepass)
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

T = pathlib.Path(__file__).resolve().parent
CA = T / 'hoiquy' / '4_4'
PY = sys.executable


def chay(cmd, cwd):
    import os   # [18b] bộ nhớ khớp riêng cho lượt kịch bản (thư mục tạm, mới mỗi lần) -> các bước sau không khớp lại cùng hình (138 s -> 97 s)
    env = {**os.environ, 'MATHDB_KHOP_DEM': '1', 'MATHDB_CACHE': str(pathlib.Path(cwd) / '_cache_kichban')}
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def kiem_chung(ten, o, loi):
    if 'Traceback' in o: loi.append(f'{ten}: có traceback')
    for l in o.splitlines():
        if l.startswith('LỆNH TIẾP:') and 'duyet' in l: loi.append(f'{ten}: LỆNH TIẾP chứa duyet (model tự duyệt): {l[:120]}')


def main():
    if not (CA / 'nguon' / '4_4.docx').exists(): print('kichban: thiếu hoiquy/4_4 — bỏ qua'); return []
    kq, loi = [], []
    with tempfile.TemporaryDirectory(prefix='kichban_') as d:
        d = pathlib.Path(d); shutil.copy(CA / 'nguon' / '4_4.docx', d); shutil.copy(CA / 'nguon' / '4_4.pdf', d)
        cfg = d / 'CFG'; goi = d / 'OUT' / 'L12_C2_4_4_V1'; goi2 = d / 'OUT' / 'L12_C2_4_4_V2'
        BASE = [PY, T / 'onepass.py', '4_4.docx', '4_4.pdf', 'OUT', '--code', '4_4', '--dir', 'CFG', '--prefix', 'L12_C2_4_4',
                '--id-prefix', 'L12.C2.4_4', '--lop', '12', '--chuong', '2']
        def buoc(ten, cmd, ma, them=None):
            rc, o = chay(cmd, d); kiem_chung(ten, o, loi)
            ok = rc in (ma if isinstance(ma, tuple) else (ma,))
            if not ok: loi.append(f'{ten}: mã {rc}, cần {ma}\n' + '\n'.join(o.splitlines()[-8:]))
            if them:
                for m in them(o):
                    loi.append(f'{ten}: {m}')
            kq.append((f'kichban_{ten}', 'KHỚP' if ok else 'KHÁC', '')); return o
        # B1
        def b1(o):
            n = sum(1 for l in o.splitlines() if l.startswith('MODEL_CAN_LAM'))
            if n != 1: yield f'{n} dòng MODEL_CAN_LAM (cần 1)'
            pl = yaml.safe_load((cfg / 'figplan.yaml').read_text(encoding='utf-8')) or {}
            if not any((v or {}).get('lenh') for v in pl.values()): yield 'figplan không có dòng lenh cho hình ngoài mẫu'
            du = yaml.safe_load((cfg / 'dung.yaml').read_text(encoding='utf-8')) or {}
            dm = ((du.get('FIG004') or {}).get('diem') or {})
            if len([k for k in dm if k in ("A", "B", "C", "D", "A'", "B'", "C'", "D'")]) != 8: yield f'dung.yaml FIG004 chưa đủ 8 đỉnh hình hộp: {list(dm)}'
            for f in ('figplan.yaml', 'dung.yaml'):
                if re.search(r'qa_da_bao:\s*true', (cfg / f).read_text(encoding='utf-8')): yield f'{f} ghi sẵn qa_da_bao: true'
        buoc('b1_scan', BASE + ['--scan'], 1, b1)
        # B2
        buoc('b2_chua_dien', BASE, 1, lambda o: [] if 'cat' in o else ['không báo thiếu cat'])
        # B3 g0_dan bước 1
        def b3(o):
            v = (yaml.safe_load((cfg / 'figplan.yaml').read_text(encoding='utf-8')) or {}).get('FIG001') or {}
            if v.get('qa_da_bao'): yield 'g0_dan ghi qa_da_bao'
            if 'M trung_diem B C' not in (v.get('quan_he_kiem') or []): yield f'quan_he_kiem không đọc được từ đề: {v.get("quan_he_kiem")}'
            if v.get('g0') != 'khoi': yield f'g0 = {v.get("g0")} (cần khoi: tứ diện)'
        buoc('b3_g0_dan_figplan', [PY, T / 'g0_dan.py', goi, 'FIG001', '--cfg', cfg], 1, b3)
        # B4 các hình null -> để ảnh, chưa khai da_thu
        pl = yaml.safe_load((cfg / 'figplan.yaml').read_text(encoding='utf-8')) or {}
        for f, v in pl.items():
            if isinstance(v, dict) and (v.get('cat') is None or v.get('g0')): pl[f] = {'cat': 11, 'fallback': 'imgprint', 'ly_do': 'kịch bản kiểm thử'}
        (cfg / 'figplan.yaml').write_text(yaml.safe_dump(pl, allow_unicode=True), encoding='utf-8')
        buoc('b4_de_anh_thieu_da_thu', BASE, 1, lambda o: [] if 'da_thu' in o else ['gate không đòi da_thu'])
        # B5
        for f, v in pl.items():
            if isinstance(v, dict) and v.get('fallback'): v['da_thu'] = 'g0_dan — CHẶN (kịch bản kiểm thử, mô phỏng)'
            if isinstance(v, dict) and v.get('cat') == 'dung': v['qa_da_bao'] = True
        (cfg / 'figplan.yaml').write_text(yaml.safe_dump(pl, allow_unicode=True), encoding='utf-8')
        def b5(o):
            if 'LỆNH TIẾP: (không có' not in o: yield 'mã 2 mà LỆNH TIẾP không để trống'
            if not re.search(r'LỆNH_NGƯỜI_DÙNG.*duyet.*--nguoi-dung', o): yield 'không có dòng LỆNH_NGƯỜI_DÙNG với duyet --nguoi-dung'
        o5 = buoc('b5_cho_nguoi_dung', BASE, 2, b5)
        if 'DỪNG ở 4d' not in o5:   # dừng vì QA (qa_da_bao) -> lượt nữa
            o5 = buoc('b5b_cho_nguoi_dung', BASE + ['--hinh'], 2, b5)
        # B6
        rc, o = chay([PY, T / 'figflow.py', 'duyet', goi2, 'all', '--cfg', cfg], d); kiem_chung('b6', o, loi)
        kq.append(('kichban_b6_duyet_thieu_nguoi_dung', 'KHỚP' if rc else 'KHÁC', '' if rc else 'duyet chạy được khi thiếu --nguoi-dung'))
        rc, o = chay([PY, T / 'figflow.py', 'duyet', goi2, 'all', '--cfg', cfg, '--nguoi-dung', 'kịch bản: duyệt'], d)
        kq.append(('kichban_b6_duyet_co_nguoi_dung', 'KHỚP' if rc == 0 else 'KHÁC', '' if rc == 0 else o[-400:]))
        # B7
        def b7(o):
            if re.search(r'(?m)^XONG', o) and not re.search(r'CHƯA ĐƯỢC GIAO|CHỜ NGƯỜI DÙNG', o): yield 'XONG mà không báo việc còn lại'
        buoc('b7_hinh_con_viec', BASE + ['--hinh'], (2, 3), b7)
    if loi: kq.append(('kichban_chi_tiet', 'KHÁC', '\n'.join(loi)))
    return kq


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    r = main()
    for n, s, m in r: print(f'[{s}] {n}' + (f'\n    {m}' if m else ''))
    bad = [x for x in r if x[1] != 'KHỚP']
    print('KỊCH BẢN:', 'ĐẠT' if not bad else f'{len(bad)} mục KHÁC'); sys.exit(1 if bad else 0)
