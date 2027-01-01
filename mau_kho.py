#!/usr/bin/env python3
r"""mau_kho.py — [31a] dùng kho hình đã duyệt làm MẪU (kho_hinh.py chỉ lắp lại hình trùng).
  python3 tools/mau_kho.py mau  GOI --cfg CFG [FIG001,…]     (dung.py goi_y tự gọi) mỗi hình khối / vectơ còn phải vẽ: hình đã duyệt gần nhất -> CFG/mau/F.yaml (khai báo) hoặc F.tex; lỗi người dùng từng chê -> CFG/mau/DOC_TRUOC.md
  python3 tools/mau_kho.py soi  GOI [FIG001,…]               (figflow sosanh tự gọi) CẢNH BÁO nhãn xa vật nó ghi: tên đỉnh, tên vectơ, ký hiệu góc
  python3 tools/mau_kho.py nhom GOI FIG005 --cfg CFG          (kho_hinh.py bac tự gọi) hình cùng nhóm với hình bị chê, trong gói và trong kho -> xem, sửa một lượt
  python3 tools/mau_kho.py soi_kho                            (bảo trì) soi mọi hình trong kho
Chỉ gợi ý và cảnh báo: không lắp hình, không chặn, không sửa kho. MẪU là hình của ĐỀ KHÁC: chép cách dựng và cách trình bày, số liệu + tên điểm lấy từ đề đang làm."""
import sys, re, math, json, pathlib, collections, yaml

PT = 28.4528
XA_DINH, XA_VECTO, XA_GOC, TRAN = 10.0, 9.0, 9.0, 35.0   # pt trên giấy; đo trên sổ lỗi L12_C2: vectơ bị chê ≥ 11,3, được duyệt ≤ 7,8; góc bị chê 11,7. Xa hơn TRAN = nhãn của vật khác (góc không vẽ cung, mũi tên vẽ kiểu khác) -> không kết luận
SO = r'(-?\d*\.?\d+)(?:cm)?'
DINH = r"[A-Z](_?\d)?'?"
VEC = r'\\(?:vec|mdbv|overrightarrow)'
_goi = lambda s: re.sub(r'\\fontsize\{[^}]*\}\{[^}]*\}\\selectfont|\\(?:small|footnotesize|scriptsize)(?![a-z])|[${}\s]', '', s).replace("''", "'")


def doc(t):
    """TikZ -> (điểm {tên: z}, đoạn [(a, b, kiểu)], nhãn [(chữ gọn, z)], tỉ lệ, cỡ chữ pt); đơn vị pt"""
    P = {m[1]: complex(float(m[2]), float(m[3])) * PT for m in re.finditer(r'\\coordinate\s*\(([^)]+)\)\s*at\s*\(\s*%s\s*,\s*%s\s*\)' % (SO, SO), t)}; n = [0]

    def chia(m):                                                        # ($(A)!0.5!(B)$)
        if m[1] not in P or m[3] not in P: return m[0]
        n[0] += 1; q = f'_c{n[0]}'; P[q] = P[m[1]] + (P[m[3]] - P[m[1]]) * float(m[2]); return f'({q})'
    t = re.sub(r'\(\$\(([^()]+)\)!([\d.]+)!\(([^()]+)\)\$\)', chia, t)
    for m in re.finditer(r'\\coordinate\s*\(([^)]+)\)\s*at\s*\((_c\d+)\)', t): P[m[1]] = P[m[2]]

    def z(s):
        if s in P: return P[s]
        m = re.fullmatch(r'\s*%s\s*,\s*%s\s*' % (SO, SO), s); return complex(float(m[1]), float(m[2])) * PT if m else None
    S = []
    for m in re.finditer(r'\\draw(\[(?:[^\[\]]|\[[^\]]*\])*\])?\s*([^;]*);', t):
        if re.search(r'arc|circle|ellipse', m[2]): continue
        q = [z(x) for x in re.findall(r'\(([^()]*)\)', m[2])]
        S += [(a, b, m[1] or '') for a, b in zip(q, q[1:]) if a is not None and b is not None and abs(a - b) > .1]
    m = re.search(r'\\begin\{tikzpicture\}\[[^\n]*?\bscale=([\d.]+)', t); tl = float(m[1]) if m else 1.0
    N = [(_goi(m[3]), z(m[2])) for m in re.finditer(r'\\node\s*(\[(?:[^\[\]]|\[[^\]]*\])*\])?\s*at\s*\(([^()]*)\)\s*\{(.*?)\};', t)
         if not re.search(r'above|below|left|right|anchor|shift', m[1] or '')]
    return P, S, [(x, c) for x, c in N if c is not None], tl, 9.5 if '{9.5}' in t else 9 if '\\small' in t else 8 if 'footnotesize' in t else 10


def _kc(p, a, b):
    d = b - a; u = max(0, min(1, ((p - a) * d.conjugate()).real / abs(d) ** 2)); return abs(p - a - u * d)


def _hop(c, w, h, a, b): return min(_kc(c + complex(i * w / 2, j * h / 2), a, b) for i in (-1, 0, 1) for j in (-1, 0, 1))


def soi_tex(t):
    """-> [(loại, nhãn, khoảng hở pt)] nhãn xa vật nó ghi. Hình ghép nhiều hình con (một tên đỉnh ghi hai lần): bỏ phần tên đỉnh"""
    P, S, N, tl, co = doc(t); ra = []; dem = collections.Counter(x for x, _ in N)
    if not any(v > 1 for x, v in dem.items() if re.fullmatch(DINH, x)):
        for x, c in N:
            if not re.fullmatch(DINH, x): continue
            k = x.replace("'", 'p').replace('_', ''); q = next((P[y] for y in ('P' + k, 'p' + k, 'p' + x, k, x) if y in P), None)
            if q is None: continue
            w, h = co * (.75 + .35 * (len(x) > 1)), .7 * co; e = c * tl - q * tl
            d = math.hypot(max(abs(e.real) - w / 2, 0), max(abs(e.imag) - h / 2, 0))
            if d > XA_DINH: ra.append(('dinh', x, round(d, 1)))
    mt = list({(a, b): 1 for a, b, k in S if re.search(r'->|-\{?(Latex|Stealth)|mdb vec', k)}); V = [(x, c) for x, c in N if re.fullmatch(r'-?' + VEC + r"[A-Za-z](_\d)?'?", x)]
    if mt and V:                                                        # ghép mỗi tên với ĐÚNG một mũi tên (tổng khoảng cách nhỏ nhất): tên nằm quá ngọn, sát mũi tên khác vẫn lộ ra
        import numpy as np; from scipy.optimize import linear_sum_assignment
        C = np.array([[_hop(c * tl, co * (.6 + .35 * ('_' in x)), co, a * tl, b * tl) for a, b in mt] for x, c in V])
        cap = dict(zip(*linear_sum_assignment(C))) if len(V) <= len(mt) else {}
        for i, (x, _) in enumerate(V):
            d = C[i][cap[i]] if i in cap else C[i].min()
            if XA_VECTO < d < TRAN: ra.append(('vecto', re.sub(VEC, 'vec ', x), round(float(d), 1)))
    K = [(P[m[3]], float(m[2]) * PT) for m in re.finditer(r'\(\[shift=\{\((-?[\d.]+):([\d.]+)cm\)\}\]([^)]+)\)\s*arc', t) if m[3] in P]
    for m in re.finditer(r'\((-?[\d.]+),(-?[\d.]+)\)\s*arc\[start angle=(-?[\d.]+),\s*end angle=-?[\d.]+,\s*radius=([\d.]+)', t):
        g, r = math.radians(float(m[3])), float(m[4]) * PT
        if r < 30: K.append((complex(float(m[1]), float(m[2])) * PT - r * complex(math.cos(g), math.sin(g)), r))
    for x, c in N:
        if K and re.fullmatch(r'\\(alpha|beta|gamma|varphi|theta)|[\d.,]+\^?\\circ', x) and XA_GOC < (d := min(abs(c - o) - r for o, r in K) * tl) < TRAN: ra.append(('goc', x, round(d, 1)))
    return ra


TEN_LOI = {'dinh': 'tên đỉnh xa đỉnh', 'vecto': 'tên vectơ xa mũi tên của nó', 'goc': 'ký hiệu góc xa cung góc'}


def in_soi(x): return ', '.join(f'{TEN_LOI[l]}: {n} ({d} pt)' for l, n, d in x)


DANG = {'hop': 'hình hộp', 'lang_tru': 'lăng trụ tam giác', 'chop4': 'chóp đáy tứ giác', 'chop3': 'chóp S.ABC', 'tu_dien': 'tứ diện', 'tron': 'trụ, nón, cầu', 'vecto': 'vectơ, lực'}


def dang_de(d):
    """dạng hình theo chữ của ĐỀ; '' khi không chắc"""
    s = re.sub(r'\\[A-Za-z]+|[${}\s~]|\\[()]', lambda m: '\\vec' if m[0] in ('\\vec', '\\mdbv', '\\overrightarrow') else '', d or '').replace('′', "'")
    for k, r in (('hop', r"[A-Z]{4}\.(?:[A-Z]'){4}|[A-Z]{4}\.(?:[A-Z]_?1){4}|[Hh]ìnhhộp|[Ll]ậpphương"), ('lang_tru', r"[A-Z]{3}\.(?:[A-Z]'){3}|[Ll]ăngtrụtamgiác"), ('chop4', r"(?<![A-Z])[A-Z]\.[A-Z]{4}(?![A-Z'])"),
                 ('chop3', r"(?<![A-Z])[A-Z]\.[A-Z]{3}(?![A-Z'])"), ('tu_dien', r'[Tt]ứdiện'), ('tron', r'[Hh]ìnhtrụ|[Hh]ìnhnón|[Mm]ặtcầu|[Hh]ìnhcầu'), ('vecto', r'\\vec|vectơ|vector|lực')):
        if re.search(r, s): return k
    return ''


def ten_nhan(t):
    """tên ghi trên hình, kể cả nhãn có hướng `\node[left] at (A){$A$}` ([01a]; `doc` bỏ loại này vì không biết chỗ chữ thật, nên `soi` chưa kiểm nhãn xa cho nó)"""
    return {x for x, _ in doc(t)[2]} | {_goi(m[1]) for m in re.finditer(r'\\node\s*(?:\[(?:[^\[\]]|\[[^\]]*\])*\])?\s*at\s*\([^()]*\)\s*\{(.*?)\};', t)}


def dang_hinh(m):
    """dạng của một mục kho theo tên điểm + kiểu dựng"""
    kh = (m.get('khai') or {}).get('mau_hinh'); L = {x.replace('_1', "'") for x in ten_nhan(m.get('tex') or '')}; co = lambda s: set(s.split()) <= L
    if kh == 'khoi_tron': return 'tron'
    if kh == 'phang': return ''
    if co("A B C D A' B' C' D'"): return 'hop'
    if co("A B C A' B' C'"): return 'lang_tru'
    if co('S A B C D'): return 'chop4'
    if co('S A B C'): return 'chop3'
    if co('A B C D') and re.search(r'dashed|mdb phu', m.get('tex') or ''): return 'tu_dien'
    return 'vecto' if re.search(VEC, m.get('tex') or '') else ''


def _kho():
    import kho_hinh as KH
    if not KH.KHO.is_dir(): return []
    return [(k, e, m) for k, e in KH.ca_kho() for m in e['muc'] if m.get('tex')]


def _giong(vt, e):
    import kho_hinh as KH
    if not vt or not e.get('vt') or abs(float(e['vt'].split(':')[0]) / float(vt.split(':')[0]) - 1) > .4: return 0.0
    return float(KH._vec(vt) @ KH._vec(e['vt']))


def chon(vt, de, kho):
    """-> (điểm giống 0–1, mã, mục) | None. Biết dạng hình -> chỉ lấy đúng dạng đó; không biết dạng -> đòi giống ≥ 0,85. Ưu tiên có khai báo; không lấy hình đang bị cảnh báo nhãn"""
    d = dang_de(de); T = set(re.findall(r"(?<![a-zà-ỹ])[A-Z]'?", re.sub(r'\\[A-Za-z]+', ' ', de or ''))); L = []
    for k, e, m in kho:
        if (m.get('khai') or {}).get('mau_hinh') == 'phang' or re.search(r'\\begin\{(tabular|array)', m['tex']): continue
        s = _giong(vt, e)
        if (dang_hinh(m) != d or s < .5) if d else s < .85: continue
        N = {x for x in ten_nhan(m['tex']) if re.fullmatch(DINH, x)}; j = len(N & T) / (len(N | T) or 1)
        L.append((s + .1 * bool(m.get('khai')) + .15 * j, s, k, m))
    for _, s, k, m in sorted(L, key=lambda x: (-x[0], x[2])):
        if not soi_tex(m['tex']): return s, k, m
    return None


def nhac(fs, de):
    """{FIG} -> [dòng nhắc]: lời người dùng từng chê, chỉ lấy lời hợp với hình đang làm (có vectơ / có góc / mọi hình), gộp lời trùng nguyên nhân"""
    import kho_hinh as KH; q = KH.KHO / 'so_loi'; L = []; thay = set()
    if not q.is_dir(): return []
    for p in sorted(q.glob('*.yaml')):
        e = yaml.safe_load(p.read_text(encoding='utf-8')) or {}
        for x in e.get('loi') or []:
            loi, t = x['loi'], (x.get('truoc') or {}).get('tex') or ''; b = re.match(r'\[(\w+)\]\s*(.*?)(?:\s*\(tóm tắt.*)?$', loi); s = b[2] if b else loi
            can = 'goc' if re.search(r'g[oó]c|alpha|beta|\\circ', s, re.I) else 'vecto' if re.search(r'vect|lực|\bF_?\d', s, re.I) else ''
            kh = (x['loai'], can, tuple(sorted({l for l, _, _ in soi_tex(t)} & {'goc', 'vecto', 'dinh'})) if not b else b[1])
            if kh in thay: continue
            thay.add(kh); L.append((can, f'{s} ({x["loai"]}; {e.get("nguon", p.stem)} {x["hinh"]})'))
    ra = []
    for can, s in L:
        r = {'vecto': VEC + r'|vectơ|vector|\blực\b', 'goc': r'góc|\\widehat|\\angle|\\alpha|\\circ'}.get(can); F = [f for f in fs if not r or re.search(r, de.get(f, ''), re.I)]
        if F: ra.append(f'- {s} -> xem {"mọi hình" if len(F) == len(fs) else ", ".join(F[:12]) + (" …" if len(F) > 12 else "")}')
    return ra[:8]


def mau(pkg, cfg, chi=None):
    import cfg_yaml, kho_hinh as KH; DG = KH._dung(); kho = _kho()
    if not kho: return
    plan = cfg_yaml.doc(cfg / 'figplan.yaml') or {}; de0 = DG.de_bai(pkg); nc = DG.ngu_canh(pkg); de = {f: (de0.get(f) or (0, 0, ''))[2] or nc.get(f, '') for f in {*de0, *nc}}
    con, L = [], []; d_ = cfg / 'mau'
    for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')):
        f = p.stem; v = plan.get(f) or {}
        if chi and f not in chi or (pkg / 'fig' / f'{f}.tex').exists() or str(v.get('cat')) not in ('None', 'dung', 'tay') or v.get('giu_goc') or 'ảnh chụp' in str(v.get('goi_y')) or re.search(r'việc 2\b', str(v.get('goi_y'))): continue
        con.append(f); c = chon(KH.van_dang(p), de.get(f, ''), kho)
        if not c: continue
        s, k, m = c; d_.mkdir(parents=True, exist_ok=True); kh = m.get('khai')
        for q in (d_ / f'{f}.yaml', d_ / f'{f}.tex'): q.unlink(missing_ok=True)
        dau = f'MẪU cho {f}: {m["nguon"]} (đã duyệt, giống {s:.2f}) — hình của ĐỀ KHÁC: thay số liệu, tên điểm theo đề đang làm'
        if kh:
            px = '; số px (tu_do, chu, goc_px) là của ảnh cũ, không chép' if re.search(r'tu_do|goc_px|chu:', yaml.safe_dump(kh)) else ''
            (d_ / f'{f}.yaml').write_text(f'# {dau}{px}\n' + yaml.safe_dump({f: kh}, allow_unicode=True, sort_keys=False, width=200), encoding='utf-8')
        else: (d_ / f'{f}.tex').write_text(f'% {dau}\n' + m['tex'].strip() + '\n', encoding='utf-8')
        L.append(f'- {f} ~ {m["nguon"]} ({DANG.get(dang_hinh(m), "cùng dáng")}, giống {s:.2f}) -> mau/{f}.' + ('yaml: chép khối vào dung.yaml (figplan `cat: dung`), sửa theo đề' if kh else f'tex: chép sang tay/{f}.tex, sửa theo đề (figplan `cat: tay`, `file: tay/{f}.tex`)' if s >= .85 else 'tex: chỉ tham khảo cách bố trí, nét khuất, chỗ đặt nhãn'))
    R = nhac(con, de) if con else []
    if not L and not R: return
    d_.mkdir(parents=True, exist_ok=True)
    (d_ / 'DOC_TRUOC.md').write_text('# Đọc trước khi vẽ (máy sinh từ kho hình đã duyệt)\n' + ('\n## Người dùng từng chê — đừng lặp lại\n' + '\n'.join(R) + '\n' if R else '') + ('\n## Hình đã duyệt gần nhất\n' + '\n'.join(L) + '\n' if L else ''), encoding='utf-8')
    print(f'MẪU TỪ KHO: {len(L)}/{len(con)} hình có mẫu gần giống, {len(R)} lời nhắc -> đọc {d_ / "DOC_TRUOC.md"} trước khi vẽ')


def soi(pkg, figs=None):
    n = 0
    for p in sorted((pkg / 'fig').glob('FIG*.tex')):
        if (figs and p.stem not in figs) or not re.fullmatch(r'FIG\d+', p.stem): continue
        x = soi_tex(p.read_text(encoding='utf-8'))
        if x: n += 1; print(f'NHÃN XA {p.stem}: {in_soi(x)}')
    if n: print(f'  {n} hình: nhìn lại trước khi gửi; nhãn đặt vậy vì chật thì phóng to hình (cảnh báo, không chặn)')


def nhom(pkg, cfg, f, tex=None, toi_da=8):
    """hình cùng nhóm với hình bị chê: cùng bản vẽ, cùng dáng, hoặc gần như cùng bộ nhãn -> [(xếp hạng, nơi, tên)]"""
    import kho_hinh as KH; q = pkg / 'fig' / f'{f}.tex'; t = tex or (q.read_text(encoding='utf-8') if q.exists() else '')
    goc = next(iter((pkg / 'media' / 'fig').glob(f'{f}.*')), None); vt = KH.van_dang(goc) if goc else ''; A = ten_nhan(t); ban = KH.ban_chu(t); ra = []

    def xet(noi, ten, t2, vt2):
        B = ten_nhan(t2); g = _giong(vt, {'vt': vt2}); j = len(A & B) / (len(A | B) or 1); y = KH.ban_chu(t2) == ban and bool(ban.strip())
        if y or g >= .9 or (j >= .7 and len(A) >= 6 and (g >= .6 or any(re.search(VEC, x) for x in A & B))): ra.append((not y, not soi_tex(t2), -max(g, j), noi, ten, soi_tex(t2)))
    for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')):
        r = pkg / 'fig' / f'{p.stem}.tex'
        if p.stem != f and r.exists(): xet('gói', p.stem, r.read_text(encoding='utf-8'), KH.van_dang(p))
    for k, e, m in _kho(): xet('kho', f'{m["nguon"]} [{k}]', m['tex'], e.get('vt', ''))
    ra.sort(key=lambda x: x[:5])
    if ra:
        print(f'CÙNG NHÓM với {f} ({len(ra)} hình' + (f', in {toi_da} hình đầu' if len(ra) > toi_da else '') + ') — xem có cùng lỗi không, sửa một lượt:')
        for y, _, s, noi, ten, x in ra[:toi_da]: print(f'  {noi}: {ten} · {"y hệt" if not y else f"giống {-s:.2f}"}' + (f' · {in_soi(x)}' if x else ''))
        if any(x[3] == 'kho' for x in ra[:toi_da]): print('  hình trong KHO: bản y hệt -> `kho_hinh.py them` tự thay sau khi người dùng duyệt; bản khác -> liệt kê cho người dùng, không tự sửa')
    return ra


def main():
    a = sys.argv[1:]; g = lambda k: a[a.index(k) + 1] if k in a else None
    if a[:1] == ['soi_kho']:
        n = [(m['nguon'], x) for _, _, m in _kho() if (x := soi_tex(m['tex']))]
        for t, x in sorted(n, key=lambda y: y[0]): print(f'{t}: {in_soi(x)}')
        print(f'soi_kho: {len(n)} hình có nhãn xa'); return
    if len(a) < 2 or a[0] not in ('mau', 'soi', 'nhom'): sys.exit(__doc__)
    pkg = pathlib.Path(a[1]); F = next((x.split(',') for x in a[2:] if re.fullmatch(r'FIG\d+(,FIG\d+)*', x)), None)
    if a[0] == 'soi': return soi(pkg, F)
    if not g('--cfg'): sys.exit(__doc__)
    if a[0] == 'mau': return mau(pkg, pathlib.Path(g('--cfg')), F)
    nhom(pkg, pathlib.Path(g('--cfg')), (F or sys.exit('nhom: thiếu tên hình FIG…'))[0])


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    main()
