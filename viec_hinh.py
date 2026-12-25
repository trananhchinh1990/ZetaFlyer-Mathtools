#!/usr/bin/env python3
r"""viec_hinh.py — [25a] HÌNH PHẲNG: MÁY đọc ảnh + đề, tự viết khai báo, tự sửa, tự kiểm. Model chỉ trả lời vài dòng ngắn cho hình máy còn nghi.

    python3 tools/dung.py lam GOI --cfg CFG [FIG001,…]
Chạy đi chạy lại ĐÚNG MỘT lệnh này tới khi in "XONG". Mỗi lượt máy tự: nạp CFG/TRA_LOI.txt (nếu có) → đọc ảnh các hình chưa khai → dựng TikZ hình đã chắc →
viết việc còn lại ra QA/nhap/VIEC_01.txt + VIEC_01.png … Model đọc cặp tệp đó, viết mỗi hình MỘT dòng vào CFG/TRA_LOI.txt rồi chạy lại.
Bước rời (khi cần): `viec_hinh.py nhap GOI --cfg CFG [FIG…]` · `viec_hinh.py nap GOI --cfg CFG TEP.txt` · `viec_hinh.py the` (in thẻ trả lời).

Model không chạy được lệnh (ChatGPT, DeepSeek trên web): gửi nguyên VIEC_01.txt + VIEC_01.png, chép nguyên câu trả lời vào CFG/TRA_LOI.txt (thừa văn xuôi, dấu ``` cũng được).
Model không xem được ảnh: thêm `--khong_anh` (đề dài hơn, điểm và chữ tả bằng lời), chỉ gửi VIEC_01.txt. Thử trên 23 hình: tên điểm đúng 16 hình -> người dùng phải duyệt kỹ.
NGƯỜI DÙNG duyệt hình như thường lệ. Hình máy không đọc nổi sau 2 vòng: khai tay theo mẫu `phang` (cú pháp: `python3 tools/phang.py tra <từ khóa>`).
"""
import sys, os, re, json, pathlib, subprocess, math, contextlib, io, copy, unicodedata
from concurrent.futures import ThreadPoolExecutor
H_ = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H_))
MOI_TO = 6                                                               # hình mỗi tờ
THE = """BẠN KIỂM HÌNH HỌC PHẲNG. Máy đã đọc ảnh và dựng xong từng hình; ảnh kèm theo là hình GỐC, chữ XANH DƯƠNG = tên máy đặt cho điểm, nét XANH LÁ = nét máy sẽ vẽ (nét gốc chưa phủ xanh lá = thiếu -> `net`; xanh lá mà gốc không có = thừa -> `bo`), số ĐỎ = ký hiệu máy chưa hiểu.
Với MỖI hình: so tên XANH với chữ in của gốc (và với đề), trả lời câu `hỏi`. KHÔNG giải thích, KHÔNG đo tọa độ. Mỗi hình đúng MỘT dòng:
  FIG012: OK                          tên xanh đúng hết, ký hiệu đỏ không cần vẽ
  FIG012: OK; vach AM=MB              có chữ OK = mọi chỗ còn lại đúng rồi. KHÔNG có OK thì máy còn hỏi tiếp chỗ chưa trả lời
  FIG012: R>P, _1>K, _2>x             đổi tên: máy>đúng (máy ghi R, đúng là P; điểm _1 là K; cạnh _2 ghi chữ x); `R>` = xóa tên R
Cần thêm thì nối bằng dấu ; (chỉ dùng TÊN ĐÚNG sau khi đổi):
  vach AM=MB | vach2 AN=NC            vạch đánh dấu đoạn bằng nhau (1, 2, 3 vạch)
  goc BAM=MAC | goc2 ABC              cung đánh dấu góc (1, 2 cung), đỉnh ở giữa
  vuong ABC | bo_vuong ABC            thêm / bỏ ô vuông góc vuông đỉnh B
  chu "30°" tai 2 | canh AB="6 cm"    chữ rời ở chỗ số đỏ 2 | chữ ghi cạnh đoạn AB
  to ABCD | net AB | dut AB | bo AB, CD   tô miền | thêm nét liền / nét đứt | bỏ nét
  ep AB vuong CD                      đề CHO điều này nhưng gốc vẽ lệch -> vẽ đúng theo đề (vuong, //, AB = AC, A B C thang_hang, A B C D cung_tron, M trung_diem AB)
  diem K = giao AM CD                 thêm điểm / dựng lại điểm (giao, trung_diem AB, hinh_chieu A BC, giao AB (O) khac A)
  huy                                 (đứng đầu) bỏ các lệnh vạch/goc/net/ep… của vòng trước, tên đã đổi vẫn giữ. Không ghi `huy` thì vòng sau CỘNG THÊM
Câu "đề có (nhưng hình lệch)" mà KHÔNG phải của hình này: bỏ qua, không cần ghi.
VÍ DỤ:  FIG031: R>P, _1>K; vach AM=MB; vuong AHC; OK"""


def doc_goi(pkg): return (pkg / 'main.tex').read_text(encoding='utf-8')


def mot(pkg, cfg, f, ra, viec=None):
    """(chạy trong tiến trình riêng) một hình -> ra: JSON"""
    import dung as DG, nhap, phang
    os.environ['MATHDB_CFG'] = str(cfg.resolve()); viec = viec or {}; de = nhap.de_gan(doc_goi(pkg), f); im = DG.anh(DG.goc_png(pkg, f)); kt = {}
    try: kt = DG.kich_thuoc(pkg, cfg)
    except (SystemExit, Exception): pass
    r = dict(fig=f, tt='loi', loi='', nghi=[], viec=viec)
    try: v, nghi, H = nhap.viet(im, de, viec.get('doi'))
    except ValueError as e: r['loi'] = str(e); ra.write_text(json.dumps(r, ensure_ascii=False), encoding='utf-8'); return
    goc0 = []
    dung_duoc = []
    for k, x in viec.get('them') or []:                                  # lệnh hỏng: báo, không giữ cho vòng sau
        if k == 'ep': dung_duoc.append([k, x]); continue
        q = them_lenh(v, k, x, H); goc0 += q
        if not q: dung_duoc.append([k, x])
    r['viec'] = dict(viec, them=dung_duoc)
    ve = lambda w: phang._ve(DG, pkg, f, w, kt, {f: ('', '', nhap.phang_chu(de))}, {}); 
    giu = {x.split('=')[0].strip() for k, x in viec.get('them') or [] if k == 'diem'}; v['dung'] = xoay_vong(v['dung'], giu, H) if giu else v['dung']
    for t in giu: H.goc.setdefault(t, '')
    try: v, kq, loi = nhap.tu_sua(ve, v, nghi, H=H, giu=giu)
    except phang.Loi as e: kq, loi = None, str(e)
    r.update(v={k: x for k, x in v.items() if x not in ([], {}, None)}, loi=loi, nghi=list(dict.fromkeys(nghi)), nguon=H.nguon, P={t: x for t, x in H.goc.items() if x}, ten={**H.ten_goc, **{t: t for t in giu}}, mo=H.mo, thieu=H.thieu, de=nhap.phang_chu(de), cum=[(round(x), round(y)) for x, y, _ in H.cum], doan=[nhap.doc_thu(H, x, y) for x, y, _ in H.cum], gan={t: nhap.doc_thu(H, *map(float, x.split()), 46) for t, x in H.goc.items() if x and (re.fullmatch(r'_\d+', t) or H.tin.get(t, 0) < -0.1)}, ta={t: ta_diem(H, t) for t in H.goc}, loi_lenh=goc0)
    if kq is not None:
        r['tt'] = 'dat'; v, _, cum, ng2 = nhap.don(ve, v, H, DG); r['nghi'] += ng2
        if cum is not None:
            c0 = r['cum']; r['cum'] = [(round(x), round(y)) for x, y, _ in cum]; r['doan'] = [nhap.doc_thu(H, x, y) for x, y, _ in cum]
            dai = [c for c in cum if c[2] > 0.09 * DG.CUOI[2].cheo]
            if dai: r['nghi'].append('gốc còn nét chưa vẽ gần ' + ', '.join(f'{x:.0f} {y:.0f}' for x, y, _ in dai[:4]) + ' (số đỏ)')
        sy = im.shape[0] / DG.CUOI[2].H; r['net_ve'] = [[[round(float(c.real)), round(-float(c.imag) * sy)] for c in phang.mau_net(n)[::1 if n[0] in 'dkm' else 4][:: (max(1, len(phang.mau_net(n)) - 1) if n[0] in 'dkm' else 1)]] + ([1] if n[3] else []) for n in DG.CUOI[0]]      # nét máy sẽ vẽ, để vẽ đè lên tờ việc
        ep = [x for k, x in dung_duoc if k == 'ep']
        if ep:                                                          # `ep`: chỉ ép SAU khi bản theo gốc đã đủ nét; hình không được biến dạng
            P0 = dict(DG.CUOI[1]); w = copy.deepcopy(v)
            for x in ep: r['loi_lenh'] += them_lenh(w, 'ep', x, H)
            sai = ''
            try: ve(copy.deepcopy(w))
            except phang.Loi as e: sai = re.sub(r'Xem QA.*', '', str(e))[:160]
            if not sai:
                P, M = DG.CUOI[1], DG.CUOI[2]; xa = [t for t in P if t in P0 and t[0] != '_' and abs(P[t] - P0[t]) > 0.1 * M.cheo]
                if xa: sai = 'kéo điểm ' + ', '.join(xa[:6]) + ' đi quá xa gốc'
            if sai:
                r['loi_lenh'].append(f'ep {"; ep ".join(ep)}: {sai} -> sai tên điểm, hoặc câu đó không phải của hình này (lệnh ep đã bỏ)'); r['viec']['them'] = [x for x in dung_duoc if x[0] != 'ep']
            else: v = w
        r['v'] = {k: x for k, x in v.items() if x not in ([], {}, None)}
    ra.write_text(json.dumps(r, ensure_ascii=False, default=float), encoding='utf-8')


def xoay_vong(d, giu, H):
    """điểm máy suy TỪ điểm model vừa dựng lại (dễ thành vòng tròn) -> đặt theo số đo trên ảnh; rồi xếp thứ tự"""
    import nhap
    n = []
    for x in d:
        a, _, b = x.partition('='); t = re.findall(nhap.TEN_, a)
        if a.strip() not in giu and '(' not in a and set(re.findall(nhap.TEN_, b)) & set(giu) and all(H.goc.get(y) for y in t): n += [f'{y} = tu_do {H.goc[y]}' for y in t]
        else: n.append(x)
    return nhap.sap(n)


def ta_diem(H, t):
    """tả một điểm bằng chữ cho model không xem được ảnh"""
    s = []
    for d in H.D:
        q = [n for _, n in d[3]]
        if t in q and len(q) > 1: s.append('-'.join(q[:6]))
    c = [f'({n})' if n[0] != '_' else 'đường tròn' for n, x in H.C.items() if t in x[2]]
    return ('trên ' + ', '.join(s[:2]) if s else '') + ('; trên ' + ', '.join(c) if c else '')


def them_lenh(v, k, x, H):
    """một lệnh của model -> khai báo phang. Trả danh sách lỗi."""
    import nhap
    T = r"(?:_[a-z]*\d+|_\w+|[A-Z](?:_?\d+)?'?)"; t0 = lambda s: re.findall(T, s); noi = nhap.noi; L = lambda q: v.setdefault(q, [])
    def t(s):                                                            # "C_6" = điểm C và điểm _6, trừ khi hình có điểm tên C_6
        ra = []
        for e in t0(s):
            m = re.fullmatch(r"([A-Z])(_\d+)", e); ra += [m[1], m[2]] if m and e not in H.P and m[2] in H.P else [e]
        return ra
    if k in ('net', 'dut') and ',' in x: return [e for y in x.split(',') if y.strip() for e in them_lenh(v, k, y, H)]
    if k in ('net', 'dut'):
        q = t(x)
        if len(q) < 2: return [f'{k} {x}: cần dạng {k} AB']; [L(k).append(f'{a}-{b}') for a, b in zip(q, q[1:])]
        for g in list(v.get('bo_qua') or {}):                            # ghi sau thắng: `bo AB; dut AB`
            if any(set(t(g)) == {a, b} for a, b in zip(q, q[1:])): del v['bo_qua'][g]
        o = 'dut' if k == 'net' else 'net'; v[o] = [e for e in v.get(o) or [] if set(t(e)) != set(q) or len(q) != 2]
    elif k == 'bo':
        for e_ in x.split(','):
            q = set(t(e_))
            if len(q) < 2: return [f'bo {x}: cần dạng bo AB, CD']
            for o in ('net', 'dut'): v[o] = [e for e in v.get(o) or [] if set(t(e)) != q]
            v.setdefault('bo_qua', {})['-'.join(t(e_))] = 'model: không phải nét của hình'
    elif k.startswith('vach'):
        q = [noi(*t(e)) for e in re.split(r'[=,]', x) if len(t(e)) == 2]
        if len(q) < 2: return [f'vach {x}: cần dạng AM=MB']
        so = int(k[4:] or 1); s_ = lambda e: {frozenset(t(x)) for x in e}; giu = []
        for e in L('bang'):                                              # cùng số vạch, chung một đoạn -> một nhóm; đoạn đã có vạch khác -> lấy câu mới
            d_ = e['doan'] if isinstance(e, dict) else e
            if s_(d_) & s_(q):
                if isinstance(e, dict) and int(e.get('so', 1)) == so: q = [x for x in d_ if frozenset(t(x)) not in s_(q)] + q
            else: giu.append(e)
        v['bang'] = giu + [{'doan': q, 'so': so}]
    elif k.startswith('goc'):
        for e in re.split(r'[=,]', x):
            if len(t(e)) == 3: L('goc').append(noi(*t(e)) + (' 2' if k[3:] == '2' else ''))
    elif k == 'bo_vuong':
        for e in x.split(','): v['goc_vuong'] = [g for g in L('goc_vuong') if not (len(t(e)) == 3 and set(t(g)) >= {t(e)[1]} and t(g)[1] == t(e)[1])]
    elif k == 'vuong':
        for e in x.split(','):
            q = noi(*t(e))
            if len(t(e)) == 3 and q not in L('goc_vuong') and noi(*t(e)[::-1]) not in L('goc_vuong'): L('goc_vuong').append(q)
    elif k == 'chu':
        m = re.match(r'["“]?(.+?)["”]?\s+(?:tai|tại)\s+(\d+)$', x)
        if m and int(m[2]) <= len(H.cum): x = f'"{m[1]}" {H.cum[int(m[2]) - 1][0]:.0f} {H.cum[int(m[2]) - 1][1]:.0f}'
        m = re.match(r'["“](.+?)["”]\s+(\d+)[ ,;]+(\d+)', x)
        if not m: return [f'chu {x}: cần dạng chu "d" 650 735']
        L('chu').append([tex_chu(m[1]), int(m[2]), int(m[3])])
    elif k == 'chu_o':
        a, c = x.split(); q = H.goc.get(a)
        if not q: return [f'{a}>{c}: không có điểm {a}']
        x0, y0 = map(float, q.split()); g = min(H.cum, key=lambda e: abs(e[0] - x0) + abs(e[1] - y0), default=None); xs = [float(e.split()[0]) for e in H.goc.values() if e]
        g = g if g and abs(g[0] - x0) + abs(g[1] - y0) < 70 / H.k else (x0 + (14 if x0 > sum(xs) / len(xs) else -14) / H.k, y0 - 16 / H.k); L('chu').append([f'${c}$', round(g[0]), round(g[1])])
    elif k == 'canh':
        m = re.match(rf'({T})\s*-?\s*({T})\s*=\s*["“]?(.+?)["”]?$', x)
        if not m: return [f'canh {x}: cần dạng canh AB="6 cm"']
        v.setdefault('nhan_canh', {})[noi(m[1], m[2])] = tex_chu(m[3])
    elif k == 'to': L('to').append(noi(*t(x)) if '(' not in x else x)
    elif k == 'ep':
        x = x.replace('vuông góc', 'vuong').replace('song song', '//').replace('⊥', 'vuong'); m = re.match(rf"({T})\s*=?\s*(?:là\s*)?trung[_ ]?diem\s+({T})\s*-?\s*({T})", x)
        if m: x = f'{noi(m[1], m[2])} = {noi(m[1], m[3])}'
        L('rang_buoc').append(x); L('kiem').append(x); v['goc_sai'] = (v.get('goc_sai', '') + '; ' if v.get('goc_sai') else 'gốc vẽ lệch, đề cho ') + x
    elif k == 'diem':
        a = x.split('=')[0].strip(); i = next((i for i, d in enumerate(v['dung']) if d.split('=')[0].strip() == a), None)
        if i is None: v['dung'].append(x)
        else: v['dung'][i] = x
    return []


def tex_chu(s):
    s = s.strip().strip('$').replace('º', '°'); s = re.sub(r'(\d)\s*°', r'\1^\\circ', s)
    for a, b in zip('αβγδφθπ', 'alpha beta gamma delta varphi theta pi'.split()): s = s.replace(a, f'\\{b} ')
    s = s.strip(); m = re.fullmatch(r'([\d.,/]+)\s*(cm|m|km|dm|mm)?', s)
    if m: return f'${m[1]}$' + (f' {m[2]}' if m[2] else '')
    if re.fullmatch(r"[A-Za-z]\)", s): return s
    return s if re.search(r'[À-ỹ]|[a-z]{3,}', s) and '\\' not in s else f'${s}$'


LENH = r'huy|vach[123]?|goc[12]?|bo_vuong|vuong|chu|canh|to|net|dut|bo|ep|diem'
TEN = r"(?:_[a-z]*\d+|[A-Z](?:_?\d+)?'?)"
CO_DAU = {'vuông': 'vuong', 'vạch': 'vach', 'góc': 'goc', 'chữ': 'chu', 'cạnh': 'canh', 'tô': 'to', 'nét': 'net', 'đứt': 'dut', 'bỏ': 'bo', 'ép': 'ep', 'điểm': 'diem', 'hủy': 'huy', 'huỷ': 'huy'}


def doc_tra_loi(t):
    """lời model (kể cả có văn xuôi, ```, bảng, gạch đầu dòng) -> {FIG: dict(ok, doi, them, la)}. Mẩu nào không hiểu chắc chắn -> `la` (hỏi lại), không đoán."""
    ra = {}; cu = []
    t = unicodedata.normalize('NFC', t.lstrip('\ufeff')); t = re.sub(r'→|⟶|=+>|-+>', '>', t); t = re.sub(r"[’′`´](?=\s*(?:[>;,:]|$))|(?<=[A-Z])[’′´]", "'", t, flags=re.M); t = re.sub(r'[`*]|^\s*(?:[-•|>]|\d+[.)])\s*', '', t, flags=re.M)
    lenh = rf'(?:{LENH}|{"|".join(CO_DAU)})[123]?'
    for l in t.splitlines():
        m = re.match(r'\s*\W{0,3}((?:FIG\s?\d+\s*(?:,|và|\+|&)?\s*)+)[:：|.\-–]*\s*(.*)', l, re.I)
        if m: cu = ['FIG' + x.zfill(3) for x in re.findall(r'\d+', m[1])]; l = m[2]; [ra.setdefault(f, dict(ok=False, doi={}, them=[], la=[])) for f in cu]
        elif not re.match(rf'\s*(?:{lenh}(?:\s|$)|{TEN}\??\s*>)', l, re.I): continue
        for f in cu: _doc_dong(ra[f], l, lenh)
    return ra


def _doc_dong(r, l, lenh):
    l = re.sub(r"(?<=[\w'])(?:\?|\([^()]*\))+(?=\s*>)", '', l).strip().rstrip('|.')          # J?>P, J(J 55%)>P
    for p in re.split(rf'\s*;\s*|\s*[,|]\s*(?={lenh}\s|ok\b)', l, flags=re.I):
        p = p.strip(' |.,')
        if not p: continue
        if re.match(r'(?:ok|đúng)(?!\w)', p, re.I):
            r['ok'] = True; p = re.sub(r'^(?:ok|đúng)(?:\s+hết)?', '', p, flags=re.I).strip(' .,:-')
            if not re.match(rf'{lenh}\s|{TEN}\s*>', p, re.I): continue            # lời giải thích sau OK
        m = re.fullmatch(rf'({lenh})(?:\s*:)?(?:\s+(.+))?', p, re.I)
        if m:
            k = m[1].lower(); d = re.sub(r'\d$', '', k); k = CO_DAU.get(d, d) + k[len(d):]
            if k == 'huy': r['huy'] = True
            elif m[2]: r['them'].append([k, m[2].strip()])
            else: r['la'].append(p)
            continue
        for q in p.split(','):
            q = q.strip()
            if not q: continue
            m = re.fullmatch(rf"({TEN})\s*>\s*({TEN}|[a-z]|không có chữ|không có|không|xóa|xoá|trống|bỏ)?", q)
            if not m: r['la'].append(q[:60])
            elif m[2] and re.fullmatch('[a-z]', m[2]): r['them'].append(['chu_o', f'{m[1]} {m[2]}'])
            else: r['doi'][m[1]] = m[2] if m[2] and re.fullmatch(TEN, m[2]) else ''


# ---------------------------------------------------------------- lô
def chay_lo(pkg, cfg, viec):
    """viec: {FIG: dict câu trả lời | None} -> {FIG: kết quả}. Mỗi hình một tiến trình riêng: hình sập/treo không kéo cả lô."""
    d = pkg / 'QA' / 'nhap'; d.mkdir(parents=True, exist_ok=True)
    def lam(f):
        ra = d / f'{f}.json'; ra.unlink(missing_ok=True); vf = d / f'{f}_viec.json'; vf.write_text(json.dumps(viec[f] or {}, ensure_ascii=False), encoding='utf-8')
        try: e = subprocess.run([sys.executable, str(H_ / 'viec_hinh.py'), '_mot', str(pkg), str(cfg), f], capture_output=True, text=True, timeout=240).stderr
        except subprocess.TimeoutExpired: e = 'quá 240 giây'
        vf.unlink(missing_ok=True)
        return f, json.loads(ra.read_text(encoding='utf-8')) if ra.exists() else dict(fig=f, tt='loi', nghi=[], loi='máy không đọc được hình: ' + (e.strip().splitlines() or ['?'])[-1][:160])
    with ThreadPoolExecutor(max(1, os.cpu_count() or 1)) as p: return dict(p.map(lam, viec))


def nghi_that(r):
    """dòng nghi cần model trả lời"""
    q = [x for x in r['nghi'] if re.match('chữ mờ|chữ đề|chữ của|nét lẻ|đoạn|nét vẽ mà|gốc còn nét|nét máy|chưa có tên|có miền|đo theo ảnh: (?!mọi)', x)]
    dc = [m.groups() for m in (re.match(r'đề có "(.+)" nhưng hình lệch ([\d.]+)%', x) for x in r['nghi']) if m]
    if dc: dc.sort(key=lambda x: -float(x[1])); q.append('đề có (nhưng hình lệch): ' + ', '.join(f'{a} ({float(b):.0f}%)' if float(b) >= 1 else f'{a} (<1%)' for a, b in dc[:5]) + (f' và {len(dc) - 5} câu nữa' if len(dc) > 5 else ''))
    if r.get('cum'): q.append('ký hiệu đỏ chưa khai: ' + ', '.join(f'{i} tại {x} {y}' + (f' (chữ? {c})' if c else '') for i, ((x, y), c) in enumerate(zip(r['cum'][:9], r.get('doan') or [''] * 9), 1)))
    return q


def thay_khoi(t, f, khoi):
    """thay đúng khối `FIGnnn:` ở cột 0 trong văn bản YAML (giữ mọi dòng và chú thích khác); chưa có thì thêm cuối"""
    m = re.search(rf'^{f}:.*(?:\n(?![^\s#]).*)*', t, re.M)
    if not m: return t.rstrip('\n') + ('\n' if t.strip() else '') + khoi
    cu = m.group(0); duoi = re.search(r'(?:\n(?:#.*|\s*))*$', cu).group(0)               # chú thích/dòng trống trước khối sau thuộc khối sau
    return t[:m.start()] + khoi.rstrip('\n') + duoi + t[m.end():]


def ghi_dung(cfg, them):
    import yaml, cfg_yaml
    cfg.mkdir(parents=True, exist_ok=True); p = cfg / 'dung.yaml'; t = p.read_text(encoding='utf-8') if p.exists() else ''
    for f, v in sorted(them.items()): t = thay_khoi(t, f, yaml.safe_dump({f: v}, allow_unicode=True, sort_keys=False, width=200))
    p.write_text(t, encoding='utf-8'); pp = cfg / 'figplan.yaml'
    if pp.exists():
        l = cfg_yaml.doc(pp) or {}; t = pp.read_text(encoding='utf-8')
        for f in them:
            if (l.get(f) or {}).get('cat') is None: t = thay_khoi(t, f, yaml.safe_dump({f: dict(l.get(f) or {}, cat='dung')}, allow_unicode=True, width=200))
        pp.write_text(t, encoding='utf-8')


def khai_tay(cfg, d):
    """hình đã khai trong dung.yaml mà không phải bản máy ghi (người/model tự khai, đã điền đủ)"""
    import cfg_yaml
    ra = set()
    for f, v in (cfg_yaml.doc(cfg / 'dung.yaml') or {}).items():
        p = d / f'{f}.json'; g = json.loads(p.read_text(encoding='utf-8')).get('ghi') if p.exists() else None
        if '…' not in json.dumps(v, ensure_ascii=False) and json.loads(json.dumps(v, default=str)) != g: ra.add(f)
    return ra


def gon_de(t, n=330):
    t = re.sub(r'\[[^\]]*\]|media/fig/\S*|[&|\\]', ' ', t); t = re.sub(r'\s+', ' ', t).strip()
    return t if len(t) <= n else t[:int(n * .72)].rsplit(' ', 1)[0] + ' … ' + t[-int(n * .28):].split(' ', 1)[-1]


def xuat(pkg, kq, tieu='VIEC'):
    """các hình còn nghi -> VIEC_nn.txt + VIEC_nn.png"""
    d = pkg / 'QA' / 'nhap'
    for p in d.glob('VIEC_*'): p.unlink()
    F = sorted(kq); ra = []
    for i in range(0, len(F), MOI_TO):
        n = i // MOI_TO + 1; ds = F[i:i + MOI_TO]; s = [THE, '']
        for f in ds:
            r = kq[f]; ten = r.get('ten') or {}; s.append(f'== {f}  Đề: {gon_de(r.get("de", ""), 1300 if (d / "khong_anh").exists() else 330)}')
            if r.get('P'):
                s.append('  tên máy đặt: ' + ' '.join(t + (f'({(r.get("gan") or {}).get(t) or "?"})' if t in r['mo'] or (r.get('gan') or {}).get(t) else '') for t in ten))
                kh = [f'vuong {x}' for x in (r.get('v') or {}).get('goc_vuong') or []] + ['vach ' + '='.join(e['doan']) for e in (r.get('v') or {}).get('bang') or [] if isinstance(e, dict)]
                if kh: s.append('  ký hiệu máy đã vẽ: ' + ', '.join(kh))
                q = [t for t in r['P'] if t[0] == '_' and t[1:].isdigit()][:7]
                if q: s.append('  điểm chưa có chữ: ' + '; '.join(f'{t} ({r["ta"].get(t, "") or "rời"}' + (f'; chữ sát bên? {r["gan"][t]}' if (r.get('gan') or {}).get(t) else '') + ')' for t in q))
                th = [t for t in r['thieu'] if t not in 'R']
                if th and (q or r['mo'] or r['nghi']): s.append('  đề nhắc, hình chưa có: ' + ' '.join(th[:10]))
            for x in nghi_that(r): s.append('  hỏi: ' + x)
            for x in r.get('loi_lenh') or []: s.append('  LỖI câu trước: ' + x)
            if r.get('vong', 0) >= 2: s.append(f'  (đã {r["vong"]} vòng: đúng rồi thì ghi OK; máy vẫn vẽ sai -> khai tay hình này trong dung.yaml, VIEC_MODEL 4b bước 4)')
            if r['tt'] == 'loi':
                s.append('  LỖI máy: ' + re.sub(r'\. Xem QA.*|Xem QA.*', '', r['loi'])[:260])
                if r.get('v'): s.append('  bước dựng hiện có: ' + ' | '.join(r['v']['dung'][:24]))
        p = d / f'{tieu}_{n:02d}'; p.with_suffix('.txt').write_text('\n'.join(s) + '\n', encoding='utf-8'); to_anh(pkg, [kq[f] for f in ds], p.with_suffix('.png')); ra.append(p)
    return ra


def to_anh(pkg, ds, out, o=520):
    """tờ ảnh: hình gốc + tên máy đặt (xanh) + số đỏ ở ký hiệu chưa khai"""
    import dung as DG
    from PIL import Image, ImageDraw, ImageFont
    fo = lambda s: ImageFont.truetype(next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', str(pathlib.Path(__import__('matplotlib').__file__).parent / 'mpl-data/fonts/ttf/DejaVuSans-Bold.ttf')) if pathlib.Path(p).exists()), s)
    f1, f2 = fo(17), fo(20); o_ = []
    for r in ds:
        im = Image.fromarray(DG.anh(DG.goc_png(pkg, r['fig']))[:, :, ::-1]).convert('RGB'); k = min(o / im.width, o / im.height, 2.2); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        c = Image.new('RGB', (o + 24, im.height + 44), 'white'); c.paste(im, (12, 34)); g = ImageDraw.Draw(c); g.text((8, 4), r['fig'], fill='black', font=f2)
        for q in r.get('net_ve') or []:                                  # nét máy sẽ vẽ: xanh lá mảnh, chồng lên nét gốc
            dut = q[-1] == 1; q = [(x * k + 12, y * k + 34) for x, y in (q[:-1] if dut else q)]
            if dut and len(q) == 2: n = max(2, int(math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]) / 7)); q = [(q[0][0] + (q[1][0] - q[0][0]) * i / n, q[0][1] + (q[1][1] - q[0][1]) * i / n) for i in range(n + 1)]
            for i in range(0, len(q) - 1, 2 if dut else 1): g.line([*q[i], *q[i + 1]], fill=(0, 190, 70), width=2)
        P = {t: tuple(float(x) * k for x in p.split()) for t, p in (r.get('P') or {}).items()}; tam = [sum(p[i] for p in P.values()) / max(1, len(P)) for i in (0, 1)]; dat = []
        import numpy as np; xam = np.asarray(im.convert('L')).astype(float)
        for t, (x, y) in P.items():
            if re.match(r'_[a-z]', t): continue
            g.ellipse([x + 9, y + 31, x + 15, y + 37], fill=(0, 60, 255)); w = g.textlength(t, font=f1); tot = None
            for a in range(0, 360, 30):                                  # chỗ trống nhất quanh điểm, không đè chữ gốc
                cx, cy = x + (12 + w / 2) * math.cos(math.radians(a)), y + 17 * math.sin(math.radians(a)); b = [int(cx - w / 2), int(cy - 9), int(cx + w / 2), int(cy + 9)]
                m = xam[max(0, b[1]):max(0, b[3]), max(0, b[0]):max(0, b[2])]; s = (255 - m).mean() if m.size else 40
                s += sum(60 for q in dat if q[0] < b[2] and b[0] < q[2] and q[1] < b[3] and b[1] < q[3]) + (80 if b[0] < -8 or b[2] > o + 8 or b[1] < -6 or b[3] > im.height + 6 else 0)
                if tot is None or s < tot[0]: tot = (s, b)
            b = tot[1]; dat.append(b); g.text((b[0] + 12, b[1] + 34), t, fill=(0, 60, 255), font=f1, stroke_width=2, stroke_fill='white')
        for i, (x, y) in enumerate((r.get('cum') or [])[:9], 1): x, y = x * k + 12, y * k + 34; g.ellipse([x - 13, y - 13, x + 13, y + 13], outline=(230, 0, 0), width=2); g.text((x + 11, y - 24), str(i), fill=(230, 0, 0), font=f2, stroke_width=2, stroke_fill='white')
        o_.append(c)
    hang = [o_[i:i + 3] for i in range(0, len(o_), 3)]; W = max(len(h) for h in hang) * (o + 24); S = Image.new('RGB', (W, sum(max(c.height for c in h) for h in hang)), 'white'); y = 0
    for h in hang:
        for i, c in enumerate(h): S.paste(c, (i * (o + 24), y))
        y += max(c.height for c in h)
    S.save(out)


def luu(d, r): (d / f'{r["fig"]}.json').write_text(json.dumps(r, ensure_ascii=False, default=float), encoding='utf-8')


def ket(pkg, cfg, kq):
    """kq: các hình vừa làm, r['hoi'] = còn phải hỏi. Hình xong -> dung.yaml; tờ việc = MỌI hình còn hỏi trong gói"""
    d = pkg / 'QA' / 'nhap'; xong = {f: r['v'] for f, r in kq.items() if r['tt'] == 'dat' and not r['hoi']}
    if xong: ghi_dung(cfg, xong)
    for f, r in kq.items(): r['xong'] = f in xong; r['ghi'] = r['v'] if f in xong else None; luu(d, r)
    tay = khai_tay(cfg, d); con = {r['fig']: r for r in (json.loads(p.read_text(encoding='utf-8')) for p in d.glob('FIG???.json')) if not r.get('xong') and r['fig'] not in tay}
    p = xuat(pkg, con); print(f'máy xong {len(xong)}/{len(kq)} hình -> dung.yaml' + (': ' + ','.join(sorted(xong)) if xong else ''))
    if con: print(f'cần model xem {len(con)} hình: ' + ', '.join(f'{x}.txt + .png' for x in p) + f'\nMODEL_CAN_LAM: đọc từng cặp tệp, viết mỗi hình một dòng vào {cfg}/TRA_LOI.txt\nLỆNH TIẾP: python3 tools/dung.py lam {pkg} --cfg {cfg}')


def lam(pkg, cfg, F=None):
    """một lệnh cho cả vòng: nhap (hình chưa đọc) -> nap CFG/TRA_LOI.txt -> ve hình đã chắc"""
    import cfg_yaml, dung as DG
    import kho_hinh; kho_hinh.tra(pkg, cfg)                              # [25c] hình đã duyệt trước đây: lắp lại, khỏi đọc ảnh
    d = pkg / 'QA' / 'nhap'; tl = cfg / 'TRA_LOI.txt'; me = str(H_ / 'viec_hinh.py'); chay = lambda *x: subprocess.run([sys.executable, me, *map(str, x)]).returncode; so = len(list(d.glob('FIG???.json')))
    if chay('nhap', pkg, '--cfg', cfg, *([','.join(F)] if F else []), '--im'): return 1
    if tl.exists():
        n = len(list(cfg.glob('TRA_LOI_da_nap_*.txt'))) + 1
        if chay('nap', pkg, '--cfg', cfg, tl): return 1                   # nạp hỏng: giữ nguyên TRA_LOI.txt
        tl.rename(cfg / f'TRA_LOI_da_nap_{n}.txt')
    elif so == len(list(d.glob('FIG???.json'))) and list(d.glob('VIEC_*.txt')):
        print(f'chưa có {tl}: đọc {", ".join(str(p) + " + .png" for p in sorted(d.glob("VIEC_*.txt")))} rồi viết mỗi hình một dòng')
    d.mkdir(parents=True, exist_ok=True); Y = cfg_yaml.doc(cfg / 'dung.yaml') or {}; R = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted(d.glob('FIG???.json'))}
    ve = [f for f in sorted(Y) if f in R and R[f].get('xong') and (not (pkg / 'fig' / f'{f}.tex').exists() or (pkg / 'fig' / f'{f}.tex').stat().st_mtime < (d / f'{f}.json').stat().st_mtime)]
    ma = 0
    if ve:
        try: DG.cmd_ve(pkg, cfg, ve)
        except SystemExit as e: print(e); ma = 1
    lech = [f'{f}: ' + '; '.join(q) for f, r in R.items() if f in Y for q in [[x for x in r.get('nghi', []) if re.match('đề có|không kiểm được|gốc còn nét|nét vẽ mà|chữ mờ', x)]] if q]
    (d / 'DE_LECH.txt').write_text('\n'.join(lech) + '\n', encoding='utf-8')
    if lech: print(f'{len(lech)} hình đã nhận mà máy còn ghi chú (câu đề không đúng trên hình / không kiểm được, chỗ lệch gốc model đã cho qua) -> {d / "DE_LECH.txt"}: nêu trong báo cáo')
    con = len(list(d.glob('VIEC_*.txt')))
    if con: print(f'CÒN VIỆC: {con} tờ trong {d}')
    elif ma: print('CHƯA XONG: còn hình CHƯA ĐẠT ở trên')
    else: print('XONG: mọi hình phẳng đã khai và dựng; người dùng duyệt hình')
    return 1 if ma or con else 0


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ('lam', 'nhap', 'nap', 'the', '_mot'): sys.exit(__doc__)
    if a[0] == 'the': print(THE); return
    if a[0] == '_mot':
        pkg, cfg, f = pathlib.Path(a[1]), pathlib.Path(a[2]), a[3]; d = pkg / 'QA' / 'nhap'
        with contextlib.redirect_stdout(io.StringIO()): mot(pkg, cfg, f, d / f'{f}.json', json.loads((d / f'{f}_viec.json').read_text(encoding='utf-8')))
        return
    import cfg_yaml, dung as DG, nhap
    cfg = pathlib.Path(a[a.index('--cfg') + 1]) if '--cfg' in a else pathlib.Path(a[1]) / 'cfg'; pkg = pathlib.Path(a[1]); con = [x for i, x in enumerate(a[2:], 2) if not x.startswith('--') and a[i - 1] != '--cfg']; d = pkg / 'QA' / 'nhap'
    if '--khong_anh' in a: d.mkdir(parents=True, exist_ok=True); (d / 'khong_anh').touch()
    if a[0] == 'lam': sys.exit(lam(pkg, cfg, con[0].split(',') if con else None))
    tay = khai_tay(cfg, d)
    if a[0] == 'nhap':
        tex = doc_goi(pkg); plan = cfg_yaml.doc(cfg / 'figplan.yaml') or {}; co = cfg_yaml.doc(cfg / 'dung.yaml') or {}; da = {p.stem for p in d.glob('FIG???.json')}
        if con:
            F = [f for f in con[0].split(',') if f not in da or '--im' not in a]; giu = [f for f in F if f in tay]; F = [f for f in F if f not in tay]
            if giu: print(f'{",".join(giu)}: đã khai tay trong dung.yaml -> không đụng tới (muốn máy làm lại thì xóa khối đó)')
        else: F = [p.stem for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')) if p.stem not in da and p.stem not in tay and p.suffix.lower() in ('.png', '.jpg', '.jpeg') and (co.get(p.stem) or {}).get('mau_hinh', 'phang') == 'phang' and DG.la_phang(nhap.phang_chu(nhap.de_gan(tex, p.stem))) and not DG.la_anh_chup(DG.anh(p)) and (plan.get(p.stem) or {}).get('cat') in (None, 'dung')]
        if not F:
            if '--im' not in a: print('không có hình phẳng nào chưa khai')
            return
        kq = chay_lo(pkg, cfg, {f: None for f in F})
        for r in kq.values(): r['hoi'] = nghi_that(r)
        ket(pkg, cfg, kq); return
    if not con: sys.exit('thiếu tệp TRA_LOI.txt')
    b = sys.stdin.buffer.read() if con[0] == '-' else pathlib.Path(con[0]).read_bytes(); tl = doc_tra_loi(b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8', 'replace')); viec, cu, loi, la = {}, {}, [], {}
    for f, r in tl.items():
        p = d / f'{f}.json'
        if f in tay: loi.append(f'{f}: đã khai tay, bỏ qua câu trả lời'); continue
        if not p.exists(): loi.append(f'{f}: không có trong tờ việc (sai số hình?)'); continue
        cu[f] = json.loads(p.read_text(encoding='utf-8')); w = cu[f].get('viec') or {}; P = cu[f].get('P') or {}; ng = cu[f].get('nguon') or {}; cum = cu[f].get('cum') or []; them = [] if r.get('huy') else list(w.get('them') or [])
        la[f] = [f'{a_}>{b_}: không có điểm {a_}' for a_, b_ in r['doi'].items() if a_ not in P and a_ not in ng.values()] + [f'không hiểu "{x}"' for x in r['la']]
        for k, x in r['them']:                                           # số đỏ -> tọa độ ĐÚNG như in trên tờ việc
            m = re.match(r'["“]?(.+?)["”]?\s+(?:tai|tại)\s+(?:số\s*)?(?:đỏ\s*)?(\d+)$', x) if k == 'chu' else None
            if m and 1 <= int(m[2]) <= len(cum): x = f'"{m[1]}" {cum[int(m[2]) - 1][0]} {cum[int(m[2]) - 1][1]}'
            elif m: la[f].append(f'chu {x}: tờ việc không có số đỏ {m[2]}'); continue
            if [k, x] not in them: them.append([k, x])
        doi = dict(w.get('doi') or {})
        if r['doi'] != cu[f].get('tho'):                                 # chép lại y nguyên phần đổi tên của vòng trước -> không đổi thêm lần nữa
            for a_, b_ in r['doi'].items():
                a0 = ng.get(a_, a_)
                if b_ == a0: doi.pop(a0, 0)
                elif a_ in P or a_ in ng.values(): doi[a0] = b_
        viec[f] = dict(doi=doi, them=them)
    can = {f: w for f, w in viec.items() if w != {k: (cu[f].get('viec') or {}).get(k, {'doi': {}, 'them': []}[k]) for k in ('doi', 'them')}}
    kq = {**{f: cu[f] for f in viec if f not in can}, **chay_lo(pkg, cfg, can)}
    for f, r in kq.items():
        if 'P' not in r and 'P' in cu[f]: r = kq[f] = {**cu[f], 'loi_lenh': [r['loi'] + ' -> câu trả lời vòng này đã bỏ']}      # không dùng được: giữ kết quả cũ để vòng sau còn tên mà trả lời
        r['loi_lenh'] = la[f] + [x for x in r.get('loi_lenh') or [] if f in can]; r['vong'] = cu[f].get('vong', 0) + 1; r['tho'] = tl[f]['doi'] or cu[f].get('tho')
        r['hoi'] = r['loi_lenh'] + ([] if tl[f]['ok'] else [x for x in nghi_that(r) if not x.startswith('đề có')] or ([] if tl[f]['doi'] or tl[f]['them'] else ['chưa trả lời']))
    ket(pkg, cfg, kq); chua = sorted({p.stem for p in d.glob('FIG???.json') if not json.loads(p.read_text(encoding='utf-8')).get('xong')} - set(kq) - tay)
    loi += [f'{f}: ' + '; '.join(x) for f, x in la.items() if x] + ([f'{",".join(chua)}: chưa có câu trả lời'] if chua else [])
    if loi: print('LƯU Ý: ' + ' · '.join(loi[:12]))


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    main()
