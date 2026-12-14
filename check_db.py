"""Kiem tra tu dong goi MathDB sau mathdb_convert.py (thay cho ra soat bang tay).

Dung: python3 check_db.py <thu_muc_goi> [cfg.py] [--ref old.pdf] [--zip goi.zip] [--no-compile]
(cfg mac dinh: <goi>/QA/cfg*.py — cung cfg da dung cho mathdb_convert.py)
In ra vai dong OK/LOI; ma thoat 1 neu co LOI.

Kiem tra:
 1. record (doc thang tu main.tex qua export_records.parse; [V4] khong can records.json): so record, id khong trung, so thu tu VD/B/C lien tuc, record co loi giai.
 2. Moi dong noi dung trong main_fixsource nam trong mot record/ly thuyet (ngoai tru dong tieu de).
 3. Trac nghiem co dap an; dap an xuat hien trong loi giai.
 4. check_report.json: body == nguon + fix, so cong thuc giu nguyen, lint sach.
 5. Log: QA/FORMAT_FIXES.md (buoc 1) con nguyen, khop PRIOR_FORMAT_FIXES; co QA/SOURCE_FIXES.md neu mode fix-source.
 6. Bien dich main.tex (0 loi); ban hoc sinh+giao vien (\\mathdbhidesoltrue\\mathdbshowidtrue): an het loi giai, in du ma.
 7. --ref: chu trong PDF moi == PDF cu (bo khoang trang, so theo tap ky tu).
 8. --zip: zip khong co __pycache__/aux/log; giai nen ra bien dich sach.
"""
import collections, importlib.util, json, pathlib, re, shutil, subprocess, sys, tempfile, zipfile

ERR = []


def ok(msg): print('OK   ', msg)


def bad(msg): print('LOI  ', msg); ERR.append(msg)


def load(p):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import mathdb_convert   # [opt] cung bo gia tri mac dinh voi mathdb_convert (cfg toi thieu)
    return mathdb_convert.resolve_cfg(p)


def xelatex(d, name='main.tex', final=True):
    """[25r] final: chạy lại chỉ khi log đòi; final=False: 1 lượt (bản học sinh, thử zip — chỉ cần lỗi, chữ, số trang)."""
    for _ in range(3 if final else 1):
        r = subprocess.run(['xelatex', '-interaction=nonstopmode', name], cwd=d, capture_output=True, text=True, errors='replace',
                           env={**__import__('os').environ, 'TEXINPUTS': str(pathlib.Path(__file__).resolve().parent) + __import__('os').pathsep + __import__('os').environ.get('TEXINPUTS', '')})   # [V4] mathdb.sty dung chung o tools
        if not final or not re.search(r'Rerun to get|There were undefined references|Label\(s\) may have changed', r.stdout): break
    errs = [l for l in r.stdout.split('\n') if l.startswith('!')]
    pdf = pathlib.Path(d) / name.replace('.tex', '.pdf')
    pages = 0
    if pdf.exists():
        m = re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True).stdout)
        pages = int(m.group(1)) if m else 0
    return errs, pages, pdf


def pdftext(p):
    return subprocess.run(['pdftotext', str(p), '-'], capture_output=True, text=True).stdout


def main(pkg, cfgp, ref=None, zipf=None, compile_=True):
    pkg = pathlib.Path(pkg); C = load(cfgp)
    # [V4] doc record thang tu main.tex (export_records.parse) -> khong con buoc export records.json, khong doc nham ban cu
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import export_records
        R = export_records.parse(str(pkg / 'main.tex'))
    except Exception as e:
        print(f'(canh bao) khong doc duoc main.tex bang export_records ({e}); dung records.json')
        R = json.load(open(pkg / 'records.json', encoding='utf-8'))
    ex = [r for r in R if r['kind'] == 'ex']; lt = [r for r in R if r['kind'] != 'ex']
    print(f'# {pkg.name}: {len(ex)} record, {len(lt)} khoi ly thuyet')

    # 1. id, thu tu, loi giai
    ids = [r['id'] for r in R]
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    bad(f'id trung: {dup}') if dup else ok('id khong trung')
    seq = collections.defaultdict(list)
    for r in ex:
        m = re.match(r'(.*?)(\d+)$', r['id'].split('.')[-1]); seq[m.group(1)].append(int(m.group(2)))
    gaps = {k: sorted(set(range(1, max(v) + 1)) - set(v)) for k, v in seq.items()}
    gaps = {k: v for k, v in gaps.items() if v}
    # [2B] cau bi bo co chu dich (vd. cau trung, nguoi dung duyet) khai trong cfg: REMOVED_IDS = {'VD04': 'ly do', 'C11': ...}
    rem = getattr(C, 'REMOVED_IDS', {}) or {}
    if rem:
        gaps = {k: [n for n in v if f'{k}{n:02d}' not in rem and f'{k}{n}' not in rem] for k, v in gaps.items()}
        gaps = {k: v for k, v in gaps.items() if v}
        ok('bo co chu dich (REMOVED_IDS): ' + '; '.join(f'{k}: {v}' for k, v in rem.items()))
    bad(f'thieu so thu tu: {gaps}') if gaps else ok('so thu tu lien tuc: ' + ', '.join(f'{k}1–{max(v)}' for k, v in seq.items()))
    nosol = [r['id'] for r in ex if r['status'] != 'complete']
    bad(f'record khong co loi giai: {nosol}') if nosol else ok('moi record co loi giai')
    flagged = [r['id'] for r in ex if 'needs_user_check' in r.get('qa_flags', '')]
    if flagged: bad(f'needs_user_check: {flagged}')

    # 2. pham vi
    L = open(C.SOURCE_TEX, encoding='utf-8').read().split('\n')
    try:   # [1B] source_lines cua record tinh SAU khi mathdb_convert tach cau bat dau giua dong -> doi chieu cung toa do
        import mathdb_convert as _M
        _b0 = next(i for i, l in enumerate(L) if l.startswith(r'\begin{document}')) + 1
        L = _M.split_midline_records(L, getattr(C, 'REC_START', _M.REC_START), _b0)[0]
    except Exception:
        pass
    cov = set()
    if not all(r.get('source_lines') for r in R):   # [V4] goi da qua pack.py (bo source_lines): bo qua kiem nay
        ok('bo qua kiem dong ngoai record (goi da pack, khong con source_lines)'); R_lines = False
    else: R_lines = True
    for r in (R if R_lines else []):
        a, b = map(int, r['source_lines'].split('-')); cov |= set(range(a, b + 1))
    bd = next(i for i, l in enumerate(L) if l.startswith(r'\begin{document}')) + 2
    ed = max(i for i, l in enumerate(L) if l.startswith(r'\end{document}')) + 1
    stray = [i for i in range(bd, ed) if i not in cov and L[i - 1].strip() and not C.HEADING.match(L[i - 1])] if R_lines else []
    bad(f'{len(stray)} dong noi dung ngoai record, vd dong {stray[:5]}: ' + L[stray[0] - 1][:80]) if stray \
        else ok('moi dong noi dung nam trong record/ly thuyet')

    # 3. dap an
    tn = [r for r in ex if r['question_type'] != 'tu_luan' and not (r.get('canonical') == 'no' and r.get('status') == 'complete' and not r.get('answer'))]   # [2.1B] ban ĐỀ khong loi giai (trung ban canonical): dap an nam o ban canonical
    # [V4] thieu dap an nhung da khai ro (source_issue / dung_sai_thieu_ket_luan) -> chi canh bao, khong chan
    _known = [r['id'] for r in tn if not r.get('answer') and (r.get('source_issue') or 'dung_sai_thieu_ket_luan' in r.get('qa_flags', ''))]
    if _known: ok(f'thieu dap an da khai (source_issue/dung_sai_thieu_ket_luan): {_known}')
    noans = [r['id'] for r in tn if not r.get('answer') and r['id'] not in _known]
    bad(f'trac nghiem thieu dap an: {noans}') if noans else ok(f"{sum(1 for r in tn if r.get('answer'))}/{len(tn)} cau co dap an: " + ' '.join(f"{r['id'].split('.')[-1]}={r['answer']}" for r in tn if r.get('answer')))
    for r in tn:
        if r.get('answer') and len(r['answer']) == 1 and r.get('answer_from') not in ('underline', 'loigiai_khop_phuong_an') and r['answer'] not in r['solution_tex']:   # [2B] dap an gach chan o de bai khong can lap lai trong loi giai
            bad(f"{r['id']}: dap an {r['answer']} khong xuat hien trong loi giai")

    # 4. check_report
    cr = json.load(open(pkg / 'QA' / 'check_report.json', encoding='utf-8'))
    if not cr['body_equals_source_plus_fixes']: bad('body != nguon + fix')
    if cr['inline_math_source'] != cr['inline_math_output']: bad('so cong thuc thay doi')
    if cr['lint_remaining']: bad(f"lint con: {list(cr['lint_remaining'])}")
    if cr['body_equals_source_plus_fixes'] and cr['inline_math_source'] == cr['inline_math_output'] and not cr['lint_remaining']:
        ok(f"noi dung = nguon + fix; {cr['inline_math_output']} cong thuc giu nguyen; lint sach")

    # 5. log
    prior_total = cr.get('prior_format_fixes', sum(getattr(C, 'PRIOR_FORMAT_FIXES', {}).values()))
    ff = pkg / 'QA' / 'FORMAT_FIXES.md'; dbname = getattr(C, 'FORMAT_FIXES_MD', 'FORMAT_FIXES.md')
    if ff.exists():
        n1 = sum(1 for l in open(ff, encoding='utf-8') if re.match(r'\|\s*\d+\s*\|', l))
        if dbname == 'FORMAT_FIXES.md': bad('log buoc 2 ghi de FORMAT_FIXES.md (dat FORMAT_FIXES_MD rieng)')
        elif n1 != prior_total: bad(f'FORMAT_FIXES.md co {n1} dong, gan vao record = {prior_total}')
        else: ok(f'log buoc 1 con nguyen ({n1}, da gan het vao record); log buoc 2: QA/{dbname}')
    if cr.get('source_fix_lines_outside_records'):
        bad(f"sua nguon nam ngoai record (dong {cr['source_fix_lines_outside_records'][:5]}) — kiem tra lai")
    _hm = re.search(r'^%\[mode: (\S+)\]', (pkg / 'main.tex').read_text(encoding='utf-8'), re.M)   # [V4] pack dat mode theo thuc te
    if C.MODE == 'fix-source' and not (_hm and _hm.group(1) == 'strict'):
        (ok if (pkg / 'QA' / 'SOURCE_FIXES.md').exists() else bad)('QA/SOURCE_FIXES.md')
        nsf = sum('source_fix_applied' in r.get('qa_flags', '') for r in ex)
        if not nsf and ex: bad('mode fix-source nhung khong record nao co source_fix_applied')
        elif not nsf: ok('tai lieu ly thuyet (0 record): sua nguon nam trong khoi ly thuyet, xem QA/SOURCE_FIXES.md')   # [10d] LT10/11/12

    # 6. bien dich
    if compile_:
        errs, pages, pdf = xelatex(pkg)
        bad(f'main.tex: {len(errs)} loi: {errs[:3]}') if errs else ok(f'main.tex bien dich sach, {pages} trang')
        tmp = pathlib.Path(tempfile.mkdtemp())
        shutil.copytree(pkg, tmp / 'p', ignore=shutil.ignore_patterns('*.zip', 'QA'))
        t = (tmp / 'p' / 'main.tex').read_text(encoding='utf-8')
        t = re.sub(r'\\usepackage\{((?:lib/)?mathdb)\}', lambda m: '\\usepackage{%s}\\mathdbshowidtrue\\mathdbhidesoltrue' % m.group(1), t, count=1)   # [V4] ca \\usepackage{mathdb}
        (tmp / 'p' / 'main.tex').write_text(t, encoding='utf-8')
        e2, p2, pdf2 = xelatex(tmp / 'p', final=False)
        txt = pdftext(pdf2) if pdf2.exists() else ''
        nid = len(re.findall(re.escape(C.ID_PREFIX) + r'\.', txt))
        nsol = len(re.findall(r'Lời\s*giải', txt))
        # [1B] 'Lời giải' nằm trong khối lý thuyết (vd. lời giải câu hỏi mở đầu) là nội dung lý thuyết, không phải lời giải của record
        nsol -= sum(len(re.findall(r'Lời[~ ]giải', blk)) for blk in re.findall(r'\\begin\{lythuyet\}.*?\\end\{lythuyet\}', t, re.S))
        nsol = max(nsol, 0)
        if e2 or nid != len(R) or nsol:
            bad(f'ban hoc sinh/giao vien: loi={len(e2)}, ma in={nid}/{len(R)}, "Loi giai" con {nsol}')
        else:
            ok(f'ban hoc sinh+giao vien: an het loi giai, in du {nid} ma ({p2} trang)')
        if ref:
            a = sorted(re.sub(r'\s+', '', pdftext(ref))); b = sorted(re.sub(r'\s+', '', pdftext(pdf)))
            if a == b: ok(f'chu trong PDF giong {pathlib.Path(ref).name}')
            else:
                d = (collections.Counter(a) - collections.Counter(b)) + (collections.Counter(b) - collections.Counter(a))
                bad(f'chu trong PDF khac {pathlib.Path(ref).name}: {len(a)} vs {len(b)} ky tu, lech {dict(list(d.items())[:10])}')

    # 8. zip
    if zipf:
        z = zipfile.ZipFile(zipf); junk = [n for n in z.namelist() if re.search(r'__pycache__|\.aux$|\.log$', n)]
        if junk: bad(f'zip co file rac: {junk[:3]} ({len(junk)})')
        tmp = pathlib.Path(tempfile.mkdtemp()); z.extractall(tmp)
        mains = [p for p in tmp.rglob('main.tex') if p.parent.parent == tmp]
        if not mains: bad('zip khong co <goi>/main.tex')
        else:
            e3, p3, _ = xelatex(mains[0].parent, final=False)
            bad(f'zip: {len(e3)} loi bien dich') if e3 else ok(f'zip giai nen bien dich sach, {p3} trang' + ('' if junk else ', khong file rac'))

    print(f'# KET QUA: {"DAT" if not ERR else str(len(ERR)) + " LOI"}')
    return 1 if ERR else 0


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    a = sys.argv[1:]
    get = lambda k: a[a.index(k) + 1] if k in a else None
    pos = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in ('--ref', '--zip'))]
    if not pos: print(__doc__); sys.exit(2)
    cfgp = pos[1] if len(pos) > 1 else next(iter(sorted((pathlib.Path(pos[0]) / 'QA').glob('cfg*.py'))), None)
    if not cfgp: print('Khong tim thay cfg: truyen cfg.py hoac dat QA/cfg_<ma>.py trong goi'); sys.exit(2)
    sys.exit(main(pos[0], str(cfgp), ref=get('--ref'), zipf=get('--zip'), compile_='--no-compile' not in a))
