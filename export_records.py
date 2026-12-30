"""Sinh records.json từ main.tex (MathDB, record_format mathdb.sty v1; gói V3 gọn 2026-10-23b).
- Record kế thừa các trường %[key: value] ở khối đầu file nếu không tự khai báo.
- %[section: S2] được mở thành tên đầy đủ theo dòng %[section S2: ...] ở đầu file.
- [30c] Mỗi câu có thêm `cau`: đề, phương án / ý đã tách, mức độ, lời giải (doc_cau.py); mục lý thuyết không mang question_type của đầu file.
- \\input{fig/FIGnnn}: mặc định giữ nguyên lệnh (gọn); --inline-figs chép TikZ vào stem/solution.
Dùng:  python export_records.py main.tex [records.json] [--inline-figs]
"""
import re, sys, json, pathlib

META = re.compile(r'%\[([a-z_0-9]+): (.*)\]$')
SECDEF = re.compile(r'^%\[section (S\d+): (.*)\]$', re.M)
SKIP = ('source_sha256', 'converter', 'record_format', 'format_fixes_total', 'built_at', 'version', 'inherit',
        'section_note', 'latex_base')

def parse(path, inline_figs=False, tach=False):
    p = pathlib.Path(path)
    t = p.read_text(encoding='utf-8')
    head = t.split('\\begin{document}', 1)[0]
    defaults = {m.group(1): m.group(2) for l in head.splitlines() if (m := META.match(l))}
    for k in SKIP: defaults.pop(k, None)
    secs = dict(SECDEF.findall(head))
    def fig(m):
        f = p.parent / 'fig' / (m.group(1) + '.tex')
        return f.read_text(encoding='utf-8').split('\n', 1)[1].rstrip('%\n') if f.exists() else m.group(0)
    recs = []
    for kind, rid, body in re.findall(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}\n(.*?)\\end\{\1\}', t, re.S):
        lines = body.split('\n')
        meta = {m.group(1): m.group(2) for l in lines if (m := META.match(l))}
        text = '\n'.join(l for l in lines if not META.match(l)).strip()
        if inline_figs: text = re.sub(r'\\input\{fig/(FIG\d+)\}', fig, text)
        stem, _, sol = text.partition('\\begin{loigiai}')
        r = {**defaults, **meta, 'id': rid, 'kind': kind}
        if kind == 'lythuyet' and 'question_type' not in meta: r.pop('question_type', None)
        if tach:
            import doc_cau; c = doc_cau.doc(rid, body, defaults, kind)
            r['cau'] = {k: c[k] for k in ('loai', 'muc_do', 'de', 'phuong_an', 'y', 'nhan_dau', 'muc_do_y', 'loi_giai', 'hinh')}
        if r.get('section') in secs: r['section_code'] = r['section']; r['section'] = secs[r['section']]
        for k in ('figs', 'qa_flags', 'depends_on'):
            if k in r and isinstance(r[k], str): r[k] = [x.strip() for x in r[k].split(',') if x.strip()]
        for k in ('grade', 'chapter', 'format_fixes'):
            if k in r and str(r[k]).isdigit(): r[k] = int(r[k])
        r['stem_tex'] = stem.strip()
        r['solution_tex'] = sol.replace('\\end{loigiai}', '').strip()
        recs.append(r)
    return recs

if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    recs = parse(args[0], '--inline-figs' in sys.argv, tach=True)
    out = args[1] if len(args) > 1 else 'records.json'
    json.dump(recs, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(recs)} record -> {out}')
