#!/usr/bin/env python3
"""[31f] sync_check.py — đồng bộ quy định giữa bộ công cụ (zip) và claude.ai Project (SKILL mục 0).

  python3 sync_check.py [--prev BO_CU.zip|THU_MUC] [--state SYNC_STATE.md]

In bảng mã băm 5 tài liệu quy tắc (SKILL, CACHE, QUY_TAC_VE_HINH, QUY_TAC_G0, RUNBOOK) + phiên bản bộ công cụ, kiểm:
  - tiêu đề SKILL/RUNBOOK và MANIFEST ghi đúng phiên bản thư mục (vd. 31f);
  - [24b] dữ liệu kiểm thử đủ: mọi khung tầng 1 và file dùng chung tầng 2 có trong zip;
  - --prev: tài liệu nào ĐỔI so với bộ trước -> chỉ những file đó cần project_write;
  - --state: so với SYNC_STATE.md đang có trên project (đọc bằng project_read, lưu tạm) -> tài liệu nào project còn cũ.
Ghi SYNC_STATE.md (cạnh script) để project_write lên `claude/SYNC_STATE.md`. Thoát mã 1 nếu còn việc phải làm."""
import argparse, hashlib, pathlib, re, sys, zipfile

H = pathlib.Path(__file__).resolve().parent
DOCS = [('SKILL_LATEX_MATH_DATABASE_WORD_MATHTYPE_V3_2.md', 'claude/SKILL_LATEX_MATH_DATABASE_WORD_MATHTYPE_V3_2.md'),
        ('CACHE_CONVERTER_MTEF.md', 'claude/CACHE_CONVERTER_MTEF.md'),
        ('QUY_TAC_VE_HINH.md', 'claude/converter/QUY_TAC_VE_HINH.md'),
        ('QUY_TAC_G0.md', 'claude/converter/QUY_TAC_G0.md'),
        ('RUNBOOK.md', 'claude/converter/RUNBOOK.md')]


def sha(b): return hashlib.sha256(b.replace(b'\r\n', b'\n').rstrip(b'\n')).hexdigest()[:12]


def read_prev(p):
    p = pathlib.Path(p); out = {}
    if p.is_dir():
        for f, _ in DOCS:
            if (p / f).exists(): out[f] = sha((p / f).read_bytes())
    else:
        with zipfile.ZipFile(p) as z:
            for n in z.namelist():
                b = n.split('/')[-1]
                if b in dict(DOCS): out[b] = sha(z.read(n))
    return out


def kiem_du_lieu():
    """[24b] dữ liệu kiểm thử đủ trước khi đóng zip: khung tầng 1 (ca.json `khung`) và file dùng chung tầng 2 (`_chung.json`).
    (24a đóng thiếu kiemthu/khung/46bb0e60be74b87f.zip -> 12 ca 2_3_* LỖI.)"""
    import json
    K = H / 'kiemthu'; out = []
    for c in sorted((K / 'nho').glob('*/ca.json')) if (K / 'nho').exists() else []:
        k = json.loads(c.read_text(encoding='utf-8')).get('khung')
        if k and not (K / 'khung' / f'{k}.zip').exists(): out.append(f'thiếu kiemthu/khung/{k}.zip (ca {c.parent.name})')
    for c in sorted((K / 'hinh').glob('*/_chung.json')) if (K / 'hinh').exists() else []:
        for ten in json.loads(c.read_text(encoding='utf-8')).values():
            if not (K / 'chung' / ten).exists(): out.append(f'thiếu kiemthu/chung/{ten} (ca {c.parent.name})')
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--prev'); ap.add_argument('--state'); a = ap.parse_args()
    m = re.search(r'mathdb_tools_(\d{4}-\d{2}-\d{2})([a-z])$', H.name)
    ver = (m.group(1)[-2:] + m.group(2)) if m else '?'
    rows, todo = [], []
    for f, pp in DOCS:
        b = (H / f).read_bytes(); rows.append((f, pp, sha(b), b.decode('utf-8').count('\n') + 1))
    for f in ('SKILL_LATEX_MATH_DATABASE_WORD_MATHTYPE_V3_2.md', 'RUNBOOK.md'):
        first = (H / f).read_text(encoding='utf-8').split('\n', 1)[0]
        if f'({ver})' not in first: todo.append(f'tiêu đề {f} chưa ghi ({ver}): {first[:70]}')
    man = (H / 'MANIFEST_mathdb_tools.md').read_text(encoding='utf-8')
    if H.name + '.zip' not in man.split('\n', 1)[0]: todo.append(f'MANIFEST dòng đầu chưa là {H.name}.zip')
    if not re.search(r'(?m)^' + re.escape(ver) + r'\b', man): todo.append(f'MANIFEST chưa có dòng nhật ký "{ver}: …"')
    todo += kiem_du_lieu()
    changed = []
    if a.prev:
        prev = read_prev(a.prev)
        changed = [f for f, _, h, _ in rows if prev.get(f) != h]
    stale = []
    if a.state:
        st = pathlib.Path(a.state).read_text(encoding='utf-8')
        for f, pp, h, _ in rows:
            mm = re.search(r'\|\s*`?' + re.escape(pp) + r'`?\s*\|\s*`?([0-9a-f]{12})', st)
            if not mm or mm.group(1) != h: stale.append(pp)
    lines = [f'# SYNC_STATE — {H.name}', '',
             f'Mã băm {len(DOCS)} tài liệu quy tắc trong bộ công cụ. Project phải trùng bảng này (SKILL mục 0). Sinh bằng `sync_check.py`.', '',
             '| tài liệu (project) | sha256[:12] | dòng |', '|---|---|---|']
    lines += [f'| `{pp}` | `{h}` | {n} |' for f, pp, h, n in rows]
    (H / 'SYNC_STATE.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))
    print()
    if a.prev: print('ĐỔI so với bộ trước (cần project_write):', ', '.join(dict(DOCS)[f] for f in changed) or 'không')
    try:   # [10b] tài liệu quy tắc: không dấu lịch sử, dòng ngắn (model cấp thấp) — chỉ báo
        import gon_tailieu as _g
        _l = [x for f in _g.DOCS if (H / f).exists() for x in _g.kiem_text((H / f).read_text(encoding='utf-8'), f)]
        _ls = [x for x in _l if 'lịch sử' in x]
        print(f'gon_tailieu: {len(_ls)} dấu lịch sử, {len(_l) - len(_ls)} dòng > {_g.DAI} ký tự' + (' — chạy `python3 gon_tailieu.py sua` trước khi đóng zip' if _ls else ''))
    except Exception as e: print('gon_tailieu: không chạy được:', e)
    if a.state: print('PROJECT CÒN CŨ (cần project_write):', ', '.join(stale) or f'không — project trùng zip {len(DOCS)}/{len(DOCS)}')
    for t in todo: print('CẦN SỬA:', t)
    can = sorted(set([f for f in changed] + [f for f, pp, _, _ in rows if pp in stale]))   # [25g] lệnh project_write dùng local_path (không dán nội dung: tiết kiệm token)
    for f in can + ['SYNC_STATE.md']:
        print(f"LỆNH: project_write path={dict(DOCS).get(f, 'claude/SYNC_STATE.md')} local_path={H / f}   (đọc trọn file một lần trong phiên trước khi ghi)")
    print(f'-> cập nhật bộ nhớ dự án (phiên bản {H.name})')
    sys.exit(1 if todo or stale or (a.prev and changed and not a.state) else 0)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
