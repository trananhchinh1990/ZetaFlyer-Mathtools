#!/usr/bin/env python3
"""Dong goi + cua chan cuoi (SKILL V3.2 muc 9). LUON dung lenh nay de giao goi, khong zip bang tay.

Dung: python3 pack.py GOI/ [--no-zip] [--no-pdf] [--no-originals] [--no-clean] [--khong-cfg]
[31l] Goi kem cfg/ (onepass chep CFG cua luot: db.py, fixes.yaml, figplan.yaml, spec, rules, CHECKLIST) -> chuyen lai de cu: onepass --dir GOI/cfg; khong anh huong bien dich.

Goi giao chi gom NOI DUNG TOAN DA CHINH SUA va dung duoc ngay:
    main.tex            (metadata dau record + %[source_issue: ...] cho muc cho quyet + %[change A#: ...] moi sua noi dung mot dong)
    mathdb.sty          ([25j] chep tu tools canh main.tex -> giai nen la bien dich duoc o bat ky dau)
    fig/FIGnnn.tex      (neu co hinh TikZ)
    media/              (anh dang duoc \\includegraphics + ANH GOC cua bang/hinh da ve lai: GIU MAC DINH — nguoi dung quyet 2026-10-24; --no-originals CHI khi nguoi dung yeu cau bo)
    main.pdf            (TUY CHON: co thi giu; AI doc .pdf hay .tex tuy tien, mien hieu noi dung. --no-pdf de bo)
KHONG dong goi: QA/, tools/, lib/, export_records.py, records.json, REPORT, *.tex trung gian (anh khong dung da duoc run_all chuyen sang QA/raw_unused).
  -> thu muc lam viec van giu QA/ cho nguoi lam; chi ZIP giao di la gon. Mot zip duy nhat.
  -> mathdb.sty: ban o tools la ban chuan; pack chep de vao goi moi lan dong goi.

Pack TU DONG don main.tex (sua tai cho, sau khi check_db da dat):
  - bo qa_flags format_fix_applied; bo source_fix_applied neu khong co sua NOI DUNG (ma sua khong bat dau bang 'F');
  - bo %[source_lines], %[format_fixes], %[format_fixes_total], %[latex_base], %[built_at], %[converter];
  - %[mode:] = fix-source neu co sua noi dung, nguoc lai strict; chen %[change A#: ...] (MOT DONG MOT MA) tu QA/spec_*.yaml (ma khong 'F').
    [25j] Khong dung dau '|' de noi cac sua (de lan voi |AB| tri tuyet doi). Goi khong co QA/ (goi da giao, dong goi lai):
    GIU NGUYEN cac dong %[change ...] va %[mode:] dang co (truoc 25j: mat het lich su sua);
  - \\usepackage{lib/mathdb} -> \\usepackage{mathdb}.
Cua chan (LOI -> ma thoat 1): duong dan tuyet doi trong QA, QA/FIG_CHECK.md con LOI, check_report, bien dich 0 loi,
  giai nen o thu muc sach bien dich lai. CANH BAO: con '~', co %[source_issue] cho quyet, thieu dap an.
In JSON ket qua.
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, zipfile

TOOLS = pathlib.Path(__file__).resolve().parent
JUNK = re.compile(r'(__pycache__|\.pyc$|\.aux$|\.log$|\.out$|\.toc$|\.synctex(\.gz)?$|\.fls$|\.fdb_latexmk$)')
ABS = re.compile(r'''['"](/home/|/tmp/|/root/|/mnt/|/Users/|[A-Za-z]:\\\\)''')
CHANGE_LINE = re.compile(r'^%\[changes?[ :]')   # %[change A#: ...] (25j) va %[changes: ... | ...] (cu)
DROP_FILE_META = ('source_lines', 'format_fixes', 'format_fixes_total', 'latex_base', 'built_at', 'converter')


AUTHOR_CREDIT_RE = r'(?i)\b(FB|Facebook|Fanpage|Zalo|Youtube|Tiktok)\s*(tác giả|thầy|cô|:|\.com)|fb\.com|(Tác giả|Biên soạn|Sưu tầm|Người soạn|Giáo viên soạn|GV soạn)\s*:|(SĐT|Điện thoại|Hotline)\s*:?\s*0[\d .]{8,}'   # [22d] số có dấu cách (0900 000 000)


def lint(pkg):
    errs, warns = [], []
    qa = pkg / 'QA'
    if qa.exists():
        for f in [*qa.glob('*.py'), *qa.glob('*.yaml'), *qa.glob('*.json')]:
            for i, l in enumerate(f.read_text(encoding='utf-8', errors='ignore').split('\n'), 1):
                if ABS.search(l) and not l.lstrip().startswith('#'):
                    errs.append(f'{f.relative_to(pkg)}:{i}: đường dẫn tuyệt đối — dùng đường dẫn tương đối: {l.strip()[:90]}')
        fc = qa / 'FIG_CHECK.md'
        if fc.exists():
            n = sum(1 for l in fc.read_text(encoding='utf-8').split('\n') if l.startswith('| ') and '| LỖI |' in l)
            if n: errs.append(f'QA/FIG_CHECK.md còn {n} mục LỖI (sửa hình hoặc ghi lý do trong fig_allow của spec)')
        cr = qa / 'check_report.json'
        if cr.exists():
            r = json.load(open(cr, encoding='utf-8'))
            if not r.get('body_equals_source_plus_fixes', True): errs.append('check_report: body != nguồn + fix')
            if r.get('lint_remaining'): errs.append(f"check_report: lint còn {list(r['lint_remaining'])}")
    main = (pkg / 'main.tex').read_text(encoding='utf-8')
    if '~' in main.replace('\\~', ''): warns.append('main.tex còn dấu ~ — chạy v3_compact.py trước khi giao')
    # [25a] file data: không giữ tên tác giả / quảng cáo nguồn (SKILL mục 3, author_credit_removed)
    cred = [l.strip()[:70] for l in main.split('\n') if not l.startswith('%') and re.search(AUTHOR_CREDIT_RE, l)]
    if cred: errs.append(f'main.tex còn {len(cred)} dòng tên tác giả/quảng cáo (dòng lẫn nội dung khác — máy chỉ tự xóa dòng thuần tên tác giả; xóa bằng ff.py, mã author_credit_removed): {cred[:3]}')
    # [25j] hình TikZ vẽ lại phải cùng số với ảnh gốc media/fig/FIGnnn.* (v3_slim có thể đánh số tiếp khi %[figs] lệch)
    if (pkg / 'media' / 'fig').is_dir() and (pkg / 'fig').is_dir():
        orig = {f.stem for f in (pkg / 'media' / 'fig').iterdir()}
        lone = sorted(f.stem for f in (pkg / 'fig').glob('FIG*.tex') if f.stem not in orig)
        if lone: warns.append(f'{lone}: FIGnnn.tex không có ảnh gốc cùng số trong media/fig/ — đổi số theo ảnh gốc (sửa \\input và %[figs])')
    # [25q] hình: cửa chặn figflow (QUY_TAC_VE_HINH.md mục 3, 6)
    ffs = pkg / 'QA' / 'figflow' / 'state.json'
    if ffs.exists():
        cfg = json.loads(ffs.read_text(encoding='utf-8')).get('_cfg')
        if cfg and pathlib.Path(cfg).exists():
            sys.path.insert(0, str(TOOLS)); import figflow
            fe, fw = figflow.gate_errors(pkg, pathlib.Path(cfg))
            errs += [f'figflow: {e}' for e in fe]; warns += [f'figflow: {w}' for w in fw]
        else: warns.append('figflow: không tìm thấy thư mục cfg đã dùng — chạy `figflow.py gate GOI --cfg CFG` tay')
    elif (pkg / 'media' / 'fig').is_dir() and any((pkg / 'media' / 'fig').iterdir()):
        warns.append('chưa chạy figflow cho hình (QUY_TAC_VE_HINH.md mục 3): figflow.py plan/run/compare/gate')
    pend = re.findall(r'^%\[source_issue: (.*)\]$', main, re.M)
    if pend: warns.append(f'{len(pend)} mục chờ quyết (%[source_issue]) còn trong main.tex')
    return errs, warns


def content_fixes(pkg):
    """[(ma, mo ta)] cua cac sua NOI DUNG tu QA/spec_*.yaml. Bo: ma bat dau 'F' (dinh dang), ma ve lai bang/hinh (T..._FIG / FIG / redraw),
    ma trung (spec_tables_* da ghep vao spec chinh). Mo ta = dong dau, doc bang yaml (ho tro khoi |-)."""
    import yaml
    out, seen = [], set()
    for sp in sorted((pkg / 'QA').glob('spec_*.yaml')) if (pkg / 'QA').exists() else []:
        try: d = yaml.safe_load(sp.read_text(encoding='utf-8')) or {}
        except Exception: continue
        for it in ((d.get('fixes') or []) + [r for r in (d.get('regex') or []) if str(r.get('code', '')).startswith('A')]) if isinstance(d, dict) else []:   # [02g] mục regex mã A# cũng vào %[change]
            code = str(it.get('code', ''))
            if it.get('cho_duyet'): continue   # [06k] bản sửa nhóm 2 soạn sẵn, người dùng chưa chọn -> chưa áp dụng, không ghi change
            if not code or code in seen or code.startswith('F') or re.match(r'^T\w*_?FIG\d+', code) or re.match(r'^FIG\d+', code): continue
            seen.add(code); out.append((code, ' '.join(str(it.get('desc', '')).split())))
        # [4B] sua so lieu cua bang/hinh ve lai (figure_corrections: 'A11: mo ta') cung vao %[changes]
        _fa = [(k, v.get('desc', '')) for k, v in ((d.get('fig_a') or {}).items() if isinstance(d, dict) else []) if isinstance(v, dict) and not v.get('cho_duyet')]   # [06k]
        for fg, txt in list((d.get('figure_corrections') or {}).items() if isinstance(d, dict) else []) + _fa:
            mm = re.match(r'^(A\w*):\s*(.*)$', str(txt), re.S)
            if mm and mm.group(1) not in seen: seen.add(mm.group(1)); out.append((mm.group(1), ' '.join(mm.group(2).split())))
    return out


def clean_main(pkg):
    p = pkg / 'main.tex'
    t = p.read_text(encoding='utf-8')
    fixes = content_fixes(pkg)
    head, sep, body = t.partition('\\documentclass')
    has_qa = (pkg / 'QA').is_dir() and any((pkg / 'QA').glob('spec_*.yaml'))
    hl = [l for l in head.split('\n') if not re.match(r'%\[(' + '|'.join(DROP_FILE_META) + '):', l)]
    if has_qa:   # [25j] lich su sua lay lai tu spec; khong co QA (goi da giao) -> giu nguyen dong change/mode
        hl = [l for l in hl if not CHANGE_LINE.match(l)]
        mode = 'fix-source' if fixes else 'strict'
        hl = [re.sub(r'^%\[mode: .*\]$', f'%[mode: {mode}]', l) for l in hl]
        if fixes:
            i = max(k for k, l in enumerate(hl) if l.startswith('%[')) + 1
            hl[i:i] = [f'%[change {c}: {d}]' for c, d in fixes]
    t = '\n'.join(hl) + sep + body
    t = re.sub(r'^%\[(?:source_lines|format_fixes): .*\]\n', '', t, flags=re.M)
    if not fixes and has_qa:
        t = re.sub(r'(^%\[qa_flags: )([^\]]*)\]$', lambda m: m.group(0) if False else m.group(1) + ','.join(
            x for x in m.group(2).split(',') if x.strip() not in ('format_fix_applied', 'source_fix_applied')) + ']', t, flags=re.M)
    else:
        t = re.sub(r'(^%\[qa_flags: )([^\]]*)\]$', lambda m: m.group(1) + ','.join(
            x for x in m.group(2).split(',') if x.strip() != 'format_fix_applied') + ']', t, flags=re.M)
    t = re.sub(r'^%\[qa_flags: \]\n', '', t, flags=re.M)
    t = t.replace('\\usepackage{lib/mathdb}', '\\usepackage{mathdb}')
    p.write_text(t, encoding='utf-8')


RERUN = re.compile(r'Rerun to get|There were undefined references|Label\(s\) may have changed')


def xelatex(d, final=True):
    """[25r] final=True: chạy lại CHỈ khi log đòi (LastPage, tham chiếu) — giữ main.aux ở thư mục làm việc nên lần đóng gói sau
    thường chỉ 1 lượt. final=False (thử giải nén biên dịch): 1 lượt, chỉ cần lỗi + số trang."""
    env = {**os.environ, 'TEXINPUTS': f'{TOOLS}{os.pathsep}' + os.environ.get('TEXINPUTS', '')}
    logp = pathlib.Path(d) / 'main.log'
    for i in range(3 if final else 1):
        (pathlib.Path(d) / 'main.pdf').unlink(missing_ok=True)   # [22a-12] không để PDF cũ lọt vào gói khi xelatex hỏng/treo
        try: subprocess.run(['xelatex', '-interaction=nonstopmode', 'main.tex'], cwd=d, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, timeout=300)
        except subprocess.TimeoutExpired: break
        if not final or not RERUN.search(logp.read_text(errors='ignore') if logp.exists() else ''): break
    log = logp.read_text(errors='ignore') if logp.exists() else ''
    pdf = pathlib.Path(d) / 'main.pdf'
    pages = 0
    if pdf.exists():
        mm = re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True).stdout)
        pages = int(mm.group(1)) if mm else 0
    return log.count('\n!'), pages


def deliver_files(pkg, with_pdf):
    main = (pkg / 'main.tex').read_text(encoding='utf-8')
    files = ['main.tex', 'mathdb.sty']
    files += sorted(str(f.relative_to(pkg)) for f in (pkg / 'fig').glob('*.tex')) if (pkg / 'fig').exists() else []
    used = set()
    for fp in [pkg / 'main.tex', *((pkg / 'fig').glob('*.tex') if (pkg / 'fig').exists() else [])]:
        used |= set(re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}', fp.read_text(encoding='utf-8')))
    for u in sorted(used):
        for cand in (u, u + '.png', u + '.jpg', u + '.pdf'):
            if (pkg / cand).is_file():
                files.append(cand)
                xam = pathlib.Path(cand); xam = xam.with_name(xam.stem + '_xam' + xam.suffix)   # [23a] bản in xám đi kèm ảnh giữ màu
                if (pkg / xam).is_file(): files.append(str(xam))
                break
    if '--no-originals' not in sys.argv and (pkg / 'media').is_dir():   # MAC DINH GIU anh goc cua bang/hinh da ve lai (SKILL V3.2 muc 4.1); --no-originals de bo
        for f in sorted((pkg / 'media').rglob('*')):
            rel = str(f.relative_to(pkg))
            if f.is_file() and rel not in files: files.append(rel)
    if '--khong-cfg' not in sys.argv and (pkg / 'cfg').is_dir():   # [31l] cfg/ của lượt chuyển (db.py, fixes.yaml, figplan, spec…) -> chuyển lại sau này được
        for f in sorted((pkg / 'cfg').rglob('*')):
            if f.is_file() and '__pycache__' not in f.parts: files.append(str(f.relative_to(pkg)))
    if with_pdf and (pkg / 'main.pdf').exists(): files.append('main.pdf')
    return files


def nen_anh(pkg, tran=64):
    """[23b, nguoi dung 2026-11-23] Giam dung luong anh GOC giu trong media/**.png: luong tu hoa <= `tran` mau (khong dither), chi ghi de khi
    NHO HON >= 20% VA sai khac trung binh <= 3/255 moi kenh (anh chup/nhieu mau khong dat -> giu nguyen). --khong-nen de tat. Tra ve (so anh, byte tiet kiem)."""
    if '--khong-nen' in sys.argv or not (pkg / 'media').is_dir(): return 0, 0
    try:
        import numpy as np
        from PIL import Image
    except Exception: return 0, 0
    n = sv = 0
    for f in sorted((pkg / 'media').rglob('*.png')):
        try:
            b0 = f.stat().st_size; im = Image.open(f).convert('RGB'); q = im.quantize(tran, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            if float(np.abs(np.asarray(im).astype(int) - np.asarray(q.convert('RGB')).astype(int)).mean()) > 3: continue
            tmp = f.with_suffix('.png.tmp'); q.save(tmp, format='PNG', optimize=True)
            if tmp.stat().st_size <= 0.8 * b0: sv += b0 - tmp.stat().st_size; n += 1; tmp.replace(f)
            else: tmp.unlink()
        except Exception: continue
    return n, sv


def build(pkg, make_zip=True, with_pdf=True, clean=True):
    pkg = pathlib.Path(pkg).resolve()
    import dau_goi; sua_tay = dau_goi.lech(pkg) or []   # [30c] trước khi pack tự đổi gì
    _n, _sv = nen_anh(pkg)
    if _n: print(f'nen_anh: {_n} anh goc trong media/ nho di {_sv // 1024} KB')
    shutil.copy(TOOLS / 'mathdb.sty', pkg / 'mathdb.sty')   # [25j] goi tu bien dich duoc
    errs, warns = lint(pkg)
    if re.search(r'^%\[changes: ', (pkg / 'main.tex').read_text(encoding='utf-8'), re.M):
        warns.append("main.tex con dong %[changes: a | b] kieu cu — tach thanh %[change A#: ...] moi ma mot dong")
    if clean: clean_main(pkg)
    # [18a] bản GIAO: công thức riêng dòng -> \\[…\\] / align* (hienthi.py); main.tex làm việc trả lại dạng \\(…\\) ở cuối (các bước kiểm đọc dạng đó)
    import hienthi
    lam_viec = (pkg / 'main.tex').read_text(encoding='utf-8'); giao, ht = hienthi.chuyen(lam_viec, goi=pkg)
    import ban_giao; ht['kieu_cu'] = []   # [30d] đáp án chỉ còn ở %[answer]; bản làm việc giữ nhãn gạch chân cho các bước kiểm
    if '--kieu-cu' not in sys.argv: giao, _bg = ban_giao.chuyen(giao); ht['kieu_cu'] = _bg['giu']
    try:
        if giao != lam_viec:
            (pkg / 'main.tex').write_text(giao, encoding='utf-8')
            n1 = xelatex(pkg, final=False)[0]
            if n1:   # lỗi biên dịch do đổi dạng -> giao dạng cũ, báo
                (pkg / 'main.tex').write_text(lam_viec, encoding='utf-8')
                if xelatex(pkg, final=False)[0] < n1: giao, ht = lam_viec, {'kieu_cu': [('cả file', 'biên dịch lỗi')], 'rieng': 0, 'gop': [], 'dai': 0, 'loi': 'đổi dạng công thức gây lỗi biên dịch -> giữ dạng cũ cả file'}
                (pkg / 'main.tex').write_text(giao, encoding='utf-8')
        gt = pkg / 'main_giao.tex'   # bản ứng với main.log/main.pdf (logcheck báo dòng theo file này); không vào zip
        if giao != lam_viec: gt.write_text(giao, encoding='utf-8')
        else: gt.unlink(missing_ok=True)
        return _build(pkg, make_zip, with_pdf, errs, warns, ht, sua_tay)
    finally:
        (pkg / 'main.tex').write_text(lam_viec, encoding='utf-8')


def _build(pkg, make_zip, with_pdf, errs, warns, ht, sua_tay=()):
    import hienthi
    if ht['loi']: warns.append('hienthi: ' + ht['loi'])
    if ht.get('kieu_cu'): warns.append('ban_giao: %d câu giữ kiểu cũ (bản học sinh còn dấu đáp án): ' % len(ht['kieu_cu']) + '; '.join(f'{i} — {l}' for i, l in ht['kieu_cu'][:8]))
    nerr, pages = xelatex(pkg)
    # [25r] giữ main.aux/.log ở thư mục làm việc (không vào zip) -> lần pack sau nhanh hơn
    if nerr: errs.append(f'main.tex: {nerr} lỗi biên dịch')
    if not pages:   # [22a-12] xelatex sập (vd. thiếu tệp ảnh) không để lại dòng '!' -> trước đây vẫn ok=True với PDF 0 trang
        import logcheck; errs.append('main.pdf không có trang nào' + logcheck._thieu_anh(str(pkg), (pkg / 'main.tex').read_text(encoding='utf-8')))
    main = (pkg / 'main.tex').read_text(encoding='utf-8')
    noans = sum(1 for m in re.finditer(r'\\begin\{ex\}\{[^}]*\}\n(.*?)\\end\{ex\}', main, re.S)
                if re.search(r'question_type: (trac_nghiem_4pa|dung_sai|tra_loi_ngan)', m.group(1)) and '%[answer:' not in m.group(1) and '%[canonical: no]' not in m.group(1))   # [24l] ban phu (ĐỀ) lay dap an o ban chinh
    if noans: warns.append(f'{noans} record thiếu đáp án (xem qa_flags / source_issue)')
    res = {'package': pkg.name, 'records': len(re.findall(r'^\\begin\{(?:ex|lythuyet)\}', main, re.M)), 'pages': pages,
           'compile_errors': nerr, 'errors': errs, 'warnings': warns, 'hien_thi': hienthi.tom_tat(ht), 'gop_align': ht['gop']}
    if make_zip and not errs:
        if '--dau' in sys.argv and (pkg / 'cfg').is_dir():   # [30c] chỉ onepass đóng dấu bản giao; pack tay giữ dấu cũ -> chỗ sửa tay vẫn bị báo
            import dau_goi; dau_goi.ghi(pkg, dau_goi.GIAO, sua_tay)
        files = deliver_files(pkg, with_pdf)
        zp = pkg.parent / (pkg.name + '.zip')
        with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
            for rel in files: z.write(pkg / rel, f'{pkg.name}/{rel}')
        with tempfile.TemporaryDirectory() as td:
            zipfile.ZipFile(zp).extractall(td); cp = pathlib.Path(td) / pkg.name; (cp / 'main.pdf').unlink(missing_ok=True)
            e2, p2 = xelatex(cp, final=False)
            res.update(zip=str(zp), files=files, zip_kb=round(zp.stat().st_size / 1024), clean_build_ok=(e2 == 0 and p2 == pages and p2 > 0))
            if not res['clean_build_ok']: errs.append(f'giải nén ở thư mục sạch biên dịch lỗi ({e2} lỗi, {p2} trang)')
    if errs and make_zip: (pkg.parent / (pkg.name + '.zip')).unlink(missing_ok=True)   # [22a-12] gói lỗi -> không để lại zip
    res['ok'] = not errs
    return res


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    r = build(sys.argv[1], make_zip='--no-zip' not in sys.argv, with_pdf='--no-pdf' not in sys.argv, clean='--no-clean' not in sys.argv)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    sys.exit(0 if r['ok'] else 1)
