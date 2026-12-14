#!/usr/bin/env python3
"""fix-source (V3.1 + 2026-10-19 opt): ap dung cac sua noi dung nguoi dung DA DUYET, co log.

Dung: python3 fix_source.py SPEC.(yaml|py) GOI/ [--dry-run] [--build]
  --dry-run : chi kiem tra spec (moi muc khop dung so lan?), in bang, KHONG ghi gi.
  --build   : sau khi sua -> pack.build(make_zip=False, clean=False): lint + bien dich (khong zip, khong don main.tex).
Kiem tra truoc khi sua: MOI muc sai deu duoc bao cung luc (khong dung o muc dau), kem dong khop / dong gan giong nhat.

SPEC.yaml (khuyen dung — khong phai thoat dau ' va \\ nhu trong Python):
    fixes:
      - code: A1
        desc: "Ví dụ 7, tr.6: D cách B → cách C"
        old: 'điểm~D~cách~B~một'
        new: 'điểm~D~cách~C~một'
      - code: A5a
        desc: "Bài 3: h(t) → h'(t) (2 chỗ)"
        count: 2                       # so lan khop mong doi (mac dinh 1)
        old: |-
          \\(h\\left( t \\right)=-0\\text{,}03t^{2}
        new: |-
          \\(h'\\left( t \\right)=-0\\text{,}03t^{2}
    regex:                              # re.sub; count mac dinh 1, null = >= 1
      - {code: R1, desc: "...", pattern: '...', repl: '...', count: 2}
    redraw: redraw_5B.py                # module (cung thu muc spec) dinh nghia FIGS = {FIGnnn: (mo ta, TikZ)}
    figure_corrections:                 # hinh ve lai CO sua so lieu so voi goc (-> cau do gan source_fix_applied)
      FIG003: "A2: giá trị nhỏ nhất 1 + √7/8"
    fig_allow:                          # muc LOI trong FIG_CHECK.md duoc nguoi dung chap nhan (ghi ly do)
      FIG005: "nhãn 40 đặt trên trục như hình gốc"
SPEC.py (cu, van dung duoc): FIXES = [(ma, mo ta, cu, moi[, so_lan])], REGEX = [(ma, mo ta, pattern, thay[, so_lan])],
    BBT/FIGS = {FIGnnn: (mo ta, TikZ)}, FIG_CORRECTIONS = {...}, FIG_ALLOW = {...}.
Ket qua: main.tex (fix-source), QA/main_formatfix.tex (ban truoc khi sua), QA/SOURCE_FIXES.md, QA/source_fixes.json,
    QA/FIG_CHECK.md (kiem tra hinh ve lai: de nhan + so lieu), QA/GOC_VS_VELAI.pdf (hinh goc | hinh ve lai), spec + module ve lai chep vao QA/.
"""
import difflib, importlib.util, json, pathlib, re, shutil, subprocess, sys, tempfile

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))


def _set_label_preamble(main_tex):
    """Do nhan bang dung font cua main.tex."""
    try:
        import labelsize
        keep = re.compile(r'^\\(documentclass|usepackage(\[[^\]]*\])?\{(fontspec|amsmath|amssymb|unicode-math|mathptmx|newtxmath|newtxtext)|setmainfont|setmathfont|IfFontExistsTF)')
        lines = [l for l in main_tex.split('\\begin{document}')[0].split('\n') if keep.match(l)]
        if lines and lines[0].startswith('\\documentclass'):
            if not any('amsmath' in l for l in lines): lines.append(r'\usepackage{amsmath,amssymb}')
            labelsize.PREAMBLE = '\n'.join(lines)
    except Exception:
        pass


def load_spec(spec_path):
    """-> dict(fixes=[(code, desc, old, new, count)], regex=[(code, desc, pat, rep, count)], figs={}, corr={}, allow={}, local_files=[])"""
    sp_ = pathlib.Path(spec_path).resolve(); sys.path.insert(0, str(sp_.parent))
    before = set(sys.modules)
    if sp_.suffix in ('.yaml', '.yml'):
        import yaml
        d = yaml.safe_load(sp_.read_text(encoding='utf-8')) or {}
        # [06k] muc nhom 2 soan san: `nhom2: VD12` + `cho_duyet: true` -> KHONG ap dung, chi kiem khop (preflight);
        #   nguoi dung chon A -> `onepass --chon-a` xoa dong cho_duyet -> ap dung, SOURCE_ISSUES cua cau do tu bo.
        pend = lambda x: bool(x.get('cho_duyet'))
        F = lambda f: (f['code'], f.get('desc', ''), f['old'], f.get('new', '') or '', f.get('count', 1))
        R = lambda r: (r['code'], r.get('desc', ''), r['pattern'], r.get('repl', ''), r.get('count', 1))
        allf, allr = d.get('fixes', []) or [], d.get('regex', []) or []
        fixes = [F(f) for f in allf if not pend(f)]; regex = [R(r) for r in allr if not pend(r)]
        fixes_cho = [F(f) for f in allf if pend(f)]; regex_cho = [R(r) for r in allr if pend(r)]
        cho = [(x.get('nhom2', ''), x['code'], x.get('desc', '')) for x in allf + allr if pend(x)]
        chon = {x['nhom2'] for x in allf + allr if x.get('nhom2') and not pend(x)}
        figs, local, figs_a = {}, [], {}
        if d.get('redraw'):
            mp = sp_.parent / d['redraw']; local.append(mp)
            s = importlib.util.spec_from_file_location(mp.stem, mp); m = importlib.util.module_from_spec(s)
            sys.modules[mp.stem] = m; s.loader.exec_module(m)
            figs = dict(getattr(m, 'FIGS', None) or getattr(m, 'BBT', {}))
            figs_a = getattr(m, 'FIGS_A', {}) or {}
        corr = dict(d.get('figure_corrections') or {}); allow = dict(d.get('fig_allow') or {})
        for fid, v in (d.get('fig_a') or {}).items():   # hinh ban A: redraw.py FIGS_A[fid]
            if fid not in figs_a: raise SystemExit(f'fig_a: {fid} chưa có trong FIGS_A của {d.get("redraw")}')
            if pend(v):
                cho.append((v.get('nhom2', ''), fid, v.get('desc', '')))
                allow.setdefault(fid, f"giữ như gốc, chờ người dùng chọn (nhóm 2 {v.get('nhom2', '')})")
            else:
                figs[fid] = figs_a[fid]; corr[fid] = v.get('desc', '')
                if v.get('nhom2'): chon.add(v['nhom2'])
        res = dict(fixes=fixes, regex=regex, figs=figs, corr=corr, allow=allow, local=local,
                   fixes_cho=fixes_cho, regex_cho=regex_cho, cho=cho, chon=sorted(chon))
    else:
        s = importlib.util.spec_from_file_location('spec', sp_); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        fixes = [tuple(f) + ((1,) if len(f) == 4 else ()) for f in getattr(m, 'FIXES', [])]
        regex = [tuple(r) + ((1,) if len(r) == 4 else ()) for r in getattr(m, 'REGEX', [])]
        figs = getattr(m, 'FIGS', None) or getattr(m, 'BBT', {})
        res = dict(fixes=fixes, regex=regex, figs=figs, corr=getattr(m, 'FIG_CORRECTIONS', {}), allow=getattr(m, 'FIG_ALLOW', {}), local=[])
    for name in set(sys.modules) - before:   # module cuc bo spec da import (vd. redraw_5B.py) -> chep kem vao QA/
        f = getattr(sys.modules[name], '__file__', None)
        if f and pathlib.Path(f).resolve().parent == sp_.parent and pathlib.Path(f).resolve() != sp_:
            res['local'].append(pathlib.Path(f).resolve())
    res['local'] = sorted(set(res['local']))
    return res


def _where(s, old):
    """dong khop / dong gan giong nhat (goi y khi khop sai)."""
    lines = s.split('\n'); key = old.split('\n')[0]
    hits = [i + 1 for i, l in enumerate(lines) if key and key in l]
    if hits: return 'khớp ở dòng ' + ', '.join(map(str, hits[:8]))
    best = max(((difflib.SequenceMatcher(None, key[:200], l[:400]).find_longest_match(0, min(len(key), 200), 0, min(len(l), 400)).size, i) for i, l in enumerate(lines)), default=(0, 0))
    if best[0] >= 8:
        l = lines[best[1]]; m = difflib.SequenceMatcher(None, key, l).find_longest_match(0, len(key), 0, len(l))
        return f'gần giống nhất: dòng {best[1] + 1}: …{l[max(0, m.b - 30):m.b + m.size + 50]}…'
    return 'không thấy dòng nào gần giống'


def preflight(base, spec):
    """Chay thu tung muc theo thu tu; tra ve (rows, loi). rows: (ma, loai, can, khop, ghi chu)."""
    s, rows, bad = base, [], 0
    for code, desc, old, new, want in spec['fixes']:
        n = s.count(old); good = (n == want) if want is not None else n >= 1
        rows.append((code, 'thay chuỗi', want, n, '' if good else _where(s, old)))
        if good: s = s.replace(old, new)
        else: bad += 1
    for code, desc, pat, rep, want in spec['regex']:
        try:
            s2, n = re.subn(pat, rep, s)
        except re.error as e:
            rows.append((code, 'regex', want, 0, f'regex lỗi: {e}')); bad += 1; continue
        good = (n == want) if want is not None else n >= 1
        rows.append((code, 'regex', want, n, '' if good else 'pattern khớp sai số lần'))
        if good: s = s2
        else: bad += 1
    t = s   # [06k] muc cho duyet: chi thu khop tren ban sau cac muc da ap dung (sai -> phai sua ngay, de --chon-a chay duoc)
    for code, desc, old, new, want in spec.get('fixes_cho', []):
        n = t.count(old); good = (n == want) if want is not None else n >= 1
        rows.append((code, 'chờ duyệt', want, n, '' if good else _where(t, old)))
        if good: t = t.replace(old, new)
        else: bad += 1
    for code, desc, pat, rep, want in spec.get('regex_cho', []):
        try: t2, n = re.subn(pat, rep, t)
        except re.error as e: rows.append((code, 'chờ duyệt', want, 0, f'regex lỗi: {e}')); bad += 1; continue
        good = (n == want) if want is not None else n >= 1
        rows.append((code, 'chờ duyệt (regex)', want, n, '' if good else 'pattern khớp sai số lần'))
        if good: t = t2
        else: bad += 1
    for fid in spec['figs']:
        m = re.search(r'\\includegraphics\[[^\]]*\]\{media/fig/%s\.(?:png|jpe?g)\}' % fid, s)
        rows.append((fid, 'vẽ lại', 1, 1 if m else 0, '' if m else 'không thấy \\includegraphics của hình này'))
        if not m: bad += 1
    return rows, bad


def fig_report(pkg, spec):
    """QA/FIG_CHECK.md tu .issues cua tung hinh ve lai. Tra ve so muc LOI chua duoc cho phep."""
    out = ['# FIG_CHECK — kiểm tra tự động hình vẽ lại', '',
           'Máy kiểm tra: chữ đè nhau / đè đường cong / tràn ô (đo kích thước thật bằng XeLaTeX) và số liệu theo hàm số '
           '(dấu đạo hàm, giá trị, giới hạn, chiều mũi tên, điểm trên đồ thị, nhãn trục, tiệm cận).',
           'LỖI chặn đóng gói (`pack.py`) trừ khi ghi lý do trong `fig_allow` của spec. Vẫn cần xem nhanh `QA/GOC_VS_VELAI.pdf`.', '',
           '| Hình | Mức | Mã | Nội dung |', '|---|---|---|---|']
    nerr, unchecked = 0, []
    for fid, (desc, tex) in sorted(spec['figs'].items()):
        iss = getattr(tex, 'issues', None)
        if iss is None: unchecked.append(fid); continue
        for i in iss:
            lv = i['level']
            if lv == 'LỖI' and fid in spec['allow']: lv = 'CHO PHÉP'
            if lv == 'LỖI': nerr += 1
            msg = (i['msg'] + (' — lý do: ' + str(spec['allow'][fid]) if lv == 'CHO PHÉP' else '')).replace('|', '\\|')
            out.append('| %s | %s | `%s` | %s |' % (fid, lv, i['code'], msg))
    ok = [f for f, (d, t) in sorted(spec['figs'].items()) if getattr(t, 'issues', None) == []]
    out += ['', f'Không có ghi chú: {", ".join(ok) or "—"}.']
    if unchecked: out.append(f'Không có kiểm tra tự động (chuỗi TikZ/tabular viết tay): {", ".join(unchecked)} — tự đối chiếu với hình gốc.')
    out.append(f'\n**Tổng: {nerr} LỖI chưa xử lý.**')
    (pkg / 'QA' / 'FIG_CHECK.md').write_text('\n'.join(out) + '\n', encoding='utf-8')
    return nerr


def compare_pdf(pkg, spec, main_tex):
    """QA/GOC_VS_VELAI.pdf: moi hinh ve lai mot hang, trai = anh goc, phai = ban ve lai, duoi = cac muc kiem tra."""
    pre = main_tex.split('\\begin{document}')[0]
    pre = re.sub(r'^\\usepackage\{(?:lib/)?mathdb\}\s*$', '', pre, flags=re.M)
    if '\\usepackage{tikz}' not in pre: pre += '\n\\usepackage{tikz}\\usetikzlibrary{arrows.meta,calc}\n'
    if 'xcolor' not in pre: pre += '\\usepackage{xcolor}\n'
    body = ['\\begin{document}', '\\section*{Hình gốc (trái) — hình vẽ lại (phải)}']
    for fid, (desc, tex) in sorted(spec['figs'].items()):
        notes = [i for i in (getattr(tex, 'issues', None) or []) if i['level'] in ('LỖI', 'CẢNH BÁO')]
        esc = lambda t: re.sub(r'([_%#&])', r'\\\1', t)
        nt = ''.join('\\\\{\\footnotesize\\color{%s}%s: %s}' % ('red' if i['level'] == 'LỖI' else 'orange!80!black', i['level'], esc(i['msg'])) for i in notes)
        body.append('\\noindent\\begin{minipage}{\\linewidth}\\textbf{%s} — %s%s\\par\\smallskip\\noindent'
                    '\\begin{minipage}[t]{0.42\\linewidth}\\vspace{0pt}\\includegraphics[width=\\linewidth,height=7cm,keepaspectratio]{media/fig/%s.png}\\end{minipage}\\hfill'
                    '\\begin{minipage}[t]{0.55\\linewidth}\\vspace{0pt}\\centering\\resizebox{\\ifdim\\width>\\linewidth\\linewidth\\else\\width\\fi}{!}{%s}\\end{minipage}\\par\\medskip\\hrule\\end{minipage}\\par\\bigskip'
                    % (fid, esc(desc), nt, fid, tex))
    body.append('\\end{document}')
    tmp = pkg / '_goc_vs_velai.tex'
    tmp.write_text(pre + '\n'.join(body), encoding='utf-8')
    for _ in range(2):
        subprocess.run(['xelatex', '-interaction=nonstopmode', tmp.name], cwd=pkg, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pdf = pkg / '_goc_vs_velai.pdf'
    if pdf.exists(): shutil.move(pdf, pkg / 'QA' / 'GOC_VS_VELAI.pdf')
    for ext in ('tex', 'aux', 'log', 'out'): (pkg / f'_goc_vs_velai.{ext}').unlink(missing_ok=True)
    return (pkg / 'QA' / 'GOC_VS_VELAI.pdf').exists()


def sync_tools(pkg, names):
    """[V4 2026-10-23c] khong con chep tools/ vao goi (goi giao toi gian; tools tai rieng). Giu ham de tuong thich."""
    return


def run(spec_path, pkg, dry=False):
    pkg = pathlib.Path(pkg)
    base_p = pkg / 'QA/main_formatfix.tex'
    base = (base_p if base_p.exists() else pkg / 'main.tex').read_text(encoding='utf8')
    _set_label_preamble(base)
    spec = load_spec(spec_path)
    rows, bad = preflight(base, spec)
    if bad or dry:
        print('| mã | loại | cần | khớp | ghi chú |\n|---|---|---|---|---|')
        for r in rows:
            if dry or r[4]: print(f'| {r[0]} | {r[1]} | {r[2] if r[2] is not None else "≥1"} | {r[3]} | {r[4]} |')
        if bad: raise SystemExit(f'{bad} mục khớp sai — sửa spec rồi chạy lại (chưa ghi gì vào gói)')
        print(f'dry-run: {len(rows)} mục khớp đúng'); return 0
    if not base_p.exists(): shutil.copy(pkg / 'main.tex', base_p)
    s, log = base, []
    for code, desc, old, new, want in spec['fixes']:
        s = s.replace(old, new); log.append((code, desc, old, new))
    for code, desc, pat, rep, want in spec['regex']:
        s, n = re.subn(pat, rep, s); log.append((code, desc + (f' ({n} chỗ)' if n != 1 else ''), pat, rep))
    for fid, (desc, tikz) in spec['figs'].items():
        m = re.search(r'\\includegraphics\[[^\]]*\]\{media/fig/%s\.(?:png|jpe?g)\}' % fid, s)
        ls = s.rfind('\n', 0, m.start()) + 1   # [11T] metadata phai bat dau o cot 1 (SKILL muc 12)
        s = s[:ls] + '%[source_fix_applied: ' + fid + ']\n' + s[ls:m.start()] + str(tikz) + s[m.end():]
        log.append(('F' + fid[3:], desc + (' [sửa số liệu]' if fid in spec['corr'] else ''), m.group(0), 'TikZ (dựng lại; ảnh gốc giữ ở media/fig)'))
    if r'\usepackage{tikz}' not in s:
        s = s.replace(r'\usepackage{graphicx}', r'\usepackage{graphicx}' + '\n' + r'\usepackage{tikz}\usetikzlibrary{arrows.meta,calc}', 1)
    s = re.sub(r'%\[mode: [^\]]*\]', '%[mode: fix-source]', s, count=1)
    (pkg / 'main.tex').write_text(s, encoding='utf8')
    for f in [pathlib.Path(spec_path).resolve()] + spec['local']:
        dst = pkg / 'QA' / f.name
        if f != dst.resolve(): shutil.copy(f, dst)
    json.dump({'spec': pathlib.Path(spec_path).name, 'fixes': [r[0] for r in log],
               'figures': sorted(spec['figs']), 'figure_corrections': spec['corr'], 'fig_allow': spec['allow'],
               'nhom2_da_chon': spec.get('chon', []), 'nhom2_cho_duyet': spec.get('cho', [])},
              open(pkg / 'QA' / 'source_fixes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    esc = lambda t: (t if isinstance(t, str) else '(hàm thay thế)').strip().replace('|', '\\|').replace('\n', ' ')[:160]
    with open(pkg / 'QA/SOURCE_FIXES.md', 'w', encoding='utf8') as f:
        f.write('# SOURCE_FIXES — mode fix-source (người dùng duyệt)\n\nQA_FLAG: `source_fix_applied` · '
                f'{len(log)} chỗ · bản strict `QA/main_strict.tex`, bản format-fix `QA/main_formatfix.tex`, spec `QA/{pathlib.Path(spec_path).name}`.\n\n'
                '| mã | vị trí / nội dung | trước | sau |\n|---|---|---|---|\n')
        for c, d, a, b in log: f.write(f'| {c} | {esc(d)} | `{esc(a)}` | `{esc(b)}` |\n')
    rp = pkg / 'QA/REPORT.md'
    if rp.exists() and '## Chế độ fix-source' not in rp.read_text(encoding='utf8'):
        rp.write_text(rp.read_text(encoding='utf8') + f'\n## Chế độ fix-source\n`QA_FLAG: source_fix_applied` — {len(log)} chỗ sửa người dùng đã duyệt, chi tiết trong `QA/SOURCE_FIXES.md`. '
                      'Hình vẽ lại bằng TikZ (kiểm tra: `QA/FIG_CHECK.md`, đối chiếu: `QA/GOC_VS_VELAI.pdf`); ảnh gốc giữ trong `media/fig`.\n', encoding='utf8')
    sync_tools(pkg, ['fix_source.py', 'pack.py', 'graph_tikz.py', 'bbt_tikz.py', 'labelsize.py', 'verify_fig.py'])
    nerr = 0
    if spec['figs']:
        nerr = fig_report(pkg, spec)
        compare_pdf(pkg, spec, s)
    print(f'fixes: {len(log)} · hình vẽ lại: {len(spec["figs"])} · FIG_CHECK: {nerr} LỖI' + (' (xem QA/FIG_CHECK.md)' if nerr else ''))
    return len(log)


def build_zip(pkg):
    """Giu ten cu cho tuong thich: goi pack.build de lint + bien dich. [V4] KHONG zip, KHONG don main.tex
    (goi trung gian V1; chi buoc giao cuoi moi chay `pack.py GOI/`)."""
    import pack
    return pack.build(pkg, make_zip=False, clean=False)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    a = sys.argv[1:]
    pos = [x for x in a if not x.startswith('--')]
    if len(pos) < 2: print(__doc__); sys.exit(2)
    n = run(pos[0], pos[1], dry='--dry-run' in a)
    if '--build' in a and '--dry-run' not in a:
        r = build_zip(pos[1]); print(json.dumps(r, ensure_ascii=False, indent=1))
        sys.exit(0 if r['ok'] else 1)
