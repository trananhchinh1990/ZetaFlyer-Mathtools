#!/usr/bin/env python3
"""g0_dan.py [11b] — NGƯỜI DẪN ĐƯỜNG cho MỘT hình khối (g0), dành cho model cấp thấp: mỗi lần chạy máy tự làm mọi việc làm được,
dừng ở việc ĐẦU TIÊN cần model, in đúng hai dòng  MODEL_CAN_LAM: …  và  LỆNH TIẾP: …  (chép chạy). Không cần nhớ quy trình.

  python3 tools/g0_dan.py PKG FIG --cfg CFG [--kho THU_MUC_GOI_CU …]

Các bước (máy tự kiểm bước nào đã xong):
  1. figplan có dòng của hình (cat: sgk, g0: khoi, spec: g0/FIG.yaml, …)            — thiếu: in dòng mẫu để dán
  2. hình đã có script ở gói cũ? (hinh_trung.py)                                    — có: in phép quy đổi tọa độ
  3. máy tìm điểm -> CFG/soi/FIG_diem.yaml + ảnh FIG_diem.png (có lưới tọa độ)       — model đổi tên / xóa / thêm điểm
  4. soi trước -> tấm phóng ×6 + DANH SÁCH NÉT + CHÙM NÉT                            — biên bản CFG/soi/FIG_truoc.txt
  5. máy viết sẵn file khai CFG/g0/FIG.yaml (nét, chấm, nhãn điền trước)             — model điền `khung:` + `diem:` + chữ nhãn `?`
  6. figflow run (g0_spec dựng -> cautruc -> g0 -> soi sau -> nhãn -> kiểm kê)       — lỗi nào máy in đúng lỗi đó để sửa trong file khai
Mã thoát (thống nhất với onepass, 10a): 0 = hình đã qua mọi cửa máy; 1 = model làm việc vừa in (MODEL_CAN_LAM) rồi chạy LỆNH TIẾP."""
import math, pathlib, re, subprocess, sys
import yaml
T = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(T))
PY = sys.executable


def dung(viec, lenh, ma=2):
    print(f'\nMODEL_CAN_LAM: {viec}\nLỆNH TIẾP: {lenh}' ); sys.exit(1 if ma == 2 else ma)   # [10a] mã 2 chỉ dành cho CHỜ NGƯỜI DÙNG


def chay(*a):
    r = subprocess.run([PY, *map(str, a)], capture_output=True, text=True)
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def khai_mau(pkg, F, cfg, D):
    """file khai điền trước: nét (cặp điểm có mực ≥ 0,6, bỏ đoạn đi qua điểm khác và nét thua trong chùm), chấm, nhãn (chữ để `?`)"""
    import cv2, soi_truoc as ST, khung
    png = pkg / 'media' / 'fig' / f'{F}.png'; im = cv2.imread(str(png)); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); W = im.shape[1]
    ks = list(D); ph = {}

    def cach_dt(p, a, b): return abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / (math.dist(a, b) or 1)

    def giua(p, a, b): return cach_dt(p, a, b) < 3.5 and min(math.dist(p, a), math.dist(p, b)) > 12 and (p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1]) > 0 and (p[0] - b[0]) * (a[0] - b[0]) + (p[1] - b[1]) * (a[1] - b[1]) > 0
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            if math.dist(D[a], D[b]) < 20 or any(giua(D[c], D[a], D[b]) for c in ks if c not in (a, b)): continue
            v = ST.phu(g, D[a], D[b])
            if v >= 0.6: ph[(a, b)] = v
    net = []
    for (a, b), v in sorted(ph.items(), key=lambda kv: -kv[1]):
        thua = False
        for x, y in ((a, b), (b, a)):
            g0 = math.atan2(D[y][1] - D[x][1], D[y][0] - D[x][0])
            for (c, d), v2 in ph.items():
                if x not in (c, d) or {c, d} == {a, b}: continue
                z = d if c == x else c
                dg = abs((math.atan2(D[z][1] - D[x][1], D[z][0] - D[x][0]) - g0 + math.pi) % (2 * math.pi) - math.pi)
                if math.degrees(dg) < 4 and cach_dt(D[z], D[x], D[y]) >= 2.5 and v2 - v >= 0.10: thua = True
        if not thua: net.append((a, b, v))
    kt = {}
    try: kt = khung.tach(png, None, True)
    except Exception as e: print(f'(khung.tach lỗi: {e})')
    wpt = khung._wpt(pkg, F) or W * 0.75
    cham = [k for k in ks if any(math.dist(D[k], (c['x'], c['y'])) <= 6 for c in kt.get('cham', []))]
    def co_dau(g, n):                                                     # khe giữa hai mảnh có mực (dấu − / +) -> cùng một biểu thức
        y_ = int((g['y'] + n['y']) / 2); x0_, x1_ = int(g['bbox'][2]) + 1, int(n['bbox'][0]) - 1
        if x1_ <= x0_: return True
        return bool((g_dan[max(0, y_ - 2):y_ + 3, x0_:x1_] < 150).sum() >= 2)
    g_dan = g
    ns_ = sorted([dict(n) for n in kt.get('nhan', [])], key=lambda n: n['bbox'][0]); gop = []   # [12i] gộp mảnh cùng dòng (nhãn dài "a − b") -> tâm cả nhãn
    for n in ns_:
        g = next((g for g in gop if abs(g['y'] - n['y']) < 0.4 * max(g['h'], n['h']) and 0 <= n['bbox'][0] - g['bbox'][2] < 1.6 * max(g['h'], n['h']) and (n['bbox'][0] - g['bbox'][2] < 0.7 * max(g['h'], n['h']) or co_dau(g, n))
                  and 0.6 < n['h'] / max(1, g['h']) < 1.7), None)
        if g: g['bbox'] = [min(g['bbox'][0], n['bbox'][0]), min(g['bbox'][1], n['bbox'][1]), max(g['bbox'][2], n['bbox'][2]), max(g['bbox'][3], n['bbox'][3])]; g['h'] = max(g['h'], n['h']); g['manh'] = g.get('manh', 1) + 1; g['chac'] = g.get('chac') or n.get('chac'); g['x'] = (g['bbox'][0] + g['bbox'][2]) / 2; g['y'] = (g['bbox'][1] + g['bbox'][3]) / 2
        else: gop.append(n)
    gop = [n for n in gop if n.get('chac')]
    # [10c] MÁY đặt chữ nhãn = tên điểm đo gần nhất (≤ 4 chiều cao chữ, mỗi điểm một nhãn, cặp gần nhất trước); còn "?" = model xem
    ten_ = {}
    for dd, i, k in sorted((math.dist((n['x'], n['y']), D[k]), i, k) for i, n in enumerate(gop) for k in D if not str(k).startswith('P')):
        if dd <= 4 * max(gop[i]['h'], 8) and i not in ten_ and k not in ten_.values(): ten_[i] = k
    yv_ = lambda x: '"%s"' % x if "'" in str(x) else str(x)   # noqa: E731
    nhan = [f'    - [{yv_(ten_[i]) if i in ten_ else chr(34) + "?" + chr(34)}, [{n["x"]:.0f}, {n["y"]:.0f}], {max(7.0, n["h"] * wpt / W / 0.70):.1f}]'
            + (f'   # MÁY: gần điểm {ten_[i]}' if i in ten_ else '   # không gần điểm nào: chữ khác (điền) hay vết nét (xóa dòng)')
            + (f'; gộp {n["manh"]} mảnh cùng dòng — tách nếu là hai nhãn' if n.get('manh') else '') for i, n in enumerate(gop)]
    thieu_nhan = [k for k in D if not str(k).startswith('P') and k not in ten_.values()]
    if thieu_nhan: nhan.append(f'    # MÁY: điểm có tên chưa thấy nhãn trên gốc: {", ".join(map(str, thieu_nhan))} — gốc có chữ thì thêm dòng [tên, [x, y], cỡ pt]')
    L = [f'# {F}: file khai hình khối cho g0_spec.py — MÁY ĐIỀN TRƯỚC phần `ve:` từ ảnh gốc; MODEL điền `khung:`, `diem:` và chữ nhãn "?".',
         '# Cú pháp + mọi phép dựng: đầu tools/g0_spec.py. Mẫu đủ: tools/mau/g0_spec_2B_FIG003_example.yaml (lăng trụ), tools/mau/g0_spec_2B_FIG006_example.yaml (trụ).',
         '# Số đo điểm đọc từ CFG/soi/' + F + '_diem.yaml (không chép lại vào đây).',
         'hang: {r2: sqrt(2), r3: sqrt(3)}',
         '# --- KHUNG: ảnh của 3 trục đơn vị. Lăng trụ / hộp: goc = một đỉnh đáy; e1, e2 = [đỉnh đó, đỉnh đáy kề, độ dài cạnh theo đề]; e3 = [chân, đỉnh trên, chiều cao].',
         '#     Trụ / nón: goc = tâm đáy; e1 = [nửa trục ngang elip đáy, 0]; e2 = [0, nửa trục đứng elip đáy]; e3 = [tâm đáy, tâm miệng/đỉnh, 1].',
         'khung: TODO      # vd. {goc: A, e1: [A, B, 1], e2: [A, D, 1], e3: [A, Ap, 1]}',
         '# --- DIEM: dựng theo QUAN HỆ (không gõ tọa độ ảnh). Đỉnh đáy: dat; đỉnh trên: tinh_tien; điểm trên cạnh: tren_dt; chân đường cao: chan_mp;',
         '#     điểm tự do trong một mặt: nang; giao trục với thiết diện: giao_dt_mp. Mỗi mặt phẳng dùng tới phải khai {mp: tên, qua: [3 điểm]}.',
         'diem: TODO       # vd. [{ten: A, dat: [0, 0, 0]}, {ten: B, dat: [1, 0, 0]}, {mp: day, qua: [A, B, D]}, …]',
         've:',
         '  # miền tô: thêm {to: [đỉnh…], xam_cua: "#mã màu gốc"} (mã màu: chạy tools/khung.py); vùng gạch: {soc: [đỉnh…], goc: […], cach: …}',
         '  # NÉT máy thấy trên gốc (mực ≥ 0,6; liền/đứt máy tự đo khi dựng). Xóa nét sai, thêm nét thiếu, gộp nét gấp khúc A-B-C nếu muốn:']
    L += [f'  - {{net: {a}-{b}}}      # mực {v:.2f}' for a, b, v in sorted(net)]
    if cham: L.append(f'  - {{cham: [{", ".join(cham)}], r: 1.6}}')
    if nhan: L += ['  - nhan:        # ĐIỀN chữ thay "?" (chữ toán LaTeX: A, "A\'", "S(x)", "\\\\alpha"); xóa dòng không phải nhãn'] + nhan
    L += ['  # dấu góc vuông: {goc_vuong: [đỉnh góc, điểm trên cạnh 1, điểm trên cạnh 2], s: dài px}; trục có mũi: {mui_ten: [P, Q]}; cung elip: {elip: tên đường tròn, tu: 0, den: 180}']
    try:   # [10c] MÁY điền khung + diem từ khối và quan hệ của đề (khoi_de); model chỉ kiểm tên đỉnh khớp tên điểm đo trong CFG/soi/F_diem.yaml
        import khoi_de, cfg_yaml
        _, vb = khoi_de.van_ban_hinh(pkg, F); kg = khoi_de.khung_g0(vb); _, dg = khoi_de.quan_he(vb)
        g0_ = (cfg_yaml.doc(cfg / 'figplan.yaml').get(F) or {}).get('g0')
    except (Exception, SystemExit): kg, dg, g0_ = None, [], None
    yv = lambda x: '"%s"' % x if "'" in str(x) else str(x)   # noqa: E731  tên có dấu ′ đặt trong nháy
    if kg:
        K, X, loai, dinh = kg
        L[L.index(next(l for l in L if l.startswith('khung: TODO')))] = (
            f'khung: {{goc: {yv(K["goc"])}, e1: [{yv(K["e1"][0])}, {yv(K["e1"][1])}, 1], e2: [{yv(K["e2"][0])}, {yv(K["e2"][1])}, 1], e3: [{yv(K["e3"][0])}, {yv(K["e3"][1])}, 1]}}'
            f'   # MÁY: khung affine từ 3 cạnh qua {K["goc"]} của {loai} {"".join(dinh)} (đỉnh đo trong CFG/soi/{F}_diem.yaml phải mang đúng các tên này)')
        di = [f'  - {{ten: {yv(q)}, dat: {c}}}' for q, c in X if c is not None]
        tu_do = [q for q, c in X if c is None]
        if tu_do: di += [f'  - {{mp: day, qua: [{", ".join(yv(q) for q, c in X[:3])}]}}'] + [f'  - {{ten: {yv(q)}, nang: day}}   # đỉnh đáy đề không cho quan hệ -> lấy chỗ đo' for q in tu_do]
        di += ['  - {' + ', '.join(f'{k}: ' + (f'[{", ".join(yv(z) for z in x)}]' if isinstance(x, list) else yv(x)) for k, x in d.items()) + '}   # MÁY đọc từ đề' for d in dg]
        L[L.index(next(l for l in L if l.startswith('diem: TODO')))] = 'diem:             # MÁY điền: đỉnh khối (tọa độ trong khung) + điểm đề định nghĩa; thêm điểm còn thiếu theo cùng cú pháp\n' + '\n'.join(di)
    elif g0_ == 'phang':
        L[L.index(next(l for l in L if l.startswith('khung: TODO')))] = 'khung: phang      # MÁY: hình phẳng — tọa độ = px ảnh gốc'
        if dg: L[L.index(next(l for l in L if l.startswith('diem: TODO')))] = 'diem:             # mỗi điểm đo: - {ten: P}; MÁY đọc từ đề:\n' + '\n'.join('  - {' + ', '.join(f'{k}: ' + (f'[{", ".join(yv(z) for z in x)}]' if isinstance(x, list) else yv(x)) for k, x in d.items()) + '}' for d in dg)
    p = cfg / 'g0' / f'{F}.yaml'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text('\n'.join(L) + '\n', encoding='utf-8')
    return p, len(net), len(nhan)


def main():
    if len(sys.argv) < 3 or '--cfg' not in sys.argv: sys.exit(__doc__)
    pkg, F = pathlib.Path(sys.argv[1]), sys.argv[2]; cfg = pathlib.Path(sys.argv[sys.argv.index('--cfg') + 1])
    kho = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--kho']
    lai = f'python3 {T / "g0_dan.py"} {pkg} {F} --cfg {cfg}' + ''.join(f' --kho {k}' for k in kho)
    wd = pkg / 'QA' / 'figflow' / 'work' / F; import os as _os; _os.environ.setdefault('MATHDB_CFG', str(cfg))   # [12i] khung._wpt đọc CFG/kich_thuoc.yaml
    if not (pkg / 'media' / 'fig' / f'{F}.png').exists():                 # [12i] ảnh gốc .jpeg/.jpg/.gif: máy tạo bản .png cùng tên để các công cụ đo đọc (ảnh gốc giữ nguyên)
        kh_ = [q for q in (pkg / 'media' / 'fig').glob(f'{F}.*') if q.suffix.lower() in ('.jpeg', '.jpg', '.gif', '.bmp', '.tif', '.tiff')]
        if not kh_: sys.exit(f'không thấy ảnh gốc {pkg}/media/fig/{F}.*')
        from PIL import Image as _Im; _Im.open(kh_[0]).convert('RGB').save(pkg / 'media' / 'fig' / f'{F}.png'); print(f'(đã tạo {F}.png từ {kh_[0].name} cho công cụ đo)')
    # 1. figplan
    import cfg_yaml; fp = cfg / 'figplan.yaml'; plan = cfg_yaml.doc(fp)
    v = plan.get(F)
    if not v or not (v.get('g0') and (v.get('spec') or v.get('script'))):
        # [10c] MÁY tự ghi dòng figplan (trước: model xóa khối cũ + chép một dòng mẫu có `cau: "Ví dụ …"`, `qa_da_bao: true` ghi sẵn
        #       và quan_he_kiem ví dụ mang tên điểm thật -> model yếu chép nguyên, bỏ qua cửa báo QA)
        import khoi_de
        ma_, vb = khoi_de.van_ban_hinh(pkg, F)
        qh, _ = khoi_de.quan_he(vb); kh_ = khoi_de.khoi(vb)
        g0_ = 'khoi' if kh_ or re.search(r'hình\s+(?:chóp|hộp|lăng\s+trụ|trụ|nón|cầu|lập\s+phương)|tứ\s+diện|khối|không\s+gian|mặt\s+phẳng\s*\(', vb, re.I) else 'phang'
        dong = {'cat': 'sgk', 'g0': g0_, 'mau': 'toan', 'cau': (v or {}).get('cau') or ma_ or '?', 'spec': f'g0/{F}.yaml',
                'quan_he': ('; '.join(qh) if qh else 'TODO: dữ kiện hình của đề (máy không đọc được câu nào)'), 'quan_he_kiem': qh}
        for k in ('bo_chu', 'goc_sai', 'giu_loai_cu'):
            if (v or {}).get(k): dong[k] = v[k]
        plan[F] = dong
        fp.write_text(yaml.safe_dump(plan, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
        print(f'[1/6] máy ghi figplan {F}: g0: {g0_}, cau: {dong["cau"]}, quan_he_kiem đọc từ đề: {qh or "(không có)"}')
        if not qh:
            print('  (đề không có câu máy đọc được -> thêm quan_he_kiem theo cú pháp đầu tools/g0check.py nếu đề có quan hệ: thuộc, trung điểm, vuông góc…)')
        if g0_ == 'phang': print('  g0: phang -> file khai dùng `khung: phang` (máy ghi sẵn ở bước 5); sai (hình không gian) -> đổi `g0: khoi`')
        v = dong
    else: print(f'[1/6] figplan: có dòng {F}')
    # 2. hình trùng
    tr = cfg / 'soi' / f'{F}_trung.txt'
    if not tr.exists():
        rc, o = chay(T / 'hinh_trung.py', pkg, F, T / 'kiemthu' / 'hinh', pkg / 'media' / 'fig', *kho, '--cfg', cfg)   # [12i] + chính gói này (đề lặp hình)
        tr.parent.mkdir(parents=True, exist_ok=True); tr.write_text(o, encoding='utf-8')
    o = tr.read_text(encoding='utf-8')
    import re as _re                                                      # [12i] hình trùng trong gói có file khai sẵn -> máy quy đổi file điểm (model khỏi nhân tay)
    m_ = _re.search(r'^(0\.\d+)\s+\S*?(FIG\d+)\.png\s+<- RẤT CÓ THỂ.*\n\s+file khai SẴN[^\n]*\n\s+x_mới = ([-\d.]+)·x_cũ \+ ([-\d.]+) ;\s+y_mới = ([-\d.]+)·y_cũ \+ ([-\d.]+)', o, _re.M)
    fy0 = cfg / 'soi' / f'{F}_diem.yaml'
    if m_ and not fy0.exists():
        F2, ax, bx, ay, by = m_.group(2), *map(float, m_.groups()[2:])
        D2 = yaml.safe_load((cfg / 'soi' / f'{F2}_diem.yaml').read_text(encoding='utf-8')) or {}
        fy0.write_text(yaml.safe_dump({k: [round(ax * float(v[0]) + bx, 1), round(ay * float(v[1]) + by, 1)] for k, v in D2.items()}, allow_unicode=True, sort_keys=False), encoding='utf-8')
        A_ = lambda q: [round(ax * float(q[0]) + bx, 1), round(ay * float(q[1]) + by, 1)]
        la2 = lambda q: isinstance(q, list) and len(q) == 2 and all(isinstance(t, (int, float)) for t in q)
        def qd(x):                                                        # mọi cặp số [x, y] trong mục vẽ = tọa độ px -> quy đổi
            if la2(x): return A_(x)
            if isinstance(x, list): return [qd(t) for t in x]
            if isinstance(x, dict): return {k: (x[k] if k in ('s', 'n', 'mui', 'r', 'tu', 'den', 'goc') and not la2(x[k]) else qd(x[k])) for k in x}
            return x
        S2 = yaml.safe_load((cfg / 'g0' / f'{F2}.yaml').read_text(encoding='utf-8')) or {}
        kh2 = S2.get('khung')
        if isinstance(kh2, dict):
            for k in ('e1', 'e2', 'e3'):
                if la2(kh2.get(k)): kh2[k] = [round(ax * kh2[k][0], 3), round(ay * kh2[k][1], 3)]
            if la2(kh2.get('goc')): kh2['goc'] = A_(kh2['goc'])
        if S2.get('do'): S2['do'] = {k: A_(v) for k, v in S2['do'].items()}
        S2['ve'] = qd(S2.get('ve') or [])
        S2.pop('rong_pt', None); (cfg / 'g0' / f'{F}.yaml').write_text(f'# [12i] máy quy đổi từ {F2}.yaml (x×{ax:.4f}{bx:+.1f}, y×{ay:.4f}{by:+.1f})\n' + yaml.safe_dump(S2, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
        v2 = dict(plan.get(F2) or {}); v2['spec'] = f'g0/{F}.yaml'; v2.pop('soi_ghi_chu', None)
        if isinstance(v2.get('bo_chu'), dict): v2['bo_chu'] = {**v2['bo_chu'], 'vung': [A_(h[:2]) + A_(h[2:]) for h in v2['bo_chu']['vung']]}
        plan[F] = {**v2, **{k: x for k, x in (plan.get(F) or {}).items() if k in ('cau',)}}; fp.write_text(yaml.safe_dump(plan, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
        dung(f'hình {F} TRÙNG {F2} (đã làm): máy đã quy đổi điểm ({fy0}), file khai ({cfg / "g0" / (F + ".yaml")}) và dòng figplan theo x×{ax:.4f}{bx:+.1f}, y×{ay:.4f}{by:+.1f}. '
             f'Kiểm: chữ nhãn có khác {F2} không (đề khác có thể đổi tên/số), cỡ chữ (pt) — sửa nếu khác; rồi chạy tiếp.', lai)
    print('[2/6] hình trùng: ' + ('CÓ hình giống đã làm — quy đổi số đo từ script/file khai cũ theo phép dưới (không đo lại):\n' + o if 'CÙNG HÌNH' in o else 'không thấy hình giống trong kho'))
    # 3. điểm
    fy = cfg / 'soi' / f'{F}_diem.yaml'
    if not fy.exists():
        rc, o = chay(T / 'soi_truoc.py', pkg, F, '--cfg', cfg, '--tim'); print(o.strip().splitlines()[-1] if o.strip() else o)
        if not fy.exists(): sys.exit(f'soi_truoc --tim lỗi:\n{o[-600:]}')
        dung(f'mở ảnh {wd / (F + "_diem.png")} (chấm đỏ + tên P.., lưới 50 px có số). Sửa file {fy}:\n'
             f'  (a) ĐỔI TÊN mỗi P.. thành tên điểm của hình (chữ in trên hình: A, B, S, O…; đỉnh không có chữ: T1, T2…; chân đường cao: H; chấm trên trục: Xh, Xs);\n'
             f'  (b) XÓA dòng của điểm nhiễu (không phải đỉnh/giao/chấm của hình);\n'
             f'  (c) THÊM dòng cho điểm máy chưa thấy (đỉnh thiết diện, chân đường cao, giao nét đứt…): đọc tọa độ theo lưới, vd. `S2: [645, 390]` — lệch vài px không sao: cửa g0 (kính lúp soi.py) in `sửa do của P = (x; y)` thì chép đúng số đó vào file này.', lai)
    D = {str(k): (float(p[0]), float(p[1])) for k, p in (yaml.safe_load(fy.read_text(encoding='utf-8')) or {}).items()}
    conP = [k for k in D if re.fullmatch(r'P\d\d', k)]
    if conP:
        dung(f'{fy} còn {len(conP)} điểm chưa đổi tên ({", ".join(conP[:12])}{"…" if len(conP) > 12 else ""}) — đổi tên theo hình hoặc xóa dòng (ảnh: {wd / (F + "_diem.png")})', lai)
    if len(D) < 3: dung(f'{fy} mới có {len(D)} điểm — cần đủ các đỉnh của hình', lai)
    print(f'[3/6] điểm: {len(D)} điểm đã đặt tên')
    # 4. soi trước
    bb = cfg / 'soi' / f'{F}_truoc.txt'
    if not bb.exists() or bb.stat().st_mtime < fy.stat().st_mtime:
        rc, o = chay(T / 'soi_truoc.py', pkg, F, '--cfg', cfg)
        if rc or not bb.exists(): sys.exit(f'soi_truoc lỗi:\n{o[-800:]}')
    txt = bb.read_text(encoding='utf-8')
    print(f'[4/6] soi trước: biên bản {bb} — tấm phóng {wd}/{F}_soi_truoc_*.png')
    # 5. file khai
    if v.get('spec'):
        sp = cfg / v['spec']
        if not sp.exists():
            p, n, m = khai_mau(pkg, F, cfg, D)
            if p != sp: sp.parent.mkdir(parents=True, exist_ok=True); p.rename(sp)
            cn = txt[txt.index('CHÙM NÉT'):] if 'CHÙM NÉT' in txt else ''
            print(f'máy viết sẵn {sp}: {n} nét, {m} nhãn (chữ "?")\n' + cn.strip()[:1500])
            _s = sp.read_text(encoding='utf-8'); _con = []
            if re.search(r'(?m)^khung:\s*TODO', _s): _con.append('`khung:` (đề không nêu khối máy biết: theo mẫu tools/mau/g0_spec_2B_*_example.yaml)')
            else: _con.append('KIỂM `khung:` + `diem:` máy đã điền (tên đỉnh khớp tên trong CFG/soi/%s_diem.yaml; điểm đề định nghĩa đúng chưa)' % F)
            if re.search(r'(?m)^diem:\s*TODO', _s): _con.append('`diem:` (dựng điểm theo quan hệ của đề)')
            if '"?"' in re.sub(r'(?m)#.*$', '', _s): _con.append('chữ cho các nhãn còn "?"')
            dung(f'mở {sp}: ' + '; '.join(f'({chr(97 + k)}) {x}' for k, x in enumerate(_con))
                 + f'; ({chr(97 + len(_con))}) soát danh sách nét với hình gốc và bảng CHÙM NÉT ở trên (hai nét lệch < 4° từ một điểm: chỉ nét có số cao hơn là thật); thêm miền tô / dấu góc vuông nếu gốc có', lai)
        s = sp.read_text(encoding='utf-8')
        if re.search(r'(?m)^(khung|diem):\s*TODO', s) or '"?"' in re.sub(r'(?m)#.*$', '', s):
            dung(f'{sp} còn chỗ chưa điền (`khung: TODO` / `diem: TODO` / nhãn "?") — điền theo mẫu tools/mau/g0_spec_2B_FIG003_example.yaml', lai)
        print(f'[5/6] file khai: {sp}')
    else: print(f'[5/6] hình dùng script {v["script"]} (không dùng file khai)')
    # 6. figflow
    rc, o = chay(T / 'figflow.py', 'run', pkg, '--cfg', cfg, '--fig', F)
    ls_ = o.splitlines(); i0 = next((i for i, l in enumerate(ls_) if 'LỖI' in l), None)
    loi = [l for l in o.splitlines() if 'LỖI' in l or l.startswith('  - ') or 'g0_spec' in l]
    if rc or any('LỖI' in l for l in loi):
        # [12i] in TRỌN khối lỗi (trước: cắt 700 ký tự/dòng -> mất dòng "nét bản vẽ tại chỗ lỗi"); dòng dài tách theo "; " thành từng mục
        khoi = [l for l in (ls_[i0:] if i0 is not None else loi) if l.strip() and not l.startswith('figflow run:')]
        out_ = []
        for l in khoi:
            if len(l) > 400 and '; ' in l: out_ += [('  · ' if j else '') + x.strip() for j, x in enumerate(l.split('; '))]
            else: out_.append(l)
        print('\n'.join(x[:600] for x in out_[:60]) + (f'\n… (còn {len(out_) - 60} dòng)' if len(out_) > 60 else ''))
        dung('sửa ĐÚNG các lỗi máy in ở trên trong file khai / file điểm (lỗi có in sẵn số thì chép số; `CHÙM NÉT` -> đổi đầu mút nét; `SOI SAU … chưa có ghi chú` -> xem đúng các ô đó trong '
             f'{wd}/{F}_soi_sau_*.png rồi thêm soi_ghi_chu vào figplan; không nới ngưỡng, không khai miễn — cho là máy nhầm thì báo người dùng). Tra lỗi: python3 tra_loi.py "<dòng lỗi>".', lai)
    # [10c] điểm dựng theo quan hệ MÁY đọc từ đề mà lệch xa chỗ đo trên gốc: tên điểm đặt sai, hoặc đề/lời giải khác hình gốc
    #       (4_4 FIG001: lời giải "M là trung điểm BC", hình gốc M trên CD -> bản vẽ mất cạnh CD mà vẫn qua mọi cửa)
    try:
        import json as _j, khoi_de as _kd
        _st = _j.loads((pkg / 'QA' / 'figflow' / 'state.json').read_text(encoding='utf-8')).get(F, {})
        _inf = str(((_st.get('steps') or {}).get('script') or {}).get('info') or '')
        _, _dg = _kd.quan_he(_kd.van_ban_hinh(pkg, F)[1]); _may = {d['ten'] for d in _dg}
        _kt = __import__('cfg_yaml').doc(cfg / 'figplan.yaml').get(F, {}).get('qh_khac_goc') or {}
        import cv2 as _cv; _im = _cv.imread(str(pkg / 'media' / 'fig' / f'{F}.png')); _ng = max(20.0, 0.05 * math.hypot(*_im.shape[:2]))
        _xa = [(m.group(1), m.group(2), float(m.group(3))) for m in re.finditer(r'(?m)^(\S+): ([^\n·]*?) · lệch gốc ([\d.]+) px', _inf)
               if m.group(1) in _may and float(m.group(3)) > _ng and m.group(1) not in _kt]
    except Exception: _xa = []
    if _xa:
        for ten, cach, l in _xa: print(f'  ĐIỂM ĐỀ XA GỐC: {ten} ({cach.strip()}) lệch chỗ đo {l:.0f} px (ngưỡng {_ng:.0f})')
        dung('điểm dựng theo quan hệ máy đọc từ đề nằm xa chỗ đo trên gốc. (1) Tên điểm trong CFG/soi/%s_diem.yaml đặt sai -> sửa tên; '
             '(2) tên đúng mà đề/lời giải khác hình gốc -> soát lại `ve:` (nét khai theo gốc có còn đúng không, vd. cạnh bị mất) và BÁO NGƯỜI DÙNG như mục nhóm 2 '
             '(A = vẽ theo đề/lời giải, B = vẽ theo gốc: bỏ quan hệ đó trong figplan quan_he_kiem + file khai); sau khi báo, ghi figplan `qh_khac_goc: {%s: "đã báo người dùng"}`'
             % (F, _xa[0][0]), lai)
    print(f'[6/6] figflow run: {F} đã qua mọi cửa và cài fig/{F}.tex')
    print(f'\nXONG PHẦN MÁY. Còn: figflow.py compare {pkg} --cfg {cfg} -> chạy onepass, gửi PDF so sánh cho NGƯỜI DÙNG duyệt (model không chạy figflow duyet).'); sys.exit(0)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
