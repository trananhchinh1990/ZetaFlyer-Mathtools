#!/usr/bin/env python3
"""g0check.py — [06p] cửa chặn G0 cho hình minh họa toán 2D/3D (QUY_TAC G0.3–G0.7). figflow loại `sgk` tự gọi khi figplan có `g0:`.

  g0: khoi   hình khối/không gian: BẮT BUỘC mô hình 3D (mohinh3d.Mo, sgk_tikz `H.mo(M)`), kiểm quan hệ 3D + nét/chấm/dấu lấy từ mô hình
  g0: phang  hình phẳng/hệ trục: mô hình tùy chọn (khai thì kiểm như trên)
  cả hai: so khung gốc (khung.py: nhãn, chấm, màu tô) với bản vẽ

figplan (mỗi hình):  quan_he_kiem: ["C thuoc E F", "B thuoc tron day", "B C vuong E F", "A B vuong mp day", "A thuoc mp S E F"]
Cú pháp (tên điểm cách nhau bằng dấu cách; có dấu hay không đều được):
  P thuoc A B · P thuoc mp A B C | P thuoc mp <tên> · P thuoc tron <tên> · O tam tron <tên> · M trung_diem A B · G trong_tam A B C
  A B vuong C D · A B vuong mp A' B' C' | A B vuong mp <tên> · A B song_song C D · A B bang C D · H chan P A B · H chan P mp …
Sai số mọi quan hệ quy ra px (độ dời lớn nhất cần để quan hệ đúng, tính cả phương chiều sâu): > 1 px -> LỖI.

Dùng riêng:  python3 g0check.py GOI FIG --cfg CFG
"""
import json, math, pathlib, re, sys, unicodedata
import numpy as np

LECH_TAM = 4.0     # (07e) đầu mút đoạn thẳng cách đường tâm nét gốc (đỉnh ở chỗ nét dày giao nhau lệch tới ~3 px là bình thường)
NHU_GOC_DO = 1.5   # (07e) chỗ giữ gốc phải trùng đặc trưng gốc máy đo ≤ 1,5 px
NHU_GOC = 3.0   # (07d) gốc lệch quan hệ > 3 px -> vẽ như gốc (mohinh3d.Mo.NHU_GOC)
TOL_REL = 1.0          # px — quan hệ (G0.3c)


def _bo_dau(s):
    s = unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D'))
    return ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')


def _phi(X, lo, ext):
    import mohinh3d; return mohinh3d.Mo.phi(X, lo, ext)


class _Mo:
    def __init__(self, j):
        self.j = j; self.c = np.array(j['c']); self.A = np.array(j['A'])
        self.X = {k: np.array(v['X']) for k, v in j['diem'].items()}
        self.u = j.get('uon')
        self.giu = {k for k, v in j['diem'].items() if v.get('giu_goc')}
        self.s = float(np.linalg.svd(self.A, compute_uv=False)[0])
        self.tr = j.get('tron', {}); self.mp = j.get('mp', {})

    def p(self, k):
        if k not in self.X: raise KeyError(k)
        return self.X[k]

    def plane(self, toks):
        if len(toks) == 1:
            t = toks[0]
            if t in self.mp: toks = self.mp[t]
            elif t in self.tr: O = self.p(self.tr[t]['O']); u, v = np.array(self.tr[t]['u']), np.array(self.tr[t]['v']); return O, np.cross(u, v)
            else: raise KeyError(t)
        a, b, c = (self.p(k) for k in toks); n = np.cross(b - a, c - a)
        if np.linalg.norm(n) < 1e-12: raise ValueError('mặt phẳng suy biến: ' + ' '.join(toks))
        return a, n / np.linalg.norm(n)


def _err(M, rel):
    """sai số (px) của một quan hệ; ném KeyError (điểm chưa có) / ValueError (cú pháp)"""
    t = _bo_dau(rel).replace('song song', 'song_song').replace('trung diem', 'trung_diem').replace('trong tam', 'trong_tam').split()
    if len(t) < 3: raise ValueError('quá ngắn')
    s = M.s
    def dist_line(P, A, B):
        d = B - A; return np.linalg.norm(P - A - ((P - A) @ d) / (d @ d) * d)
    if t[1] == 'thuoc':
        P = M.p(t[0])
        if t[2] == 'mp': O, n = M.plane(t[3:]); return abs((P - O) @ n) * s, [t[0]]
        if t[2] == 'tron':
            c = M.tr[t[3]]; O = M.p(c['O']); n = np.cross(c['u'], c['v']); n = n / np.linalg.norm(n)
            w = P - O; h = w @ n; rr = np.linalg.norm(w - h * n)
            return math.hypot(h, rr - c['r']) * s, [t[0], c['O']]
        return dist_line(P, M.p(t[2]), M.p(t[3])) * s, t[:4]
    if t[1] == 'tam' and t[2] == 'tron': return np.linalg.norm(M.p(t[0]) - M.p(M.tr[t[3]]['O'])) * s, [t[0]]
    if t[1] == 'trung_diem':
        return np.linalg.norm(M.p(t[0]) - (M.p(t[2]) + M.p(t[3])) / 2) * s, t[:4]
    if t[1] == 'trong_tam':                                          # [10c] G trong_tam A B C (khoi_de đọc "G là trọng tâm tam giác ABC")
        Q = [M.p(x) for x in t[2:]]; return np.linalg.norm(M.p(t[0]) - sum(Q) / len(Q)) * s, t[:2 + len(Q)]
    if t[1] == 'chan':
        H, P = M.p(t[0]), M.p(t[2])
        if t[3] == 'mp': O, n = M.plane(t[4:]); F = P - ((P - O) @ n) * n
        else:
            A, B = M.p(t[3]), M.p(t[4]); d = B - A; F = A + ((P - A) @ d) / (d @ d) * d
        return np.linalg.norm(H - F) * s, [t[0], t[2]] + [x for x in t[3:] if x != 'mp']
    if len(t) >= 5 and t[2] in ('vuong', 'song_song', 'bang'):
        A, B = M.p(t[0]), M.p(t[1]); u = B - A
        if t[2] == 'vuong' and t[3] == 'mp':
            O, n = M.plane(t[4:]); return np.linalg.norm(u - (u @ n) * n) * s, t[:2] + t[4:]
        C, D = M.p(t[3]), M.p(t[4]); w = D - C
        if t[2] == 'vuong': return abs(u @ w) / np.linalg.norm(w) * s, t[:2] + t[3:5]
        if t[2] == 'song_song': return np.linalg.norm(np.cross(u, w)) / np.linalg.norm(w) * s, t[:2] + t[3:5]
        return abs(np.linalg.norm(u) - np.linalg.norm(w)) * s, t[:2] + t[3:5]
    raise ValueError('không hiểu quan hệ')


def _tikz(tex, mp):
    """chấm và đường gấp khúc thẳng của fig/F.tex -> px ảnh gốc (theo map của H.khop)"""
    Ox, Oy, ux, uy = mp; P = lambda a, b: (Ox + float(a) * ux, Oy - float(b) * uy)
    num = r'(-?[\d.]+),(-?[\d.]+)'
    dots = [P(*m) for m in re.findall(r'\\fill\[mdb diem\] \(' + num + r'\) circle', tex)]
    paths = []
    for m in re.finditer(r'\\draw\[((?:[^\[\]]|\[[^\]]*\])*)\] ((?:\(' + num + r'\)(?: -- )?)+);', tex):
        pts = [P(a, b) for a, b in re.findall(r'\(' + num + r'\)', m.group(2))]
        if 2 <= len(pts) <= 8: paths.append((m.group(1), pts))
    return dots, paths



# [13c] THỨ BẬC đúng đề > đọc được > bố cục theo gốc (G13): lỗi so VỊ TRÍ/KIỂU với ảnh gốc -> QA "KHÁC GỐC" (không chặn);
# lỗi TOÁN (quan hệ, mô hình, nét/chấm không qua điểm, dấu vuông không dựng), THIẾU thành phần (nhãn, miền tô), quy tắc in -> chặn.
KHAC_GOC = [r'lệch chỗ đo trên gốc', r'^CHÙM NÉT', r'KHÔNG TRÙNG MỰC GỐC', r'^SOI:', r'^NÉT \S+: đầu mút khai', r'^THỪA MIỀN TÔ',
            r'^ĐẬM NHẠT', r'^MẬT ĐỘ GẠCH', r'^KIỂU GẠCH', r'^CHẤM LỆCH', r'ΔE ≤ 20', r'^CHẠM→HỞ', r'^HỞ→DÍNH', r'^SÁT NHAU']


def tach(loi):
    """-> (chan, khac_goc)"""
    kg = [l for l in loi if any(re.search(k, l) for k in KHAC_GOC)]
    return [l for l in loi if l not in kg], kg

def check(pkg, f, wd, v, mp=None):
    pkg, wd = pathlib.Path(pkg), pathlib.Path(wd); loi, qa = [], []
    g0 = str(v.get('g0', '')); fj = wd / f'{f}_mohinh.json'
    if mp is None:
        cj = wd / f'{f}_cautruc.json'; mp = json.loads(cj.read_text(encoding='utf-8'))['map'] if cj.exists() else None
    M = _Mo(json.loads(fj.read_text(encoding='utf-8'))) if fj.exists() else None
    if fj.exists():                                         # [13d] vẽ theo đề: điểm gốc lệch quan hệ -> QA GỐC KHÁC ĐỀ (báo người dùng)
        for k_, d_ in (json.loads(fj.read_text(encoding='utf-8')).get('goc_khac_de') or {}).items():
            qa.append(f'GỐC KHÁC ĐỀ: {k_} trên gốc lệch quan hệ {d_["lech_px"]} px — vẽ theo đề' + (f' ({d_["ly_do"]})' if d_.get('ly_do') else ''))
    if g0 == 'khoi' and M is None:
        loi.append('hình khối G0 chưa có mô hình 3D: dựng điểm bằng mohinh3d.Mo, gọi H.mo(M) trước H.ghi (G0.5)')
    if M is not None:
        im = None
        try:   # [12g] ảnh gốc mọi đuôi (.png/.jpeg/…); không mở được -> QA, không lặng lẽ
            from PIL import Image; im = Image.open(next(iter(sorted((pkg / 'media' / 'fig').glob(f + '.*'))))).size
        except (StopIteration, OSError) as e: qa.append(f'{f} QA g0check: không mở được ảnh gốc ({type(e).__name__}) — dung sai điểm dùng mặc định 5px')
        tol = max(5.0, 0.02 * math.hypot(*im)) if im else 5.0
        nan = []
        for k, d in M.j['diem'].items():
            q = M.c + M.A @ M.X[k]
            if M.u: q = q + _phi(M.X[k], M.u['lo'], M.u['ext']) @ np.array(M.u['D'])   # (07d) khung vẽ bám gốc (mohinh3d._uon)
            if d.get('theo_net'): q = np.array(d['px']) if k not in M.giu else q          # điểm thuộc đoạn / đổi liền-đứt: vẽ trên nét đã vẽ
            if k not in M.giu and math.dist(q, d['px']) > 0.05: loi.append(f'{k}: px trong mô hình ≠ phép chiếu của tọa độ 3D (json bị sửa tay?)')
            if d.get('do'):
                e = math.dist(q, d['do'])
                if k in M.giu:
                    if e <= NHU_GOC: loi.append(f'giu_goc {k}: dựng lệch gốc chỉ {e:.1f} px ≤ {NHU_GOC:g} px (nhiễu đo/răng cưa) -> là khiếm khuyết, phải nắn theo quan hệ (bỏ giu_goc)')
                    else: qa.append(f'GIỮ GỐC {k} (gốc lệch quan hệ {e:.1f} px): {d["giu_goc"]}')
                elif e > tol: loi.append(f'{k} dựng ({d["cach"]}) lệch chỗ đo trên gốc {e:.1f} px > ngưỡng {tol:.1f}: đo lại đại lượng gốc / '
                                         f'kiểm lại cách dựng; gốc vẽ sai thật -> M.giu_goc("{k}", "lý do") + QA')
                elif e > 1.0: nan.append(f'{k} {e:.1f}'.replace('.', ','))
        if nan: qa.append('nắn theo quan hệ (khiếm khuyết gốc, px): ' + ', '.join(nan))
        gs = v.get('quan_he_goc_sai') or {}
        Mg = _Mo(M.j); Ap = np.linalg.pinv(M.A)          # mô hình "như gốc": mỗi điểm có chỗ đo dời ít nhất trong 3D tới đúng chỗ đo
        for k, d in M.j['diem'].items():
            if d.get('do'): Mg.X[k] = M.X[k] + Ap @ (np.array(d['do']) - (M.c + M.A @ M.X[k]))
        for r in gs:
            if r not in (v.get('quan_he_kiem') or []): loi.append(f'quan_he_goc_sai "{r}" không có trong quan_he_kiem'); continue
            try: eg, _ = _err(Mg, r)
            except Exception as x: loi.append(f'quan_he_goc_sai "{r}": {x}'); continue
            if eg <= NHU_GOC: loi.append(f'quan_he_goc_sai "{r}": trên GỐC quan hệ lệch chỉ {eg:.1f} px ≤ {NHU_GOC:g} px -> gốc vẽ đúng, phải nắn (không khai gốc sai)')
            else: qa.append(f'GỐC SAI quan hệ "{r}" (lệch {eg:.1f} px trên gốc) — vẽ như gốc (G0.4): {gs[r]}')
        for r in v.get('quan_he_kiem') or []:
            if r in gs: continue
            try: e, ten = _err(M, r)
            except KeyError as x: loi.append(f'quan hệ "{r}": điểm/đối tượng {x} chưa có trong mô hình'); continue
            except (ValueError, IndexError) as x: loi.append(f'quan hệ "{r}": không đọc được ({x}) — xem cú pháp đầu g0check.py'); continue
            if e > TOL_REL:
                (qa if set(ten) & M.giu else loi).append(f'quan hệ "{r}" sai {e:.1f} px' + (' (có điểm giữ gốc)' if set(ten) & M.giu else ''))
        for dd in M.j.get('dau', []):
            V, P, Q = (M.X[k] for k in (dd['V'], dd['P'], dd['Q'])); u, w = P - V, Q - V
            e = abs(u @ w) / np.linalg.norm(w) / max(np.linalg.norm(u), 1e-9) * 7
            if e > TOL_REL and str(v.get('g0')) != 'phang': loi.append(f'dấu góc vuông tại {dd["V"]}: {dd["P"]}{dd["V"]} không vuông góc {dd["Q"]}{dd["V"]} trong 3D')   # [12i] khung phang (px ảnh, hình phẳng vẽ cảnh 3D): dấu là hình bình hành theo hai cạnh như gốc, không kiểm 90° trên ảnh
        if str(v.get('g0')) != 'phang':                  # [23d] MỌI dấu góc vuông đã vẽ phải ứng với một quan hệ vuông góc khai trong quan_he_kiem (L12_C5_2_3 FIG006: dấu tại K thay vì N)
            def _tren(Pk, A, B):                          # điểm Pk nằm trên đường AB (mô hình, px)
                X, a_, b_ = M.p(Pk), M.p(A), M.p(B); d = b_ - a_
                return np.linalg.norm(X - a_ - ((X - a_) @ d) / (d @ d) * d) * M.s <= 1.5
            def _cung(V, P, A, B): return _tren(V, A, B) and _tren(P, A, B)
            def _trong(V, P, toks):
                O, n = M.plane(toks); n = n / np.linalg.norm(n); return all(abs((M.p(k) - O) @ n) * M.s <= 1.5 for k in (V, P))
            for dd in M.j.get('dau', []):
                V, P, Q = dd['V'], dd['P'], dd['Q']; ok = False
                for r in v.get('quan_he_kiem') or []:
                    t_ = _bo_dau(r).split()
                    if len(t_) < 5 or t_[2] != 'vuong': continue
                    try:
                        if t_[3] == 'mp': ok = any(_cung(V, X, *t_[:2]) and _trong(V, Y, t_[4:]) for X, Y in ((P, Q), (Q, P)))
                        else: ok = any(_cung(V, X, *t_[:2]) and _cung(V, Y, *t_[3:5]) for X, Y in ((P, Q), (Q, P)))
                    except (KeyError, ValueError, IndexError, ZeroDivisionError): continue
                    if ok: break
                if not ok: loi.append(f'dấu góc vuông tại {V} ({P}{V} ⟂ {Q}{V}) không ứng với quan hệ nào trong quan_he_kiem: khai quan hệ vuông góc ĐÚNG THEO ĐỀ/LỜI GIẢI '
                                      f'(vd "{P} {V} vuong {Q} {V}" hoặc "{P} {V} vuong mp …") — dấu sai đỉnh = sai bản chất bài toán')
        if not v.get('quan_he_kiem'): loi.append('figplan chưa khai `quan_he_kiem` (quan hệ của đề/hình để máy kiểm, G0.4)')
        # ---- bản vẽ phải lấy điểm từ mô hình (không gõ tọa độ gần đúng)
        tp = pkg / 'fig' / f'{f}.tex'
        if mp and tp.exists():
            dots, paths = _tikz(tp.read_text(encoding='utf-8'), mp)
            named = {k: M.j['diem'][k]['px'] for k in M.X}
            near = lambda p: min(((math.dist(p, q), k) for k, q in named.items()), default=(1e9, ''))
            for p in dots:
                d, k = near(p)
                if 0.5 < d <= 8: loi.append(f'chấm tại ({p[0]:.0f}, {p[1]:.0f}) cách điểm {k} {d:.1f} px — vẽ bằng M.px("{k}")')
            _la_dau = lambda pts: len(pts) == 3 and any(all(math.dist(a, b) < 0.5 for a, b in zip(pts, dd['px'])) for dd in M.j.get('dau', []))
            for kieu, pts in paths:
                if _la_dau(pts) or 'black!25' in str(kieu): continue   # [12i] + nét LƯỚI nền (g0_spec `luoi`): lưới không đi qua điểm đo                  # [12i] dấu góc vuông dựng bằng M.goc_vuong: góc dấu nằm cách đỉnh s px theo phép chiếu — không phải nét gõ tay
                for p in pts:
                    d, k = near(p)
                    if 0.5 < d <= 6: loi.append(f'nét [{kieu}] đi gần {k} ({d:.1f} px) mà không qua {k} — lấy đầu mút từ M.px("{k}")'); break
            marks = [dd['px'] for dd in M.j.get('dau', [])]
            for dd in M.j.get('dau', []):
                if not any(len(pts) == 3 and all(math.dist(a, b) < 0.5 for a, b in zip(pts, dd['px'])) for _, pts in paths):
                    loi.append(f'dấu góc vuông tại {dd["V"]} chưa vẽ (vẽ đúng 3 điểm M.goc_vuong trả về)')
            if True:   # [11a] SO CHÙM NÉT: nét vẽ X–Y mà gốc có mực rõ hơn theo X–Z (Z lệch < 4°, chưa vẽ) = nối NHẦM ĐẦU MÚT (FIG006: vẽ S–C, gốc là A–C)
                import cv2 as _cv, soi_truoc as _ST
                _g = _cv.imread(str(pkg / 'media' / 'fig' / f'{f}.png')).min(axis=2)   # [12i] kênh nhỏ nhất: nét MÀU (đỏ/xanh nhạt) cũng là mực khi so chùm nét
                _nm = lambda p: next((k for k, q in named.items() if math.dist(p, q) < 1.0), None)
                _da_ve = set()
                for kieu, pts in paths:
                    nn = [_nm(p) for p in pts]
                    _da_ve |= {frozenset(c) for c in zip(nn, nn[1:]) if c[0] and c[1]}
                import numpy as _np
                _mv = _np.zeros(_g.shape, _np.uint8)                                  # nét bản vẽ (mọi path) trên khung gốc, dày 3 px
                for kieu, pts in paths: _cv.polylines(_mv, [_np.array(pts, _np.float32).round().astype(_np.int32)], False, 1, 3)
                def _co_ve(a, b):                                                     # đoạn a–b đã nằm trên nét bản vẽ (vd. S–E thuộc nét gấp S–A–E)
                    h = [_mv[min(_mv.shape[0] - 1, max(0, int(round(a[1] + t * (b[1] - a[1]))))), min(_mv.shape[1] - 1, max(0, int(round(a[0] + t * (b[0] - a[0])))))] for t in _np.linspace(0.08, 0.92, 60)]
                    return sum(h) >= 0.9 * len(h)
                def _cach_dt(p, a, b):
                    L = math.dist(a, b) or 1; return abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / L
                for kieu, pts in paths:
                    if len(pts) != 2: continue
                    ka, kb = _nm(pts[0]), _nm(pts[1])
                    if not ka or not kb or math.dist(pts[0], pts[1]) < 25: continue
                    f0 = _ST.phu(_g, named[ka], named[kb])
                    for x, y in ((ka, kb), (kb, ka)):
                        px_, py_ = named[x], named[y]; g0_ = math.atan2(py_[1] - px_[1], py_[0] - px_[0])
                        for z, pz_ in named.items():
                            if z in (x, y) or math.dist(px_, pz_) < 25 or frozenset((x, z)) in _da_ve or _co_ve(px_, pz_): continue
                            dg_ = abs((math.atan2(pz_[1] - px_[1], pz_[0] - px_[0]) - g0_ + math.pi) % (2 * math.pi) - math.pi)
                            if math.degrees(dg_) >= 4 or _cach_dt(pz_, px_, py_) < 2.5 or _cach_dt(py_, px_, pz_) < 2.5: continue     # khác hướng, hoặc thẳng hàng (cùng một nét)
                            f1 = _ST.phu(_g, px_, pz_)
                            _X, _Y, _Z = (_np.array(q, float) for q in (px_, py_, pz_)); _t = float((_Y - _X) @ (_Z - _X) / ((_Z - _X) @ (_Z - _X)))
                            if 0.15 < _t < 0.9 and _ST.phu(_g, _X + _t * (_Z - _X), _Z) < 0.5: continue   # [12i] Y nằm GIỮA X–Z và mực gốc DỪNG gần Y: X–Y đúng (hai nét 3D trùng phương trên ảnh, FIG077)
                            if f1 >= 0.6 and f1 - f0 >= 0.10:
                                loi.append(f'CHÙM NÉT tại {x}: bản vẽ nối {x}–{y} (mực gốc dọc đoạn {f0:.2f}) nhưng gốc có nét rõ hơn theo {x}–{z} ({f1:.2f}, lệch {math.degrees(dg_):.1f}°) mà bản vẽ không vẽ — '
                                           f'nối nhầm đầu mút: vẽ {x}–{z} (xem biên bản soi trước, QUY_TAC G0.15)')
            if M.j.get('dau'):   # [07p] DẤU GÓC VUÔNG PHẢI NẰM TRÊN MỰC GỐC (lỗi lặp 5 lần: chân đường cao/dấu vuông vẽ theo giả định, không theo gốc)
                import cv2 as _cv, numpy as _np, soi_truoc as _ST
                _im = _cv.imread(str(pkg / 'media' / 'fig' / f'{f}.png')); _ink = _ST.muc(_im)
                _dt = _cv.distanceTransform((~_ink).astype(_np.uint8), _cv.DIST_L2, 3)
                for dd in M.j['dau']:
                    a_, b_, c_ = dd['px']; smp = []
                    for p_, q_ in ((a_, b_), (b_, c_)):
                        for t in _np.linspace(0.15, 0.85, 12): smp.append((p_[0] + t * (q_[0] - p_[0]), p_[1] + t * (q_[1] - p_[1])))
                    ok = [_dt[int(round(y)), int(round(x))] <= 3.5 for x, y in smp if 0 <= int(round(y)) < _dt.shape[0] and 0 <= int(round(x)) < _dt.shape[1]]
                    fr = sum(ok) / max(1, len(ok)); dg = float(_dt[int(round(b_[1])), int(round(b_[0]))])
                    if fr < 0.85 or dg > 4:
                        loi.append(f'DẤU GÓC VUÔNG tại {dd["V"]} KHÔNG TRÙNG MỰC GỐC: {fr:.0%} cạnh dấu nằm trên mực gốc (cần ≥ 85%), đỉnh góc ({b_[0]:.0f}; {b_[1]:.0f}) cách mực {dg:.1f} px — '
                                   f'phóng gốc tại chân {dd["V"]}: đo LẠI chân (có thể nằm ngoài cạnh đáy), hướng hai cạnh dấu (điểm Q của goc_vuong) và độ dài s; không giả định dấu vuông "chuẩn"')
            for kieu, pts in paths:
                if len(pts) != 3 or any(all(math.dist(a, b) < 0.5 for a, b in zip(pts, mk)) for mk in marks): continue
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                if max(xs) - min(xs) < 30 and max(ys) - min(ys) < 30:
                    d, k = min(near(p) for p in pts)
                    if d < 20: loi.append(f'ký hiệu nhỏ 3 điểm gần {k} (dấu góc vuông?) không dựng từ mô hình — dùng M.goc_vuong')
    # ---- khung gốc: nhãn, chấm, màu tô
    try:
        import khung
        r = khung.so_sanh(pkg, f, wd, v, mp)
        loi += r['loi']; qa += r['qa']
    except ImportError as e_: qa.append(f'CHƯA KIỂM ĐƯỢC: khung gốc (nhãn, chấm, màu tô) — thiếu module ({e_})')   # [03b] không im lặng
    # ---- [07c] KÍNH LÚP: điểm có tên so với ĐẶC TRƯNG GỐC do máy đo (đầu mút nét theo phương nét, tâm chấm) — không dùng số model khai
    if M is not None and mp is not None and (wd / f'{f}_cautruc.json').exists():
        import soi, yaml
        from PIL import Image
        kq = soi.kiem(pkg, f, wd)
        kh = wd / f'{f}_khung.yaml'; gach = (yaml.safe_load(kh.read_text(encoding='utf-8')) or {}).get('gach', []) if kh.exists() else []
        trong_gach = lambda q: any(g['bbox'][0] <= q[0] <= g['bbox'][2] and g['bbox'][1] <= q[1] <= g['bbox'][3] for g in gach)
        try:
            import khung as _khb; from PIL import Image as _IB
            _Wb, _Hb = _IB.open(pkg / 'media' / 'fig' / f'{f}.png').size; _bb = _khb.bo_chu(v, _Wb, _Hb)[0]; _bb = _bb if isinstance(_bb, list) else []
        except Exception: _bb = []
        _bo_vung = lambda q_: q_ is not None and any(b[0] <= q_[0] <= b[2] and b[1] <= q_[1] <= b[3] for b in _bb)   # [12i] vùng bỏ: ảnh ghép `anh`, `bo_minh_hoa`, `bo_chu`
        for ten, px, q, l, dd in kq['bang']:
            if dd <= soi.LECH: continue
            d = M.j['diem'].get(ten, {}); do = d.get('do'); khai = math.dist(px, do) if do else 0.0
            nhan = dict(dau='đầu mút nét', cham='chấm')[l]
            if q is None: qa.append(f'SOI: {ten} — không thấy {nhan} gốc trong {soi.TIM:g} px (xem {f}_soi.png)'); continue
            tol = soi.LECH + (1.0 if l == 'cham' else 0.0)                    # tâm chấm: hai phép đo máy (màu / hình thái) lệch nhau ~1 px ở ảnh mờ
            nan = max(5.0, 0.02 * math.hypot(*Image.open(pkg / 'media' / 'fig' / f'{f}.png').size))
            import cv2 as _cv2
            if _bo_vung(q):
                qa.append(f'SOI: {ten} — đặc trưng gốc ({q[0]:.0f}; {q[1]:.0f}) nằm trong vùng bỏ (ảnh ghép / tranh trang trí), không so'); continue
            _gg = _cv2.imread(str(pkg / 'media' / 'fig' / f'{f}.png')).min(axis=2); _xi, _yi = int(round(q[0])), int(round(q[1]))
            nhat_ = float(_gg[max(0, _yi - 3):_yi + 4, max(0, _xi - 3):_xi + 4].min()) > 165   # [12i] đặc trưng gốc là nét RẤT NHẠT (viền miền tô xanh lá FIG053): đầu mút đo dao động -> QA, không chặn
            if l == 'dau' and not nhat_ and dd > 3:                     # [12i] mực gốc vẫn CÓ suốt từ "đầu mút máy đo" tới điểm mô hình (±3 px) -> máy đo đầu mút sai (nét lệch tâm, viền miền tô), không phải số đo khai sai
                _a = _cv2.imread(str(pkg / 'media' / 'fig' / f'{f}.png')).astype(int); _g3 = _a.mean(2); _s3 = _a.max(2) - _a.min(2)
                _mk = ((_g3 < 175) & (_s3 < 60)) | ((_s3 >= 40) & (_a.min(2) < 185))
                _h = [bool(_mk[max(0, int(round(q[1] + t_ * (px[1] - q[1]))) - 3):int(round(q[1] + t_ * (px[1] - q[1]))) + 4,
                               max(0, int(round(q[0] + t_ * (px[0] - q[0]))) - 3):int(round(q[0] + t_ * (px[0] - q[0]))) + 4].any()) for t_ in np.linspace(0, 1, max(4, int(dd)))]
                _u = (np.array(px, float) - np.array(q, float)) / max(dd, 1e-9)   # và mực DỪNG tại điểm mô hình (sau nó 4–7 px không có mực): gốc dài hơn bản vẽ (chân H trên cạnh) vẫn CHẶN
                _sau = [bool(_mk[max(0, int(round(px[1] + _u[1] * t_)) - 1):int(round(px[1] + _u[1] * t_)) + 2, max(0, int(round(px[0] + _u[0] * t_)) - 1):int(round(px[0] + _u[0] * t_)) + 2].any()) for t_ in (4, 5, 6, 7)]
                nhat_ = sum(_h) >= 0.9 * len(_h) and sum(_sau) <= 1
            if nhat_:
                qa.append(f'SOI: {ten} lệch {dd:.1f} px so với {nhan} gốc ({q[0]:.0f}; {q[1]:.0f}) — nét gốc ở đó rất nhạt, máy không chắc: xem {f}_soi.png'); continue
            if trong_gach(q) or (do is not None and abs(dd - khai) <= tol) or (do is None and dd <= nan):
                qa.append(f'SOI: {ten} lệch {dd:.1f} px so với {nhan} gốc ({q[0]:.0f}; {q[1]:.0f})' + (' — trong vùng gạch, máy chưa chắc' if trong_gach(q) else f' (đã khai nắn {khai:.1f} px)'))
            else:
                loi.append(f'SOI: {ten} mô hình ({px[0]:.0f}; {px[1]:.0f}) lệch {dd:.1f} px so với {nhan} gốc ({q[0]:.0f}; {q[1]:.0f}) ' +
                           (f'mà chỉ khai lệch {khai:.1f} px — số đo khai sai: đo lại bằng máy (donet)' if do is not None else f'> ngưỡng nắn {nan:.0f} px — cách dựng sai') + f', xem {f}_soi.png')
        # [07e] GIỮ GỐC chỉ khi CHỖ GIỮ đúng là đặc trưng gốc do MÁY đo, và điểm không thật sự nằm trên nét gốc mà nó thuộc
        #       (lỗi FIG006: C giữ ngoài đường kính EF vì số đo khai C lệch tâm chấm 1,5 px + đầu F lệch nét đứt 2,6 px)
        import donet
        ink = None
        for ten, px, q, l, dd in kq['bang']:
            d = M.j['diem'].get(ten, {})
            if ten not in M.giu or q is None or trong_gach(q): continue
            if dd > NHU_GOC_DO:
                loi.append(f'SOI: GIỮ GỐC {ten} nhưng chỗ giữ ({px[0]:.1f}; {px[1]:.1f}) lệch {dict(dau="đầu mút nét", cham="tâm chấm")[l]} gốc {dd:.1f} px — '
                           f'số đo khai sai: sửa do của {ten} = ({q[0]:.1f}; {q[1]:.1f}) (máy đo) rồi chạy lại')
                continue
            ab = d.get('tren')
            if ab and all(M.j['diem'].get(x, {}).get('do') for x in ab):
                if ink is None: ink = donet.anh(str(pkg / 'media' / 'fig' / f'{f}.png'))
                pa, pb = (M.j['diem'][x]['do'] for x in ab)
                try: c0, u, _, phu = donet.canh(ink, pa, pb, band=4, bo=0.15, toi_thieu=0.3)
                except Exception as e_:                                  # [03b] không im lặng: phép kiểm không chạy được thì báo QA
                    qa.append(f'CHƯA KIỂM ĐƯỢC: GIỮ GỐC {ten} trên {ab[0]}{ab[1]} — máy không đo được nét gốc ({type(e_).__name__}: {str(e_)[:80]}); xem {f}_soi.png'); continue
                nrm = np.array([-u[1], u[0]]); kc = abs(float(nrm @ (np.array(q) - c0)))
                if kc <= NHU_GOC:
                    goi_y = '; '.join(f'{x} = ({(np.array(p_) - nrm * float(nrm @ (np.array(p_) - c0)))[0]:.1f}; {(np.array(p_) - nrm * float(nrm @ (np.array(p_) - c0)))[1]:.1f})'
                                      for x, p_ in zip(ab, (pa, pb)) if abs(float(nrm @ (np.array(p_) - c0))) > 1.0)
                    loi.append(f'SOI: GIỮ GỐC {ten} ngoài {ab[0]}{ab[1]} nhưng trên GỐC {ten} nằm trên nét {ab[0]}{ab[1]} (cách đường tâm nét {kc:.1f} px ≤ {NHU_GOC:g}) — '
                               f'đầu mút khai lệch đường tâm nét gốc' + (f': sửa do {goi_y} (máy đo, donet.canh)' if goi_y else '') + ', để máy nắn {ten} lên nét')
        # [07e] mỗi đoạn thẳng vẽ giữa hai điểm có chỗ đo: hai đầu phải nằm trên ĐƯỜNG TÂM nét gốc (donet.canh) ≤ LECH_TAM —
        #       bắt đầu mút khai lệch nét gốc mà kính lúp bỏ qua (chỗ ≥ 3 nét hội tụ, vd. F của FIG006)
        ten_px = [(k, d['px']) for k, d in M.j['diem'].items() if d.get('do')]
        def _ten(p_): return next((k for k, q_ in ten_px if math.dist(q_, p_) < 0.6), None)
        da = set()
        for pts, _dut in kq.get('nets', []):
            for a_, b_ in zip(pts, pts[1:]):
                ka, kb = _ten(a_), _ten(b_)
                if not ka or not kb or ka == kb or frozenset((ka, kb)) in da: continue
                da.add(frozenset((ka, kb)))
                if ink is None: ink = donet.anh(str(pkg / 'media' / 'fig' / f'{f}.png'))
                pa, pb = M.j['diem'][ka]['do'], M.j['diem'][kb]['do']
                if math.dist(pa, pb) < 20: continue
                try: c0, u, _, phu = donet.canh(ink, pa, pb, band=4, bo=0.15, toi_thieu=0.3)
                except Exception as e_:                                  # [03b] không im lặng
                    qa.append(f'CHƯA KIỂM ĐƯỢC: NÉT {ka}{kb} — máy không đo được đường tâm nét gốc ({type(e_).__name__}: {str(e_)[:80]}); xem bằng mắt'); continue
                if phu < 0.5: continue
                nrm = np.array([-u[1], u[0]]); sai = []
                for k_, p_ in ((ka, pa), (kb, pb)):
                    e_ = float(nrm @ (np.array(p_) - c0))
                    if abs(e_) > LECH_TAM: sai.append(f'{k_} lệch {abs(e_):.1f} px → gợi ý do {k_} = ({p_[0] - nrm[0] * e_:.1f}; {p_[1] - nrm[1] * e_:.1f})')
                if sai: loi.append(f'NÉT {ka}{kb}: đầu mút khai không nằm trên đường tâm nét gốc (donet.canh): ' + '; '.join(sai) +
                                   ' — chiếu lên đường tâm (giữ chỗ dọc nét), chạy lại')
        qa.append(f'SOI: ảnh kính lúp {f}_soi.png ({len(kq["bang"])} điểm, phóng ×8) — xem trước khi duyệt')
    return {'loi': loi, 'qa': qa}


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    import argparse, yaml
    ap = argparse.ArgumentParser(); ap.add_argument('pkg'); ap.add_argument('fig'); ap.add_argument('--cfg', required=True)
    a = ap.parse_args(); plan = yaml.safe_load((pathlib.Path(a.cfg) / 'figplan.yaml').read_text(encoding='utf-8'))
    for f in a.fig.split(','):
        r = check(a.pkg, f, pathlib.Path(a.pkg) / 'QA' / 'figflow' / 'work' / f, plan.get(f) or {})
        print(f'{f}: ' + ('ĐẠT' if not r['loi'] else f'{len(r["loi"])} LỖI'))
        for x in r['loi']: print('  LỖI', x)
        for x in r['qa']: print('  QA ', x)
    sys.exit(0)
