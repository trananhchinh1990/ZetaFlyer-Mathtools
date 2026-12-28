"""mau_don.py — [29a] MẪU HÌNH ĐƠN GIẢN dựng theo đề cho dung.py: trục số · sơ đồ cây · biểu đồ Ven · hình phẳng Oxy (đường tròn, elip, hypebol, đường thẳng, điểm).
Model chỉ KHAI số liệu của đề trong CFG/dung.yaml; máy bố trí, đặt nhãn, kiểm toán. Không đo pixel. Không so được từng nét với ảnh gốc -> xem QA/dung/SO_SANH_F.png.

truc_so:    tap "[-1; 3)" · "(-oo; 2]" · hợp nối bằng "U"; đầu mút bằng chữ -> vi_tri {a: 1, b: 3}; gach ngoai|trong|khong; dau ngoac|cham; so [0, {tai: 2, nhan: "$m$"}]
so_do_cay:  nhanh [{ten, p, ket, nhanh: [...]}]; goc (chữ ở gốc cây); huong phai|xuong. KIỂM: các nhánh cùng gốc có đủ p bằng số -> tổng phải bằng 1
ven:        tap [A, B] hoặc [A, B, C]; quan_he giao|roi|con; vu_tru "$\\Omega$"; so {A: 5, AB: 3, ngoai: 2} (mỗi khóa là MỘT miền rời: "A" = chỉ thuộc A);
            to [AB]; kieu soc|xam. KIỂM: tong {A: 8, tat_ca: 20} khớp các số đã khai
oxy:        diem {A: [1, 2]} · tron [{ten, tam, r}] · elip [{a, b}] · hypebol [{a, b}] · duong [{pt: "x+y-4", ten: "$d$"}] · doan [A-B] · dut [A-B] · vecto [A-B] · giong [A]
            · so_x, so_y · thuoc {A: C}. KIỂM: tọa độ khai khác tọa độ ghi trong đề, điểm không thuộc đường đã khai -> CHẶN
"""
import math, re
from fractions import Fraction

PT = 28.3465
CON_TRO = r'(?i)Oxyz|hàm\s+số|quay\s+quanh|thể\s*tích|tích\s+phân|hình\s+phẳng|không\s+gian'


def nhan_mau(d):
    """đề -> tên mẫu đơn giản | None (chỉ là GỢI Ý, không chặn đường vẽ khác)"""
    if re.search(r'biểu\s+đồ\s+Ven|\bVen\b', d): return 'ven'
    if re.search(r'(?i)sơ\s+đồ\s+(hình\s+)?cây|cây\s+xác\s+suất', d): return 'so_do_cay'
    if re.search(CON_TRO, d): return None
    if re.search(r'(?i)trục\s+số', d) and not re.search(r'(?i)đồ\s+thị', d): return 'truc_so'
    if re.search(r'(?i)đồ\s+thị|parabol|bất\s+phương\s+trình|miền\s+nghiệm', d): return None
    if re.search(r'(?i)hypebol', d) or re.search(r'(?is)elip.*tiêu\s+(điểm|cự)|tiêu\s+(điểm|cự).*elip', d): return 'oxy'
    if re.search(r'Oxy(?!z)', d) and re.search(r'(?i)đường\s+tròn|elip', d): return 'oxy'
    return None


def la_do_thi_dinh_canh(d):
    """đồ thị trong lí thuyết đồ thị (chuyên đề 11: đỉnh, cạnh, đường đi) — không phải đồ thị hàm số"""
    return bool(re.search(r'(?i)đồ\s+thị', d) and re.search(r'(?i)đỉnh', d) and re.search(r'(?i)\bcạnh|đường\s+đi|chu\s+trình', d)
                and not re.search(r'(?i)hàm\s+số|parabol|tiệm\s+cận|cực\s+trị|\\int|trục\s+(tung|hoành)|đồ\s+thị\s+của', d))


def _rong(DG, kt, f, md):
    k = kt.get(f)
    if not k: DG.qa(f, f'không có cỡ in từ docx -> rộng {md:g} cm'); return md
    return k['rong_pt'] / PT


def _gt(DG, f, t, cho=None):
    if isinstance(t, (int, float)): return float(t)
    try: return float(DG.BT.tinh(str(t).strip().strip('$').replace('^', '**').replace('{,}', '.'), dict(DG.NS, **(cho or {}))))
    except Exception: DG.die(f'{f}: `{t}` không phải số — chữ của đề thì khai vị trí để vẽ: `vi_tri: {{{str(t).strip("$ ")}: <số>}}`')


def _dolar(t):
    t = str(t); return t if '$' in t or ('\\' not in t and re.search(r'[À-ỹ ]|[A-Za-z][a-z]', t)) else f'${t}$'      # chữ thường (Đỏ, Xanh) giữ kiểu chữ đứng


def _cham(DG, V, q, ten=None, uu=None, ho=False):
    V.L.append(f'\\{"filldraw[fill=white,draw=black,line width=0.6pt]" if ho else "fill[mdb diem]"} {V.p(q)} circle (1.5pt);')
    V.can([(q[0] - 0.05, q[1]), (q[0] + 0.05, q[1])], d=0.01); V.can([(q[0], q[1] - 0.05), (q[0], q[1] + 0.05)], d=0.01); V.neo.append(q)


# ------------------------------------------------------------------ trục số
def truc_so(DG, f, v, kt, de):
    W = _rong(DG, kt, f, 7.0); cho = {k: float(x) for k, x in (v.get('vi_tri') or {}).items()}
    KH = []; tap = str(v.get('tap') or '')
    for t in re.split(r'\s*(?:∪|\\cup|\bU\b)\s*', re.sub(r'\\left|\\right|\$|\\\(|\\\)', '', tap)) if tap else []:
        m = re.fullmatch(r'\s*([\[(])\s*([^;]+?)\s*;\s*([^;]+?)\s*([\])])\s*', t)
        if not m: DG.die(f'{f}: `tap` phải dạng "[-1; 3)" (hợp nối bằng U), đang là `{t}`')
        vc = lambda s, dau: re.sub(r'\s', '', s).replace('\\infty', 'oo').replace('∞', 'oo') in dau
        a = -math.inf if vc(m[2], ('-oo',)) else _gt(DG, f, m[2], cho); b = math.inf if vc(m[3], ('+oo', 'oo')) else _gt(DG, f, m[3], cho)
        if not a < b: DG.die(f'{f}: khoảng `{t.strip()}` có đầu trái không nhỏ hơn đầu phải')
        if (a == -math.inf and m[1] == '[') or (b == math.inf and m[4] == ']'): DG.die(f'{f}: `{t.strip()}`: vô cực phải dùng ngoặc tròn')
        KH.append((a, b, m[1], m[4], m[2], m[3]))
    KH.sort(key=lambda k: k[0])
    if any(p[1] > q[0] for p, q in zip(KH, KH[1:])): DG.die(f'{f}: các khoảng trong `tap` chồng nhau')
    moc = {}
    for a, b, na, nb, ta, tb in KH:
        for x, t in ((a, ta), (b, tb)):
            if math.isfinite(x): moc[x] = _dolar(t.strip()) if re.sub(r'[-+\d.\s]|\{,\}', '', t) else DG.nhan_so(f, x)
    for s in v.get('so') or []:
        x, t = DG.muc_so(f, s, cho); moc[x] = t
    if not moc: DG.die(f'{f}: truc_so cần `tap` hoặc `so`')
    xs = sorted(moc); d = (xs[-1] - xs[0]) or 2.0; le = 0.35 * d if len(xs) < 4 else 0.2 * d; x0, x1 = xs[0] - le, xs[-1] + le
    X = lambda x: (min(max(x, x0), x1) - x0) / (x1 - x0) * (W - 0.4)
    V = DG.Ve(f, f'truc_so; {tap or "mốc " + str(len(xs))}'); V.chat = True; h = 0.13
    dau, gach = v.get('dau', 'ngoac'), v.get('gach', 'ngoai' if KH else 'khong')
    if dau not in ('ngoac', 'cham') or gach not in ('ngoai', 'trong', 'khong'): DG.die(f'{f}: dau = ngoac | cham; gach = ngoai | trong | khong')
    if KH and gach != 'khong':                                            # phần gạch: vạch chéo ngắn cắt trục (SGK gạch bỏ phần KHÔNG thuộc tập)
        trong = [(X(a), X(b)) for a, b, *_ in KH]; bien = [0.0] + [q for p in trong for q in p] + [W - 0.4]
        for a, b in (trong if gach == 'trong' else list(zip(bien[::2], bien[1::2]))):
            n = int((b - a - 0.2) / 0.14)
            for i in range(n + 1): x = a + 0.12 + i * 0.14; V.L.append(f'\\draw[mdb vach] ({x - 0.05:.3f},{-h * 0.8:.3f}) -- ({x + 0.05:.3f},{h * 0.8:.3f});')
            if b - a > 0.2: V.can([(a + 0.05, -h), (b - 0.05, -h)]); V.can([(a + 0.05, h), (b - 0.05, h)])
    V.net([(0, 0), (W, 0)], 'mdb truc'); dm = {}
    for a, b, na, nb, *_ in KH:
        for x, k in ((a, na), (b, nb)):
            if not math.isfinite(x): continue
            dm[x] = 1; q = X(x); s = 1 if k in '[(' else -1; H = 0.2
            if dau == 'cham': _cham(DG, V, (q, 0), ho=k in '()'); V.neo.clear()
            elif k in '[]': V.L.append(f'\\draw[line width=0.9pt] ({q + s * 0.09:.3f},{H}) -- ({q:.3f},{H}) -- ({q:.3f},{-H}) -- ({q + s * 0.09:.3f},{-H});')
            else: V.L.append(f'\\draw[line width=0.9pt] ({q + s * 0.09:.3f},{H}) .. controls ({q - s * 0.03:.3f},{H * 0.4:.3f}) and ({q - s * 0.03:.3f},{-H * 0.4:.3f}) .. ({q + s * 0.09:.3f},{-H});')
            V.can([(q, -H), (q, H)])
    for x in xs:
        if x not in dm: V.net([(X(x), -0.07), (X(x), 0.07)], 'mdb vach')
    for x in xs: V.nhan((X(x), -0.2 if x in dm and dau == 'ngoac' else -0.08), moc[x], ('below',), xa=(3.0, 4.5, 6.0), bat=True)
    if any(b[0] - a[1] < 0.5 / PT for a, b in zip(V.box, V.box[1:])): DG.qa(f, 'số trên trục sát nhau — xem ảnh so sánh, bớt mốc hoặc đổi `vi_tri`')
    if v.get('ten_truc'): V.nhan((W, 0), v['ten_truc'], ('below left',), xa=(4, 6))
    return V.tex()


# ------------------------------------------------------------------ sơ đồ cây
def _xs(p):
    s = re.sub(r'[$\s]|\\[,;!]', '', str(p)).replace('{,}', '.').replace(',', '.'); s = re.sub(r'\\[dt]?frac\{(\d+)\}\{(\d+)\}', r'\1/\2', s)
    if s.endswith('\\%'): s = s[:-2]; return Fraction(s) / 100 if re.fullmatch(r'\d+(\.\d+)?', s) else None
    try: return Fraction(s)
    except (ValueError, ZeroDivisionError): return None


def _bc(t, co=9.0):
    """bề rộng, cao ước lượng của chữ (cm)"""
    s = re.sub(r'\\(overline|bar|text|mathrm|frac|dfrac|tfrac)', '', str(t)); s = re.sub(r'\\[a-zA-Z]+', 'm', s); s = re.sub(r'[${}^_\\!,]', '', s)
    if '\\frac' in str(t) or '\\dfrac' in str(t): return (0.35 * len(s) + 0.3) * co / PT, 2.5 * co / PT
    return (0.56 * len(s) + 0.3) * co / PT, 1.0 * co / PT


def so_do_cay(DG, f, v, kt, de):
    W = _rong(DG, kt, f, 8.0); ngang = v.get('huong', 'phai') == 'phai'; la, tang = [], {}
    if v.get('huong', 'phai') not in ('phai', 'xuong'): DG.die(f'{f}: huong = phai | xuong')

    def duyet(ds, cap, duong):
        ps = [_xs(n['p']) if n.get('p') is not None else None for n in ds]
        if any(p is not None and not 0 <= p <= 1 for p in ps): DG.die(f'{f}: xác suất ngoài [0; 1] tại nhánh {duong or "gốc"}')
        if ds and all(p is not None for p in ps) and not v.get('khong_du') and abs(sum(ps) - 1) > Fraction(1, 1000):
            DG.die(f'{f}: tổng xác suất các nhánh từ {duong or "gốc"} bằng {float(sum(ps)):g}, phải bằng 1 (đọc lại đề; đề chỉ vẽ một phần nhánh -> `khong_du: true`)')
        for n in ds:
            if not isinstance(n, dict) or 'ten' not in n: DG.die(f'{f}: mỗi nhánh là {{ten: …, p: …, nhanh: […]}}')
            n['_t'] = _dolar(n['ten']); tang[cap] = max(tang.get(cap, 0), _bc(n['_t'])[0 if ngang else 1])
            c = n.get('nhanh') or []; duyet(c, cap + 1, (duong + ' → ' if duong else '') + str(n['ten']))
            if c: n['_y'] = (c[0]['_y'] + c[-1]['_y']) / 2
            else: n['_y'] = float(len(la)); la.append(n)
    ds = v.get('nhanh') or DG.die(f'{f}: so_do_cay cần `nhanh`'); duyet(ds, 1, ''); cap = max(tang)
    ket = max([_bc(_dolar(n['ket']))[0] for n in la if n.get('ket')] or [0]); goc = _dolar(v['goc']) if v.get('goc') else ''
    co_p = '_' if any('p' in n for n in ds) else ''; ps_cao = 'frac' in str(v.get('nhanh'))
    if ngang: ngan = max(1.7 if co_p else 1.1, (W - sum(tang.values()) - (ket + 0.3 if ket else 0) - (_bc(goc)[0] if goc else 0)) / cap); buoc = 1.5 if ps_cao else 0.95
    else: ngan = 1.7 if ps_cao else 1.4; buoc = max(1.3, max(_bc(n['_t'])[0] for n in la) + 0.5, (ket + 0.3) if ket else 0, W / max(len(la), 1) * 0.9)
    V = DG.Ve(f, f'so_do_cay; {len(la)} nhánh cuối'); V.chat = True; r0 = (_bc(goc)[0 if ngang else 1] if goc else 0); vt = [r0]
    for c in range(1, cap + 1): vt.append(vt[-1] + ngan + tang[c])
    q = (lambda s, y: (s, -y * buoc)) if ngang else (lambda s, y: (y * buoc, -s))
    y0 = (ds[0]['_y'] + ds[-1]['_y']) / 2; nh, xs_ = [], []

    def chu(c, t): w, h = _bc(t); V.box.append((c[0] - w / 2, c[0] + w / 2, c[1] - h / 2, c[1] + h / 2)); V.N.append(f'\\node[inner sep=0pt] at {V.p(c)} {{{t}}};')
    if goc: chu(q(r0 / 2, y0), goc)
    else: V.L.append(f'\\fill[mdb diem] {V.p(q(0, y0))} circle (1.5pt);')

    def ve(ds, cap_, s, y):
        for n in ds:
            w = _bc(n['_t'])[0 if ngang else 1]; dau = vt[cap_] - tang[cap_]; a, b = q(s + (0.12 if s > 0 or goc else 0.0), y), q(dau - 0.1, n['_y'])
            V.net([a, b], 'mdb canh'); chu(q(dau + w / 2, n['_y']), n['_t'])
            if n.get('p') is not None: xs_.append((a, b, _dolar(n['p'])))
            if n.get('ket') and not n.get('nhanh'):
                k = _dolar(n['ket']); kw, kh = _bc(k); chu(q(vt[cap_] + 0.3 + kw / 2, n['_y']) if ngang else q(vt[cap_] + 0.2 + kh / 2, n['_y']), k)
            ve(n.get('nhanh') or [], cap_ + 1, dau + w, n['_y'])
    ve(ds, 1, r0, y0)
    for a, b, t in xs_:                                                   # xác suất: sát giữa nhánh, phía ngoài (không rơi vào góc giữa hai nhánh)
        m = (a[0] + (b[0] - a[0]) * 0.55, a[1] + (b[1] - a[1]) * 0.55); w, h = _bc(t)
        if ngang: uu = ('above left', 'above', 'above right') if b[1] >= a[1] - 1e-6 else ('below left', 'below', 'below right')
        else: uu = ('left', 'above left', 'below left') if b[0] < a[0] - 1e-6 else ('right', 'above right', 'below right')
        kq = []
        for u in uu:
            for xa in (1.5, 3, 4.5, 6.5, 9, 12):
                dx, dy = {'above': (0, 1), 'below': (0, -1), 'left': (-1, 0), 'right': (1, 0), 'above left': (-.5, 1), 'above right': (.5, 1), 'below left': (-.5, -1), 'below right': (.5, -1)}[u]
                c = (m[0] + dx * (w / 2 + (xa / PT if dy == 0 else 0)), m[1] + dy * (h / 2 + xa / PT)); bx = (c[0] - w / 2, c[0] + w / 2, c[1] - h / 2, c[1] + h / 2); ho = V.xa_khac(bx, '') - (1.6 / PT if dy < 0 else 0)      # dưới nhánh: dấu phẩy, đuôi chữ nhô lên nét
                kq.append((ho < 4.6 / PT, math.hypot(c[0] - m[0], c[1] - m[1]) if ho >= 4.6 / PT else -ho, c, bx))
        k = min(kq, key=lambda z: z[:2])
        if k[0]: DG.qa(f, f'xác suất {t} sát nét/nhãn khác — xem ảnh so sánh')
        V.box.append(k[3]); V.N.append(f'\\node[inner sep=0pt] at {V.p(k[2])} {{{t}}};')
    return V.tex()


# ------------------------------------------------------------------ biểu đồ Ven
def ven(DG, f, v, kt, de):
    T = [str(t).strip('$ ') for t in v.get('tap') or []]; n = len(T); qh = v.get('quan_he', 'giao'); W = _rong(DG, kt, f, 6.0)
    if n not in (1, 2, 3) or len(set(T)) != n: DG.die(f'{f}: ven cần `tap` gồm 1–3 tên khác nhau')
    if qh not in ('giao', 'roi', 'con') or (qh != 'giao' and n != 2): DG.die(f'{f}: quan_he = giao | roi | con (roi, con: đúng 2 tập; con = tập đầu nằm trong tập sau)')
    R = 1.0; C = {1: [(0, 0, R)], 2: {'giao': [(-0.6, 0, R), (0.6, 0, R)], 'roi': [(-1.2, 0, R), (1.2, 0, R)], 'con': [(0.25, -0.1, 0.5), (0, 0, 1.15)]}[qh], 3: [(-0.6, 0.35, R), (0.6, 0.35, R), (0, -0.69, R)]}[n]
    vt = v.get('vu_tru'); le = 0.45 if vt else 0.0
    bx = [min(c[0] - c[2] for c in C) - le, max(c[0] + c[2] for c in C) + le, min(c[1] - c[2] for c in C) - le, max(c[1] + c[2] for c in C) + le + (0.25 if vt else 0)]
    k = min(1.9, max(0.9, W / (bx[1] - bx[0]))); C = [(a * k, b * k, r * k) for a, b, r in C]; bx = [z * k for z in bx]

    def khoa(s):
        s = str(s).replace('$', ''); 
        if s == 'ngoai': return frozenset()
        ra = [t for t in sorted(T, key=len, reverse=True) if t in s]; con = s
        for t in ra: con = con.replace(t, '', 1)
        if re.sub(r'[\s&∩]|\\cap', '', con) or not ra: DG.die(f'{f}: miền `{s}` không ghép từ tên tập {T} (hoặc `ngoai`)')
        return frozenset(T.index(t) for t in ra)
    co = lambda K: not ((qh == 'roi' and len(K) == 2) or (qh == 'con' and K == frozenset([0])))
    so = {khoa(a): b for a, b in (v.get('so') or {}).items()}; to = [khoa(a) for a in v.get('to') or []]
    for K in list(so) + to:
        if not co(K): DG.die(f'{f}: miền {"".join(T[i] for i in sorted(K))} rỗng khi quan_he = {qh}')
    if (frozenset() in so or frozenset() in to) and not vt: DG.die(f'{f}: có miền `ngoai` thì phải khai `vu_tru`')
    for ten, tg in (v.get('tong') or {}).items():                         # kiểm số phần tử
        i = None if ten == 'tat_ca' else T.index(ten) if ten in T else DG.die(f'{f}: tong: không có tập {ten}')
        kh = [K for m in range(2 ** n) for K in [frozenset(j for j in range(n) if m >> j & 1)] if co(K) and (i is None or i in K) and (K or vt)]
        if any(K not in so for K in kh): DG.die(f'{f}: tong {ten}: chưa khai đủ số của các miền')
        s = sum(Fraction(str(so[K]).strip('$').replace('{,}', '.')) for K in kh)
        if s != Fraction(str(tg)): DG.die(f'{f}: tổng số phần tử {ten} = {float(s):g}, đề cho {tg}')
        print(f'  {ten}: {float(s):g} phần tử — KHỚP đề')
    V = DG.Ve(f, f'ven; {n} tập, {qh}'); V.chat = True; vong = lambda c: f'({c[0]:.3f},{c[1]:.3f}) circle ({c[2]:.3f})'; khung = f'({bx[0] - .05:.3f},{bx[2] - .05:.3f}) rectangle ({bx[1] + .05:.3f},{bx[3] + .05:.3f})'
    kieu = v.get('kieu', 'soc')
    if kieu not in ('soc', 'xam'): DG.die(f'{f}: kieu = soc | xam')
    for K in to:                                                          # một miền = cắt trong các tập thuộc K, cắt ngoài các tập còn lại
        mo = ''.join(f'\\begin{{scope}}\\clip {vong(C[i])};' if i in K else f'\\begin{{scope}}[even odd rule]\\clip {khung} {vong(C[i])};' for i in range(n))
        V.B.append(f'{mo}\\fill[mdb {kieu}] ({bx[0]:.3f},{bx[2]:.3f}) rectangle ({bx[1]:.3f},{bx[3]:.3f});' + '\\end{scope}' * n)
    if vt: V.net([(bx[0], bx[2]), (bx[1], bx[2]), (bx[1], bx[3]), (bx[0], bx[3]), (bx[0], bx[2])], 'mdb canh')
    for c in C: V.L.append(f'\\draw[mdb canh] {vong(c)};'); V.can([(c[0] + c[2] * math.cos(t / 60 * math.pi), c[1] + c[2] * math.sin(t / 60 * math.pi)) for t in range(121)])
    thuoc = lambda x, y: frozenset(i for i, c in enumerate(C) if math.hypot(x - c[0], y - c[1]) < c[2])
    def tam(K, tranh=()):                                                 # điểm thoáng nhất của miền K
        best = (-1, None)
        for i in range(60):
            for j in range(60):
                x, y = bx[0] + (i + .5) / 60 * (bx[1] - bx[0]), bx[2] + (j + .5) / 60 * (bx[3] - bx[2])
                if thuoc(x, y) != K: continue
                d = min([abs(math.hypot(x - c[0], y - c[1]) - c[2]) for c in C] + ([x - bx[0], bx[1] - x, y - bx[2], bx[3] - y] if vt else []) + [math.hypot(x - a, y - b) - .15 for a, b in tranh])
                if d > best[0]: best = (d, (x, y))
        return best[1]
    trong_to = lambda K: K in to; da = []
    def ghi(q, t, K): V.N.append(f'\\node[{"fill=white,inner sep=2.5pt" if trong_to(K) else "inner sep=0pt"}] at {V.p(q)} {{{t}}};'); w, h = _bc(t); V.box.append((q[0] - w / 2, q[0] + w / 2, q[1] - h / 2, q[1] + h / 2)); da.append(q)
    for K, s in so.items(): ghi(tam(K), _dolar(s), K)
    for i, c in enumerate(C):                                             # tên tập: ngoài đường tròn, phía xa tâm chung (tập con: trong đường tròn)
        if qh == 'con' or (n == 1): K = thuoc(c[0], c[1] if i == 0 else c[1] + c[2] * 0.85); ghi(tam(frozenset([0, 1]) if qh == 'con' and i == 0 else frozenset([i]), da), f'${T[i]}$', K); continue
        g = {2: (125, 55), 3: (125, 55, -90)}[n][i]; t = math.radians(g); q = (c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t))
        if n == 3 and i == 2: t = math.radians(-35); q = (c[0] + c[2] * math.cos(t), c[1] + c[2] * math.sin(t))
        V.nhan(q, f'${T[i]}$', ('above left', 'above') if g > 90 else ('above right', 'above') if g > 0 else ('below right', 'right'), xa=(3.0, 4.5, 6.0), nen_trang=frozenset() in to)
    if vt: V.nhan((bx[0], bx[3]), _dolar(vt), ('below right',), xa=(4, 5.5), nen_trang=frozenset() in to)
    return V.tex()


# ------------------------------------------------------------------ hình phẳng Oxy
def toa_do_de(d):
    """tọa độ ghi trong đề: {A: (x, y)} — chỉ bộ hai SỐ"""
    ra = {}
    for m in re.finditer(r"([A-Z](?:_\{?\d\}?|')?)\s*(?:\\left)?\(\s*([^;()]{1,16}?)\s*(?:\\right)?;\s*([^;()]{1,16}?)\s*(?:\\right)?\)", re.sub(r'\\\(|\\\)|\\[,!]|\$', ' ', d)):
        try: ra.setdefault(re.sub(r'[{}]', '', m[1]), []).append(tuple(float(_xs(z) if _xs(z) is not None else 1 / 0) for z in (m[2], m[3])))
        except ZeroDivisionError: pass
    return ra


def oxy(DG, f, v, kt, de):
    D, W = {}, _rong(DG, kt, f, 6.5); gt = lambda t: _gt(DG, f, t); dd = toa_do_de((de.get(f) or (0, 0, ''))[2])
    for t, c in (v.get('diem') or {}).items():
        t = str(t).strip('$'); D[t] = (gt(c[0]), gt(c[1])); g = dd.get(re.sub(r'[{}]', '', t))
        if g and not any(math.dist(D[t], z) < 1e-6 for z in g): DG.die(f'{f}: điểm {t} khai ({D[t][0]:g}; {D[t][1]:g}) nhưng đề ghi ({g[0][0]:g}; {g[0][1]:g})')
    tam = lambda t: D[t] if isinstance(t, str) and t in D else (gt(t[0]), gt(t[1])) if isinstance(t, (list, tuple)) else DG.die(f'{f}: tâm `{t}` chưa khai trong `diem`')
    duong = {}; cong = []                                                 # tên -> hàm sai số F(x, y); cong: (kiểu, dữ liệu, nhãn)
    for i, c in enumerate(v.get('tron') or []):
        q, r = tam(c['tam']), gt(c['r']); r > 0 or DG.die(f'{f}: bán kính phải dương'); duong[str(c.get('ten') or f'tron{i + 1}').strip('$')] = lambda x, y, q=q, r=r: math.hypot(x - q[0], y - q[1]) - r
        cong.append(('kin', [(q[0] + r * math.cos(t / 90 * math.pi), q[1] + r * math.sin(t / 90 * math.pi)) for t in range(181)], c.get('ten'), f'{{Q}} circle ({{r}})', q, r))
    for i, c in enumerate(v.get('elip') or []):
        a, b = gt(c['a']), gt(c['b']); duong[str(c.get('ten') or f'elip{i + 1}').strip('$')] = lambda x, y, a=a, b=b: (x / a) ** 2 + (y / b) ** 2 - 1
        cong.append(('kin', [(a * math.cos(t / 90 * math.pi), b * math.sin(t / 90 * math.pi)) for t in range(181)], c.get('ten')))
    for c in v.get('hypebol') or []: a, b = gt(c['a']), gt(c['b']); duong[str(c.get('ten') or 'hypebol1').strip('$')] = lambda x, y, a=a, b=b: (x / a) ** 2 - (y / b) ** 2 - 1
    thg = []
    for i, c in enumerate(v.get('duong') or []):
        c = {'pt': c} if isinstance(c, str) else c; s = str(c['pt']).strip('$'); s = f'({s.split("=")[0]})-({s.split("=")[1]})' if '=' in s else s
        s = re.sub(r'(\d)\s*(?=[xy(])', r'\1*', s).replace('^', '**')
        try: F = lambda x, y, k=DG.BT.bien_dich(s): float(DG.BT.chay(k, dict(DG.NS, x=x, y=y))); C0 = F(0., 0.); A, B = F(1., 0.) - C0, F(0., 1.) - C0
        except Exception as e: DG.die(f'{f}: phương trình đường thẳng `{c["pt"]}` không đọc được ({e})')
        if abs(A) + abs(B) < 1e-12 or abs(F(2., 3.) - 2 * A - 3 * B - C0) > 1e-9: DG.die(f'{f}: `{c["pt"]}` không phải phương trình đường thẳng')
        duong[str(c.get('ten') or f'duong{i + 1}').strip('$')] = lambda x, y, A=A, B=B, C0=C0: (A * x + B * y + C0) / math.hypot(A, B); thg.append((A, B, C0, c.get('ten'), c.get('kieu', 'canh')))
    for t, ds in (v.get('thuoc') or {}).items():
        for k in [ds] if isinstance(ds, str) else ds:
            k = k.strip('$'); (t in D and k in duong) or DG.die(f'{f}: thuoc {t}: {k} — tên chưa khai (có: {", ".join(duong)})')
            if abs(duong[k](*D[t])) > 1e-6: DG.die(f'{f}: điểm {t} ({D[t][0]:g}; {D[t][1]:g}) KHÔNG thuộc {k}')
    sx, sy = [DG.muc_so(f, s) for s in v.get('so_x') or []], [DG.muc_so(f, s) for s in v.get('so_y') or []]
    P = [p for c in cong for p in c[1]] + list(D.values()) + [(x, 0) for x, _ in sx] + [(0, y) for y, _ in sy] + [(0, 0)]
    for c in v.get('hypebol') or []: a, b = gt(c['a']), gt(c['b']); P += [(2.1 * a, 1.85 * b), (-2.1 * a, -1.85 * b)]
    if not cong and not D and not v.get('hypebol') and not thg: DG.die(f'{f}: oxy chưa khai gì để vẽ')
    for A, B, C0, *_ in thg: P += ([(-C0 / A, 0)] if A else []) + ([(0, -C0 / B)] if B else [])
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); e = 0.13 * max(x1 - x0, y1 - y0, 1e-9)
    x0, x1, y0, y1 = x0 - e, x1 + 1.3 * e, y0 - e, y1 + 1.3 * e
    if v.get('khung'): x0, x1 = map(gt, v['khung']['x']); y0, y1 = map(gt, v['khung']['y'])
    k = kt.get(f); U = min(W / (x1 - x0), (k['cao_pt'] / PT if k else 9.0) / (y1 - y0)); T = lambda q: (q[0] * U, q[1] * U)   # hai trục CÙNG đơn vị: đường tròn phải tròn
    V = DG.Ve(f, f'oxy; đơn vị {U:.3f} cm'); V.chat = True; V.co = 9.0
    V.net([T((x0, 0)), T((x1, 0))], 'mdb truc'); V.net([T((0, y0)), T((0, y1))], 'mdb truc'); nhd = []
    for c in cong:
        pts = [T(p) for p in c[1]]; V.can(pts, the=c[2])
        V.L.append(f'\\draw[mdb dothi] {V.p(T(c[4]))} circle ({c[5] * U:.3f});' if len(c) > 3 else f'\\draw[mdb dothi] (0,0) ellipse ({pts[0][0]:.3f} and {pts[45][1]:.3f});')
        if c[2]: nhd.append((c[2], pts))
    for c in v.get('hypebol') or []:
        a, b = gt(c['a']), gt(c['b']); tm = math.acosh(max(1.05, min(max(abs(x0), abs(x1)) / a, math.hypot(1, max(abs(y0), abs(y1)) / b))))
        for s in (1, -1): pts = [T((s * a * math.cosh(t / 40 * tm), b * math.sinh(t / 40 * tm))) for t in range(-40, 41)]; pts = [p for p in pts if x0 * U <= p[0] <= x1 * U and y0 * U <= p[1] <= y1 * U]; V.net(pts, 'mdb dothi', the=c.get('ten'))
        if c.get('ten'): nhd.append((c['ten'], pts))
        if c.get('tiem_can'): thg += [(b, -a, 0, None, 'phu'), (b, a, 0, None, 'phu')]
    for A, B, C0, ten, kieu in thg:
        g = [(x, -(A * x + C0) / B) for x in (x0, x1)] if abs(B) > 1e-12 else []; g += [(-(B * y + C0) / A, y) for y in (y0, y1)] if abs(A) > 1e-12 else []
        g = sorted({(round(x, 9), round(y, 9)) for x, y in g if x0 - 1e-9 <= x <= x1 + 1e-9 and y0 - 1e-9 <= y <= y1 + 1e-9})
        if len(g) < 2: DG.die(f'{f}: đường thẳng {ten or ""} nằm ngoài khung vẽ — nới `khung`')
        V.net([T(g[0]), T(g[-1])], f'mdb {kieu}', the=ten)
        if ten: nhd.append((ten, [T((g[0][0] + (g[-1][0] - g[0][0]) * t / 40, g[0][1] + (g[-1][1] - g[0][1]) * t / 40)) for t in range(41)]))
    for khoa, kieu in (('doan', 'mdb canh'), ('dut', 'mdb phu'), ('vecto', 'mdb canh,-Stealth')):
        for s in v.get(khoa) or []:
            ab = [x.strip() for x in str(s).split('-')]
            if len(ab) != 2 or any(x not in D and x != 'O' for x in ab): DG.die(f'{f}: {khoa} `{s}` phải là hai điểm đã khai, dạng A-B')
            V.net([T(D.get(x, (0, 0))) for x in ab], kieu)
    for t in v.get('giong') or []:
        q = D.get(t) or DG.die(f'{f}: giong {t}: chưa khai điểm')
        if abs(q[1]) > 1e-9 and abs(q[0]) > 1e-9: V.net([T((q[0], 0)), T(q)], 'mdb phu'); V.net([T((0, q[1])), T(q)], 'mdb phu')
    if v.get('cham') is not False:
        for t, q in D.items(): _cham(DG, V, T(q))
    HG = ('above right', 'above left', 'below right', 'below left', 'above', 'below', 'right', 'left')
    for t, q in D.items():
        if t != 'O' or math.hypot(*q) > 1e-9: V.nhan(T(q), f'${t}$', HG)
    tr = v.get('truc', ['$x$', '$y$'])
    if tr[0]: V.nhan(T((x1, 0)), tr[0], ('below left', 'above left'), xa=(3.5, 6))
    if tr[1]: V.nhan(T((0, y1)), tr[1], ('below left', 'below right'), xa=(3.5, 6))
    if v.get('goc', '$O$'): V.nhan((0, 0), v.get('goc', '$O$'), ('below left', 'below right', 'above left', 'above right'))
    for x, t in sx: V.net([T((x, 0)), (x * U, 0.06)], 'mdb vach', can=False) if not any(math.dist((x, 0), q) < 1e-9 for q in D.values()) else None; V.nhan(T((x, 0)), t, ('below', 'below right', 'below left', 'above', 'above right', 'above left'))
    for y, t in sy: V.net([T((0, y)), (0.06, y * U)], 'mdb vach', can=False) if not any(math.dist((0, y), q) < 1e-9 for q in D.values()) else None; V.nhan(T((0, y)), t, ('left', 'above left', 'below left', 'right', 'above right', 'below right'))
    for ten, pts in nhd:                                                  # tên đường: chỗ thoáng nhất dọc đường, ngoài các đường khác
        best = None
        for q in pts[2:-2:3]:
            for u in HG:
                kh, c, b = V.thu(q, ten, (u,), 9.0, (4.0,))
                if kh < 3 / PT or not (x0 * U < b[0] and b[1] < x1 * U and y0 * U < b[2] and b[3] < y1 * U): continue
                s = min(V.xa_khac(b, ten), 0.8) + 0.15 * (kh >= 3.2 / PT)
                if best is None or s > best[0]: best = (s, q, u)
        if best: V.nhan(best[1], ten, (best[2],), xa=(4.0,))
        else: DG.qa(f, f'không còn chỗ ghi tên đường {ten}')
    return V.tex()


BANG = {'truc_so': truc_so, 'so_do_cay': so_do_cay, 'ven': ven, 'oxy': oxy}
KHUNG = {
 'truc_so': '''mau_hinh: truc_so        # trục số biểu diễn tập hợp (cú pháp đủ: đầu tools/mau_don.py)
  tap: "…"                 # tập của HÌNH GỐC: "[-1; 3)", "(-oo; 2]", hợp: "(-oo; 1) U [4; +oo)"; chỉ có mốc thì bỏ dòng này, dùng `so`
  # vi_tri: {a: 1, b: 3}   # đầu mút bằng chữ: chỗ đặt để vẽ (đúng thứ tự đề)
  gach: ngoai              # phần có vạch chéo trên gốc: ngoai (bỏ phần không thuộc tập) | trong | khong
  dau: ngoac               # đầu mút trên gốc: ngoac | cham (chấm đặc = lấy, chấm rỗng = không lấy)
  # so: [0]                # mốc khác có ghi số; mốc chữ: {tai: 2, nhan: "$m$"}''',
 'so_do_cay': '''mau_hinh: so_do_cay      # sơ đồ hình cây (cú pháp đủ: đầu tools/mau_don.py). Máy kiểm tổng xác suất các nhánh cùng gốc = 1
  nhanh:                   # chép như hình gốc, từ trên xuống
    - {ten: "$…$", p: "…", nhanh: [{ten: "$…$", p: "…"}, {ten: "$…$", p: "…"}]}
    - {ten: "$…$", p: "…", nhanh: [{ten: "$…$", p: "…"}, {ten: "$…$", p: "…"}]}
  # ket: ghi thêm ở nhánh cuối nếu gốc có, vd. ket: "$AB$"
  huong: phai              # phai (cây mọc sang phải) | xuong''',
 'ven': '''mau_hinh: ven            # biểu đồ Ven (cú pháp đủ: đầu tools/mau_don.py)
  tap: ["…", "…"]          # tên tập như gốc: [A, B] hoặc [A, B, C]
  quan_he: giao            # giao | roi | con (tập đầu nằm trong tập sau)
  # vu_tru: "$\\\\Omega$"    # gốc có khung chữ nhật bao ngoài: tên ghi trên khung
  # so: {A: 5, AB: 3, B: 7, ngoai: 2}   # số ghi trong từng MIỀN RỜI: "A" = chỉ thuộc A
  # tong: {A: 8, tat_ca: 17}            # số của đề để máy kiểm
  to: []                   # miền gốc tô/gạch: [AB], [A], [ngoai]…
  kieu: soc                # soc | xam''',
 'oxy': '''mau_hinh: oxy            # đường tròn, elip, hypebol, đường thẳng, điểm trong Oxy (cú pháp đủ: đầu tools/mau_don.py). Số liệu theo ĐỀ, không đo ảnh
  diem: {I: […, …]}        # điểm có tên trên gốc, tọa độ theo đề
  tron: [{ten: "$(C)$", tam: I, r: …}]   # không có -> xóa dòng
  # elip: [{ten: "$(E)$", a: 5, b: 3}]   / hypebol: [{ten: "$(H)$", a: 4, b: 3, tiem_can: true}]
  # duong: [{ten: "$d$", pt: "x + y - 4 = 0"}]
  # doan: [I-A] / dut: [I-A] / vecto: [O-A] / giong: [A]
  # thuoc: {A: "$(C)$"}    # quan hệ của đề, máy kiểm
  so_x: []                 # số ghi trên Ox; so_y: số trên Oy''',
}


def ve(DG, pkg, f, v, kt, de):
    return BANG[v['mau_hinh']](DG, f, dict(v), kt, de)
