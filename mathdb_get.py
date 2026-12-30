#!/usr/bin/env python3
r"""mathdb_get.py — trích hoặc sửa câu theo mã/bộ lọc trên NHIỀU gói (2026-10-23b). Dùng chung bộ đọc của mathdb_index.py.

TRÍCH (mặc định không in tọa độ hình, không in metadata):
  python mathdb_get.py NGUON... [--id MẪU] [--type LOẠI] [--level NB|TH|VD|VDC] [--section CHUỖI]
                        [--flag CỜ] [--grep REGEX] [--pkg CHUỖI]
                        [--part stem|sol|all] [--meta] [--figs] [--fields id,answer,...] [--count] [--max N]
  --level nhận cả hai kiểu: 1 = NB, 2 = TH, 3 = VD, 4 = VDC (kho giữ nhãn như nguồn).
  --id dùng mẫu kiểu shell: 'L12.C1.1_2B.C0*'.  --grep tìm trên chữ đã bỏ LaTeX (đề + lời giải).
  --fields in bảng TSV các trường (id, pkg, question_type, answer, level, section_full, figs, qa_flags, preview).
  --figs chép TikZ của hình vào chỗ \input (chỉ dùng khi cần sửa/xem hình).
SỬA (chỉ trên thư mục gói, không trên zip; thay đúng 1 chỗ trong record, ghi lại main.tex):
  python mathdb_get.py edit GOI/ --id ID --old 'chuỗi cũ' --new 'chuỗi mới'
  python mathdb_get.py edit GOI/ --id ID --set answer='a)Đ b)S c)Đ d)Đ'      (thêm/đổi trường metadata)
"""
import sys, re, fnmatch, argparse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import doc_cau, mathdb_index as mi

def get(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('src', nargs='+')
    for k in ('id', 'type', 'level', 'section', 'flag', 'grep', 'pkg', 'fields'): ap.add_argument('--' + k)
    ap.add_argument('--part', default='all', choices=['stem', 'sol', 'all'])
    ap.add_argument('--meta', action='store_true'); ap.add_argument('--figs', action='store_true')
    ap.add_argument('--count', action='store_true'); ap.add_argument('--max', type=int, default=0)
    a = ap.parse_args(argv)
    pkgs = mi.load(a.src); out = []
    for pk in pkgs:
        for r in mi.records(pk):
            if a.id and not fnmatch.fnmatch(r['id'], a.id): continue
            if a.type and r.get('question_type') != a.type: continue
            if a.level and '/'.join(map(doc_cau.so_muc, r['level'].split('/'))) != '/'.join(map(doc_cau.so_muc, a.level.split('/'))): continue   # [30c]
            if a.section and a.section.lower() not in (r['section_full'] + ' ' + r.get('section', '')).lower(): continue
            if a.flag and a.flag not in r.get('qa_flags', ''): continue
            if a.pkg and a.pkg not in r['pkg']: continue
            if a.grep and not re.search(a.grep, mi.plain(doc_cau.mo_lenh(r['stem']) + ' ' + r['sol']), re.I): continue
            r['_pk'] = pk; out.append(r)
    if a.count: print(len(out)); return
    if a.max: out = out[:a.max]
    if a.fields:
        fs = a.fields.split(','); print('\t'.join(fs))
        for r in out: print('\t'.join(str(r.get(f, '')) for f in fs))
        return
    for r in out:
        if a.part == 'stem': body = r['stem']
        elif a.part == 'sol': body = r['sol']
        else: body = r['stem'] + ('\n\\begin{loigiai}\n' + r['sol'] + '\n\\end{loigiai}' if r['sol'] else '')
        if a.figs:
            body = re.sub(r'\\input\{(fig/FIG\d+)\}', lambda m: (r['_pk'].text(m.group(1) + '.tex') or m.group(0)).split('\n', 1)[-1].rstrip('%\n'), body)
        meta = ''
        if a.meta:
            meta = '\n'.join(f'%[{k}: {v}]' for k, v in r.items() if k in ('question_type', 'answer', 'answer_from', 'section', 'figs', 'qa_flags', 'depends_on', 'source_label', 'level') and v) + '\n'
        print(f"=== {r['id']} ({r['pkg']})\n{meta}{body}\n")
    print(f'# {len(out)} record', file=sys.stderr)

def edit(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('pkg'); ap.add_argument('--id', required=True)
    ap.add_argument('--old'); ap.add_argument('--new'); ap.add_argument('--set', action='append', default=[])
    a = ap.parse_args(argv)
    p = pathlib.Path(a.pkg); p = p / 'main.tex' if p.is_dir() else p
    t = p.read_text(encoding='utf-8')
    m = re.search(r'\\begin\{(ex|lythuyet)\}\{' + re.escape(a.id) + r'\}\n.*?\\end\{\1\}', t, re.S)
    if not m: sys.exit(f'Không thấy record {a.id}')
    blk = m.group(0)
    if a.old is not None:
        n = blk.count(a.old)
        if n != 1: sys.exit(f'--old khớp {n} chỗ trong {a.id} (cần đúng 1)')
        blk = blk.replace(a.old, a.new or '')
    for kv in a.set:
        k, v = kv.split('=', 1)
        if re.search(r'^%\[' + k + r': .*\]$', blk, re.M): blk = re.sub(r'^%\[' + k + r': .*\]$', f'%[{k}: {v}]'.replace('\\', '\\\\'), blk, count=1, flags=re.M)
        else:
            lines = blk.split('\n'); i = max(j for j, l in enumerate(lines) if l.startswith('%[')) + 1
            lines.insert(i, f'%[{k}: {v}]'); blk = '\n'.join(lines)
    p.write_text(t[:m.start()] + blk + t[m.end():], encoding='utf-8')
    print(f'Đã sửa {a.id} trong {p}')

if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    if len(sys.argv) > 1 and sys.argv[1] == 'edit': edit(sys.argv[2:])
    elif len(sys.argv) > 1: get(sys.argv[1:])
    else: print(__doc__)
