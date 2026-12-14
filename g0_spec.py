#!/usr/bin/env python3
"""g0_spec.py [11b] — DỰNG HÌNH KHỐI (g0) TỪ FILE KHAI YAML, model KHÔNG viết Python.
figplan:  FIG003: {cat: sgk, g0: khoi, mau: toan, spec: g0/FIG003.yaml, quan_he: "…", quan_he_kiem: […]}
figflow tự gọi `g0_spec.py PKG FIG` (đọc CFG/figplan.yaml -> spec). Chạy riêng: MATHDB_CFG=CFG python3 tools/g0_spec.py PKG FIG

File khai (mẫu đủ: mau/g0_spec_2B_FIG003_example.yaml, mau/g0_spec_2B_FIG006_example.yaml):
  rong_pt: 148.8                      # bề rộng in (pt); bỏ trống = lấy từ main.tex
  hang: {r2: sqrt(2), LH: 594-157}    # hằng số, biểu thức (sqrt sin cos tan pi radians); dùng lại ở mọi chỗ ghi số
  do:   {B1: [62, 572], …}            # SỐ ĐO px trên ảnh gốc theo tên điểm; bỏ trống = đọc CFG/soi/FIG_diem.yaml (soi_truoc --tim)
  khung: {goc: B3, e1: [B3, B1, r2], e2: [B3, B2, r2], e3: [0, -LH/r3]}
  khung: phang                        # [12i] hình PHẲNG (vectơ, tam giác trên mặt giấy): tọa độ = px ảnh; `- {ten: O}` = điểm đặt đúng chỗ đo,
                                      #       dựng thêm bằng tinh_tien / trung_diem / tren_dt / giao_dt … như hình khối
        # goc = tên điểm đo hoặc [x, y]; ei = [P, Q, k] (ảnh vectơ PQ chia k = ảnh của một đơn vị trục i) hoặc [dx, dy] px
  diem:                               # THEO THỨ TỰ; điểm trùng tên trong `do` tự lấy chỗ đo để máy so lệch (tắt: do: false)
    - {ten: B3, dat: [0, 0, 0]}                 tọa độ khai
    - {mp: day, qua: [B1, B2, B3]}              khai mặt phẳng        - {tron: day, tam: O, r: 1}      khai đường tròn (trong_mp: tên mặt, tùy chọn)
    - {ten: O, nang: day}                       điểm đo trên gốc, nâng vào mặt phẳng
    - {ten: Xh, vec: [O, [0, 0, r3]]}           O + vectơ             - {ten: T2, tinh_tien: [B2, B1, T1]}   B2 + vectơ B1T1
    - {ten: H, chan_mp: [T1, day]}              chân vuông góc xuống mặt phẳng      - {ten: K, chan_dt: [P, A, B]}
    - {ten: S1, tren_dt: [B1, T1]}              thuộc đường thẳng (t theo chỗ đo; `t: 0.4` hoặc `t_cua: S1` = cùng tỉ số với S1)
    - {ten: M, trung_diem: [A, B]}  - {ten: G, trong_tam: [A, B, C]}  - {ten: F, doi_xung: [E, O]}        - {ten: S, tren_tron: mieng}
    - {ten: Xs, giao_dt_mp: [O, Xh, tdien]}     - {ten: I, giao_dt: [A, B, C, D]}   - {ten: Xm, giao_anh: [O, Xh, A, B]} (chỗ đổi liền/đứt)
      thêm `giu_goc: "lý do"` vào dòng nào gốc vẽ sai quan hệ thật (máy kiểm lại trên gốc)
  ve:                                 # THEO THỨ TỰ VẼ (tô trước, nét sau; `sau_net: true` = miền tô che các nét đã vẽ trước nó)
    - {to: [T1, T2, T3], xam_cua: '#ACDFED'}    (hình minh họa: mau: '#…')
    - {soc: [S1, S2, S3], goc: [70, 111], cach: 9.2, day: 0.4}     gạch sọc bằng nét thật (góc trên ảnh, cách px)
    - {net: T1-T3-T2}                           KHÔNG ghi kieu = MÁY ĐO liền/đứt từng đoạn trên gốc (in bảng); ép: kieu: lien | dut
    - {elip: day, tu: 180, den: 360, kieu: dut} cung elip của đường tròn đã khai (độ)
    - {luoi: [O, X4, Y4], n: [4, 4]}            [12i] LƯỚI kẻ ô xám nhạt trên mặt O–X4–Y4 (n ô mỗi chiều; mặt tọa độ Oxyz kẻ ô) — vẽ dưới mọi nét,
                                                gốc lệch ở góc thứ tư -> 4 góc ĐO: {luoi: [O, X4, Q44, Y4]} (lưới song tuyến),
                                                cautruc so như lưới nền; một đường lẻ: {net: A-B, kieu: luoi}
    - {goc_vuong: [H, T1, K], s: 34}            dấu góc vuông tại H, cạnh theo HT1 và HK, dài s px
    - {mui_ten: [Xh, [277, 24]]}                vectơ/trục có mũi (tên điểm hoặc [x, y]); bỏ `kieu` = máy đo liền/đứt trên gốc;
                                                `kieu: lien | dut | truc` (dut = vectơ nét đứt có mũi); `mui: 1.8` = dài đầu mũi mm (mặc định 1.3);
                                                vectơ MÀU ở gốc -> máy tự vẽ ĐẬM 0,9 pt, mũi 2 mm (tắt: `dam: false`)
    - {cong: [[728, 337], [630, 340], [542, 420]], mui_ten: true}   đường cong bậc hai qua 3 điểm điều khiển (px)
    - {cham: [Xh, Xs, O], r: 1.1}
    - {anh: [x0, y0, x1, y1]}                   [12i] ẢNH GHÉP "ảnh chụp | sơ đồ": giữ vùng ảnh chụp của gốc (xám, làm sạch; `kieu: mau` giữ màu);
                                                máy tự bỏ vùng này khỏi mọi phép so nét/nhãn/kiểm kê
    - {nhan: [[x, [313, 33], 7.9], ["S(x)", [803, 337], 7.9]]}      [chữ toán, tâm chữ px, cỡ pt]
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import bieuthuc as BT   # [12g] tính biểu thức an toàn
import math, os, pathlib, sys
import numpy as np, yaml
T = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(T))
import sgk_tikz as K, mohinh3d as M3

MUI = 'line width=0.5pt,-{Stealth[length=1.3mm,width=1.0mm]}'


def loi(s): sys.exit(f'g0_spec LỖI: {s}')


def main():
    GOI, F = pathlib.Path(sys.argv[1]), sys.argv[2]
    cfg = next((p for p in (os.environ.get('MATHDB_CFG'), GOI / 'cfg', GOI / 'CFG') if p and pathlib.Path(p).is_dir()), None)
    if not cfg: loi('không thấy thư mục CFG (đặt MATHDB_CFG)')
    cfg = pathlib.Path(cfg); v = yaml.safe_load((cfg / 'figplan.yaml').read_text(encoding='utf-8'))[F]
    sp = cfg / v['spec']
    if not sp.exists(): loi(f'không thấy file khai {sp}')
    S = yaml.safe_load(sp.read_text(encoding='utf-8')) or {}
    for k in ('khung', 'diem', 've'):
        if not S.get(k): loi(f'{sp.name} thiếu mục `{k}:` (xem đầu g0_spec.py và mẫu mau/g0_spec_2B_FIG003_example.yaml)')
    from PIL import Image
    W, Hp = Image.open(GOI / 'media' / 'fig' / f'{F}.png').size
    import khung as KH
    wpt = S.get('rong_pt') or KH._wpt(GOI, F) or W * 0.75
    s = float(wpt) / 28.45 / W
    H = K.Hinh(x=(0, W), y=(-Hp, 0), don_vi=(s, s), ve_truc=(False, False), goc=None, truc=(None, None))
    H.khop((0, 0), 1, 1, vach=False)
    m = lambda p: (p[0], -p[1])
    env = {k: getattr(math, k) for k in ('sqrt', 'sin', 'cos', 'tan', 'pi', 'radians', 'atan2', 'hypot')}

    def E(x):
        if isinstance(x, (int, float)): return float(x)
        try: return float(BT.tinh(str(x), env))
        except Exception as e: loi(f'không tính được biểu thức `{x}`: {e} (hằng số khai ở `hang:`)')
    for k, x in (S.get('hang') or {}).items(): env[k] = E(x)
    DO = {}
    dy = cfg / 'soi' / f'{F}_diem.yaml'
    if dy.exists(): DO.update(yaml.safe_load(dy.read_text(encoding='utf-8')) or {})
    DO.update(S.get('do') or {})
    DO = {str(k): (E(p[0]), E(p[1])) for k, p in DO.items()}

    def PX(x):                                    # chỗ đo px: tên trong `do` hoặc [x, y]
        if isinstance(x, str):
            if x not in DO: loi(f'điểm đo `{x}` chưa có trong `do:` / CFG/soi/{F}_diem.yaml — có: {", ".join(sorted(DO))}')
            return DO[x]
        return (E(x[0]), E(x[1]))
    kh = S['khung']
    phang = kh == 'phang' or (isinstance(kh, dict) and bool(kh.get('phang')))     # [12i] hình PHẲNG (vectơ trên mặt giấy): khung = px ảnh, khỏi giả khung 3D
    if phang: kh = {'goc': [0, 0], 'e1': [1, 0], 'e2': [0, 1], 'e3': [5, -5]}

    def EV(e):
        if len(e) == 3: p, q, k = PX(e[0]), PX(e[1]), E(e[2]); return ((q[0] - p[0]) / k, (q[1] - p[1]) / k)
        return (E(e[0]), E(e[1]))
    M = M3.Mo(F)
    M.khung_vec(PX(kh['goc']), EV(kh['e1']), EV(kh['e2']), EV(kh['e3']))
    A_ = np.array([EV(kh[k]) for k in ('e1', 'e2', 'e3')])
    assert np.linalg.matrix_rank(A_) == 2 and all(np.hypot(*r) > (0.5 if phang else 1) for r in A_), 'khung: ba ảnh trục phải khác 0 và không cùng phương cả ba'
    co_ten = set()
    for i, d in enumerate(S['diem'], 1):
        try:
            if 'mp' in d: M.mat_phang(d['mp'], *d['qua']); continue
            if 'tron' in d and 'ten' not in d:
                M.tron(d['tron'], d['tam'], E(d.get('r', 1)), d.get('trong_mp')); continue
            t = str(d['ten']); do = d.get('do', DO.get(t)); do = None if do is False else (PX(do) if do is not None else None)
            if 'dat' in d: M.dat(t, tuple(E(x) for x in d['dat']), do=do)
            elif phang and not (set(d) - {'ten', 'do', 'giu_goc'}):          # [12i] khung phang: điểm chỉ có tên = đặt đúng chỗ đo
                if do is None: loi(f'diem dòng {i} ({t}): khung phang — điểm chỉ ghi tên cần chỗ đo trong `do:` / CFG/soi/{F}_diem.yaml')
                M.dat(t, (do[0], do[1], 0.0), do=do)
            elif 'nang' in d:
                if do is None: loi(f'diem dòng {i} ({t}): `nang` cần chỗ đo — thêm {t} vào `do:`')
                M.nang(t, do, d['nang'])
            elif 'vec' in d: M.vec(t, d['vec'][0], tuple(E(x) for x in d['vec'][1]), do=do)
            elif 'tinh_tien' in d: M.tinh_tien(t, *d['tinh_tien'], do=do)
            elif 'chan_mp' in d: M.chan_mp(t, *d['chan_mp'], do=do)
            elif 'chan_dt' in d: M.chan_dt(t, *d['chan_dt'], do=do)
            elif 'tren_dt' in d:
                tt = M.lin[d['t_cua']][2] if d.get('t_cua') else (E(d['t']) if 't' in d else None)
                if tt is None and do is None: loi(f'diem dòng {i} ({t}): `tren_dt` cần chỗ đo, `t:` hoặc `t_cua:`')
                M.tren_dt(t, *d['tren_dt'], t=tt, do=do)
            elif 'trung_diem' in d: M.trung_diem(t, *d['trung_diem'], do=do)
            elif 'trong_tam' in d: M.trong_tam(t, *d['trong_tam'], do=do)   # [10c]
            elif 'doi_xung' in d: M.doi_xung(t, *d['doi_xung'], do=do)
            elif 'giao_dt_mp' in d: M.giao_dt_mp(t, *d['giao_dt_mp'], do=do)
            elif 'giao_dt' in d: M.giao_dt(t, *d['giao_dt'], do=do)
            elif 'giao_anh' in d: M.giao_anh(t, *d['giao_anh'])
            elif 'tren_tron' in d:
                if do is None and 'goc' not in d: loi(f'diem dòng {i} ({t}): `tren_tron` cần chỗ đo hoặc `goc:`')
                M.tren_tron(t, d['tren_tron'], **({'goc': E(d['goc'])} if 'goc' in d else {'do': do}))
            else: loi(f'diem dòng {i}: không hiểu phép dựng {d} — các phép: dat nang vec tinh_tien chan_mp chan_dt tren_dt trung_diem trong_tam doi_xung giao_dt_mp giao_dt giao_anh tren_tron')
            if d.get('giu_goc'): M.giu_goc(t, str(d['giu_goc']))
            co_ten.add(t)
        except SystemExit: raise
        except Exception as e: loi(f'diem dòng {i} {d}: {type(e).__name__}: {e}')

    def P(x):                                     # điểm vẽ: tên điểm mô hình hoặc [x, y] px
        if isinstance(x, str):
            if x not in co_ten: loi(f've: điểm `{x}` chưa dựng trong `diem:` — có: {", ".join(sorted(co_ten))}')
            return m(M.px(x))
        return m((E(x[0]), E(x[1])))
    ten = lambda x: [t.strip() for t in x.split('-')] if isinstance(x, str) else list(x)
    import cv2, soi_truoc as ST
    mk0 = ST.muc(cv2.imread(str(GOI / 'media' / 'fig' / f'{F}.png'))); mk = mk0
    mk = cv2.dilate(mk.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    _rgb = cv2.imread(str(GOI / 'media' / 'fig' / f'{F}.png')).astype(int); _sat = _rgb.max(2) - _rgb.min(2); _min = _rgb.min(2)

    def la_mau(a, b):                             # [12i] nét gốc dọc a–b là nét MÀU (vectơ tô màu ở gốc) -> bản đen trắng vẽ ĐẬM để tách khỏi cạnh
        n = max(8, int(math.dist(a, b))); hit = tot = 0
        for t in np.linspace(0.15, 0.85, n):
            x, y = int(round(a[0] + t * (b[0] - a[0]))), int(round(a[1] + t * (b[1] - a[1])))
            win = (slice(max(0, y - 2), y + 3), slice(max(0, x - 2), x + 3))
            if (_min[win] < 200).any(): tot += 1; hit += bool(((_sat[win] >= 60) & (_min[win] < 170)).any())
        return tot >= 5 and hit >= 0.6 * tot

    def tu_do(a, b):                              # liền / đứt theo MỰC GỐC dọc đoạn a–b (px): tỉ lệ có mực + số khe ≥ 1,5 px
        # [12i] nới THEO PHÁP TUYẾN ±2 px (điểm khai lệch tâm nét) nhưng KHÔNG nới dọc nét: trước đây mặt nạ nới 3×3 lấp khe nét đứt ảnh nhỏ -> đọc thành liền
        a_, b_ = np.array(a, float), np.array(b, float); L_ = float(np.linalg.norm(b_ - a_)) or 1.0; u_ = (b_ - a_) / L_; nv_ = np.array([-u_[1], u_[0]])
        n = max(8, int(2 * L_)); h = []
        for t in np.linspace(0.08, 0.92, n):
            c_ = a_ + t * (b_ - a_); hit = False
            for o in (-2, -1, 0, 1, 2):
                xi, yi = int(round(c_[0] + o * nv_[0])), int(round(c_[1] + o * nv_[1]))
                if 0 <= yi < mk0.shape[0] and 0 <= xi < mk0.shape[1] and mk0[yi, xi]: hit = True; break
            h.append(hit)
        fr = sum(h) / len(h); khe = 0; run = 0
        for x in h + [True]:
            if not x: run += 1
            else: khe += run >= 3; run = 0          # 3 mẫu ở bước 0,5 px = khe ≥ 1,5 px
        return ('lien' if fr >= 0.93 or (khe <= 1 and fr >= 0.8) else 'dut'), fr, khe
    KIEU = {'lien': 'canh', 'dut': 'phu', 'canh': 'canh', 'phu': 'phu', 'dothi': 'dothi'}
    bang = []; na_ = 0
    for i, d in enumerate(S['ve'], 1):
        try:
            if 'to' in d:
                kw = {k: d[k] for k in ('xam_cua', 'mau') if k in d}
                H.to_poly([P(x) for x in ten(d['to'])], *([d['kieu']] if 'kieu' in d else []), **kw)
                if d.get('sau_net'): H.L.append(H.L.pop(H._nf - 1)); H._nf -= 1
            elif 'soc' in d:
                for g in (d['goc'] if isinstance(d['goc'], list) else [d['goc']]): H.soc([P(x) for x in ten(d['soc'])], E(g), E(d['cach']), E(d.get('day', 0.4)))
            elif 'anh' in d:                                                 # [12i] ẢNH GHÉP (QUY_TAC 4.8): giữ phần ẢNH CHỤP của gốc (làm sạch: xám, giãn tương phản), sơ đồ vẽ lại bằng các lệnh khác
                from PIL import Image as _I, ImageOps as _IO
                x0_, y0_, x1_, y1_ = (int(round(E(t))) for t in d['anh']); na_ += 1; ten_a = f'{F}_anh{na_}.png'
                im_ = _I.open(GOI / 'media' / 'fig' / f'{F}.png').convert('RGB').crop((x0_, y0_, x1_, y1_))
                im_ = im_ if d.get('kieu') == 'mau' else _IO.autocontrast(im_.convert('L'), cutoff=1)
                (GOI / 'fig').mkdir(exist_ok=True); im_.save(GOI / 'fig' / ten_a)
                H.L.insert(0, f'\\node[anchor=north west,inner sep=0pt] at ({x0_:.4f},{-y0_:.4f}) {{\\IfFileExists{{fig/{ten_a}}}{{\\includegraphics[width={(x1_ - x0_) * H.ux:.4f}cm,height={(y1_ - y0_) * H.uy:.4f}cm]{{fig/{ten_a}}}}}{{}}}};'); H._nf += 1
            elif 'luoi' in d or ('net' in d and d.get('kieu') == 'luoi'):   # [12i] LƯỚI NỀN xám nhạt (mặt tọa độ kẻ ô): vẽ dưới mọi nét, cautruc so như lưới nền (H.luoi)
                if 'luoi' in d:
                    Q_ = [np.array(P(x), float) for x in d['luoi']]; n1, n2 = (int(E(x)) for x in d.get('n', [4, 4]))
                    if len(Q_) == 3: O_, A_, B_ = Q_; C_ = A_ + B_ - O_                  # hình bình hành
                    elif len(Q_) == 4: O_, A_, C_, B_ = Q_                             # [12i] 4 góc O, A, C(đối O), B: lưới SONG TUYẾN qua 4 góc đo (gốc không chiếu song song chuẩn)
                    else: loi(f've dòng {i}: luoi cần 3 điểm [O, A, B] hoặc 4 góc [O, A, C, B]')
                    bl = lambda u, w: O_ * (1 - u) * (1 - w) + A_ * u * (1 - w) + C_ * u * w + B_ * (1 - u) * w
                    ds_ = [[bl(i / n1, 0), bl(i / n1, 1)] for i in range(n1 + 1)] + [[bl(0, j / n2), bl(1, j / n2)] for j in range(n2 + 1)]
                    ds_ = [[tuple(map(float, a)), tuple(map(float, b))] for a, b in ds_]
                else: ds_ = [[P(x) for x in ten(d['net'])]]
                for pts in ds_:
                    H.G = getattr(H, 'G', []) + [f'\\draw[black!25,line width=0.4pt] ' + H._path(pts) + ';']; H.V.append(('luoi', list(pts)))
            elif 'net' in d:
                ns = ten(d['net']); pts = [P(x) for x in ns]
                if d.get('kieu'): H.duong(pts, KIEU.get(d['kieu'], d['kieu']))
                else:
                    ks = []
                    for a, b, na, nb in zip(pts, pts[1:], ns, ns[1:]):
                        k, fr, khe = tu_do(m(a), m(b)); ks.append(k); bang.append(f'  {na}–{nb}: {"LIỀN" if k == "lien" else "ĐỨT"} (mực {fr:.2f}, {khe} khe)')
                    j = 0
                    while j < len(ks):                                   # gộp các đoạn liên tiếp cùng kiểu thành một nét gấp
                        e = j
                        while e + 1 < len(ks) and ks[e + 1] == ks[j]: e += 1
                        H.duong(pts[j:e + 2], KIEU[ks[j]]); j = e + 1
            elif 'elip' in d: H.duong([m(p) for p in M.elip(d['elip'], int(d.get('n', 180)), E(d.get('tu', 0)), E(d.get('den', 360)))], KIEU.get(d.get('kieu', 'lien'), d.get('kieu')))
            elif 'goc_vuong' in d: H.duong([m(p) for p in M.goc_vuong(*d['goc_vuong'], E(d.get('s', 7)))], 'canh')
            elif 'mui_ten' in d and 'cong' not in d:                     # [12i] kieu: lien | dut | truc (bỏ trống = máy đo liền/đứt trên gốc); mui: dài đầu mũi (mm)
                pts = [P(x) for x in d['mui_ten']]; kt = d.get('kieu')
                if kt not in (None, 'lien', 'dut', 'truc'): loi(f've dòng {i}: mui_ten `kieu: {kt}` — chỉ nhận lien | dut | truc (không nhận chuỗi TikZ; cỡ mũi: `mui: 1.8`)')
                if kt is None and len(pts) == 2 and math.dist(pts[0], pts[1]) >= 25:      # mũi tên ngắn (< 25 px) đo không chắc -> liền
                    kt, fr, khe = tu_do(m(pts[0]), m(pts[1])); bang.append(f'  mũi tên {d["mui_ten"][0]}→{d["mui_ten"][1]}: {"LIỀN" if kt == "lien" else "ĐỨT"} (mực {fr:.2f}, {khe} khe)')
                dam = kt != 'truc' and len(pts) == 2 and (d['dam'] if 'dam' in d else la_mau(m(pts[0]), m(pts[-1])))   # vectơ màu ở gốc -> đậm (`dam: false` để tắt)
                L_ = E(d.get('mui', 2.0 if dam else 1.3)); dau = f'-{{Stealth[length={L_:g}mm,width={round(0.77 * L_, 1)}mm]}}'
                if dam: bang.append(f'  mũi tên {d["mui_ten"][0]}→{d["mui_ten"][1]}: vectơ MÀU ở gốc -> vẽ ĐẬM 0,9 pt (tắt: `dam: false`)')
                if kt == 'truc' and 'mui' not in d: st_ = 'mdb truc'
                elif kt == 'dut': st_ = ('line width=0.8pt,dash pattern=on 2.2pt off 1.6pt,' if dam else 'mdb phu,') + dau
                else: st_ = f'line width={0.9 if dam else (0.6 if kt == "truc" else 0.5)}pt,' + dau
                H.duong(pts, st_)
            elif 'cong' in d:
                (x0, y0), (x1, y1), (x2, y2) = [(E(p[0]), E(p[1])) for p in d['cong']]
                c = [((1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * y1 + t * t * y2) for t in [k / 30 for k in range(31)]]
                H.duong([m(p) for p in c], 'mdb canh' + (',-{Stealth[length=1.6mm]}' if d.get('mui_ten') else ''))
            elif 'cham' in d:
                for x in ten(d['cham']): H.diem(*P(x), E(d.get('r', 1.6)))
            elif 'nhan' in d:
                for it in d['nhan']: H.nhan(*P(it[1]), f'${it[0]}$', '', co=E(it[2] if len(it) > 2 else d.get('co', 9)))
            else: loi(f've dòng {i}: không hiểu {d} — các lệnh: to soc net elip goc_vuong mui_ten cong cham nhan')
        except SystemExit: raise
        except Exception as e: loi(f've dòng {i} {d}: {type(e).__name__}: {e}')
    H.mo(M)
    assert co_ten, 'chưa dựng điểm nào'
    H.ghi(str(GOI), F, f'g0_spec: {sp.name}')
    if bang: print('LIỀN/ĐỨT máy đo trên gốc (sai -> ghi `kieu: lien|dut` cho nét đó):\n' + '\n'.join(bang))
    print(M.bang())


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
