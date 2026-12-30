r"""oxyz.py — [13f] mẫu `oxyz` của dung.py: HÌNH TRONG HỆ TỌA ĐỘ Oxyz dựng TỪ ĐỀ (P3a). Không đo pixel.

Model khai (CFG/dung.yaml) — chỉ dữ kiện của ĐỀ:
  mau_hinh: oxyz
  diem:                              # tọa độ số/biểu thức, hoặc phép dựng
    O: [0, 0, 0]
    A: [2, 0, 0]
    B: ["\\frac{3}{2}", 1, 0]        # chép như đề: \frac, \sqrt, {,} đều đọc được
    M: {trung_diem: [A, B]}          # trung_diem [P, Q] · trong_tam [P, Q, …] · hbh [A, B, C] (D = A + C − B)
    H: {chan_dt: [S, A, B]}          # chân đường vuông góc từ S xuống AB · chan_mp: [S, A, B, C]
  canh: [A-B, B-C, S-A]              # đoạn thẳng; khuất/thấy máy tự xét theo `khoi`
  vecto: [O-A]                       # mũi tên (gốc-ngọn)
  khoi: [S, A, B, C]                 # (tùy chọn) đỉnh của khối lồi -> nét bị khối che vẽ đứt
  khuat: [A-C]                       # (tùy chọn) buộc nét đứt · `thay: [A-B]` (24e) buộc nét liền
  net_cho_phep: {A-C: "lý do"}       # [24e] bỏ qua so nét liền/đứt với gốc cho đoạn này (gốc vẽ sai/khác chủ ý)
  bo_ky_hieu: {C: "lý do", OA: "lý do"}  # [24e] đề có "vuông tại C"/"OA = a" mà gốc không ghi ký hiệu -> khai lý do
  cham: [M, H]                       # (tùy chọn) chấm điểm; `co_cham: 1.1` bán kính pt (24d, mặc định 1.6)
  mat: [[A, B, C, D]]                # (13g, tùy chọn) tô xám mặt phẳng/miền (sân, đáy) — vẽ dưới mọi nét
  tron: [{tam: O, r: 2, mp: xy, kieu: dut}]   # (13g) đường tròn trong mặt phẳng song song xy | yz | xz (kieu lien | dut)
  cau: [{tam: I, r: 3, xich_dao: xy}]   # [25a] MẶT CẦU: viền (elip, nét liền) + đường tròn lớn trong mặt // xy|yz|xz (nửa trước liền, nửa sau đứt);
                                     # `xich_dao: khong` = chỉ vẽ viền · r có thể là \sqrt{11}, \frac{3}{2}; điểm trên cầu khai trong `diem` + `cham`
                                     # [25b/25c] cầu CHE NÉT (đoạn trong quả cầu, hoặc sau mặt phẳng đứng mà ảnh nằm trong viền -> đứt); viền = đường tròn
                                     # mặt phẳng đứng (quy ước SGK: tiếp điểm nằm đáy viền); xích đạo = elip trục ngang;
                                     # trục kéo dài ra ngoài cầu · `cat_mp: [A, B, C]` = vẽ đường tròn giao của cầu với mp(ABC) (nửa trước liền, sau đứt)
    B: {giao_cau: [A, Q, I], r: 3, thu_tu: 1}   # [25b] giao đường thẳng AQ với cầu tâm I bán kính r (thu_tu 1 = gần A hơn, 2 = xa);
    C: {giao_cau: [A, I], huong: [91, 75, 0], r: 417, thu_tu: 2}   # hoặc đường qua A theo vectơ chỉ phương `huong`; điểm giao TỰ CHẤM
  chieu: {len: [-1, -1, 1], phai: [-1, -1, -2]}   # [25c] hình KHÔNG có trục: `len` hiện thẳng đứng, `phai` nằm ngang, hướng ra sau xiên 45° co ½
  goc_px: {A: [230, 464], Q: [501, 463]}   # [25d] vị trí điểm có tên trên ẢNH GỐC (px, lưới ×4): máy so HÌNH DẠNG (hinhdang.py) và chỉnh
                                     # tham số phép chiếu song song (trục xiên / ti_le / goc_sau) cho giống gốc — không đổi số liệu đề;
                                     # `giu_chieu: true` = giữ nguyên phép chiếu khai (chỉ báo). Với `chieu: {kieu: vuong_goc}`: khớp hướng nhìn (25c): vị trí các ĐẦU CẠNH trên ẢNH GỐC (px, đọc lưới ×4)
                                     # -> máy quay hướng nhìn cho hướng + tỉ lệ các cạnh (`canh`) và trục (`huong_truc`) giống gốc;
                                     # khai tay `chieu.phuong_vi/do_cao` thì không khớp
  tren_vien: [M, N]                  # [25c] điểm trên mặt cầu mà gốc vẽ NẰM TRÊN VIỀN tròn -> máy chọn hướng nhìn giữ chúng trên viền
  mat: [{dinh: [A, B, C, D], vien: true}]   # [25b] mặt tô xám + viền (viền bị cầu/khối che tự đứt); dạng cũ [[A, B, C, D]] = chỉ tô
  truc: true                         # Ox, Oy, Oz (mặc định: có khi có điểm O)
  huong_truc: {x: duoi_trai, y: phai, z: len}   # (nên khai, nhìn gốc) mặc định SGK; phai|tren_phai|len|tren_trai|trai|duoi_trai|xuong|duoi_phai
  ti_le_x: 0.5                       # hệ số rút gọn trục x (mặc định 0,5 như SGK)
  nhan: {A: "$A(2;0;0)$"}            # (tùy chọn) đổi chữ nhãn; mặc định $Tên$; "" = không ghi
                                     # [24c] hoặc {A: {chu: "$A(0;0;0)$", vi_tri: left}} (vị trí TikZ: left, above left, …)
                                     # [24e] thêm `nen: true` = nền trắng (chỗ chật, nét buộc đi qua sát chữ — như gốc)
  goc_vuong: [[B, C, D]]             # [24c] ký hiệu góc vuông tại đỉnh GIỮA (góc BCD) — chép từ hình gốc
  nhan_canh: {O-A: "$a$"}            # [24c] nhãn độ dài đặt giữa đoạn (đoạn không cần có trong `canh`)
[30a] PHÉP CHIẾU THEO GỐC (tự động, không khai gì thêm): hình có hệ trục, không mặt cầu -> máy khớp tọa độ của đề lên ảnh gốc rồi dựng bằng chính
  phép chiếu đó, nhãn điểm đặt phía gốc đặt; đầu trục tự ló ra ngoài hình (`truc_dai: {z: 1.5}` = kéo dài thêm): bố cục, hướng trục, độ co giống gốc. `huong_truc` nên khai (nhìn gốc) để khớp nhanh; tắt: `giu_chieu: true`.
  Hình khối KHÔNG vẽ hệ trục: khai `goc_px` 4 đỉnh không đồng phẳng + `khuat` các cạnh gốc vẽ đứt -> đúng hướng nhìn của gốc.
Máy: chiếu song song, nét khuất (tia nhìn cắt mặt khối), nhãn không đè nét, co theo cỡ in Word.
[24e/24f] so_net: khớp phép chiếu lên ảnh gốc, đo từng đoạn LIỀN/ĐỨT trên gốc, đối chiếu với nét khuất THEO ĐỀ ở hướng nhìn của gốc:
  gốc sai đề -> QA (giữ đúng đề); gốc đúng đề mà bản dựng khác (cùng hướng nhìn) -> CHẶN.
[24e] ky_hieu_de: đề ghi "vuông tại X" / "OA = 2a" mà chưa khai goc_vuong / nhan_canh (hoặc bo_ky_hieu) -> CHẶN.
CHẶN: tọa độ khai khác tọa độ ghi trong ĐỀ; điểm chưa khai; phép dựng sai.
"""
import math, re
import numpy as np

HUONG = {'phai': 0, 'tren_phai': 45, 'len': 90, 'tren_trai': 135, 'trai': 180, 'duoi_trai': 225, 'xuong': 270, 'duoi_phai': 315}
MAC_DINH = {'x': 'duoi_trai', 'y': 'phai', 'z': 'len'}


def so(x):
    """'\\frac{3}{2}', '-\\sqrt{2}', '1{,}5', 2 -> float"""
    if isinstance(x, (int, float)): return float(x)
    s = str(x).replace('{,}', '.').replace(',', '.').replace('$', '').replace('\\left', '').replace('\\right', '')
    s = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s); s = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', s)
    s = s.replace('\\pi', 'pi').replace('{', '(').replace('}', ')').replace('−', '-').strip()
    s = re.sub(r'(?<=[\d.)])\s*(?=sqrt|pi|\()', '*', s)                  # [25b] nhân ngầm: 3\sqrt{6}, 2\pi, )(  -> *
    import bieuthuc
    return float(bieuthuc.tinh(s, {'sqrt': math.sqrt, 'pi': math.pi}))


GIAO = []                                                              # [25b] điểm dựng bằng giao_cau (tự chấm)


def dung_diem(D, f, khai):
    X, cho = {}, dict(khai or {}); GIAO.clear()
    for _ in range(len(cho) + 1):                                     # phép dựng có thể dùng điểm khai sau
        for k in [k for k in cho if k not in X]:
            v = cho[k]
            try:
                if isinstance(v, (list, tuple)): X[k] = np.array([so(c) for c in v]); continue
                if isinstance(v, dict) and 'giao_cau' in v: op, ar = 'giao_cau', v['giao_cau']
                else: (op, ar), = v.items()
                P = [X[a] for a in ar]
            except KeyError: continue
            except Exception as e: D.die(f'{f}: oxyz điểm {k}: không đọc được {v} ({e})')
            if op == 'trung_diem': X[k] = (P[0] + P[1]) / 2
            elif op == 'trong_tam': X[k] = sum(P) / len(P)
            elif op == 'hbh': X[k] = P[0] + P[2] - P[1]
            elif op == 'chan_dt': u = P[2] - P[1]; X[k] = P[1] + u * ((P[0] - P[1]) @ u) / (u @ u)
            elif op == 'giao_cau':                                       # [25b] giao đường thẳng với mặt cầu
                if 'huong' in v: a0, I0 = P[0], P[-1]; u = np.array([so(c) for c in v['huong']])
                elif len(P) == 3: a0, I0 = P[0], P[2]; u = P[1] - P[0]
                else: D.die(f'{f}: oxyz điểm {k}: giao_cau cần [A, Q, I] hoặc [A, I] + huong')
                r = so(v.get('r', 'thiếu')); w = a0 - I0; aa, bb, cc = u @ u, 2 * (w @ u), w @ w - r * r; dis = bb * bb - 4 * aa * cc
                if dis < -1e-9 * max(1.0, bb * bb): D.die(f'{f}: oxyz điểm {k}: đường thẳng không cắt mặt cầu (Δ = {dis:.4g})')
                t1, t2 = sorted([(-bb - math.sqrt(max(dis, 0))) / (2 * aa), (-bb + math.sqrt(max(dis, 0))) / (2 * aa)])
                X[k] = a0 + u * (t1 if int(v.get('thu_tu', 1)) == 1 else t2); GIAO.append(k)
            elif op == 'chan_mp': n = np.cross(P[2] - P[1], P[3] - P[1]); X[k] = P[0] - n * ((P[0] - P[1]) @ n) / (n @ n)
            else: D.die(f'{f}: oxyz điểm {k}: phép dựng `{op}` không có (trung_diem | trong_tam | hbh | chan_dt | chan_mp)')
    thieu = [k for k in cho if k not in X]
    if thieu: D.die(f'{f}: oxyz không dựng được {thieu} (điểm dùng trong phép dựng chưa khai)')
    return X


def doi_chieu_de(D, f, X, de):
    """tọa độ ghi trong ĐỀ (A(1;2;3), A\\left(1;2;3\\right)) phải khớp điểm khai — sai -> CHẶN"""
    t = (de or ('', '', ''))[2] if isinstance(de, tuple) else ''
    sai, thieu = [], []
    for m in re.finditer(r"(?<![A-Za-z\\])([A-Z](?:'|_\{?\d+\}?)?)\s*\\?(?:left)?\(\s*([^;()]+?);\s*([^;()]+?);\s*([^;()]+?)\s*\\?(?:right)?\)", t):
        k = m.group(1).replace('_{', '_').replace('}', '')
        try: q = np.array([so(m.group(i)) for i in (2, 3, 4)])
        except Exception: continue
        if k not in X: thieu.append(k)
        elif np.abs(X[k] - q).max() > 1e-6: sai.append(f'{k} khai {X[k].round(4).tolist()} ≠ đề {q.round(4).tolist()}')
    if sai: D.die(f'{f}: oxyz tọa độ khác ĐỀ: ' + '; '.join(sai))
    if thieu: D.qa(f, f'đề có tọa độ {sorted(set(thieu))} mà hình không vẽ — kiểm lại gốc có các điểm này không')


def _vg(U, F, ph, e, ps):
    """[25c] phép chiếu vuông góc: người xem ở phương vị ph (độ, quanh `len`), cao e độ, ảnh xoay ps độ -> (A 2×3, d)"""
    S = np.cross(U, F); ph, e, ps = (math.radians(t) for t in (ph, e, ps))
    d = math.cos(e) * (math.cos(ph) * F + math.sin(ph) * S) + math.sin(e) * U
    r = np.cross(U, d); r = r / np.linalg.norm(r); u = np.cross(d, r)
    c, s_ = math.cos(ps), math.sin(ps)
    return np.vstack([c * r - s_ * u, s_ * r + c * u]), d


def khop_goc(v, X, U, F):
    """[25c] PHƯƠNG HƯỚNG NHƯ GỐC (12f) cho phép chiếu vuông góc: tìm (phương vị, độ cao, xoay) sao cho
    - hướng + tỉ lệ độ dài ảnh các CẠNH (`canh`, `vecto`) có hai đầu trong `goc_px` (px ảnh gốc, model đọc trên lưới ×4) giống gốc;
    - ảnh trục giống `huong_truc` (nhìn gốc), trục x dài ≈ `ti_le_x` × trục y như SGK.
    So HƯỚNG chứ không so vị trí: gốc tự mâu thuẫn (N lệch, A sai phía) vẫn khớp được hướng nhìn. Chỉ đổi hướng nhìn; tọa độ theo đề.
    -> (ph, e, ps, lệch góc TB độ, [cạnh lệch > 25°])"""
    gp = {k: np.array([float(q[0]), -float(q[1])]) for k, q in (v.get('goc_px') or {}).items() if k in X}
    ht = {t: HUONG[h] for t, h in (v.get('huong_truc') or {}).items() if h in HUONG}
    CA = []
    for e_ in list(v.get('canh') or []) + list(v.get('vecto') or []):
        a, b = e_.split('-')
        if a in gp and b in gp and np.linalg.norm(gp[b] - gp[a]) > 5: CA.append((e_, X[b] - X[a], gp[b] - gp[a]))
    TV = []                                                             # [25c] `tren_vien: [M, N]`: gốc vẽ các điểm này NẰM TRÊN VIỀN cầu -> hướng nhìn ⟂ (P − tâm)
    for c_ in v.get('cau') or []:
        for k in v.get('tren_vien') or []:
            if k in X and c_.get('tam') in X and abs(np.linalg.norm(X[k] - X[c_['tam']]) - so(c_['r'])) < 1e-6 * (1 + so(c_['r'])): TV.append((k, X[k] - X[c_['tam']]))
    if not CA and not ht and not TV: return None
    emin = 15.0 if v.get('mat') else 5.0                                 # có mặt phẳng: nhìn từ trên ≥ 15° để mặt phẳng ra hình bình hành có chiều sâu (gốc vẽ cầu quá to kéo độ cao về 0)
    def goc(a, t):
        return math.atan2(a[0] * t[1] - a[1] * t[0], a @ t)
    def cost(x, chi_tiet=False):
        x = (x[0], min(max(x[1], emin), 85.0), 0.0)                     # kẹp độ cao; KHÔNG xoay ảnh: `len` (trục z / pháp tuyến) luôn thẳng đứng như gốc SGK
        A, d = _vg(U, F, *x); c = 0.0; lech = []
        if CA:
            L = [(np.linalg.norm(A @ w) + 1e-9) / np.linalg.norm(q) for _, w, q in CA]; m = float(np.median(L))
            for (e_, w, q), l_ in zip(CA, L):
                g_ = goc(A @ w, q); c += 2.0 * g_ * g_ + 0.2 * math.log(l_ / m) ** 2; lech.append((e_, abs(math.degrees(g_))))
        for i, t in enumerate('xyz'):
            if t in ht:
                a = A[:, i]
                if np.linalg.norm(a) > 1e-6: g_ = math.radians(ht[t]); dg = goc(a, np.array([math.cos(g_), math.sin(g_)])); c += 2.0 * dg * dg
        for k, w in TV: c += 20.0 * float(w @ d / np.linalg.norm(w)) ** 2
        if 'x' in ht and 'y' in ht:                                     # trục x dài ≈ ti_le_x × trục y (tránh nhìn dọc trục x: trục teo thành điểm)
            lx, ly = np.linalg.norm(A[:, 0]), np.linalg.norm(A[:, 1])
            c += 2.0 * math.log(max(lx, 1e-6) / max(ly, 1e-6) / float(v.get('ti_le_x', 0.5))) ** 2
        return (c, lech) if chi_tiet else c
    best = None
    for ph in range(-180, 180, 6):
        for e in range(5, 81, 5):                                       # nhìn từ phía `len` (trên xuống)
            for ps in (0,):
                c = cost((ph, e, ps))
                if best is None or c < best[0]: best = (c, (ph, e, ps))
    from scipy.optimize import minimize
    x = minimize(cost, np.array(best[1], float), method='Nelder-Mead', options={'xatol': 0.05, 'fatol': 1e-8}).x
    x[1] = min(max(x[1], emin), 85); x[2] = 0.0; _, lech = cost(x, True)
    tb = float(np.mean([g for _, g in lech])) if lech else 0.0
    return float(x[0]), float(x[1]), float(x[2]), tb, [f'{e_} ({g:.0f}°)' for e_, g in lech if g > 25]


def chieu_vg(v, X=None):
    """[25b] phép chiếu VUÔNG GÓC (mặc định khi có `cau`): viền cầu là đường tròn như hình SGK.
    `chieu: {kieu: vuong_goc, len: [0,0,1], truoc: [1,0,0], phuong_vi: 25, do_cao: 18}` — `len` = hướng hiện thẳng đứng,
    người xem đứng phía `truoc` lệch `phuong_vi` độ sang trái/phải, nhìn từ trên xuống `do_cao` độ."""
    c = v.get('chieu') or {}
    U = np.array([so(t) for t in c.get('len', [0, 0, 1])]); U = U / np.linalg.norm(U)
    F = np.array([so(t) for t in c.get('truoc', [1, 0, 0])]); F = F - (F @ U) * U
    if np.linalg.norm(F) < 1e-9: raise SystemExit('dung: oxyz chieu.truoc song song chieu.len')
    F = F / np.linalg.norm(F); S = np.cross(U, F)
    if X is not None and not ('phuong_vi' in c or 'do_cao' in c):      # [25c] không khai góc -> khớp theo gốc (goc_px + huong_truc)
        k = khop_goc(v, X, U, F)
        if k: KHOP.append(k); return _vg(U, F, k[0], k[1], k[2])
    return _vg(U, F, float(c.get('phuong_vi', 25)), float(c.get('do_cao', 18)), float(c.get('xoay', 0)))


KHOP, FRONT, TH0, LECH = [], [], [], []
VT = {'below': (0, -1), 'above': (0, 1), 'left': (-1, 0), 'right': (1, 0), 'below left': (-.7, -.7), 'below right': (.7, -.7), 'above left': (-.7, .7), 'above right': (.7, .7)}
MUI_TRUC = ',line width=0.5pt,-{Stealth[length=2.2mm,width=1.6mm]}'        # [30b] trục tới đầu vẫn khuất: nét đứt vẫn phải có mũi tên


def mat_truoc(A, d):
    """[25c] pháp tuyến MẶT PHẲNG ĐỨNG (phần không bị co của phép chiếu xiên SGK), hướng về người xem.
    Viền cầu = đường tròn lớn trong mặt phẳng này (ảnh là ĐƯỜNG TRÒN thật); nửa cầu phía trước thấy, phía sau khuất."""
    if FRONT: f = FRONT[0]                                              # khung len/phai: ngược hướng `ra sau`
    elif np.allclose(A @ A.T, np.eye(2), atol=1e-9): f = d / np.linalg.norm(d)   # chiếu vuông góc
    else:
        n_ = [np.linalg.norm(A[:, i]) for i in range(3)]; f = np.eye(3)[int(np.argmin(n_))]   # huong_truc: trục bị co (x) là hướng ra trước/sau
    return f if f @ d >= 0 else -f


def chieu(v, X=None):
    """[25c] mặc định CHIẾU XIÊN kiểu SGK (cả hình có mặt cầu; 25b chiếu vuông góc làm tiếp điểm rơi vào trong đĩa).
    Hình không có trục Oxyz: khung `chieu: {len: [..], phai: [..], ti_le: 0.5, goc_sau: 45}` — `len` hiện thẳng đứng đúng độ dài,
    `phai` nằm ngang đúng độ dài, hướng `len × phai` (ra sau) vẽ xiên góc `goc_sau`, co `ti_le` (mặt phẳng nằm = hình bình hành như SGK)."""
    c = v.get('chieu') or {}
    if c.get('kieu', 'xien') == 'vuong_goc': return chieu_vg(v, X)
    if c.get('len') is not None and c.get('phai') is not None:
        U = np.array([so(t) for t in c['len']]); U = U / np.linalg.norm(U); P_ = np.array([so(t) for t in c['phai']]); P_ = P_ - (P_ @ U) * U
        if np.linalg.norm(P_) < 1e-9: raise SystemExit('dung: oxyz chieu.phai song song chieu.len')
        P_ = P_ / np.linalg.norm(P_); S_ = np.cross(U, P_); g = math.radians(float(c.get('goc_sau', 45))); k = float(c.get('ti_le', 0.5))
        A = np.outer([1.0, 0.0], P_) + np.outer([0.0, 1.0], U) + np.outer([k * math.cos(g), k * math.sin(g)], S_)
        d = np.linalg.svd(A)[2][-1]; d = d if d @ S_ < 0 else -d            # hướng về người xem = ngược hướng `ra sau`
        FRONT.append(-S_); return A, d
    k = float(v.get('ti_le_x', 0.5)); h = dict(MAC_DINH, **(v.get('huong_truc') or {})); E = []
    for t in 'xyz':
        if not isinstance(h[t], (int, float)) and h[t] not in HUONG: raise SystemExit(f'dung: oxyz huong_truc.{t} = {h[t]} — dùng ' + ', '.join(HUONG) + ' hoặc số độ')
        g = math.radians(float(h[t]) if isinstance(h[t], (int, float)) else HUONG[h[t]]); E.append(np.array([math.cos(g), math.sin(g)]) * (k if t == 'x' else 1.0))
    A = np.column_stack(E)                                             # 2×3: (x, y, z) -> mặt phẳng hình (y lên)
    d = np.linalg.svd(A)[2][-1]; d = d if d[2] > 1e-9 or (abs(d[2]) < 1e-9 and d[0] > 0) else -d   # hướng về phía người nhìn (nhìn từ trên xuống)
    return A, d


def dau_truc(X, A, s, he_so, goc=None):
    """[30b] đầu trục `_x`, `_y`, `_z` theo độ dài TRÊN GIẤY (trước: +25% theo tọa độ -> trục bị co thì mũi tên dính sát đỉnh, Oz đi trong khối thì mũi tên nằm trong hình).
    Ló ra 18% cỡ hình (≥ 0,75 cm) kể từ: điểm xa nhất nằm trên trục, và chỗ tia trục ra khỏi viền hình. Trục có điểm mà muốn ra khỏi viền phải kéo > 1,8 lần (trục đi vào trong khối,
    FIG042 Oy) -> dừng sau điểm đó. `truc_dai: {z: 1.5}` = nhân phần ló ra."""
    from scipy.spatial import ConvexHull
    ten = [k for k in X if not k.startswith('_')]; B = np.array([A @ X[k] for k in ten]); O2 = A @ np.zeros(3)
    co = float(np.ptp(B, 0).max()); mg = max(0.18 * co, 0.75 / s)
    try: H = B[ConvexHull(B).vertices]
    except Exception: H = B
    for i, t in enumerate('xyz'):
        e = A[:, i]; n = float(np.linalg.norm(e))
        if n < 1e-6 * co: continue
        tren = max([float(X[k][i]) for k in ten if np.linalg.norm(np.delete(X[k], i)) < 1e-9 * (1 + abs(X[k][i]))] + [0.0]); ra = 0.0
        for a, b in zip(H, np.roll(H, -1, 0)):
            m = np.column_stack([e, a - b])
            if abs(np.linalg.det(m)) < 1e-12: continue
            L, u = np.linalg.solve(m, a - O2)
            if L > 0 and -1e-9 <= u <= 1 + 1e-9: ra = max(ra, float(L))
        k = float(he_so.get(t, 1.0)) * mg / n
        L = tren + 1.4 * k if tren > 0 and ra > 1.8 * tren else max(tren, ra) + k
        if goc and t not in he_so: L = max(L, min(goc.get(t, 0.0), max(tren, ra) + 0.6 * co / n))   # gốc kéo dài hơn -> theo gốc (chặn: đo nhầm sang nét khác)
        X[f'_{t}'] = np.eye(3)[i] * L


def dau_truc_goc(D, pkg, f, X, th):
    """[30b] đo đầu mũi tên của ba trục trên GỐC: đi dọc tia trục trên ảnh tới khi hết mực (khe > 14 px) -> {t: tọa độ đầu trục}"""
    import cautruc
    from scipy.ndimage import distance_transform_edt
    ink = cautruc._ink(D.anh(D.goc_png(pkg, f)).astype(float))[0]; H, W = ink.shape; gan = distance_transform_edt(~ink)
    M, t0 = np.asarray(th[:6]).reshape(2, 3), np.asarray(th[6:8]); out = {}
    for i, t in enumerate('xyz'):
        n = float(np.linalg.norm(M[:, i]))
        if n < 1e-6: continue
        r = cuoi = 0.0
        while r - cuoi <= 14:
            x, y = M[:, i] / n * r + t0
            if not (0 <= x < W and 0 <= y < H): break
            if gan[int(y), int(x)] <= 2.5: cuoi = r
            r += 1.0
        out[t] = cuoi / n
    return out


def huong_nhan(D, pkg, f, v, X, th):
    """[30b] vị trí nhãn điểm trên GỐC -> {điểm: hướng}: cụm chữ gần điểm nhất (mực ngoài mọi nét). Máy thử hướng này trước, đè nét thì mới sang hướng khác."""
    import cautruc
    from scipy.ndimage import label as _lb
    from PIL import Image, ImageDraw
    ink = cautruc._ink(D.anh(D.goc_png(pkg, f)).astype(float))[0]; H, W = ink.shape; M, t0 = np.asarray(th[:6]).reshape(2, 3), np.asarray(th[6:8])
    px = lambda p: M @ p + t0; im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)   # noqa: E731
    r = max(3, round(0.008 * max(H, W)))
    for e in [e.split('-') for e in v.get('canh') or []] + [['O', f'_{t}'] for t in 'xyz' if f'_{t}' in X]:
        if e[0] in X and e[1] in X: dr.line([tuple(px(X[e[0]])), tuple(px(X[e[1]]))], fill=255, width=r)
    dt = {k: px(X[k]) for k in X if not k.startswith('_')}
    for z in dt.values(): dr.ellipse([z[0] - r, z[1] - r, z[0] + r, z[1] + r], fill=255)
    lb, n = _lb(ink & (np.array(im) == 0), np.ones((3, 3))); cum = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lb == i)
        if len(ys) >= 15 and 7 <= np.ptp(ys) + 1 <= 0.09 * max(H, W) and np.ptp(xs) + 1 <= 0.09 * max(H, W) and np.ptp(xs) >= 4: cum.append(np.array([xs.mean(), ys.mean()]))
    out = {}
    for k, z in dt.items():
        if not cum: break
        c = min(cum, key=lambda q: np.linalg.norm(q - z)); g = c - z
        if np.linalg.norm(g) > 0.08 * max(H, W) or min(dt, key=lambda j: np.linalg.norm(dt[j] - c)) != k and all(np.linalg.norm(dt[j] - z) > 1 for j in [min(dt, key=lambda j: np.linalg.norm(dt[j] - c))]): continue
        out[k] = ('right', 'above right', 'above', 'above left', 'left', 'below left', 'below', 'below right')[int(round(math.degrees(math.atan2(-g[1], g[0])) / 45)) % 8]
    return out


def gan_trung(X, P, canh):
    """[30b] hai cạnh KHÁC PHƯƠNG trong không gian mà trên giấy gần chập nhau (lệch < 8°, đầu này sát nét kia) -> [(cạnh, cạnh, góc)].
    Người đọc tưởng ba điểm thẳng hàng / mặt phẳng thành đường thẳng (L12_C5_2_4 FIG013 mặt EMND, FIG036 MN sát SA)."""
    out = []; E = [e.split('-') for e in canh]; E = [e for e in E if e[0] in X and e[1] in X]
    for i, (a, b) in enumerate(E):
        for c, d in E[i + 1:]:
            u, w = X[b] - X[a], X[d] - X[c]; p, q = P[b] - P[a], P[d] - P[c]; np_, nq = np.linalg.norm(p), np.linalg.norm(q)
            if np_ < 1e-9 or nq < 1e-9 or np.linalg.norm(np.cross(u, w)) < 1e-6 * np.linalg.norm(u) * np.linalg.norm(w): continue
            g = math.degrees(math.asin(min(1.0, abs(p[0] * q[1] - p[1] * q[0]) / np_ / nq)))
            if g >= 8: continue
            (a0, n0, r0), (c0, r1, n1) = ((P[a], p / np_, np_), (P[c], P[d], nq)) if np_ >= nq else ((P[c], q / nq, nq), (P[a], P[b], np_))
            t = sorted(float((z - a0) @ n0) for z in (c0, r1)); lech = [abs(n0[0] * (z - a0)[1] - n0[1] * (z - a0)[0]) for z in (c0, r1)]
            if min(t[1], r0) - max(t[0], 0) > 0.35 * n1 and max(lech) < 0.45: out.append((f'{a}-{b}', f'{c}-{d}', g))   # chồng dọc ≥ 35%, cách nhau < 0,45 cm
            elif g < 4 and min(lech) < 0.05 and max(t[0], 0) - min(t[1], r0) < 0.05: out.append((f'{a}-{b}', f'{c}-{d}', g))   # nối đuôi nhau thành một đường thẳng
    return out


def nan_thang(M, X, canh):
    """[30a] phép chiếu đo từ ảnh lệch vài phần nghìn: cạnh gần ngang/đứng (≤ 2°) -> đúng ngang/đứng (sửa ma trận chiếu, không sửa tọa độ)"""
    M = M.copy(); L = []
    for e in canh:
        a, b = e.split('-')[:2]
        if a not in X or b not in X: continue
        u = X[b] - X[a]; q = M @ u; n = np.linalg.norm(q)
        if n < 1e-9: continue
        for r in (0, 1):                                               # r = 1: ngang (tung độ ảnh = 0), r = 0: đứng
            if abs(q[r]) / n < math.sin(math.radians(2.0)): L.append((abs(q[r]) / n, r, u / np.linalg.norm(u)))
    for r in (0, 1):
        Q = []
        for _, r_, u in sorted(L, key=lambda z: z[0]):
            if r_ != r: continue
            w = u - sum(((u @ q_) * q_ for q_ in Q), np.zeros(3)); n = np.linalg.norm(w)
            if n > 1e-3 and len(Q) < 2: Q.append(w / n)
        for q_ in Q: M[r] = M[r] - (M[r] @ q_) * q_
    return M


def chieu_theo_goc(D, pkg, f, v, X):
    """[30a] PHÉP CHIẾU CỦA ẢNH GỐC: khớp tọa độ của đề lên mực gốc (phần khớp của so_net) rồi DÙNG LUÔN phép chiếu đó để dựng ->
    bố cục, hướng trục, độ co giống gốc mà không phải đọc px (L12_C5_2_4: 32 hình phải để ảnh vì `huong_truc` không diễn tả được bố cục).
    Tự chạy khi: có ảnh gốc, không có mặt cầu, không khai `chieu` / `goc_px` / `giu_chieu`. Khớp kém -> None (dựng theo `huong_truc` như cũ)."""
    gp = [(k, q) for k, q in (v.get('goc_px') or {}).items() if k in X]
    if len(gp) >= 4 and not v.get('cau') and not v.get('tron') and not v.get('chieu') and not v.get('giu_chieu'):   # hình khối KHÔNG có hệ trục: 4 điểm không đồng phẳng định đúng một phép chiếu
        P_ = np.array([np.r_[X[k], 1.0] for k, _ in gp]); Q_ = np.array([[float(q[0]), -float(q[1])] for _, q in gp])
        if np.linalg.matrix_rank(P_, tol=1e-6 * np.abs(P_).max()) == 4:
            N_ = np.linalg.lstsq(P_, Q_, rcond=None)[0].T; M = N_[:, :3]; lech = float(np.abs(P_ @ N_.T - Q_).max())
            if lech > 12: D.qa(f, f'GỐC VẼ LỆCH — các điểm goc_px lệch tới {lech:.0f} px so với mọi phép chiếu của tọa độ đề; kiểm lại px và tọa độ')
            M = nan_thang(M / np.linalg.norm(M, axis=0).max(), X, list(v.get('canh') or [])); d = np.cross(M[0], M[1]); d = d / np.linalg.norm(d)
            if v.get('khoi') and v.get('khuat'):                       # nhìn từ phía nào: phía làm các cạnh `khuat` (gốc vẽ đứt) khuất thật
                from scipy.spatial import ConvexHull
                tn = list(v['khoi']); F_ = [[tn[i] for i in t_] for t_ in ConvexHull(np.array([X[k] for k in tn])).simplices]
                dem = lambda dd: sum(bi_che((X[a] + X[b]) / 2, dd, F_, X) for a, b in (e.split('-') for e in v['khuat']) if a in X and b in X)   # noqa: E731
                if dem(-d) > dem(d): d = -d
            elif d[2] < 0: d = -d
            print(f'  phép chiếu theo gốc: từ {len(gp)} điểm goc_px, lệch tối đa {lech:.1f} px'); return M, d
    if v.get('cau') or v.get('tron') or v.get('goc_px') or v.get('chieu') or v.get('giu_chieu') or v.get('ti_le_x'): return None
    try: D.anh(D.goc_png(pkg, f))
    except (Exception, SystemExit): return None
    A, _ = chieu(v, X); SEG = []
    for e in list(v.get('canh') or []) + list(v.get('vecto') or []):
        a, b = e.split('-')
        if a in X and b in X: SEG.append((e, X[a], X[b], False))
    if len(SEG) < 5: return None                                       # quá ít nét: nhiều phép chiếu khớp như nhau
    if v.get('truc', 'O' in X):
        ext = max(float(np.abs(p).max()) for p in X.values())
        for i, t in enumerate('xyz'):
            m = max(0.0, max(p[i] for p in X.values())); SEG.append((f'O-_{t}', np.zeros(3), np.eye(3)[i] * (m + 0.25 * ext if m > 1e-9 else 0.6 * ext), False))
    Z = np.array([q for _, p0, p1, _ in SEG for q in (p0, p1)])
    be = np.maximum(Z.max(0) - Z.min(0), 1e-9); SC = [(t, p0 / be, p1 / be, k) for t, p0, p1, k in SEG]   # đơn vị ba trục chênh nhau (6a, 8a, 12a) -> chia theo bề rộng từng trục
    def dat(k):                                                          # đạt: cả hình khớp, hoặc ≥ 70% chiều dài nét khớp chặt (phần còn lại = điểm gốc đặt lệch)
        if not k: return False
        tot = sum(l for _, _, l in k[3]) or 1.0; sai = 1.5 * max(1.0, tot / len(k[3]) / 200); tot_ok = sum(l for _, c, l in k[3] if c <= sai) / tot
        return (k[1] <= 1.6 and k[2] >= 0.7) or (k[1] <= 0.8 and k[2] >= 0.6) or (tot_ok >= 0.7 and sum(c <= sai for _, c, _ in k[3]) >= 5 and k[2] >= 0.6)
    kq = so_net(D, pkg, f, v, SC, lambda p: A @ (p * be), chi_khop=True)
    if not kq: return None
    if not dat(kq): kq = min((kq, so_net(D, pkg, f, v, SC, lambda p: A @ (p * be), chi_khop='rong')), key=lambda k: k[1] - 4 * k[2])   # `huong_truc` khai sai: dò mọi hướng
    th, lech, phu, doan_ = kq; th = np.r_[(th[:6].reshape(2, 3) / be).ravel(), th[6:]]; M = np.diag([1.0, -1.0]) @ th[:6].reshape(2, 3); M = M / np.linalg.norm(M, axis=0).max()
    print(f'  phép chiếu theo gốc: lệch {lech:.2f} px, phủ mực {phu:.0%}')
    if not dat(kq):
        D.qa(f, f'không khớp được phép chiếu của gốc (lệch {lech:.1f} px, phủ {phu:.0%}) -> dựng theo `huong_truc`, bố cục có thể khác gốc; kiểm lại tọa độ/cạnh khai và `huong_truc`'); return None
    xa = [t for t, c, _ in doan_ if c > 3.0]; LECH[:] = [t for t, c, _ in doan_ if c > 1.3]   # > 3 px: báo; > 1,3 px: mực của nét lệch có thể bị tưởng là chữ -> ký hiệu thiếu chỉ báo, không chặn
    if xa: D.qa(f, 'GỐC VẼ LỆCH — đoạn ' + ', '.join(xa[:8]) + ' trên gốc không nằm đúng chỗ theo tọa độ của đề; bản dựng theo đề (kiểm lại tọa độ khai của các điểm này)')
    TH0.append(th); M = nan_thang(M, X, list(v.get('canh') or [])); d = np.cross(M[0], M[1]); d = d / np.linalg.norm(d)
    return M, (d if d[2] > 1e-9 or (abs(d[2]) <= 1e-9 and d[0] > 0) else -d)


def bi_che(P, d, F, X):
    """điểm P bị mặt khối che: tia P + t·d (t > 0) cắt tam giác mặt không chứa P"""
    for tri in F:
        a, b, c = (X[i] for i in tri); e1, e2 = b - a, c - a; h = np.cross(d, e2); det = e1 @ h
        if abs(det) < 1e-12: continue
        s_ = P - a; u = (s_ @ h) / det; q = np.cross(s_, e1); w = (d @ q) / det; t = (e2 @ q) / det
        if u > -1e-9 and w > -1e-9 and u + w < 1 + 1e-9 and t > 1e-6: return True   # [24c] cận mở: tia rơi đúng đường chéo chia mặt vẫn tính là che
    return False


def k_cham_ok(v, g):
    return g not in (v.get('khong_cham') or [])                         # [25b] giao điểm tự chấm, trừ khi khai `khong_cham: [B]`


def cau_che(P, A, fr, CAU3):
    """[25b/25c] khuất khi: P trong quả cầu; hoặc P ở SAU mặt phẳng đứng qua tâm (·fr < 0) và ảnh của P nằm trong viền tròn (bán kính r)"""
    for I, r in CAU3:
        w = P - I
        if w @ w < r * r * (1 - 1e-9): return True
        if w @ fr < 0 and np.linalg.norm(A @ w) < r * (1 - 1e-9): return True
    return False


def _goc_truc(v):
    h = dict(MAC_DINH, **(v.get('huong_truc') or {}))
    return {t: float(h[t]) if isinstance(h[t], (int, float)) else float(HUONG[h[t]]) for t in 'xyz'}


def khop_hinh_dang(D, pkg, f, v, X):
    """[25d] PHƯƠNG ÁN B (người dùng chốt 2026-11-26): khi có `goc_px`, tìm tham số PHÉP CHIẾU SONG SONG làm hình dạng giống gốc nhất.
    Chỉ đổi: trục xiên (góc ±30° quanh `huong_truc`, độ co 0,3–0,8) hoặc khung len/phai (`ti_le` 0,3–0,8, `goc_sau` 20–70°).
    Không đổi tọa độ/số đo của đề; phép chiếu song song giữ thuộc, song song, tỉ lệ, tiếp xúc -> không sai logic toán."""
    import hinhdang as HDm
    c = v.get('chieu') or {}
    if not v.get('goc_px') or c.get('kieu', 'xien') == 'vuong_goc' or v.get('giu_chieu'): return None
    try: img = D.anh(D.goc_png(pkg, f))
    except (Exception, SystemExit): D.qa(f, 'CHƯA KIỂM ĐƯỢC: hình dạng so với gốc (goc_px) — không đọc được ảnh gốc'); return None
    m = HDm.muc(img); G2 = {k: (float(q[0]), -float(q[1])) for k, q in v['goc_px'].items() if k in X}
    if len(G2) < 3: D.qa(f, 'goc_px cần ≥ 3 điểm đã khai để so hình dạng'); return None
    vg = HDm.vien_tron(m); vong_goc = (vg[0], -vg[1], vg[2]) if vg else None
    I0 = None
    if v.get('cau'):
        c0 = v['cau'][0]
        if c0.get('tam') in X: I0 = (X[c0['tam']], so(c0['r']))
    khung = c.get('len') is not None and c.get('phai') is not None
    tren_net = set()                                                   # cặp điểm khai cùng nằm trên một đoạn `canh`/`vecto` (kể cả điểm giữa, vd. B, C trên A–d)
    for e_ in list(v.get('canh') or []) + list(v.get('vecto') or []):
        a_, b_ = e_.split('-')
        if a_ not in X or b_ not in X: continue
        u_ = X[b_] - X[a_]; L_ = float(u_ @ u_) or 1.0
        tren = [k for k in G2 if abs(np.linalg.norm(np.cross(X[k] - X[a_], u_))) < 1e-6 * L_ ** 0.5 * (1 + L_ ** 0.5) and -1e-9 <= float((X[k] - X[a_]) @ u_) / L_ <= 1 + 1e-9]
        tren_net |= {frozenset((p_, q_)) for i_, p_ in enumerate(tren) for q_ in tren[i_ + 1:]}
    tg = _goc_truc(v) if not khung and (v.get('truc', 'O' in X)) else None
    def thu(par):
        w = dict(v); w['chieu'] = dict(c)
        if khung: w['chieu'].update({'ti_le': par[0], 'goc_sau': par[1]})
        else: w['ti_le_x'] = par[0]; w['huong_truc'] = dict(_goc_truc(v), x=par[1])
        FRONT.clear(); A, d = chieu(w, X); P2 = {k: A @ X[k] for k in G2}
        vm = None
        if I0 is not None: q = A @ I0[0]; vm = (q[0], q[1], I0[1])
        tr = {t: A[:, i] for i, t in enumerate('xyz')} if tg else None
        cc, l = HDm.chi_phi(P2, G2, vm, vong_goc, tr, tg, tren_net)
        cc += 0.3 * math.log(par[0] / 0.5) ** 2 + (0.05 * ((par[1] - 45) / 45) ** 2 if khung else 0.0)   # gần quy ước SGK (co ½, xiên 45°) khi các lựa chọn ngang nhau
        return cc, l, w
    if khung: cands = [(k_, g_) for k_ in np.arange(0.3, 0.81, 0.05) for g_ in range(20, 71, 5)]
    else:
        gx = _goc_truc(v)['x']; cands = [(k_, gx + dg) for k_ in np.arange(0.3, 0.81, 0.05) for dg in range(-30, 31, 3)]
    goc0 = thu((float(c.get('ti_le', 0.5)), float(c.get('goc_sau', 45))) if khung else (float(v.get('ti_le_x', 0.5)), _goc_truc(v)['x']))
    best = min(((thu(p_), p_) for p_ in cands), key=lambda z: z[0][0])
    FRONT.clear()
    (cc, lech, w), par = best
    ten = ('ti_le', 'goc_sau') if khung else ('ti_le_x', 'goc_x')
    print(f'  hình dạng: chi phí {goc0[0]:.3f} -> {cc:.3f} với {ten[0]} = {par[0]:.2f}, {ten[1]} = {par[1]:.0f}° (chỉ đổi phép chiếu song song)')
    return {'v': w, 'lech': lech, 'm': img, 'G2': G2, 'muc': m}


def bao_cao_hinh_dang(D, f, v, X, A, SEG, HD):
    """[25d] mục còn lệch sau khi đã chỉnh phép chiếu = gốc khác đề về hình dạng -> QA (không chặn, G13); kèm so nét liền/đứt từng đoạn"""
    import hinhdang as HDm
    lech = list(HD['lech']); gp = v['goc_px']
    for e in v.get('canh') or []:
        a, b = e.split('-')
        if a in gp and b in gp and a in X and b in X:
            sg = HDm.net_doan(HD['muc'], gp[a], gp[b])
            u = X[b] - X[a]; L2 = float(u @ u) or 1.0; pcs = []
            for ten, p0, p1, dut in SEG:
                if ten == e: pcs.append((float((p0 - X[a]) @ u) / L2, float((p1 - X[a]) @ u) / L2, dut))
            sm = HDm.chuoi_net(pcs)
            if sg and '-' not in sg and sg != sm: lech.append(('net', e, sg, sm))
    if lech:
        D.qa(f, 'HÌNH DẠNG khác gốc sau khi đã chỉnh phép chiếu (vẫn đúng đề — gốc khác đề): ' + '; '.join(HDm.chu(l) for l in lech[:6]) + (f' (+{len(lech) - 6} mục)' if len(lech) > 6 else ''))
    else: print('  hình dạng: KHỚP gốc (hướng, vị trí tương đối, trong/ngoài viền, nét liền/đứt)')


def _da_giao(f):
    import os, pathlib, yaml
    p = pathlib.Path(os.environ.get('MATHDB_CFG', '.')) / 'CHECKLIST_duyet.yaml'
    try: return p.exists() and f in (yaml.safe_load(p.read_text(encoding='utf-8')) or {})
    except Exception: return False


def kiem_khoi(D, pkg, f, v, de):
    """[10a] đề nêu 'hình hộp ABCD.A'B'C'D'' / 'chóp S.ABCD' / 'lăng trụ …' / 'tứ diện …' -> đủ đỉnh (diem) + cạnh (canh), không thì CHẶN.
    Trước: khai 5 cạnh của hình hộp vẫn qua mọi cửa (4_4 FIG004). Miễn: `bo_khoi: "lý do"`; hình đã duyệt ở gói giao -> QA."""
    t = (de or ('', '', ''))[2] if isinstance(de, tuple) else ''
    import khoi_de
    ten = {}                                                           # [30a] A_1 có nhãn $A'$ = điểm A' của đề
    for k, n_ in (v.get('nhan') or {}).items():
        m = re.fullmatch(r"\$([A-Z])('+)\$", str(n_.get('chu') if isinstance(n_, dict) else n_))
        if m: ten[k] = m[1] + m[2]
    dt = lambda k: ten.get(k, k)                                        # noqa: E731
    td, tc = khoi_de.thieu(t, {dt(k): x for k, x in (v.get('diem') or {}).items()}, ['-'.join(map(dt, e.split('-'))) for e in v.get('canh') or []])
    if not (td or tc): return
    msg = 'THIẾU ĐỈNH/CẠNH của khối trong đề: ' + (f'đỉnh {td} ' if td else '') + (f'cạnh {tc}' if tc else '') + \
          ' — thêm vào dung.yaml (`python3 tools/khoi_de.py thu "<đề>"` in khung đủ), hoặc `bo_khoi: "lý do"` nếu gốc chỉ vẽ một phần'
    if v.get('bo_khoi'): D.qa(f, 'bo_khoi: ' + str(v['bo_khoi']) + ' — ' + msg)
    elif _da_giao(f): D.qa(f, msg + ' (hình đã duyệt ở gói giao: chỉ báo)')
    else: D.die(f'{f}: {msg}')


def mau_goc(D, pkg, f):
    """[10a] màu nét/chấm của ảnh gốc (G0.2 TÁI TẠO MÀU GỐC; trước: mẫu oxyz luôn vẽ đen) -> (hex nét | None, hex chấm | None)"""
    try:
        from PIL import Image
        a = np.asarray(Image.open(D.goc_png(pkg, f)).convert('RGB')).astype(int)
    except (Exception, SystemExit): return None, None   # không có ảnh gốc (ca kiểm thử, hình chưa có gốc): giữ đen
    from scipy.ndimage import binary_dilation, binary_opening, minimum_filter
    s = a.max(2) - a.min(2); m = (s > 60) & (a.max(2) > 40)
    mang = binary_dilation(binary_opening(a.min(2) < 235, np.ones((13, 13), bool)), iterations=2); mang &= a.max(2) > 150   # [30a] mảng tô (mặt hồng, xanh) không phải màu nét
    m &= ~mang; sang = a.sum(2); loi = (sang < 480) & (sang == minimum_filter(sang, 3)) & ~mang   # lõi nét = điểm tối nhất quanh nó
    if m.mean() < 0.003 or (loi.sum() > 30 and (s[loi] > 60).mean() < 0.25): return None, None      # lõi đen, chỉ viền có màu = khử răng cưa ClearType (L12_C5_2_4 FIG029 từng bị vẽ xanh)
    px = a[m]; mx = px.max(1); mn = px.min(1); d = np.maximum(mx - mn, 1)
    r, g, b = px[:, 0], px[:, 1], px[:, 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    bins = np.bincount((h // 20).astype(int) % 18, minlength=18)
    o = np.argsort(bins)[::-1]
    hx = lambda k: '%02X%02X%02X' % tuple(int(c) for c in np.median(px[(h // 20).astype(int) % 18 == k], 0))   # noqa: E731
    net = hx(o[0]); cham = None
    xa_ = lambda k, k0: min(abs(int(k) - int(k0)), 18 - abs(int(k) - int(k0)))   # noqa: E731
    to = None                                                          # [30a] sắc của mảng tô: viền mảng tô không được nhận là màu chấm
    if (mang & (s > 60)).sum() > 50:
        c = np.median(a[mang & (s > 60)], 0); M_, m_ = c.max(), c.min(); d_ = max(M_ - m_, 1)
        to = int((((c[1] - c[2]) / d_ % 6) if M_ == c[0] else ((c[2] - c[0]) / d_ + 2) if M_ == c[1] else ((c[0] - c[1]) / d_ + 4)) * 3) % 18
    k2 = next((k for k in o[1:] if to is None or xa_(k, to) >= 2), o[1])
    if bins[k2] >= 0.015 * bins[o[0]] and xa_(k2, o[0]) >= 2 and (to is None or xa_(k2, to) >= 2): cham = hx(k2)
    return net, cham


def mau_mat(D, pkg, f):
    """[30a] màu MẢNG TÔ của gốc (mặt hồng, xanh) -> hex | None (gốc tô xám / không tô: giữ `mdb xam`)"""
    from scipy.ndimage import binary_opening
    try: a = np.asarray(D.anh(D.goc_png(pkg, f)), float)
    except (Exception, SystemExit): return None
    if a.ndim < 3: return None
    a = a[..., :3] * (255 if a.max() <= 1.5 else 1); m = binary_opening(a.min(2) < 235, np.ones((13, 13), bool))
    if m.mean() < 0.01: return None
    c = np.median(a[m], 0); return '%02X%02X%02X' % tuple(int(x) for x in c) if c.max() - c.min() > 25 else None


def ve(D, pkg, f, v, kt, de):
    if isinstance(de, dict): de = de.get(f)                           # [24e] dung.cmd_ve truyền CẢ bảng đề {FIG: (mã, đáp án, đề)}: trước đây doi_chieu_de không bao giờ chạy
    X = dung_diem(D, f, v.get('diem'))
    doi_chieu_de(D, f, X, de)
    kiem_khoi(D, pkg, f, v, de)                                         # [10a] khối đề nêu phải đủ đỉnh + cạnh
    HD = khop_hinh_dang(D, pkg, f, v, X) if v.get('cau') or v.get('tron') or v.get('chieu') else None                                # [25d] so HÌNH DẠNG với gốc: chỉ đổi tham số phép chiếu song song
    if HD: v = HD['v']
    KHOP.clear(); FRONT.clear(); TH0.clear(); LECH.clear(); TG = chieu_theo_goc(D, pkg, f, v, X); FRONT.clear(); A, d = TG or chieu(v, X)   # [30a]
    if KHOP:
        print(f'  khớp hướng nhìn theo gốc: phương vị {KHOP[0][0]:.1f}°, cao {KHOP[0][1]:.1f}°, xoay {KHOP[0][2]:.1f}° — lệch hướng cạnh TB {KHOP[0][3]:.1f}°')
        if KHOP[0][4]: D.qa(f, f'GỐC KHÁC ĐỀ: hướng cạnh {", ".join(KHOP[0][4])} trên gốc không khớp được với tọa độ đề ở mọi hướng nhìn -> hình vẽ đúng đề, xem trang so sánh')
    co_truc = v.get('truc', 'O' in X)
    ext = max([float(np.abs(p).max()) for p in X.values()] + [1.0])
    CAU3 = []
    for c_ in v.get('cau') or []:
        if c_.get('tam') in X: CAU3.append((X[c_['tam']], so(c_['r'])))
    ext = max([ext] + [float(np.abs(I).max()) + r for I, r in CAU3])
    if co_truc:                                                        # đầu trục: vượt điểm xa nhất 25% ([25b] kể cả mặt cầu)
        for i, t in enumerate('xyz'):
            m = max([p[i] for p in X.values()] + [I[i] + r for I, r in CAU3] + [0.0]); X[f'_{t}'] = np.eye(3)[i] * (m + 0.25 * ext if m > 1e-9 else 0.6 * ext)
        X.setdefault('O', np.zeros(3))
        for i, t in enumerate('xyz'):                                    # [25d] đầu trục phải LÓ RA ngoài viền cầu trên hình (độ dài trục không phải số liệu đề)
            for I, r in CAU3:
                e_ = np.eye(3)[i]; L_ = float(X[f'_{t}'] @ e_)
                for _ in range(60):
                    if np.linalg.norm(A @ (L_ * e_ - I)) > 1.18 * r or L_ <= 0: break
                    L_ *= 1.06
                X[f'_{t}'] = e_ * L_
    P2 = {k: A @ p for k, p in X.items()}
    FR = mat_truoc(A, d)                                               # [25c] phía trước của cầu (mặt phẳng đứng)
    CAU = []                                                           # [25a] mặt cầu: viền = ảnh của đường tròn lớn ⟂ hướng nhìn
    for c_ in v.get('cau') or []:
        if c_.get('tam') not in X: D.die(f'{f}: oxyz cau {c_}: cần tam (điểm đã khai) và r')
        r_ = so(c_['r']); dn = FR; e1 = np.cross(dn, [0, 0, 1.0]) if abs(dn[2]) < 0.999 else np.cross(dn, [1.0, 0, 0]); e1 = e1 / np.linalg.norm(e1); e2 = np.cross(dn, e1)   # [25c] viền = đường tròn lớn trong mặt phẳng đứng
        vien = [A @ (X[c_['tam']] + r_ * (math.cos(t_) * e1 + math.sin(t_) * e2)) for t_ in np.linspace(0, 2 * math.pi, 145)]
        CAU.append((c_, r_, dn, vien)); P2.update({f'_cau{len(CAU)}_{i}': q_ for i, q_ in enumerate(vien[::6])})
    xs = np.array(list(P2.values())); lo, hi = xs.min(0), xs.max(0); rong = max(hi[0] - lo[0], 1e-9)
    try:
        a_ = D.anh(D.goc_png(pkg, f)); H_, W_ = a_.shape[:2]; rong_cm = D.khung_in(kt, f, W_, H_) * W_ / D.PT; co_goc = True
    except (Exception, SystemExit): co_goc = False; rong_cm = 5.0; D.qa(f, 'không có ảnh gốc/cỡ in -> rộng 5 cm')
    s = 0.88 * rong_cm / rong
    TRUC_GIAY = co_truc and co_goc and not CAU3 and (v.get('chieu') or {}).get('kieu', 'xien') != 'vuong_goc'
    if TRUC_GIAY:                                                       # [30b] độ dài trục tính TRÊN GIẤY: đầu trục ló ra ngoài hình
        DG = dau_truc_goc(D, pkg, f, X, TH0[0]) if TH0 else None
        for _ in range(4):
            dau_truc(X, A, s, v.get('truc_dai') or {}, DG); P2 = {k: A @ p for k, p in X.items()}
            xs = np.array(list(P2.values())); lo, hi = xs.min(0), xs.max(0); s = 0.88 * rong_cm / max(hi[0] - lo[0], 1e-9)
    T = lambda k: tuple(float(c) for c in (P2[k] - lo) * s)
    if (v.get('chieu') or {}).get('kieu', 'xien') == 'vuong_goc':
        cc = v.get('chieu') or {}
        if 'phuong_vi' in cc or 'do_cao' in cc: D.qa(f, 'chiếu vuông góc theo góc khai tay (`chieu.phuong_vi/do_cao`) — không khớp theo gốc; bỏ hai khóa này + khai `goc_px` để máy quay theo gốc (12f)')
        elif not KHOP: D.qa(f, 'có mặt cầu, chưa khai `goc_px` (đầu các cạnh, px ảnh gốc đọc trên lưới) hoặc `huong_truc` -> hướng nhìn mặc định, có thể khác gốc (12f)')
    elif not TG and not v.get('huong_truc') and not (v.get('chieu') or {}).get('len'): D.qa(f, 'chưa khai `huong_truc` -> hướng trục SGK mặc định; nhìn gốc rồi khai cho giống hướng gốc (G13 mục 3)')
    V = D.Ve(f, f'oxyz {len(X)} điểm'); V.chat = bool(CAU) or co_goc   # [30a] có ảnh gốc: đặt nhãn chặt như nhancheck · [25b] chỉ hình có mặt cầu (ca oxyz cũ không đổi)
    F = []
    if v.get('khoi'):
        from scipy.spatial import ConvexHull
        ten = list(v['khoi']); F = [[ten[i] for i in s_] for s_ in ConvexHull(np.array([X[k] for k in ten])).simplices]
    khuat = {tuple(sorted(e.split('-'))) for e in v.get('khuat') or []}
    def phu_canh(a, b):
        """[24c] khoảng tham số trên a->b đã có cạnh của hình nằm trùng (trục đi qua cạnh): trục không vẽ đè ở đó
        (hai nét đứt lệch pha chồng nhau trông thành nét liền — L12_C5_2_4 FIG039 SA, AD)"""
        u = X[b] - X[a]; L2 = float(u @ u); out = []
        for e in v.get('canh') or []:
            p_, q_ = e.split('-')
            if p_ not in X or q_ not in X: continue
            tt = []
            for k_ in (p_, q_):
                w = X[k_] - X[a]; t_ = float(w @ u) / L2
                if np.linalg.norm(w - t_ * u) > 1e-9 * (1 + math.sqrt(L2)): break
                tt.append(t_)
            else:
                out.append((min(tt), max(tt)))
        return out
    SEG = []                                                           # [24e] mọi đoạn đã vẽ (cm) + liền/đứt -> so_net so với gốc
    thay = {tuple(sorted(e.split('-'))) for e in v.get('thay') or []}
    def doan(a, b, kieu_lien, mui='', bo=()):
        ten = f'{a}-{b}'
        if tuple(sorted((a, b))) in khuat: V.net([T(a), T(b)], 'mdb phu' + mui); SEG.append((ten, X[a], X[b], True)); return
        if tuple(sorted((a, b))) in thay or (not F and not CAU3 and not bo): V.net([T(a), T(b)], kieu_lien + mui); SEG.append((ten, X[a], X[b], False)); return
        n = 48; tm = [(i + .5) / n for i in range(n)]
        th = [('bo' if any(x0 - 1e-9 <= t_ <= x1 + 1e-9 for x0, x1 in bo) else not ((F and bi_che(X[a] + (X[b] - X[a]) * t_, d, F, X)) or (CAU3 and cau_che(X[a] + (X[b] - X[a]) * t_, A, FR, CAU3)))) for t_ in tm]
        i = 0
        while i < n:                                                   # tách đoạn thấy / khuất / bỏ (trùng cạnh)
            j = i
            while j < n and th[j] == th[i]: j += 1
            if th[i] != 'bo':
                p0 = X[a] + (X[b] - X[a]) * i / n; p1 = X[a] + (X[b] - X[a]) * j / n
                q0, q1 = (tuple(float(c) for c in (A @ p - lo) * s) for p in (p0, p1))
                V.net([q0, q1], (kieu_lien if th[i] else 'mdb phu') + ((mui or (MUI_TRUC if kieu_lien == 'mdb truc' and not th[i] else '')) if j == n else '')); SEG.append((ten, p0, p1, not th[i]))
            i = j
    VIEN = []
    for m_ in v.get('mat') or []:                                    # [13g] mặt tô xám (dưới nét)
        if isinstance(m_, dict):                                       # [25b] {dinh: [...], vien: true}
            if m_.get('vien'): VIEN.append(list(m_['dinh']))
            m_ = m_['dinh']
        if any(k not in X for k in m_): D.die(f'{f}: oxyz mat {m_}: điểm chưa khai')
        V.B.append(f'\\fill[mdb xam] {V.pl([T(k) for k in m_])} -- cycle;')
    MP = {'xy': (0, 1), 'yz': (1, 2), 'xz': (0, 2)}
    for c_ in v.get('tron') or []:                                   # [13g] đường tròn tâm P bán kính r trong mặt phẳng // mp
        if c_.get('tam') not in X or c_.get('mp', 'xy') not in MP: D.die(f'{f}: oxyz tron {c_}: cần tam (điểm đã khai), r, mp: xy|yz|xz')
        i_, j_ = MP[c_.get('mp', 'xy')]; r_ = so(c_['r']); pts = []
        for t_ in np.linspace(0, 2 * math.pi, 97):
            q_ = X[c_['tam']].copy(); q_[i_] += r_ * math.cos(t_); q_[j_] += r_ * math.sin(t_); pts.append(tuple(float(z) for z in (A @ q_ - lo) * s))
        V.net(pts, 'mdb phu' if c_.get('kieu') == 'dut' else 'mdb canh')
    MPc = {'xy': (0, 1, 2), 'yz': (1, 2, 0), 'xz': (0, 2, 1)}
    for c_, r_, dn, vien in CAU:                                       # [25a] viền liền + đường tròn lớn (nửa trước liền, nửa sau đứt)
        V.net([tuple(float(z) for z in (q_ - lo) * s) for q_ in vien], 'mdb canh')
        xd = c_.get('xich_dao', 'xy')
        if xd in ('khong', 'none', False): xd = None
        if xd is not None and xd not in MPc: D.die(f'{f}: oxyz cau.xich_dao = {xd} — dùng xy | yz | xz | khong')
        i_, j_, k_ = MPc[xd or 'xy']; n_ = np.zeros(3); n_[k_] = 1.0
        if xd and abs(n_ @ dn) > 0.999: D.die(f'{f}: oxyz cau: hướng nhìn vuông góc mặt {xd} — chọn xich_dao khác hoặc khong')
        pts = []
        qa_ = np.cross(n_, dn); vuong_goc = np.allclose(A @ A.T, np.eye(2), atol=1e-9)
        tren = [k for k in X if not k.startswith('_') and abs(np.linalg.norm(X[k] - X[c_['tam']]) - r_) < 1e-6 * (1 + r_) and abs((X[k] - X[c_['tam']]) @ n_) < 1e-6 * (1 + r_)]
        Mx = A @ np.column_stack([np.eye(3)[i_], np.eye(3)[j_]]); lo_ra = float(np.linalg.svd(Mx)[1][0])   # ảnh thật của đường tròn lớn lòi khỏi viền bao nhiêu
        if xd and not vuong_goc and np.linalg.norm(qa_) > 1e-6 and not tren and lo_ra > 1.03:   # [25d] gần như không lòi (≤ 3%) -> ảnh thật (trục xuyên cầu nằm đúng trên elip)
            # [25c] QUY ƯỚC SGK (chiếu xiên): đường tròn lớn nằm ngang vẽ thành elip TRỤC NGANG, tiếp xúc viền tròn ở hai đầu, nửa trước
            # liền / nửa sau đứt (ảnh thật là elip nghiêng lòi ra ngoài viền). Có điểm khai nằm trên đường tròn này -> giữ ảnh thật.
            qa_ = qa_ / np.linalg.norm(qa_); qb = dn - (dn @ n_) * n_; qb = qb / np.linalg.norm(qb)
            ea = A @ qa_; eb = A @ qb; eb = eb - (eb @ ea) / (ea @ ea) * ea; Ic = A @ X[c_['tam']]
            for t_ in np.linspace(0, 2 * math.pi, 193):
                pts.append((bool(math.sin(t_) >= -1e-9), tuple(float(z) for z in (Ic + r_ * (math.cos(t_) * ea + math.sin(t_) * eb) - lo) * s)))
        else:
          for t_ in np.linspace(0, 2 * math.pi, 193):
            u_ = np.zeros(3); u_[i_] = math.cos(t_); u_[j_] = math.sin(t_); q3 = X[c_['tam']] + r_ * u_
            pts.append((bool(u_ @ dn >= -1e-9), tuple(float(z) for z in (A @ q3 - lo) * s)))   # u·d ≥ 0: phía người nhìn
        i0 = 0
        while xd and i0 < len(pts) - 1:
            j0 = i0
            while j0 < len(pts) - 1 and pts[j0 + 1][0] == pts[i0][0]: j0 += 1
            seg = [p_[1] for p_ in pts[i0:j0 + 2]]
            V.net(seg, 'mdb canh' if pts[i0][0] else 'mdb phu'); i0 = j0 + 1 if j0 > i0 else i0 + 1
        if c_.get('cat_mp'):                                           # [25b] đường tròn giao cầu ∩ mp(ABC)
            if len(c_['cat_mp']) != 3 or any(k not in X for k in c_['cat_mp']): D.die(f'{f}: oxyz cau.cat_mp {c_["cat_mp"]}: cần 3 điểm đã khai')
            P0, P1, P2_ = (X[k] for k in c_['cat_mp']); nn = np.cross(P1 - P0, P2_ - P0); nn = nn / np.linalg.norm(nn)
            I = X[c_['tam']]; dd = (I - P0) @ nn; H = I - dd * nn; rr2 = r_ * r_ - dd * dd
            if rr2 <= 1e-12: D.die(f'{f}: oxyz cau.cat_mp: mặt phẳng không cắt cầu (d = {abs(dd):.4g} ≥ R = {r_:.4g})')
            e1 = P1 - P0; e1 = e1 - (e1 @ nn) * nn; e1 /= np.linalg.norm(e1); e2 = np.cross(nn, e1); rr = math.sqrt(rr2); pts = []
            for t_ in np.linspace(0, 2 * math.pi, 193):
                q3 = H + rr * (math.cos(t_) * e1 + math.sin(t_) * e2); pts.append((bool((q3 - I) @ dn >= -1e-9), tuple(float(z) for z in (A @ q3 - lo) * s)))
            i0 = 0
            while i0 < len(pts) - 1:
                j0 = i0
                while j0 < len(pts) - 1 and pts[j0 + 1][0] == pts[i0][0]: j0 += 1
                V.net([p_[1] for p_ in pts[i0:j0 + 2]], 'mdb canh' if pts[i0][0] else 'mdb phu'); i0 = j0 + 1 if j0 > i0 else i0 + 1
    for m_ in VIEN:                                                     # [25b] viền mặt phẳng: bị cầu/khối che -> đứt
        for a, b in zip(m_, m_[1:] + m_[:1]): doan(a, b, 'mdb canh')
    for k in X:
        if not k.startswith('_'): V.neo.append(T(k))
    if co_truc:
        for t in 'xyz': doan('O', f'_{t}', 'mdb truc', bo=phu_canh('O', f'_{t}'))
    for e in v.get('canh') or []:
        a, b = e.split('-')
        if a not in X or b not in X: D.die(f'{f}: oxyz cạnh {e}: điểm chưa khai')
        doan(a, b, 'mdb canh')
    for e in v.get('vecto') or []:
        a, b = e.split('-')
        if a not in X or b not in X: D.die(f'{f}: oxyz vectơ {e}: điểm chưa khai')
        doan(a, b, 'line width=0.9pt', ',-{Stealth[length=2mm,width=1.5mm]}')
    for g_ in v.get('goc_vuong') or []:                               # [24c] ô vuông nhỏ tại đỉnh giữa
        if len(g_) != 3 or any(k not in X for k in g_): D.die(f'{f}: oxyz goc_vuong {g_}: cần [P, Đỉnh, Q] là điểm đã khai')
        p_, o_, q_ = (X[k] for k in g_); u_ = p_ - o_; w_ = q_ - o_
        if abs(u_ @ w_) > 1e-6 * (np.linalg.norm(u_) * np.linalg.norm(w_) + 1e-12): D.die(f'{f}: oxyz goc_vuong {g_}: góc không vuông theo tọa độ đã khai')
        r_ = 0.09 * min(np.linalg.norm(u_), np.linalg.norm(w_)); u_ = u_ / np.linalg.norm(u_) * r_; w_ = w_ / np.linalg.norm(w_) * r_
        pp = [tuple(float(c) for c in (A @ z_ - lo) * s) for z_ in (o_ + u_, o_ + u_ + w_, o_ + w_)]
        V.net(pp, 'mdb canh, line width=0.4pt', can=False)
    r_ch = v.get('co_cham', 1.6)                                       # [24d] chấm điểm cỡ như hình gốc SGK (0.6pt cũ gần như không thấy)
    for k in list(v.get('cham') or []) + [g for g in GIAO if g not in (v.get('cham') or []) and k_cham_ok(v, g)]: V.L.append(f'\\fill {V.p(T(k))} circle ({r_ch}pt);')
    nh = v.get('nhan') or {}
    TAT = V.nhan.__defaults__[0]; HN = {}
    if co_goc and TH0:
        HN = huong_nhan(D, pkg, f, v, X, TH0[0])
    uu_ = lambda k: (HN[k],) + tuple(sorted((u for u in TAT if u != HN[k]), key=lambda u: -np.dot(VT[u], VT[HN[k]]))) if k in HN else TAT   # noqa: E731
    for e1, e2, g in (gan_trung(X, {k: (A @ p - lo) * s for k, p in X.items()}, v.get('canh') or []) if co_goc and not CAU3 else []):
        D.qa(f, f'HAI NÉT GẦN TRÙNG — {e1} và {e2} lệch {g:.0f}° trên giấy, dễ đọc nhầm thành một đường thẳng: đổi vị trí điểm tùy ý (M, N…) hoặc hướng trục `huong_truc: {{x: số độ}}` + `giu_chieu: true`')
    if TRUC_GIAY:                                                       # [30b] tên trục sát mũi tên: trục dựng -> bên cạnh, trục ngang -> dưới
        for t in 'xyz':
            q0, q1 = np.array(T('O')), np.array(T(f'_{t}')); w = (q1 - q0) / max(np.linalg.norm(q1 - q0), 1e-9); q_ = tuple(q1 - w * 0.08)
            V.nhan(q_, f'${t}$', ('right', 'left', 'above') if abs(w[1]) > 0.92 else ('below', 'above', 'right') if abs(w[1]) < 0.35 else ('below right', 'above left', 'below', 'above', 'left', 'right') if w[0] * w[1] > 0 else ('below left', 'above right', 'below', 'above', 'left', 'right'), xa=(3.2, 4.5, 6.0, 8.0, 11.0))
    elif co_truc:
        for t in 'xyz': V.nhan(T(f'_{t}'), f'${t}$', ('below right', 'right', 'above left', 'below left', 'above'))
    for k in X:
        if k.startswith('_'): continue
        txt = nh.get(k, f'${k}$')
        if isinstance(txt, dict):                                      # [24c] {chu, vi_tri}
            if txt.get('chu'): V.nhan(T(k), txt['chu'], (txt['vi_tri'],) if txt.get('vi_tri') else uu_(k), nen_trang=bool(txt.get('nen')))
        elif txt: V.nhan(T(k), txt, uu_(k))
    for e, txt in (v.get('nhan_canh') or {}).items():                 # [24c] nhãn độ dài giữa đoạn
        a, b = e.split('-')
        if a not in X or b not in X: D.die(f'{f}: oxyz nhan_canh {e}: điểm chưa khai')
        m_ = tuple(float(c) for c in (A @ ((X[a] + X[b]) / 2) - lo) * s); V.neo.append(m_)
        if isinstance(txt, dict): V.nhan(m_, txt['chu'], (txt['vi_tri'],) if txt.get('vi_tri') else V.nhan.__defaults__[0])
        else: V.nhan(m_, txt)
        q_ = re.search(r'at \((-?[\d.]+),(-?[\d.]+)\)', V.N[-1])       # [30a] nhãn phải gần ĐÚNG cạnh của nó hơn mọi cạnh khác (a√2 của OC từng nằm ngoài BC, đọc thành BC = a√2)
        if q_:
            c_ = np.array([float(q_[1]), float(q_[2])]); T2 = lambda p: (A @ p - lo) * s   # noqa: E731
            def kc(p, q):
                p, q = T2(p), T2(q); w = q - p; return float(np.linalg.norm(c_ - p - np.clip((c_ - p) @ w / max(w @ w, 1e-12), 0, 1) * w))
            rieng = kc(X[a], X[b]); lam = [(kc(p, q), t) for t, p, q, _ in SEG if np.linalg.norm(np.cross(q - p, X[b] - X[a])) > 1e-6]
            if lam and min(lam)[0] < 0.7 * rieng: D.qa(f, f'NHÃN SAI CHỖ — `{txt if isinstance(txt, str) else txt["chu"]}` của {e} nằm gần {min(lam)[1]} hơn: khai `vi_tri`, hoặc ghi số đo cạnh tên điểm như gốc')
    if HD: bao_cao_hinh_dang(D, f, v, X, A, SEG, HD)
    fit = so_net(D, pkg, f, v, SEG, lambda q: (A @ q - lo) * s, F, X, d, th0=TH0[0] if TH0 else None)
    ky_hieu_de(D, f, v, X, de, fit)
    return to_mau(D, pkg, f, v, V.tex())


def to_mau(D, pkg, f, v, tex):
    """[10a] gốc có màu -> nét cạnh (liền/đứt) + chấm điểm lấy màu gốc (máy đo); `mau: khong` = đen; `mau: {net: '#hex', cham: '#hex'}` = khai tay"""
    m = v.get('mau')
    if m == 'khong': return tex
    if isinstance(m, dict): net, cham = (str(m.get('net') or '').lstrip('#') or None), (str(m.get('cham') or '').lstrip('#') or None)
    else:
        net, cham = mau_goc(D, pkg, f)
        if net: D.qa(f, f'màu gốc (máy đo): nét #{net}' + (f', chấm #{cham}' if cham else '') + " — sai thì khai `mau: {net: '#hex', cham: '#hex'}` hoặc `mau: khong`"
                     + (' · gốc có chấm màu mà chưa khai `cham: [..]` — khai các điểm gốc chấm' if cham and not v.get('cham') else ''))
    mat = str(m['mat']).lstrip('#') if isinstance(m, dict) and m.get('mat') else (mau_mat(D, pkg, f) if v.get('mat') else None)
    if mat: tex = tex.replace('\\fill[mdb xam]', '\\fill[mdbmat]').replace('\\begin{tikzpicture}', '\\definecolor{mdbmat}{HTML}{%s}\n\\begin{tikzpicture}' % mat, 1)
    if not (net or cham): return tex
    L = tex.split('\n'); i = next(k for k, l in enumerate(L) if l.startswith('\\begin{tikzpicture}'))
    if net:
        L[i] = L[i].replace('[mdb,', '[mdb,mdb canh/.append style={draw=mdbnet},mdb phu/.append style={draw=mdbnet},', 1)
        L.insert(i, '\\definecolor{mdbnet}{HTML}{%s}' % net); i += 1
    if cham:
        L.insert(i, '\\definecolor{mdbcham}{HTML}{%s}' % cham)
        L = [l.replace('\\fill (', '\\fill[mdbcham] (') if 'circle (' in l else l for l in L]
    return '\n'.join(L)


def so_net(D, pkg, f, v, SEG, cm, F=(), X=None, d_moi=None, chi_khop=False, th0=None):
    """[24e] so nét LIỀN/ĐỨT từng đoạn với ảnh gốc (L12_C5_2_4: FIG018/028/033/039 máy đoán khuất sai mà không ai báo).
    Khớp PHÉP CHIẾU SONG SONG bất kỳ (ma trận 2×3 + tịnh tiến, 8 tham số — gốc có thể nghiêng trục khác huong_truc) từ tọa độ
    3D lên px gốc theo mực; đo tỉ lệ có mực dọc đoạn (bỏ 15% hai đầu và chỗ cắt nét khác): ≥ 86% liền, 22–86% có ≥ 2 khe
    -> đứt. [24f] So theo THỨ BẬC đúng đề > gốc: gốc khác đề (theo hướng nhìn của gốc) -> QA GỐC KHÁC ĐỀ; hướng nhìn mình khác gốc
    -> QA; chỉ CHẶN khi gốc ĐÚNG đề, cùng hướng nhìn mà bản dựng khác. Khớp kém -> QA. Ảnh QA/dung/F_net.png (xanh lá liền, cam đứt,
    đỏ = bản dựng sai, tím = gốc khác đề, xanh dương = hướng nhìn khác, vàng = không có khối để xét)."""
    from scipy.ndimage import distance_transform_edt
    from scipy.optimize import minimize
    import cautruc
    try: a = D.anh(D.goc_png(pkg, f))
    except (Exception, SystemExit): D.qa(f, 'CHƯA KIỂM ĐƯỢC: liền/đứt so với gốc (so_net) — không đọc được ảnh gốc'); return
    ink = cautruc._ink(a.astype(float))[0]
    from scipy.ndimage import binary_opening
    mang = binary_opening(ink, np.ones((13, 13), bool))                  # [30a] MẢNG TÔ (mặt tô hồng, xanh) không phải nét: trước đây cạnh đứt viền mảng tô bị đọc là liền
    if mang.mean() > 0.01:
        rgb = np.asarray(a, float); rgb = rgb if rgb.ndim == 3 else rgb[..., None].repeat(3, 2)
        ink = ink & (np.abs(rgb[..., :3] - np.median(rgb[mang][:, :3], 0)).max(2) > (60 if rgb.max() > 1.5 else 60 / 255))
    if chi_khop == 'rong':                                               # [30a] lần thử hai: bỏ CHỮ trước khi khớp (nhãn tọa độ dài hút phép chiếu về phía chữ); giữ vạch đứt (thuôn) và nét dài
        from scipy.ndimage import find_objects, label as _lb
        lb, _ = _lb(ink, np.ones((3, 3))); sach = ink.copy()
        for i_, o_ in enumerate(find_objects(lb), 1):
            q_ = np.argwhere(lb[o_] == i_).astype(float)
            if max(np.ptp(q_, 0)) + 1 > 34 or len(q_) < 4: continue
            w_ = np.linalg.eigvalsh(np.cov(q_.T) + 1e-6 * np.eye(2))
            if math.sqrt(max(w_[0], 0)) > 2.5 and math.sqrt(max(w_[0], 0) / w_[1]) > 0.25: sach[o_] &= lb[o_] != i_
        if sach.sum() > 0.4 * ink.sum(): ink = sach
    if not SEG or ink.sum() < 50: return
    dist = distance_transform_edt(~ink); H, W = ink.shape
    P3 = np.array([q for _, p0, p1, _ in SEG for q in (p0, p1)]); P2 = np.array([cm(q) for q in P3])
    ys, xs = np.nonzero(ink); bx = np.percentile(xs, [2, 98]); by = np.percentile(ys, [2, 98])
    S3 = np.concatenate([np.array(p0)[None] + (np.array(p1) - np.array(p0))[None] * np.linspace(0, 1, 40)[:, None] for _, p0, p1, _ in SEG])
    def px(Q, th): M = th[:6].reshape(2, 3); return Q @ M.T + th[6:]
    from skimage.morphology import skeletonize
    K = np.argwhere(skeletonize(ink))[:, ::-1].astype(float)              # mực gốc (x, y) — chiều ngược: mực gốc phải có nét dựng gần
    if len(K) > 1500: K = K[np.random.default_rng(0).choice(len(K), 1500, replace=False)]
    E0 = np.array([p0 for _, p0, _, _ in SEG]); E1 = np.array([p1 for _, _, p1, _ in SEG])
    def cost(th, cap=8.0, mot=False):
        u = px(S3, th); i = np.clip(u[:, 1].round().astype(int), 0, H - 1); j = np.clip(u[:, 0].round().astype(int), 0, W - 1)
        out = (u[:, 0] < 0) | (u[:, 0] >= W) | (u[:, 1] < 0) | (u[:, 1] >= H)
        di = float(np.where(out, cap, np.minimum(dist[i, j], cap)).mean())
        if mot is True: return di
        cn = np.linalg.norm(th[:6].reshape(2, 3), axis=0); pen = 6.0 if cn.min() < 0.2 * cn.max() else 0.0   # suy biến: một trục bị bẹp
        a0, a1 = px(E0, th), px(E1, th); w = a1 - a0; L2 = np.maximum((w * w).sum(1), 1e-9)
        t = np.clip(((K[:, None, :] - a0[None]) * w[None]).sum(2) / L2[None], 0, 1)
        dk = np.linalg.norm(K[:, None, :] - (a0[None] + t[..., None] * w[None]), axis=2).min(1)
        if mot is None: return float((dk <= 3).mean())                  # độ phủ: phần mực gốc có nét dựng đi qua
        return di + 0.5 * float(np.minimum(dk, cap).mean()) + pen               # hai chiều: chặn nghiệm suy biến (cả hình dồn lên một nét)
    lo2, hi2 = P2.min(0), P2.max(0); c2 = (lo2 + hi2) / 2
    Mc = np.array([np.linalg.lstsq(np.column_stack([P3, np.ones(len(P3))]), P2[:, r], rcond=None)[0] for r in (0, 1)])
    import bo_dem                                                        # [25g] cache BỀN ngoài gói (onepass xóa V2 mỗi lượt): khóa = ảnh mực + nét dựng + phép chiếu + mã nguồn
    khoa = bo_dem.khoa(so_net, *((_goc_truc(v), chi_khop) if chi_khop else ()), [(t, np.round(p0, 6), np.round(p1, 6)) for t, p0, p1, _ in SEG], np.round(P2, 6), ink)
    cu = bo_dem.doc('oxyz_net', khoa); cu = np.array(cu['th']) if cu else (None if th0 is None else np.asarray(th0))   # [30a] th0: đã khớp ở chieu_theo_goc, không khớp lại
    best, best_c = None, 1e9; inits = [cu] if cu is not None else []
    if cu is None:
        for k in (0.8, 0.9, 1.0, 1.1):                                     # khởi đầu: phép chiếu của bản dựng, khung trùng khung mực gốc
            sx = k * (bx[1] - bx[0]) / max(hi2[0] - lo2[0], 1e-6); sy = k * (by[1] - by[0]) / max(hi2[1] - lo2[1], 1e-6)
            B = np.diag([sx, -sy]); t0 = np.array([bx.mean(), by.mean()]) - B @ c2; inits.append(np.r_[(B @ Mc[:, :3]).ravel(), B @ Mc[:, 3] + t0])
        from scipy.signal import fftconvolve
        from scipy.ndimage import binary_dilation
        R = 3; G = binary_dilation(ink, iterations=3)[::R, ::R].astype(float)    # tìm toàn cục ở 1/3 độ phân giải
        MS = [np.diag([1, -1]) @ Mc[:, :3]]                                # phép chiếu của bản dựng + các phép chiếu xiên kiểu SGK
        for g in np.radians(np.arange(0, 360, 22.5)):
            for L in (0.45, 0.7, 1.0):
                for ey, ez in (((1, 0), (0, -1)), ((0, -1), (1, 0)), ((-1, 0), (0, -1))):
                    for kz in (1.0, 1.3):
                        MS.append(np.column_stack([(L * math.cos(g), -L * math.sin(g)), ey, np.array(ez) * kz]).astype(float))
        if chi_khop:                                                       # [30a] khởi đầu theo `huong_truc` (hình đặt hệ trục chéo: Ox, Oy theo đường chéo đáy)
            g0 = _goc_truc(v); dv = lambda g, L: (L * math.cos(math.radians(g)), -L * math.sin(math.radians(g)))
            MS = [np.column_stack([dv(g0['x'] + dx, lx), dv(g0['y'] + dy, ly), dv(g0['z'], 1.0)])      # tọa độ đã chia theo bề rộng từng trục (chieu_theo_goc)
                  for lx in (0.35, 0.6, 1.0) for ly in (0.5, 0.8, 1.25) for dx in (-14, 0, 14) for dy in (-14, 0, 14)] + (MS if chi_khop == 'rong' else [])
        tim = []
        for Mv in MS:                                                      # tìm TOÀN CỤC hướng trục + tỉ lệ + tịnh tiến (tương quan FFT)
            Q2 = S3 @ Mv.T; mn = Q2.min(0); Q2 = Q2 - mn; pt = max(np.ptp(Q2[:, 0]), np.ptp(Q2[:, 1]), 1e-6)
            s_bb = max(bx[1] - bx[0], by[1] - by[0]) / pt / R
            for k in ((0.8, 0.9, 1.0, 1.1, 1.2) if chi_khop != 'rong' else (0.55, 0.65, 0.75, 0.85, 0.95, 1.05)):   # nhãn dài (tọa độ cạnh điểm) làm khung mực rộng hơn hình
                U = (Q2 * s_bb * k).round().astype(int); h, w = U[:, 1].max() + 1, U[:, 0].max() + 1
                if h >= G.shape[0] + 10 or w >= G.shape[1] + 10: continue
                Mk = np.zeros((h, w)); Mk[U[:, 1], U[:, 0]] = 1
                C = fftconvolve(G, Mk[::-1, ::-1], mode='full'); y_, x_ = np.unravel_index(np.argmax(C), C.shape)
                sc = R * s_bb * k
                tim.append((C[y_, x_] / Mk.sum(), np.r_[(sc * Mv).ravel(), R * np.array([x_ - (w - 1), y_ - (h - 1)]) - sc * mn]))
        tim.sort(key=lambda z: -z[0])
        inits = [t for _, t in tim[:6]] + inits
    if cu is not None: inits = [cu]
    for th in inits:
        if cu is not None: best, best_c = th, cost(th, 8.0); break
        for cap in (40.0, 16.0, 8.0, 8.0):                             # thô -> mịn: lòng chảo rộng rồi mới chặt
            th = minimize(lambda t_: cost(t_, cap), th, method='Powell', options=dict(xtol=1e-2, ftol=1e-5, maxiter=6000)).x
        c_ = cost(th, 8.0)
        if c_ < best_c: best, best_c = th, c_
        if cost(th, 8.0, True) < 0.6 and cost(th, 8.0, None) > 0.75: break   # đã khớp tốt (nét trên mực VÀ phủ mực)
    class _R: pass
    r = _R(); r.x = best; r.fun = best_c; best = r
    th = best.x; best.fun = cost(th, 8.0, True); phu = cost(th, 8.0, None)
    if cu is None: bo_dem.ghi('oxyz_net', khoa, {'th': np.asarray(th).tolist()})
    if chi_khop:                                                         # [30a] độ lệch riêng từng đoạn: gốc đặt sai một điểm thì chỉ vài đoạn lệch, phép chiếu vẫn đúng
        kc = lambda p0, p1: float(np.median([min(8.0, dist[int(np.clip(round(y_), 0, H - 1)), int(np.clip(round(x_), 0, W - 1))]) for x_, y_ in px(np.linspace(p0, p1, 25)[2:-2], th)]))   # noqa: E731
        return np.asarray(th), float(best.fun), phu, [(t, kc(p0, p1), math.dist(px(np.array([p0]), th)[0], px(np.array([p1]), th)[0])) for t, p0, p1, _ in SEG if '_' not in t[-2:-1]]
    print(f'  so_net: lệch {best.fun:.2f} px, phủ mực {phu:.0%}')                         # chất lượng khớp = nét dựng nằm trên mực gốc
    seg_px = [(ten, px(np.array([p0]), th)[0], px(np.array([p1]), th)[0], dut) for ten, p0, p1, dut in SEG]
    from PIL import Image, ImageDraw
    im = Image.fromarray(np.where(ink[..., None], 150, 255).astype(np.uint8).repeat(3, 2)); dr = ImageDraw.Draw(im)
    wd = pkg / 'QA' / 'dung'; wd.mkdir(parents=True, exist_ok=True)
    if best.fun > 2.2 or phu < 0.6:
        for _, q0, q1, dut in seg_px: dr.line([tuple(q0), tuple(q1)], fill=(230, 120, 0) if dut else (0, 90, 220), width=1)
        im.save(wd / f'{f}_net.png')
        D.qa(f, f'so nét liền/đứt: không khớp được bản dựng lên gốc (lệch TB {best.fun:.1f} px, xem QA/dung/{f}_net.png) — kiểm mắt nét khuất'); return None
    bo = {tuple(sorted(e.split('-'))) for e in (v.get('net_cho_phep') or {})}
    def tren(Q, nv):
        """mẫu dọc đoạn có mực: dung sai NGANG ±1 px (nét 1 px khử răng cưa), DỌC thì chặt — khe nét đứt 2–3 px của ảnh nhỏ không bị lấp"""
        h_ = np.zeros(len(Q), bool)
        for o in (-1.0, 0.0, 1.0):
            R_ = Q + o * nv; ii = np.clip(R_[:, 1].round().astype(int), 0, H - 1); jj = np.clip(R_[:, 0].round().astype(int), 0, W - 1); h_ |= ink[ii, jj]
        return h_
    # [24f] THỨ BẬC đúng đề > gốc: nét khuất do MÔ HÌNH CỦA ĐỀ + HƯỚNG NHÌN quyết định, gốc chỉ dùng để bắt lỗi của bản dựng khi chính gốc
    # đúng đề. Hướng nhìn của gốc = phương chiếu của phép chiếu đã khớp (nhân 2×3 -> vectơ không), người nhìn phía z > 0 như quy ước SGK.
    M_ = np.asarray(th[:6]).reshape(2, 3); d_goc = np.cross(M_[0], M_[1]); d_goc = d_goc / (np.linalg.norm(d_goc) + 1e-12)
    d_goc = d_goc if d_goc[2] > 1e-9 or (abs(d_goc[2]) <= 1e-9 and d_goc[0] > 0) else -d_goc
    def du_doan(p0, p1, dv):
        """đoạn p0->p1 theo đề, nhìn theo dv: 'đứt' | 'liền' | None (lẫn / không có khối để xét)"""
        if not F or dv is None: return None
        dv = np.asarray(dv, float) / np.linalg.norm(dv); e1 = np.cross(dv, [0.0, 0.0, 1.0] if abs(dv[2]) < 0.9 else [1.0, 0.0, 0.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(dv, e1)
        DS = [dv + 0.05 * sg * e for e in (e1, e2) for sg in (1, -1)]   # nhiễu ±3°: hướng nhìn SGK (dy = dz) làm tia rơi ĐÚNG mép mặt -> kết luận suy biến (lỗi 24b); lấy kết luận chung của các hướng lân cận
        k_ = np.mean([np.mean([bi_che(p0 + (p1 - p0) * t_, d_, F, X) for d_ in DS]) >= 0.5 for t_ in np.linspace(0.15, 0.85, 9)])
        return 'đứt' if k_ >= 0.75 else ('liền' if k_ <= 0.25 else None)
    chan, goc_sai, huong, thieu_md = {}, {}, {}, {}
    for (ten, q0, q1, dut), (_, p0, p1, _) in zip(seg_px, SEG):
        L = math.dist(q0, q1); mau_ = None
        if L >= 22 and tuple(sorted(ten.split('-'))) not in bo:
            u = (q1 - q0) / L; nv = np.array([-u[1], u[0]]); tt_ = np.arange(0.15, 0.85, 1.0 / L)
            best_q, best_cv = None, -1.0                               # dịch riêng hai đầu đoạn ≤ 2 px: bù lệch khớp cục bộ
            for d0 in (-2, -1, 0, 1, 2):
                for d1 in (-2, -1, 0, 1, 2):
                    Qd = (q0 + d0 * nv)[None] + np.outer(tt_, (q1 + d1 * nv) - (q0 + d0 * nv))
                    cv = float(tren(Qd, nv).mean())
                    if cv > best_cv: best_q, best_cv = Qd, cv
            Q = best_q
            giu = np.ones(len(Q), bool)
            for t2, r0, r1, _ in seg_px:                               # bỏ chỗ cắt nét khác (không cùng phương)
                w = r1 - r0; Lw = np.linalg.norm(w)
                if t2 == ten or Lw < 1e-6 or abs(float(u @ (w / Lw))) > 0.985: continue
                tt = np.clip(((Q - r0) @ w) / Lw ** 2, 0, 1); giu &= np.linalg.norm(Q - (r0 + np.outer(tt, w)), axis=1) > 5
            Q = Q[giu]
            if len(Q) >= 12:
                hit = tren(Q, nv); c = float(hit.mean()); khe = int(((~hit[1:]) & hit[:-1]).sum())
                S_ = 'liền' if c >= 0.86 else ('đứt' if c >= 0.22 and khe >= 2 else None)   # gốc vẽ
                if S_ == 'đứt':                                            # [30a] dò rộng ±7 px: nét đứt thật thì khe vẫn trống; nét LIỀN mà bản dựng nằm lệch thì khe biến mất -> không kết luận
                    rong_ = np.zeros(len(Q), bool)
                    for o in range(-7, 8): R2 = Q + o * nv; rong_ |= ink[np.clip(R2[:, 1].round().astype(int), 0, H - 1), np.clip(R2[:, 0].round().astype(int), 0, W - 1)]
                    if rong_.mean() >= 0.93: S_ = None
                R_ = 'đứt' if dut else 'liền'                                               # bản dựng vẽ
                Pg, Pm = du_doan(np.asarray(p0), np.asarray(p1), d_goc), du_doan(np.asarray(p0), np.asarray(p1), d_moi)   # đề nói (hướng gốc / hướng mình)
                k = ten.replace('_', '')
                if S_ and Pg and S_ != Pg: goc_sai.setdefault(k, (S_, Pg)); mau_ = (150, 0, 200)          # gốc vẽ sai so với đề -> giữ bản đúng đề
                elif S_ and R_ != S_:
                    if Pg is None: thieu_md.setdefault(k, (S_, R_)); mau_ = (230, 160, 0)             # đề không đủ để xét (không `khoi`)
                    elif Pm == Pg: chan.setdefault(k, (S_, R_, c)); mau_ = (220, 0, 0)                 # gốc đúng đề, cùng hướng nhìn: lỗi của mình
                    else: huong.setdefault(k, (S_, R_)); mau_ = (0, 120, 220)                          # hướng nhìn khác gốc: cả hai đúng
        dr.line([tuple(q0), tuple(q1)], fill=mau_ or ((230, 120, 0) if dut else (0, 150, 60)), width=2 if mau_ else 1)
    im.save(wd / f'{f}_net.png')
    xem = f' (xem QA/dung/{f}_net.png)'
    for k, (g_, p_) in goc_sai.items(): D.qa(f, f'GỐC KHÁC ĐỀ — nét {k}: gốc vẽ {g_}, theo đề (hướng nhìn của gốc) phải {p_}; giữ bản đúng đề{xem}')
    for k, (g_, r_) in huong.items(): D.qa(f, f'HƯỚNG NHÌN KHÁC GỐC — nét {k}: gốc {g_}, bản dựng {r_} (cả hai đúng đề với hướng nhìn của mình); muốn giống gốc -> chỉnh `huong_truc`/`ti_le_x`{xem}')
    for k, (g_, r_) in thieu_md.items(): D.qa(f, f'nét {k}: gốc {g_}, bản dựng {r_} — không có `khoi` nên máy không xét được theo đề; khai `khoi` hoặc kiểm mắt{xem}')
    if chan and (best.fun > 1.0 or phu < 0.75):                        # khớp vừa: báo QA, không chặn (đo có thể lệch)
        D.qa(f, f'so nét liền/đứt: khớp gốc chưa chặt (lệch TB {best.fun:.1f} px) — nghi bản dựng sai nét: ' + '; '.join(f'{k} gốc {g}' for k, (g, m, c) in chan.items()) + xem)
        return None
    if chan:
        ds = '; '.join(f'{k}: gốc {g} (đúng đề), bản dựng {m} (mực {c:.0%})' for k, (g, m, c) in chan.items())
        kh = sorted(k for k, (g, m, c) in chan.items() if g == 'đứt'); ty = sorted(k for k, (g, m, c) in chan.items() if g == 'liền')
        D.die(f'{f}: oxyz BẢN DỰNG SAI NÉT KHUẤT — {ds}: gốc vẽ đúng theo đề, cùng hướng nhìn mà bản dựng khác{xem}, đỏ = sai). '
              'Bỏ `khuat`/`thay` khai ngược mô hình, hoặc khai `khoi` đúng đỉnh khối; còn sai -> máy xét khuất lỗi: tạm ' + (f'khuat: [{", ".join(kh)}] ' if kh else '') +
              (f'thay: [{", ".join(ty)}] ' if ty else '') + 'và báo để vá oxyz.bi_che; miễn: net_cho_phep: {ĐOẠN: "lý do"}')
    print(f'  so nét liền/đứt với gốc: khớp (lệch TB {best.fun:.1f} px, {len(seg_px)} đoạn)')
    return dict(px=lambda Q: px(np.atleast_2d(np.asarray(Q, float)), th), ink=ink, seg=seg_px, fwd=best.fun)


def ky_hieu_de(D, f, v, X, de, fit):
    """[24e] ký hiệu của GỐC chưa vẽ (L12_C5_2_4 FIG001/044 thiếu góc vuông ACD, FIG029 thiếu a, 2a, 2a mà máy không báo).
    Trên ảnh gốc đã khớp (so_net): mực KHÔNG thuộc nét nào của bản dựng ("mực lạ")
      - nằm trong góc giữa hai cạnh vuông góc (theo tọa độ) sát đỉnh -> ký hiệu góc vuông: thiếu goc_vuong -> CHẶN;
      - nằm cạnh giữa một đoạn (xa mọi điểm có nhãn) -> nhãn độ dài: thiếu nhan_canh -> CHẶN (gợi ý chữ lấy từ ĐỀ "OA = a").
    Gốc có mực ấy mà không phải ký hiệu -> bo_ky_hieu: {C: "lý do"} (góc tại C) / {OA: "lý do"} (đoạn OA). Khớp kém -> QA."""
    t = (de or ('', '', ''))[2] if isinstance(de, tuple) else ''
    dai = {}
    for m in re.finditer(r'(?<![A-Za-z\\])([A-Z])([A-Z])\s*=\s*((?:[A-Z]{2}\s*=\s*)*)(\d*\s*[abh](?![A-Za-z])(?:\s*\\sqrt\{\d+\})?|\d*\s*\\sqrt\{\d+\}\s*[abh](?![A-Za-z]))', t):
        for p_, q_ in [(m.group(1), m.group(2))] + re.findall(r'([A-Z])([A-Z])', m.group(3)): dai[''.join(sorted((p_, q_)))] = m.group(4).strip()
    if not fit: return
    from scipy.ndimage import label as _lab
    from PIL import Image, ImageDraw
    ink = fit['ink']; H, W = ink.shape; px = fit['px']
    phu = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(phu)
    for _, q0, q1, _ in fit['seg']: dr.line([tuple(q0), tuple(q1)], fill=255, width=7)
    for g_ in v.get('goc_vuong') or []:                                # ký hiệu đã khai = mực có chủ
        if all(k in X for k in g_):
            p_, o_, q_ = (X[k] for k in g_); r_ = 0.25 * min(np.linalg.norm(p_ - o_), np.linalg.norm(q_ - o_))
            u_ = (p_ - o_) / np.linalg.norm(p_ - o_) * r_; w_ = (q_ - o_) / np.linalg.norm(q_ - o_) * r_
            dr.polygon([tuple(z) for z in px([o_, o_ + u_, o_ + u_ + w_, o_ + w_])], fill=255)
    for k in X:                                                        # chấm điểm / đầu mũi tên trục = mực có chủ
        z_ = px(X[k])[0]; r_ = 9; dr.ellipse([z_[0] - r_, z_[1] - r_, z_[0] + r_, z_[1] + r_], fill=255)
    la = ink & (np.array(phu) == 0)                                    # mực lạ
    lab, _ = _lab(la); dt = {k: px(X[k])[0] for k in X}
    bo = {str(k).replace('-', '') for k in (v.get('bo_ky_hieu') or {})}
    def dem(poly):
        mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon([tuple(z) for z in poly], fill=255); return int((la & (np.array(mk) > 0)).sum())
    canh = [tuple(e.split('-')) for e in (v.get('canh') or [])] + ([('O', k) for k in X if k in ('A', 'B', 'C') and 'O' in X and ('O', k) not in [tuple(e.split('-')) for e in v.get('canh') or []]] if False else [])
    ke = {}
    for a, b in canh: ke.setdefault(a, set()).add(b); ke.setdefault(b, set()).add(a)
    dinh_da = {g_[1] for g_ in v.get('goc_vuong') or [] if len(g_) == 3}
    thieu = []
    for o in ke:                                                       # góc vuông theo tọa độ, gốc có mực lạ sát đỉnh trong góc
        if o in dinh_da or o in bo or o not in X: continue
        nb = sorted(ke[o])
        for i_ in range(len(nb)):
            for j_ in range(i_ + 1, len(nb)):
                p_, q_ = X[nb[i_]] - X[o], X[nb[j_]] - X[o]; lp, lq = np.linalg.norm(p_), np.linalg.norm(q_)
                if lp < 1e-9 or lq < 1e-9 or abs(p_ @ q_) > 1e-6 * lp * lq: continue
                Lp = np.linalg.norm(px(X[o] + p_)[0] - dt[o]); Lq = np.linalg.norm(px(X[o] + q_)[0] - dt[o])
                if min(Lp, Lq) < 25: continue
                up = (px(X[o] + p_)[0] - dt[o]) / Lp; uq = (px(X[o] + q_)[0] - dt[o]) / Lq; Mi = np.linalg.inv(np.column_stack([up, uq]))
                R_ = 50; ys, xs = np.nonzero(la[max(0, int(dt[o][1]) - R_):int(dt[o][1]) + R_ + 1, max(0, int(dt[o][0]) - R_):int(dt[o][0]) + R_ + 1])
                ab = (np.column_stack([xs + max(0, int(dt[o][0]) - R_), ys + max(0, int(dt[o][1]) - R_)]) - dt[o]) @ Mi.T; km = min(36.0, 0.3 * min(Lp, Lq))
                ab = ab[(ab[:, 0] > 1.5) & (ab[:, 1] > 1.5) & (ab[:, 0] < km + 4) & (ab[:, 1] < km + 4)]
                n_ = 0                                                 # ô vuông: mực nằm trên hai cạnh a = k hoặc b = k (0 ≤ cạnh kia ≤ k) — chữ thì rải
                for kk in np.arange(6, km + 0.25, 0.5):
                    ga = (np.abs(ab[:, 0] - kk) <= 1.5) & (ab[:, 1] <= kk + 1.5); gb = (np.abs(ab[:, 1] - kk) <= 1.5) & (ab[:, 0] <= kk + 1.5); on = ga | gb
                    pa = len(set(np.round(ab[ga, 1]).astype(int))) / kk; pb = len(set(np.round(ab[gb, 0]).astype(int))) / kk   # chân thẳng, phủ ≥ 60% cạnh ô
                    if pa >= 0.6 and pb >= 0.6 and on.sum() >= 8 and on.sum() >= 0.7 * ((ab.max(1) <= kk + 4).sum()): n_ = max(n_, int(on.sum()))   # đủ HAI chân
                if n_ >= 8: thieu.append(f'góc vuông {nb[i_]}{o}{nb[j_]} (goc_vuong: [[{nb[i_]}, {o}, {nb[j_]}]])')
    nc = {''.join(sorted(e.split('-'))) for e in (v.get('nhan_canh') or {})}
    from scipy.ndimage import binary_dilation as _bd
    nhom, nn = _lab(_bd(la, iterations=4)); ung = {}                  # gom chữ của một nhãn (A(0;0;0), 2a) thành một cụm
    dd_ = [(k, z) for k, z in dt.items()]
    ds_canh = [(a, b) for a, b in canh] + [(x_, y_) for x_ in X for y_ in X if x_ < y_ and ''.join(sorted((x_, y_))) in dai and (x_, y_) not in canh and (y_, x_) not in canh]
    ds_canh = [(a, b) for a, b in ds_canh if a in X and b in X and not a.startswith('_') and not b.startswith('_') and math.dist(dt[a], dt[b]) >= 90]
    cum = {i_: np.column_stack(np.nonzero((nhom == i_) & la)[::-1]).astype(float) for i_ in range(1, nn + 1)}; cum = {i_: q for i_, q in cum.items() if len(q) >= 20}
    nhan_diem = set()                                                  # [30a] điểm có tên mà sát nó (24 px) không có chữ: chữ gần nhất trong 48 px là nhãn của nó, không phải nhãn độ dài
    for k, z in dt.items():
        if k.startswith('_') or (v.get('nhan') or {}).get(k, 1) == '': continue
        g_ = sorted((float(np.linalg.norm(q - z, axis=1).min()), i_) for i_, q in cum.items())
        if g_ and 24 < g_[0][0] <= 48: nhan_diem.add(g_[0][1])
    for i_ in range(1, nn + 1):
        if i_ in nhan_diem: continue
        ys, xs = np.nonzero((nhom == i_) & la)
        if len(xs) < 20: continue                                     # chữ nhãn độ dài ≥ 20 px mực (a: 35, 2a: 67 ở L12_C5_2_4)
        P_ = np.column_stack([xs, ys]).astype(float); bw, bh = np.ptp(xs) + 1, np.ptp(ys) + 1
        if max(bw, bh) > 45 or max(bw, bh) > 3.5 * min(bw, bh) or len(xs) > 600: continue           # mẩu nét dài mảnh: không phải chữ
        if min(float(np.linalg.norm(P_ - z, axis=1).min()) for _, z in dd_) <= 24: continue          # nhãn của một điểm (cả cụm sát điểm)
        c_ = P_.mean(0); tot = None
        for a, b in ds_canh:                                           # gán cụm cho đoạn GẦN NHẤT (giữa đoạn, cách nét 4–26 px)
            q0, q1 = dt[a], dt[b]; w = q1 - q0; t_ = float((c_ - q0) @ w / (w @ w)); d_ = float(np.linalg.norm(c_ - (q0 + t_ * w)))
            if 0.18 <= t_ <= 0.82 and 4 <= d_ <= 26 and (tot is None or d_ < tot[0]): tot = (d_, a, b)
        if tot: ung.setdefault(tot[1:], 0); ung[tot[1:]] += len(xs)
    for (a, b), n_ in ung.items():
        key = ''.join(sorted((a, b)))
        if n_ >= 25 and key not in nc and key not in bo: thieu.append(f'nhãn độ dài {a}{b} (nhan_canh: {{{a}-{b}: "${dai.get(key, "?")}$"}})')
    if thieu and LECH: D.qa(f, 'có thể thiếu ký hiệu (gốc vẽ lệch nên máy không chắc, nhìn gốc rồi khai): ' + '; '.join(dict.fromkeys(thieu))); return
    if thieu:
        D.die(f'{f}: oxyz GỐC CÓ KÝ HIỆU CHƯA VẼ — ' + '; '.join(dict.fromkeys(thieu)) + f' (mực lạ trên gốc, xem QA/dung/{f}_net.png). '
              'Khai như gợi ý; mực ấy không phải ký hiệu (nhãn điểm, chữ) -> bo_ky_hieu: {C: "lý do"} (góc tại C) / {OA: "lý do"} (đoạn OA)')
