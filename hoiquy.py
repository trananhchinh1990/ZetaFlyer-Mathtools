#!/usr/bin/env python3
"""hoiquy.py — [31i] BỘ HỒI QUY: chạy lại các đề mẫu bằng bộ công cụ hiện tại, so với kết quả chuẩn đã duyệt.
Mỗi lần vá công cụ phải chạy (SKILL mục 0): kết quả khác chuẩn = bản vá đã đổi đầu ra -> sửa bản vá, hoặc (nếu thay đổi là
cố ý và người dùng đã duyệt) `--cap-nhat` để ghi chuẩn mới, và ghi lý do vào MANIFEST.

Dùng:
  python3 hoiquy.py [--ca 4_4,...] [--cap-nhat]          # nguồn lấy trong zip công cụ: hoiquy/<ca>/nguon/<ca>.docx, .pdf
  python3 hoiquy.py --kiem                               # [31j] liệt kê ca, dung lượng, kiểm đủ file (không chạy)
  Quy trình làm việc chỉ có 3 file (zip công cụ, docx, pdf) -> nguồn đề mẫu NẰM TRONG zip công cụ (31j), không tải thêm.
  [31l] Tầng 3 của kiemthu.py: MỖI LOẠI tài liệu (de_thi / ly_thuyet / bai_tap, scan.loai_tai_lieu) đúng 1 ca đầy đủ;
  ca mới cùng loại THAY ca cũ. Kiểm theo tính năng (không giới hạn số ca): kiemthu/ + taomau.py. Thêm/thay ca đầy đủ (đề vừa
  chuyển, người dùng đã duyệt gói; chọn đề ngắn nhất của loại đó): `--them <ca> --docx F --pdf F --cfg CFG --goi OUT/<P>_V2 --prefix P --code C --mo-ta '…'`
  (chép nguồn + cfg + checklist rồi ghi chuẩn); vượt giới hạn -> máy từ chối, in ca nên thay.
Ca mẫu: hoiquy/<ca>/  = nguon/ (docx + pdf GỐC, không nén lại: mã băm nguồn nằm trong main.tex),
                        cfg/ (db.py, fixes.yaml, figplan.yaml, spec, rules…; spec ghi image_dir: ../out/<prefix>_V2/media/fig)
                        ca.json (prefix, code, mo_ta), CHECKLIST.yaml (checklist hình đã duyệt), chuan.json + chuan_main.tex.
So: main.tex của gói giao (bỏ dòng %[built_at]), từng fig/*.tex, danh sách ID + đáp án, số trang.
Mã thoát: 0 = mọi ca có nguồn đều KHỚP · 1 = có ca KHÁC/lỗi · 2 = không ca nào chạy được (thiếu nguồn).
"""
import argparse, difflib, hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile, zipfile

T = pathlib.Path(__file__).resolve().parent
H = T / 'hoiquy'
MAX_MB_CA = 4.0   # [31l] mỗi loại tài liệu 1 ca (de_thi, ly_thuyet, bai_tap); cảnh báo khi một ca > 4 MB


def snapshot(zp, prefix):
    z = zipfile.ZipFile(zp); root = prefix + '_V2/'
    main = z.read(root + 'main.tex').decode('utf-8')
    main = '\n'.join(l for l in main.split('\n') if not l.startswith('%[built_at'))
    figs = {pathlib.Path(n).name: hashlib.sha256(z.read(n)).hexdigest()[:16] for n in z.namelist()
            if n.startswith(root + 'fig/') and n.endswith('.tex')}
    ans = re.findall(r'\\begin\{ex\}\{([^}]*)\}(?:\n%\[(?!answer:)[^\n]*)*\n%\[answer: ([^\]]*)\]', main)
    return {'main_sha': hashlib.sha256(main.encode()).hexdigest()[:16], 'figs': figs, 'answers': dict(ans),
            'n_records': main.count('\\begin{ex}')}, main


def _dem(r):   # [14c] số dòng onepass in ra, bỏ dòng deps_check (đổi theo môi trường, không theo tool)
    return sum(1 for l in (r.stdout + r.stderr).splitlines() if not l.startswith('deps_check'))


def run_case(ca, src, cap):
    d = H / ca; meta = json.loads((d / 'ca.json').read_text(encoding='utf-8'))
    src = src or (d / 'nguon')
    docx, pdf = src / f'{ca}.docx', src / f'{ca}.pdf'
    if not (docx.exists() and pdf.exists()): return 'LỖI', f'thiếu {docx.name}/{pdf.name} trong {src} (zip công cụ không đủ — đóng lại từ bộ trước)'
    w = pathlib.Path(tempfile.mkdtemp(prefix=f'hq_{ca}_'))
    shutil.copytree(d / 'cfg', w / 'cfg'); (w / 'out').mkdir()
    base = [sys.executable, str(T / 'onepass.py'), str(docx), str(pdf), str(w / 'out'), '--code', meta['code'],
            '--dir', str(w / 'cfg'), '--prefix', meta['prefix']]
    r = subprocess.run(base, capture_output=True, text=True); n_in = _dem(r)   # [14c] số dòng onepass in ra (≈ token model đọc)
    zp = w / 'out' / (meta['prefix'] + '_V2.zip')
    if r.returncode == 2 and not zp.exists() and (d / 'CHECKLIST.yaml').exists():          # dừng chờ duyệt hình -> dùng checklist đã duyệt
        q = w / 'out' / (meta['prefix'] + '_V2') / 'QA' / 'figflow'; q.mkdir(parents=True, exist_ok=True)
        shutil.copy(d / 'CHECKLIST.yaml', q / 'CHECKLIST.yaml')
        r = subprocess.run(base + ['--hinh'], capture_output=True, text=True); n_in += _dem(r)
    zp = w / 'out' / (meta['prefix'] + '_V2.zip')
    if r.returncode not in (0, 2, 3) or not zp.exists():   # [10a] 2 = gói xong, chờ người dùng (nhóm 2/hình để ảnh); 3 = gói xong, còn lint
        return 'LỖI', 'onepass thoát %d:\n%s' % (r.returncode, (r.stdout + r.stderr)[-1500:])
    snap, main = snapshot(zp, meta['prefix'])
    dp = d / 'dong_in.json'                                  # [14c] chặn đầu ra phình: tăng quá max(3 dòng, 10%) -> KHÁC
    if cap or not dp.exists(): dp.write_text(json.dumps({'onepass_dong': n_in}), encoding='utf-8'); n_ref = n_in
    else: n_ref = json.loads(dp.read_text(encoding='utf-8'))['onepass_dong']
    cp = d / 'chuan.json'
    if cap or not cp.exists():
        cp.write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding='utf-8')
        (d / 'chuan_main.tex').write_text(main, encoding='utf-8')
        q = w / 'out' / (meta['prefix'] + '_V2') / 'QA' / 'figflow' / 'CHECKLIST.yaml'
        if q.exists(): shutil.copy(q, d / 'CHECKLIST.yaml')
        return 'GHI CHUẨN', f"{snap['n_records']} record, {len(snap['figs'])} hình"
    ref = json.loads(cp.read_text(encoding='utf-8')); diffs = []
    if snap['main_sha'] != ref['main_sha']:
        old = (d / 'chuan_main.tex').read_text(encoding='utf-8').split('\n') if (d / 'chuan_main.tex').exists() else []
        diffs.append('main.tex khác chuẩn:\n' + '\n'.join(list(difflib.unified_diff(old, main.split('\n'), 'chuẩn', 'mới', n=0, lineterm=''))[:40]))
    for f in sorted(set(ref['figs']) | set(snap['figs'])):
        if ref['figs'].get(f) != snap['figs'].get(f): diffs.append(f'fig/{f} khác chuẩn')
    for k in sorted(set(ref['answers']) | set(snap['answers'])):
        if ref['answers'].get(k) != snap['answers'].get(k):
            diffs.append(f"đáp án {k}: chuẩn {ref['answers'].get(k)!r} → mới {snap['answers'].get(k)!r}")
    if n_in > n_ref + max(3, n_ref // 10): diffs.append(f'đầu ra onepass dài hơn chuẩn: {n_ref} -> {n_in} dòng (token model đọc tăng)')
    shutil.rmtree(w, ignore_errors=True)
    return ('KHỚP', f"{snap['n_records']} record, {len(snap['figs'])} hình") if not diffs else ('KHÁC', '\n'.join(diffs))


def sizes():
    out = {}
    for d in sorted(p for p in H.iterdir() if (p / 'ca.json').exists()):
        out[d.name] = sum(f.stat().st_size for f in (d / 'nguon').glob('*') if f.is_file()) / 2 ** 20 if (d / 'nguon').exists() else 0.0
    return out


def kiem():
    """liệt kê ca + kiểm đủ file; mã 1 nếu thiếu hoặc vượt giới hạn."""
    sz, bad = sizes(), []
    for ca, mb in sz.items():
        d = H / ca; need = [d / 'nguon' / f'{ca}.docx', d / 'nguon' / f'{ca}.pdf', d / 'cfg' / 'db.py', d / 'chuan.json']
        miss = [str(p.relative_to(H)) for p in need if not p.exists()]
        mo = json.loads((d / 'ca.json').read_text(encoding='utf-8')).get('mo_ta', '')
        print(f'{ca}: {mb:.2f} MB' + (f' · THIẾU {miss}' if miss else ' · đủ') + (f' · {mo}' if mo else ''))
        if miss: bad.append(ca)
    loais = [json.loads((H / c / 'ca.json').read_text(encoding='utf-8')).get('loai', '?') for c in sz]
    print(f'Tổng: {len(sz)} ca đầy đủ ({", ".join(loais)}), nguồn {sum(sz.values()):.2f} MB')
    dup = {l for l in loais if loais.count(l) > 1}
    if dup: print('HAI CA CÙNG LOẠI', dup, '— giữ 1 ca mỗi loại'); return 1
    return 1 if bad else 0


def them(a):
    """thêm ca từ đề vừa chuyển trong phiên (nguồn = docx/pdf người dùng vừa tải; cfg = CFG của lượt đó)."""
    ca = a.them
    for k in ('docx', 'pdf', 'cfg', 'prefix', 'code'):
        if not getattr(a, k): print(f'LỖI: --them cần --{k}'); return 1
    sys.path.insert(0, str(T)); import scan                 # [31l] MỖI LOẠI tài liệu 1 ca đầy đủ: ca cùng loại -> THAY (không cộng dồn)
    loai = scan.loai_tai_lieu(json.loads((pathlib.Path(a.goi) / 'records.json').read_text(encoding='utf-8'))) if a.goi else (a.loai or '?')
    new = (pathlib.Path(a.docx).stat().st_size + pathlib.Path(a.pdf).stat().st_size) / 2 ** 20
    if new > MAX_MB_CA: print(f'CẢNH BÁO: nguồn {new:.2f} MB > {MAX_MB_CA} MB — nên chọn đề ngắn hơn cùng loại {loai}')
    for d0 in [p for p in H.iterdir() if (p / 'ca.json').exists() and p.name != ca]:
        if json.loads((d0 / 'ca.json').read_text(encoding='utf-8')).get('loai') == loai:
            print(f'thay ca cùng loại {loai}: {d0.name} -> {ca}'); shutil.rmtree(d0)
    d = H / ca
    if d.exists(): shutil.rmtree(d)
    (d / 'nguon').mkdir(parents=True)
    shutil.copy(a.docx, d / 'nguon' / f'{ca}.docx'); shutil.copy(a.pdf, d / 'nguon' / f'{ca}.pdf')
    cfg = pathlib.Path(a.cfg)
    shutil.copytree(cfg, d / 'cfg', ignore=shutil.ignore_patterns('nhap', '__pycache__', '*.png'))
    for y in (d / 'cfg').glob('*.yaml'):               # image_dir -> ../out/<prefix>_V2/media/fig (chạy trong thư mục tạm)
        t = y.read_text(encoding='utf-8')
        y.write_text(re.sub(r'(?m)^image_dir:.*$', f'image_dir: ../out/{a.prefix}_V2/media/fig', t), encoding='utf-8')
    (d / 'ca.json').write_text(json.dumps({'prefix': a.prefix, 'code': a.code, 'loai': loai, 'mo_ta': a.mo_ta}, ensure_ascii=False), encoding='utf-8')
    ck = pathlib.Path(a.goi) / 'QA' / 'figflow' / 'CHECKLIST.yaml' if a.goi else None   # checklist hình người dùng/model đã duyệt
    if ck and ck.exists(): shutil.copy(ck, d / 'CHECKLIST.yaml')
    st, msg = run_case(ca, None, True)
    print(f'[{st}] {ca}: {msg}')
    return 0 if st == 'GHI CHUẨN' else 1


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--nguon', help='(tùy chọn) thư mục nguồn khác; mặc định hoiquy/<ca>/nguon')
    ap.add_argument('--ca'); ap.add_argument('--cap-nhat', action='store_true'); ap.add_argument('--kiem', action='store_true')
    ap.add_argument('--them'); ap.add_argument('--docx'); ap.add_argument('--pdf'); ap.add_argument('--cfg'); ap.add_argument('--prefix'); ap.add_argument('--code')
    ap.add_argument('--mo-ta', default=''); ap.add_argument('--loai'); ap.add_argument('--goi', help='gói V2 của lượt đó (lấy CHECKLIST.yaml đã duyệt)')
    a = ap.parse_args()
    if a.kiem: sys.exit(kiem())
    if a.them: sys.exit(them(a))
    cas = a.ca.split(',') if a.ca else sorted(p.name for p in H.iterdir() if (p / 'ca.json').exists())
    res = {}
    for ca in cas:
        st, msg = run_case(ca, pathlib.Path(a.nguon).resolve() if a.nguon else None, a.cap_nhat); res[ca] = st
        print(f'[{st}] {ca}: {msg}')
    ran = [c for c, s in res.items() if s != 'BỎ QUA']
    bad = [c for c, s in res.items() if s in ('KHÁC', 'LỖI')]
    print('HỒI QUY: %d ca chạy, %d khớp/ghi chuẩn, %d KHÁC/LỖI, %d bỏ qua (thiếu nguồn)'
          % (len(ran), len(ran) - len(bad), len(bad), len(res) - len(ran)))
    if bad:
        print('MODEL_CAN_LAM: bản vá đổi đầu ra của %s — xem diff; nếu ngoài ý muốn: sửa bản vá; nếu cố ý và người dùng duyệt: '
              'hoiquy.py --nguon … --ca … --cap-nhat, ghi lý do vào MANIFEST' % ','.join(bad))
        sys.exit(1)
    if not ran: sys.exit(2)


if __name__ == '__main__': main()
