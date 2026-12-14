#!/usr/bin/env python3
"""mohinh3d.py — [06p] MÔ HÌNH 3D TỐI THIỂU cho hình khối (QUY_TAC G0.5).

Trên hình chiếu, mọi điểm đều "trông như" thuộc mặt phẳng -> quan hệ 3D (chân đường vuông góc, tâm đáy, điểm trên
đường kính, vuông góc trong mặt...) phải DỰNG trong 3D rồi chiếu, không đo/gõ trên ảnh 2D (lỗi 06n FIG003, FIG006).

Hệ tọa độ thế giới TRỰC CHUẨN (để vuông góc có nghĩa): khai ảnh của gốc và của 3 vectơ đơn vị đôi một vuông góc trong
không gian (vd. hai bán kính vuông góc của đáy tròn = hai nửa đường kính liên hợp của elip; hai cạnh góc vuông của đáy;
trục/đường cao) — `M.khung(...)` — hoặc khớp phép chiếu song song từ ≥ 4 điểm có tọa độ đề cho — `M.khop(...)`.
Đại lượng ĐO trên gốc (`do=`) chỉ dùng để suy tham số (góc trên đường tròn, tỉ số trên đoạn, điểm tự do trong mặt phẳng);
mọi điểm khác DỰNG. Máy ghi độ lệch mỗi điểm dựng so với chỗ đo trên gốc (g0check: ≤ ngưỡng = nắn khiếm khuyết, QA;
lớn hơn = CHẶN: đo lại, hoặc gốc vẽ sai thật -> `M.giu_goc(P, 'lý do')` vẽ như gốc + QA).

    import mohinh3d as M3
    M = M3.Mo('FIG006')
    M.khung(goc=(255.5, 367), ex=(358, 367), ey=(255.5, 401), ez=(255.5, 93))   # tâm đáy, R theo Ox, R theo Oy, đỉnh trục
    M.dat('O', (0, 0, 0)); M.tron('day', 'O', 1)                                # đường tròn đáy (mặt z = 0)
    M.tren_tron('E', 'day', do=(219, 400)); M.doi_xung('F', 'E', 'O', do=(288, 334))
    M.tren_dt('C', 'E', 'F', do=(239, 385))                                       # C thuộc đường kính EF
    ...
    H.mo(M)            # sgk_tikz: H.ghi() tự xuất QA/figflow/work/F/F_mohinh.json cho g0check
Vẽ: `M.px('C')` (tọa độ px ảnh gốc). Dấu góc vuông: `M.goc_vuong('H', 'T1', 'K', 7)` -> 3 điểm px dựng trong 3D.
"""
import json, math, os, pathlib
import numpy as np


class Mo:
    def __init__(self, fid=''):
        self.fid = fid
        self.X, self.do, self.cach, self.giu = {}, {}, {}, {}
        self.tr, self.mp, self.dau = {}, {}, []
        self.lin, self.ga = {}, {}                                      # (07d) điểm thuộc đoạn AB (t) / chỗ đổi liền-đứt: vẽ trên nét đã vẽ
        self.c = self.A = None

    # ------------------------------------------------------------------ phép chiếu
    def khung(self, goc, ex, ey, ez):
        """ảnh (px gốc) của gốc O và của O + e1, O + e2, O + e3 (e1, e2, e3 trực chuẩn trong không gian)"""
        g = np.array(goc, float)
        self.c, self.A = g, np.column_stack([np.array(p, float) - g for p in (ex, ey, ez)])
        self._hang(); return self

    def khung_vec(self, goc, v1, v2, v3):
        """như khung nhưng khai ẢNH VECTƠ (px) của e1, e2, e3 — vd. v3 = (đầu trên trục − chân trục)/chiều cao"""
        g = np.array(goc, float); return self.khung(goc, *(g + np.array(v, float) for v in (v1, v2, v3)))

    def khop(self, du_lieu):
        """khớp phép chiếu song song (affine 3D -> 2D) từ {tên: ((X, Y, Z), (px, py))}, ≥ 4 điểm không đồng phẳng;
        các điểm được đặt luôn vào mô hình (tọa độ đề), `do` = chỗ đo"""
        P = np.array([list(v[0]) + [1] for v in du_lieu.values()], float); Q = np.array([v[1] for v in du_lieu.values()], float)
        if len(P) < 4 or np.linalg.matrix_rank(P) < 4: raise ValueError('khop: cần ≥ 4 điểm không đồng phẳng')
        S = np.linalg.lstsq(P, Q, rcond=None)[0]; self.A, self.c = S[:3].T, S[3]
        self._hang()
        for k, (xyz, p) in du_lieu.items(): self.dat(k, xyz, do=p, cach='tọa độ đề (khớp phép chiếu)')
        return self

    def _hang(self):
        if np.linalg.matrix_rank(self.A, 1e-6) < 2: raise ValueError('phép chiếu suy biến (khai lại khung)')

    def chieu(self, X): return self.c + self.A @ np.asarray(X, float)

    @property
    def smax(self):          # px / đơn vị thế giới lớn nhất (đổi sai số 3D -> px, kể cả phương chiều sâu)
        return float(np.linalg.svd(self.A, compute_uv=False)[0])

    # ------------------------------------------------------------------ đặt / dựng điểm
    def _ghi(self, ten, X, do, cach):
        if ten in self.X: raise ValueError(f'điểm {ten} khai hai lần')
        self.X[ten] = np.asarray(X, float); self.cach[ten] = cach
        if do is not None: self.do[ten] = tuple(map(float, do))
        return self

    def dat(self, ten, xyz, do=None, cach='tọa độ khai'): return self._ghi(ten, xyz, do, cach)

    def nang(self, ten, do, mp):
        """điểm TỰ DO đo trên gốc, nâng vào mặt phẳng mp (tên mặt phẳng đã khai hoặc bộ 3 tên điểm)"""
        P0, u, v = self._mp(mp)
        a, b = np.linalg.solve(np.column_stack([self.A @ u, self.A @ v]), np.array(do, float) - self.chieu(P0))
        return self._ghi(ten, P0 + a * u + b * v, do, f'đo trên gốc, nâng vào mp {self._ten_mp(mp)}')

    def mat_phang(self, ten, A, B, C): self.mp[ten] = (A, B, C); return self

    def _mp(self, mp):
        if isinstance(mp, str) and mp in self.tr:          # mặt phẳng của đường tròn
            O, r, u, v = self.tr[mp]; return self.X[O], u, v
        A, B, C = (self.mp[mp] if isinstance(mp, str) and mp in self.mp else mp)
        P0 = self.X[A]; return P0, self.X[B] - P0, self.X[C] - P0

    def _ten_mp(self, mp): return mp if isinstance(mp, str) and (mp in self.mp or mp in self.tr) else '(' + ''.join(mp) + ')'

    def _t_tu_do(self, P0, d, do):   # tham số t của P0 + t d gần chỗ đo nhất (trên ảnh)
        a = self.A @ d; return float(a @ (np.array(do, float) - self.chieu(P0)) / (a @ a))

    def tren_dt(self, ten, A, B, t=None, do=None):
        """điểm thuộc đường thẳng AB: A + t(B − A); t cho trước (tỉ số đề) hoặc suy từ chỗ đo `do`"""
        P0, d = self.X[A], self.X[B] - self.X[A]
        if t is None: t = self._t_tu_do(P0, d, do)
        self._ghi(ten, P0 + t * d, do, f'thuộc {A}{B} (t = {t:.4f})'); self.lin[ten] = (A, B, t); return self

    def trung_diem(self, ten, A, B, do=None): return self._ghi(ten, (self.X[A] + self.X[B]) / 2, do, f'trung điểm {A}{B}')

    def trong_tam(self, ten, *P, do=None): return self._ghi(ten, sum(self.X[q] for q in P) / len(P), do, 'trọng tâm ' + ''.join(P))   # [10c]

    def doi_xung(self, ten, P, O, do=None): return self._ghi(ten, 2 * self.X[O] - self.X[P], do, f'đối xứng {P} qua {O}')

    def tinh_tien(self, ten, P, A, B, k=1.0, do=None):
        """P + k·(B − A) (cạnh bên lăng trụ, hình bình hành...)"""
        return self._ghi(ten, self.X[P] + k * (self.X[B] - self.X[A]), do, f'{P} + {k:g}·{A}{B}')

    def vec(self, ten, P, v, do=None, cach=None):
        return self._ghi(ten, self.X[P] + np.asarray(v, float), do, cach or f'{P} + (' + '; '.join(f'{float(x):g}' for x in v) + ')')

    def chan_mp(self, ten, P, mp, do=None):
        """chân đường vuông góc hạ từ P xuống mặt phẳng (dựng trong 3D)"""
        P0, u, v = self._mp(mp); n = np.cross(u, v); n = n / np.linalg.norm(n)
        return self._ghi(ten, self.X[P] - ((self.X[P] - P0) @ n) * n, do, f'chân đường vuông góc từ {P} xuống {self._ten_mp(mp)}')

    def chan_dt(self, ten, P, A, B, do=None):
        d = self.X[B] - self.X[A]; t = (self.X[P] - self.X[A]) @ d / (d @ d)
        return self._ghi(ten, self.X[A] + t * d, do, f'chân đường vuông góc từ {P} xuống {A}{B}')

    def giao_dt_mp(self, ten, P, Q, mp, do=None):
        P0, u, v = self._mp(mp); n = np.cross(u, v); d = self.X[Q] - self.X[P]
        if abs(d @ n) < 1e-12: raise ValueError(f'{P}{Q} song song mặt phẳng')
        t = (P0 - self.X[P]) @ n / (d @ n); return self._ghi(ten, self.X[P] + t * d, do, f'giao {P}{Q} với {self._ten_mp(mp)}')

    def giao_dt(self, ten, A, B, C, D, do=None):
        a, b, c, d = (self.X[k] for k in (A, B, C, D)); M = np.column_stack([b - a, -(d - c)])
        st, res, *_ = np.linalg.lstsq(M, c - a, rcond=None)
        P = a + st[0] * (b - a)
        if np.linalg.norm(P - (c + st[1] * (d - c))) > 1e-6 * max(1, np.linalg.norm(b - a)): raise ValueError(f'{A}{B} và {C}{D} chéo nhau')
        return self._ghi(ten, P, do, f'giao {A}{B} và {C}{D}')

    def giao_anh(self, ten, A, B, C, D, do=None):
        """điểm thuộc đường 3D AB mà ẢNH nằm trên ảnh đường CD — chỗ nét đổi liền/đứt (khuất sau cạnh CD)"""
        a, b, c, d = (self.chieu(self.X[k]) for k in (A, B, C, D)); M = np.column_stack([b - a, -(d - c)])
        t = np.linalg.solve(M, c - a)[0]
        self._ghi(ten, self.X[A] + t * (self.X[B] - self.X[A]), do, f'thuộc {A}{B}, ảnh trên {C}{D} (chỗ đổi liền/đứt)')
        self.ga[ten] = (A, B, C, D); return self

    # ------------------------------------------------------------------ đường tròn
    def tron(self, ten, O, r, mp=None):
        """đường tròn tâm O bán kính r trong mặt phẳng qua O song song mp (mặc định mặt e1, e2)"""
        if mp is None: u, v = np.eye(3)[0], np.eye(3)[1]
        else:
            _, u, v = self._mp(mp); u = u / np.linalg.norm(u); v = v - (v @ u) * u; v = v / np.linalg.norm(v)
        self.tr[ten] = (O, float(r), u, v); return self

    def diem_tron(self, ten, g):
        O, r, u, v = self.tr[ten]; return self.X[O] + r * (math.cos(g) * u + math.sin(g) * v)

    def tren_tron(self, ten, tron, goc=None, do=None):
        """điểm thuộc đường tròn: góc (độ) cho trước hoặc suy từ chỗ đo (điểm elip gần chỗ đo nhất)"""
        if goc is None:
            gs = np.linspace(0, 2 * math.pi, 3601); pts = np.array([self.chieu(self.diem_tron(tron, g)) for g in gs])
            g = float(gs[np.argmin(np.linalg.norm(pts - np.array(do, float), axis=1))])
            for h in (1e-3, 1e-4, 1e-5):      # tinh chỉnh
                g = min((g - h, g, g + h), key=lambda x: np.linalg.norm(self.chieu(self.diem_tron(tron, x)) - np.array(do, float)))
        else: g = math.radians(goc)
        return self._ghi(ten, self.diem_tron(tron, g), do, f'thuộc đường tròn {tron} (góc {math.degrees(g):.2f}°)')

    def elip(self, tron, n=360, g0=0.0, g1=360.0):
        """ảnh của (cung) đường tròn: dãy px để vẽ"""
        return [tuple(self.chieu(self.diem_tron(tron, math.radians(g0 + (g1 - g0) * i / n)))) for i in range(n + 1)]

    def ban_day_cung(self, ten, P, tron, do=None):
        """[dây ⊥ đường kính] điểm thuộc đường tròn sao cho PB ⊥ đường kính chứa P (P trong mặt đường tròn); chọn phía gần chỗ đo"""
        O, r, u, v = self.tr[tron]; p = self.X[P] - self.X[O]; d = p / np.linalg.norm(p); w = np.cross(np.cross(u, v), d)
        w = w / np.linalg.norm(w); h = math.sqrt(max(r * r - p @ p, 0)); c = [self.X[O] + p + s * h * w for s in (1, -1)]
        X = min(c, key=lambda q: np.linalg.norm(self.chieu(q) - np.array(do, float))) if do is not None else c[0]
        return self._ghi(ten, X, do, f'thuộc {tron}, {P}{ten} ⊥ đường kính qua {P}')

    # ------------------------------------------------------------------ vẽ
    KHOP_GOC = os.environ.get('MATHDB_KHOP_GOC') == '1'   # [13d] người dùng chọn A 2026-11-13: mặc định VẼ THEO ĐỀ — không tự giữ gốc, không uốn khung
                    # theo độ méo của gốc; điểm gốc lệch quan hệ > NHU_GOC -> QA 'GỐC KHÁC ĐỀ' (khac_de). figplan `chan_khop_goc: true` -> hành vi cũ (07d).
    NHU_GOC = 3.0   # (07d, người dùng chốt 2026-11-07) điểm có chỗ đo mà dựng lệch > 3 px (quá nhiễu đo/răng cưa): gốc tự mâu thuẫn
                    # -> VẼ NHƯ GỐC chỗ đó (px = chỗ đo, QA), không chia đều/cân bằng sai số; ≤ 3 px: nắn theo quan hệ (khiếm khuyết)

    @staticmethod
    def phi(X, lo, ext):
        u = [min(1.25, max(-0.25, (float(X[i]) - lo[i]) / ext[i])) if ext[i] > 1e-9 else 0.0 for i in range(3)]   # [12i] không ngoại suy trường dời xa vùng có chỗ đo (FIG032: O cao gấp 17 lần -> px vô lý)
        return np.array([1, u[0], u[1], u[2], u[0] * u[1], u[0] * u[2], u[1] * u[2], u[0] * u[1] * u[2]])

    def _uon(self):
        """(07d) BÁM GỐC: trường dời ba tuyến tính theo 3 trục khung, khớp mọi điểm có chỗ đo -> khung vẽ đi theo đúng độ méo
        của gốc (hộp không song song, chiều cao lệch…; 8 đỉnh hộp khớp đúng), cạnh theo trục khung vẫn thẳng; điểm thuộc
        đoạn / chỗ đổi liền-đứt vẽ trên NÉT ĐÃ VẼ (px của hai đầu). Không cân bằng sai số giữa các điểm (người dùng chốt
        2026-11-07); phần không khớp được (gốc tự mâu thuẫn > 3 px) -> giữ gốc."""
        if not self.KHOP_GOC: return None                    # [13d] phép chiếu song song thuần: cạnh song song giữ song song
        key = (len(self.X), len(self.do), id(self.A))
        if getattr(self, '_uk', None) == key: return self._u
        ks = [k for k in self.do if k in self.X and k not in self.lin and k not in self.ga]; self._u = None
        if len(ks) >= 2:
            P = np.array([self.X[k] for k in ks]); lo = P.min(0); ext = P.max(0) - lo
            F_ = np.array([self.phi(self.X[k], lo, ext) for k in ks]); Dl = np.array([np.array(self.do[k]) - self.chieu(self.X[k]) for k in ks])
            self._u = (lo, ext, np.linalg.lstsq(F_, Dl, rcond=None)[0])
        self._uk = key; return self._u

    def chieu_ve(self, X):
        u = self._uon(); q = self.chieu(X)
        return q if u is None else q + self.phi(X, u[0], u[1]) @ u[2]

    def _ve(self, ten):
        """px vẽ (chưa xét giữ gốc): điểm thuộc đoạn -> trên nét đã vẽ; chỗ đổi liền/đứt -> giao hai nét đã vẽ; còn lại: khung bám gốc"""
        if ten in self.ga:
            A, B, C, D = self.ga[ten]; a, b, c, d = (np.array(self.px(k)) for k in (A, B, C, D))
            t = np.linalg.solve(np.column_stack([b - a, -(d - c)]), c - a)[0]; return a + t * (b - a)
        if ten in self.lin:
            A, B, t = self.lin[ten]; a, b = np.array(self.px(A)), np.array(self.px(B)); return a + t * (b - a)
        return self.chieu_ve(self.X[ten])

    def _tu_giu(self, ten):
        if ten in self.do and ten not in self.giu:
            e = math.dist(self._ve(ten), self.do[ten])
            if e > self.NHU_GOC and not self.KHOP_GOC: self.__dict__.setdefault('khac_de', {})[ten] = round(e, 1); return
            if e > self.NHU_GOC: self.giu[ten] = (tuple(self.do[ten]), f'tự động: dựng theo quan hệ lệch gốc {e:.1f} px > {self.NHU_GOC:g} px -> vẽ như gốc (G0.4)')

    def px(self, ten):
        self._tu_giu(ten)
        if ten in self.giu: return self.giu[ten][0]
        return tuple(float(x) for x in self._ve(ten))

    def giu_goc(self, ten, ly_do):
        """gốc vẽ điểm này SAI quan hệ thật (lệch lớn): vẽ như gốc (px = chỗ đo) + QA; quan hệ chứa điểm này -> QA, không chặn"""
        if ten not in self.do: raise ValueError(f'giu_goc {ten}: cần chỗ đo `do`')
        if not self.KHOP_GOC:                                 # [13d] vẽ theo đề: chỉ ghi QA, không giữ gốc
            self.__dict__.setdefault('khac_de_ly_do', {})[ten] = ly_do; return self
        self.giu[ten] = (self.do[ten], ly_do); return self

    def goc_vuong(self, V, P, Q, s=7.0):
        """dấu góc vuông tại V giữa VP và VQ, DỰNG trong 3D (hai cạnh theo VP, VQ, mỗi cạnh dài s px trên ảnh); trả 3 điểm px"""
        u, w = self.X[P] - self.X[V], self.X[Q] - self.X[V]
        u = u / np.linalg.norm(self.A @ u) * s; w = w / np.linalg.norm(self.A @ w) * s
        pts = [tuple(float(x) for x in self.chieu_ve(self.X[V] + a)) for a in (u, u + w, w)]
        self.dau.append({'V': V, 'P': P, 'Q': Q, 'px': pts}); return pts

    # ------------------------------------------------------------------ xuất
    def json(self):
        for k in self.X: self._tu_giu(k)
        u = self._uon()
        return {'fid': self.fid, 'c': self.c.tolist(), 'A': self.A.tolist(),
                'uon': None if u is None else {'lo': u[0].tolist(), 'ext': u[1].tolist(), 'D': u[2].tolist()},
                'diem': {k: {'X': self.X[k].tolist(), 'px': list(self.px(k)), 'do': self.do.get(k), 'cach': self.cach[k],
                             **({'giu_goc': self.giu[k][1]} if k in self.giu else {}),
                             **({'theo_net': True} if k in self.lin or k in self.ga else {}),
                             **({'tren': list(self.lin[k][:2])} if k in self.lin else {})} for k in self.X},
                'tron': {k: {'O': o, 'r': r, 'u': u.tolist(), 'v': v.tolist()} for k, (o, r, u, v) in self.tr.items()},
                'mp': self.mp, 'dau': self.dau,
                'goc_khac_de': {k: {'lech_px': e, 'ly_do': getattr(self, 'khac_de_ly_do', {}).get(k)} for k, e in getattr(self, 'khac_de', {}).items()}}

    def ghi(self, pkg, fid=None):
        fid = fid or self.fid; w = pathlib.Path(pkg) / 'QA' / 'figflow' / 'work' / fid; w.mkdir(parents=True, exist_ok=True)
        (w / f'{fid}_mohinh.json').write_text(json.dumps(self.json(), ensure_ascii=False, indent=0), encoding='utf-8')

    def bang(self):
        """bảng ngắn (một dòng/điểm): cách dựng + lệch so với chỗ đo — để model đọc thay vì xem lại ảnh"""
        out = []
        for k in self.X:
            d = self.do.get(k); e = f'lệch gốc {math.dist(self.px(k), d):.1f} px' if d else 'không đo'
            out.append(f'{k}: {self.cach[k]} · {e}' + (' · GIỮ GỐC' if k in self.giu else ''))
        return '\n'.join(out)
