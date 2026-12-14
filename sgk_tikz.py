r"""sgk_tikz.py — [06l] dựng đồ thị / hình phẳng theo KIỂU SGK chung (QUY_TAC G19, bộ kiểu `mdb …` trong mathdb.sty).

Vẽ trong TỌA ĐỘ TOÁN HỌC (không theo pixel): nội dung (hình dạng, giao điểm, số, nhãn, miền tô) lấy từ hình gốc / đề,
còn kiểu vẽ (độ dày nét, mũi tên, cỡ chữ, gạch sọc) là chuẩn chung của cả kho.

    import sgk_tikz as K, math
    H = K.Hinh(x=(-1.6, 4.6), y=(-4.6, 5.8), cao=5.5)          # khung trục; cao/rong (cm) -> tự chọn đơn vị
    f = lambda x: x * x - 4
    H.to(K.ham(f, 0, 3), 0, kieu='xam')                          # miền giữa đồ thị và Ox (0 = trục hoành)
    H.duong(K.ham(f, -0.3, 3.2))                                 # đồ thị
    H.doc(3, 0, 5); H.ngang(5, 0, 3, kieu='phu')                 # đoạn đứng/ngang (kieu: dothi|canh|phu)
    H.vach_x([-1, 1, 2, 3, 4]); H.vach_y([-4, -3, -2, -1, 1, 2, 3, 4, 5])
    H.khop(O=(112, 355), ux=60, uy=60)                           # O và đơn vị đo trên ảnh gốc (px) -> cautruc so cấu trúc
    H.ghi(pkg, 'FIG003')                                         # -> fig/FIG003.tex (+ QA/figflow/work/FIG003/FIG003_cautruc.json)

Nhãn đặt bằng anchor TikZ (`below`, `below left`, …) quanh điểm neo, cách nét `inner sep` -> không đè nét từ đầu;
`nhancheck` vẫn kiểm sau. Hình phác tay (không có công thức): `K.tu_anh(diem_px, O_px, don_vi_px)` đổi điểm bám ảnh
(đã `tay.tron`) sang tọa độ của hình rồi vẽ như thường.
"""
import math, pathlib

KIEU = {'dothi': 'mdb dothi', 'dothi2': 'mdb dothi2', 'canh': 'mdb canh', 'phu': 'mdb phu'}


def ham(f, a, b, n=200):
    """mẫu dày của y = f(x) trên [a; b] (bỏ điểm không xác định)"""
    out = []
    for i in range(n + 1):
        x = a + (b - a) * i / n
        try:
            y = f(x)
        except (ValueError, ZeroDivisionError):
            continue
        if y == y and abs(y) < 1e6: out.append((x, y))
    return out


def tu_anh(pts, O, u):
    """điểm pixel ảnh gốc (x phải, y xuống) -> tọa độ hình: gốc O (px), u = số px của 1 đơn vị (một số hoặc (ux, uy))"""
    ux, uy = (u, u) if not isinstance(u, (tuple, list)) else u
    return [((p[0] - O[0]) / ux, (O[1] - p[1]) / uy) for p in pts]


def cat(pts, x0, x1):
    """phần của đường (theo x tăng) nằm trong [x0; x1], có nội suy hai đầu"""
    out = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        for xc in (x0, x1):
            if (xa - xc) * (xb - xc) < 0:
                t = (xc - xa) / (xb - xa); out.append((xc, ya + t * (yb - ya)))
        if x0 <= xb <= x1: out.append((xb, yb))
    if pts and x0 <= pts[0][0] <= x1: out.insert(0, pts[0])
    return sorted(set(out))


def giao_ox(pts):
    """hoành độ các điểm đường cắt Ox"""
    r = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if ya == 0: r.append(xa)
        elif ya * yb < 0: r.append(xa + (xb - xa) * ya / (ya - yb))
    return r


class Hinh:
    def __init__(self, x, y, cao=None, rong=None, don_vi=None, truc=('$x$', '$y$'), goc='$O$', goc_vi_tri='below left', ve_truc=(True, True), mui_ten=(True, True)):
        self.x0, self.x1 = x; self.y0, self.y1 = y
        if don_vi: self.ux, self.uy = (don_vi, don_vi) if not isinstance(don_vi, (tuple, list)) else don_vi
        else:
            u = min((cao or 99) / (self.y1 - self.y0), (rong or 99) / (self.x1 - self.x0))
            if u > 50: u = 0.8
            self.ux = self.uy = u
        self.L, self.N = [], []          # nét (vẽ trước) / nhãn (vẽ sau cùng, nằm trên)
        self._nf = 0                     # [06o] số lệnh tô đã chèn: tô theo ĐÚNG thứ tự gọi, mọi tô nằm dưới mọi nét
        self.V = []                      # [06l] cấu trúc: (loại, dãy điểm toán học) để so với hình gốc (cautruc.py)
        self.truc, self.goc, self.goc_vi_tri = truc, goc, goc_vi_tri
        self.mui_ten = mui_ten            # [11d] (Ox, Oy): False = trục không mũi tên (như gốc)
        self.ve_truc = ve_truc            # (Ox, Oy): False = không vẽ trục đó (hình không có trục, vd vành khuyên)
        self.map = None                  # [06l] phép đổi tọa độ toán -> px ảnh gốc (O_x, O_y, px/đơn vị x, px/đơn vị y)
        self._mo = None                  # [06p] mô hình 3D (mohinh3d.Mo) — H.ghi tự xuất cho g0check

    def khop(self, O, ux, uy=None, vach=True):
        """[06l] khai gốc O (px ảnh gốc) và số px gốc của 1 đơn vị mỗi trục -> cautruc.py so cấu trúc với ảnh gốc (G19).
        Máy tự khớp lại (co giãn từng trục + tịnh tiến) và báo nếu lệch; chỉ cần đo gần đúng."""
        self.map = [float(O[0]), float(O[1]), float(ux), float(uy if uy is not None else ux)]
        self.kiem_vach = vach            # False: hình phác (đơn vị tự chọn) -> không so vạch chia
        return self

    @classmethod
    def tu_khung_px(cls, O, ux, uy, khung, rong=None, ti_le=None, **kw):
        """[11d] dựng Hinh từ số đo PIXEL trên ảnh gốc (thay cho việc tự tính khung): O = gốc tọa độ (px), ux/uy = px của 1 đơn vị,
        khung = (x_trái, y_trên, x_phải, y_dưới) px của vùng vẽ; rong = bề rộng in (cm) HOẶC ti_le = cm/px. Đã gọi sẵn H.khop."""
        xL, yT, xR, yB = khung
        x = ((xL - O[0]) / ux, (xR - O[0]) / ux); y = ((O[1] - yB) / uy, (O[1] - yT) / uy)
        s = ti_le if ti_le else rong / (xR - xL)
        H = cls(x=x, y=y, don_vi=(ux * s, uy * s), **kw); H.khop(O, ux, uy); return H

    def nhan_px(self, px, py, txt, co=None, **kw):
        """[11d] nhãn đặt TÂM tại pixel (px, py) đo trên ảnh gốc (cần H.khop trước) — nhãn giữ đúng chỗ gốc, không phải đổi tay sang tọa độ toán"""
        ox, oy, ux, uy = self.map
        self.nhan((px - ox) / ux, (oy - py) / uy, txt, None, co=co, **kw)

    def luoi(self, buoc=1.0, phu=None, x=None, y=None):
        """[11d] LƯỚI NỀN (ảnh GeoGebra/giấy kẻ ô): đường chính cách `buoc` đơn vị, đường phụ cách `phu` (None = không có).
        Vẽ trên miền tô, dưới mọi nét; cautruc coi mực NHẠT của gốc nằm trên các đường lưới chính là nền (không đòi khai từng nét, không cần `cautruc_mien`),
        và CHẶN nếu khai lưới mà gốc không có lưới."""
        x0, x1 = x or (self.x0, self.x1); y0, y1 = y or (self.y0, self.y1); out = []
        def ve(b, st):
            k = math.ceil(x0 / b - 1e-9)
            while k * b <= x1 + 1e-9: out.append(f'\\draw[{st}] ({k * b:.4f},{y0:.4f}) -- ({k * b:.4f},{y1:.4f});'); k += 1
            k = math.ceil(y0 / b - 1e-9)
            while k * b <= y1 + 1e-9: out.append(f'\\draw[{st}] ({x0:.4f},{k * b:.4f}) -- ({x1:.4f},{k * b:.4f});'); k += 1
        if phu: ve(phu, 'black!10,line width=0.2pt')
        ve(buoc, 'black!25,line width=0.4pt')
        self.G = getattr(self, 'G', []) + out          # tex(): miền tô -> lưới -> nét (lưới thấy xuyên miền tô như gốc)
        k = math.ceil(x0 / buoc - 1e-9)
        while k * buoc <= x1 + 1e-9: self.V.append(('luoi', [(k * buoc, y0), (k * buoc, y1)])); k += 1
        k = math.ceil(y0 / buoc - 1e-9)
        while k * buoc <= y1 + 1e-9: self.V.append(('luoi', [(x0, k * buoc), (x1, k * buoc)])); k += 1

    @staticmethod
    def P(p): return f'({p[0]:.4f},{p[1]:.4f})'
    def _path(self, pts): return ' -- '.join(self.P(p) for p in pts)

    def mo(self, M):
        """[06p] gắn mô hình 3D (G0.5): H.ghi xuất QA/figflow/work/F/F_mohinh.json; g0check kiểm quan hệ + nét/chấm lấy từ mô hình"""
        self._mo = M; return self

    # ---- nét
    def duong(self, pts, kieu='dothi', mau=None):
        """mau = '#RRGGBB' (G0: giữ màu nét gốc)"""
        k = KIEU.get(kieu, kieu) + (',' + _mau('draw', mau) if mau else '')
        self.L.append(f'\\draw[{k}] ' + self._path(pts) + ';'); self.V.append(('phu' if (kieu == 'phu' or 'mdb phu' in str(kieu) or 'dash' in str(kieu)) else 'net', list(pts)))   # [12i] kiểu thô có dash = nét đứt

    def doan(self, a, b, kieu='canh'): self.duong([a, b], kieu)
    def doc(self, x, ya, yb, kieu='canh'): self.duong([(x, ya), (x, yb)], kieu)
    def ngang(self, y, xa, xb, kieu='phu'): self.duong([(xa, y), (xb, y)], kieu)
    def gion(self, x, y):
        """đường gióng nét đứt từ (x, y) xuống Ox và sang Oy"""
        self.ngang(y, 0, x); self.doc(x, 0, y, 'phu')

    def to(self, tren, duoi=0, kieu='xam'):
        """tô miền giữa hai đường (theo x tăng); duoi = 0 -> trục hoành. kieu: xam | xam2 | soc"""
        if duoi == 0: duoi = [(tren[0][0], 0), (tren[-1][0], 0)]
        poly = list(tren) + list(reversed(duoi)); self.V.append(('mien', poly))
        self.L.insert(self._nf, f'\\fill[mdb {kieu}] ' + self._path(poly) + ' -- cycle;'); self._nf += 1

    def to_poly(self, poly, kieu='xam', mau=None, xam_cua=None):
        """mau = '#RRGGBB': hình MINH HỌA, tô màu gốc đơn giản hóa; xam_cua = '#RRGGBB' (mã gốc do khung.py in): hình TOÁN,
        tô mức xám CÙNG ĐỘ SÁNG với màu gốc (G0.2: đen trắng, giữ thứ tự đậm nhạt)"""
        if xam_cua: mau = xam(xam_cua)
        st = _mau('fill', mau) if mau else (kieu if ('=' in kieu or ',' in kieu) else f'mdb {kieu}')   # kiểu thô (pattern=…) giữ nguyên
        self.V.append(('mien', list(poly))); self.L.insert(self._nf, f'\\fill[{st}] ' + self._path(poly) + ' -- cycle;'); self._nf += 1

    def soc(self, poly, ang_img, d, lw=0.4, mau='black!70'):
        """[07p] GẠCH SỌC THẬT bằng nét (không dùng `pattern`: poppler/pdftoppm vẽ pattern dày thành mảng đặc, g0 đo sai mật độ).
        poly: đa giác tọa độ hình; ang_img: góc nét trên ẢNH gốc (độ, y xuống, như khung.py in); d: khoảng cách nét (đơn vị hình = px gốc
        ở chế độ pixel); gọi 2 lần với 2 góc cho lưới chéo. Ghi miền (`mien`) để cautruc không đòi từng nét vân."""
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; R = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
        a = math.radians(ang_img); ux, uy = math.cos(a), -math.sin(a); nx, ny = -uy, ux
        seg = ''.join(f'\\draw {self.P((cx + nx * k * d - ux * R, cy + ny * k * d - uy * R))} -- {self.P((cx + nx * k * d + ux * R, cy + ny * k * d + uy * R))};'
                      for k in range(-int(R / d) - 1, int(R / d) + 2))
        self.V.append(('mien', list(poly)))
        self.L.insert(self._nf, f'\\begin{{scope}}[line width={lw:.2f}pt,{mau}]\\clip ' + self._path(poly) + ' -- cycle;' + seg + '\\end{scope}'); self._nf += 1

    def diem(self, x, y, r=1.6): self.L.append(f'\\fill[mdb diem] {self.P((x, y))} circle ({r}pt);')

    # ---- nhãn (anchor kiểu TikZ quanh điểm neo)
    def nhan(self, x, y, txt, vi_tri='above right', xa=0, nen=False, co=None, mau=None):
        """xa = khoảng cách thêm (pt) ra xa điểm neo; nen = True: nền trắng (nhãn nằm trong miền gạch sọc như gốc, che gạch cho dễ đọc);
        [06p] co = cỡ chữ pt (G0.6: quy đổi theo chữ gốc, khung.py in sẵn; sàn 7 pt); mau = '#RRGGBB' màu chữ gốc"""
        o = f'{vi_tri}={1.5 + xa:.1f}pt' if vi_tri else ''
        if nen: o = (o + ',' if o else '') + 'fill=white,inner sep=2.4pt'
        if co: c = max(float(co), 7.0); o = (o + ',' if o else '') + f'font=\\fontsize{{{c:.1f}}}{{{c * 1.2:.1f}}}\\selectfont'
        if mau: o = (o + ',' if o else '') + _mau('text', mau)
        self.N.append(f'\\node[{o}] at {self.P((x, y))} {{{txt}}};')

    def vach_x(self, vals, nhan=None, vi_tri='below', dai=0.08):
        """vạch chia + số trên Ox. nhan: dict giá trị -> chữ (None = bỏ chữ, mặc định chính số đó)"""
        for v in vals:
            if not self.x0 < v < self.x1: continue          # ngoài trục: bỏ (không vẽ vạch lơ lửng)
            self.L.append(f'\\draw[mdb vach] ({v:.4f},{-dai / self.uy:.4f}) -- ({v:.4f},{dai / self.uy:.4f});'); self.V.append(('vach', [(v, 0)]))
            t = (nhan or {}).get(v, _so(v))
            if t: self.nhan(v, 0, t, vi_tri, xa=dai * 28.45 * 0.6)

    def vach_y(self, vals, nhan=None, vi_tri='left', dai=0.08):
        for v in vals:
            if not self.y0 < v < self.y1: continue
            self.L.append(f'\\draw[mdb vach] ({-dai / self.ux:.4f},{v:.4f}) -- ({dai / self.ux:.4f},{v:.4f});'); self.V.append(('vach', [(0, v)]))
            t = (nhan or {}).get(v, _so(v))
            if t: self.nhan(0, v, t, vi_tri, xa=dai * 28.45 * 0.6)

    def cau_truc(self):
        return self.V + ([('truc', [(self.x0, 0), (self.x1, 0)])] if self.ve_truc[0] else []) + ([('truc', [(0, self.y0), (0, self.y1)])] if self.ve_truc[1] else [])

    def tex(self, fid='', ghi_chu=''):
        kt = lambda i: 'mdb truc' if self.mui_ten[i] else 'mdb canh'
        ax = ([f'\\draw[{kt(0)}] ({self.x0:.4f},0) -- ({self.x1:.4f},0);'] if self.ve_truc[0] else []) + \
             ([f'\\draw[{kt(1)}] (0,{self.y0:.4f}) -- (0,{self.y1:.4f});'] if self.ve_truc[1] else [])
        lab = []
        if self.truc[0] and self.ve_truc[0]: lab.append(f'\\node[below left=3.5pt] at ({self.x1:.4f},0) {{{self.truc[0]}}};')
        if self.truc[1] and self.ve_truc[1]: lab.append(f'\\node[below left=3.5pt] at (0,{self.y1:.4f}) {{{self.truc[1]}}};')
        if self.goc: lab.append(f'\\node[{self.goc_vi_tri}=1.5pt] at (0,0) {{{self.goc}}};')
        body = self.L[:self._nf] + getattr(self, 'G', []) + self.L[self._nf:] + ax + self._doi(fid, lab + self.N)
        return (f'% {fid} | kiểu SGK (sgk_tikz.py, QUY_TAC G19){" | " + ghi_chu if ghi_chu else ""}\n'
                f'\\begin{{tikzpicture}}[mdb,x={self.ux:.4f}cm,y={self.uy:.4f}cm]\n' + '\n'.join(body) + '\n\\end{tikzpicture}%\n')

    @staticmethod
    def _doi(fid, nodes):
        """[06l] áp CFG/nhan_doi.yaml (nhancheck tự ghi khi nhãn đè nét): khóa = chữ + tọa độ toán của điểm neo -> xshift/yshift"""
        import os, re, sys
        fp = pathlib.Path(os.environ.get('MATHDB_CFG') or pathlib.Path(sys.argv[0]).resolve().parent) / 'nhan_doi.yaml'
        if not fid or not fp.exists(): return nodes
        import yaml
        lst = (yaml.safe_load(fp.read_text(encoding='utf-8')) or {}).get(fid) or []
        norm = lambda s: re.sub(r'[{}\s]', '', re.sub(r'\\(?:small|footnotesize|scriptsize|normalsize|large|tiny|bfseries|itshape)\b|\\fontsize\{[^}]*\}\{[^}]*\}\\selectfont', '', s))
        out, n = [], 0
        for t in nodes:
            m = re.match(r'\\node(\[[^\]]*\])? at \((-?[\d.]+),(-?[\d.]+)\) \{(.*)\};$', t, re.S)
            d = m and next((d for d in lst if d.get('doi') and d['nhan'] == norm(m.group(4)) and abs(d['tai'][0] - float(m.group(2))) < 2e-3
                            and abs(d['tai'][1] - float(m.group(3))) < 2e-3), None)
            if d:
                n += 1; sh = f"xshift={d['doi'][0] * 1.25:.2f}pt,yshift={-d['doi'][1] * 1.25:.2f}pt"
                o = m.group(1)[1:-1] if m.group(1) else ''
                t = f'\\node[{sh}{"," + o if o else ""}] at ({m.group(2)},{m.group(3)}) {{{m.group(4)}}};'
            out.append(t)
        if lst: print(f'{fid}: dời {n}/{len(lst)} nhãn theo nhan_doi.yaml')
        return out

    def ghi(self, pkg, fid, ghi_chu=''):
        d = pathlib.Path(pkg) / 'fig'; d.mkdir(exist_ok=True)
        (d / f'{fid}.tex').write_text(self.tex(fid, ghi_chu), encoding='utf-8'); print(f'{fid}: ghi fig/{fid}.tex (kiểu SGK)')
        if self._mo is not None: self._mo.ghi(pkg, fid)
        if self.map:                     # [06l] cấu trúc cho cautruc.py (figflow loại sgk)
            import json
            w = pathlib.Path(pkg) / 'QA' / 'figflow' / 'work' / fid; w.mkdir(parents=True, exist_ok=True)
            (w / f'{fid}_cautruc.json').write_text(json.dumps({'map': self.map, 'vach': getattr(self, 'kiem_vach', True), 'V': self.cau_truc()}, ensure_ascii=False), encoding='utf-8')


def xam(h, lech=0.0):
    """[06q] màu -> xám giữ THỨ TỰ đậm nhạt: L* gốc ép vào dải in được L* = 50 + 0,42·L (màu nhạt nhất ≈ xám 92, vẫn thấy trên giấy);
    lech = cộng/trừ L* để tách hai màu khác nhau mà cùng độ sáng"""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    Y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    L = 116 * Y ** (1 / 3) - 16 if Y > 0.008856 else 903.3 * Y
    L2 = max(0.0, min(100.0, 50 + 0.42 * L + lech)); Y2 = ((L2 + 16) / 116) ** 3 if L2 > 8 else L2 / 903.3
    g = 12.92 * Y2 if Y2 <= 0.0031308 else 1.055 * Y2 ** (1 / 2.4) - 0.055
    v = max(0, min(255, round(g * 255))); return '#%02X%02X%02X' % (v, v, v)


def _mau(k, h):
    h = h.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f'{k}={{rgb,255:red,{r};green,{g};blue,{b}}}'


def _so(v):
    if abs(v - round(v)) < 1e-9: v = int(round(v)); return f'${v}$' if v >= 0 else f'$-{-v}$'
    return ('$%g$' % v).replace('.', '{,}').replace('-', '-')
