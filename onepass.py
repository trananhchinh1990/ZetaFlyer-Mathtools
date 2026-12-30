#!/usr/bin/env python3
"""onepass.py — chạy MỘT LƯỢT cả quy trình MathDB (SKILL V3.2 mục 1): docx + bản in PDF -> gói giao (zip).
  run_all -> [vẽ lại bảng bằng tab_tex] -> [sửa lỗi nguồn chắc chắn: fix_source] -> mathdb_convert -> check_db -> v3_compact
  -> dấu phẩy thập phân {,} -> chuẩn hoá hiển thị bảng (tabnorm) -> hình (figflow: run -> compare -> gate) -> pack.

Dùng:  python3 onepass.py SRC.docx PRINT.pdf OUT --code 3B --dir CFG_DIR [--prefix L12_C3_3B] [--approve] [--stop-after bước]
       python3 onepass.py SRC.docx PRINT.pdf OUT --code 3B --dir CFG_DIR --prefix ... --scan   # [24l] quét cấu trúc trước, chưa cần cfg
CFG_DIR (tất cả tùy chọn trừ db.py):
  run.json     cấu hình run_all (manual_boxes, span_patches, "format_fix_rules": "ff.py")
  ff.py        luật format-fix riêng của file (RULES = [...], xem mau/ff_3B_example.py)
  tables.py    bảng vẽ lại bằng tabular (xem mau/tables_3B_example.py); thiếu thì giữ ảnh
  fixes.yaml   sửa lỗi nguồn CHẮC CHẮN: `fixes:` [{code, desc, old, new}] (mã không bắt đầu bằng F; xem mau/fixes_3B_example.yaml)
  spec.yaml    (nâng cao) spec fix-source đầy đủ (redraw BBT/đồ thị, figure_corrections...) — dùng thay fixes.yaml, bảng vẫn được ghép thêm
  db.py        cfg mathdb_convert (ID_PREFIX, GRADE, CHAPTER, answer_for, SOURCE_ISSUES... xem mau/cfg_3B_example.py)
  figplan.yaml [25q] phân loại + tham số từng hình cho figflow.py (QUY_TAC_VE_HINH.md mục 3; tạo bằng `figflow.py plan`).
               Có file này thì bước 4d = figflow run -> compare -> gate (dừng nếu CHECKLIST chưa điền); không có thì hình giữ ảnh.
  spec/script của từng hình: khai trong figplan.yaml (geo spec + rules, scene_icons/scene_tikz spec, redraw script, imgprint mode).
Kết quả: OUT/<tên>_V2.zip (gói giao) và OUT/<tên>_V2/QA (làm việc). Dừng ngay khi một bước báo lỗi và in bước đó.
Quy tắc nội dung (SKILL V3.2 mục 2): tự sửa lỗi chắc chắn (máy kiểm lại); lỗi đổi đáp án/kết luận hoặc thiếu đáp án chỉ ghi SOURCE_ISSUES trong db.py.
"""
import yaml, argparse, os, pathlib, re, shutil, subprocess, sys, json

T = pathlib.Path(__file__).resolve().parent


MA = {}   # [22a-12] mã thoát lần chạy cuối của từng công cụ
KIEM = {'eqcheck', 'oxyz_check', 'pacheck', 'logcheck', 'review_draft', 'check_db'}
TG = {}   # [31c] thời gian từng công cụ (giây) -> in cuối lượt
DANG_DUNG = None   # [30c] _V2 đang dựng dở (chưa có dấu): stop() đóng dấu, để lượt sau không nhầm là gói lạ
BASE = ''  # [31h] lệnh onepass đầy đủ (để in LỆNH TIẾP)
# [10a] mã thoát (MỌI công cụ cho model): 0 = xong, giao được · 1 = model sửa CFG theo MODEL_CAN_LAM rồi chạy LỆNH TIẾP ·
#       2 = CHỜ NGƯỜI DÙNG (dừng, báo; LỆNH TIẾP để trống) · 3 = gói đã đóng nhưng CÒN VIỆC CỦA MODEL (chưa được giao)
HINT = {
    'run_all': 'đọc QA/REPORT.md (dòng CHẶN) của gói V1; sửa run.json (manual_boxes/span_patches) hoặc ff.py',
    'tab_tex': 'sửa tables.py theo thông báo (tổng tần số, số dòng)',
    'fix_source': 'sửa fixes.yaml mục báo khớp 0/khớp 2: tạo lại mục bằng `python3 mkfix.py MAIN.tex --line N --tu CŨ --thanh MỚI` (MAIN = <gói>_V1/main.tex)',
    'mathdb_convert': 'sửa db.py theo thông báo lỗi (cú pháp, answer_for)',
    'v3_compact': 'xem QA/compact_log.json mục lint',
    'figflow_run': 'đọc dòng `figflow LỖI` ở trên và QA/figflow/work/<FIG>/chk/CHECK_REPORT.md của hình đó; sửa file khai trong CFG (không sửa fig/*.tex); chạy LỆNH TIẾP',   # [10a]
    'pack': 'đọc cảnh báo pack (lint, biên dịch); sửa CFG rồi chạy đủ',
}
CHECK_HINT = [
    ('trac nghiem thieu dap an', 'db.py: thêm answer_for (đáp án đã tính lại) hoặc SOURCE_ISSUES cho câu thiếu đáp án'),
    ('khong co loi giai', 'db.py: no_solution_expected cho câu nguồn không có lời giải (xem QA/SCAN.md), hoặc kiểm tiêu đề "Lời giải"'),
    ('needs_user_check', 'như dòng trên (câu không lời giải) — hoặc SOURCE_ISSUES'),
    ('lint con', 'xem QA/check_report.json "lint_remaining" (số dòng QA/main_fixsource.tex); thêm luật ff.py'),
    ('khong xuat hien trong loi giai', '[23c] lời giải thiếu dòng kết luận -> mkfix thêm câu kết luận cuối lời giải (vd. «Suy ra a=2, b=3, c=-3 nên 3a+b+c=6.», A#); nếu đáp án điền tay sai -> sửa ANSWERS'),
    ('dung_sai', 'db.py answer_for cho câu Đúng/Sai lời giải không ghi rõ Đúng/Sai từng ý, hoặc SOURCE_ISSUES'),
]


HINT_RE = [   # [10a] MODEL_CAN_LAM theo ĐÚNG dòng lỗi (trước: một câu chung cho mọi lỗi figflow)
    (r'chưa điền/sai `cat`: (\[.*?\])', lambda m: 'điền `cat` cho %s trong CFG/figplan.yaml: chép đúng giá trị ở dòng `lenh:`/`goi_y:` của từng hình' % m.group(1)),
    (r'dung\.yaml còn chỗ chưa điền', lambda m: 'điền mọi dấu … trong CFG/dung.yaml bằng số liệu của ĐỀ (máy đã điền sẵn tọa độ đọc được; dòng `# TÍNH TỪ LỜI GIẢI` thì tính tay)'),
    (r'LỖI CÚ PHÁP YAML: (.*)', lambda m: 'sửa lỗi cú pháp YAML: %s (thụt lề 2 dấu cách, chuỗi có dấu `:`/`#` đặt trong nháy)' % m.group(1)),
    (r'THIẾU ĐỈNH/CẠNH', lambda m: 'khai thêm đỉnh/cạnh còn thiếu (dòng THIẾU ĐỈNH/CẠNH ở trên) vào CFG/dung.yaml'),
    (r'MODEL_CAN_LAM: ([^\n]+)', lambda m: m.group(1).rstrip('; ').replace('; rồi chạy lại', '')),   # [10c] công cụ con đã in việc cụ thể (bao_loi / g0_dan …)
]


def hint_for(k, out):
    for pat, f in HINT_RE:
        m = re.search(pat, out)
        if m: return f(m) + '; rồi chạy LỆNH TIẾP'
    return HINT.get(k, 'đọc thông báo lỗi ở trên')


def stop(msg, todo, nxt=None, code=1):
    """[31h] dừng có hướng dẫn máy-đọc-được: MODEL_CAN_LAM (việc) + LỆNH TIẾP (chép chạy)."""
    if DANG_DUNG and (DANG_DUNG / 'main.tex').is_file():
        import dau_goi; dau_goi.ghi(DANG_DUNG)
    print(msg)
    print('MODEL_CAN_LAM:', todo)
    if code == 2:   # [10a] chờ người dùng: model KHÔNG có lệnh nào để chạy (trước: LỆNH TIẾP = `figflow duyet …` -> model yếu tự duyệt)
        print('LỆNH TIẾP: (không có — DỪNG, báo người dùng, chờ trả lời)')
        if nxt: print('LỆNH_NGƯỜI_DÙNG (chỉ chạy SAU KHI người dùng trả lời, thay <lời người dùng>):', nxt)
    else:
        print('LỆNH TIẾP:', nxt or BASE)
    print('thời gian:', {k: round(v) for k, v in TG.items()})
    sys.exit(code)


def run(cmd, cwd=None, must=True):
    import time; t0 = time.time()
    han = int(os.environ.get('MATHDB_HAN', 180 if pathlib.Path(str(cmd[1])).stem in KIEM else 1500))   # [22a-12] công cụ treo -> dừng, coi như hỏng
    try: r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, timeout=han)
    except subprocess.TimeoutExpired: r = subprocess.CompletedProcess(cmd, 124, '', 'LỖI: %s chạy quá %d giây (treo) -> đã dừng\n' % (pathlib.Path(str(cmd[1])).name, han)); print('   ', r.stderr.strip())
    MA[pathlib.Path(str(cmd[1])).stem + (' ' + str(cmd[2]) if pathlib.Path(str(cmd[1])).stem == 'figflow' else '')] = r.returncode
    k = pathlib.Path(str(cmd[1])).stem + ('_' + str(cmd[2]) if pathlib.Path(str(cmd[1])).stem == 'figflow' else '')
    TG[k] = TG.get(k, 0) + time.time() - t0
    out = (r.stdout or '') + (r.stderr or '')
    if must and r.returncode:
        stop('LỖI (%s):\n%s' % (' '.join(str(c) for c in cmd[:3]), out[-2500:]), hint_for(k, out))
    for l in out.split('\n'):          # [31h] cảnh báo luật ff.py bị bỏ qua (không dừng)
        if l.startswith('format_fix CẢNH BÁO') or l.startswith('  khớp '): print('   ', l)
    return out


def chon_a(cd, sel):
    """[06k] bo dong `cho_duyet: true` cua cac muc nhom 2 soan san trong spec.yaml / fixes.yaml (giu nguyen phan con lai cua file)"""
    want = None if sel == '*' else {x.strip() for x in sel.split(',') if x.strip()}
    done = []
    for fn in ('spec.yaml', 'fixes.yaml'):
        f = cd / fn
        if not f.exists(): continue
        lines = f.read_text(encoding='utf-8').split('\n')
        starts = [i for i, l in enumerate(lines) if re.match(r'\s*- code:', l) or re.match(r'  FIG\d+:', l)] + [len(lines)]
        drop = set()
        for b0, b1 in zip(starts, starts[1:]):
            blk = lines[b0:b1]; txt = '\n'.join(blk)
            m2 = re.search(r'nhom2:\s*["\']?([^\s,}"\']+)', txt)   # [23d] chấp nhận nhom2: "TLN04" (trước: dấu nháy làm --chon-a khớp 0 mục)
            if not re.search(r'cho_duyet:\s*true', txt) or not m2: continue
            if want is not None and m2.group(1) not in want: continue
            code = re.search(r'code:\s*([^\s,}]+)', txt)
            done.append('%s (%s)' % (code.group(1) if code else blk[0].strip().rstrip(':'), m2.group(1)))
            for k, l in enumerate(blk):
                if re.fullmatch(r'\s*cho_duyet:\s*true\s*', l): drop.add(b0 + k)
                elif 'cho_duyet' in l: lines[b0 + k] = re.sub(r',?\s*cho_duyet:\s*true\s*,?', lambda m: ', ' if m.group(0).startswith(',') and m.group(0).endswith(',') else '', l)
        if drop or done:
            f.write_text('\n'.join(l for i, l in enumerate(lines) if i not in drop), encoding='utf-8')
    return done


def eq_run(v1, cd, tag):
    """[06k] eqcheck: tính lại chuỗi bằng nhau trong V1/main.tex (số dòng = số dòng mkfix --line) -> V1/QA/EQ_CHECK.md; trả số KHÁC"""
    for f in ('EQ_CHECK.md', 'eq_check.json'): (v1 / 'QA' / f).unlink(missing_ok=True)   # [22a-12] máy hỏng -> không còn kết quả cũ -> review_draft chặn
    o = run([sys.executable, T / 'eqcheck.py', v1 / 'main.tex', '--out', v1 / 'QA' / 'EQ_CHECK.md', '--json', v1 / 'QA' / 'eq_check.json',
             '--bo-qua', cd / 'bo_qua.yaml'], must=False)
    tong = [l for l in o.split('\n') if l.startswith('eqcheck:')]
    m = re.search(r'(\d+) KHÁC', tong[0]) if tong else None
    print(tag + (tong[0] if tong else 'eqcheck: (không chạy được)') + (' (chi tiết V1/QA/EQ_CHECK.md)' if m and int(m.group(1)) else ''))
    return int(m.group(1)) if m else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('docx'); ap.add_argument('pdf'); ap.add_argument('out')
    ap.add_argument('--code', required=True, help='mã file, vd 3B; tên gói = L<lớp>_C<chương>_<code> lấy từ --prefix')
    ap.add_argument('--dir', required=True); ap.add_argument('--prefix', help='tên gói không hậu tố, vd L12_C3_3B')
    ap.add_argument('--approve', action='store_true')
    ap.add_argument('--no-tabnorm', action='store_true', help='không chuẩn hoá hiển thị bảng')
    ap.add_argument('--id-prefix', help='[31i] cho --scan: ID_PREFIX của db.py mẫu, vd L12.C2.4_4')
    ap.add_argument('--lop', type=int); ap.add_argument('--chuong', type=int)
    ap.add_argument('--scan', action='store_true', help='[24l] chỉ chạy bước 1 + quét cấu trúc (QA/SCAN.md) rồi dừng; --dir có thể chưa tồn tại')
    ap.add_argument('--hinh', action='store_true', help='[31c] chỉ chạy lại bước 4d (hình) + 5 (pack) trên V2 có sẵn: dùng sau khi sửa spec/script hình '
                    'hoặc sau figflow duyet. Đổi db.py/fixes/ff/run.json/tables thì chạy đủ (không --hinh)')
    ap.add_argument('--chon-a', nargs='?', const='*', metavar='VD12,B07',
                    help='[06k] người dùng chọn phương án A: bỏ `cho_duyet: true` ở các mục nhóm 2 soạn sẵn (tất cả, hoặc các câu liệt kê) trong spec rồi chạy đủ')
    ap.add_argument('--cho-ghi-de', action='store_true',
                    help='[30c] gói cũ có chỗ sửa tay: đã đưa vào CFG (hoặc người dùng bảo bỏ) -> dựng lại; bản sửa tay vẫn được cất ở OUT/<tên>_SUA_TAY')
    a = ap.parse_args()
    import deps_check   # [11d] thiếu gói -> dừng ngay với một lệnh cài, không chết giữa lượt
    if deps_check.main(): sys.exit(1)
    if a.chon_a:
        n = chon_a(pathlib.Path(a.dir).resolve(), a.chon_a)
        print('chọn A: %d mục -> %s' % (len(n), ', '.join(n) or '(không có mục cho_duyet nào khớp)'))
        if not n: sys.exit(1)
        _ids = sorted({x.rsplit('(', 1)[-1].rstrip(')') for x in n})   # [23c] câu vừa chọn A mà đáp án điền tay (ANSWERS) vẫn là giá trị của nguồn
        try:
            import runpy; _db = runpy.run_path(str(pathlib.Path(a.dir).resolve() / 'db.py'))
        except Exception: _db = {}
        _ans = [i for i in _ids if i in {str(k).split('.')[-1] for k in (_db.get('ANSWERS') or {})}]
        if _ans:   # SOURCE_ISSUES của câu đã chọn máy tự bỏ (mathdb_convert); ANSWERS thì máy không tự biết giá trị mới
            print('MODEL_CAN_LAM: [23c] đã chọn A cho %s nhưng db.py ANSWERS còn giá trị cũ của nguồn — TÍNH LẠI theo lời giải mới và sửa ANSWERS của các câu đó' % ', '.join(_ans))
            print('LỆNH TIẾP: python3 ' + ' '.join(x for x in sys.argv if not x.startswith('--chon-a') and x not in (a.chon_a,)) + '   (cho_duyet đã bỏ; không thêm --chon-a lần nữa)')
            sys.exit(1)
    global BASE
    BASE = ' '.join(['python3', sys.argv[0], a.docx, a.pdf, a.out, '--code', a.code, '--dir', a.dir]   # [22c] đường dẫn công cụ như người gọi (tương đối) + đủ tham số
                    + (['--prefix', a.prefix] if a.prefix else [])
                    + sum(([k, str(v)] for k, v in (('--id-prefix', getattr(a, 'id_prefix', None)), ('--lop', getattr(a, 'lop', None)), ('--chuong', getattr(a, 'chuong', None))) if v), []))
    cd = pathlib.Path(a.dir).resolve(); out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    name = a.prefix or ('L_%s' % a.code)
    v1, v2 = out / (name + '_V1'), out / (name + '_V2')
    ck_keep = (v2 / 'QA' / 'figflow' / 'CHECKLIST.yaml').read_text(encoding='utf-8') if (v2 / 'QA' / 'figflow' / 'CHECKLIST.yaml').exists() else None
    if ck_keep is None and (cd / 'CHECKLIST_duyet.yaml').exists():   # [31l] chuyển lại từ cfg/ của gói giao: hình KHÔNG đổi (cùng mã băm) giữ duyệt cũ
        ck_keep = (cd / 'CHECKLIST_duyet.yaml').read_text(encoding='utf-8')
    if a.hinh:
        if not (v2 / 'main.tex').exists(): stop('--hinh: chưa có %s' % v2, 'chạy onepass ĐỦ (không --hinh) trước', BASE)
        # [23a] --hinh KHÔNG chạy lại chuyển đổi: CFG nội dung mới hơn V2 -> dừng (trước: sửa ff/fixes rồi --hinh, kết quả không đổi mà không báo)
        _moc = (v2 / 'main.tex').stat().st_mtime
        _moi = [p_.name for p_ in (cd / 'db.py', cd / 'fixes.yaml', cd / 'ff.py', cd / 'run.json', cd / 'bo_qua.yaml', cd / 'tables.py')
                if p_.exists() and p_.stat().st_mtime > _moc]
        if _moi:
            stop('--hinh', 'CFG đã đổi sau lần chuyển trước: %s — --hinh chỉ làm lại hình + pack, KHÔNG áp dụng thay đổi này' % ', '.join(_moi),
                 BASE.replace(' --scan', ''), code=1)
        import dau_goi; _h = [k for k in dau_goi.lech(v2) or [] if k.startswith('fig/')]
        if _h: print('0. hình sửa tay (%s) sẽ được dựng lại từ CFG: đã cất bản sửa ở %s' % (dau_goi.ten_cho(_h), dau_goi.cat_giu(v2, out / (name + '_SUA_TAY'))))   # [30c] --hinh giữ main.tex, chỉ dựng lại hình
        (out / (name + '_V2.zip')).unlink(missing_ok=True)
        return step_hinh_pack(a, cd, out, name, v2, ck_keep)
    global DANG_DUNG
    sua = giu_sua_tay(a, cd, out, name, v2)   # [30c] trước khi xóa _V2
    for d in (v1, v2):                       # [25x] giữ CHECKLIST hình đã duyệt (hình không đổi thì không phải xem lại)
        if d.exists(): shutil.rmtree(d)
    (out / (name + '_V2.zip')).unlink(missing_ok=True)
    # 1. chuyển + format-fix
    if a.docx.lower().endswith('.pdf'):   # [09a] nguồn chỉ có PDF: pdf_nguon.py thay run_all (model viết CFG/nguon.txt khi nhìn ảnh từng câu)
        wk = out / ('_pdf_' + pathlib.Path(a.docx).stem[:40])
        if not (wk / 'cau.json').exists():
            r_ = subprocess.run([sys.executable, str(T / 'pdf_nguon.py'), 'quet', a.docx, str(wk)], capture_output=True, text=True)
            print((r_.stdout or '') + (r_.stderr or '')[-1500:])
            if r_.returncode == 2: stop('CHỜ NGƯỜI DÙNG: %s/QUET.md mục CÂU HỎI CHO NGƯỜI DÙNG' % wk, 'hỏi người dùng giữ/bỏ phần ĐỀ trùng, dừng chờ trả lời', code=2)
            if r_.returncode == 4: stop('PDF ảnh quét: chưa khai vị trí câu', 'viết %s/khai_anh.yaml (mẫu khai_anh.mau.yaml), chạy `python3 tools/pdf_nguon.py khai %s %s`' % (wk, a.docx, wk))   # [23b]
            if r_.returncode: stop('LỖI pdf_nguon quet', 'đọc thông báo lỗi ở trên')
        if not (cd / 'nguon.txt').exists():
            cd.mkdir(parents=True, exist_ok=True)
            k_ = re.sub(r'\D', '', a.code)[-2:].zfill(2) if re.search(r'\d', a.code) else '01'
            kh = wk / 'khung' / ('D%s.txt' % k_)
            if not kh.exists() and len(list((wk / 'khung').glob('D*.txt'))) == 1: kh = next((wk / 'khung').glob('D*.txt')); k_ = kh.stem[1:]   # [23b] file một khối
            if kh.exists(): shutil.copy(kh, cd / 'nguon.txt')
            stop('PDF: chưa có %s (đã chép khung %s)' % (cd / 'nguon.txt', kh.name if kh.exists() else '—'),
                 'viết CFG/nguon.txt bằng LaTeX khi NHÌN %s/cau/D%s_*.png (cú pháp: đầu pdf_nguon.py; xoá mọi dòng %%%%); '
                 'xem %s/HINH.png, sửa box/pad trong hinh.yaml nếu hình thiếu nhãn/thừa chữ; hình `bang: true` -> dựng bằng @T' % (wk, k_, wk))
        r_ = subprocess.run([sys.executable, str(T / 'pdf_nguon.py'), 'v1', a.docx, str(cd), str(v1), '--work', str(wk)], capture_output=True, text=True)
        o = (r_.stdout or '') + (r_.stderr or '')
        print('1. pdf_nguon:', next((l for l in o.split('\n') if l.startswith('XONG')), o[-600:]))
        chan = [l.strip() for l in o.split('\n') if 'CHẶN' in l and not l.startswith('XONG')]
        for l in chan[:25]: print('   ', l)
        if chan or r_.returncode:
            stop('PDF: còn %d CHẶN (V1/QA/REPORT.md, QA/PDF_KIEM.md)' % len(chan),
                 'sửa CFG/nguon.txt (chép sai: nhìn lại ảnh cau/*.png) hoặc khai CFG/bo_qua.yaml `"KIEM TN03": "lý do"` khi máy đọc lệch; chạy lại')
        o = 'XONG'
    else:
        o = None
    cmd = [sys.executable, T / 'run_all.py', a.docx, a.pdf, out, '--name', name + '_V1']
    if (cd / 'run.json').exists(): cmd += ['--config', cd / 'run.json']
    elif (cd / 'ff.py').exists():   # [22d] có CFG/ff.py mà chưa có run.json -> tự dùng (trước: luật ff.py bị bỏ qua lặng lẽ)
        import json as _j; _rc = out / '_work_runcfg.json'; out.mkdir(parents=True, exist_ok=True)
        _rc.write_text(_j.dumps({'format_fix_rules': str(cd / 'ff.py')}), encoding='utf-8'); cmd += ['--config', _rc]
    if a.approve: cmd.append('--approve')
    if o is None:
        o = run(cmd); print('1. run_all:', [l for l in o.split('\n') if 'XONG' in l][0][:160] if 'XONG' in o else o[-300:])
        for l in o.split('\n'):
            if 'CHẶN' in l: print('   ', l)
    if a.scan:   # [24l] hỏi người dùng (vd. giữ phần đề không lời giải?) trước khi viết cfg
        o = run([sys.executable, T / 'scan.py', v1], must=False)
        print('\n'.join(l for l in o.split('\n') if not l.startswith(('MODEL_CAN_LAM', 'LỆNH TIẾP'))))   # [10a] chỉ một dòng MODEL_CAN_LAM (của init_cfg)
        todo = init_cfg(a, cd, v1)
        if 'CÂU HỎI CHO NGƯỜI DÙNG' in o:
            stop('QUÉT XONG — có CÂU HỎI CHO NGƯỜI DÙNG (QA/SCAN.md)', 'hỏi người dùng câu trong SCAN.md; ' + '; '.join(todo), BASE, code=2)
        print('MODEL_CAN_LAM:', '; '.join(todo)); print('LỆNH TIẾP:', BASE)
        sys.exit(1 if todo else 0)
    if not (cd / 'db.py').exists():   # [10a] trước: FileNotFoundError ở bước 4
        stop('chưa có %s' % (cd / 'db.py'), 'chạy lượt quét trước (thêm --scan --id-prefix … --lop … --chuong …) để máy sinh CFG/db.py', BASE + ' --scan')
    if "'TODO'" in (cd / 'db.py').read_text(encoding='utf-8'):
        stop('db.py còn TODO', 'điền các giá trị TODO trong %s (ID_PREFIX, GRADE, CHAPTER) hoặc chạy lại --scan với --id-prefix/--lop/--chuong' % (cd / 'db.py'))
    # 2. bảng -> tabular
    spec_items = []
    import yaml
    base = {}
    import cfg_yaml   # [10a] YAML sai -> báo dòng/cột
    if (cd / 'spec.yaml').exists(): base = cfg_yaml.doc(cd / 'spec.yaml')
    elif (cd / 'fixes.yaml').exists(): base = cfg_yaml.doc(cd / 'fixes.yaml')
    for _y in ('figplan.yaml', 'dung.yaml', 'bo_qua.yaml'): cfg_yaml.doc(cd / _y)
    base.setdefault('fixes', [])
    if (cd / 'tables.py').exists():
        shutil.copy(cd / 'tables.py', v1 / 'QA' / ('tables_%s.py' % a.code))
        o = run([sys.executable, T / 'tab_tex.py', v1 / 'QA' / ('tables_%s.py' % a.code), v1], cwd=T)
        print('2. tab_tex:', o.strip().split('\n')[-1])
        tsp = next((v1 / 'QA').glob('spec_tables_*.yaml'), None)
        if tsp is None: stop('tab_tex không sinh spec_tables_*.yaml:\n' + o[-1500:], 'sửa CFG/tables.py theo thông báo tab_tex ở trên (hoặc xóa tables.py nếu file không có bảng ảnh)')
        base['fixes'] += (yaml.safe_load(tsp.read_text(encoding='utf-8')) or {}).get('fixes', [])
        tsp.unlink()
    # 3. fix-source
    if base['fixes'] or len(base) > 1:
        def lit(dumper, data):
            return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='|' if '\n' in data else None)
        yaml.add_representer(str, lit, Dumper=yaml.SafeDumper)
        sp = v1 / 'QA' / ('spec_%s.yaml' % a.code)
        sp.write_text(yaml.safe_dump(base, allow_unicode=True, sort_keys=False, width=10 ** 6), encoding='utf-8')
        for f in ("redraw.py",):
            if (cd / f).exists(): shutil.copy(cd / f, v1 / 'QA' / f)
        o = run([sys.executable, T / 'fix_source.py', sp, v1, '--dry-run']); print('3. fix_source dry-run:', o.strip().split('\n')[-1])
        o = run([sys.executable, T / 'fix_source.py', sp, v1, '--build']); print('   build:', o.strip().split('\n')[0][:140])
    # 3b. [31i] kiểm số học Oxyz bằng sympy trên bản đã sửa nguồn (KHÁC -> lint phải xử lý trước khi giao, review_draft)
    (v1 / 'QA' / 'OXYZ_CHECK.md').unlink(missing_ok=True)   # [22a-12] như eq_run
    o = run([sys.executable, T / 'oxyz_check.py', v1, '--bo-qua', cd / 'bo_qua.yaml'], must=False)   # [22c] bo_qua chung với eqcheck
    tong = [l for l in o.split('\n') if l.startswith('Tổng:')]
    if tong: print('3b. oxyz_check:', tong[0], '(chi tiết V1/QA/OXYZ_CHECK.md)' if 'KHÁC' in o else '')
    eq_run(v1, cd, '3c. ')
    # 4. bọc record + kiểm
    shutil.copytree(v1, v2); DANG_DUNG = v2
    shutil.copy(cd / 'db.py', v2 / 'QA' / ('cfg_%s.py' % a.code))
    run([sys.executable, T / 'mathdb_convert.py', v2 / 'QA' / ('cfg_%s.py' % a.code)])
    o = run([sys.executable, T / 'check_db.py', v2], must=False); res = o.strip().split('\n')[-1]; print('4. check_db:', res)
    if 'DAT' not in res and 'ĐẠT' not in res:
        bad = [l for l in o.split('\n') if l.startswith('LOI')]
        todo = '; '.join(dict.fromkeys(h for l in bad for key, h in CHECK_HINT if key in l)) or 'đọc các dòng LOI ở trên'
        stop(o[-2500:], todo)
    # 4a. [23c] pacheck NGAY sau check_db (trước cửa duyệt hình): lỗi phương án lộ trước khi người dùng duyệt hình
    o = run([sys.executable, T / 'pacheck.py', v2, '--bo-qua', cd / 'bo_qua.yaml'], must=False)
    _pa = [l for l in o.split('\n') if l.startswith('pacheck:')]
    if _pa: print('4a.', _pa[0] + (' — xử lý dòng KHÁC (V2/QA/PA_CHECK.md) TRƯỚC khi gửi hình duyệt' if re.search(r'[1-9]\d* KHÁC', _pa[0]) else ''))
    # 4b. gọn V3 + dấu phẩy thập phân
    o = run([sys.executable, T / 'v3_compact.py', v2 / 'main.tex', '--log', v2 / 'QA' / 'compact_log.json']); print('4b. v3_compact:', o.strip().split('\n')[0][:140])
    p = v2 / 'main.tex'; t = p.read_text(encoding='utf-8')
    import v3_compact; lk = []
    t = re.sub(r'\\\(.*?\\\)', lambda m: v3_compact.dau_phay(m.group(0), lk), t)
    if lk: print('4b. dấu phẩy liệt kê giữ nguyên (không phải thập phân): %d chỗ, vd. %s' % (len(lk), ' · '.join(dict.fromkeys(lk[:3]))))
    if not a.no_tabnorm:      # 4c. bảng: một kiểu hiển thị thống nhất (tabnorm.py + \\mdtabbegin trong mathdb.sty), không đổi nội dung ô
        import tabnorm
        t, nt, sk = tabnorm.normalize(t); print('4c. tabnorm: %d bảng' % nt + ('; bỏ qua (multicolumn/lồng) dòng %s' % sk if sk else ''))
    p.write_text(t, encoding='utf-8')
    import dau_goi; dau_goi.ghi(v2); DANG_DUNG = None   # [30c] từ đây main.tex chỉ đổi qua công cụ (tự ghi dấu) hoặc sửa tay
    if sua: bao_con_thieu(sua, v2)
    return step_hinh_pack(a, cd, out, name, v2, ck_keep)


def giu_sua_tay(a, cd, out, name, v2):
    """[30c] _V2 cũ hoặc gói chứa --dir có chỗ SỬA TAY -> dừng (chuyển lại dựng từ nguồn + CFG, không đọc main.tex cũ nên sẽ mất).
    --cho-ghi-de -> cất bản sửa tay, đi tiếp; trả [(bản đã sửa, khóa)] để so sau khi dựng. Gói chưa có dấu -> chỉ cất/nhắc."""
    import dau_goi
    if cd == v2 or v2 in cd.parents or cd == v2.parent / (name + '_V1'):
        stop('--dir nằm trong %s — thư mục này bị dựng lại, CFG sẽ mất' % v2, 'chép %s ra ngoài (vd. %s) rồi chạy lại với --dir mới' % (cd, out / 'CFG'))
    ra, giu = [], []; goi = cd.parent
    nguon = [(v2, dau_goi.LAM_VIEC)] + ([(goi, dau_goi.GIAO)] if (goi / 'main.tex').is_file() and (goi / 'mathdb.sty').is_file() else [])
    for g, ten in nguon:
        if not (g / 'main.tex').is_file(): continue
        k = dau_goi.lech(g, ten)
        if k and g == goi:   # gói đã giải nén không bị xóa nên lượt nào cũng thấy: đã cất đúng bản này rồi thì không dừng nữa
            cu = next((q for q in sorted(out.glob(name + '_SUA_TAY*')) if (q / 'main.tex').is_file() and dau_goi.tinh(q) == dau_goi.tinh(g)), None)
            if cu: giu.append((cu, k)); continue
        if k: ra.append((g, k))
        elif k is None and g == v2: print('0. gói %s chưa có dấu (dựng trước bản 30c): đã cất main.tex + fig/ ở %s' % (g.name, dau_goi.cat_giu(g, out / (name + '_V2_cu'))))
        elif k is None: print('0. gói chứa --dir chưa có dấu (đóng trước bản 30c): máy không biết main.tex đã bị sửa tay hay chưa — có sửa thì đưa vào CFG trước')
    if ra and not a.cho_ghi_de:
        for g, k in ra: print('SỬA TAY trong %s: %s' % (g, dau_goi.ten_cho(k)))
        stop('DỪNG: gói đã bị sửa thẳng; chuyển lại sẽ làm mất các chỗ này (chưa xóa gì)',
             'đưa từng chỗ sửa vào CFG (chữ, công thức: mkfix.py -> fixes.yaml; đáp án: db.py; hình: file khai của hình), hoặc người dùng bảo bỏ; '
             'rồi chạy LỆNH TIẾP (máy cất bản sửa tay và báo chỗ nào còn thiếu)', BASE + ' --cho-ghi-de')
    for g, k in ra:
        p = dau_goi.cat_giu(g, out / (name + '_SUA_TAY')); giu.append((p, k)); print('0. đã cất bản sửa tay của %s -> %s' % (g.name, p))
    return giu


def bao_con_thieu(sua, v2):
    import dau_goi
    for p, k in sua:
        chu = [x for x in k if not x.startswith('fig/')]; hinh = [x for x in k if x.startswith('fig/')]   # hình dựng ở bước 4d, sau bước này
        t = dau_goi.con_thieu(p, v2, chu)
        print('4c. SỬA TAY: %d/%d chỗ chữ đã có trong bản mới' % (len(chu) - len(t), len(chu)) + ('; CÒN THIẾU: ' + dau_goi.ten_cho(t, 40) + ' (xem %s)' % p if t else '')
              + ('; hình sửa tay cần so bằng mắt: ' + dau_goi.ten_cho(hinh, 40) if hinh else ''))


def ma_thoat(con_viec, v2='V2', lc=0):
    """[10a] dòng `CON_VIEC: lint=… pa=… nhom2=… anh=…` của review_draft -> (mã thoát, các dòng in).
    3 = còn lint/phương án KHÁC (việc của MODEL, CHƯA được giao) · 2 = giao zip + hỏi người dùng (nhóm 2, hình để ảnh) · 0 = xong.
    Trước: luôn mã 0 "XONG" -> model yếu giao gói còn lỗi."""
    cv = dict((k, int(v)) for k, v in re.findall(r'(\w+)=(\d+)', con_viec or ''))
    if not cv:   # [22a-12] review_draft hỏng / không in CON_VIEC -> không được coi là xong
        return 3, ['CHƯA ĐƯỢC GIAO: review_draft không chạy được (không có dòng CON_VIEC) — chạy `python3 review_draft.py %s --cfg CFG` xem lỗi' % v2, 'LỆNH TIẾP: ' + BASE]
    if lc:   # [18b] bản in lỗi (ký hiệu thành ô trống, nội dung bị cắt, tràn lề > 5pt): chưa được giao dù pack ok
        return 3, ['CHƯA ĐƯỢC GIAO: %d lỗi bản in (dòng LOGCHECK / SO SÁNH HÌNH ở trên)' % lc, 'LỆNH TIẾP: ' + BASE]
    if cv.get('lint') or cv.get('pa'):
        return 3, ['CHƯA ĐƯỢC GIAO: còn %d lint (gồm %d phương án KHÁC)' % (cv.get('lint', 0), cv.get('pa', 0)), 'LỆNH TIẾP: ' + BASE]
    d = ['MODEL_CAN_LAM: hoàn thiện %s/QA/REVIEW_DRAFT.md (chỗ TODO, ghi chú toán học) -> project_write claude/REVIEW_<mã>_TOAN_HOC.md; '
         'giao zip + dòng TÓM TẮT + danh sách A# + mục nhóm 2' % v2]
    if cv.get('nhom2') or cv.get('anh'):
        return 2, d + ['CHỜ NGƯỜI DÙNG: %d mục nhóm 2 + %d hình để ảnh (REVIEW_DRAFT mục Hình: phương án A = vẽ lại phiên sau, B = giữ ảnh -> figplan `nguoi_dung_giu_anh: "<lời>"`)'
                       % (cv.get('nhom2', 0), cv.get('anh', 0)), 'LỆNH TIẾP: (không có — giao zip, hỏi người dùng, chờ trả lời)']
    return 0, d


def init_cfg(a, cd, v1):
    """[31i] --scan: sinh CFG mẫu (không ghi đè file đã có): db.py (+ no_solution_expected từ SCAN.md), figplan.yaml
    (figflow plan), ảnh lưới mọi hình, spec nháp geo_tikz detect (CFG/nhap/), QA/OXYZ_CHECK.md. Model chỉ điền chỗ TODO / cat."""
    cd.mkdir(parents=True, exist_ok=True); made = []
    scan_md = (v1 / 'QA' / 'SCAN.md').read_text(encoding='utf-8') if (v1 / 'QA' / 'SCAN.md').exists() else ''
    if not (cd / 'db.py').exists():
        pre = a.id_prefix or 'TODO'; lop = a.lop if a.lop else 'TODO'; ch = a.chuong if a.chuong else 'TODO'
        q = lambda v: repr(v) if v != 'TODO' else "'TODO'"
        lt = re.search(r'Loại tài liệu: (\w+)', scan_md); lt = lt.group(1) if lt else '?'
        body = ['# db.py — sinh bởi onepass --scan [31i]; điền TODO (nếu còn). Đáp án TN/DS/TLN máy tự đọc: answer_for chỉ cho câu máy để trống.',
                '# loại tài liệu (máy nhận): %s — by_kind dùng chung: Ví dụ/Bài đánh mã theo nhãn (VD, B), Câu theo tiêu đề mục (TN/DS/TLN/TL)' % lt,
                'ID_PREFIX = %s; GRADE = %s; CHAPTER = %s; SOURCE_FILE = %r; ID_SCHEME = \'by_kind\'' % (q(pre), q(lop) if lop == 'TODO' else lop, q(ch) if ch == 'TODO' else ch, pathlib.Path(a.docx).name),
                'SOURCE_ISSUES = {}   # nhóm 2: {\'<ID>\': \'mô tả … Đề xuất: …\'}']
        m = re.search(r'```python\n(def no_solution_expected.*?)\n```', scan_md, re.S)
        if m: body.append(m.group(1) + '   # nguồn chỉ có tiêu đề "Lời giải" (SCAN.md)')
        (cd / 'db.py').write_text('\n'.join(body) + '\n', encoding='utf-8'); made.append('db.py')
    if not (cd / 'figplan.yaml').exists() and list((v1 / 'media' / 'fig').glob('FIG*.png')):
        run([sys.executable, T / 'figflow.py', 'plan', v1, '--cfg', cd], must=False); made.append('figplan.yaml')
        # [12c] dựng theo ĐỀ là mặc định: dung.py goi_y đo cỡ in, tự điền `cat: dung`, ghi khung CFG/dung.yaml; BBT/bảng/biểu đồ -> gợi ý loại riêng
        o = run([sys.executable, T / 'dung.py', 'goi_y', v1, '--cfg', cd, '--docx', a.docx], must=False)
        print('\n'.join(l for l in o.strip().split('\n') if not l.startswith(('MODEL_CAN_LAM', 'LỆNH TIẾP'))))
        if (cd / 'dung.yaml').exists(): made.append('dung.yaml (khung)')
        plan = yaml.safe_load((cd / 'figplan.yaml').read_text(encoding='utf-8')) or {}
        figs = sorted(p.stem for p in (v1 / 'media' / 'fig').glob('FIG*.png') if str((plan.get(p.stem) or {}).get('cat')) != 'dung')
        if figs:   # ảnh lưới + spec nháp chỉ cho hình KHÔNG dựng theo đề (tiết kiệm thời gian, token)
            run([sys.executable, T / 'figflow.py', 'grid', v1, ','.join(figs)], must=False)
            (cd / 'nhap').mkdir(exist_ok=True)
            run([sys.executable, T / 'geo_tikz.py', 'detect'] + [v1 / 'media' / 'fig' / f'{f}.png' for f in figs] + ['--out', cd / 'nhap'], must=False)
            made.append('nhap/ (spec nháp detect, %d hình)' % len(figs))
    (v1 / 'QA' / 'OXYZ_CHECK.md').unlink(missing_ok=True)   # [22a-12] như eq_run
    o = run([sys.executable, T / 'oxyz_check.py', v1, '--bo-qua', cd / 'bo_qua.yaml'], must=False)   # [22c] bo_qua chung với eqcheck
    tong = [l for l in o.split('\n') if l.startswith('Tổng:')]
    print('oxyz_check:', tong[0] if tong else '(không chạy được)', '-> QA/OXYZ_CHECK.md')
    neq = eq_run(v1, cd, '')
    if made: print('CFG mẫu đã tạo trong %s: %s' % (cd, ', '.join(made)))
    todo = []
    if "'TODO'" in (cd / 'db.py').read_text(encoding='utf-8'): todo.append("điền 'TODO' trong db.py")
    if (cd / 'mau' / 'DOC_TRUOC.md').exists(): todo.append(f'đọc {cd / "mau" / "DOC_TRUOC.md"} trước khi vẽ hình (mẫu đã duyệt + lỗi từng bị chê)')   # [31a]
    if (cd / 'figplan.yaml').exists() and re.search(r'cat: null', (cd / 'figplan.yaml').read_text(encoding='utf-8')):
        _pl = yaml.safe_load((cd / 'figplan.yaml').read_text(encoding='utf-8')) or {}   # [10a] mỗi hình một việc cụ thể
        _g0 = [f for f, v in _pl.items() if isinstance(v, dict) and v.get('cat') is None and v.get('lenh')]
        _kh = [f for f, v in _pl.items() if isinstance(v, dict) and v.get('cat') is None and not v.get('lenh')]
        if _g0: todo.append('hình %s: chạy dòng `lenh` của hình trong figplan.yaml (g0_dan dẫn từng bước), lần lượt từng hình' % ','.join(_g0))
        if _kh: todo.append('hình %s: điền `cat` theo dòng goi_y của hình (ảnh lưới: V1/QA/figflow/grid/)' % ','.join(_kh))
    if (cd / 'dung.yaml').exists() and '…' in (cd / 'dung.yaml').read_text(encoding='utf-8'):
        import cfg_yaml; _ph = [f_ for f_, y_ in (cfg_yaml.doc(cd / 'dung.yaml') or {}).items() if isinstance(y_, dict) and y_.get('mau_hinh') == 'phang' and '…' in str(y_)]
        if _ph: todo.append(f'{len(_ph)} hình phẳng: KHÔNG điền tay — chạy `python3 tools/dung.py lam V1 --cfg CFG`, làm theo dòng nó in, chạy lại tới khi in XONG (VIEC_MODEL 4b)')
        if not _ph or len(_ph) < len([1 for y_ in (cfg_yaml.doc(cd / 'dung.yaml') or {}).values() if '…' in str(y_)]): todo.append('điền dấu … trong CFG/dung.yaml (máy đã điền sẵn phần đọc được từ đề; dòng `TÍNH TỪ LỜI GIẢI` thì tính), rồi `python3 tools/dung.py ve V1 --cfg CFG` và xem V1/QA/dung/SO_SANH_*.png')
    if re.search(r'[1-9]\d* KHÁC', o): todo.append('đối chiếu dòng KHÁC trong V1/QA/OXYZ_CHECK.md')   # [10a] trước: "0 KHÁC" cũng bị giao việc
    if neq: todo.append('đối chiếu %d dòng KHÁC trong V1/QA/EQ_CHECK.md (chuỗi bằng nhau tính lại bằng sympy)' % neq)
    todo.append('rà toán bằng review_view.py, tạo fixes.yaml bằng mkfix.py')
    return todo


def step_hinh_pack(a, cd, out, name, v2, ck_keep):
    # 4d. [25q] hình theo figflow (QUY_TAC_VE_HINH.md mục 3) khi CFG có figplan.yaml: run -> compare; pack sẽ gọi gate
    if (cd / 'figplan.yaml').exists():
        o = run([sys.executable, T / 'figflow.py', 'run', v2, '--cfg', cd])
        qa = [l.strip() for l in o.split('\n') if ' QA ' in l]       # [25x] in gọn: chỉ dòng QA
        print(f'4d. figflow run: ĐẠT' + (f' ({len(qa)} dòng QA)' if qa else '')); [print('    ' + l) for l in qa]
        if ck_keep: (v2 / 'QA' / 'figflow').mkdir(parents=True, exist_ok=True); (v2 / 'QA' / 'figflow' / 'CHECKLIST.yaml').write_text(ck_keep, encoding='utf-8')
        o = run([sys.executable, T / 'figflow.py', 'compare', v2, '--cfg', cd]); print('4d. figflow compare:', o.strip().split('\n')[-1])
        o = run([sys.executable, T / 'figflow.py', 'gate', v2, '--cfg', cd], must=False)
        if 'figflow gate: ĐẠT' not in o:
            print('\n'.join(l for l in o.strip().split('\n') if 'CHẶN' in l)[-1500:])
            figs = sorted(set(re.findall(r'(FIG\d{3})', '\n'.join(l for l in o.split('\n') if 'checklist' in l))))
            duyet = 'python3 %s duyet %s %s --cfg %s' % (T / 'figflow.py', v2, ','.join(figs) or 'FIG..', cd)
            if figs:   # [22c] cửa duyệt là việc của NGƯỜI DÙNG: máy xuất sẵn PDF so sánh MỌI hình; model dừng, không chạy `duyet`
                ss = out / (name + '_so_sanh_hinh.pdf'); _ns = run([sys.executable, T / 'figflow.py', 'sosanh', v2, '--out', ss, '--cfg', cd], must=False)
                if 'NHÃN XA' in _ns: print('\n'.join(l for l in _ns.split('\n') if l.startswith('NHÃN XA')) + '\n  (cảnh báo, không chặn: nhìn lại trước khi gửi người dùng)')   # [31a]
                _model = [l for l in o.split('\n') if l.startswith('CHẶN') and 'checklist' not in l]
                if _model:   # [10a] còn CHẶN của model (QA chưa báo, thiếu bước…) -> model sửa trước, chưa gửi người dùng
                    stop('DỪNG ở 4d: còn %d CHẶN không phải việc duyệt' % len(_model), 'làm đúng các dòng CHẶN ở trên (trừ dòng checklist — việc của người dùng)', BASE + ' --hinh', code=1)
                stop('DỪNG ở 4d (chờ NGƯỜI DÙNG duyệt hình)',
                     'gửi người dùng PDF so sánh %s (gốc | mới, %d hình) + báo cáo; DỪNG lượt. Model KHÔNG chạy figflow duyet' % (ss, len(figs)),
                     duyet + ' --nguoi-dung "<lời người dùng>" && ' + BASE + ' --hinh', code=2)
            stop('DỪNG ở 4d', 'làm đúng các dòng CHẶN ở trên', BASE + ' --hinh', code=1)
    else:   # [25r] một đường duy nhất cho hình: figflow (không còn bước 4d cũ scene_icons/scene_tikz/imgprint tự chạy)
        print('4d. HÌNH: chưa có CFG/figplan.yaml -> hình giữ nguyên ảnh. Làm: figflow.py plan %s --cfg %s, điền cat, rồi chạy lại onepass' % (v2, cd))
    # 5. giao — [31l] kèm cfg/ của lượt (bỏ nhap/, ảnh, __pycache__) + CHECKLIST hình đã duyệt
    if (v2 / 'cfg').exists(): shutil.rmtree(v2 / 'cfg')
    shutil.copytree(cd, v2 / 'cfg', ignore=shutil.ignore_patterns('nhap', '__pycache__', '*.png', '*.pdf', 'DAU_GOI.json'))
    ck = v2 / 'QA' / 'figflow' / 'CHECKLIST.yaml'
    if ck.exists(): shutil.copy(ck, v2 / 'cfg' / 'CHECKLIST_duyet.yaml')
    for y in (v2 / 'cfg').glob('*.yaml'):          # image_dir tương đối tới gói: chuyển lại từ chính gói
        t = y.read_text(encoding='utf-8')
        if re.search(r'(?m)^image_dir:', t): y.write_text(re.sub(r'(?m)^image_dir:.*$', 'image_dir: ../media/fig', t), encoding='utf-8')
    o = run([sys.executable, T / 'pack.py', v2, '--dau']); js = json.loads(o[o.index('{'):])
    print('5. pack:', {k: js.get(k) for k in ('records', 'pages', 'compile_errors', 'ok', 'zip_kb')}, js.get('warnings'), '| hienthi:', js.get('hien_thi'))
    o_lc = run([sys.executable, T / 'logcheck.py', v2], must=False)   # [18b] SKILL mục 12 bắt buộc logcheck 0 lỗi -> máy tự chạy
    lc = len([l for l in o_lc.split('\n') if l.startswith('LOI')])
    if not re.search(r'(?m)^logcheck: \d+ loi', o_lc): lc = max(lc, 1); print('   LOGCHECK không chạy được -> chưa được giao:', o_lc.strip()[-200:].replace('\n', ' ¶ '))   # [22a-12]
    print('5a. logcheck:', (o_lc.strip().split('\n') or [''])[-1])
    for l in [l for l in o_lc.split('\n') if l.startswith('LOI')][:6]: print('   LOGCHECK', l[4:].strip()[:200])
    if lc: print('MODEL_CAN_LAM: sửa từng dòng LOGCHECK — Missing character: đổi ký tự Unicode thành lệnh LaTeX (luật ff.py); '
                 'Overfull \\hbox: ngắt công thức dài tại dấu quan hệ (=, ⇔, ⇒) bằng luật ff.py; Overfull \\vbox: dùng mdbkhung. Số dòng tính theo main_giao.tex')
    for g in js.get('gop_align') or []: print('   GỘP align* (người dùng duyệt):', ' ¶ '.join(x[:70] for x in g))   # [18a]
    tp = v2 / 'QA' / ('tables_%s.py' % a.code)   # [16j] PDF so sánh bảng: trích bảng mới nguyên văn từ main.tex của gói giao
    if tp.exists():
        import runpy; sys.path.insert(0, str(T))
        import tab_tex; tab_tex.compare_from_main(v2, runpy.run_path(str(tp))['TABLES']); print('5b. so sánh bảng: trích từ main.tex ->', v2 / 'QA' / 'BANG_GOC_VS_MOI.pdf')
    print('thời gian:', {k: round(v) for k, v in TG.items()})
    print('XONG ->', out / (name + '_V2.zip'))
    if (v2 / 'media' / 'fig').exists() and any((v2 / 'media' / 'fig').iterdir()):   # [14d] PDF duyệt hình gốc | mới, gửi kèm zip
        o_ = run([sys.executable, T / 'figflow.py', 'sosanh', v2, '--out', out / (name + '_so_sanh_hinh.pdf'), '--cfg', cd], must=False)
        print('\n'.join(l for l in o_.split('\n') if l.startswith(('sosanh', 'NHÃN XA'))))
        if MA.get('figflow sosanh'): lc += 1; print('   SO SÁNH HÌNH không xuất được PDF -> chưa được giao:', o_.strip()[-200:].replace('\n', ' ¶ '))   # [22a-12]
    o = run([sys.executable, T / 'review_draft.py', v2, '--cfg', cd, '--code', name], must=False)   # [31i] REVIEW nháp + TÓM TẮT
    print('\n'.join(l for l in o.split('\n') if l.startswith(('TÓM TẮT', 'REVIEW nháp'))))
    try:   # [14c] sổ miễn: mọi cửa kiểm bị miễn trong CFG của gói (1 dòng; báo cáo cuối chép nguyên dòng này)
        import so_mien; print(so_mien.dong(cd))
    except Exception as e: print(f'SỔ MIỄN: không đếm được ({e})')
    try:
        _cho = json.loads((v2 / 'QA' / 'source_fixes.json').read_text(encoding='utf-8')).get('nhom2_cho_duyet', [])
    except Exception:
        _cho = []
    if _cho:   # [06k] bản sửa A đã soạn sẵn: người dùng trả lời "chọn A" -> một lệnh
        print('KHI NGƯỜI DÙNG CHỌN A (%d mục soạn sẵn: %s): %s --chon-a   (chọn một phần: --chon-a %s)'
              % (len(_cho), ', '.join('%s→%s' % (n2, c) for n2, c, _ in _cho), BASE, ','.join(dict.fromkeys(n2 for n2, _, _ in _cho if n2))))
    import re as _re
    _m = _re.search(r'· (\d+) lint cần xem', o)
    if _m and int(_m.group(1)):   # [06j] lint máy phát hiện: việc bắt buộc trước khi giao (model yếu hay bỏ sót)
        print('MODEL_CAN_LAM: %s lint cần xem (mục "Máy phát hiện" của %s/QA/REVIEW_DRAFT.md): mỗi dòng -> lỗi thật: mkfix.py (A#) hoặc luật ff.py '
              '(trình bày); máy báo nhầm: thêm vào CFG/bo_qua.yaml dòng `"<chuỗi con trong `…` của dòng đó>": "lý do"`. Chạy lại đến khi TÓM TẮT báo 0 lint.' % (_m.group(1), v2))
    ma, dong = ma_thoat(next((l for l in o.split('\n') if l.startswith('CON_VIEC:')), ''), v2, lc)
    print('\n'.join(dong))
    if ma: sys.exit(ma)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
