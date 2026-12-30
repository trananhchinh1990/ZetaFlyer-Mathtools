#!/usr/bin/env python3
"""scan.py — [24l] QUÉT CẤU TRÚC sau bước 1 (run_all), TRƯỚC khi viết cfg: in bảng để hỏi người dùng.

Dùng:  python3 scan.py OUT/<tên>_V1      (onepass.py ... --scan gọi tự động)
In ra và ghi <V1>/QA/SCAN.md:
  - các mục (tiêu đề) và số câu theo loại (VD/B/TN/DS/TLN/TL), có / không lời giải;
  - câu KHÔNG lời giải: trùng câu nào có lời giải (độ giống) hay không trùng;
  - câu trắc nghiệm / đúng-sai / trả lời ngắn chưa đọc được đáp án; đáp án suy từ lời giải (answer_inferred);
  - nếu có phần ĐỀ không lời giải trùng phần có lời giải: CÂU HỎI cho người dùng + mục regex `D1` (dán vào fixes.yaml) để bỏ phần đó.
Không sửa gì trong V1 (chạy mathdb_convert trên bản sao tạm, ID_SCHEME='by_kind').
"""
import json, pathlib, re, shutil, sys, tempfile

T = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(T))
import mathdb_convert as MC  # noqa: E402


def analyze(v1):
    v1 = pathlib.Path(v1).resolve()
    with tempfile.TemporaryDirectory() as td:
        pkg = pathlib.Path(td) / 'p'
        shutil.copytree(v1, pkg, ignore=shutil.ignore_patterns('*.pdf', 'media', 'review'))
        import hienthi; _mt = pkg / 'main.tex'   # [18a] gói đã giao: \\[…\\]/align* -> \\(…\\) trước khi đọc
        _t = _mt.read_text(encoding='utf-8'); _t2 = hienthi.ve_dong(_t)
        if _t2 != _t: _mt.write_text(_t2, encoding='utf-8')
        (pkg / 'QA').mkdir(exist_ok=True)
        cfg = pkg / 'QA' / 'cfg_scan.py'
        cfg.write_text("ID_PREFIX='X'; GRADE=0; CHAPTER=0; ID_SCHEME='by_kind'\n", encoding='utf-8')
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            MC.main(str(cfg))
        recs = json.load(open(pkg / 'records.json', encoding='utf-8'))
    return recs


def loai_tai_lieu(recs):
    """[31l] loại tài liệu (cho bộ kiểm thử tầng 3, ghi vào db.py): de_thi = có mục PHẦN I/II/III, câu TN/DS/TLN, không lý thuyết;
    ly_thuyet = có khối lý thuyết hoặc Ví dụ; bai_tap = còn lại (chỉ Bài/Câu, không lý thuyết)."""
    ex = [r for r in recs if r.get('kind') == 'ex']
    kinds = {re.sub(r'^DB_', '', r['id'].split('.')[-1]).rstrip('0123456789') for r in ex}
    if any(r.get('kind') == 'lythuyet' for r in recs) or 'VD' in kinds: return 'ly_thuyet'
    if kinds & {'TN', 'DS', 'TLN'} and any('PHẦN' in (r.get('section') or '').upper() for r in ex): return 'de_thi'
    return 'bai_tap'


def removal_regex(text, recs):
    """Regex bỏ khối liên tiếp các câu bản phụ (DB_) cùng tiêu đề mục đứng ngay trước; None nếu không liên tiếp/không chắc."""
    ex = [r for r in recs if r['kind'] == 'ex']
    idx = [i for i, r in enumerate(ex) if r.get('duplicate_of')]
    if not idx or idx != list(range(idx[0], idx[-1] + 1)): return None, 'các câu không lời giải không nằm liền một khối'
    lines = text.split('\n')
    fx = lambda l: MC.space_commas(MC.JOINED.sub(r'\\) \\(', MC.SPACE_BEFORE.sub(r' \1', MC.SPACE_AFTER.sub(r'\1 ', l)))
                                   .replace(r'\text{\textbackslash\{\}}', r'\backslash '))
    L2 = [fx(l) for l in lines]   # cung bien doi format-fix tu dong cua mathdb_convert
    first = ex[idx[0]]['stem_tex'].split('\n')[0]
    # vị trí dòng đầu câu bản phụ đầu tiên (đếm số lần dòng này đã xuất hiện ở các câu trước)
    k = sum(1 for r in ex[:idx[0]] if r['stem_tex'].split('\n')[0] == first)
    pos = [i for i, l in enumerate(L2) if l == first]
    if len(pos) <= k: return None, 'không định vị được câu đầu'
    a = pos[k]
    H = MC._Heading()
    j = a - 1
    while j > 0 and (not lines[j].strip() or H.match(lines[j])): j -= 1
    s = j + 1
    while not lines[s].strip(): s += 1
    last = ex[idx[-1]]['stem_tex'].split('\n')[0]
    b = next((i for i, l in enumerate(L2) if i > a and l == last), a)
    e = next((i for i in range(b + 1, len(lines)) if H.match(lines[i]) or MC.REC_START.match(lines[i])
              or lines[i].startswith('\\end{document}')), None)
    if e is None: return None, 'không thấy dòng kết thúc'
    pat = '(?s)' + re.escape(lines[s]) + '.*?(?=' + re.escape(lines[e]) + ')'
    m = list(re.finditer(pat, text))
    want0 = sum(len(l) + 1 for l in lines[:s])
    if len(m) != 1 or m[0].start() != want0: return None, 'regex tự sinh không khớp đúng 1 chỗ'
    return pat, 'bỏ dòng %d–%d của main.tex bước 1 (%s … trước %s)' % (s + 1, e, lines[s][:50], lines[e][:50])


def main(v1):
    v1 = pathlib.Path(v1)
    recs = analyze(v1)
    ex = [r for r in recs if r['kind'] == 'ex']
    kind = lambda r: r['id'].split('.')[-1].replace('DB_', '').rstrip('0123456789')
    out = ['# SCAN — %s' % v1.name, '', '## Mục và số câu', '', '| Mục | Loại | Có lời giải | Không lời giải |', '|---|---|---|---|']
    groups = {}
    for r in ex:
        g = groups.setdefault((r['section'] or '(đầu tài liệu)', kind(r)), [0, 0, r['source_label'], r['source_label']])
        g[0 if r['status'] == 'complete' and not r.get('duplicate_of') else 1] += 1; g[3] = r['source_label']
    for (sec, k), (a, b, l0, l1) in groups.items():
        ten = sec.split(' > ')[-1]; ten = ten if len(ten) <= 90 else ten[:88] + '…'   # [30g] tên mục cha đã in ở dòng trên, không lặp
        out.append(f'| {ten} | {k} ({l0}–{l1}) | {a} | {b} |')
    out.append('\nLý thuyết: %d khối.' % sum(r['kind'] == 'lythuyet' for r in recs))
    out.append('Loại tài liệu: %s' % loai_tai_lieu(recs))
    dups = [r for r in ex if r.get('duplicate_of')]
    nosol = [r for r in ex if 'needs_user_check' in r.get('qa_flags', '')]
    lab = {r['id']: r['source_label'] for r in ex}
    if dups:
        out += ['', '## Câu không lời giải TRÙNG câu có lời giải (%d)' % len(dups), '']
        out.append(', '.join(f"{r['source_label']}→{lab[r['duplicate_of']]}" for r in dups))
    if nosol:
        out += ['', '## Câu KHÔNG lời giải, không trùng câu nào (%d)' % len(nosol), '', ', '.join(f"{r['source_label']} ({r['section']})" for r in nosol)]
    noans = [r for r in ex if r['question_type'] in ('trac_nghiem_4pa', 'dung_sai', 'tra_loi_ngan') and not r.get('answer')
             and not r.get('duplicate_of') and r['status'] == 'complete']
    inf = [r for r in ex if 'answer_inferred' in r.get('qa_flags', '')]
    if noans: out += ['', '## Chưa đọc được đáp án (%d) — cần answer_for trong db.py hoặc SOURCE_ISSUES' % len(noans), '',
                      ', '.join(f"{r['source_label']} [{r['question_type']}]" for r in noans)]
    if noans:   # [11d] gợi ý: dòng cuối lời giải + khối ANSWERS dán sẵn (model chỉ điền giá trị, không viết hàm)
        def _cuoi(r):
            ls = [l for l in (r.get('solution_tex') or '').replace('~', ' ').split('\n')
                  if l.strip() and not l.lstrip().startswith(('%', '\\end{', '\\begin{', '{\\centering \\input', '\\includegraphics', '\\input'))]
            return (ls[-1].strip()[-160:] if ls else '(không có lời giải)')
        out += ['', 'Gợi ý (dòng cuối lời giải của từng câu chưa có đáp án):'] + [f"- {r['source_label']} ({r['id'].split('.')[-1]}): …{_cuoi(r)}" for r in noans]
        out += ['', 'Dán vào db.py rồi điền (Đúng/Sai: `a)Đ b)S c)Đ d)S`; TN mà lời giải không ghi chữ cái (suy từ khớp phương án): `(\'C\', \'loigiai_khop_phuong_an\')`; TLN: tự tính lại dòng cuối lời giải; không chắc -> bỏ dòng đó và ghi SOURCE_ISSUES):', '```python', 'ANSWERS = {']
        out += [f"    '{r['id'].split('.')[-1]}': 'TODO'," for r in noans] + ['}', '```']
    if inf: out += ['', '## Đáp án suy từ lời giải (TN: khớp đúng 1 phương án; Đ/S: đọc câu kết luận / bảng đáp án) — xem lại (%d)' % len(inf), '',
                    ', '.join(f"{r['source_label']}={r['answer']}" for r in inf)]
    if dups:
        pat, why = removal_regex((v1 / 'main.tex').read_text(encoding='utf-8'), recs)
        out += ['', '## CÂU HỎI CHO NGƯỜI DÙNG (hỏi rồi CHỜ trả lời)', '',
                f'Tài liệu có {len(dups)} câu ở phần đề KHÔNG lời giải, trùng câu có lời giải. Giữ phần này (gắn duplicate_of) hay bỏ?']
        if pat:
            out += ['', f'Nếu BỎ: thêm vào fixes.yaml ({why}):', '```yaml', 'regex:', '  - code: D1',
                    '    desc: "Bỏ phần đề không lời giải (trùng câu có lời giải); người dùng duyệt"',
                    "    pattern: '%s'" % pat.replace("'", "''"), "    repl: ''", '```']
        else:
            out += ['', f'Nếu BỎ: viết regex tay ({why}).']
    empty = [r for r in ex if 'loi_giai_rong' in r.get('qa_flags', '')]
    if empty:
        suf = ', '.join("'.%s'" % r['id'].split('.')[-1] for r in empty)
        out += ['', '## Lời giải RỖNG — chỉ có tiêu đề (%d)' % len(empty), '',
                ', '.join(f"{r['source_label']} [{r['question_type']}, đáp án {r.get('answer') or '—'}]" for r in empty), '',
                'Giữ nguyên như nguồn (không tự viết lời giải) — dán vào db.py:', '```python',
                'def no_solution_expected(rid): return rid.endswith((%s,))' % suf, '```']
    out += ['', 'cfg tối thiểu (db.py): `ID_PREFIX`, `GRADE`, `CHAPTER`, `ID_SCHEME = \'by_kind\'`.']
    tln = [r for r in ex if r['question_type'] == 'tra_loi_ngan' and r.get('answer')]
    if tln: out += ['', 'Đáp án trả lời ngắn máy đã đọc (kiểm lại khi rà toán): ' + '; '.join(f"{r['source_label']}: `{r['answer']}`" for r in tln)]
    out += ['', 'MODEL_CAN_LAM: ' + ('hỏi người dùng giữ/bỏ phần đề trùng, CHỜ trả lời' if dups else
            'xem dòng MODEL_CAN_LAM cuối cùng của onepass --scan (db.py, figplan.yaml đã sinh sẵn)')]
    txt = '\n'.join(out) + '\n'
    (v1 / 'QA').mkdir(exist_ok=True); (v1 / 'QA' / 'SCAN.md').write_text(txt, encoding='utf-8')
    print(txt)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main(sys.argv[1])
