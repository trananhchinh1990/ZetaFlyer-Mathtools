#!/usr/bin/env python3
"""[16b] tra_loi.py — tra cách xử lý một thông báo lỗi trong LOI_HAY_GAP.md (không cần đọc cả bảng).

  python3 tra_loi.py "<dán nguyên dòng lỗi>" [-n 3]

Chấm điểm từng dòng bảng theo số cụm từ khóa (chữ in hoa, `mã`, từ ≥ 3 ký tự) trùng với dòng lỗi;
in tối đa n dòng điểm cao nhất (cột "Thông báo" → "Làm"). Không khớp dòng nào → in gợi ý xem cả bảng.
"""
import argparse, pathlib, re, sys, unicodedata

H = pathlib.Path(__file__).resolve().parent
BANG = H / 'LOI_HAY_GAP.md'


def chuan(s):
    return unicodedata.normalize('NFC', s).lower()


def tu(s):
    s = chuan(s)
    s = re.sub(r'[`*_|(){}\[\]"“”:;,.…/\\=<>]', ' ', s)
    return {w for w in s.split() if len(w) >= 3 and not w.isdigit()}


def dong_bang():
    out = []
    for l in BANG.read_text(encoding='utf-8').splitlines():
        if not l.startswith('| ') or l.startswith('| Thông báo') or l.startswith('|---'):
            continue
        o = [c.strip() for c in l.strip().strip('|').split(' | ')]
        if len(o) >= 2:
            out.append((o[0], ' | '.join(o[1:])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('loi', nargs='+')
    ap.add_argument('-n', type=int, default=3)
    a = ap.parse_args()
    q = ' '.join(a.loi)
    qt = tu(q); qc = chuan(q)
    diem = []
    for tb, lam in dong_bang():
        # cụm trong `...` của cột thông báo: khớp nguyên cụm được điểm cao
        cum = [chuan(c).strip(' …') for c in re.findall(r'`([^`]+)`', tb)]
        s = sum(3 for c in cum if len(c) >= 4 and any(p.strip() and p.strip() in qc for p in c.split('…') if len(p.strip()) >= 4))
        s += len(qt & tu(tb))
        if s:
            diem.append((s, tb, lam))
    diem.sort(key=lambda x: -x[0])
    if not diem or diem[0][0] < 2:
        print(f'KHÔNG KHỚP dòng nào trong {BANG.name}: đọc thông báo đầy đủ của công cụ (thường có MODEL_CAN_LAM / LỆNH TIẾP), '
              f'hoặc xem cả bảng: grep -n "<từ khóa>" {BANG}')
        return 1
    for s, tb, lam in diem[:a.n]:
        print(f'[{s}] {tb}\n    → {lam}\n')
    return 0


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    sys.exit(main())
