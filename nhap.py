"""nhap.py — [25a] MÁY VIẾT SẴN bản khai hình phẳng: đọc ảnh (doc_hinh) + câu chữ của đề -> các bước dựng, nét, góc vuông, `kiem`. Model chỉ xem dòng có dấu `?`."""
import sys, pathlib, math, re, itertools
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import doc_hinh as DH
CH = r"(?:[A-Z]'?)"; cr = lambda a, b: (np.conj(a) * b).imag; dot = lambda a, b: (np.conj(a) * b).real


# ---------------------------------------------------------------- đề -> chữ phẳng -> quan hệ
def phang_chu(t):
    """LaTeX của đề -> chữ phẳng: \\hat{ABC} -> goc ABC, \\perp -> ⊥, \\frac{a}{b} -> (a)/(b)"""
    t = re.split(r'\\textbf\{Lời|Hướng~?\s?dẫn|Lời~?\s?giải', t)[0]; t = re.sub(r'(?<!\\)%[^\n]*', '', t).replace('~', ' '); t = re.sub(r'\\multi(?:column|row)\{[^}]*\}|p\{\\dimexpr[^}]*\}|\\dimexpr[^}]*|\\includegraphics(?:\[[^\]]*\])?\{[^}]*\}?|\[FIG[^\]]*\]', ' ', t); t = re.sub(r'\\(?:includegraphics|input|hspace\*?|begin|end)(?:\[[^\]]*\])?\{[^}]*\}(?:\{[^}]*\})?', ' ', t)
    t = re.sub(r'\\(left|right|displaystyle|limits|quad|qquad|centering|par|noindent|,|;|!|:| )', ' ', t); t = re.sub(r'\\(?:text|textbf|textit|mathrm|mathbf|underline)\s*\{((?:[^{}]|\{[^{}]*\})*)\}', r'\1', t); t = re.sub(r'\\(?:text|textbf|textit|mathrm)\s*\{((?:[^{}]|\{[^{}]*\})*)\}', r'\1', t)
    t = re.sub(r"\^\s*\{?\s*(?:\\prime|')\s*\}?|(?<=[A-Z])\s*\\prime\b", "'", t)
    for _ in range(3): t = re.sub(r'\\d?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}', r'(\1)/(\2)', t)
    t = re.sub(r'\\(?:widehat|hat|angle)\s*\{?\s*([A-Z][A-Z\d\' ]*)\}?', lambda m: ' goc ' + m.group(1).replace(' ', '') + ' ', t); t = re.sub(r'\\(?:Delta|triangle)', ' tam giác ', t)
    for a, b in ((r'\\(?:perp|bot)\b', ' ⊥ '), (r'\\(?:parallel|mathbin)\b|//|∥', ' // '), (r'\\cdot|\\times', '*'), (r'\\(?:in)\b', ' ∈ '), (r'\\cap\b', ' ∩ '), (r'\\circ|°', '°'), (r'\^\{([^}]*)\}', r'^\1'), (r'\\[()\[\]]', ' '), (r'\\[A-Za-z]+', ' '), (r'[{}$]', ' ')): t = re.sub(a, b, t)
    t = re.sub(r'\s+', ' ', t); t = re.sub(r"(?<![A-Za-zÀ-ỹ])([A-Z]'?) (?=[A-Z]'?(?![a-zà-ỹ]))", r'\1', t); return t


def de_gan(tex, fig, gan=1100):
    """phần chữ NÓI VỀ hình `fig`: đề của câu chứa hình + đoạn ngay trước hình (sau hình liền trước). Tài liệu dài có hàng chục hình một câu vẫn lấy đúng ý."""
    i = tex.find(fig + '.')
    if i < 0: i = tex.find(fig)
    if i < 0: return ''
    moc = [m.start() for m in re.finditer(r'\\textbf\{[^{}]{0,12}(?:Ví|Bài|Câu|BÀI|CÂU|VÍ)[~ ]|%@ID|\\begin\{(?:cauhoi|baitap|vidu|ex)\}', tex[:i])]; a = moc[-1] if moc else max(0, i - 2500); doan = tex[a:i]
    hinh = [m.end() for m in re.finditer(r'\\(?:includegraphics|input)[^{\n]*\{[^}\n]*\}', doan)]
    sau = tex[i:i + 700]; m = re.search(r'\n', sau); sau = re.split(r'\\(?:includegraphics|input)|\\textbf\{[^{}]{0,12}(?:Ví|Bài|Câu)[~ ]', sau[m.end():] if m else '')[0]
    if len(doan) < 3000: return doan + sau
    dau = doan[:min([1100] + [h for h in hinh if h > 200])]; return dau + '\n' + doan[(hinh[-2] if len(hinh) > 1 else 0):][-gan:]


class De:
    """quan hệ đọc được từ câu chữ của đề"""
    def __init__(s, t):
        HV = 'ÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬĐÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴ'; g_ = re.sub(rf'(?:[A-Z]+[ –-]+)*(?:[A-Z]*[{HV}][A-Z{HV}]*[ –-]*)(?:[A-Z{HV}]{{2,}}[ –-]*)*|\b[IVX]+[.)](?= )|\b(?:BTVN|SGK|SBT|TH|GT|KL|HD|CMR)\b', ' ', t)      # tiêu đề chữ hoa không phải tên điểm
        s.t = t; s.thu = {}; s.vuong, s.tdiem, s.giao, s.ttuyen, s.dkinh, s.song, s.cao, s.pgiac, s.tam3, s.dx = [], {}, {}, set(), [], [], [], [], [], {}
        for m in re.finditer(r"(?<![a-zà-ỹ])[A-Z]'?(?:_?\d)?(?![a-zà-ỹ])", g_): s.thu.setdefault(m.group(0), m.start())
        c = lambda x: re.findall(CH, x); D = rf'{CH}{CH}(?!\w)'
        for m in re.finditer(rf'({D})\s*(?:⊥|vuông góc(?: với)?)\s*(?:đường thẳng |cạnh |đoạn )?({D})(?:\s*(?:tại|\()\s*({CH})(?!\w))?', t): s.vuong.append((c(m[1]), c(m[2]), m[3]))
        for m in re.finditer(rf'({CH})\s*(?:là|lần lượt là)?\s*(?:là )?(?:các )?trung điểm (?:của )?(?:các )?(?:đoạn thẳng |đoạn |cạnh |dây |dây cung |bán kính )*({D})', t): s.tdiem[m[1]] = c(m[2])
        for m in re.finditer(rf'((?:{CH}(?:\s*[,;]\s*|\s+và\s+))+{CH})\s*(?:lần lượt|theo thứ tự)?\s*(?:lần lượt )?là (?:các )?trung điểm (?:của )?(?:các )?(?:đoạn thẳng |đoạn |cạnh |dây )*((?:{D}\s*(?:[,;]|và)?\s*)+)', t):
            for a, b in zip(c(m[1]), re.findall(D, m[2])): s.tdiem.setdefault(a, c(b))
        for m in re.finditer(rf'trung điểm (?:{CH}) (?:của )?(?:đoạn thẳng |đoạn |cạnh )?({D})', t): s.tdiem.setdefault(c(m[0])[0], c(m[1]))
        for m in re.finditer(rf'tam giác(?: [a-zà-ỹ]+){{0,2}} ({CH}{CH}{CH})(?!\w)', t): s.tam3.append(c(m[1]))
        tg = s.tam3[0] if s.tam3 else None
        for m in re.finditer(rf'đường cao ((?:{CH}{CH}\s*(?:[,;]|và)?\s*)+)', t):
            for d in re.findall(rf'({CH})({CH})(?!\w)', m[1]):
                if tg and d[0] in tg: s.vuong.append((list(d), [x for x in tg if x != d[0]], d[1]))
        for m in re.finditer(rf'phân giác(?: trong| ngoài)?(?: của)?(?: goc| góc)? ({CH})({CH})(?!\w)', t): s.pgiac.append((m[1], m[2]))
        for m in re.finditer(rf'(?:đường kính|kính) ({CH})({CH})(?!\w)', t): s.dkinh.append((m[1], m[2]))
        for m in re.finditer(rf'({CH})({CH}) là (?:một )?đường kính', t): s.dkinh.append((m[1], m[2]))
        for m in re.finditer(rf'({D})\s*(?://|song song(?: với)?)\s*(?:đường thẳng |cạnh )?({D})', t): s.song.append((c(m[1]), c(m[2])))
        for m in re.finditer(r'tiếp tuyến(?: chung)?[^.;:]{0,60}', t):
            for d in re.findall(rf'(?<!\w)({CH})({CH})(?!\w)', m[0]): s.ttuyen.add(frozenset(d))
        for m in re.finditer(rf'((?:[^.;]|\.(?=\S)){{0,150}}?)(?:cắt|giao|gặp)[^.;]{{0,90}}? (?:tại|ở|là)(?: điểm| các điểm| hai điểm| E)?(?: thứ hai)?(?: lần lượt)?(?: là)? ((?:{CH}(?:\s*[,;]\s*|\s+và\s+)?)+)', t):
            for p in c(m[2]): s.giao.setdefault(p, set()).update(frozenset(d) for d in re.findall(rf'(?<!\w)({CH})({CH})(?!\w)', m[0]))
        for m in re.finditer(rf'({CH}) là giao (?:điểm )?(?:của )?([^.;]{{0,60}})', t): s.giao.setdefault(m[1], set()).update(frozenset(d) for d in re.findall(rf'(?<!\w)({CH})({CH})(?!\w)', m[2]))
        for m in re.finditer(rf'({CH}) (?:là điểm )?đối xứng (?:với |của )?(?:điểm )?({CH}) qua (?:điểm |đường thẳng )?({CH}{{1,2}})(?!\w)', t): s.dx[m[1]] = (m[2], c(m[3]))

    def kiem(s, ten, tr):
        """các tính chất đề cho / phải chứng minh, viết theo cú pháp `kiem`"""
        t = s.t; ds = []; c = lambda x: re.findall(CH, x); D = rf'{CH}{CH}(?!\w)'; them = lambda q: ds.append(q) if q not in ds else None
        for a, b, _ in s.vuong: them(f'{"".join(a)} vuong {"".join(b)}')
        for m, d in s.tdiem.items(): them(f'{m} = trung_diem {"".join(d)}')
        for a, b in s.song: them(f'{"".join(a)} // {"".join(b)}')
        for m in re.finditer(rf'(?:tứ giác|ngũ giác|lục giác) ({CH}{CH}{CH}{CH}(?:{CH}){{0,2}})(?!\w)[^.;:]{{0,25}}nội tiếp', t): them(' '.join(c(m[1])) + ' cung_tron')
        for m in re.finditer(rf'((?:{CH}\s*[,;]\s*){{2,5}}{CH}|(?:{CH}\s*[,;]\s*){{2,5}}{CH}\s*(?:và|[,;])\s*{CH}) (?:cùng )?(?:thuộc|nằm trên|cùng thuộc|cùng nằm trên)[^.;]{{0,14}}đường tròn', t):
            if len(c(m[1])) >= 4: them(' '.join(c(m[1])) + ' cung_tron')
        for m in re.finditer(rf'((?:{CH}\s*(?:[,;]|và)\s*){{2,4}}{CH}) thẳng hàng', t): them(' '.join(c(m[1])) + ' thang_hang')
        for m in re.finditer(rf'tam giác ({CH})({CH})({CH}) vuông (?:cân )?(?:tại|ở) ({CH})', t): x = [q for q in m.groups()[:3] if q != m[4]]; them(f'{m[4]}{x[0]} vuong {m[4]}{x[-1]}')
        for m in re.finditer(rf'tam giác ({CH})({CH})({CH}) (?:vuông )?cân (?:tại|ở) ({CH})', t): x = [q for q in m.groups()[:3] if q != m[4]]; them(f'{m[4]}{x[0]} = {m[4]}{x[-1]}')
        dg = lambda m: c(m[1]) if len(set(c(m[1]))) == len(c(m[1])) else []
        for m in re.finditer(rf'tam giác (?:nhọn |cân )?đều ({CH}{CH}{CH})(?!\w)|tam giác ({CH}{CH}{CH}) đều', t): a, b, e = c(m[1] or m[2]); them(f'{a}{b} = {b}{e}'); them(f'{b}{e} = {a}{e}')
        for ten_h, r_ in (('hình vuông', 'cv'), ('hình chữ nhật', 'v'), ('hình thoi', 'c'), ('hình bình hành', '')):
            for m in re.finditer(rf'{ten_h} ({CH}{CH}{CH}{CH})(?!\w)', t):
                if len(dg(m)) != 4: continue
                a, b, e, f = dg(m); them(f'{a}{b} // {e}{f}'); them(f'{b}{e} // {a}{f}')
                if 'c' in r_: them(f'{a}{b} = {b}{e}')
                if 'v' in r_: them(f'{a}{b} vuong {b}{e}')
        for m in re.finditer(rf'(?:ngũ giác|lục giác|bát giác|đa giác|tứ giác) đều ((?:{CH}){{4,10}})(?!\w)', t):
            q = dg(m); [them(f'{x}{y} = {y}{z}') for x, y, z in zip(q, q[1:], q[2:])]; them(' '.join(q) + ' cung_tron') if len(q) >= 4 else None
        for m in re.finditer(rf'goc ({CH}{CH}{CH}) ?= ?(\d+(?:[.,]\d+)?) ?\^? ?(?:°|độ|0\b)', t): them(f'goc {m[1]} = {m[2].replace(",", ".")}')
        for m in re.finditer(rf'({D})[^.;,]{{0,12}} là tiếp tuyến[^.;]{{0,20}}\(\s*({CH})\s*\)', t): them(f'{m[1]} tiep_xuc ({m[2]})')
        G = r"goc [A-Z]'?[A-Z]'?[A-Z]'?"; N = rf"(?:\d+ ?\*? ?)?(?:{CH}{CH}(?:\^2|²)?|R(?:\^2)?)(?!\w)"; V = rf"\(?{N}(?: ?[*/.] ?{N}|\)|/\()*(?: ?/ ?\d+)?\)?"
        for m in re.finditer(rf'(?<![\w*/^+)-])(?:{G}(?: ?= ?{G})+|{V}(?: ?= ?{V})+)(?! ?[+*/-])', t):
            q = re.sub(r'\s+', ' ', m[0]).strip(' .*/'); q = re.sub(r"(?<=[A-Z'\d])\.(?=[A-Z])", '*', q)
            q = re.sub(rf'\(({CH}{CH}(?:\^2)?)\)', r'\1', q)
            if re.search(r'goc [^=]+= ?\d', q): continue
            if q.count('(') == q.count(')') and 'R' not in q: them(q)
        import phang; ra = []
        for q in ds:
            if '= trung_diem' in q: m, d = q.split(' = trung_diem '); x, y = c(d); q = f'{m}{x} = {m}{y}'
            x = set(re.findall(CH, re.sub(r'\([A-Z]\)', '', q))) | set()
            if x <= set(ten) and all(k in tr for k in re.findall(r'\(([A-Z])\)', q) if 'tiep' in q): ra.append(q)
        return ra


# ---------------------------------------------------------------- ảnh -> điểm có tên, đường
class Hinh: pass


def _chu_so():
    d = np.load(pathlib.Path(__file__).resolve().parent / 'doc_hinh_chu.npz'); return d['W'].astype(np.float32), d['b'].astype(np.float32), [str(x) for x in d['L']]


def _hop_de(tn, ds, C, V, de):
    """chữ nằm giữa hai điểm, chữ mờ: chọn cách gán làm ĐÚNG nhiều câu của đề nhất (vuông góc, trung điểm, thẳng hàng, nội tiếp, tỉ số…)"""
    import phang
    B = phang.Dung([]); q = [x for x in de.kiem([t for t in de.thu], {}) if '(' not in re.sub(r'\)/\(|^\(|\)$', '', x)]; kho = {}
    if not q: return tn
    can = {x: set(re.findall(CH, x)) for x in q}
    def diem(g):                                                         # g: {i chữ: (đỉnh, tên)}
        P = {t: V[j][0] for j, t in g.values()}; s = -sum(0.35 * C[i, j] - 0.55 * max(ds[i][5].get(t, -9), -9) for i, (j, t) in g.items())
        for x in q:
            if not can[x] <= P.keys(): s -= 0.25; continue
            k = (x, *[P[t] for t in sorted(can[x])])
            if k not in kho:
                B.P = P
                try: kho[k] = max(map(abs, phang.lech(x, B, 1.0)))
                except Exception: kho[k] = 9
            s += 1.0 if kho[k] < 0.035 else 0.2 if kho[k] < 0.07 else -1.0
        return s
    ng = {id(t): i for i, t in enumerate(ds)}; g = {ng[id(t)]: (j, t[1]) for j, t in tn.items()}
    if len({t for _, t in g.values()}) < len(g):                         # trùng tên: giữ chữ rõ nhất
        for t in {t for _, t in g.values()}:
            k = sorted([i for i in g if g[i][1] == t], key=lambda i: -ds[i][2])
            for i in k[1:]: j = g[i][0]; o = next((x for x in ds[i][4] if x != '-' and x not in {y for _, y in g.values()} and x in de.thu), None); g.pop(i) if o is None else g.__setitem__(i, (j, o))
    tot = diem(g)
    for _ in range(12):
        hay = None
        for i in range(len(ds)):
            js = [int(j) for j in np.argsort(C[i])[:4] if C[i, j] < 5.5]; ts = [ds[i][1]] + [t for t in ds[i][4][:3] if t in de.thu and t != ds[i][1]]
            for j in js:
                for t in ts:
                    if g.get(i) == (j, t): continue
                    h = dict(g); a = next((k for k, x in g.items() if x[0] == j and k != i), None); b = next((k for k, x in g.items() if x[1] == t and k != i), None)
                    if a is not None:
                        if i in g and C[a, g[i][0]] < 6: h[a] = (g[i][0], g[a][1])
                        else: h.pop(a)
                    if b is not None and b in h:
                        if i in g and g[i][1] in ds[b][4]: h[b] = (h[b][0], g[i][1])
                        else: h.pop(b)
                    h[i] = (j, t); d = diem(h) + 0.9 * (len(h) - len(g))
                    if d > tot + 0.15 and (hay is None or d > hay[0]): hay = (d, h)
        if hay is None: break
        g = hay[1]; tot = diem(g)
    return {j: (ds[i][0], t, ds[i][2] if t == ds[i][1] else -0.8, ds[i][3], ds[i][4], ds[i][5], ds[i][6]) for i, (j, t) in g.items()}


def doc(im, de):
    import cv2
    """-> Hinh: P {tên: z}, duong [(u, c, [(tên, t)], [(t0, t1, đứt)])], tron, w (tọa độ trên ảnh cỡ CO)"""
    R = DH.doc_net(im); H = Hinh(); H.thu = []; H.R = R; H.canh = []; S = [list(s) for s in R.doan]
    # gạch chéo: ≥ 7 đoạn song song cách đều
    g = np.array([np.angle((s[1] - s[0]) ** 2) / 2 for s in S]) if S else np.zeros(0); bo = set()
    for i in range(len(S)):
        q = [j for j in range(len(S)) if abs(math.sin(g[j] - g[i])) < 0.02]
        if len(q) >= 9: bo |= {j for j in q if abs(S[j][1] - S[j][0]) < 0.45 * DH.CO}
    if bo: S = [s for i, s in enumerate(S) if i not in bo]; H.canh.append('có miền gạch chéo: khai `to`')
    a_ = R.im.astype(int); nen = np.median(a_.reshape(-1, 3)[a_.reshape(-1, 3).min(1) > 200], axis=0) if (a_.min(2) > 200).any() else np.array([255] * 3); khac = (np.abs(a_ - nen).max(2) > 22) & (a_.max(2) > 95)      # miền tô: mảng màu/xám rộng, không phải nét
    if cv2.erode(khac.astype(np.uint8), np.ones((13, 13), np.uint8)).sum() > 0.006 * khac.size: H.canh.append('có miền tô màu trên gốc: khai `to ABCD`')
    T = [(c, r, dt) for i, (c, r, dt, ph) in enumerate(R.tron) if r > 0.045 * DH.CO and not (dt and any(j != i and abs(c - b[0]) + abs(r - b[1]) < 26 and b[3] > ph for j, b in enumerate(R.tron)))]; H.cung = [(c, r, dt, hit) for c, r, l, hit, dt in R.cung if r * l * 6.28 > 0.15 * DH.CO and not any(abs(c - a[0]) < 12 and abs(r - a[1]) < 12 for a in T)]
    m3 = cv2.dilate(R.M.muc.astype(np.uint8), np.ones((3, 3), np.uint8)); co_m = lambda z: (z.real > 0) & (z.real < R.M.W - 1) & (z.imag < 0) & (z.imag > 1 - R.M.H) & (m3[np.clip(np.round(-z.imag).astype(int), 0, R.M.H - 1), np.clip(np.round(z.real).astype(int), 0, R.M.W - 1)] > 0)
    for c, r, l, hit, dt in list(R.cung):                                # vòng nét đứt đọc được từng khúc: khớp lại bằng mọi mực còn lại; phủ đều quanh vòng -> cả đường tròn
        if r * l * 6.28 < 0.15 * DH.CO or any(abs(c - a[0]) < 16 and abs(r - a[1]) < 16 for a in T): continue
        g_ = np.exp(2j * np.pi * np.arange(240) / 240); of = np.arange(-16, 17, 4.0)
        for bc in (1.0, 0.3):
            C_ = (c + (of[:, None] + 1j * of[None, :]) * bc).ravel(); R_ = r + np.arange(-12, 13, 3.0) * bc; Z = C_[:, None, None] + R_[None, :, None] * g_[None, None, :]; h_ = co_m(Z).mean(2); a, b = np.unravel_index(h_.argmax(), h_.shape); c, r = complex(C_[a]), float(R_[b])
        h_ = co_m(c + r * g_); z = c + r * g_; ngo = np.ones(len(z), bool)
        for a, b, *_ in S:                                               # mực của đoạn thẳng cắt ngang không tính là mực của vòng
            if abs(abs(a - c) - r) < 7 and abs(abs(b - c) - r) < 7 and abs(b - a) < 0.8 * r: continue
            u = (b - a) / abs(b - a); t = dot(u, z - a); ngo &= ~((np.abs(cr(u, z - a)) < 5) & (t > -4) & (t < abs(b - a) + 4))
        if ngo.mean() > 0.5 and h_[ngo].mean() > 0.42 and h_.mean() > 0.42 and h_.reshape(12, 20).any(1).all() and not any(abs(c - a[0]) < 16 and abs(r - a[1]) < 16 for a in T): T.append((c, r, bool(h_.mean() < 0.86)))
    def rieng(c, r_, hit):                                              # mực của cung KHÔNG nằm trên đoạn thẳng nào
        w_ = np.tile(hit.astype(np.uint8), 2)[None]; w_ = cv2.morphologyEx(w_, cv2.MORPH_CLOSE, np.ones((1, max(5, int(30 / r_ * len(hit) / 6.28))), np.uint8))[0]; g = np.nonzero(w_)[0]; g = max(np.split(g, np.nonzero(np.diff(g) > 1)[0] + 1), key=len) if len(g) else g; g = g[:len(hit)] * 2 * np.pi / len(hit); z = c + r_ * np.exp(1j * g); ok = np.ones(len(z), bool)
        for c2, r2, _ in T: ok &= ~(np.abs(np.abs(z - c2) - r2) < 7)
        for a, b, *_ in S:
            if abs(abs(a - c) - r_) < 7 and abs(abs(b - c) - r_) < 7 and abs(b - a) < 0.8 * r_: continue      # mẩu của chính cung này
            u = (b - a) / abs(b - a); t = dot(u, z - a); ok &= ~((np.abs(cr(u, z - a)) < 6) & (t > -4) & (t < abs(b - a) + 4))
        mu = co_m(z); return ok.sum() * 2 * np.pi * r_ / len(hit) if ok.any() and ok.mean() > 0.4 and mu[ok].mean() > 0.45 else 0
    H.cung = [a for a in H.cung if not any(abs(a[0] - b[0]) < 26 and abs(a[1] - b[1]) < 26 for b in T)]
    H.cung = [a for a in H.cung if rieng(a[0], a[1], a[3]) > max((0.3 if a[2] else 0.12) * DH.CO, 0.35 * a[1])]
    H.cung = [a for i, a in enumerate(H.cung) if not any(abs(a[0] - b[0]) < 26 and abs(a[1] - b[1]) < 26 for b in H.cung[:i])]; T += [(c, r, dt) for c, r, dt, _ in H.cung]
    def day_that(s, c, r):                                               # dây cung ngắn: có mực trên dây VÀ trên cung, giữa hai nét hở
        m_ = R.M.muc; cm = lambda z: m_[np.clip(np.round(-z.imag).astype(int), 0, R.M.H - 1), np.clip(np.round(z.real).astype(int), 0, R.M.W - 1)] > 0
        z = s[0] + (s[1] - s[0]) * np.linspace(0.3, 0.7, 15); tam = (z - c) / np.abs(z - c); xa = r - np.abs(z - c)
        return xa.mean() > 2.6 and cm(z).mean() > 0.8 and cm(c + tam * r).mean() > 0.8 and cm(z + tam * (xa / 2)).mean() < 0.6
    sat_ = [s for s in S if any(abs(abs(s[0] - c) - r) < 5 and abs(abs(s[1] - c) - r) < 5 and 0.05 * DH.CO < abs(s[1] - s[0]) < min(0.16 * DH.CO, 0.75 * r) and not day_that(s, c, r) for c, r, _ in T)]
    S = [s for s in S if not any(abs(abs(s[0] - c) - r) < 5 and abs(abs(s[1] - c) - r) < 5 and abs(s[1] - s[0]) < min(0.16 * DH.CO, 0.75 * r) and abs(abs((s[0] + s[1]) / 2 - c) - r) < 5 and not day_that(s, c, r) for c, r, _ in T)]      # mẩu cung đọc nhầm thành đoạn
    # gộp thẳng hàng -> đường
    D = []
    for a, b, dt, p in sorted(S, key=lambda s: -abs(s[1] - s[0])):
        if a.real > b.real: a, b = b, a
        L = abs(b - a); u = (b - a) / L; k = next((d for d in D if abs(cr(d[0], a - d[1])) < 4.5 + 0.004 * L and abs(cr(d[0], b - d[1])) < 4.5 + 0.004 * L and abs(cr(d[0], u)) < 0.035), None)
        if k is None: D.append([u, a, [[0.0, L, dt]]])
        else:
            t = sorted((dot(k[0], a - k[1]), dot(k[0], b - k[1]))); ok = next((x for x in k[2] if t[0] <= x[1] + (38 if dt and x[2] else 4) and t[1] >= x[0] - (38 if dt and x[2] else 4) and (min(t[1], x[1]) - max(t[0], x[0]) > 0.6 * (t[1] - t[0]) or x[2] == dt)), None)
            if ok: ok[0], ok[1] = min(ok[0], t[0]), max(ok[1], t[1]); ok[2] = ok[2] and dt
            else: k[2].append([t[0], t[1], dt])
    def trung(d):                                                        # nét kép đọc hai lần: nằm sát dọc một nét dài hơn
        a, b = d[1] + d[0] * d[2][0][0], d[1] + d[0] * d[2][-1][1]; L = abs(b - a)
        for f in D:
            if f is d or abs(cr(f[0], d[0])) > 0.12: continue
            t = sorted((dot(f[0], a - f[1]), dot(f[0], b - f[1])))
            if max(abs(cr(f[0], a - f[1])), abs(cr(f[0], b - f[1]))) < 8 and any(x[0] - 6 < t[0] and t[1] < x[1] + 6 and x[1] - x[0] > 1.15 * L for x in f[2]): return True
        return False
    D = [d for d in D if not trung(d)]
    for d in D:                                                          # tiếp tuyến: kéo mút tới tiếp điểm
        for c, r, _ in T:
            h = cr(d[0], c - d[1])
            if abs(abs(h) - r) < 5:
                t = dot(d[0], c - d[1])
                for x in d[2]:
                    if 0 < t - x[1] < 0.16 * DH.CO: x[1] = t
                    elif 0 < x[0] - t < 0.16 * DH.CO: x[0] = t
    muc = cv2.dilate(R.M.muc.astype(np.uint8), np.ones((3, 3), np.uint8)); co = lambda z: muc[np.clip(np.round(-z.imag).astype(int), 0, muc.shape[0] - 1), np.clip(np.round(z.real).astype(int), 0, muc.shape[1] - 1)].mean()
    # ứng viên đỉnh: (z, loại) loại 3 = mút, 2 = giao, 1 = tâm/chấm
    V = []; tai = lambda d, t: d[1] + d[0] * t; e = 0.026 * DH.CO
    for i, d in enumerate(D):
        for f in D[:i]:
            q = cr(d[0], f[0])
            if abs(q) < 0.05: continue
            t = cr(f[1] - d[1], f[0]) / q; z = tai(d, t); s = dot(f[0], z - f[1])
            ea, eb = [min([max(x[0] - v, v - x[1], 0) for x in y[2]]) for y, v in ((d, t), (f, s))]
            if ea < e and eb < e: mut = min([min(abs(x[0] - v), abs(x[1] - v)) for y, v in ((d, t), (f, s)) for x in y[2]]) < 1.1 * e; V.append([z, 3 if mut else 2])
        for c, r, _ in T:
            h = cr(d[0], c - d[1])
            if abs(h) > r + 5: continue
            t0 = dot(d[0], c - d[1]); w = math.sqrt(max(r * r - h * h, 0)); ts = [t0] if abs(h) > r - 5 else [t0 - w, t0 + w]
            for t in ts:
                if min([max(x[0] - t, t - x[1], 0) for x in d[2]]) < e: V.append([tai(d, t), 3 if min([min(abs(x[0] - t), abs(x[1] - t)) for x in d[2]]) < e else 2])
    for d in D:                                                          # hai nét chập nhau trước khi tới đỉnh: kéo mút tới đỉnh nếu còn mực
        for x in d[2]:
            for k, g in ((0, -1), (1, 1)):
                if any(abs(v[0] - tai(d, x[k])) < e for v in V): continue
                q = [t for v in V if v[1] == 3 and abs(cr(d[0], v[0] - d[1])) < 5 for t in [dot(d[0], v[0] - d[1])] if 0 < (t - x[k]) * g < 0.09 * DH.CO and co(tai(d, np.linspace(x[k], t, 15))) > 0.85]
                if q: x[k] = min(q, key=lambda t: abs(t - x[k]))
    for d in D:                                                          # mút lấn vào chữ: cắt về giao điểm ngoài cùng
        g_ = sorted(dot(d[0], v[0] - d[1]) for v in V if abs(cr(d[0], v[0] - d[1])) < 4)
        for x in d[2]:
            q = [t for t in g_ if x[0] - e < t < x[1] + e]
            if len(q) >= 2 and q[-1] - q[0] > 0.5 * (x[1] - x[0]):
                if 0 < x[1] - q[-1] < 0.06 * DH.CO: x[1] = q[-1]
                if 0 < q[0] - x[0] < 0.06 * DH.CO: x[0] = q[0]
    for d in D:
        for x in d[2]:
            for t in x[:2]:
                if not any(abs(v[0] - tai(d, t)) < 1.25 * e for v in V): V.append([tai(d, t), 3.5])          # mút tự do
    for c, r, _ in T: V.append([c, 1])
    for z in R.cham: V.append([z, 1.2])
    for z in R.cham_net:
        if not any(abs(v[0] - z) < 20 for v in V) and not any(x - 3 < z.real < x + a + 3 and y - 3 < -z.imag < y + b + 3 for _, x, y, a, b, _v in R.chu): V.append([z, 1.3])
    cum = []
    for z, l in sorted(V, key=lambda v: (-(v[1] == 3), v[1] != 2, v[1])):
        k = next((q for q in cum if abs(np.mean(q[0]) - z) < (10 if l != 1.2 else 7)), None)
        if k is None: cum.append([[z], l])
        else: k[0].append(z); k[1] = max(k[1], l) if l < 3.4 else k[1]
    V = [(complex(np.mean(q[0])) if len(q[0]) < 3 else complex(np.median([z.real for z in q[0]]), np.median([z.imag for z in q[0]])), q[1]) for q in cum]
    for i, (z, l) in enumerate(V):                                       # tâm đường tròn: lấy đúng tâm
        for c, r, _ in T:
            if abs(c - z) < 9: V[i] = (c, max(l, 1.5))
    # chữ -> tên
    W, b0, L = _chu_so(); so = [i for i, c in enumerate(R.chu) if max(c[3], c[4]) >= 11]; H.V = V; H.D, H.T = D, T; tn = {}
    ds = []
    if so and V:
        X = np.array([DH.dac_trung(DH.cat_chu(R, i)) for i in so]); lo = X @ W.T + b0; g0 = lo - lo.max(1, keepdims=True); g0 = g0 - np.log(np.exp(g0).sum(1, keepdims=True))
        for j, t in enumerate(L):
            if t in de.thu: lo[:, j] += 2.4
            elif len(de.thu) <= 3 and t in 'ABCDEFHIKMNOPQ': lo[:, j] += 1.2
        lo -= lo.max(1, keepdims=True); lp = lo - np.log(np.exp(lo).sum(1, keepdims=True)); cao = np.median([R.chu[i][4] for i in so if not R.chu[i][5]] or [20])
        ds = []; H.thu = []
        for a, i in enumerate(so):
            q = R.chu[i]; e_ = np.exp(g0[a]); H.thu.append((complex(q[1] + q[3] / 2, -q[2] - q[4] / 2), q[5], ' '.join(f'{L[k]} {e_[k]:.0%}' for k in np.argsort(-e_)[:3] if e_[k] > 0.08 and L[k] != '-')))
            _, x, y, w, h, vach = R.chu[i]
            if h < 0.6 * cao or h > 1.7 * cao: continue
            j = int(lp[a].argmax())
            if vach != 1:                                                # chấm tròn đặc to, không phải chữ
                o = DH.cat_chu(R, i)
                if 2 * cv2.distanceTransform(np.pad(o, 1).astype(np.uint8), cv2.DIST_L2, 5).max() > 0.66 * max(w, h): continue
            if vach == 1:                                                # chữ I hay một mẩu nét đứt? nét đứt có mẩu khác thẳng hàng ngay cạnh
                o = np.array([complex(c[1] + c[3] / 2, -c[2] - c[4] / 2) for q, c in enumerate(R.chu) if q != i and c[5] == 1 and abs(c[4] - h) < 0.4 * h] or [1e6]); z0 = complex(x + w / 2, -(y + h / 2))
                if abs(o - z0).min() < 2.6 * h or h < 0.75 * cao or w > 0.7 * h: continue
            if L[j] == '-' or (len(de.thu) > 3 and L[j] not in de.thu and g0[a, j] < -1.2) or (vach == 1 and L[j] != 'I') or (vach == 1 and 'I' not in de.thu) or (vach == 2 and lp[a, j] < -1.2): continue
            z = complex(x + w / 2, -(y + h / 2)); t_ = L[j]
            if vach != 1 and x + w + 3 < R.M.W and y + 3 < R.M.H:       # dấu phẩy trên: A'
                o = R.M.muc[max(0, y - round(0.25 * h)):y + round(0.4 * h), x + w + 1:x + w + 2 + round(0.4 * h)]; n_, _l, s_, _c = cv2.connectedComponentsWithStats(o.astype(np.uint8), connectivity=8)
                if any(0.12 * h < s_[q][3] < 0.55 * h and s_[q][2] < 0.35 * h and s_[q][0] > 0 for q in range(1, n_)): R.phay = getattr(R, 'phay', set()) | {i}
            ds.append((z, L[j], float(lp[a, j]), h, [L[k] for k in np.argsort(-lp[a])[:5] if lp[a, k] > -6], {L[k]: float(lp[a, k]) for k in range(len(L))}, i in getattr(R, 'phay', set())))
        if ds:
            from scipy.optimize import linear_sum_assignment
            kc = lambda z, v, h: max(abs((z - v).real) - 0.35 * h, 0) + max(abs((z - v).imag) - 0.45 * h, 0)
            bac = [sum(abs(cr(d[0], v - d[1])) < 5 and min(max(x[0] - dot(d[0], v - d[1]), dot(d[0], v - d[1]) - x[1]) for x in d[2]) < e for d in D) + sum(abs(abs(v - c) - r) < 5 for c, r, _ in T) + sum(abs(v - q) < 7 for q in R.cham) for v, _ in V]
            C = np.array([[kc(z, v, h) / 12 - 0.45 * min(bac[q] - 2, 2) * (bac[q] > 2) + {3: 0, 3.5: 0.3, 2: 1.0, 1.2: 0.4, 1.3: 0.4, 1.5: 0.3, 1: 0.9}.get(l, 0.5) for q, (v, l) in enumerate(V)] for z, _, _, h, *_ in ds]); C[C > 4.6] = 50; I, J = linear_sum_assignment(C)
            for i, j in zip(I, J):
                if C[i, j] < 50: tn[j] = ds[i]
    if so and V and ds: tn = _hop_de(tn, ds, C, V, de)
    H.tin = {}; H.P, H.ten_goc, H.mo = {}, {}, []; dem = {}; nhieu = len(H.T) >= 2 and any(abs(a[0] - b[0]) > a[1] + b[1] + 8 for a in H.T for b in H.T)      # ảnh gồm nhiều hình rời: cho phép trùng tên
    da = set()
    for j in sorted(tn, key=lambda j: -tn[j][2]):                        # một chữ chỉ một điểm: chữ rõ hơn được giữ, chữ kia lấy khả năng kế tiếp
        t = tn[j]
        if t[1] in da and t[-1] and t[1] + "'" not in da: tn[j] = t = (t[0], t[1] + "'", *t[2:-1], False); da.add(t[1]); continue
        if not nhieu and t[1] in da:
            k = next((x for x in t[4] if x not in da and x != '-' and (x in de.thu or not de.thu)), None)
            if k is None: tn[j] = None; continue
            tn[j] = t = (t[0], k, -2.0, t[3], t[4], t[5], t[6])
        da.add(t[1])
    tn = {j: t for j, t in tn.items() if t}
    dg = {t[0] for t in tn.values()}; H.du = [(z, l, q) for z, l, q, *_ in (ds if so and V else []) if z not in dg]      # chữ đọc được mà chưa gắn điểm nào
    for j in sorted(tn, key=lambda j: (V[j][0].real, -V[j][0].imag)):
        t = tn[j][1]; dem[t] = dem.get(t, 0) + 1; n = t if dem[t] == 1 else f'{t}{dem[t]}'; H.P[n] = V[j][0]; H.ten_goc[n] = t
        if tn[j][2] < -0.7: H.mo.append(n)
        H.tin[n] = tn[j][2]
    for j in tn:                                                         # A' khi đề có A'
        if len(tn[j]) > 5 and tn[j][-1] is True and tn[j][1] + "'" in de.thu:
            n = next((n for n, z in H.P.items() if z == V[j][0]), None); m = tn[j][1] + "'"
            if n and m not in H.P: H.P[m] = H.P.pop(n); H.ten_goc.pop(n); H.ten_goc[m] = m
    H.hop = []
    k = 0; chu_ = [(x + w / 2, y + h / 2, w, h) for i, (_, x, y, w, h, vach) in enumerate(R.chu) if vach != 1 and 0.6 * cao <= h <= 1.7 * cao] if so and V else []; dg = [t[0] for t in tn.values()]
    chu_ = [c for c in chu_ if not any(abs(complex(c[0], -c[1]) - z) < 3 for z in dg)]; sat = set()
    for i, (_, x, y, w, h, vach) in enumerate(R.chu):
        if any(abs(complex(x + w / 2, -(y + h / 2)) - z) < 3 for z in dg): H.hop.append((x, y, w * (1.5 if i in getattr(R, 'phay', set()) else 1), h))
    for x, y, w, h in chu_:
        j = min((j for j in range(len(V)) if j not in tn), key=lambda j: max(abs(V[j][0].real - x) - w / 2, 0) + max(abs(-V[j][0].imag - y) - h / 2, 0), default=None)
        if j is not None and max(abs(V[j][0].real - x) - w / 2, 0) + max(abs(-V[j][0].imag - y) - h / 2, 0) < 24: sat.add(j)
    for j, (z, l) in enumerate(V):
        if j in tn or l < 3 and j not in sat: continue
        k += 1; H.P[f'_{k}'] = z
    for d in D: d.append(sorted([(dot(d[0], z - d[1]), n) for n, z in H.P.items() if abs(cr(d[0], z - d[1])) < 5.5 and min(max(x[0] - dot(d[0], z - d[1]), dot(d[0], z - d[1]) - x[1], 0) for x in d[2]) < 1.3 * e]))
    for t in [t for t in H.P if t[0] == '_']:                            # đầu nét hụt sát một điểm có tên: nối vào điểm đó
        o = [d for d in D if any(n == t for _, n in d[3])]
        if len(o) != 1 or any(abs(abs(H.P[t] - c) - r) < 5 for c, r, _ in T): continue
        x = min((n for n in H.P if n[0] != '_' and not any(n == b for _, b in o[0][3])), key=lambda n: abs(H.P[n] - H.P[t]), default=None)
        if x and abs(H.P[x] - H.P[t]) < 0.045 * DH.CO and abs(cr(o[0][0], H.P[x] - o[0][1])) < 13: o[0][3] = [(a, x if b == t else b) for a, b in o[0][3]]; del H.P[t]
    H.sat = []
    for a, b, *_ in sat_:                                                # chỉ hỏi khi cả hai đầu trúng hai điểm có tên
        q = [next((n for n, z in H.P.items() if n[0] != '_' and abs(z - w) < 14), None) for w in (a, b)]
        if None not in q and q[0] != q[1]: H.sat.append(noi(*q))
    H.D = [d for d in D if len(d[3]) >= 2]; H.k = R.k; return H


# ---------------------------------------------------------------- điểm + đường + đề -> bước dựng
def noi(*t): return '-'.join(t) if any(x[0] == '_' for x in t) else ''.join(t)


def suy(H, de):
    """-> (dung [dòng], nghi [dòng cần model xem], tron_ten). Ưu tiên quan hệ ĐỀ nói; quan hệ chỉ thấy trên ảnh -> dòng có dấu ?"""
    P, D, T = H.P, H.D, H.T; dung, nghi = [], []; S = set(); ten = [t for t in P if t[0] != '_']; thu = lambda t: (de.thu.get(t, 10 ** 6), t); fs = lambda *a: frozenset(a)
    ten.sort(key=thu); phu = [t for t in P if t[0] == '_']; tren = {t: [d for d in D if any(n == t for _, n in d[3])] for t in P}
    # đường tròn: tên + điểm trên nó
    C = {}; k = 0
    for c, r, dt in T:
        q = [t for t in ten if abs(c - P[t]) < 9]; tn = q[0] if q else None
        if tn is None or tn in C: k += 1; tn = f'_c{k}' if k > 1 else '_c'
        C[tn] = [c, r, [t for t in ten + phu if abs(abs(P[t] - c) - r) < 6.5 and t != tn], dt]
    ca = {}                                                              # cách dựng đường tròn: (điểm cần có, lệnh)
    for t, (c, r, q, _) in C.items():
        qq = [x for x in q if x[0] != '_']; dk = next(((a, b) for a, b in de.dkinh if a in qq and b in qq and abs((P[a] + P[b]) / 2 - c) < 9), None)
        if dk is None: dk = next(((a, b) for a, b in itertools.combinations(qq, 2) if abs((P[a] + P[b]) / 2 - c) < 5 and t[0] == '_' and any(x in de.thu for x in (a, b))), None)
        tam = next((x for x in de.tam3 if set(x) <= set(qq)), None)
        trong_ = lambda x: len({cr(P[x[j]] - P[x[i]], c - P[x[i]]) > 0 for i, j in ((0, 1), (1, 2), (2, 0))}) == 1
        nt = next((x for x in de.tam3 if set(x) <= set(P) and trong_(x) and all(abs(abs(cr((P[x[j]] - P[x[i]]) / abs(P[x[j]] - P[x[i]]), c - P[x[i]])) - r) < 6 for i, j in ((0, 1), (1, 2), (2, 0)))), None)
        if dk: ca[t] = (dk, f'duong_kinh {noi(*dk)}')
        elif nt: ca[t] = (tuple(nt), f'noi_tiep {noi(*nt)}')
        elif tam: ca[t] = (tuple(tam), f'ngoai_tiep {noi(*tam)}')
        elif len(qq) >= 3 and (t[0] == '_' or thu(t) > thu(sorted(qq, key=thu)[2])): x = sorted(qq, key=thu)[:3]; ca[t] = (tuple(x), f'ngoai_tiep {noi(*x)}')
        else: ca[t] = None
    coC = set(); k_ = 1 / H.k; xy = lambda z: f'{z.real * k_:.0f} {-z.imag * k_ * H.R.sy:.0f}'
    def lam_tron():
        for t, a in ca.items():
            if t not in coC and a and set(a[0]) <= S: dung.append(f'({t}) = {a[1]}'); coC.add(t); S.add(t) if t in P else None
    def duong_co(F):                                                     # đường qua F đã xác định bởi 2 điểm trong S
        ra = []
        for d in tren[F]:
            q = [(t, n) for t, n in d[3] if n in S and n != F]
            if len(q) >= 2:
                cap = max(itertools.combinations(q, 2), key=lambda c: (sum(fs(c[0][1], c[1][1]) == x for x in de.giao.get(F, ())), -(c[0][1][0] == '_') - (c[1][1][0] == '_'), abs(c[0][0] - c[1][0]) > 0.12 * DH.CO, -max(thu(c[0][1]), thu(c[1][1]))[0])); ra.append((d, cap[0][1], cap[1][1]))
        return ra
    tt = lambda d, c, r: abs(abs(cr(d[0], c - d[1])) - r) < 5
    tuy = {m[1] or m[2] for m in re.finditer(rf'({CH}) (?:là |nằm |thuộc |trên )?(?:một )?(?:điểm )?[^.;,]{{0,30}}(?:bất k[ìỳ]|t[uù][ỳy] ý|di động|thay đổi)|(?:điểm|lấy) ({CH}) (?:bất k|t[uù][ỳy])', de.t)}
    def ung(F):
        """các cách dựng xác định hoàn toàn: [(điểm phạt, có trong đề, lệnh, dòng phụ)]"""
        ra = []; z = P[F]; L = duong_co(F)
        for d, X, Y in L:
            for A in S:                                                  # chân đường vuông góc
                if A in (X, Y, F) or not any(A in [n for _, n in q[3]] for q in tren[F]): continue
                v = z - P[A]; g = abs(dot(v / abs(v), d[0])) if abs(v) > 12 else 1; dd = any((set(a) == {A, F} and len({*b} & {n for _, n in d[3]}) == 2) or (set(b) == {A, F} and len({*a} & {n for _, n in d[3]}) == 2) or f == F and {*a, *b} >= {A} for a, b, f in de.vuong)
                if g < (0.12 if dd else 0 if F in tuy else 0.022): ra.append((g * 40 + (0 if dd else 6), dd, f'{F} = hinh_chieu {A} {noi(X, Y)}', []))
            for a, b in itertools.combinations([n for _, n in d[3] if n in S and n != F], 2):
                m = (P[a] + P[b]) / 2; dd = set(de.tdiem.get(F, ())) == {a, b}
                if abs(m - z) < (12 if dd else 0 if F in tuy else 3.5): ra.append((abs(m - z) / 4 + (-1 if dd else 7), dd, f'{F} = trung_diem {noi(a, b)}', []))
        for (d, X, Y), (f, U, V) in itertools.combinations(L, 2):
            if abs(cr(d[0], f[0])) < 0.08: continue
            g = de.giao.get(F, set()); on = lambda d: any(x <= {n for _, n in d[3]} for x in g); dd = (on(d) + on(f)) >= 1 or any(set(q) <= {n for _, n in w[3]} for w in (d, f) for q in [x for a, b, c_ in de.vuong for x in (a, b)])
            ra.append((1.5 + (0 if on(d) and on(f) else 1.5 if dd else 3), dd or F in de.thu, f'{F} = giao {noi(X, Y)} {noi(U, V)}', []))
        if F in de.dx and de.dx[F][0] in S and set(de.dx[F][1]) <= S: a, b = de.dx[F]; ra.append((-1, True, f'{F} = doi_xung {a} {noi(*b)}', []))
        for t in coC:
            c, r, q, _ = C[t]
            if F not in q: continue
            for d, X, Y in L:
                K = [n for _, n in d[3] if n in S and n in q and n != F and abs(P[n] - z) > 14]
                if not tt(d, c, r): ra.append((1.0 if K else 2.0, F in de.giao or True, f'{F} = giao {noi(X, Y)} ({t}) ' + (f'khac {K[0]}' if K else f'gan {xy(z)}'), []))
            for A in q:
                if A in S and t in S and abs((P[A] + z) / 2 - c) < 7: ra.append((0.5 if any({A, F} == set(x) for x in de.dkinh) else 2.2, any({A, F} == set(x) for x in de.dkinh), f'{F} = doi_xung {A} {t}', []))
            for d in tren[F]:                                            # tiếp điểm kẻ từ điểm ngoài
                if not tt(d, c, r): continue
                for M in [n for _, n in d[3] if n in S and n != F and abs(P[n] - c) > r + 14]:
                    G = next((x for x in q if x != F and x not in S and any(tt(e, c, r) and M in [n for _, n in e[3]] for e in tren[x])), None); h = 2 * dot((c - P[M]) / abs(c - P[M]), z - P[M]) * (c - P[M]) / abs(c - P[M]) - (z - P[M]); G_ = G or f'_{F}2'
                    a, b = (F, G_) if z.imag >= h.imag + P[M].imag else (G_, F); ra.append((-0.5, True, f'{a} {b} = tiep_diem {M} ({t})', [])); break
        # đường chưa có 2 điểm: tiếp tuyến / vuông góc / song song tại một điểm đã có
        M_ = []
        for d in tren[F]:
            if any(e[0] is d for e in L): continue
            for X in [n for _, n in d[3] if n in S and n != F]:
                for t in coC:
                    if X in C[t][2] and tt(d, C[t][0], C[t][1]) and abs(dot(d[0], P[X] - C[t][0])) < 12: M_.append((d, f'_t{X} = tiep_tuyen {X} ({t})', f'_t{X}', 0.5, True))
                for e in D:
                    q = [n for _, n in e[3] if n in S]
                    if e is d or len(q) < 2: continue
                    goc = abs(dot(d[0], e[0])); ts = {n for _, n in d[3]}; es = {n for _, n in e[3]}
                    if goc < 0.03 and (any((set(a) <= ts and set(b) <= es) or (set(b) <= ts and set(a) <= es) for a, b, _ in de.vuong)): M_.append((d, f'_v{X} = vuong_goc {X} {noi(q[0], q[-1])}', f'_v{X}', 1.0, True))
                    elif goc > 0.9996 and any((set(a) <= ts and set(b) <= es) or (set(b) <= ts and set(a) <= es) for a, b in de.song): M_.append((d, f'_s{X} = song_song {X} {noi(q[0], q[-1])}', f'_s{X}', 1.0, True))
                for a, b in de.pgiac:
                    if a == X and {a, b} <= {n for _, n in d[3]}:
                        g3 = next((x for x in de.tam3 if a in x and set(x) <= S), None)
                        if g3: o = [x for x in g3 if x != a]; M_.append((d, f'_p{X} = phan_giac {noi(o[0], a, o[1])}', f'_p{X}', 1.0, True))
        for d, dong, tn, ph, dd in M_:
            for e, X, Y in L:
                if abs(cr(d[0], e[0])) > 0.08: ra.append((2 + ph, dd, f'{F} = giao {noi(X, Y)} {tn}', [dong]))
            for t in coC:
                if F in C[t][2] and not tt(d, C[t][0], C[t][1]):
                    K = [n for _, n in d[3] if n in S and n in C[t][2] and n != F]; ra.append((2 + ph, dd, f'{F} = giao {tn} ({t}) ' + (f'khac {K[0]}' if K else f'gan {xy(z)}'), [dong]))
        for (d, d1, t1, p1, _), (e, d2, t2, p2, _) in itertools.combinations(M_, 2):
            if d is not e and abs(cr(d[0], e[0])) > 0.08: ra.append((2 + p1 + p2, True, f'{F} = giao {t1} {t2}', [d1, d2]))
        return sorted(ra, key=lambda x: x[0])
    def ghi(F, u):
        for x in u[3]:
            if x not in dung: dung.append(x)
        dung.append(u[2] if u[1] else u[2] + '   # ?'); S.update(re.findall(TEN_, u[2].split('=')[0]))
        for x in re.findall(TEN_, u[2].split('=')[0]):
            if x not in P: P[x] = complex(0, 0); H.an.append(x)
        if not u[1]: nghi.append(u[2])
    H.an = []; cho = list(ten); 
    while cho:
        lam_tron(); cho = [t for t in cho if t not in S]
        if not cho: break
        tim = None
        for F in cho[:6]:
            u = [x for x in ung(F) if x[1]] if len(S) >= 2 else []
            if u and u[0][0] < 3.5: tim = (F, u[0]); break
            if F == cho[0] and F in C and F not in S and ca.get(F) is None: break
        if tim: ghi(*tim); continue
        F = cho[0]
        if F in C and ca.get(F) is None: c, r, *_ = C[F]; dung.append(f'({F}) = tu_do {xy(c)} {r * k_:.0f}'); coC.add(F); S.add(F); continue
        if F in C and ca.get(F): cho = [x for x in ca[F][0] if x not in S] + [x for x in cho if x not in ca[F][0]]; F = cho[0]
        u = ung(F) if len(S) >= 2 else []
        if u and (u[0][1] or u[0][0] < 9): ghi(F, u[0]); continue
        t = next((t for t in coC if F in C[t][2]), None); L = duong_co(F)
        if t: dung.append(f'{F} = tren ({t}) {xy(P[F])}')
        elif L: dung.append(f'{F} = tren {noi(L[0][1], L[0][2])} {xy(P[F])}')
        else: dung.append(f'{F} = tu_do {xy(P[F])}')
        S.add(F)
    lam_tron()
    for t in C:
        if t in coC: continue
        x = next((x for x in C[t][2] if x in S and x[0] != '_'), None)
        if t in S: dung.append(f'({t}) = tam {t} ' + (x if x else f'r {C[t][1] * k_:.0f}'))
        elif t not in P and len([x for x in C[t][2] if x in S and x[0] != '_']) >= 3: dung.append(f'({t}) = ngoai_tiep {noi(*[x for x in C[t][2] if x in S and x[0] != "_"][:3])}')
        else: dung.append(f'({t}) = tu_do {xy(C[t][0])} {C[t][1] * k_:.0f}')
        coC.add(t)
    for F in phu:                                                        # mút không tên
        u = [x for x in ung(F) if x[0] < 6]; L = duong_co(F)
        if u: ghi(F, (u[0][0], True, *u[0][2:]))
        elif L: a, b = P[L[0][1]], P[L[0][2]]; dung.append(f'{F} = chia {noi(L[0][1], L[0][2])} {dot((b - a) / abs(b - a), P[F] - a) / abs(b - a):.3f}')
        else: dung.append(f'{F} = tu_do {xy(P[F])}')
        S.add(F)
    H.C = C; return dung, nghi


TEN_ = r"(?:_\w+|[A-Z](?:_?\d+)?'?)"


def goc_vuong(H):
    """ô vuông nhỏ ở đỉnh góc 90° có thật trên ảnh"""
    import cv2
    M = H.R.M; m = cv2.dilate(M.muc.astype(np.uint8), np.ones((3, 3), np.uint8)); ra = []; co = lambda z: m[np.clip(np.round(-z.imag).astype(int), 0, M.H - 1), np.clip(np.round(z.real).astype(int), 0, M.W - 1)].mean()
    am = 255 - H.R.im.min(2).astype(int); xam = lambda z: am[np.clip(np.round(-z.imag).astype(int), 0, M.H - 1), np.clip(np.round(z.real).astype(int), 0, M.W - 1)]
    for t, z in H.P.items():
        if t[0] == '_' or t in H.an: continue
        tia = []
        for d in H.D:
            if not any(n == t for _, n in d[3]): continue
            t0 = dot(d[0], z - d[1])
            for g in (1, -1):
                q = [(abs(x - t0), n) for x, n in d[3] if (x - t0) * g > 14]
                if q: tia.append((d[0] * g, max(q)[1], max(q)[0]))
        tot = None
        for (u, a, la), (v, b, lb) in itertools.combinations(tia, 2):
            if abs(dot(u, v)) > 0.06: continue
            for r in np.arange(10, 36, 1.0):                             # chấm trên 413 góc vuông của 4 tài liệu: đúng 149/174, thừa 6
                if r > 0.85 * min(la, lb): break
                s = np.linspace(0.2, 0.95, 12) * r; c = min(co(z + u * r + v * s), co(z + v * r + u * s)); trong = co(z + 0.5 * r * u + v * s[:7] * 0.8); ngoai = max(co(z + u * r * 1.5 + v * s), co(z + v * r * 1.5 + u * s))
                d_ = c - 0.5 * max(0, ngoai - 0.4) - 0.3 * max(0, trong - 0.5)
                if d_ < 0.8 or tot and d_ <= tot[0]: continue
                gx, gy = np.meshgrid(np.linspace(0.3, 0.8, 6) * r, np.linspace(0.3, 0.8, 6) * r)
                if np.median(xam(z + u * gx + v * gy)) < (100 if trong > 0.8 else 150): tot = (d_, noi(a, t, b))
        if tot: ra.append(tot[1])
    return ra


NGUONG = (14, 8)


def muc_du(H, v):
    """mực của gốc chưa khai báo nào giải thích (cung góc, vạch, chữ rời, số đo…) -> [(x, y, cỡ)] px ảnh gốc"""
    import cv2
    M = H.R.M; m = M.muc.astype(np.uint8).copy(); pt = lambda z: (int(round(z.real)), int(round(-z.imag))); b = int(2 * M.w + 5)
    for d in H.D:
        for x in d[2]: cv2.line(m, pt(d[1] + d[0] * (x[0] - 5)), pt(d[1] + d[0] * (x[1] + 5)), 0, b)
    for a, c, *_ in H.R.doan: cv2.line(m, pt(a), pt(c), 0, b)
    for c, r, *_ in H.T: cv2.circle(m, pt(c), int(round(r)), 0, b)
    for z in list(H.P.values()) + [q[0] for q in H.V]: cv2.circle(m, pt(z), 7, 0, -1)
    for x, y, w, h in H.hop: cv2.rectangle(m, (int(x) - 3, int(y) - 3), (int(x + w) + 3, int(y + h) + 3), 0, -1)
    for g in v.get('goc_vuong') or []:
        q = re.findall(TEN_, g)
        if len(q) != 3 or any(t not in H.P for t in q): continue
        o = H.P[q[1]]; u, w = [(H.P[t] - o) / max(1e-6, abs(H.P[t] - o)) for t in (q[0], q[2])]; cv2.fillPoly(m, [np.array([pt(o - 3 * u - 3 * w), pt(o + 36 * u - 3 * w), pt(o + 36 * u + 36 * w), pt(o - 3 * u + 36 * w)], np.int32)], 0)
    for e in v.get('bang') or []:
        for g in e['doan']: q = re.findall(TEN_, g); cv2.circle(m, pt((H.P[q[0]] + H.P[q[1]]) / 2), 20, 0, -1)
    H.du_muc = m; k = cv2.dilate(m, np.ones((11, 11), np.uint8)); n, lb, st, ct = cv2.connectedComponentsWithStats(k); ra = []
    for i in range(1, n):
        x, y, w, h, _ = st[i]; q = m[y:y + h, x:x + w][lb[y:y + h, x:x + w] == i]
        if q.sum() < NGUONG[0] or max(w, h) - 10 < NGUONG[1]: continue
        if any(a - 0.45 * d - 4 < ct[i][0] < a + c + 0.45 * d + 4 and b_ - 0.45 * d - 4 < ct[i][1] < b_ + 1.45 * d + 4 and max(w, h) - 10 < 1.15 * d for a, b_, c, d in H.hop): continue      # mảnh vụn của chính chữ đã đọc
        if x <= 2 or y <= 2 or x + w >= M.W - 2 or y + h >= M.H - 2:
            if min(w, h) < 14: continue
        ra.append((ct[i][0] / H.k, ct[i][1] / H.k * H.R.sy, max(w, h) / H.k))
    return ra


def vach_bang(H):
    """vạch đánh dấu đoạn bằng nhau ở giữa đoạn -> [{doan: [AM, MB], so: 1}]"""
    M = H.R.M; m = M.muc; co = lambda z: m[np.clip(np.round(-z.imag).astype(int), 0, M.H - 1), np.clip(np.round(z.real).astype(int), 0, M.W - 1)] > 0; ra = []
    for d in H.D:
        q = [(x, n) for x, n in d[3] if n not in H.an]
        for i in range(len(q)):
            for j in range(i + 1, len(q)):
                a, b = q[i][0], q[j][0]
                if b - a < 34 or not any(y[0] - 8 < a and b < y[1] + 8 for y in d[2]) or q[i][1][0] == '_' or q[j][1][0] == '_': continue
                c = (a + b) / 2; w = min(0.13 * (b - a), 26); s_ = np.arange(c - w, c + w, 1.0); u = d[0]; n = 1j * u; tot = 0
                cat = [dot(u, f[1] - d[1]) + cr(f[1] - d[1], u) / (cr(f[0], u) or 1e-9) * dot(f[0], u) * -1 for f in H.D if f is not d and abs(cr(f[0], u)) > 0.05]
                if any(abs(x - c) < 9 for x, _ in q): continue
                z = lambda o, k: co(d[1] + u * (s_ + k * o) + n * o)
                for ngh in (0, 0.35, -0.35, 0.7, -0.7, 1.0, -1.0):       # vạch thẳng góc hoặc xiên
                    tren = z(5, ngh) & z(4, ngh); duoi = z(-5, ngh) & z(-4, ngh); xa_ = (z(17, ngh) | z(-17, ngh)); ok = tren & duoi & ~xa_
                    ok = ok & ~np.array([any(abs(x + ngh * 0 - y) < 9 for y in cat) for x in s_])
                    k = int(np.sum(np.diff(np.r_[0, ok.astype(int)]) == 1)); day = ok.sum()
                    if 1 <= k <= 3 and day <= 4.5 * k + 2: tot = max(tot, k)
                if tot: ra.append((b - a, noi(q[i][1], q[j][1]), tot))
    nhom = []
    for L, t, k in sorted(ra):
        g = next((g for g in nhom if g[1] == k and abs(g[0] - L) < 0.05 * L), None)
        if g: g[2].append(t)
        else: nhom.append([L, k, [t]])
    return [dict(doan=g[2], so=g[1]) for g in nhom if len(g[2]) >= 2]


def cung_thieu(H, v):
    """đường tròn gốc chỉ vẽ một phần (nửa đường tròn…): khai `an_tron` + `cung`"""
    import cv2
    M = H.R.M; m = cv2.dilate(M.muc.astype(np.uint8), np.ones((5, 5), np.uint8)); n = 720; g = np.arange(n) * 2 * np.pi / n
    for t, (c, r, q, dt) in H.C.items():
        z = c + r * np.exp(1j * g); x, y = np.round(z.real).astype(int), np.round(-z.imag).astype(int); trong = (x >= 0) & (y >= 0) & (x < M.W) & (y < M.H); hit = trong & (m[np.clip(y, 0, M.H - 1), np.clip(x, 0, M.W - 1)] > 0)
        tho = hit; hit = cv2.morphologyEx(np.tile(hit, 3).astype(np.uint8)[None], cv2.MORPH_OPEN, np.ones((1, max(5, int(9 / r * n / 6.28))), np.uint8))[0]; hit = cv2.morphologyEx(hit[None], cv2.MORPH_CLOSE, np.ones((1, max(9, int(22 / r * n / 6.28))), np.uint8))[0][n:2 * n]
        if hit.mean() > 0.9 or not hit.any(): continue
        w = np.tile(hit, 2); ho = np.nonzero(~w.astype(bool))[0]; ho = max((len(x) for x in np.split(ho, np.nonzero(np.diff(ho) > 1)[0] + 1)), default=0)
        if hit.mean() > 0.6 and ho < 0.2 * n: continue                    # hở vì chữ / ký hiệu đè, không phải cung
        i = np.nonzero(w)[0]; k = np.split(i, np.nonzero(np.diff(i) > 1)[0] + 1); k = max(k, key=len); a, b = k[0], k[-1]
        if len(k) > 0.93 * n or len(k) < 0.05 * n: continue
        L = [x for x in q if x not in H.an]; mut = []
        for j in (a, b):
            z = c + r * np.exp(1j * g[j % n]); x = min(L, key=lambda x: abs(H.P[x] - z), default=None)
            if x is None or abs(H.P[x] - z) > 26: x = f'_e{len([y for y in H.P if y[:2] == "_e"])}'; H.P[x] = z; v['dung'].append(f'{x} = tren ({t}) {z.real / H.k:.0f} {-z.imag / H.k * H.R.sy:.0f}')
            mut.append(x)
        if mut[0] == mut[1]: continue
        z = c + r * np.exp(1j * g[((a + b) // 2) % n]); v.setdefault('an_tron', []).append(f'({t})'); v.setdefault('cung', []).append(f'({t}) {noi(*mut)} qua {z.real / H.k:.0f} {-z.imag / H.k * H.R.sy:.0f}' + (' dut' if np.take(tho, k, mode='wrap').mean() < 0.86 else '')); v['dut_tron'] = [x for x in v.get('dut_tron') or [] if x != f'({t})']
        if not v['dut_tron']: del v['dut_tron']


def viet(im, chu, doi=None):
    """ảnh + đề (LaTeX) -> (khai báo dict, nghi, H); doi = {tên máy đặt: tên đúng | ''} do model trả lời"""
    de = De(phang_chu(chu)); H = doc(im, de); H.de = de
    H.nguon = {}
    if doi:
        d_ = {a: b for a, b in doi.items() if a in H.P}; dem = 90; P = {}; t_ = {}
        for t, z in H.P.items():
            n = d_.get(t, t)
            if not n: dem += 1; n = f'_{dem}'
            if n in P: raise ValueError(f'hai điểm cùng tên {n}: ghi rõ tên của cả hai điểm')
            P[n] = z; t_[t] = n; H.nguon[n] = t
            if n[0] != '_': H.ten_goc[n] = n if t in d_ else H.ten_goc.get(t, n)
        H.P = P; H.ten_goc = {n: (n if n in d_.values() else g) for n, g in H.ten_goc.items() if n in P and n[0] != '_'}; H.mo = [t_[t] for t in H.mo if t not in d_]
        for d in H.D: d[3] = [(x, t_[t]) for x, t in d[3]]
    dung, nghi = suy(H, de); v = dict(mau_hinh='phang', dung=[x.split('   #')[0] for x in dung]); net, dut = [], []
    for d in H.D:
        for a, b, dt in d[2]:
            q = [n for x, n in d[3] if a - 9 < x < b + 9]
            if len(q) >= 2: (dut if dt else net).append(noi(q[0], q[-1]) if not (q[0] + q[-1]).isalpha() or 1 == 2 else f'{q[0]}-{q[-1]}')
    dd = {t: sum(any(n == t for _, n in d[3]) for d in H.D) + sum(t in c[2] for c in H.C.values()) for t in H.P if t[0] == '_'}
    for t, k in dd.items():
        a = [e for e in net if t in re.findall(TEN_, e)]; b = [e for e in dut if t in re.findall(TEN_, e)]
        if k == 1 and len(a) == len(b) == 1 and t not in H.an:
            q = [next(x for x in re.findall(TEN_, e) if x != t) for e in (a[0], b[0])]; l = [abs(H.P[t] - H.P[x]) for x in q]; net.remove(a[0]); dut.remove(b[0]); (net if l[0] > 1.6 * l[1] else dut).append(f'{q[0]}-{q[1]}')
    v['net'] = net
    if dut: v['dut'] = dut
    dt = [f'({t})' for t, c in H.C.items() if c[3]]
    if dt: v['dut_tron'] = dt
    cung_thieu(H, v); gv = goc_vuong(H)
    if gv: v['goc_vuong'] = gv
    b_ = vach_bang(H)
    if b_: v['bang'] = b_
    H.cum = muc_du(H, v); ki = de.kiem([t for t in H.P if t not in H.an], H.C)
    if ki: v['kiem'] = ki
    nh = {t: f'${g}$' for t, g in H.ten_goc.items() if t != g}
    if nh: v['nhan'] = nh
    thieu = [t for t in de.thu if t not in H.P and re.fullmatch(CH, t)]
    for z, l, q in H.du: nghi.append(f'chữ "{l}" tại {z.real / H.k:.0f} {-z.imag / H.k * H.R.sy:.0f} chưa gắn điểm')
    if any(t[0] == '_' for t in H.C):                                    # đề gọi tên tâm mà hình chưa có
        q = [t for t in dict.fromkeys(re.findall(rf"đường tròn (?:tâm )?\(?\s*({CH})(?!\w)", de.t)) if t not in H.P]
        if q: nghi.append('chưa có tên tâm đường tròn: ' + ', '.join(q))
    la = [t for t in H.ten_goc if len(de.thu) > 4 and H.tin.get(t, 0) < -0.025 and H.ten_goc[t] not in de.thu and H.ten_goc[t].strip("'") not in de.thu]
    if la: nghi.append('chữ đề không nhắc: ' + ', '.join(la) + ' (đọc đúng chưa?)')
    tr_ = [t for t in H.P if re.fullmatch(r'_\d+', t) and sum(any(n == t for _, n in d[3]) for d in H.D) + sum(t in c[2] for c in H.C.values()) >= 2]
    def con_chu(z): y, x = int(-z.imag), int(z.real); return H.du_muc[max(0, y - 42):y + 42, max(0, x - 42):x + 42].sum() >= 9
    tr_ = [t for t in tr_ if con_chu(H.P[t])]
    if tr_ and thieu: nghi.append('chữ của điểm ' + ', '.join(tr_[:6]) + ' là gì? (không có chữ thì thôi)')
    for q in dict.fromkeys(H.sat):
        if re.search(rf'(?<!\w)(?:{q}|{q[::-1]})(?!\w)', de.t) and not any(set(re.findall(TEN_, x)) == set(re.findall(TEN_, q)) for x in net + dut): nghi.append(f'đoạn {q} nằm sát cung tròn: gốc có vẽ không? (có thì `net {q}`)')
    if H.mo: nghi.append('chữ mờ: ' + ', '.join(H.mo))
    H.khung = lambda q: _net_khung(H, q)
    H.goc = {t: f'{z.real / H.k:.0f} {-z.imag / H.k * H.R.sy:.0f}' for t, z in H.P.items() if t not in H.an}; H.thieu = thieu; return v, nghi + H.canh, H


def _net_khung(H, q):
    """khung mực chưa khai (px ảnh gốc) -> đoạn thẳng máy đọc được nằm trong khung: [(x1 y1, x2 y2, đứt)]"""
    a, b, c, d = q; k, sy = H.k, H.R.sy; ra = []
    for z1, z2, dt, _ in H.R.doan:
        p = [(z.real / k, -z.imag / k * sy) for z in (z1, z2)]; l = 14 / k * 0.6
        if all(a - l < x < b + l and c - l < y < d + l for x, y in p) and max(abs(p[0][0] - p[1][0]), abs(p[0][1] - p[1][1])) > 0.5 * max(b - a, d - c): ra.append((f'{p[0][0]:.0f} {p[0][1]:.0f}', f'{p[1][0]:.0f} {p[1][1]:.0f}', dt))
    if not ra and min(b - a, d - c) < 0.02 * DH.CO / k and max(b - a, d - c) > 0.05 * DH.CO / k: ra.append((f'{(a + b) / 2:.0f} {c}', f'{(a + b) / 2:.0f} {d}', False) if b - a < d - c else (f'{a} {(c + d) / 2:.0f}', f'{b} {(c + d) / 2:.0f}', False))
    return ra


def sap(d):
    """xếp lại các bước dựng: điểm dùng tới phải dựng trước (giữ thứ tự cũ khi được)"""
    T = r"\(\w+'*\)|_\w+|[A-Za-z](?:_?\d+)?'*(?!\w)"; tach = lambda x: set(re.findall(T, re.sub(r'(?<![\w(])[a-z]\w+', ' ', x)))
    tr = [(tach(x.split('=')[0]), set(re.findall(r"\(\w+'*\)|_\w+|[A-Za-z](?:_?\d+)?'*", re.sub(r'(?<![\w(])[a-z]\w+', ' ', x.split('=', 1)[1]))) if '=' in x else set(), x) for x in d]
    rieng = {t for a, _, _ in tr for t in a if t[0] != '('}; tr = [(a | {t.strip('()') for t in a if t[0] == '(' and t.strip('()') not in rieng}, b, x) for a, b, x in tr]
    co_ten = set().union(*[a for a, _, _ in tr]) if tr else set(); ra, co = [], set()
    while tr:
        i = next((i for i, (a, b, _) in enumerate(tr) if not ((b & co_ten) - co - a)), 0); a, _, x = tr.pop(i); ra.append(x); co |= a
    return ra


def doi_chieu(H, v, DG):
    """so hai chiều bản dựng cuối với mực gốc (px): -> (cụm mực chưa giải thích, [nét vẽ mà gốc không có])"""
    import cv2, phang
    H.sot = []
    if not getattr(DG, 'CUOI', None) or v.get('goc_sai'): return None, []
    N, P, M = DG.CUOI; k = H.k; w = max(1.0, M.w); m0 = (cv2.resize(H.R.M.muc.astype(np.uint8), (M.W, M.H), interpolation=cv2.INTER_NEAREST) > 0).astype(np.uint8); m = m0.copy(); day = int(round(2 * w + 4 / k))
    pt = lambda z: (int(round(z.real)), int(round(-z.imag))); sat = cv2.dilate(m0, np.ones((2 * int(np.ceil(2.2 / k + w / 2)) + 1,) * 2, np.uint8)); thua = []
    for n in N:
        z = phang.mau_net(n)
        if n[0] == 'm': pass
        else:
            q = z[(z.real > 2) & (z.real < M.W - 2) & (z.imag < -2) & (z.imag > -M.H + 2)]; tr = np.array([sat[int(round(-c.imag)), int(round(c.real))] for c in q]) if len(q) else np.ones(1); han = 0.45 if n[3] else 0.86
            if tr.mean() < han: thua.append(n)
            elif '_' in n[1]:                                             # nét phụ chạy sát dọc nét khác: đọc hai lần
                f = [phang.mau_net(e) for e in N if e is not n and e[0] != 'm']; f = np.concatenate(f) if f else np.zeros(0, complex)
                if len(f) and np.mean([np.abs(f - c).min() < 7 / k for c in z[::4]]) > 0.9: thua.append(n)
        cv2.polylines(m, [np.array([pt(c) for c in z], np.int32)], False, 0, day)
    s_ = 1 / k
    for z in P.values(): cv2.circle(m, pt(z), int(7 * s_), 0, -1)
    for x, y, a, b in H.hop: cv2.rectangle(m, (int((x - 3) * s_), int((y - 3) * s_)), (int((x + a + 3) * s_), int((y + b + 3) * s_)), 0, -1)
    if len(v.get('goc_vuong') or []) + len(v.get('goc') or []):
        for g in [str(x) for x in v.get('goc_vuong') or []] + [str(x if isinstance(x, str) else x['goc']).split()[0] for x in v.get('goc') or []]:
            q = re.findall(TEN_, g)
            if len(q) == 3 and all(t in P for t in q): o = P[q[1]]; u, e = [(P[t] - o) / max(1e-6, abs(P[t] - o)) for t in (q[0], q[2])]; r = 40 * s_; cv2.fillPoly(m, [np.array([pt(o - 4 * u - 4 * e), pt(o + r * u - 4 * e), pt(o + r * u + r * e), pt(o - 4 * u + r * e)], np.int32)], 0)
    for e in v.get('bang') or []:
        for g in (e['doan'] if isinstance(e, dict) else e):
            q = re.findall(TEN_, g)
            if all(t in P for t in q): cv2.circle(m, pt((P[q[0]] + P[q[1]]) / 2), int(20 * s_), 0, -1)
    for t, x, y in v.get('chu') or []: cv2.circle(m, (int(x), int(y)), int(26 * s_), 0, -1)
    for g in v.get('nhan_canh') or {}:
        q = re.findall(TEN_, g); cv2.circle(m, pt((P[q[0]] + P[q[1]]) / 2), int(50 * s_), 0, -1) if all(t in P for t in q) else None
    kn = max(3, int(11 * s_)) | 1; n_, lb, st, ct = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((kn, kn), np.uint8))); ra = []
    for i in range(1, n_):
        x, y, a, b, _ = st[i]; q = m[y:y + b, x:x + a][lb[y:y + b, x:x + a] == i].sum() * k * k; ln = (max(a, b) - kn) * k
        if q < NGUONG[0] or ln < NGUONG[1]: continue
        if any((c - 0.45 * f - 4) * s_ < ct[i][0] < (c + e + 0.45 * f + 4) * s_ and (d - 0.45 * f - 4) * s_ < ct[i][1] < (d + 1.45 * f + 4) * s_ and ln < 1.15 * f for c, d, e, f in H.hop): continue
        if (x <= 2 or y <= 2 or x + a >= M.W - 2 or y + b >= M.H - 2) and (min(a, b) - kn) * k < 4: continue      # viền khung ảnh
        ra.append((ct[i][0], ct[i][1], ln * s_))
        if ln * s_ > 0.07 * M.cheo:                                       # cả một nét thẳng còn sót -> hai mút
            yx = np.argwhere(m[y:y + b, x:x + a] * (lb[y:y + b, x:x + a] == i)); z = yx[:, 1] + x - 1j * (yx[:, 0] + y); c0 = z.mean(); e = np.linalg.eigh(np.cov(z.real, z.imag))[1][:, 1]; u = complex(e[0], e[1]); t = dot(u, z - c0)
            if np.std(cr(u, z - c0)) < 1.1 * M.w + 0.8 and np.mean(np.histogram(t, max(4, int(np.ptp(t) / 4)))[0] > 0) > 0.75: H.sot.append((c0 + u * t.min(), c0 + u * t.max()))
    return ra, thua


def tu_sua(ve, v, nghi, lan=40, H=None, giu=()):
    """chạy máy kiểm rồi TỰ sửa các lỗi chỉ có một cách sửa -> (v, kết quả ve | None, lỗi còn lại). Không đụng tới lỗi cần hiểu đề."""
    import phang, copy, time
    goc = H.goc if H else None; v = copy.deepcopy(v); loi = ''; cu = set(); do = {}; dau = copy.deepcopy(v); k_ = None; goc_net = [x for x in (v.get('net') or []) + (v.get('dut') or []) if '_' not in x] if H else []; t0 = time.time()
    for _ in range(lan):
        if time.time() - t0 > 75: break
        try: k_ = ve({k: x for k, x in copy.deepcopy(v).items() if k != '_do'}); break
        except phang.Loi as e:
            loi = str(e)
            if re.search('ba điểm thẳng hàng|mâu thuẫn', loi) and 'dòng "' not in loi: loi = 'KHÁC GỐC: ' + loi
        except (MemoryError, ValueError, FloatingPointError, np.linalg.LinAlgError) as e: loi = f'KHÁC GỐC: số quá lớn ({type(e).__name__})'
        doi = False; them = lambda k, x: v.setdefault(k, []).append(x) if x not in (v.get(k) or []) else None
        m = re.search(r'dòng "([^"]+)"', loi)
        if m and goc:                                                    # bước dựng không làm được: thay bằng điểm đo trên ảnh
            i = next((i for i, x in enumerate(v['dung']) if x == m[1]), None)
            if i is not None:
                moi = [f'{t} = tu_do {goc[t]}' for t in re.findall(TEN_, m[1].split('=')[0]) if t in goc and '(' not in m[1].split('=')[0]]
                if m[1].split('=')[0].strip() in giu: break
                if moi and moi != [v['dung'][i]]: v['dung'][i:i + 1] = moi; nghi.append('đo theo ảnh: ' + ', '.join(x.split(' ')[0] for x in moi if x[0] != '_')) if any(x[0] != '_' for x in moi) else None; continue
        for q in re.findall(r"vạch bằng nhau (\[.*?\]):", loi):
            n = [x for x in v.get('bang') or [] if str(x['doan'] if isinstance(x, dict) else x) != q]
            if len(n) < len(v.get('bang') or []):
                bo_ = next(x for x in v['bang'] if x not in n)['doan']; q0 = ' = '.join(bo_[:2])
                if q0 not in (v.get('rang_buoc') or []) and q0 not in cu: cu.add(q0); them('rang_buoc', q0); them('kiem', q0); do[q0] = 1.0
                else: v['bang'] = n
                doi = True
        for q in re.findall(r'không tính được "([^"]+)"', loi):
            [nghi.append(f'không kiểm được câu của đề: {x}') for x in v.get('kiem') or [] if q in x]
            for k in ('kiem', 'rang_buoc'): n = [x for x in v.get(k) or [] if q not in x]; doi = doi or len(n) < len(v.get(k) or []); v[k] = n
        for q, p in re.findall(r'"([^"]+)" lệch ([\d.]+)%', loi):          # tính chất của ĐỀ gần đúng -> ép đúng; lệch xa -> hỏi model
            if q not in (v.get('kiem') or []): continue
            if float(p) < 6 and q not in (v.get('rang_buoc') or []): them('rang_buoc', q); do[q] = float(p); doi = True
            else: v['kiem'].remove(q); v['rang_buoc'] = [x for x in v.get('rang_buoc') or [] if x != q]; nghi.append(f'đề có "{q}" nhưng hình lệch {p}%'); doi = True
        for g, x in re.findall(r'góc vuông (\S+): đang là ([\d.]+)°', loi):
            a = re.findall(r"_\w+|[A-Z]\d*'?", g); q = f'{noi(a[1], a[0])} vuong {noi(a[1], a[2])}' if len(a) == 3 else ''
            if q and abs(float(x) - 90) < 4 and q not in (v.get('rang_buoc') or []): them('rang_buoc', q); doi = True
            elif g in v.get('goc_vuong', []): v['goc_vuong'].remove(g); doi = True
        for a, dt in re.findall(r'gốc CÓ nét (\S+) chưa khai \(phủ \d+%(, nét đứt)?', loi):
            if a not in cu: cu.add(a); them('dut' if dt else 'net', a); doi = True
        n = [x for x in v.get('cung') or [] if f'nét cung {x} khai nhưng' in loi]
        if n: v['cung'] = [x for x in v['cung'] if x not in n]; doi = True
        m = re.search(r'điểm (\S+) chưa dựng', loi)
        if m:
            for k in ('net', 'dut', 'goc_vuong', 'kiem', 'rang_buoc', 'cung'):
                n = [x for x in v.get(k) or [] if m[1] not in x]; doi = doi or len(n) < len(v.get(k) or []); v[k] = n
        for a in re.findall(r'nét cung (.+?): gốc vẽ ĐỨT', loi):
            if a in (v.get('cung') or []): v['cung'][v['cung'].index(a)] = a + ' dut'; doi = True
        for a in re.findall(r'nét (\(\w+\)): gốc vẽ LIỀN', loi):
            if a in (v.get('dut_tron') or []): v['dut_tron'].remove(a); doi = True
        for a in re.findall(r'nét (\S+) khai nhưng gốc không có', loi):
            for k in ('net', 'dut'):
                if a in (v.get(k) or []) and (a not in goc_net or v.get('_do')): v[k].remove(a); doi = True
            if re.fullmatch(r'\(_c\d*\)', a) and a not in (v.get('an_tron') or []): them('an_tron', a); doi = True
        for a, k in re.findall(r'nét (\S+): gốc vẽ (?:ĐỨT|LIỀN) -> chuyển sang `(dut_tron|dut|net)`', loi):
            if a in cu and a.startswith('~'): continue
            for x in ('net', 'dut'):
                if a in (v.get(x) or []) and x != k: v[x].remove(a); them(k, a); doi = True
            if k == 'dut_tron': them(k, a); doi = True
        m = re.search(r'quan hệ "([^"]+)" luôn đúng|"([^"]+)": \w+ cần|(?:quan hệ )?"([^"]+)"[: ].*(?:có số đo độ dài|thiếu/trùng)|không hiểu "([^"]+)"', loi)
        if m and not doi:
            q = next(x for x in m.groups() if x)
            if not m[1] and not m[2]: nghi.append(f'không kiểm được câu của đề: {q}')
            for k in ('kiem', 'rang_buoc'):
                n = [x for x in v.get(k) or [] if q not in x]
                if len(n) < len(v.get(k) or []): v[k] = n; doi = True
        if not doi and H and 'khai nhưng gốc không có' not in loi:       # nét có thật chưa vào đường nào: thêm theo số đo
            for q in re.findall(r'gốc còn nét chưa khai: khung x (\d+)–(\d+), y (\d+)–(\d+)', loi):
                if q in cu: continue
                cu.add(q)
                for a, b, dt in H.khung(tuple(map(int, q))):
                    n = sum(x.startswith('_n') for x in v['dung']); v['dung'] += [f'_n{n} = tu_do {a}', f'_n{n + 1} = tu_do {b}']; them('dut' if dt else 'net', f'_n{n}-_n{n + 1}'); doi = True
        if not doi and 'KHÁC GỐC' in loi and do and (v.get('_do') or max(do.values()) > 2):      # ép quan hệ của đề làm hình lệch khỏi gốc: bỏ quan hệ lệch nhất, hỏi model
            q = max(do, key=do.get); nghi.append(f'đề có "{q}" nhưng hình lệch {do.pop(q)}%')
            for k in ('kiem', 'rang_buoc'): v[k] = [x for x in v.get(k) or [] if x != q]
            doi = True
        if not doi and 'KHÁC GỐC' in loi and goc and not v.get('_do'):   # bước dựng suy sai: đặt mọi điểm theo số đo trên ảnh
            v['_do'] = 1; cu.clear(); [v.__setitem__(k_0, copy.deepcopy(dau[k_0])) if k_0 in dau else v.pop(k_0, 0) for k_0 in ('net', 'dut', 'cung', 'an_tron', 'dut_tron')]; xy = lambda z: f'{z.real / H.k:.0f} {-z.imag / H.k * H.R.sy:.0f}'; giu_ = [x for x in v['dung'] if re.match(r'_[ne]\d', x) or x.split('=')[0].strip() in giu]; tr = {t: c for t, c in H.C.items()}; n = [f'({t}) = tu_do {xy(c[0])} {c[1] / H.k:.0f}' for t, c in tr.items()]
            for t in goc:
                if t in tr or t[:2] == '_e' or t in giu: continue
                c = next((c for c, x in tr.items() if t in x[2]), None); n.append(f'{t} = tren ({c}) {goc[t]}' if c else f'{t} = tu_do {goc[t]}')
            v['dung'] = sap(n + giu_)
            for d in H.D:
                q = [t for _, t in d[3] if t in goc and t[:2] != '_e']
                if len(q) >= 3: them('rang_buoc', ' '.join(q) + ' thang_hang')
            nghi.append('đo theo ảnh: mọi điểm'); doi = True
        if not doi and v.get('_do') and 'KHÁC GỐC' in loi:                # số đo ép quá nhiều chỗ thẳng hàng: bớt dần
            n = [x for x in v.get('rang_buoc') or [] if not (x.endswith('thang_hang') and '_' in x)]; n = n if len(n) < len(v.get('rang_buoc') or []) else []
            if v.get('rang_buoc'): v['rang_buoc'] = n; doi = True
        if not doi: break
    v.pop('_do', 0)
    if k_ is None: return v, None, loi
    xa = lambda x: (lambda q: len(q) == 2 and all(t[0] == '_' and t in goc for t in q) and abs(H.P[q[0]] - H.P[q[1]]) < 0.22 * DH.CO)(re.findall(TEN_, x))
    if H and any(xa(x) for x in v.get('net') or []):                     # mẩu nét ngắn không nối điểm có chữ (cạnh ô vuông, vạch…): bỏ được thì bỏ
        w = copy.deepcopy(v); w['net'] = [x for x in w['net'] if not xa(x)]
        try: k_ = ve(copy.deepcopy(w)); v = w
        except Exception: nghi.append('nét lẻ ' + ', '.join(x for x in v['net'] if xa(x)) + ' không nối điểm có chữ (thừa thì `bo`)')
    mat = [x for x in goc_net if x not in (v.get('net') or []) + (v.get('dut') or [])]
    if mat: nghi.append('nét máy đã bỏ vì lệch: ' + ', '.join(mat) + ' (có thật thì `net`)')
    bo = [(q, float(p)) for q, p in (m.groups() for m in (re.fullmatch(r'đề có "(.+)" nhưng hình lệch ([\d.]+)%', x) for x in nghi) if m) if float(p) < 6]
    for q, p in sorted(bo, key=lambda x: x[1]):                          # quan hệ của đề từng bị bỏ: thử ép lại lần cuối
        if time.time() - t0 > 75: break
        w = copy.deepcopy(v); w.setdefault('kiem', []).append(q); w.setdefault('rang_buoc', []).append(q)
        try: k_ = ve(copy.deepcopy(w)); v = w; nghi.remove(f'đề có "{q}" nhưng hình lệch {p}%' if f'đề có "{q}" nhưng hình lệch {p}%' in nghi else next(x for x in nghi if f'"{q}"' in x))
        except Exception: pass
    return v, k_, ''


def noi_dut(v, P):
    """nét đứt đọc thành hai khúc (khúc đứt + khúc liền thẳng hàng, nối ở điểm phụ chỉ thuộc hai khúc đó) -> một nét đứt"""
    doi = False
    while True:
        net, dut = v.get('net') or [], v.get('dut') or []; ten = lambda e: re.findall(TEN_, e); dem = {}
        for e in net + dut:
            for t in ten(e): dem[t] = dem.get(t, 0) + 1
        tim = None
        for a in dut:
            for b in net:
                q = set(ten(a)) & set(ten(b))
                if len(ten(a)) == len(ten(b)) == 2 and len(q) == 1 and next(iter(q))[0] == '_' and dem[next(iter(q))] == 2:
                    t = q.pop(); x, y = [next(n for n in ten(e) if n != t) for e in (a, b)]
                    if all(n in P for n in (x, y, t)) and abs(cr(P[x] - P[t], P[y] - P[t])) < 0.06 * abs(P[x] - P[t]) * abs(P[y] - P[t]) and dot(P[x] - P[t], P[y] - P[t]) < 0 and abs(P[y] - P[t]) < 1.7 * abs(P[x] - P[t]): tim = (a, b, f'{x}-{y}')
        if not tim: return doi
        dut.remove(tim[0]); net.remove(tim[1]); dut.append(tim[2]); doi = True


def don(ve, v, H, DG):
    """sau khi ĐẠT: so hai chiều với gốc, tự bỏ nét phụ thừa, đổi liền -> đứt khi máy đo thấy nhịp đứt. -> (v, kq mới | None, cụm mực, nghi)"""
    import copy, phang
    cum, thua = doi_chieu(H, v, DG); w = copy.deepcopy(v); doi = False; nghi = []
    for a in re.findall(r'nét (\S+): gốc có vẻ vẽ ĐỨT', ' '.join(DG.QA)):
        if a in (w.get('net') or []): w['net'].remove(a); w.setdefault('dut', []).append(a); doi = True
    if getattr(DG, 'CUOI', None):                                        # khai đứt mà mực gốc liền một mạch -> liền
        N, P, M = DG.CUOI
        for n in N:
            if not n[3] or n[0] not in 'dc': continue
            z = phang.mau_net(n)[3:-3]; q = [M.muc[max(0, int(round(-c.imag)) - 1):int(round(-c.imag)) + 2, max(0, int(round(c.real)) - 1):int(round(c.real)) + 2].any() for c in z]
            if len(q) > 10 and np.mean(q) > 0.93:
                if n[1] in (w.get('dut') or []): w['dut'].remove(n[1]); w['net'].append(n[1]); doi = True
    for n in thua:
        t = n[1]
        if t.startswith('cung ') and t[5:] in (w.get('cung') or []): w['cung'].remove(t[5:]); doi = True
        elif '_' in t:
            for k in ('net', 'dut'):
                if t in (w.get(k) or []): w[k].remove(t); doi = True
    kq = None; w0 = copy.deepcopy(w) if doi else None
    for a, b in H.sot[:6]:                                               # nét thẳng còn sót: thêm theo số đo (nối vào điểm có sẵn nếu sát)
        n_ = sum(x.startswith('_m') for x in w['dung']); t = []
        for z in (a, b):
            q = min(DG.CUOI[1], key=lambda x: abs(DG.CUOI[1][x] - z), default=None)
            if q and abs(DG.CUOI[1][q] - z) < 0.04 * DG.CUOI[2].cheo: t.append(q)
            else: t.append(f'_m{n_ + len(t)}'); w['dung'].append(f'{t[-1]} = tu_do {z.real:.0f} {-z.imag * H.R.sy:.0f}')
        if t[0] != t[1]: w.setdefault('net', []).append('-'.join(t)); doi = True
    if noi_dut(w, DG.CUOI[1]): doi = True
    if doi:
        DG.QA.clear()
        try:
            kq = ve(copy.deepcopy(w)); v = w; cum, thua = doi_chieu(H, v, DG); w = copy.deepcopy(v)
            if noi_dut(w, DG.CUOI[1]): ve(copy.deepcopy(w)); v = w; cum, thua = doi_chieu(H, v, DG)
        except phang.Loi:
            try: kq = ve(copy.deepcopy(w0 or v)); v = w0 or v
            except phang.Loi: ve(copy.deepcopy(v))
            cum, thua = doi_chieu(H, v, DG)
    if thua: nghi.append('nét vẽ mà gốc không có: ' + ', '.join(n[1] for n in thua[:5]) + ' (thừa thì `bo`)')
    return v, kq, cum, nghi


def doc_thu(H, x, y, xa=26):
    """chữ máy đoán ở quanh (x, y) px gốc, không dùng đề: "D 80% O 15%" | ''  """
    z = complex(x * H.k, -y * H.k / H.R.sy); q = min((t for t in H.thu if t[1] != 1 and t[2]), key=lambda t: abs(t[0] - z), default=None)
    return q[2] if q and abs(q[0] - z) < xa else ''
