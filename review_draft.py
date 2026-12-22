#!/usr/bin/env python3
"""review_draft.py — [31i] sinh BẢN NHÁP REVIEW_<mã>_TOAN_HOC.md từ dữ liệu máy (SKILL mục 1 bước 5).

Dùng:  python3 review_draft.py OUT/<tên>_V2 --cfg CFG [--code 4_4]      (onepass tự gọi cuối lượt)
Ghi:   OUT/<tên>_V2/QA/REVIEW_DRAFT.md và in dòng `TÓM TẮT:` (dán thẳng vào câu trả lời).
Máy điền: số câu theo loại, số công thức, số trang; nhóm 2 (SOURCE_ISSUES của db.py); danh sách A# (desc của fixes.yaml/spec.yaml);
câu không lời giải (no_solution_expected), đáp án suy ra (answer_inferred), cờ lạ; kết quả oxyz_check; dòng hình (figflow report);
nhãn nổi đã bỏ (floating_label_dropped).
Model chỉ: viết phương án A/B cho nhóm 2 (nếu máy chưa có), ghi chú toán học mà máy không biết, rồi project_write.
"""
import argparse, collections, json, pathlib, re, subprocess, sys

T = pathlib.Path(__file__).resolve().parent
KIND = {'TN': 'TN', 'DS': 'Đúng/Sai', 'TLN': 'TLN', 'TL': 'tự luận', 'VD': 'ví dụ', 'B': 'bài', 'C': 'câu'}
SKIP_FLAGS = {'format_fix_applied', 'source_fix_applied', 'figures_redrawn', 'table_redrawn', ''}


def load_db(cfg):
    ns = {'__file__': str(cfg / 'db.py'), '__name__': 'db'}   # [02i] db.py dùng __file__ (sys.path cfg) -> exec không được lỗi nuốt
    try:
        exec(compile((cfg / 'db.py').read_text(encoding='utf-8'), 'db.py', 'exec'), ns)
    except FileNotFoundError: pass
    except Exception as e:   # [10c] trước: nuốt im lặng -> REVIEW thiếu SOURCE_ISSUES/ANSWERS mà không ai biết
        print(f'CẢNH BÁO review_draft: không đọc được CFG/db.py ({type(e).__name__}: {str(e)[:150]}) — mục nhóm 2/đáp án trong REVIEW_DRAFT có thể thiếu')
    return ns


def fixes(cfg):
    import yaml
    for n in ('spec.yaml', 'fixes.yaml'):
        p = cfg / n
        if p.exists():
            d = yaml.safe_load(p.read_text(encoding='utf-8')) or {}
            return [(x.get('code'), (x.get('desc') or '').strip()) for x in (d.get('fixes') or []) + (d.get('regex') or []) if x.get('code')]
    return []


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('pkg'); ap.add_argument('--cfg', required=True); ap.add_argument('--code')
    a = ap.parse_args()
    pkg, cfg = pathlib.Path(a.pkg).resolve(), pathlib.Path(a.cfg).resolve()
    code = a.code or pkg.name.replace('_V2', '')
    recs = json.loads((pkg / 'records.json').read_text(encoding='utf-8')) if (pkg / 'records.json').exists() else []
    ex = [r for r in recs if r.get('kind') == 'ex']
    kinds = collections.Counter(re.match(r'[A-Z_]+?(?=\d|$)', r['id'].split('.')[-1]).group(0) for r in ex)
    cr = json.loads((pkg / 'QA' / 'check_report.json').read_text(encoding='utf-8')) if (pkg / 'QA' / 'check_report.json').exists() else {}
    pages = '?'
    if (pkg / 'main.pdf').exists():
        o = subprocess.run(['pdfinfo', str(pkg / 'main.pdf')], capture_output=True, text=True).stdout
        m = re.search(r'Pages:\s+(\d+)', o); pages = m.group(1) if m else '?'
    db = load_db(cfg); issues = db.get('SOURCE_ISSUES') or {}
    nse = db.get('no_solution_expected')
    fx = fixes(cfg)
    src = db.get('SOURCE_FILE', '?')
    L = [f'# REVIEW — {code} · NHÁP máy sinh (review_draft.py)', '',
         f'Nguồn: {src} · {len(ex)} câu (' + ' · '.join(f'{KIND.get(k, k)} {n}' for k, n in kinds.items()) + ')'
         + f" · {cr.get('inline_math_output', '?')} công thức · {pages} trang.", '']
    L += ['## Nhóm 2 — chờ quyết', '']
    sfj = pkg / 'QA' / 'source_fixes.json'
    sf = json.loads(sfj.read_text(encoding='utf-8')) if sfj.exists() else {}
    dachon = set(sf.get('nhom2_da_chon', [])); cho = sf.get('nhom2_cho_duyet', [])
    issues = {k: v for k, v in issues.items() if k not in dachon and k.split('.')[-1] not in dachon}   # [06k] đã chọn A -> không còn chờ
    if issues:
        L += ['| Câu | Vấn đề | A (đề xuất) | B |', '|---|---|---|---|']
        lab = {r['id']: r['source_label'] for r in ex}
        for rid, txt in issues.items():
            prob, _, prop = str(txt).partition('Đề xuất:')
            ss = [c for n2, c, _ in cho if n2 and n2 in (rid, rid.split('.')[-1])]
            prop = (prop.strip() or 'TODO') + (f" · **soạn sẵn {', '.join(ss)}** (chọn A: `onepass … --chon-a`)" if ss else ' · CHƯA soạn sẵn bản sửa A (thêm `cho_duyet: true`)')
            L.append(f"| {lab.get(rid, rid)} ({rid.split('.')[-1]}) | {prob.strip()} | {prop} | giữ nguyên nguồn |")
    else:
        L.append('Không có.')
    L += ['', '## Nhóm 1 — đã tự sửa (A#), kết luận không đổi', '']
    L += [f'- {c}: {d}' for c, d in fx] or ['Không có.']
    notes = []
    for r in ex:
        tag = r['id'].split('.')[-1]; fl = [f for f in (r.get('qa_flags') or '').split(',') if f not in SKIP_FLAGS]
        if nse and nse(r['id']):
            notes.append(f"- {r['source_label']} ({tag}): nguồn KHÔNG có lời giải (đáp án {r.get('answer') or '—'}) → giữ nguyên (`no_solution_expected`).")
        elif fl:
            notes.append(f"- {r['source_label']} ({tag}): cờ {', '.join(fl)}" + (f" (đáp án {r.get('answer')})" if r.get('answer') else ''))
    eq = pkg / 'QA' / 'equations.csv'
    if eq.exists():
        fl_n = eq.read_text(encoding='utf-8', errors='replace').count('floating_label_dropped')
        if fl_n: notes.append(f'- {fl_n} nhãn MathType nổi trên ảnh đã bỏ khỏi chữ (`floating_label_dropped`; nhãn có trong hình vẽ lại).')
    ox = pkg / 'QA' / 'OXYZ_CHECK.md'
    if not ox.exists() and (pkg.parent / (pkg.name.replace('_V2', '_V1')) / 'QA' / 'OXYZ_CHECK.md').exists():
        ox = pkg.parent / (pkg.name.replace('_V2', '_V1')) / 'QA' / 'OXYZ_CHECK.md'
    oxs = ''
    if ox.exists():
        m = re.search(r'Tổng: .*', ox.read_text(encoding='utf-8')); oxs = m.group(0) if m else ''
        notes.append(f'- oxyz_check (sau sửa nguồn): {oxs}')
    L += ['', '## Ghi chú nguồn (không sửa)', ''] + (notes or ['Không có.'])
    # [06j] lint máy phát hiện: model PHẢI xem từng dòng (sửa nhóm 1 bằng mkfix, hoặc ghi lý do bỏ qua)
    cl = pkg / 'QA' / 'compact_log.json'
    lt = json.loads(cl.read_text(encoding='utf-8')).get('lint', []) if cl.exists() else []
    lab = {r['id']: r.get('source_label', r['id']) for r in ex}
    bq = {}
    if (cfg / 'bo_qua.yaml').exists():
        import yaml; bq = yaml.safe_load((cfg / 'bo_qua.yaml').read_text(encoding='utf-8')) or {}
    must = [x for x in lt if x['ma'] in ('lint_text_in_math', 'lint_int_no_d', 'lint_word_linebreak')]
    da_xem = [(x, next(v for k, v in bq.items() if k in x['doan'])) for x in must if any(k in x['doan'] for k in bq)]
    must = [x for x in must if not any(k in x['doan'] for k in bq)]
    ej = pkg / 'QA' / 'eq_check.json'
    eq = json.loads(ej.read_text(encoding='utf-8')) if ej.exists() else {}
    rev = {v.replace('~', ' ').rstrip('.:'): k for k, v in lab.items()}
    def _ma(r):   # [22a-12] nhãn "Câu 1" lặp ở nhiều mục -> chọn câu cùng nhãn có chứa đẳng thức đó; không tìm thấy -> theo nhãn như cũ
        import eqcheck as _E
        ch = lambda t: re.sub(r'\\DOT|\\text\{\.\}|[\s~]', '', _E.clean(str(t)))
        a, b = ch(r['trai'])[-25:], ch(r['phai'])[:25]
        cung = [i for i, v in lab.items() if v.replace('~', ' ').rstrip('.:') == r['id']]
        co = [x['id'] for x in ex if x['id'] in cung and a in ch(x.get('solution_tex')) and b in ch(x.get('solution_tex'))]
        return co or ([rev[r['id']]] if len(cung) == 1 else [r['id']])
    for r in eq.get('khac', []): r['ma_cau'] = _ma(r)
    n2 = {id(r) for r in eq.get('khac', []) if all(i in issues or i.split('.')[-1] in issues for i in r['ma_cau'])}
    da_xem += [({'ma': 'eqcheck_KHAC', 'doan': f"{', '.join(i.split('.')[-1] for i in r['ma_cau'])}: {r['trai']} = {r['phai']}"}, 'đã ghi nhóm 2 (SOURCE_ISSUES), chờ người dùng chọn')
               for r in eq.get('khac', []) if id(r) in n2]
    must += [{'id': r['id'], 'ma': 'eqcheck_KHAC', 'doan': f"dòng {r['dong']} (V1/main.tex): {r['trai']} = {r['phai']} → {r['gia_tri_trai']} ≠ {r['gia_tri_phai']}"}
             for r in eq.get('khac', []) if id(r) not in n2]
    # [22a-12] máy kiểm không ra kết quả -> chặn; đẳng thức tọa độ KHÁC -> lint như eqcheck (trước: chỉ ghi ở TÓM TẮT, vẫn giao được)
    if 'khac' not in eq: must.append({'id': 'MÁY', 'ma': 'kiem_hong', 'doan': 'eqcheck không ra kết quả (thiếu QA/eq_check.json) — chạy lại onepass, còn thì chạy riêng eqcheck.py xem lỗi'})
    if not oxs: must.append({'id': 'MÁY', 'ma': 'kiem_hong', 'doan': 'oxyz_check không ra kết quả (thiếu QA/OXYZ_CHECK.md) — chạy lại onepass, còn thì chạy riêng oxyz_check.py xem lỗi'})
    else:
        cau = ''
        for l in ox.read_text(encoding='utf-8').split('\n'):
            if l.startswith('## '): cau = (re.search(r'\((\w+), dòng', l) or [0, l[3:]])[1]
            elif l.startswith('- KHÁC:'):
                nh2 = any(k.split('.')[-1] == cau for k in issues)
                (da_xem if nh2 else must).append(({'ma': 'oxyz_KHAC', 'doan': f'{cau}: {l[8:]}'}, 'đã ghi nhóm 2 (SOURCE_ISSUES), chờ người dùng chọn') if nh2
                                                 else {'id': cau, 'ma': 'oxyz_KHAC', 'doan': l[8:].strip()})
    # [22d] pacheck: so phương án A–D với kết quả lời giải — BẮT BUỘC về 0 (hoặc đã ghi nhóm 2 / bo_qua) trước khi giao
    try:
        import pacheck as _PA; _pa = _PA.main(pkg, cfg / 'bo_qua.yaml')
    except Exception as _e:
        _pa = []; must.append({'id': 'MÁY', 'ma': 'kiem_hong', 'doan': f'pacheck không chạy được: {_e}'})   # [22a-12] máy kiểm hỏng = chưa kiểm, không giao
    for x in _pa:
        if x['id'].split('.')[-1] in issues or x['id'] in issues: da_xem.append(({'ma': 'pacheck_KHAC', 'doan': x['nhan']}, 'đã ghi nhóm 2 (SOURCE_ISSUES), chờ người dùng chọn'))
        else: must.append({'id': x['id'], 'ma': 'pacheck_KHAC', 'doan': x['ghi_chu']})
    o = ''
    if (cfg / 'figplan.yaml').exists():
        _r = subprocess.run([sys.executable, str(T / 'figflow.py'), 'report', str(pkg), '--cfg', str(cfg)], capture_output=True, text=True); o = _r.stdout
        if _r.returncode: must.append({'id': 'MÁY', 'ma': 'kiem_hong', 'doan': 'figflow report không chạy được: ' + (_r.stdout + _r.stderr).strip()[-120:].replace('\n', ' ')})   # [22a-12]
    mat = collections.Counter(x['id'].split('.')[-1] for x in lt if x['ma'] == 'lint_math_as_text')
    fm = pkg / 'QA' / 'FORMAT_FIXES.md'
    amb = [l for l in fm.read_text(encoding='utf-8').splitlines() if '| dot_ambiguous |' in l] if fm.exists() else []
    mt = (pkg / 'main.tex').read_text(encoding='utf-8') if (pkg / 'main.tex').exists() else ''
    amb = [l for l in amb if any(t in mt for t in re.findall(r'\d\\text\{\.\}\d+', l))]   # đã xử lý sau (ff.py / A#) -> bỏ
    da_xem += [({'ma': 'dot_ambiguous', 'doan': l.split('|')[3].strip()}, next(v for k, v in bq.items() if k in l)) for l in amb if any(k in l for k in bq)]
    amb = [l for l in amb if not any(k in l for k in bq)]   # [10a] báo nhầm khai được bằng bo_qua.yaml như lint khác (trước: không cách nào về 0)
    L += ['', f'## Máy phát hiện — CẦN XEM ({len(must)} lint, {len(amb)} dot_ambiguous)', '']
    L += [f"- {lab.get(x['id'], x['id'])}" + (f" ({x['id'].split('.')[-1]})" if '.' in x['id'] else '') + f" · {x['ma']}: `{x['doan']}`" for x in must]
    L += [f"- (đã xem, báo nhầm) {x['ma']}: `{x['doan'][:60]}` — {why}" for x, why in da_xem]
    if eq: L.append(f"- eqcheck: {eq.get('khop', 0)} cặp bằng nhau tính lại KHỚP" + (f", {eq.get('bo_qua')} bỏ qua (bo_qua.yaml)" if eq.get('bo_qua') else ''))
    L += [f"- dot_ambiguous dòng {l.split('|')[1].strip()} (QA/main_formatfix.tex): {l.split('|')[3].strip()} → nhân thì thêm luật ff.py `\\cdot`, thập phân thì A# `{{,}}`" for l in amb]
    _tdc = [x for x in lt if x['ma'] == 'lint_thieu_dau_cau']   # [23c] chỉ báo: hết đoạn không dấu câu, đoạn sau viết hoa
    if _tdc: L.append('- lint_thieu_dau_cau (cuối đoạn thiếu dấu chấm, thường vô hại; muốn thêm dấu -> mkfix): ' + ', '.join(f"{x['id'].split('.')[-1]}: `{x['doan']}`" for x in _tdc[:8]))
    if mat: L.append('- lint_math_as_text (số ngoài công thức, thường vô hại): ' + ', '.join(f'{k}×{n}' for k, n in sorted(mat.items())))
    if not (must or amb or mat or eq): L.append('Không có.')
    figl = [l for l in o.split('\n') if l.startswith('- FIG')]
    L += ['', f'## Hình ({len(figl)})', ''] + (figl or ['Không có hình vẽ lại.'])
    L += ['', '<!-- model: bổ sung phương án A/B còn TODO, ghi chú toán học máy không biết; rồi project_write claude/REVIEW_<mã>_TOAN_HOC.md -->']
    out = pkg / 'QA' / 'REVIEW_DRAFT.md'; out.write_text('\n'.join(L) + '\n', encoding='utf-8')
    nqa = sum(1 for l in figl if 'QA:' in l)
    # [10a] hình để ảnh (11 fallback imgprint) mà người dùng chưa đồng ý giữ -> việc của NGƯỜI DÙNG (nhóm 2 hình)
    try:
        import yaml as _y; _pl = _y.safe_load((cfg / 'figplan.yaml').read_text(encoding='utf-8')) or {} if (cfg / 'figplan.yaml').exists() else {}
    except Exception: _pl = {}
    anh = sorted(f for f, v in _pl.items() if isinstance(v, dict) and str(v.get('cat')) == '11' and v.get('fallback') == 'imgprint' and not v.get('nguoi_dung_giu_anh'))
    npa = sum(1 for x in must if x['ma'] == 'pacheck_KHAC')
    nkg = sum(1 for l in figl if 'KHÁC GỐC' in l)   # [23d] cảnh báo KHÁC GỐC không chặn -> hiện trên dòng TÓM TẮT để khỏi bị lọc mất khi đọc log
    print(f"TÓM TẮT: {len(ex)} câu · {cr.get('inline_math_output', '?')} công thức · {pages} trang · {len(fx)} sửa A# · "
          f"{len(issues)} mục nhóm 2 chờ quyết · {len(must) + len(amb)} lint cần xem" + (f' (gồm {npa} phương án KHÁC)' if npa else '') + f" · {len(figl)} hình ({nqa} có QA"
          + (f', {nkg} KHÁC GỐC cần xem' if nkg else '') + (f", {len(anh)} ĐỂ ẢNH chờ người dùng: {','.join(anh)}" if anh else '') + ")" + (f' · oxyz: {oxs}' if oxs else ''))
    print(f'CON_VIEC: lint={len(must) + len(amb)} pa={npa} nhom2={len(issues)} anh={len(anh)}')   # [10a] onepass đọc dòng này để chọn mã thoát 0/2/3
    print('REVIEW nháp ->', out)


if __name__ == '__main__': main()
