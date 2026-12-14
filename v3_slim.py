r"""v3_slim.py — bước gọn token cho nhiều phiên sau (2026-10-23b). Gọi từ v3_compact.py (mặc định),
hoặc chạy riêng:  python v3_slim.py main.tex [--log QA/slim_log.json]

Không đổi nội dung hiển thị (PDF giữ nguyên). Idempotent: chạy lại không đổi gì.
  S1. Hình TikZ -> fig/FIGnnn.tex, main.tex chỉ còn \input{fig/FIGnnn}. Mã hình lấy theo thứ tự trong
      %[figs: ...] / %[source_fix_applied: FIG...] của record; thiếu thì đánh số tiếp. Ảnh gốc media/fig/FIGnnn.png giữ nguyên.
  S2. section: bảng mã ở đầu file  %[section S1: C. ... > DẠNG 2. ...] ; record chỉ ghi %[section: S1].
      Sửa phân cấp: hai mục cùng cấp (DẠNG 1 > DẠNG 5) -> giữ mục sau; dòng hướng dẫn (\"Câu trắc nghiệm đúng sai. Trong mỗi ý...\")
      không phải mục.
  S3. %[source_fix_applied: FIG001] -> %[figs: FIG001]. Cờ source_fix_applied trong qa_flags GIỮ NGUYÊN (danh sách cũ
      chỉ ghi mã hình, không phản ánh sửa chữ); chỉ bỏ cờ ở câu KHÔNG có trong --source-fixed C03,C05,... (lấy từ REPORT).
  S4. question_type: tu_luan -> dung_sai (đề có các ý a)–d) + \"đúng sai\" / lời giải kết luận từng ý)
      hoặc tra_loi_ngan (lời giải có \"ĐÁP SỐ\" + lưới ô). Đáp án tự lấy: dung_sai \"a)S b)Đ c)Đ d)Đ\",
      tra_loi_ngan nối các ô lưới. Thiếu kết luận -> cờ dung_sai_thieu_ket_luan, không tự suy.
  S5. Gộp \textbf vụn do Word: \textbf{[}\textbf{TH}\textbf{]} -> \textbf{[TH]}, \textbf{ } -> ' ', \textbf{\textbf{X}} -> \textbf{X}.
  S6. Bỏ dòng đầu file trỏ tới file không có trong gói (vd. %[latex_base: QA/main_fixsource.tex]).
"""
import re, sys, json, pathlib, argparse

META = re.compile(r'%\[([a-z_0-9]+): (.*)\]$')
REC = re.compile(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}\n(.*?)\\end\{\1\}', re.S)
TIKZ = re.compile(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', re.S)
FIGCODE = re.compile(r'FIG\d{3,}')

# ---------- S2 section ----------
L1 = re.compile(r'^(?:[A-Z]\.\s|PHẦN\s|[IVX]+\.\s)')
L2 = re.compile(r'^(?:DẠNG|Dạng|VẤN ĐỀ|Vấn đề|CHỦ ĐỀ|Chủ đề|LOẠI|Loại)\s*\d+')
def is_instruction(c):
    return len(c) > 70 or re.search(r'thí sinh|Trong mỗi ý|chọn đúng hoặc sai|trả lời ngắn', c, re.I)

def fix_section(path):
    lv = {}
    order = []
    for c in [x.strip() for x in path.split(' > ') if x.strip()]:
        if is_instruction(c) and not (L1.match(c) or L2.match(c)): continue
        k = 1 if L1.match(c) else 2 if L2.match(c) else 3
        for kk in [kk for kk in lv if kk >= k]: lv.pop(kk)
        lv[k] = c
    return ' > '.join(lv[k] for k in sorted(lv))

# ---------- S4 type ----------
ITEM = re.compile(r'^\s*(?:\\quad\s*)?([a-d])\)', re.M)
def verdicts(sol):
    v = {}
    for m in re.finditer(r'(?:\\textbf\{)?\b([a-d])\)\s*(?:\\textbf\{)?\s*(Đúng|Sai)\b', sol): v.setdefault(m.group(1), m.group(2))
    for m in re.finditer(r'nên\s+(?:khẳng định\s+|ý\s+|mệnh đề\s+)?([A-Da-d])\)?\s+(đúng|sai)\b', sol, re.I):
        v.setdefault(m.group(1).lower(), m.group(2).capitalize())
    for m in re.finditer(r'\b([a-d])\)\s*(?:là\s+)?(đúng|sai)\b', sol): v.setdefault(m.group(1), m.group(2).capitalize())
    return v

def grid_answer(sol):
    m = re.search(r'ĐÁP SỐ:?\}?.*?\\begin\{tabular\}\{[^\n]*\}\n(.*?)\\end\{tabular\}', sol, re.S)
    if not m: return None
    rows = [r for r in m.group(1).split('\\\\') if '&' in r]
    if not rows: return None
    cells = [re.sub(r'\\centering|\\par|[{}]|\\hline', '', c).strip() for c in rows[0].split('&')]
    return ''.join(cells)

def infer_type(md, body, log, rid):
    if md.get('question_type') != 'tu_luan': return
    stem, _, sol = body.partition('\\begin{loigiai}')
    sec = md.get('section', '')
    items = sorted(set(ITEM.findall(stem)))
    ga = grid_answer(sol)
    if ga is not None and len(items) < 2:
        md['question_type'] = 'tra_loi_ngan'; md['answer'] = ga; md['answer_from'] = 'loigiai'
        log.append({'id': rid, 'ma': 'type_tra_loi_ngan', 'answer': ga}); return
    if len(items) >= 2:
        v = verdicts(sol)
        tf_hint = re.search(r'đúng\s*(?:hay|hoặc)?\s*sai', stem + ' ' + sec, re.I)
        if tf_hint or len([i for i in items if i in v]) == len(items):
            md['question_type'] = 'dung_sai'
            if all(i in v for i in items):
                md['answer'] = ' '.join(f'{i}){"Đ" if v[i] == "Đúng" else "S"}' for i in items); md['answer_from'] = 'loigiai'
            else:
                fl = [f for f in md.get('qa_flags', '').split(',') if f]
                if 'dung_sai_thieu_ket_luan' not in fl: fl.append('dung_sai_thieu_ket_luan')
                md['qa_flags'] = ','.join(fl)
            log.append({'id': rid, 'ma': 'type_dung_sai', 'answer': md.get('answer', '(thiếu kết luận)')})

# ---------- S5 bold ----------
def merge_bold(s):
    n0 = len(s)
    for _ in range(4):
        s = re.sub(r'\\textbf\{\\textbf\{([^{}]*)\}\}', r'\\textbf{\1}', s)
        s = re.sub(r'\\textbf\{([^{}\n]*)\}\\textbf\{([^{}\n]*)\}', r'\\textbf{\1\2}', s)
    s = re.sub(r'\\textbf\{(\s+)\}', ' ', s)
    s = re.sub(r'\\textbf\{([^{}\n]*?)(\s+)\}(?=\S)', r'\\textbf{\1}\2', s)   # \textbf{[TH] }Cho -> \textbf{[TH]} Cho
    s = re.sub(r'(?<=\S) {2,}', ' ', s)
    return s, n0 - len(s)

SOURCE_FIXED = None   # set id/đuôi id các câu có sửa nội dung thật; None = giữ nguyên cờ source_fix_applied

def slim(tex_path, t, log):
    base = pathlib.Path(tex_path).resolve().parent
    head, body = t.split('\\begin{document}', 1)
    # S6
    hl = []
    for l in head.split('\n'):
        m = META.match(l)
        if m and m.group(1) == 'latex_base' and not (base / m.group(2).strip()).exists():
            log.append({'id': '-', 'ma': 'drop_dangling_header', 'truoc': l}); continue
        hl.append(l)
    head = '\n'.join(hl)
    # existing section map
    smap = {mm.group(1): mm.group(2) for mm in re.finditer(r'^%\[section (S\d+): (.*)\]$', head, re.M)}
    rev = {v: k for k, v in smap.items()}
    figdir = base / 'fig'
    used_figs = set(FIGCODE.findall(head))
    out, pos, nfig = [], 0, 0
    allcodes = []
    for m in REC.finditer(body):
        allcodes += FIGCODE.findall(m.group(3).split('\\begin{tikzpicture}')[0] if False else ''.join(l for l in m.group(3).split('\n') if META.match(l)))
    counter = max([int(c[3:]) for c in allcodes] + [0])
    for m in REC.finditer(body):
        out.append(body[pos:m.start()]); pos = m.end()
        kind, rid, blk = m.group(1), m.group(2), m.group(3)
        lines = blk.split('\n')
        md = {}
        for l in lines:
            mm = META.match(l)
            if mm: md[mm.group(1)] = mm.group(2)
        content = '\n'.join(l for l in lines if not META.match(l))
        # S3
        sfa = [x.strip() for x in md.get('source_fix_applied', '').split(',') if x.strip()]
        figs = [x.strip() for x in md.get('figs', '').split(',') if x.strip()]
        figs += [x for x in sfa if FIGCODE.fullmatch(x) and x not in figs]
        rest = [x for x in sfa if not FIGCODE.fullmatch(x)]
        if sfa:
            md.pop('source_fix_applied')
            if rest: md['source_fix_applied'] = ','.join(rest)
            elif SOURCE_FIXED is not None and rid.split('.')[-1] not in SOURCE_FIXED and rid not in SOURCE_FIXED:
                # chỉ bỏ cờ khi người dùng khai rõ danh sách câu có sửa nội dung thật (--source-fixed)
                fl = [f for f in md.get('qa_flags', '').split(',') if f and f != 'source_fix_applied']
                md['qa_flags'] = ','.join(fl)
            log.append({'id': rid, 'ma': 'figs_from_source_fix', 'figs': figs})
        # S1
        queue = list(figs)
        def put(mt):
            nonlocal counter, nfig
            code = queue.pop(0) if queue else None
            if code is None:
                counter += 1; code = f'FIG{counter:03d}'; figs.append(code)
                log.append({'id': rid, 'ma': 'fig_code_new', 'fig': code})
            figdir.mkdir(exist_ok=True)
            hdr = f'% {code} | {rid} | TikZ vẽ lại; ảnh gốc: media/fig/{code}.png (nếu có)\n'
            (figdir / f'{code}.tex').write_text(hdr + mt.group(0) + '%\n', encoding='utf-8')
            nfig += 1
            return f'\\input{{fig/{code}}}'
        content = TIKZ.sub(put, content)
        # inputs already present count as used
        for c in re.findall(r'\\input\{fig/(FIG\d+)\}', content):
            if c not in figs: figs.append(c)
        if figs: md['figs'] = ','.join(figs)
        # S4
        infer_type(md, content, log, rid)
        # S2
        if 'section' in md and not re.fullmatch(r'S\d+', md['section']):
            p = fix_section(md['section'])
            if p != md['section']: log.append({'id': rid, 'ma': 'section_fixed', 'truoc': md['section'], 'sau': p})
            if p not in rev:
                k = f'S{len(rev) + 1}'; rev[p] = k; smap[k] = p
            md['section'] = rev[p]
        if not md.get('qa_flags'): md.pop('qa_flags', None)
        order = ['id', 'source_label', 'source_lines', 'section', 'question_type', 'answer', 'answer_from',
                 'format_fixes', 'qa_flags', 'source_issue', 'source_fix_applied', 'figs', 'depends_on']
        keys = [k for k in order if k in md] + [k for k in md if k not in order]
        meta = '\n'.join(f'%[{k}: {md[k]}]' for k in keys)
        out.append('\\begin{%s}{%s}\n%s\n%s\\end{%s}' % (kind, rid, meta, content.lstrip('\n'), kind))
    out.append(body[pos:])
    body = ''.join(out)
    body, nb = merge_bold(body)
    if nb: log.append({'id': '*', 'ma': 'merge_bold', 'chars_saved': nb})
    # write section map into head
    hl = [l for l in head.split('\n') if not re.match(r'^%\[section S\d+: ', l)]
    i = max((j for j, l in enumerate(hl) if META.match(l) or l.startswith('%[')), default=-1) + 1
    sm = [f'%[section {k}: {smap[k]}]' for k in sorted(smap, key=lambda x: int(x[1:]))]
    if sm and not any(l.startswith('%[section_note') for l in hl):
        sm.insert(0, '%[section_note: record ghi %[section: Sn]; tên đầy đủ ở các dòng %[section Sn: ...] dưới đây]')
    head = '\n'.join(hl[:i] + sm + hl[i:])
    return head + '\\begin{document}' + body, nfig

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('tex'); ap.add_argument('--log'); ap.add_argument('--source-fixed')
    a = ap.parse_args()
    global SOURCE_FIXED
    if a.source_fixed is not None: SOURCE_FIXED = set(x.strip() for x in a.source_fixed.split(',') if x.strip())
    t = open(a.tex, encoding='utf-8').read(); log = []
    res, nfig = slim(a.tex, t, log)
    open(a.tex, 'w', encoding='utf-8').write(res)
    if a.log: json.dump(log, open(a.log, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(f'slim: fig_tach={nfig} {dict(Counter(x["ma"] for x in log))} chars {len(t)}->{len(res)}')

if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
