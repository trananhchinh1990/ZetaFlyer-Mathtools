#!/usr/bin/env python3
"""kiemthu.py — [31l] BỘ KIỂM THỬ CHUNG, 5 tầng (tầng 4: biên dịch thử mathdb.sty; tầng 5 [10c]: kịch bản model cấp thấp, kichban.py). Chạy sau MỖI lần vá công cụ (SKILL mục 0).

  Tầng 1  kiemthu/nho/   ca nhỏ: câu docx cắt nhỏ -> walk + format_fix; ca hàm (đáp án TLN, tiêu đề "Lời giải")   — ~0,1 s/ca
  Tầng 2  kiemthu/hinh/  ca hình: spec đã nắn + ảnh gốc -> geo_tikz build; ca `dung` (gói nhỏ -> dung.py goi_y/ve)  — 0,1–60 s/ca (nêm, mặt cầu nặng nhất)
  Tầng 3  hoiquy/        ca đầy đủ: MỖI LOẠI tài liệu 1 đề (de_thi, ly_thuyet, …) chạy onepass từ đầu tới cuối   — ~45 s/ca
[25g] Tầng 1, 2 chạy SONG SONG theo số lõi (`--jobs N`, mặc định = số lõi; `--jobs 1` tuần tự). Đo 25f, máy 2 lõi:
  tầng 1+2 tuần tự 327 s -> song song ~180 s; máy 8 lõi nhanh hơn nữa. Cache khớp hình (bo_dem.py) TẮT khi kiểm thử
  (MATHDB_KHOP_DEM=0) để luôn kiểm đường tính thật; `--dem` bật (chỉ khi lặp lại nhanh lúc đang vá, không dùng cho lần chốt).
Tầng 1, 2 không giới hạn số ca (máy bỏ ca trùng; mỗi đề chuyển xong góp thêm ca bằng `taomau.py tudong`).
[24b] Dữ liệu gọn: tầng 1 ảnh giữ chỗ, tầng 2 file trùng ở kiemthu/chung/ (`_chung.json`) — `taomau.py gon` trước khi đóng zip.

Dùng:  python3 kiemthu.py [--tang 1,2,3] [--ca TÊN,…] [--jobs N]   # mặc định cả 5 tầng
       python3 kiemthu.py --cap-nhat TÊN[,TÊN]                  # thay đổi CỐ Ý, người dùng đã duyệt: ghi lại chuẩn của ca đó
Mã thoát: 0 = mọi ca KHỚP · 1 = có ca KHÁC/LỖI (in diff ngắn + MODEL_CAN_LAM).
Loại tài liệu chưa có ca tầng 3 -> in rõ "chưa có ca đầy đủ" (không coi là đạt cho loại đó).
"""
import argparse, difflib, json, os, pathlib, re, shutil, subprocess, sys, tempfile

T = pathlib.Path(__file__).resolve().parent
K = T / 'kiemthu'
sys.path.insert(0, str(T))
LOAI = ['de_thi', 'ly_thuyet', 'bai_tap']


def _tln(v):
    import mathdb_convert as M
    return M.tln_answer(v)


def _sol(v):
    import mathdb_convert as M
    return bool(M.SOL_LINE.match(v))


def _dot(v):
    import format_fix; return format_fix.dot_mul(v)[0]
def _hinhdang(v):   # [25d] so hình dạng: lệch hướng / đảo vị trí / trong-ngoài viền
    import hinhdang, json; d = json.loads(v); c, l = hinhdang.chi_phi(d['moi'], d['goc'], d.get('vong_moi'), d.get('vong_goc'), None, None, {frozenset(x) for x in d.get('tren_net', [])})
    return f'{c:.4f} | ' + ' ; '.join(hinhdang.chu(x) for x in l)


def _gocsai(v):   # [25f] lý do "hình gốc vẽ không đúng" cho MỌI đường vẽ (khai tay thắng; KHÁC GỐC / HƯỚNG NHÌN KHÁC GỐC không tính)
    import gocsai, json; d = json.loads(v); return json.dumps(gocsai.ly_do(d.get('qa', []), d.get('khai')), ensure_ascii=False)


def _goc_sai(v):   # [25e] lời nhắc "hình gốc vẽ không đúng" cho PDF so sánh: khai tay ưu tiên, không có thì lấy từ QA HÌNH DẠNG
    import dung, json; d = json.loads(v); return json.dumps(dung.goc_sai(d.get('cfg', {}), d.get('qa', [])), ensure_ascii=False)


def _uni(v):   # [10e] format_fix.unicode_math: ∅, chữ Hy Lạp Unicode, chữ Việt trong công thức -> lệnh / \text{}
    import format_fix; return format_fix.unicode_math(v)


def _tabnorm(v):   # [14i] tabnorm.normalize: bảng có ô chữ dài -> tabularx (cột X), không tách \par thành hàng
    import tabnorm; return tabnorm.normalize(v)[0]
def _compact(v):
    import v3_compact; log = []; return v3_compact.rules_record(v, log, 'X')
def _lint(v):
    import v3_compact; o = []; v3_compact.lint_math('X', v, o); return [x['ma'] for x in o]
def _muot(v):
    import nhancheck; return [list(x) for x in nhancheck.muot(v['tex'], v['U'])]
def _tach_node(v):   # [23a] đọc nhãn của hình: mọi cách đặt node; số node không đọc được
    import nhancheck; r, h = nhancheck.tach_node(v); return [[[x, y, t] for x, y, t, _ in r], h]
def _eq(v):
    import eqcheck; return [[ok, a, b] for ok, a, b, _, _ in eqcheck.check_chain(eqcheck.clean(v))]
def _sgk(v):   # [06l] sgk_tikz: mã TikZ + cấu trúc của một hình nhỏ (không nhan_doi)
    import os, sgk_tikz as K, math
    os.environ['MATHDB_CFG'] = tempfile.mkdtemp(prefix='kt_sgk_')
    g = {'K': K, 'math': math}; exec(v, g); H = g['H']
    return {'tex': H.tex('T'), 'V': [[k, [[round(a, 4), round(b, 4)] for a, b in ps]] for k, ps in H.cau_truc()]}
def _loai_cu(v):   # [12h] loai_hinh.danh_gia: đường vẽ cũ -> CHẶN / QA
    import loai_hinh; return list(loai_hinh.danh_gia(v['f'], v['plan'], v.get('dx'), v.get('duyet', False)))
def _oxyz(v):
    """[13f] mẫu oxyz: TikZ dựng từ đề (không ảnh gốc) hoặc dòng CHẶN khi tọa độ khác đề"""
    import dung, oxyz, pathlib as _p
    dung.QA.clear()
    try: return oxyz.ve(dung, _p.Path('/nonexistent'), v['f'], v['khai'], {}, ('c', None, v.get('de', '')))
    except SystemExit as e: return 'CHAN ' + str(e)


def _mkfix_gon(v):   # [23c] mkfix tìm chuỗi chép từ review_view (dạng gọn) -> chuỗi thô
    import mkfix; h = mkfix.tim_gon(v['dong'], 0, len(v['dong']), v['tu'], v.get('thanh', '')); return h[1] if h else None
def _lint_ngat(v):   # [23c] lint ngắt dòng Word giữa hai đoạn -> mã lint
    import v3_compact; o = []; v3_compact.lint('X', v, o); return [x['ma'] for x in o if x['ma'] in ('lint_word_linebreak', 'lint_thieu_dau_cau')]
def _pacheck(v):   # [22d] so phương án A–D với lời giải: record -> [KHOP|KHAC|BO_QUA]
    import pacheck; return pacheck.check_record(v)[0]


def _taylint(v):
    import taylint
    if isinstance(v, dict): return [list(e) for e in taylint.check(v['tex'], None, v.get('goc_co_mau', False))]   # [23b] ca có cờ gốc có màu
    return [list(e) for e in taylint.check(v)]


def _mau_vat(v):   # [03b] màu vật cho icon / màu tô khoi_dd: ảnh giả lập nền + khối màu -> màu đo được
    import json, numpy as np, scene_icons as SI, khoi_dd as KD
    d = json.loads(v); a = np.full((d['H'], d['W'], 3), d['nen'], np.uint8); x0, y0, x1, y1 = d['hop']; a[y0:y1, x0:x1] = d['vat']
    SI.ANH['a'] = a; m = np.zeros(a.shape[:2], np.uint8); m[y0 + 2:y1 - 2, x0 + 2:x1 - 2] = 1
    return json.dumps({'icon': SI.mau_vat(d['at'], d['size']), 'khoi_dd': KD._mau_to(a, m, 'mdb xam'), 'to_mau': SI.to_mau(r'\fill[gray!35] (0,0); \fill[gray!70] (1,1);', '#d22828', 0)}, ensure_ascii=False)


def _pdf_nguon(v):   # [09a] nguồn chỉ có PDF: quet -> v1 -> kiem (PDF nhỏ tự sinh, bắt chữ số chép sai)
    import pdf_nguon; return pdf_nguon.selftest(in_kq=False)


def _pdf_anh(v):   # [23b] PDF ảnh quét: quet dừng mã 4 (không ghi cau.json) -> khai -> cau.json + khung
    import json, sys, subprocess, tempfile, pathlib, shutil
    from PIL import Image
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_anh_')); Image.new('RGB', (827, 1169), 'white').save(td / 's.pdf', resolution=100)
    run = lambda lenh: subprocess.run([sys.executable, str(T / 'pdf_nguon.py'), lenh, str(td / 's.pdf'), str(td / 'W')], capture_output=True, text=True)
    r = run('quet'); out = ['quet %d, cau.json %s' % (r.returncode, (td / 'W' / 'cau.json').exists())]
    (td / 'W' / 'khai_anh.yaml').write_text(v, encoding='utf-8')
    r = run('khai'); q = json.loads((td / 'W' / 'cau.json').read_text(encoding='utf-8'))
    out += ['khai %d: %s' % (r.returncode, ','.join(q)), (td / 'W' / 'khung' / 'D01.txt').read_text(encoding='utf-8').split('\n')[-3]]
    shutil.rmtree(td, ignore_errors=True)
    return out


def _sosanh(v):   # [23b] PDF so sánh hình phải ra được (không dùng liên kết tắt)
    import sys, tempfile, pathlib, shutil
    from PIL import Image
    import figflow
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_ss_')); (td / 'g' / 'media' / 'fig').mkdir(parents=True); (td / 'g' / 'fig').mkdir()
    Image.new('RGB', (60, 40), 'white').save(td / 'g' / 'media' / 'fig' / 'FIG001.png')
    (td / 'g' / 'fig' / 'FIG001.tex').write_text(v, encoding='utf-8')
    (td / 'g' / 'main.tex').write_text('\\documentclass{article}\n\\usepackage{fontspec,graphicx,tikz}\n\\begin{document}\n\\end{document}\n', encoding='utf-8')
    figflow.sosanh_pdf(td / 'g', td / 'ss.pdf', ['FIG001']); ok = (td / 'ss.pdf').exists()
    shutil.rmtree(td, ignore_errors=True)
    return ok


def _de_hs(v):   # [23b] bản đề học sinh: bỏ lời giải, gạch chân đáp án
    import de_hoc_sinh
    t, loi = de_hoc_sinh.tao(v)
    return {'tex': t.split('\n'), 'loi': loi}


def _de_hs_lo(v):   # [23b] mỗi dòng một kiểu lộ đáp án (dòng cuối là dòng sạch)
    import de_hoc_sinh
    return [de_hoc_sinh.tao('\\begin{document}\n\\textbf{Câu 1.} Hỏi?\n\n' + x + '\n\\end{document}')[1] for x in v.split('\n')]


def _phang(v):   # [24c] mẫu phang/khoi_tron: các bước dựng -> từng tính chất ĐÚNG/SAI; dòng sai cú pháp -> lời báo; khối tròn -> nét liền/đứt
    import phang; ra = {}
    for ten, m in v.items():
        try:
            D = phang.Dung(m.get('dung') or [], m.get('khoi')).chay(); r = {}
            for q in m.get('kiem') or []:
                try: r[q] = ('RỖNG' if phang.rong_nghia(q, D) else 'ĐÚNG' if max(map(abs, phang.lech(q, D, 1.0))) < 1e-7 else 'SAI') + (' (cần đơn vị)' if phang.co_don_vi(q, D) else '')
                except phang.Loi as e: r[q] = f'LỖI: {e}'
            if m.get('khoi'): r['net'] = [f'{n[0]} {n[1]} {"đứt" if n[3] else "liền"}' for n in phang.khoi_net(m, D)]
            ra[ten] = r
        except phang.Loi as e: ra[ten] = f'LỖI: {e}'
    return ra
def _kiem_menh_de(v):   # [24a] mệnh đề lý thuyết: so kết luận từng mục (không so bộ số ngẫu nhiên)
    import kiem_menh_de as K
    try: ra, ma = K.chay(K.doc_yaml(v['yaml']), v.get('mau', 4000))
    except K.KhaiSai as e: return ['KHAI SAI', str(e)]
    return [r.split(':')[0].split(' [')[0] for r in ra[:-1]] + [ra[-1], ma]
def _so_chep(v):   # [26b] bản gõ ↔ bản gốc ẢNH QUÉT (OCR): chép đúng -> 0 lệch chữ; mỗi lỗi giả phải bị bắt đúng câu
    import so_chep; return so_chep.selftest(json.loads(v))


def _eq_do_la(v):   # [26b] eqcheck đọc $…$ và \\begin{ex}[tiêu đề]{id}\\par
    import eqcheck; s = eqcheck.do_la(v); return json.dumps([[b[0], [t[:3] for _, f in eqcheck.chains_of_record(b[3]) for t in eqcheck.check_chain(f)]] for b in eqcheck.blocks(s)], ensure_ascii=False)


def _kiem_de(v):   # [23b] đề đúng toán: bắt hai phương án đúng, dữ kiện mâu thuẫn, sai đáp án, không duy nhất
    import yaml, kiem_de
    return kiem_de.chay(yaml.safe_load(v))[0]


def _khoi_de(v):   # [10a] đề -> khung dung.yaml oxyz điền sẵn (tọa độ, khối, đỉnh suy được)
    import khoi_de; return khoi_de.khung_oxyz(v.get('de', ''), v.get('dap_an', ''))[0].split('\n')
def _ma_thoat(v):   # [10a] onepass: CON_VIEC -> mã thoát + dòng in
    import onepass; onepass.BASE = 'LENH'; m, d = onepass.ma_thoat(v); return [m] + d
def _dung_lai(v):   # [10a] onepass.stop mã 2 (chờ người dùng): LỆNH TIẾP để trống, lệnh duyệt sang LỆNH_NGƯỜI_DÙNG
    r = subprocess.run([sys.executable, '-c', 'import onepass; onepass.BASE = "LENH"; onepass.stop("m", "t", %r, code=%d)' % (v['lenh'], v['ma'])],
                       capture_output=True, text=True, cwd=str(T)); return [r.returncode] + [l for l in r.stdout.split('\n') if l.startswith('LỆNH')]
def _da_thu(v):   # [10a] figflow gate: để ảnh phải khai da_thu
    import figflow; return figflow.thieu_da_thu(v['f'], v['plan'], v.get('da_giao', ()))
def _cfg_yaml(v):   # [10a] YAML CFG sai cú pháp -> dòng LỖI CÚ PHÁP YAML (không traceback)
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_y_')); (td / 'figplan.yaml').write_text(v, encoding='utf-8')
    r = subprocess.run([sys.executable, '-c', 'import cfg_yaml, sys; print(cfg_yaml.doc(sys.argv[1]))', str(td / 'figplan.yaml')], capture_output=True, text=True, cwd=str(T))
    shutil.rmtree(td, ignore_errors=True); return [r.returncode] + [l.replace(str(td), 'TMP') for l in r.stdout.split('\n') if l.startswith(('LỖI', 'MODEL', '{'))]
def _duyet_khoa(v):   # [10a] figflow duyet không có --nguoi-dung -> từ chối
    r = subprocess.run([sys.executable, str(T / 'figflow.py'), 'duyet', '/nonexistent', 'all', '--cfg', '/nonexistent'] + v, capture_output=True, text=True)
    return [r.returncode, (r.stdout + r.stderr).strip().split('\n')[-1][:80]]


def _gon_tl(v):   # [10b] tài liệu quy tắc: bỏ dấu lịch sử + tách dòng dài, không đổi chữ
    import gon_tailieu as g; return g.sua_text(v).split('\n')


def _quan_he(v):   # [10c] đề -> quan_he_kiem + phép dựng điểm + khung affine g0
    import khoi_de; qh, dg = khoi_de.quan_he(v); kg = khoi_de.khung_g0(v)
    return {'qh': qh, 'dung': dg, 'khung': kg[0] if kg else None, 'diem': [[q, c] for q, c in kg[1]] if kg else None}
def _bao_loi(v):   # [10c] công cụ gặp đường dẫn sai -> LỖI + MODEL_CAN_LAM, mã 1, không traceback
    r = subprocess.run([sys.executable, str(T / (v + '.py')), '/khong/co', 'FIG001'], capture_output=True, text=True)
    o = r.stdout + r.stderr
    return [r.returncode, 'Traceback' in o, any(l.startswith('MODEL_CAN_LAM') for l in o.splitlines())]


def _hienthi(v):   # [18a] công thức riêng dòng -> \\[…\\]/align*, rồi đưa ngược; bề rộng giả: 6pt mỗi ký tự, dòng v['dong'] pt
    import hienthi
    if 've' in v: d = []; t = hienthi.ve_dong(v['ve'], d); return {'ve': t.split('\n'), 'dong': d}
    t, k = hienthi.chuyen(v['tex'], do=lambda t, ds, goi=None: (v['dong'], [6 * len(x) for x in ds]))
    return {'moi': t.split('\n'), 'kq': k, 'nguoc_khop': hienthi._chuan(hienthi.ve_dong(t)) == hienthi._chuan(v['tex'])}
def _walk_giua(v):   # [18a] đoạn chỉ có công thức OMML: [chữ, w:jc|None, khối?, m:jc|None, kiểu?] -> dòng LaTeX của walk
    import zipfile, io, walk
    W, M = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main', 'http://schemas.openxmlformats.org/officeDocument/2006/math'
    def doan(ct, jc, khoi, mjc, kieu, chu=''):
        o = f'<m:oMath><m:r><m:t>{ct}</m:t></m:r></m:oMath>'
        if khoi: o = '<m:oMathPara>' + (f'<m:oMathParaPr><m:jc m:val="{mjc}"/></m:oMathParaPr>' if mjc else '') + o + '</m:oMathPara>'
        pp = (f'<w:pStyle w:val="{kieu}"/>' if kieu else '') + (f'<w:jc w:val="{jc}"/>' if jc else '')
        return f'<w:p><w:pPr>{pp}</w:pPr>' + (f'<w:r><w:t>{chu}</w:t></w:r>' if chu else '') + o + '</w:p>'
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_giua_'))
    try:
        with zipfile.ZipFile(td / 'a.docx', 'w') as z:
            z.writestr('word/document.xml', f'<w:document xmlns:w="{W}" xmlns:m="{M}"><w:body>' + ''.join(doan(*d) for d in v) + '</w:body></w:document>')
            z.writestr('word/styles.xml', f'<w:styles xmlns:w="{W}"><w:style w:type="paragraph" w:styleId="GOC"><w:pPr><w:jc w:val="center"/></w:pPr></w:style>'
                       '<w:style w:type="paragraph" w:styleId="CON"><w:basedOn w:val="GOC"/></w:style></w:styles>')
            z.writestr('word/_rels/document.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')
        return walk.Conv(str(td / 'a.docx'), td / 'o').body()
    finally: shutil.rmtree(td, ignore_errors=True)


def _ve_so_lieu(v):   # [18c] dựng từ SỐ LIỆU (không ảnh): bảng tab_tex, biểu đồ cột hist_tikz, đồ thị graph_tikz, BBT bbt_tikz -> TikZ/tabular + issues
    import sympy as sp
    x = sp.symbols('x'); L = v['loai']; iss = lambda o: [[i['level'], i['code'], i['msg']] for i in getattr(o, 'issues', [])]
    if L == 'bang':
        import tab_tex, runpy
        tabs = runpy.run_path(str(T / v['tep']))['TABLES'] if 'tep' in v else v['bang']
        kiem = {'sum': tab_tex.chk_sum, 'cum': tab_tex.chk_cum, 'mid': tab_tex.chk_mid}
        out = []
        for t in tabs:
            ck = [f() for _, f in t.get('checks', [])] + [kiem[k](*a) for k, *a in t.get('kiem', [])]
            out.append({'fig': t['fig'], 'tex': tab_tex.render(t).split('\n'), 'kiem': ck})
        return out
    if L == 'hist':
        import hist_tikz; o = hist_tikz.hist_src(**v['tham']); return {'tex': str(o).split('\n'), 'issues': iss(o)}
    if L == 'cot':
        import hist_tikz; o = hist_tikz.bars_src(**v['tham']); return {'tex': str(o).split('\n'), 'issues': iss(o)}
    if L in ('dothi', 'dothi_goc'):
        import graph_tikz; k = dict(v['tham']); f = sp.sympify(k.pop('f'))
        o = graph_tikz.graph(f, **k) if L == 'dothi' else graph_tikz.graph_src(f, **k)
        return {'tex': str(o).split('\n'), 'issues': iss(o)}
    if L == 'bbt':
        import bbt_tikz as B
        rows = [getattr(B, r[0])(*r[1:]) for r in v['hang']]
        o = B.table(v['xs'], rows, fn=sp.sympify(v['fn']) if v.get('fn') else None)
        return {'tex': str(o).split('\n'), 'issues': iss(o)}
    raise ValueError('loai ' + L)


def _eqbien(v):   # [22a-12] đẳng thức có biến trong lời giải: nội dung một câu -> [đúng?, loại, trái, phải]
    import eqbien; return [[r[0], r[1], r[2].strip(), r[3].strip()] for r in eqbien.kiem(v)]
def _dau_phay(v):   # [22a-12] dấu phẩy thập phân / liệt kê (compact rồi dau_phay, như onepass 4b)
    import v3_compact as V; g = []; m = V.dau_phay(V.compact('\\(' + v + '\\)'), g); return {'moi': m, 'liet_ke': g, 'lap_on': V.dau_phay(m) == m}
def _logcheck(v):   # [22a-12] main.log giả -> dòng LOI của logcheck
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_lc_')); (td / 'main.log').write_text(v['log'], encoding='utf-8'); (td / 'main.tex').write_text(v.get('tex', ''), encoding='utf-8')
    r = subprocess.run([sys.executable, str(T / 'logcheck.py'), str(td)], capture_output=True, text=True); shutil.rmtree(td, ignore_errors=True)
    return [r.returncode] + [l for l in r.stdout.split('\n') if l.startswith('LOI')]
def _review_chan(v):   # [22a-12] review_draft: máy kiểm thiếu kết quả / tọa độ KHÁC -> lint (mã 3); gói tối thiểu một câu
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_rv_')); g = td / 'X_V2'; (g / 'QA').mkdir(parents=True); (td / 'CFG').mkdir()
    (td / 'CFG' / 'db.py').write_text("ID_PREFIX='X'; GRADE=12; CHAPTER=1; ID_SCHEME='by_kind'\n" + v.get('db', ''), encoding='utf-8')
    (g / 'main.tex').write_text('\\documentclass{article}\n\\usepackage{mathdb}\n\\begin{document}\n\\begin{ex}{X.TL01}\n%[source_label: Bài 1]\nTính.\n\\begin{loigiai}\nXong.\n\\end{loigiai}\n\\end{ex}\n\\end{document}\n', encoding='utf-8')
    (g / 'records.json').write_text(json.dumps([{'kind': 'ex', 'id': 'X.TL01', 'source_label': 'Bài 1', 'question_type': 'tu_luan', 'stem_tex': 'Tính.', 'solution_tex': 'Xong.'}]), encoding='utf-8')
    for f, t in v['qa'].items(): (g / 'QA' / f).write_text(t, encoding='utf-8')
    r = subprocess.run([sys.executable, str(T / 'review_draft.py'), str(g), '--cfg', str(td / 'CFG')], capture_output=True, text=True)
    rv = g / 'QA' / 'REVIEW_DRAFT.md'; t = rv.read_text(encoding='utf-8') if rv.exists() else r.stdout + r.stderr; shutil.rmtree(td, ignore_errors=True)
    return [l for l in r.stdout.split('\n') if l.startswith('CON_VIEC')] + [l for l in t.split('\n') if 'kiem_hong' in l or 'oxyz_KHAC' in l]


def _so_loi(v):   # [30f] sổ lỗi hình: chê -> sửa -> duyệt -> ghép trước/sau; ghi muộn vẫn lấy đúng bản đã gửi; quên ghi -> nhắc; hình còn treo giữ lại
    import io, contextlib, yaml, kho_hinh as KH
    from PIL import Image, ImageDraw
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_sl_')); cu, KH.KHO = KH.KHO, td / 'kho'

    def goi(ten):
        g = td / ten; (g / 'media' / 'fig').mkdir(parents=True); (g / 'fig').mkdir(); c = td / (ten + '_cfg'); c.mkdir(); s = ''
        for i in (1, 2):
            im = Image.new('RGB', (400, 300), 'white'); ImageDraw.Draw(im).line([(60, 250), (60, 50 * i), (340, 250), (60, 250)], fill='black', width=3); im.save(g / 'media' / 'fig' / f'FIG{i:03d}.png')
            (g / 'fig' / f'FIG{i:03d}.tex').write_text(v['cu'], encoding='utf-8'); s += '\\begin{ex}{A%d}\nCho hình %d.\n\\includegraphics{media/fig/FIG%03d.png}\n\\end{ex}\n' % (i, i, i)
        (g / 'main.tex').write_text(s, encoding='utf-8'); (c / 'figplan.yaml').write_text(yaml.safe_dump({'FIG001': {'cat': 'tay'}, 'FIG002': {'cat': 'tay'}}), encoding='utf-8'); return g, c

    def chay(fn, *a):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            try: fn(*a)
            except SystemExit as e: print(e)
        return o.getvalue()

    def so(n): return yaml.safe_load((KH.KHO / 'so_loi' / f'{n}.yaml').read_text(encoding='utf-8'))

    def cap(n): return [[x['hinh'], x['loai'], x['truoc'].get('tex') == v['cu'], x['sau'].get('tex') == v['moi']] for x in so(n)['loi']]
    F = ['FIG001', 'FIG002']; sua = lambda g: (g / 'fig' / 'FIG001.tex').write_text(v['moi'], encoding='utf-8')
    try:
        ra = {}; g, c = goi('g1_V2'); KH.ghi_gui(g, c, F); ra['thieu_loi_thi_khong_ghi'] = 'thiếu --loi' in chay(KH.bac, g, c, 'FIG001', 'nhan', '') and not (c / 'bac.yaml').exists()
        chay(KH.bac, g, c, 'FIG001', 'nhan', v['loi']); chay(KH.bac, g, c, 'FIG002', 'net', v['loi']); sua(g); KH.ghi_gui(g, c, F); chay(KH.them, g, c, 'A', 'duyệt', ['FIG002'])
        ra['ghi_truoc_khi_sua'] = cap('A'); ra['con_treo'] = [x['hinh'] for x in yaml.safe_load((c / 'bac.yaml').read_text(encoding='utf-8'))]; ra['so_hinh'] = so('A')['so_hinh']
        g, c = goi('g2_V2'); KH.ghi_gui(g, c, F); sua(g); KH.ghi_gui(g, c, F); o = chay(KH.them, g, c, 'B', 'duyệt'); ra['quen_ghi_thi_nhac'] = 'CHƯA ghi lý do: FIG001 ' in o
        chay(KH.bac, g, c, 'FIG001', 'nhan', v['loi']); chay(KH.them, g, c, 'B', 'duyệt'); chay(KH.them, g, c, 'B', 'duyệt'); ra['ghi_muon'] = cap('B')
        o = chay(KH.so_loi); ra['tong_ket'] = ['nhan' in o and '2 lần, 2 tài liệu' in o, '0/4 hình' in o]
        g, c = goi('g3_V2'); chay(KH.tra, g, c); ra['tra_khong_vuong_so_loi'] = True
        return ra
    finally: KH.KHO = cu; shutil.rmtree(td, ignore_errors=True)


def _mau_kho(v):   # [31a] kho làm mẫu: mẫu gần nhất theo dạng của đề + lời từng chê; soi nhãn xa; chê một hình -> tìm cả nhóm, thay bản y hệt trong kho
    import io, contextlib, yaml, kho_hinh as KH, mau_kho as MK
    from PIL import Image, ImageDraw
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_mau_')); cu, KH.KHO = KH.KHO, td / 'kho'

    def goi(ten, de, tex=None, so=1):
        g = td / ten; (g / 'media' / 'fig').mkdir(parents=True); (g / 'fig').mkdir(); c = td / (ten + '_cfg'); c.mkdir(); s = ''
        for i in range(1, so + 1):
            im = Image.new('RGB', (400, 300), 'white'); ImageDraw.Draw(im).line([(200, 20), (40, 180), (180, 280), (360, 180), (200, 20), (180, 280)], fill='black', width=3); im.putpixel((i, 1), (0, 0, 0)); im.save(g / 'media' / 'fig' / f'FIG{i:03d}.png')
            if tex: (g / 'fig' / f'FIG{i:03d}.tex').write_text(tex, encoding='utf-8')
            s += '\\begin{ex}{A%d}\n%s\n\\includegraphics{media/fig/FIG%03d.png}\n\\end{ex}\n' % (i, de, i)
        (g / 'main.tex').write_text(s, encoding='utf-8'); (c / 'figplan.yaml').write_text(yaml.safe_dump({f'FIG{i:03d}': {'cat': 'tay' if tex else None} for i in range(1, so + 1)}), encoding='utf-8'); return g, c

    def chay(fn, *a):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            try: fn(*a)
            except SystemExit as e: print(e)
        return o.getvalue()
    try:
        ra = {'soi': {k: [list(x[:2]) for x in MK.soi_tex(t)] for k, t in v['soi'].items()}, 'dang': [MK.dang_de(d) for d in v['dang']]}
        g, c = goi('trong', v['de']); ra['kho_rong_im_lang'] = chay(MK.mau, g, c) == '' and not (c / 'mau').exists()
        chay(KH.them, *goi('a_V2', v['de'], v['tot']), 'A', 'duyệt'); g, c = goi('b', v['de_moi']); o = chay(MK.mau, g, c); f = c / 'mau' / 'FIG001.tex'
        ra['co_mau'] = ['1/1 hình có mẫu' in o, f.exists() and v['tot'].strip() in f.read_text(encoding='utf-8')]; g, c = goi('b2', v['de_dang_khac']); chay(MK.mau, g, c); ra['khac_dang_khong_dua_mau'] = not (c / 'mau').exists()
        KH.KHO = td / 'kho2'; chay(KH.them, *goi('c_V2', v['de'], v['xau']), 'C', 'duyệt'); g, c = goi('d', v['de_moi']); chay(MK.mau, g, c); ra['hinh_nhan_xa_khong_lam_mau'] = not (c / 'mau').exists()
        g, c = goi('e_V2', v['de_moi'], v['xau'], 2); o = chay(KH.bac, g, c, 'FIG001', 'nhan', v['loi']); ra['nhom'] = ['gói: FIG002 · y hệt' in o, 'kho: C FIG001' in o]
        (g / 'fig' / 'FIG001.tex').write_text(v['tot'], encoding='utf-8'); o = chay(KH.them, g, c, 'E', 'duyệt', ['FIG002']); M = [m for _, e in KH.ca_kho() for m in e['muc'] if m['nguon'] == 'C FIG001']
        ra['thay_ban_y_het'] = ['thay luôn 1 bản' in o, M[0]['tex'].strip() == v['tot'].strip(), M[0].get('thay_theo')]; g, c = goi('h', v['de_moi']); chay(MK.mau, g, c); ra['nhac_loi'] = v['loi'] in (c / 'mau' / 'DOC_TRUOC.md').read_text(encoding='utf-8')
        KH.KHO = td / 'kho3'; chay(KH.them, *goi('i_V2', v['de'], v['xau']), 'I', 'duyệt'); g, c = goi('k_V2', v['de_moi'], v['xau']); chay(KH.bac, g, c, 'FIG001', 'sai_de', v['loi']); (g / 'fig' / 'FIG001.tex').write_text(v['tot'], encoding='utf-8'); chay(KH.them, g, c, 'K', 'duyệt')
        ra['sai_de_khong_thay'] = [m['tex'].strip() == v['xau'].strip() for _, e in KH.ca_kho() for m in e['muc'] if m['nguon'] == 'I FIG001']
        return ra
    finally: KH.KHO = cu; shutil.rmtree(td, ignore_errors=True)


def _kho_dang(v):   # [30e] ảnh cũ đổi cỡ / nén / thêm lề: đúng đề -> lắp; đề khác -> chỉ gợi ý; hai hình cùng dáng cùng đề -> không tự chọn; `lap`
    import io, contextlib, yaml, kho_hinh as KH
    from PIL import Image, ImageDraw
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_khod_')); cu, KH.KHO = KH.KHO, td / 'kho'

    def goi(ten, de, sua=None, so=1):
        g = td / ten; (g / 'media' / 'fig').mkdir(parents=True); (g / 'fig').mkdir(); c = td / (ten + '_cfg'); c.mkdir(); s = ''
        for i in range(1, so + 1):
            im = Image.new('RGB', (400, 300), 'white'); ImageDraw.Draw(im).line([(60, 250), (60, 50 + 2 * i), (340, 250), (60, 250)], fill='black', width=3)
            (sua(im) if sua else im).save(g / 'media' / 'fig' / f'FIG{i:03d}.png'); s += '\\begin{ex}{L9.T.B%d}\n%s\n\\includegraphics{media/fig/FIG%03d.png}\n\\end{ex}\n' % (i, de, i)
        (g / 'main.tex').write_text(s, encoding='utf-8'); return g, c

    def nap(g, c, so=1):
        for i in range(1, so + 1): (g / 'fig' / f'FIG{i:03d}.tex').write_text(v['tikz'] + '%d\n' % i, encoding='utf-8')
        (c / 'figplan.yaml').write_text(yaml.safe_dump({f'FIG{i:03d}': {'cat': 'tay'} for i in range(1, so + 1)}), encoding='utf-8'); chay(KH.them, g, c, 'thu', 'duyệt')

    def chay(fn, *a):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            try: fn(*a)
            except SystemExit as e: print(e)
        return o.getvalue()

    def cat(c): p = c / 'figplan.yaml'; return ((yaml.safe_load(p.read_text(encoding='utf-8')) or {}).get('FIG001') or {}).get('cat') if p.exists() else None

    def le(im): n = Image.new('RGB', (im.width + 40, im.height + 40), 'white'); n.paste(im, (20, 20)); return n
    try:
        ra = {}; nap(*goi('g0', v['de']))
        for ten, f in (('thu_nho', lambda i: i.resize((280, 210), Image.LANCZOS)), ('them_le', le), ('phong_them_le', lambda i: le(i.resize((600, 450), Image.BICUBIC)))):
            g, c = goi(ten, v['de'], f); chay(KH.tra, g, c); ra[ten] = cat(c)
        (g / 'fig').mkdir(exist_ok=True); shutil.copy(c / 'kho' / 'FIG001.tex', g / 'fig'); chay(KH.them, g, c, 'thu2', 'duyệt'); g, c = goi('nap_lai', v['de'], lambda i: i.resize((320, 240), Image.LANCZOS)); chay(KH.tra, g, c); ra['cung_hinh_nap_hai_co_anh'] = [len(list(KH.KHO.glob('*.yaml'))), cat(c)]
        g, c = goi('trinh_bay', v['de_trinh_bay'], le); chay(KH.tra, g, c); ra['de_chi_khac_trinh_bay'] = cat(c)
        g, c = goi('doi', v['de_doi'], le); o = chay(KH.tra, g, c); ra['doi_de'] = [cat(c), 'KHO CÙNG DÁNG' in o]
        ma = sorted(KH.KHO.glob('*.yaml'))[0].stem; chay(KH.lap, g, c, 'FIG001', ma); ra['lap'] = [cat(c), (c / 'kho' / 'FIG001.tex').exists()]
        KH.KHO = td / 'kho2'; nap(*goi('h0', v['de'], so=2), so=2); g, c = goi('h1', v['de'], le); chay(KH.tra, g, c); ra['hai_hinh_cung_dang_khong_tu_chon'] = cat(c)
        return ra
    finally: KH.KHO = cu; shutil.rmtree(td, ignore_errors=True)


def _kho_hinh(v):   # [25d] kho hình đã duyệt trên gói giả: lưu -> gặp lại -> đổi đề (kho tạm riêng, không đụng kho_hinh/)
    import io, contextlib, yaml, dung, kho_hinh as KH
    from PIL import Image, ImageDraw
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_khoh_')); cu, env = KH.KHO, os.environ.get('MATHDB_CFG'); KH.KHO = td / 'kho'

    def goi(ten, de, figs=('FIG001',)):
        g = td / ten; (g / 'media' / 'fig').mkdir(parents=True); tex = ''
        for i, f in enumerate(figs):
            im = Image.new('RGB', (400, 300), 'white'); ImageDraw.Draw(im).line([(60, 250), (60, 50), (340, 250), (60, 250)], fill='black', width=3); im.save(g / 'media' / 'fig' / f'{f}.png')
            tex += '\\begin{ex}{L9.T.B%d}\n\\textbf{Câu %d.}~%s\n\\includegraphics{media/fig/%s.png}\n\\end{ex}\n' % (i + 1, i + 1, de, f)
        (g / 'main.tex').write_text(tex, encoding='utf-8'); return g, td / (ten + '_cfg')

    def chay(fn, *a):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            try: fn(*a)
            except SystemExit as e: print(e)
        return o.getvalue()

    def muc(): return [m for p in sorted(KH.KHO.glob('*.yaml')) for m in yaml.safe_load(p.read_text(encoding='utf-8'))['muc']]

    def doc(p): return (yaml.safe_load(p.read_text(encoding='utf-8')) or {}) if p.exists() else {}
    try:
        ra = {}; g, c = goi('g1', v['de']); c.mkdir()
        (c / 'dung.yaml').write_text(yaml.safe_dump({'FIG001': v['khai']}, allow_unicode=True), encoding='utf-8'); chay(dung.cmd_ve, g, c, ['FIG001'])
        tex = (g / 'fig' / 'FIG001.tex').read_text(encoding='utf-8')
        chay(KH.them, g, c, 'thu', ''); ra['khong_loi_duyet_thi_khong_luu'] = not muc()
        (g / 'fig' / 'FIG001.tex').write_text(tex + '\\relax\n', encoding='utf-8'); chay(KH.them, g, c, 'thu', 'duyệt'); ra['tikz_sua_sau_dung_luu_ban_sua'] = [(m['loai'], m['tex'].endswith('\\relax\n'), 'khai' in m) for m in muc()]
        ra['tikz_sua_sau_dung_luu_ban_sua'] = [list(x) for x in ra['tikz_sua_sau_dung_luu_ban_sua']]; shutil.rmtree(KH.KHO)
        (g / 'fig' / 'FIG001.tex').write_text(tex, encoding='utf-8'); chay(KH.them, g, c, 'thu', 'duyệt')
        t = ''.join(p.read_text(encoding='utf-8') for p in KH.KHO.glob('*.yaml'))
        ra['luu'] = dict(so_muc=len(muc()), co_nguyen_van_de=v['de'] in t)

        g, c = goi('g2', v['de']); o = chay(KH.tra, g, c); k = doc(c / 'dung.yaml').get('FIG001') or {}; f = g / 'fig' / 'FIG001.tex'
        ra['gap_lai'] = dict(bao_trung='hình TRÙNG' in o, tu_kho='tu_kho' in k, dung_hinh_da_duyet=f.exists() and f.read_text(encoding='utf-8') == tex)

        g, c = goi('g3', v['de_doi']); o = chay(KH.tra, g, c); k = doc(c / 'dung.yaml').get('FIG001') or {}
        q = (doc(g / 'QA' / 'dung' / 'ket_qua.yaml').get('FIG001') or {}).get('qa', [])
        ra['doi_de'] = dict(bao_gan_trung='KHO GẦN TRÙNG' in o, bao_trung='hình TRÙNG' in o, tu_kho='tu_kho' in k, gan_trung=k.get('gan_trung'), nhac_duyet_lai=any('GẦN TRÙNG' in x for x in q))

        g, c = goi('g4', v['de'], ('FIG001', 'FIG002')); c.mkdir()
        (c / 'dung.yaml').write_text(yaml.safe_dump({x: v['khai'] for x in ('FIG001', 'FIG002')}, allow_unicode=True), encoding='utf-8'); chay(dung.cmd_ve, g, c, ['FIG001', 'FIG002'])
        KH.KHO = td / 'kho2'; o = chay(KH.them, g, c, 'thu', 'duyệt'); ra['hai_hinh_giong_nhau'] = dict(so_muc=len(muc()), bao_gop='gộp vào mục đã có' in o)
        KH.KHO = td / 'kho3'; k = dict(v['khac']); g, c = goi('g5', k['de'], ('FIG001', 'FIG002', 'FIG003')); c.mkdir(); (g / 'fig').mkdir()
        (g / 'fig' / 'FIG001.tex').write_text('% chú thích chép đề\n' + k['tikz'], encoding='utf-8')
        (c / 'figplan.yaml').write_text(yaml.safe_dump({'FIG001': {'cat': 'tay'}, 'FIG002': {'cat': 2}, 'FIG003': {'cat': 'tay'}}), encoding='utf-8')
        (c / 'fixes.yaml').write_text(yaml.safe_dump({'fixes': [{'old': '\\includegraphics{media/fig/FIG002.png}', 'new': k['bang']}]}), encoding='utf-8')
        chay(KH.them, g, c, 'thu', 'duyệt', ['FIG001']); ra['bang_trong_main'] = dict(tex=[m['tex'].strip() == k['bang'] for m in muc()]); shutil.rmtree(KH.KHO)
        o = chay(KH.them, g, c, 'thu', 'duyệt', ['FIG002']); t = ''.join(p.read_text(encoding='utf-8') for p in KH.KHO.glob('*.yaml'))
        ra['duong_khac'] = dict(loai=sorted(m['loai'] for m in muc()), con_chu_thich='chép đề' in t, bao_thieu='FIG003 (chưa có bản vẽ)' in o)
        g, c = goi('g6', k['de']); o = chay(KH.tra, g, c); p = doc(c / 'figplan.yaml').get('FIG001') or {}
        ra['duong_khac_gap_lai'] = dict(cat=p.get('cat'), dung_ban_da_duyet=(c / 'kho' / 'FIG001.tex').exists() and (c / 'kho' / 'FIG001.tex').read_text(encoding='utf-8') == k['tikz'])
        g, c = goi('g7', v['de_doi']); chay(KH.tra, g, c); ra['duong_khac_doi_de_khong_lap'] = not doc(c / 'figplan.yaml')
        return ra
    finally:
        KH.KHO = cu
        if env is None: os.environ.pop('MATHDB_CFG', None)
        else: os.environ['MATHDB_CFG'] = env
        shutil.rmtree(td, ignore_errors=True)


def _do_phay(v):   # [26a]
    import mtef_conv; return mtef_conv.do_phay(v)
def _dong_anh(v):   # [26a]
    import re, tab_tex; return len(re.findall(tab_tex.dong_anh('FIG001'), v, re.M))
def _bia_sdt(v):   # [26a] content control cấp thân: bìa bị bỏ, khối khác được đọc
    import zipfile, walk
    W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    p = lambda t: f'<w:p><w:r><w:t>{t}</w:t></w:r></w:p>'
    sdt = lambda g, t: '<w:sdt><w:sdtPr>' + (f'<w:docPartObj><w:docPartGallery w:val="{g}"/></w:docPartObj>' if g else '') + f'</w:sdtPr><w:sdtContent>{p(t)}</w:sdtContent></w:sdt>'
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_bia_'))
    try:
        with zipfile.ZipFile(td / 'a.docx', 'w') as z:
            z.writestr('word/document.xml', f'<w:document xmlns:w="{W}"><w:body>' + ''.join(sdt(g, t) if g is not None else p(t) for g, t in v) + '</w:body></w:document>')
            z.writestr('word/styles.xml', f'<w:styles xmlns:w="{W}"/>')
            z.writestr('word/_rels/document.xml.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')
        c = walk.Conv(str(td / 'a.docx'), td / 'o'); b = c.body()
        return json.dumps([b, c.unknown], ensure_ascii=False)
    finally:
        shutil.rmtree(td, ignore_errors=True)
def _nhancheck(v):   # [29a] nhancheck trên hình nhỏ {tên: [tikz, he]}: nền tô không phải nét, nét/nhãn đè thật vẫn bắt -> {tên: [[loại, nhãn]]}
    import nhancheck; td = pathlib.Path(tempfile.mkdtemp(prefix='kt_nc_')); (td / 'fig').mkdir(); shutil.copy(T / 'mathdb.sty', td); ra = {}
    (td / 'main.tex').write_text('\\documentclass{article}\n\\usepackage{amsmath}\n\\usepackage{mathdb}\n\\begin{document}\n\\end{document}\n', encoding='utf-8')
    try:
        for i, (k, (t, he)) in enumerate(v.items(), 1):
            f = f'FIG{i:03d}'; (td / 'fig' / f'{f}.tex').write_text(t, encoding='utf-8'); ra[k] = [[e['loai'], e['nhan']] for e in nhancheck.check(td, f, td / 'w' / f, None, he)]
        return ra
    finally: shutil.rmtree(td, ignore_errors=True)
HAM = {'nhancheck': _nhancheck, 'so_chep': _so_chep, 'eq_do_la': _eq_do_la, 'do_phay': _do_phay, 'dong_anh': _dong_anh, 'bia_sdt': _bia_sdt, 'kho_hinh': _kho_hinh, 'kho_dang': _kho_dang, 'so_loi': _so_loi, 'mau_kho': _mau_kho, 'phang': _phang, 'tach_node': _tach_node, 'eqbien': _eqbien, 'dau_phay': _dau_phay, 'logcheck': _logcheck, 'review_chan': _review_chan, 've_so_lieu': _ve_so_lieu, 'hienthi': _hienthi, 'walk_giua': _walk_giua, 'quan_he': _quan_he, 'bao_loi': _bao_loi, 'gon_tailieu': _gon_tl, 'khoi_de': _khoi_de, 'ma_thoat': _ma_thoat, 'dung_lai': _dung_lai, 'da_thu': _da_thu, 'cfg_yaml': _cfg_yaml, 'duyet_khoa': _duyet_khoa, 'mau_vat': _mau_vat, 'gocsai': _gocsai, 'goc_sai': _goc_sai, 'hinhdang': _hinhdang, 'tabnorm': _tabnorm, 'taylint': _taylint, 'oxyz': _oxyz, 'loai_cu': _loai_cu, 'sgk': _sgk, 'tln_answer': _tln, 'sol_line': _sol, 'dot_mul': _dot, 'compact': _compact, 'lint_math': _lint, 'muot': _muot, 'eqcheck': _eq, 'pacheck': _pacheck, 'mkfix_gon': _mkfix_gon, 'lint_ngat': _lint_ngat, 'pdf_nguon': _pdf_nguon, 'unicode_math': _uni, 'pdf_anh': _pdf_anh, 'sosanh': _sosanh, 'de_hs': _de_hs, 'kiem_de': _kiem_de, 'kiem_menh_de': _kiem_menh_de, 'de_hs_lo': _de_hs_lo}   # [23c] mkfix_gon, lint_ngat   # [22d] pacheck   # [06k] muot, eqcheck   # [06j] dot_mul, compact, lint_math

def _doc_cau(v):   # [30c] bộ đọc chung: record -> phần đã tách; chỉ mục nhiều gói trên cùng record (không báo nhầm nhãn gạch chân, e–h)
    import doc_cau, mathdb_index as mi
    ra = {k: {x: y for x, y in doc_cau.doc(k, t, v.get('dau'), 'lythuyet' if '.LT' in k else 'ex').items() if x not in ('id', 'kind', 'meta')} for k, t in v['cau'].items()}
    dau = '\n'.join(f'%[{a}: {b}]' for a, b in (v.get('dau') or {}).items())
    tex = dau + '\n\\begin{document}\n' + '\n'.join('\\begin{%s}{%s}\n%s\n\\end{%s}' % (m, k, t, m) for k, t in v['cau'].items() for m in ['lythuyet' if '.LT' in k else 'ex']) + '\n\\end{document}\n'
    rs, iss = mi.check([mi.Pkg('G', {'main.tex': tex.encode()})])
    return {'cau': ra, 'index': [[r['id'], r.get('question_type'), r['level']] for r in rs], 'van_de': [[i[1], i[2]] for i in iss]}


def _dau_goi(v):   # [30c] sửa tay trong gói -> onepass dừng, không xóa; không sửa / công cụ tự đổi -> không báo
    import argparse, contextlib, io, dau_goi as D, onepass
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_dau_')); ra = {}; onepass.BASE = 'LENH'

    def goi(d, ten):
        (d / 'fig').mkdir(parents=True); (d / 'cfg').mkdir(); (d / 'main.tex').write_text(v['tex'], encoding='utf-8'); (d / 'mathdb.sty').write_text('', encoding='utf-8')
        (d / 'fig' / 'FIG001.tex').write_text('a', encoding='utf-8'); (d / 'cfg' / 'db.py').write_text('', encoding='utf-8')
        if ten: D.ghi(d, ten)
        return d

    def thu(cd, out, cho=False):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            try: r = onepass.giu_sua_tay(argparse.Namespace(cho_ghi_de=cho), cd, out, 'X', out / 'X_V2'); r = ['đi tiếp', [k for _, k in r]]
            except SystemExit as e: r = ['dừng', e.code]
        return r + [l.replace(str(td), 'TMP') for l in o.getvalue().split('\n') if l.startswith(('SỬA', '0.', 'LỆNH'))]

    def sua(f, a, b): f.write_text(f.read_text(encoding='utf-8').replace(a, b), encoding='utf-8')
    try:
        c = td / 'CFG'; c.mkdir(); o1, o2, o3, o4 = (td / x for x in ('o1', 'o2', 'o3', 'o4'))
        g = goi(o1 / 'X_V2', D.LAM_VIEC); ra['khong_sua'] = thu(c, o1)
        sua(g / 'main.tex', '\n', '  \n'); ra['chi_them_khoang_trang'] = thu(c, o1)
        subprocess.run([sys.executable, '-c', "import sys, pathlib; sys.argv = ['figflow.py', sys.argv[1]]; import bao_loi; f = pathlib.Path(sys.argv[1]) / 'fig/FIG001.tex'; f.write_text('b')", str(g)], cwd=str(T))
        ra['cong_cu_doi_hinh'] = thu(c, o1)
        sua(g / 'main.tex', 'hai', 'ba'); ra['sua_cau'] = thu(c, o1)
        subprocess.run([sys.executable, '-c', "import sys, pathlib; sys.argv = ['figflow.py', sys.argv[1]]; import bao_loi; f = pathlib.Path(sys.argv[1]) / 'fig/FIG001.tex'; f.write_text('c')", str(g)], cwd=str(T))
        ra['sua_cau_roi_cong_cu_chay'] = thu(c, o1); ra['cho_ghi_de'] = thu(c, o1, True)
        ra['con_thieu'] = [D.con_thieu(o1 / 'X_SUA_TAY', goi(td / 'moi', None), ['X.TN02']), D.con_thieu(o1 / 'X_SUA_TAY', g, ['X.TN02'])]
        g = goi(td / 'giao', D.GIAO); o2.mkdir(); ra['goi_giao_khong_sua'] = thu(g / 'cfg', o2)
        sua(g / 'main.tex', 'hai', 'ba'); ra['goi_giao_da_sua'] = thu(g / 'cfg', o2); ra['goi_giao_cho_ghi_de'] = thu(g / 'cfg', o2, True); ra['goi_giao_luot_sau'] = thu(g / 'cfg', o2)
        g = goi(o3 / 'X_V2', None); ra['goi_cu_chua_co_dau'] = thu(c, o3)
        g = goi(o4 / 'X_V2', D.LAM_VIEC); ra['dir_nam_trong_V2'] = thu(g / 'cfg', o4)
        return ra
    finally: shutil.rmtree(td, ignore_errors=True)



def _ban_giao(v):   # [30d] bản giao: main.tex mới, câu giữ kiểu cũ + lý do; chạy lại không đổi; in thử bản giáo viên / học sinh bằng xelatex
    import ban_giao, de_hoc_sinh
    t, k = ban_giao.chuyen(v); ra = {'tex': t.split('\n'), 'kq': k, 'lap_on': ban_giao.chuyen(t)[0] == t, 'de_hs_lo': de_hoc_sinh.tao(v)[1]}
    with tempfile.TemporaryDirectory(prefix='kt_bg_') as d:
        shutil.copy(T / 'mathdb.sty', d)
        for ten, x in (('gv', t), ('hs', ban_giao.ban_hoc_sinh(v))):
            (pathlib.Path(d) / f'{ten}.tex').write_text(x, encoding='utf-8'); r = subprocess.run(['xelatex', '-interaction=nonstopmode', f'{ten}.tex'], cwd=d, capture_output=True, text=True)
            chu = subprocess.run(['pdftotext', '-raw', f'{ten}.pdf', '-'], cwd=d, capture_output=True, text=True).stdout
            ra[ten] = {'loi': r.stdout.count('\n!'), 'dau_dung': re.findall(r'>(\w+)<', chu.replace('\n', '')), 'dong_dap_an': chu.count('Đáp án'), 'loi_giai': chu.count('Lời giải')}
    return ra


HAM.update({'doc_cau': _doc_cau, 'dau_goi': _dau_goi, 'ban_giao': _ban_giao})



def build_fig(d, f):
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_'))
    r = subprocess.run([sys.executable, str(T / 'geo_tikz.py'), 'build', str(d / 'spec.yaml'), '--fig', f, '--out', str(td),
                        '--engine', 'py'], capture_output=True, text=True)
    p = td / 'tikz' / f'{f}.tex'
    if not p.exists(): raise RuntimeError('geo_tikz build lỗi: ' + (r.stdout + r.stderr)[-500:])
    out = p.read_text(encoding='utf-8'); shutil.rmtree(td, ignore_errors=True)
    return out


def run_cautruc(d, f):
    import cautruc
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_ct_')); (td / 'media' / 'fig').mkdir(parents=True)
    shutil.copy(d / f'{f}.png', td / 'media' / 'fig' / f'{f}.png'); w = td / 'w'; w.mkdir()
    shutil.copy(d / f'{f}_cautruc.json', w / f'{f}_cautruc.json')
    r = cautruc.check(td, f, w, json.loads((d / 'ca.json').read_text(encoding='utf-8')).get('chu_vung') or [])
    shutil.rmtree(td, ignore_errors=True)
    return {'loi': r['loi'], 'qa': r['qa']}


def run_g0(d, f):
    """[06p] ca G0: ảnh gốc + fig/F.tex + mô hình 3D + map -> g0check (quan hệ 3D, nét/chấm lấy từ mô hình, nhãn/chấm/màu so khung gốc)"""
    import g0check
    ca = json.loads((d / 'ca.json').read_text(encoding='utf-8'))
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_g0_')); (td / 'media' / 'fig').mkdir(parents=True); (td / 'fig').mkdir()
    shutil.copy(d / f'{f}.png', td / 'media' / 'fig' / f'{f}.png'); shutil.copy(d / f'{f}.tex', td / 'fig' / f'{f}.tex')
    shutil.copy(T / 'mathdb.sty', td); (td / 'main.tex').write_text('\\documentclass{article}\n\\usepackage{mathdb}\n\\begin{document}\n\\end{document}\n', encoding='utf-8')
    w = td / 'w'; w.mkdir()
    for k in ('mohinh', 'cautruc'):
        if (d / f'{f}_{k}.json').exists(): shutil.copy(d / f'{f}_{k}.json', w / f'{f}_{k}.json')
    r = g0check.check(td, f, w, ca['v'])
    shutil.rmtree(td, ignore_errors=True)
    return {'loi': r['loi'], 'qa': r['qa']}


def run_kiemke(d, f):
    """[07i] ca KIỂM KÊ: ảnh gốc + fig/F.tex (đúng hoặc bị xóa nhãn/nét) + map -> kiemke.kiem (mực gốc chưa có trong bản vẽ)"""
    import kiemke
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_kk_')); (td / 'media' / 'fig').mkdir(parents=True); (td / 'fig').mkdir()
    shutil.copy(d / f'{f}.png', td / 'media' / 'fig' / f'{f}.png'); shutil.copy(d / f'{f}.tex', td / 'fig' / f'{f}.tex')
    shutil.copy(T / 'mathdb.sty', td); (td / 'main.tex').write_text('\\documentclass{article}\n\\usepackage{mathdb}\n\\begin{document}\n\\end{document}\n', encoding='utf-8')
    w = td / 'w'; w.mkdir(); shutil.copy(d / f'{f}_cautruc.json', w / f'{f}_cautruc.json')
    r = kiemke.kiem(td, f, w); shutil.rmtree(td, ignore_errors=True)
    return {'loi': r['loi'], 'qa': r['qa']}


def diff(a, b, n=12):
    return '\n'.join(list(difflib.unified_diff(a.split('\n'), b.split('\n'), 'chuẩn', 'mới', n=0, lineterm=''))[:n])


def tang1(only, cap):
    import taomau
    res = []
    for p in sorted((K / 'nho').iterdir()) if (K / 'nho').exists() else []:
        name = p.stem if p.suffix == '.json' else p.name
        if only and name not in only: continue
        try:
            if p.suffix == '.json':
                c = json.loads(p.read_text(encoding='utf-8')); got = HAM[c['ham']](c['vao'])
                if name in cap: c['ra'] = got; p.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding='utf-8'); res.append((name, 'GHI CHUẨN', '')); continue
                res.append((name, 'KHỚP', '') if got == c['ra'] else (name, 'KHÁC', f"chuẩn {c['ra']!r} → mới {got!r}"))
            elif (p / 'mau.zip').exists():
                got = taomau.run_doan(taomau.ghep(p)); ref = (p / 'chuan.tex').read_text(encoding='utf-8')
                if name in cap: (p / 'chuan.tex').write_text(got, encoding='utf-8'); res.append((name, 'GHI CHUẨN', '')); continue
                res.append((name, 'KHỚP', '') if got == ref else (name, 'KHÁC', diff(ref, got)))
        except Exception as e:
            res.append((name, 'LỖI', str(e)[:400]))
    return res


def run_g0spec(d, f):
    """[11b] ca g0_spec: ảnh gốc + file khai YAML -> g0_spec.py dựng fig/F.tex (model không viết Python); so TikZ sinh ra"""
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_spec_')); (td / 'media' / 'fig').mkdir(parents=True); (td / 'CFG' / 'g0').mkdir(parents=True)
    shutil.copy(d / f'{f}.png', td / 'media' / 'fig' / f'{f}.png'); shutil.copy(d / 'khai.yaml', td / 'CFG' / 'g0' / f'{f}.yaml')
    (td / 'CFG' / 'figplan.yaml').write_text(f'{f}: {{cat: sgk, g0: khoi, spec: g0/{f}.yaml}}\n', encoding='utf-8')
    r = subprocess.run([sys.executable, str(T / 'g0_spec.py'), str(td), f], capture_output=True, text=True, env=dict(os.environ, MATHDB_CFG=str(td / 'CFG')))
    out = (td / 'fig' / f'{f}.tex').read_text(encoding='utf-8') if (td / 'fig' / f'{f}.tex').exists() else 'LỖI: ' + (r.stdout + r.stderr)[-600:]
    shutil.rmtree(td, ignore_errors=True)
    return {'tex': [l for l in out.split('\n') if not l.startswith('%')], 'lien_dut': [l.strip() for l in r.stdout.split('\n') if ' khe)' in l]}


def run_dung(d, ca):
    """[12c] ca dung.py: gói nhỏ (main.tex + media/fig + cfg/) -> `dung.py goi_y|ve` -> {mã thoát, dòng in (bỏ đường dẫn tạm), fig/F.tex, figplan, dung.yaml}"""
    td = pathlib.Path(tempfile.mkdtemp(prefix='kt_dung_')); shutil.copytree(d / 'goi', td, dirs_exist_ok=True); shutil.copy(T / 'mathdb.sty', td)
    (td / 'cfg').mkdir(exist_ok=True)   # [16a] zip không giữ thư mục rỗng: ca goi_y không có cfg/ sẵn
    cmd = [sys.executable, str(T / 'dung.py'), ca.get('lenh', 've'), str(td), '--cfg', str(td / 'cfg')] + ([ca['fig']] if ca.get('lenh', 've') == 've' and ca.get('fig') else [])
    r = subprocess.run(cmd, capture_output=True, text=True); out = {'ma_thoat': r.returncode, 'in': [l.replace(str(td), 'GOI').rstrip() for l in (r.stdout + r.stderr).split('\n') if l.strip()]}
    for f in (ca.get('fig') or '').split(','):
        if f and (td / 'fig' / f'{f}.tex').exists(): out[f] = (td / 'fig' / f'{f}.tex').read_text(encoding='utf-8').split('\n')
    for k in ('figplan.yaml', 'dung.yaml'):
        if ca.get('lenh') == 'goi_y' and (td / 'cfg' / k).exists(): out[k] = (td / 'cfg' / k).read_text(encoding='utf-8').replace(str(td), 'GOI').split('\n')   # [10a] dòng lenh có đường dẫn tạm
    shutil.rmtree(td, ignore_errors=True)
    return out


class chung_vao:
    """[24b] ca tầng 2 có `_chung.json`: chép file dùng chung (kiemthu/chung/) vào ca trước khi chạy, xóa sau khi chạy."""
    def __init__(self, d): self.d, self.da = d, []
    def __enter__(self):
        jp = self.d / '_chung.json'
        if jp.exists():
            for rel, ten in json.loads(jp.read_text(encoding='utf-8')).items():
                q = self.d / rel; src = K / 'chung' / ten
                if not src.exists(): raise RuntimeError(f'thiếu file dùng chung kiemthu/chung/{ten} (zip đóng thiếu?)')
                if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, q); self.da.append(q)
        return self.d
    def __exit__(self, *e):
        for q in self.da: q.unlink(missing_ok=True)


def tang2(only, cap):
    res = []
    for d in sorted(p for p in (K / 'hinh').iterdir() if p.is_dir()) if (K / 'hinh').exists() else []:
        if only and d.name not in only: continue
        try:
          with chung_vao(d):
            ca = json.loads((d / 'ca.json').read_text(encoding='utf-8')); f = ca.get('fig')
            if ca.get('loai') == 'g0':        # [06p] cửa chặn G0
                got = json.dumps(run_g0(d, f), ensure_ascii=False, indent=1); ref = (d / 'chuan.json').read_text(encoding='utf-8') if (d / 'chuan.json').exists() else ''
                if d.name in cap: (d / 'chuan.json').write_text(got, encoding='utf-8'); res.append((d.name, 'GHI CHUẨN', '')); continue
                res.append((d.name, 'KHỚP', '') if got == ref else (d.name, 'KHÁC', diff(ref, got))); continue
            if ca.get('loai') == 'dung':      # [12c] dựng theo đề (dung.py goi_y / ve)
                got = json.dumps(run_dung(d, ca), ensure_ascii=False, indent=1); ref = (d / 'chuan.json').read_text(encoding='utf-8') if (d / 'chuan.json').exists() else ''
                if d.name in cap: (d / 'chuan.json').write_text(got, encoding='utf-8'); res.append((d.name, 'GHI CHUẨN', '')); continue
                res.append((d.name, 'KHỚP', '') if got == ref else (d.name, 'KHÁC', diff(ref, got))); continue
            if ca.get('loai') == 'g0_spec':   # [11b] file khai YAML -> TikZ
                got = json.dumps(run_g0spec(d, f), ensure_ascii=False, indent=1); ref = (d / 'chuan.json').read_text(encoding='utf-8') if (d / 'chuan.json').exists() else ''
                if d.name in cap: (d / 'chuan.json').write_text(got, encoding='utf-8'); res.append((d.name, 'GHI CHUẨN', '')); continue
                res.append((d.name, 'KHỚP', '') if got == ref else (d.name, 'KHÁC', diff(ref, got))); continue
            if ca.get('loai') == 'kiemke':    # [07i] kiểm kê mực gốc chưa có trong bản vẽ
                got = json.dumps(run_kiemke(d, f), ensure_ascii=False, indent=1); ref = (d / 'chuan.json').read_text(encoding='utf-8') if (d / 'chuan.json').exists() else ''
                if d.name in cap: (d / 'chuan.json').write_text(got, encoding='utf-8'); res.append((d.name, 'GHI CHUẨN', '')); continue
                res.append((d.name, 'KHỚP', '') if got == ref else (d.name, 'KHÁC', diff(ref, got))); continue
            if ca.get('loai') == 'cautruc':   # [06l] so cấu trúc: ảnh gốc + cấu trúc bản mới -> danh sách LỖI/QA
                got = json.dumps(run_cautruc(d, f), ensure_ascii=False, indent=1); ref = (d / 'chuan.json').read_text(encoding='utf-8') if (d / 'chuan.json').exists() else ''
                if d.name in cap: (d / 'chuan.json').write_text(got, encoding='utf-8'); res.append((d.name, 'GHI CHUẨN', '')); continue
                res.append((d.name, 'KHỚP', '') if got == ref else (d.name, 'KHÁC', diff(ref, got))); continue
            got = build_fig(d, f); ref = (d / 'chuan.tex').read_text(encoding='utf-8')
            if d.name in cap: (d / 'chuan.tex').write_text(got, encoding='utf-8'); res.append((d.name, 'GHI CHUẨN', '')); continue
            res.append((d.name, 'KHỚP', '') if got == ref else (d.name, 'KHÁC', diff(ref, got)))
        except Exception as e:
            res.append((d.name, 'LỖI', str(e)[:400]))
    return res


def tang3(only, cap):
    import hoiquy
    res, co = [], set()
    for d in sorted(p for p in hoiquy.H.iterdir() if (p / 'ca.json').exists()):
        co.add(json.loads((d / 'ca.json').read_text(encoding='utf-8')).get('loai', '?'))
        if only and d.name not in only: continue
        st, msg = hoiquy.run_case(d.name, None, d.name in cap)
        res.append((d.name, st, '' if st in ('KHỚP', 'GHI CHUẨN') else msg))
    return res, [l for l in LOAI if l not in co]


def tang4(only, cap):
    """[31q] mathdb.sty: cong thuc ngan DAU DOAN + dau cham khong duoc roi xuong hang rieng (loi 31p)."""
    r = []
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); shutil.copy(pathlib.Path(__file__).resolve().parent / 'mathdb.sty', d / 'mathdb.sty')
        (d / 'a.tex').write_text('\\documentclass[12pt]{article}\\usepackage{amsmath,fontspec}\\usepackage{mathdb}\\begin{document}\n'
            'Ta c\u00f3:\n\n\\(h\'(x)=4x^3-6x\\).\n\n\\(F\\left( x \\right)\\) li\u00ean t\u1ee5c t\u1ea1i \\(x=2\\).\n\\end{document}\n', encoding='utf-8')
        subprocess.run(['xelatex', '-interaction=nonstopmode', 'a.tex'], cwd=d, capture_output=True)
        txt = subprocess.run(['pdftotext', '-layout', 'a.pdf', '-'], cwd=d, capture_output=True, text=True).stdout
        lone = [l for l in txt.splitlines() if l.strip() == '.']
        two = 'F' in txt and '. ' not in txt
        r.append(('sty_dau_cham_dau_doan', 'KHỚP' if not lone else 'KHÁC', '' if not lone else f'{len(lone)} hàng chỉ có dấu "."'))
        mid = [l for l in txt.splitlines() if l.strip().startswith('F') and 'liên' not in l and 'x' in l and len(l.strip()) < 12]
        r.append(('sty_cong_thuc_dau_doan_khong_tach', 'KHỚP' if not mid else 'KHÁC', '' if not mid else 'công thức đầu đoạn đứng riêng một hàng'))
    return r


def tang5(only, cap):
    """[10c] kịch bản model cấp thấp (kichban.py) trên hoiquy/4_4"""
    import kichban; return kichban.main()


def _mot(args):
    t, name, cap = args
    return (tang1 if t == '1' else tang2)({name}, cap)


def song_song(t, only, cap, jobs):
    """[25g] tầng 1/2 theo từng ca, mỗi ca một tiến trình con (ca độc lập: thư mục tạm riêng); ca nặng chạy trước để cân tải"""
    from concurrent.futures import ProcessPoolExecutor
    if t == '1': names = sorted({p.stem if p.suffix == '.json' else p.name for p in (K / 'nho').iterdir()}) if (K / 'nho').exists() else []
    else: names = sorted(p.name for p in (K / 'hinh').iterdir() if p.is_dir()) if (K / 'hinh').exists() else []
    if only: names = [n for n in names if n in only]
    if t == '2': names.sort(key=lambda n: (0 if n.startswith('dung_') else 1 if '_g0_' in n else 2, n))
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        res = [r for rs in ex.map(_mot, [(t, n, cap) for n in names], chunksize=8 if t == '1' else 1) for r in rs]
    return sorted(res, key=lambda r: r[0])


def _tang_im(t, only, cap):
    """[18b] chạy một tầng trong tiến trình con, gom chữ in ra để in sau (tầng 5 chạy song song với tầng 3)."""
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): r = {'3': tang3, '5': tang5}[t](only, cap)
    return r, buf.getvalue()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--tang', default='1,2,3,4,5'); ap.add_argument('--ca'); ap.add_argument('--cap-nhat')
    ap.add_argument('--jobs', type=int, default=os.cpu_count() or 1); ap.add_argument('--dem', action='store_true')
    a = ap.parse_args()
    if not a.dem: os.environ['MATHDB_KHOP_DEM'] = '0'          # [25g] kiểm đường tính thật, không lấy kết quả khớp từ cache
    os.environ['MATHDB_KHO'] = tempfile.mkdtemp(prefix='kt_kho_')   # [25c] tắt kho hình: ca kiểm thử không được phụ thuộc hình đã lưu
    import deps_check                                           # [13e] thiếu gói/chương trình -> dừng, không báo nhầm thành ca KHÁC/LỖI (P2: 6 ca do thiếu sympy)
    if deps_check.main(): sys.exit('KIỂM THỬ: DỪNG — môi trường thiếu (xem dòng trên), cài rồi chạy lại')
    only = set(a.ca.split(',')) if a.ca else set(); cap = set(a.cap_nhat.split(',')) if a.cap_nhat else set()
    if cap: only |= cap
    tangs = a.tang.split(','); bad = 0; thieu = []
    nen5 = None
    for t, fn in (('1', tang1), ('2', tang2), ('3', tang3), ('4', tang4), ('5', tang5)):
        if t not in tangs: continue
        if t == '3' and a.jobs > 1 and '5' in tangs:   # [18b] tầng 5 (kịch bản) chạy nền cùng lúc tầng 3 (sau tầng 1–2): ~220 s -> ~110 s
            from concurrent.futures import ProcessPoolExecutor
            ex5 = ProcessPoolExecutor(max_workers=1); nen5 = ex5.submit(_tang_im, '5', only, cap)
        if t == '5' and nen5 is not None:
            r, chu = nen5.result(); ex5.shutdown(); print(chu, end='')
        else:
            r = song_song(t, only, cap, a.jobs) if t in ('1', '2') and a.jobs > 1 else fn(only, cap)
        if t == '3': r, thieu = r
        ok = sum(1 for _, s, _ in r if s in ('KHỚP', 'GHI CHUẨN'))
        print(f'Tầng {t}: {ok}/{len(r)} KHỚP')
        for name, s, m in r:
            if s not in ('KHỚP',):
                print(f'  [{s}] {name}' + ('\n    ' + m.replace('\n', '\n    ') if m else ''))
                if s in ('KHÁC', 'LỖI'): bad += 1
    if '3' in tangs and thieu: print('Loại tài liệu CHƯA có ca đầy đủ (tầng 3): ' + ', '.join(thieu) + ' — chưa kiểm từ đầu tới cuối cho loại này')
    print('KIỂM THỬ:', 'ĐẠT' if not bad else f'{bad} ca KHÁC/LỖI')
    try:   # [14c] khóa chuẩn: ca bị xóa/sửa, chuẩn ghi lại, khóa miễn mới, hằng số đổi so với bản đã push -> người dùng duyệt
        import khoa_chuan; _o, _k = khoa_chuan.dong(os.environ.get('MATHDB_CLONE')); print('\n'.join(_o))
    except Exception as e: _k = 0; print(f'KHÓA CHUẨN: không so được ({e})')
    if bad:
        print('MODEL_CAN_LAM: xem diff; ngoài ý muốn -> sửa bản vá; thay đổi cố ý + người dùng duyệt -> kiemthu.py --cap-nhat TÊN, ghi lý do vào MANIFEST')
        sys.exit(1)
    if _k == 2: sys.exit(2)   # [14c] 5 tầng ĐẠT nhưng còn mục chờ người dùng duyệt -> chưa push


if __name__ == '__main__': main()
