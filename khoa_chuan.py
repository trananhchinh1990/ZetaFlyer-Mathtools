#!/usr/bin/env python3
"""khoa_chuan.py — [14c] KHÓA CHUẨN bằng git: so bộ công cụ hiện tại (kể cả chưa commit) với commit lúc clone.

Thêm ca kiểm thử mới thì tự do. Những thay đổi sau làm công cụ LỎNG RA hoặc làm mất bằng chứng "không hỏng cái cũ",
máy liệt kê để người dùng duyệt trước khi push (SKILL mục 0):
  1. ca kiểm thử bị XÓA hoặc SỬA (kiemthu/nho, kiemthu/hinh, kiemthu/chung, kiemthu/khung, hoiquy/) — gồm cả ghi lại chuẩn (--cap-nhat);
  2. khóa miễn MỚI trong danh mục so_mien.MIEN (cửa kiểm mới có thể được miễn);
  3. hằng số VIẾT HOA (ngưỡng, giới hạn) trong *.py đổi giá trị hoặc bị bỏ (siết hay nới — người duyệt xem);
  4. khóa miễn bị BỎ khỏi danh mục (sổ miễn thôi đếm), file *.py bị xóa, công cụ kiểm (CONG_CU_KIEM) bị sửa.
sync_check.py --prev A --commit B: có mục cần duyệt mà commit A..B không có dòng `Người dùng duyệt:` -> CHƯA ĐỒNG BỘ.

Dùng:  python3 khoa_chuan.py [--prev COMMIT] [--den COMMIT]   # mặc định origin/main -> cây làm việc
Mã thoát: 0 = không có gì cần duyệt · 2 = có mục CẦN NGƯỜI DÙNG DUYỆT · 1 = không so được (không có git/ref).
kiemthu.py tự gọi sau 5 tầng (in tối đa 15 dòng).
"""
import argparse, pathlib, re, subprocess, sys

T = pathlib.Path(__file__).resolve().parent
VUNG = ('kiemthu/', 'hoiquy/')
HANG = re.compile(r'(?m)^[ \t]*([A-Z][A-Z0-9_]*)\s*(?::\s*\w+\s*)?=\s*(-?[\d_.]+(?:[eE]-?\d+)?)\s*(?:[#;].*)?$')
CONG_CU_KIEM = ('khoa_chuan.py', 'so_mien.py', 'kiemthu.py', 'hoiquy.py', 'kichban.py', 'taomau.py')
_MIEN = re.compile(r'(?s)\nMIEN\s*=\s*\{(.*?)\n\}')
MAX_IN = 15


def git(*a):
    r = subprocess.run(['git', '-C', str(T), *a], capture_output=True, text=True)
    return r.returncode, r.stdout


def ref_mac_dinh():
    for r in ('origin/main', '@{u}'):
        if git('rev-parse', '--verify', '-q', r)[0] == 0: return r
    return None


def ca_cua(p):
    s = p.split('/')
    if s[0] == 'kiemthu' and len(s) > 2 and s[1] in ('nho', 'hinh'): return f'{s[1]}/{s[2]}'
    if s[0] == 'hoiquy' and len(s) > 2: return f'hoiquy/{s[1]}'
    return p


def _mien(txt):
    m = _MIEN.search(txt or '')
    return set(re.findall(r"(?m)^\s*'([a-z_0-9]+)'\s*:", m.group(1))) if m else set()


def _doc(den, p):
    if den: return git('show', f'{den}:{p}')[1]
    f = T / p
    return f.read_text(encoding='utf-8', errors='ignore') if f.exists() else ''


def kiem(ref=None, den=None):
    """-> (danh sách mục cần duyệt, ref đã dùng) ; None nếu không so được. den=None: so với cây làm việc"""
    if git('rev-parse', '--git-dir')[0] != 0: return None, 'không phải repo git'
    ref = ref or ref_mac_dinh()
    if not ref or git('rev-parse', '--verify', '-q', ref + '^{commit}')[0] != 0: return None, f'không có ref {ref or "origin/main"}'
    _, out = git('diff', '--name-status', '--no-renames', ref, *([den] if den else []), '--')
    muc, sua, xoa, py = [], {}, {}, []
    for l in out.splitlines():
        st, p = l.split('\t', 1)
        if p.startswith(VUNG) and '__pycache__' not in p:
            if st == 'D': xoa.setdefault(ca_cua(p), []).append(p)
            elif st == 'M': sua.setdefault(ca_cua(p), []).append(p)
        elif p.endswith('.py') and st == 'M': py.append(p)
        elif p.endswith('.py') and st == 'D' and '/' not in p: muc.append(f'XÓA công cụ {p}')
        if p in CONG_CU_KIEM and st == 'M': muc.append(f'SỬA công cụ kiểm {p} (cửa kiểm có thể đổi)')
    for c, fs in sorted(xoa.items()): muc.append(f'XÓA ca/dữ liệu kiểm thử {c} ({len(fs)} file)')
    for c, fs in sorted(sua.items()):
        if c not in xoa: muc.append(f'SỬA ca/chuẩn kiểm thử {c}: ' + ', '.join(pathlib.Path(f).name for f in fs[:3]) + (' …' if len(fs) > 3 else ''))
    rc, cu = git('show', f'{ref}:so_mien.py')
    if rc == 0:
        a, b = _mien(cu), _mien(_doc(den, 'so_mien.py'))
        for k in sorted(b - a): muc.append(f'KHÓA MIỄN MỚI `{k}` (so_mien.MIEN)')
        for k in sorted(a - b): muc.append(f'KHÓA MIỄN BỊ BỎ khỏi danh mục `{k}` (sổ miễn thôi đếm)')
    for p in py:
        rc, cu = git('show', f'{ref}:{p}')
        if rc != 0: continue
        a, b = dict(HANG.findall(cu)), dict(HANG.findall(_doc(den, p)))
        for k in sorted(set(a)):
            if k not in b: muc.append(f'HẰNG SỐ {p}: {k} = {a[k]} bị bỏ/đổi dạng')
            elif a[k] != b[k]: muc.append(f'HẰNG SỐ {p}: {k} {a[k]} → {b[k]}')
    return muc, ref


def da_duyet(ref, den):
    """commit ref..den có dòng `Người dùng duyệt:`?"""
    return 'Người dùng duyệt:' in git('log', '--format=%B', f'{ref}..{den}')[1]


def dong(ref=None, den=None):
    """dòng in cho kiemthu / báo cáo cuối"""
    muc, r = kiem(ref, den)
    if muc is None: return [f'KHÓA CHUẨN: không so được ({r})'], 1
    sha = git('rev-parse', '--short', r)[1].strip()
    if not muc: return [f'KHÓA CHUẨN: không có thay đổi cần duyệt (so với {sha})'], 0
    out = [f'KHÓA CHUẨN: {len(muc)} mục CẦN NGƯỜI DÙNG DUYỆT (so với {sha}):'] + ['  ' + m for m in muc[:MAX_IN]]
    if len(muc) > MAX_IN: out.append(f'  … và {len(muc) - MAX_IN} mục nữa (python3 khoa_chuan.py)')
    out.append('MODEL_CAN_LAM: hỏi người dùng, nêu lý do một dòng cho từng mục; chỉ push khi được duyệt,'
               ' thân commit ghi `Người dùng duyệt: <lời người dùng>`; không duyệt -> hoàn lại thay đổi đó')
    return out, 2


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--prev'); ap.add_argument('--den'); a = ap.parse_args()
    o, rc = dong(a.prev, a.den); print('\n'.join(o)); sys.exit(rc)
