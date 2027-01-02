#!/usr/bin/env python3
"""tay_kiem.py — [01b] KIỂM TOÁN cho hình TikZ vẽ tay (figplan `cat: tay`). figflow tự gọi qua taylint.

Máy đọc tọa độ trong TikZ rồi kiểm theo ĐỀ. Quan hệ rút được từ đề (khối, trung điểm, song song…) máy tự thêm;
phần máy không tự đọc được thì model khai ngay trong file .tex, mỗi dòng một mục:
  %[kiem: ham -x^3+3*x^2-1]        hàm CỦA ĐỀ (tọa độ hình = tọa độ toán); nhiều đường -> nhiều dòng
  %[kiem: khong_ham đồ thị phác, đề không cho hàm]
  %[kiem: M trung_diem A B]        cú pháp quan hệ như g0check: thuoc, trung_diem, trong_tam, song_song, vuong, bang, chan
  %[kiem: M chia A B 1/3]          AM = (1/3)AB
  %[kiem: phang]                   hình phẳng vẽ đúng tỉ lệ -> kiểm cả `vuong`, `bang`, `chan` (hình khối: các mục này máy không kiểm được trên hình chiếu)
  %[kiem: khoi S.ABCD]             khối lồi: đủ cạnh, nét khuất đứt, nét thấy liền
Mã lỗi (bắt buộc giữ: figplan `tay_cho_phep: {MÃ: "lý do"}`):
  HAM_CHUA_KHAI  có đồ thị mà chưa khai hàm của đề       HAM_LECH      đường vẽ khác hàm đã khai
  GIONG_LECH     góc đường gióng / chấm không nằm trên đường nào          QUAN_HE_SAI   quan hệ của đề không đúng trên hình
  THIEU_CANH     thiếu cạnh của khối                     NET_KHUAT     cạnh liền/đứt sai với hình chiếu khối lồi
  NET_GAN_TRUNG  hai nét chung đầu mút gần như trùng nhau (< 4°)          KIEM_SAI      dòng %[kiem: …] máy không hiểu / thiếu điểm
Dùng riêng:  python3 tay_kiem.py FIG.tex [--de "<đoạn đề>"]
"""
import cmath, math, pathlib, re, sys

PT = 28.4528
LECH = 1.2        # pt — sai số vị trí cho phép trên hình
GAN = 4.0         # độ — hai nét chung đầu mút
_SO = r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?'
KIEM = re.compile(r'(?m)^\s*%\[kiem:\s*(.*?)\s*\]\s*$')
DUT = re.compile(r'dash|dotted|mdb phu')
NS = dict(pi=math.pi, e=math.e, sqrt=math.sqrt, exp=math.exp, abs=abs, asin=math.asin, acos=math.acos, atan=math.atan)
RAD = dict(NS, sin=math.sin, cos=math.cos, tan=math.tan, ln=math.log, log=math.log)          # hàm của đề: radian
DO = dict(NS, sin=lambda t: math.sin(math.radians(t)), cos=lambda t: math.cos(math.radians(t)), tan=lambda t: math.tan(math.radians(t)),
          deg=math.degrees, rad=math.radians, ln=math.log, log10=math.log10)                 # pgf: độ


def _ham(s, env):
    """chuỗi biểu thức theo x -> hàm số Python (ngoài miền xác định -> nan)"""
    import bieuthuc as BT
    s = re.sub(r'(?<=[\d)])\s*(?=[a-zA-Z(])', '*', s.replace('{', '(').replace('}', ')').replace('^', '**')) if env is RAD else s.replace('^', '**')
    c = BT.bien_dich(s, '<kiem>')
    def f(x):
        try: r = BT.chay(c, dict(env, x=float(x))); return float(r) if not isinstance(r, complex) else math.nan
        except (ValueError, ZeroDivisionError, OverflowError): return math.nan
    f(0.37); return f


class Hinh:
    """tọa độ (pt) đọc từ một tikzpicture; chỗ không đọc được ghi vào `bo`"""
    def __init__(self, tex):
        self.P, self.N, self.seg, self.cung, self.tron, self.cham, self.bo = {}, {}, [], [], [], [], 0
        b = re.sub(r'(?m)(?<!\\)%.*$', '', tex); self.X, self.Y, self.Z, tl = complex(PT), 1j * PT, complex(-.385, -.385) * PT, 1.0
        m = re.search(r'\\begin\{tikzpicture\}\s*\[', b); o = self._ngoac(b, m.end() - 1, '[', ']')[0] if m else ''
        for k, v, d in re.findall(r'(?<![\w ])([xy])\s*=\s*\{?(' + _SO + r')\s*(pt|cm|mm)', ',' + o):
            s = float(v) * {'pt': 1, 'cm': PT, 'mm': PT / 10}[d]
            if k == 'x': self.X = complex(s)
            else: self.Y = 1j * s
        for k, a, c in re.findall(r'(?<![\w ])([xyz])\s*=\s*\{\(\s*(' + _SO + r')(?:cm)?\s*,\s*(' + _SO + r')(?:cm)?\s*\)\}', ',' + o):
            setattr(self, k.upper(), complex(float(a), float(c)) * PT)
        m = re.search(r'(?<![\w ])scale\s*=\s*(' + _SO + ')', ',' + o)
        if m: tl = float(m[1])
        self.X *= tl; self.Y *= tl; self.Z *= tl
        self.zien = re.search(r'\\begin\{scope\}|\\clip|\\foreach\s*[^{]*\{[^}]*\}\s*\{[^}]*\\draw', b) is not None
        for lenh, opt, than in self._lenh(self._foreach(b)): self._mot(lenh, opt, than)

    @staticmethod
    def _ngoac(s, i, mo, dong):
        n = 0
        for j in range(i, len(s)):
            n += (s[j] == mo) - (s[j] == dong)
            if n == 0: return s[i + 1:j], j + 1
        return s[i + 1:], len(s)

    @classmethod
    def _foreach(cls, b):
        """trải \\foreach \\p in {A,B,C} … (danh sách tên / số đơn); dạng khác giữ nguyên"""
        for _ in range(60):
            m = re.search(r'\\foreach\s*(\\[a-zA-Z]+)\s*in\s*\{', b)
            if not m: break
            ds, i = cls._ngoac(b, m.end() - 1, '{', '}')
            while i < len(b) and b[i].isspace(): i += 1
            if b[i:i + 1] == '{': than, k = cls._ngoac(b, i, '{', '}')
            else: k = b.find(';', i) + 1 or len(b); than = b[i:k]
            muc = [x.strip().strip('{}') for x in re.split(r',(?![^(]*\))', ds)]
            moi = '' if '...' in ds or '/' in ds else '\n'.join(re.sub(re.escape(m[1]) + r'(?![a-zA-Z])', lambda _m: x, than) for x in muc)
            b = b[:m.start()] + moi + b[k:]
        return b

    @classmethod
    def _lenh(cls, b):
        for m in re.finditer(r'\\(coordinate|draw|fill|filldraw|path|node)(?![a-zA-Z])\s*', b):
            i, opt, n = m.end(), '', 0
            if b[i:i + 1] == '[': opt, i = cls._ngoac(b, i, '[', ']')
            j = i
            while j < len(b) and (b[j] != ';' or n): n += (b[j] == '{') - (b[j] == '}'); j += 1
            yield m[1], opt, b[i:j].strip()

    def so(self, s):
        import bieuthuc as BT
        return float(BT.chay(BT.bien_dich(s.strip().strip('{}').replace('^', '**'), '<td>'), dict(DO)))

    def diem(self, s):
        """nội dung trong ngoặc tròn -> số phức (pt) | None"""
        s = s.strip()
        try:
            if s.startswith('$'): return self._calc(s.strip('$').strip())
            if s in self.P: return self.P[s]
            m = re.fullmatch(r'([^,()]+):([^,()]+)', s)
            if m:
                g, r = self.so(m[1]), m[2].strip(); d = re.fullmatch('(' + _SO + r')\s*(pt|cm|mm)', r)
                if d: return cmath.rect(float(d[1]) * {'pt': 1, 'cm': PT, 'mm': PT / 10}[d[2]], math.radians(g))
                r = self.so(r); return r * (math.cos(math.radians(g)) * self.X + math.sin(math.radians(g)) * self.Y)
            p = re.split(r',(?![^{]*\})', s)
            if len(p) in (2, 3):
                r = 0j
                for t, v, h in zip(p, (self.X, self.Y, self.Z), (1, 1j, 0)):
                    d = re.fullmatch('(' + _SO + r')\s*(pt|cm|mm)', t.strip()); r += float(d[1]) * {'pt': 1, 'cm': PT, 'mm': PT / 10}[d[2]] * h if d else self.so(t) * v
                return r
        except Exception: pass
        return None

    def _mot_diem(self, s):
        m = re.match(r'\s*\(', s)
        if not m: return None, s
        t, i = self._ngoac(s, m.end() - 1, '(', ')'); return self.diem(t), s[i:]

    def _calc(self, s):
        tong, dau, hs = 0j, 1, 1.0
        while s.strip():
            s = s.strip()
            if s[0] in '+-': dau = -1 if s[0] == '-' else 1; s = s[1:]; continue
            m = re.match(r'\{?(' + _SO + r')\}?\s*\*\s*(?=\()', s)
            hs = float(m[1]) if m else 1.0; s = s[m.end():] if m else s
            p, s = self._mot_diem(s)
            if p is None: raise ValueError
            while s.lstrip().startswith('!'):
                s = s.lstrip()[1:].lstrip()
                if s.startswith('('):
                    c, s = self._mot_diem(s); s = s.lstrip()
                    if not s.startswith('!'): raise ValueError
                    q, s = self._mot_diem(s[1:]); w = q - p; p = p + w * ((c - p) * w.conjugate()).real / abs(w) ** 2
                else:
                    i = s.index('!'); t = s[:i].strip(); g = 0.0; s = s[i + 1:].lstrip()
                    if not s.startswith('('):
                        j = s.index(':'); g = self.so(s[:j]); s = s[j + 1:]
                    q, s = self._mot_diem(s); d = re.fullmatch('(' + _SO + r')\s*(pt|cm|mm)', t); w = (q - p) * cmath.rect(1, math.radians(g))
                    p = p + (w / abs(w) * float(d[1]) * {'pt': 1, 'cm': PT, 'mm': PT / 10}[d[2]] if d else w * self.so(t))
            tong += dau * hs * p; dau = 1
        return tong

    def _mot(self, lenh, opt, than):
        if lenh == 'coordinate':
            m = re.match(r'(?:\[[^\]]*\])?\s*\(([^()]+)\)\s*(?:\[[^\]]*\])?\s*at\s*', than)
            if m:
                p, _ = self._mot_diem(than[m.end():])
                if p is None: self.bo += 1
                else: self.P[m[1].strip()] = p
            return
        if lenh == 'node':
            m = re.match(r'(?:\[[^\]]*\]\s*)?(?:\(([^()]*)\)\s*)?(?:\[[^\]]*\]\s*)?at\s*', than)
            if m:
                p, du = self._mot_diem(than[m.end():]); i = du.find('{')
                if p is not None and i >= 0:
                    chu = self._ngoac(du, i, '{', '}')[0].replace('$', '').strip()
                    if m[1]: self.P.setdefault(m[1].strip(), p)
                    if re.fullmatch(r"[A-Z](?:'|_\{?\w+\}?)*", chu):
                        co = re.search(r'above|below|left|right|anchor', opt) is not None
                        self.N.setdefault(chu.replace('_{', '_').replace('}', ''), []).append((p, co))
            return
        dut = bool(DUT.search(opt)); ve = lenh in ('draw', 'filldraw') or (lenh == 'path' and 'draw' in opt)
        for m in re.finditer(r'\(([^()]*(?:\([^()]*\)[^()]*)*)\)\s*(?:circle|ellipse)\s*[\[(]\s*(?:radius\s*=\s*)?(' + _SO + r')\s*(pt|cm|mm)?\s*[\])]', than):
            c = self.diem(m[1]); r = float(m[2]) * ({'pt': 1, 'cm': PT, 'mm': PT / 10}[m[3]] if m[3] else abs(self.X))
            if c is None: self.bo += 1
            elif r <= 3.5: self.cham.append(c)
            elif ve: self.tron.append((c, r))
        if not ve and not (lenh == 'fill' and 'plot' in than): return
        n0 = len(self.seg)
        s, cur, dau = than, None, None
        while s.strip():
            s = s.lstrip()
            if s.startswith('--') or s.startswith('|-') or s.startswith('-|'):
                kieu = s[:2]; s = s[2:].lstrip()
                s = self._bo_node(s)
                if s.startswith('cycle'): q, s = dau, s[5:]
                elif s.startswith('plot'): cur = None; continue
                else: q, s = self._mot_diem(re.sub(r'^\+\+?', '', s)) if not s.startswith('+') else (None, re.sub(r'^\+\+?\s*\([^()]*\)', '', s))
                if q is None: self.bo += 1; cur = None; continue
                if cur is not None:
                    if kieu == '--': self.seg.append((cur, q, dut))
                    else:
                        u = complex(cur.real, q.imag) if kieu == '|-' else complex(q.real, cur.imag)
                        self.seg += [(cur, u, dut), (u, q, dut)]
                cur = q; continue
            if s.startswith('('):
                cur, s2 = self._mot_diem(s)
                if s2 == s or not s2 and cur is None: break
                s = s2; dau = cur; continue
            if s.startswith('rectangle'):
                q, s = self._mot_diem(s[9:])
                if q is not None and cur is not None:
                    a, b = complex(q.real, cur.imag), complex(cur.real, q.imag)
                    self.seg += [(cur, a, dut), (a, q, dut), (q, b, dut), (b, cur, dut)]
                cur = q; continue
            m = re.match(r'plot\s*(?:\[([^\]]*)\])?\s*', s)
            if m:
                s = s[m.end():]; o = m[1] or opt
                if s.startswith('coordinates'):
                    t, i = self._ngoac(s, s.index('{'), '{', '}'); ps = [self.diem(x) for x in re.findall(r'\(([^()]*)\)', t)]; s = s[i:]
                    self.cung.append(dict(to=not ve, f=None, ps=[p for p in ps if p is not None], dut=dut)); cur = None; continue
                if not s.startswith('('): self.bo += 1; break
                t, i = self._ngoac(s, 0, '(', ')'); s = s[i:]; d = re.search(r'domain\s*=\s*([^:,]+):([^,\]]+)', o)
                try:
                    bien = (re.search(r'variable\s*=\s*(\\[a-zA-Z]+)', o) or [0, r'\x'])[1]
                    p = [x.strip().strip('{}').replace(bien, 'x') for x in re.split(r',(?![^{]*\})', t)]; fx, fy = _ham(p[0], DO), _ham(p[1], DO)
                    a, b = self.so(d[1]), self.so(d[2]); xs = [a + (b - a) * k / 240 for k in range(241)]
                    ps = [fx(x) * self.X + fy(x) * self.Y for x in xs]
                    self.cung.append(dict(to=not ve, f=fy if p[0] == 'x' else None, mien=(a, b), ps=[q for q in ps if q == q and abs(q) < 1e5], dut=dut))
                except Exception: self.bo += 1
                cur = None; continue
            m = re.match(r'(?:circle|ellipse|arc)\s*[\[(][^\])]*[\])]|node\b|coordinate\b|\.\.|to\b|grid\b|\[[^\]]*\]|cycle|;', s)
            if m and m[0] == 'node': s = self._bo_node(s); continue
            if m and m[0] not in ('to', '..', 'grid', 'coordinate'): s = s[m.end():]; continue
            self.bo += 1; k = s.find('(', 1); s = s[k:] if k > 0 else ''; cur = None
            if m and m[0] in ('to', '..', 'grid') and s: _, s = self._mot_diem(s)
        if not ve: del self.seg[n0:]                                  # \fill: chỉ giữ đường cong biên (để so hàm)

    def _bo_node(self, s):
        while s.startswith('node'):
            i = s.find('{'); s = s[self._ngoac(s, i, '{', '}')[1]:].lstrip() if i >= 0 else ''
        return s

    def ten(self, k):
        """tên điểm trong đề -> tọa độ: ưu tiên NHÃN trên hình, sau đó tên coordinate"""
        k = k.replace('_{', '_').replace('}', '')
        if k in self.N:
            p, co = self.N[k][0]
            if co or p in self.P.values(): return p
            if k in self.P and abs(self.P[k] - p) <= 40: return self.P[k]          # [02a] nhãn dời khỏi điểm cùng tên: `at ($(H)+(-0.6,0)$){$H$}`
            g = [q for a, b, _ in self.seg for q in (a, b)] + self.cham
            q = min(g, key=lambda z: abs(z - p), default=None)
            return q if q is not None and abs(q - p) <= 16 else None
        return self.P.get(k)


def _cach(p, a, b):
    w = b - a
    if abs(w) < 1e-9: return abs(p - a)
    t = max(0, min(1, ((p - a) * w.conjugate()).real / abs(w) ** 2)); return abs(p - a - t * w)


def _cach_cung(p, c):
    ps = c['ps']; return min((_cach(p, a, b) for a, b in zip(ps, ps[1:]) if abs(b - a) < 60), default=1e9)


def quan_he(H, r, phang):
    """-> sai số pt | None (không kiểm được trên hình chiếu); KeyError nếu thiếu điểm"""
    import g0check
    t = g0check._bo_dau(r).replace('song song', 'song_song').replace('trung diem', 'trung_diem').replace('trong tam', 'trong_tam').split()
    def p(k):
        q = H.ten(k)
        if q is None: raise KeyError(k)
        return q
    def duong(P, A, B): return abs(((P - A) * (B - A).conjugate()).imag) / abs(B - A)
    if t[1] == 'thuoc': return None if t[2] in ('mp', 'tron') else duong(p(t[0]), p(t[2]), p(t[3]))
    if t[1] == 'trung_diem': return abs(p(t[0]) - (p(t[2]) + p(t[3])) / 2)
    if t[1] == 'trong_tam': Q = [p(x) for x in t[2:]]; return abs(p(t[0]) - sum(Q) / len(Q))
    if t[1] == 'chia':
        a, b = (t[4].split('/') + ['1'])[:2]; A, B = p(t[2]), p(t[3]); return abs(p(t[0]) - A - (B - A) * float(a) / float(b))
    if t[1] == 'chan':
        if t[3] == 'mp': return None
        h, P, A, B = p(t[0]), p(t[2]), p(t[3]), p(t[4]); d = duong(h, A, B)
        return max(d, abs(((h - P) * (B - A).conjugate()).real) / abs(B - A)) if phang else d
    if len(t) >= 5 and t[2] in ('vuong', 'song_song', 'bang'):
        if t[3] == 'mp' or (t[2] != 'song_song' and not phang): return None
        u, w = p(t[1]) - p(t[0]), p(t[4]) - p(t[3])
        if t[2] == 'song_song': return abs((u * w.conjugate()).imag) / max(abs(u), abs(w))
        return abs((u * w.conjugate()).real) / max(abs(u), abs(w)) if t[2] == 'vuong' else abs(abs(u) - abs(w))
    raise ValueError(r)


def _bao(ps):
    """bao lồi -> danh sách tên theo chu vi"""
    Q = sorted(ps.items(), key=lambda kv: (round(kv[1].real, 6), kv[1].imag)); cr = lambda o, a, b: ((a - o).conjugate() * (b - o)).imag
    def nua(L):
        h = []
        for k, p in L:
            while len(h) > 1 and cr(h[-2][1], h[-1][1], p) <= 1e-9: h.pop()
            h.append((k, p))
        return h[:-1]
    return [k for k, _ in nua(Q) + nua(Q[::-1])]


def khoi_loi(H, kh, khai=False):
    """cạnh khối lồi trên hình chiếu song song: viền ngoài luôn liền; cạnh tại một đỉnh nằm trong viền cùng thấy hoặc cùng khuất;
    hai cạnh cắt nhau trên giấy thì một thấy một khuất"""
    loi, dinh, E = [], kh[1], kh[2]
    P = {k: H.ten(k) for k in dinh}
    if any(v is None for v in P.values()): return ([('KIEM_SAI', 'khoi', 'hình thiếu đỉnh ' + ' '.join(k for k, v in P.items() if v is None))] if khai else []), []
    bien = _bao(P); canh = list(zip(bien, bien[1:] + bien[:1]))
    ngoai = lambda q: max(((P[b] - P[a]) * (q - P[a]).conjugate()).imag / abs(P[b] - P[a]) for a, b in canh)          # > 0: nằm ngoài viền
    if not khai and any(ngoai(H.ten(k)) > 3 for k in H.N if k not in dinh and H.ten(k) is not None): return [], []      # khối trong đề chỉ là một phần của hình
    def net(a, b):
        tt = []
        for k in range(1, 20):
            q = P[a] + (P[b] - P[a]) * k / 20; gan = [d for u, v, d in H.seg if _cach(q, u, v) < LECH]
            tt.append(None if not gan else 'dut' if all(gan) else 'lien')
        if tt.count(None) > 9: return None
        return 'lien' if tt.count('lien') >= tt.count('dut') else 'dut'
    N = {e: net(*e) for e in E}; ten = lambda e: ''.join(e)
    thieu = [ten(e) for e, n in N.items() if n is None]
    if thieu and not khai and len(thieu) > 2: return [], []
    if thieu: loi.append(('THIEU_CANH', ' '.join(thieu), 'cạnh của khối trong đề chưa vẽ'))
    vien = {frozenset(x) for x in canh}
    det = lambda v: v in bien and len(bien) > 3 and _cach(P[v], P[bien[bien.index(v) - 1]], P[bien[(bien.index(v) + 1) % len(bien)]]) < 3   # đỉnh gần như nằm trên viền: không kết luận
    for e, n in N.items():
        if frozenset(e) in vien and n == 'dut' and not any(map(det, e)): loi.append(('NET_KHUAT', ten(e), 'cạnh nằm trên viền ngoài của khối nên luôn thấy: vẽ nét liền'))
    for v in dinh:
        if v in bien or min(_cach(P[v], P[a], P[b]) for a, b in canh) < 2: continue
        k = {e: N[e] for e in E if v in e and N[e]}
        if len(set(k.values())) > 1: loi.append(('NET_KHUAT', v, 'đỉnh nằm trong viền thì mọi cạnh tại đó cùng thấy hoặc cùng khuất: ' + ', '.join(f'{ten(e)} {"đứt" if n == "dut" else "liền"}' for e, n in k.items())))
    L = [e for e in E if N[e] and frozenset(e) not in vien]
    for i, e in enumerate(L):
        for g in L[i + 1:]:
            if set(e) & set(g) or N[e] != N[g]: continue
            a, b, c, d = P[e[0]], P[e[1]], P[g[0]], P[g[1]]; w = ((b - a).conjugate() * (d - c)).imag
            if abs(w) < 1e-6: continue
            s, t = ((c - a).conjugate() * (d - c)).imag / w, ((c - a).conjugate() * (b - a)).imag / w
            if .03 < s < .97 and .03 < t < .97: loi.append(('NET_KHUAT', f'{ten(e)}, {ten(g)}', f'hai cạnh cắt nhau trên giấy mà cùng nét {"đứt" if N[e] == "dut" else "liền"}: phải một thấy (liền) một khuất (đứt)'))
    return loi, [f'{len(E)} cạnh khối']


def gan_trung(H):
    out, S = set(), [(a, b) for a, b, _ in H.seg if abs(b - a) > 25]
    ten = lambda z: next((k for k, v in H.N.items() if any(abs(p - z) < .6 for p, _ in v)), next((k for k, v in H.P.items() if abs(v - z) < .6), None))
    for i, (a, b) in enumerate(S):
        for c, d in S[i + 1:]:
            for u, v in ((a, b), (b, a)):
                for w, x in ((c, d), (d, c)):
                    if abs(u - w) > .5: continue
                    g = abs(math.degrees(cmath.phase((v - u) / (x - w)))); xa = math.sin(math.radians(g)) * min(abs(v - u), abs(x - w))
                    if g < GAN and .7 < xa < 6 and ten(u) and ten(v) and ten(x): out.add((ten(u) + ten(v), ten(u) + ten(x), round(g, 1)))
    return [('NET_GAN_TRUNG', f'{a}, {b}', f'hai nét chỉ lệch {g}°: đổi góc nhìn hoặc vị trí điểm tự do') for a, b, g in sorted(out)]


def la_bang(tex):
    """bảng số liệu / BBT / bảng xét dấu: không có hình học để kiểm"""
    return 'plot' not in tex and bool(re.search(r'rectangle', tex)) and not re.search(r'\{\$[A-Z](?:\'|_\{?\d\}?)?\$\}', tex) and len(re.findall(r'\\node', tex)) >= 6


def kiem(tex, de=None):
    """-> (lỗi [(mã, chỗ, lời)], đã kiểm [chuỗi])"""
    khai = [m.strip() for m in KIEM.findall(tex)]; loi, da = [], []
    if la_bang(tex) and not khai: return [], ['bảng']
    H = Hinh(tex); phang = 'phang' in khai; fs, qh, kh, kt = [], [], None, False
    for k in khai:
        if k == 'phang': continue
        if k.startswith('ham '):
            try: fs.append((k[4:].strip(), _ham(k[4:].strip(), RAD)))
            except Exception as e: loi.append(('KIEM_SAI', k, f'biểu thức không đọc được ({e})'))
        elif k.startswith('khong_ham'):
            if len(k) < 20: loi.append(('KIEM_SAI', k, 'thiếu lý do'))
        elif k.startswith('khoi '):
            import khoi_de
            s = k[5:].strip(); a = khoi_de._dinh(s.split('.')[0]); b = khoi_de._dinh(s.split('.')[1]) if '.' in s else []
            kt = True; kh = khoi_de.khoi(('hình chóp ' if len(a) == 1 else 'tứ diện ' if not b else 'lăng trụ ') + s)
            if not kh: loi.append(('KIEM_SAI', k, 'viết như S.ABCD, ABC.A\'B\'C\' hoặc ABCD'))
        else: qh.append((k, True))
    if de:
        import khoi_de
        kh = kh or khoi_de.khoi(de)
        qh += [(r, False) for r in khoi_de.quan_he(de, kh)[0] if r not in khai]
    # 1. đồ thị
    ve = [c for c in H.cung if c['f'] and not c['dut'] and len(c['ps']) > 5]
    if ve and not fs and not any(k.startswith('khong_ham') for k in khai):
        loi.append(('HAM_CHUA_KHAI', f'{len(ve)} đường', 'khai hàm của ĐỀ ngay trong file: `%[kiem: ham …]`, hoặc `%[kiem: khong_ham <lý do>]`'))
    dung = set()
    for c in ve if fs else []:
        a, b = c['mien']; xs = [a + (b - a) * k / 40 for k in range(1, 40)]
        d = {t: max((abs(g(x) - c['f'](x)) * abs(H.Y) if g(x) == g(x) else 1e9) for x in xs) for t, g in fs}; t = min(d, key=d.get)
        if d[t] > LECH * 1.25: loi.append(('HAM_LECH', f'miền {a:g}..{b:g}', f'đường vẽ khác mọi hàm đã khai (gần nhất `{t}`, lệch {min(d[t], 999):.1f} pt)'))
        else: dung.add(t)
    for t, _ in fs:
        if t not in dung: loi.append(('HAM_LECH', t, 'hàm đã khai nhưng không có đường nào trên hình đúng hàm này'))
    if dung: da.append('hàm ' + ', '.join(sorted(dung)))
    # 2. đường gióng
    def cung(p, c):                                                # đồ thị dốc đứng: khoảng cách nhỏ vẫn sai tung độ
        d = _cach_cung(p, c); x = p.real / abs(H.X)
        return max(d, abs(c['f'](x) * H.Y.imag - p.imag) / 2) if c['f'] and d < LECH and c['mien'][0] <= x <= c['mien'][1] else d
    duong = lambda p: min([cung(p, c) for c in H.cung if not c['to']] + [_cach(p, a, b) for a, b, dt in H.seg if not dt or min(abs(p - a), abs(p - b)) > LECH] + [abs(abs(p - c) - r) for c, r in H.tron] + [1e9])
    if H.cung:
        n = 0; D = [(a, b) for a, b, dt in H.seg if dt and abs(b - a) > 3]
        nam = {(round(p.real, 1), round(p.imag, 1)): p for a, b in D if abs((b - a).imag) < .3 for p in (a, b)}; dung_ = {(round(p.real, 1), round(p.imag, 1)) for a, b in D if abs((b - a).real) < .3 for p in (a, b)}
        for k in sorted(set(nam) & dung_):                          # góc = chỗ một nét đứt ngang gặp một nét đứt đứng
            q = nam[k]; n += 1; d = duong(q)
            if d > LECH: loi.append(('GIONG_LECH', _xy(H, q), 'góc đường gióng không nằm trên đường nào của hình' + (f' (cách {d:.1f} pt)' if d < 99 else '')))
        for a, b in D:                                             # chân trên trục mà nét hơi nghiêng: gõ lệch tọa độ
            w = b - a; g = min(abs(w.real), abs(w.imag)) / max(abs(w.real), abs(w.imag))
            if min(abs(a.real), abs(a.imag), abs(b.real), abs(b.imag)) < .3 and .01 < g < .35 and min(abs(w.real), abs(w.imag)) > LECH: loi.append(('GIONG_LECH', f'{_xy(H, a)}–{_xy(H, b)}', 'đường gióng không song song với trục'))
        for p in H.cham:
            d = min((_cach_cung(p, c) for c in H.cung if not c['to']), default=1e9)
            if LECH < d < 5 and duong(p) > LECH: loi.append(('GIONG_LECH', _xy(H, p), f'chấm cách đồ thị {d:.1f} pt'))
        if n: da.append(f'{n} điểm gióng')
    # 3. quan hệ
    n = 0; Z = [q for a, b, _ in H.seg for q in (a, b)] or [0j]
    sai = max(LECH, .01 * math.hypot(max(z.real for z in Z) - min(z.real for z in Z), max(z.imag for z in Z) - min(z.imag for z in Z)))
    for r, tay in qh:
        try: d = quan_he(H, r, phang)
        except KeyError as e:
            if tay: loi.append(('KIEM_SAI', r, f'hình không có điểm {e}'))
            continue
        except Exception: loi.append(('KIEM_SAI', r, 'không hiểu quan hệ')) if tay else None; continue
        if d is None: continue
        n += 1
        if d > sai: loi.append(('QUAN_HE_SAI', r, f'lệch {d:.1f} pt'))
    if n: da.append(f'{n} quan hệ')
    # 4. khối lồi + nét gần trùng
    if kh and not H.zien:
        l, d = khoi_loi(H, kh, kt); loi += l; da += d
    loi += gan_trung(H)
    return loi, da


def _xy(H, p): return f'({p.real / abs(H.X):.2f}; {p.imag / abs(H.Y):.2f})'


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    l, d = kiem(pathlib.Path(a[0]).read_text(encoding='utf-8'), a[a.index('--de') + 1] if '--de' in a else None)
    for x in l: print('%s %s: %s' % x)
    print('đã kiểm: ' + ('; '.join(d) or 'KHÔNG có gì để kiểm (chỉ kiểm nhãn)')); sys.exit(1 if l else 0)
