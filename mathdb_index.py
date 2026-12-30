#!/usr/bin/env python3
r"""mathdb_index.py — lập chỉ mục NHIỀU gói MathDB một lượt (2026-10-23b). Đọc thẳng trong zip, không cần giải nén.

Dùng:  python mathdb_index.py NGUON... [--out THU_MUC] [--show N]
  NGUON: file .zip (kể cả zip chứa nhiều zip gói), thư mục (tìm mọi */main.tex), hoặc main.tex.
Ghi ra THU_MUC (mặc định ./mathdb_index_out):
  INDEX.tsv   mỗi câu một dòng GỌN: id, loai (TN4/DS/TLN/TL/LT), muc_do, dap_an, muc (Sn), hinh (số), depends_on, can_xem
  PREVIEW.tsv id + 100 ký tự đầu của đề (đã bỏ LaTeX) — chỉ đọc phần cần (grep/lọc), không đọc cả file
  PKG.tsv     gói -> số record, id đầu/cuối, file nguồn
  ISSUES.tsv  mọi vấn đề: goi, id, ma, chi_tiet
  SECTIONS.tsv mã mục -> tên đầy đủ theo gói
In ra màn hình bản TÓM TẮT ngắn (đủ để AI nắm cả kho, ~1 dòng/gói + đếm vấn đề + vài ví dụ).

Kiểm tra: id trùng giữa các gói; câu thiếu đáp án; dung_sai đáp án lệch số ý; tu_luan nhưng có các ý a)-d);
hình \input/\includegraphics trỏ tới file không có; depends_on trỏ tới id không có; cờ cần người xem
(needs_user_check, suspected_source_error, dung_sai_thieu_ket_luan, conversion_failed, unknown_element);
đề trùng nhau (so đề đã chuẩn hóa) trong cùng gói hoặc giữa các gói; mục chờ quyết (%[source_issue] trong main.tex).
"""
import io, re, sys, zipfile, pathlib, argparse, hashlib
from collections import Counter, defaultdict

META = re.compile(r'%\[([a-z_0-9]+): (.*)\]$')
SECDEF = re.compile(r'^%\[section (S\d+): (.*)\]$', re.M)
REC = re.compile(r'\\begin\{(ex|lythuyet)\}\{([^}]*)\}\n(.*?)\\end\{\1\}', re.S)
HEAD_SKIP = {'source_sha256', 'converter', 'record_format', 'format_fixes_total', 'built_at', 'inherit', 'section_note', 'latex_base'}
ATTN = {'needs_user_check', 'suspected_source_error', 'dung_sai_thieu_ket_luan', 'conversion_failed', 'unknown_element',
        'bbt_incomplete', 'visual_layout_failure'}
NEED_ANSWER = {'trac_nghiem_4pa', 'dung_sai', 'tra_loi_ngan'}

class Pkg:
    def __init__(self, name, files):
        self.name, self.files = name, files          # files: {relpath: bytes}
    def text(self, rel):
        b = self.files.get(rel)
        return b.decode('utf-8', 'replace') if b is not None else None

def _from_zip(zf, prefix, out, label):
    names = zf.namelist()
    for n in names:
        if n.lower().endswith('.zip'):
            try: _from_zip(zipfile.ZipFile(io.BytesIO(zf.read(n))), '', out, label + '!' + n)
            except zipfile.BadZipFile: pass
    for n in names:
        if n.endswith('main.tex') and (n == 'main.tex' or n.endswith('/main.tex')):
            root = n[:-len('main.tex')]
            files = {}
            for m in names:
                if m.startswith(root) and not m.endswith('/'):   # [25j] mọi file (trước: bỏ sót fig/*.png -> báo thiếu ảnh giả)
                    rel = m[len(root):]
                    files[rel] = zf.read(m) if m.endswith(('.tex', '.md', '.sty')) else b''
            nm = root.rstrip('/').split('/')[-1] or pathlib.Path(label.split('!')[-1]).stem
            if any(p.name == nm for p in out): nm += '@' + pathlib.Path(label.split('!')[-1]).stem
            out.append(Pkg(nm, files))

def load(sources):
    pkgs = []
    for s in sources:
        p = pathlib.Path(s)
        if p.is_file() and p.suffix.lower() == '.zip':
            _from_zip(zipfile.ZipFile(p), '', pkgs, p.name)
        elif p.is_file() and p.name.endswith('.tex'):
            d = p.parent; files = {}
            for f in d.rglob('*'):
                if f.is_file():
                    rel = str(f.relative_to(d))
                    files[rel] = f.read_bytes() if f.suffix in ('.tex', '.md', '.sty') else b''
            nm = d.name if not any(x.name == d.name for x in pkgs) else f'{d.name}@{d.parent.name}'
            pkgs.append(Pkg(nm, files)); pkgs[-1].dir = d
        elif p.is_dir():
            for m in sorted(p.rglob('main.tex')): pkgs += load([m])
            for z in sorted(p.rglob('*.zip')): pkgs += load([z])
    return pkgs

def plain(tex):
    s = re.sub(r'\\input\{fig/(FIG\d+)\}', r'[\1]', tex)
    s = re.sub(r'\\includegraphics(\[[^\]]*\])?\{[^}]*/([^/}]+)\}', r'[\2]', s)
    s = re.sub(r'\\begin\{tabularx?\}.*?\\end\{tabularx?\}', '[bảng]', s, flags=re.S)
    s = re.sub(r'\\\((.*?)\\\)', lambda m: '$' + re.sub(r'\s+', '', m.group(1)) + '$', s, flags=re.S)
    s = re.sub(r'\\(?:vec|overrightarrow)\{([^{}]*)\}', r'vec(\1)', s)
    for _ in range(3): s = re.sub(r'\\(?:textbf|textit|underline|emph|text|mathrm)\{([^{}]*)\}', r'\1', s)
    s = re.sub(r'\\(?:centering|par|quad|qquad|leavevmode|newline|noindent)\b', ' ', s)
    s = re.sub(r'[{}]', '', s)
    return re.sub(r'\s+', ' ', s).strip()

def records(pkg):
    import doc_cau, hienthi; t = hienthi.ve_dong(pkg.text('main.tex') or '')   # [18a] gói đã giao: \\[…\\]/align* -> \\(…\\) (đề trùng giữa gói cũ và mới vẫn nhận ra)
    head = t.split('\\begin{document}', 1)[0]
    dflt = {m.group(1): m.group(2) for l in head.splitlines() if (m := META.match(l)) and m.group(1) not in HEAD_SKIP}
    secs = dict(SECDEF.findall(head))
    out = []
    for m in REC.finditer(t):
        kind, rid, blk = m.groups()
        md = {mm.group(1): mm.group(2) for l in blk.split('\n') if (mm := META.match(l))}
        body = '\n'.join(l for l in blk.split('\n') if not META.match(l)).strip()
        stem, _, sol = body.partition('\\begin{loigiai}')
        r = {**dflt, **md, 'id': rid, 'kind': kind, 'pkg': pkg.name, 'stem': stem.strip(),
             'sol': sol.replace('\\end{loigiai}', '').strip(), 'block': m.group(0), 'span': m.span()}
        c = r['cau'] = doc_cau.doc(rid, blk, dflt, kind)   # [30c] bộ đọc chung
        if kind == 'lythuyet' and 'question_type' not in md: r['question_type'] = 'lythuyet'   # mục lý thuyết không kế thừa loại câu
        r['section_full'] = secs.get(r.get('section', ''), r.get('section', ''))
        p = plain(doc_cau.mo_lenh(stem))   # [30d] gói kiểu mới, cũ: cùng một đề -> cùng mã `norm`
        lv = list(dict.fromkeys(re.findall(r'\[(NB|TH|VD|VDC)\]', p)))
        r['level'] = '/'.join(lv) or c['muc_do'] or '/'.join(dict.fromkeys(x for x in c['muc_do_y'] or [] if x))   # [30c] [1], [Mức độ 2]… giữ như nguồn
        p = re.sub(r'^(Câu|Bài|Ví dụ)\s*[\w.]+[.:]?\s*', '', p)
        p = re.sub(r'\[(NB|TH|VD|VDC)\]\.?\s*', '', p); p = doc_cau.muc(p)[1]
        r['preview'] = p
        r['norm'] = hashlib.md5(re.sub(r'[^\w$^=+\-*/()]', '', p.lower()).encode()).hexdigest()[:12] if len(p) > 25 else ''
        out.append(r)
    return out

def check(pkgs):
    import doc_cau
    issues, allr = [], []
    ids = defaultdict(list)
    for pk in pkgs:
        rs = records(pk); pk.recs = rs; allr += rs
        for r in rs: ids[r['id']].append(pk.name)
    known = set(ids)
    for i, where in ids.items():
        if len(where) > 1: issues.append((','.join(where), i, 'id_trung', f'{len(where)} lần'))
    for r in allr:
        pk = next(p for p in pkgs if p.name == r['pkg'])
        qt = r.get('question_type', '')
        if r['kind'] == 'ex' and qt in NEED_ANSWER and not r.get('answer'):
            issues.append((r['pkg'], r['id'], 'thieu_dap_an', qt))
        items = sorted(set(re.findall(r'^\s*(?:\\quad\s*)?(?:\\textbf\{)?([a-d])[.)]', doc_cau.mo_lenh(r['stem']), re.M)))
        c = r['cau']; y_ = list('abcd') if c['y'] else items   # [30c] tách được 4 ý (gạch chân, e–h) thì không đếm lại bằng nhãn
        if c['nhan_dau'] == 'e': issues.append((r['pkg'], r['id'], 'nhan_y_e_h', 'đề ghi e) f) g) h), đáp án ghi a)–d)'))
        if qt == 'dung_sai' and r.get('answer') and len(re.findall(r'[a-d]\)', r['answer'])) != len(y_):
            issues.append((r['pkg'], r['id'], 'dung_sai_lech_so_y', f"{r['answer']} / ý {''.join(y_)}"))
        if qt == 'tu_luan' and len(items) >= 2:
            issues.append((r['pkg'], r['id'], 'nghi_sai_loai', 'tu_luan có ý a)-d): dung_sai?'))
        for f in re.findall(r'\\input\{(fig/FIG\d+)\}', r['block']):
            if f + '.tex' not in pk.files: issues.append((r['pkg'], r['id'], 'thieu_file_hinh', f + '.tex'))
        for f in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}', r['block']):
            if f not in pk.files and not any(k.startswith(f + '.') for k in pk.files):
                issues.append((r['pkg'], r['id'], 'thieu_anh', f))
        for d in re.findall(r'L\d+\.[\w.]+', r.get('depends_on', '')):
            if d not in known: issues.append((r['pkg'], r['id'], 'depends_on_khong_co', d))
        att = ATTN & set(x.strip() for x in r.get('qa_flags', '').split(','))
        if att: issues.append((r['pkg'], r['id'], 'co_can_xem', ','.join(sorted(att))))
    by = defaultdict(list)
    for r in allr:
        if r['norm'] and r['kind'] == 'ex': by[r['norm']].append(r)
    for g in by.values():
        if len(g) > 1:
            issues.append((','.join(sorted({x['pkg'] for x in g})), ' = '.join(x['id'] for x in g), 'de_trung', g[0]['preview'][:70]))
    # [V4 2026-10-23c] muc cho quyet nam ngay trong record: %[source_issue: ...] (khong con QA/REPORT.md)
    for r in allr:
        si = r.get('source_issue', '').strip()
        if si: issues.append((r['pkg'], r['id'], 'cho_quyet', si[:110]))
    return allr, issues

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('src', nargs='+'); ap.add_argument('--out', default='mathdb_index_out')
    ap.add_argument('--show', type=int, default=3, help='số ví dụ in ra cho mỗi loại vấn đề')
    a = ap.parse_args()
    pkgs = load(a.src)
    if not pkgs: print('Không tìm thấy main.tex nào.'); sys.exit(1)
    allr, issues = check(pkgs)
    od = pathlib.Path(a.out); od.mkdir(parents=True, exist_ok=True)
    SHORT = {'trac_nghiem_4pa': 'TN4', 'dung_sai': 'DS', 'tra_loi_ngan': 'TLN', 'tu_luan': 'TL', 'lythuyet': 'LT'}
    # INDEX.tsv gọn (~60-90 byte/câu): đủ để lọc/thống kê cả kho mà không tốn token
    with open(od / 'INDEX.tsv', 'w', encoding='utf-8') as f:
        f.write('# loai: TN4=trac_nghiem_4pa DS=dung_sai TLN=tra_loi_ngan TL=tu_luan LT=lythuyet | hinh=số hình | can_xem=cờ cần người xem | goi: xem PKG.tsv\n')
        f.write('id\tloai\tmuc_do\tdap_an\tmuc\thinh\tdepends_on\tcan_xem\n')
        for r in allr:
            qt = r.get('question_type', r['kind'])
            att = ','.join(sorted(ATTN & set(x.strip() for x in r.get('qa_flags', '').split(','))))
            nf = len([x for x in r.get('figs', '').split(',') if x.strip()])
            row = [r['id'], SHORT.get(qt, qt), r['level'], r.get('answer', '').replace(' ', ''), r.get('section', ''),
                   str(nf or ''), r.get('depends_on', ''), att]
            f.write('\t'.join(x.replace('\t', ' ') for x in row) + '\n')
    with open(od / 'PREVIEW.tsv', 'w', encoding='utf-8') as f:
        f.write('id\txem_truoc (100 ký tự đầu của đề, đã bỏ LaTeX)\n')
        for r in allr: f.write(f"{r['id']}\t{r['preview'][:100]}\n")
    with open(od / 'PKG.tsv', 'w', encoding='utf-8') as f:
        f.write('goi\tso_record\tid_dau\tid_cuoi\tsource_file\n')
        for pk in pkgs:
            if pk.recs: f.write(f"{pk.name}\t{len(pk.recs)}\t{pk.recs[0]['id']}\t{pk.recs[-1]['id']}\t{pk.recs[0].get('source_file', '')}\n")
    with open(od / 'ISSUES.tsv', 'w', encoding='utf-8') as f:
        f.write('goi\tid\tma\tchi_tiet\n')
        for i in issues: f.write('\t'.join(i) + '\n')
    with open(od / 'SECTIONS.tsv', 'w', encoding='utf-8') as f:
        f.write('goi\tma\tten\n')
        for pk in pkgs:
            for k, v in SECDEF.findall((pk.text('main.tex') or '').split('\\begin{document}')[0]): f.write(f'{pk.name}\t{k}\t{v}\n')
    # tóm tắt
    print(f'{len(pkgs)} gói, {len(allr)} record -> {od}/ INDEX.tsv (gọn) PREVIEW.tsv (đầu đề) PKG.tsv SECTIONS.tsv ISSUES.tsv')
    for pk in pkgs:
        c = Counter(r.get('question_type', r['kind']) for r in pk.recs)
        nf = sum(1 for k in pk.files if k.startswith('fig/'))
        print(f"  {pk.name}: {len(pk.recs)} rec [{' '.join(f'{k}={v}' for k, v in c.most_common())}] fig={nf} "
              f"van_de={sum(1 for i in issues if pk.name in i[0].split(','))}")
    ci = Counter(i[2] for i in issues)
    print('Vấn đề:', ', '.join(f'{k}={v}' for k, v in ci.most_common()) or 'không có')
    for k in ci:
        its = [x for x in issues if x[2] == k]
        if k in ('id_trung', 'de_trung'):
            for g, n in Counter(x[0] for x in its).most_common(a.show): print(f'  [{k}] {g}: {n} câu')
            continue
        for i in its[:a.show]: print(f'  [{k}] {i[0]} {i[1]}: {i[3]}')

if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
