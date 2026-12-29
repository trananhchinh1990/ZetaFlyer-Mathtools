"""ngu_canh.py — [29b] NHÃN ĐÚNG NGỮ CẢNH: số đo góc nằm GIỮA hai cạnh tạo góc; chữ bán kính (r, R) nằm SÁT một bán kính.
Đọc thẳng TikZ của hình phẳng (coordinate, draw, node). nhancheck chỉ biết nhãn có đè nét không; nhãn sạch nét vẫn có thể nằm ngoài góc hoặc xa bán kính.
  python3 ngu_canh.py FILE.tex …      in cảnh báo từng hình
Cách khai đúng (mẫu phang): số đo góc `goc: [{goc: ABC, so: 0, nhan: "$30^\\circ$"}]`, bán kính `nhan_canh: {OA: "$R$"}` — máy tự đặt đúng chỗ; đừng khai bằng `chu` (tọa độ px).
"""
import cmath, math, re, sys

PT = 28.4528
GOC = r"^\$?\s*(?:\d+([.,]\d+|\{,\}\d+)?\s*(?:\^\{?\\circ\}?|°)|[a-z]\s*\^\{?\\circ\}?|\d*\s*[a-z]\s*(?:[-+]\s*\d+)?\s*\^\{?\\circ\}?|\\(?:alpha|beta|gamma|varphi|theta)|\d+x)\s*\$?$"
BK = r"^\$?\s*[rR](_\{?\w\}?|')?\s*\$?$"


def _kc(p, a, b):
    d = b - a; t = 0 if not d else max(0, min(1, ((p - a) * d.conjugate()).real / abs(d) ** 2)); return abs(p - a - t * d)


def kc_hop(c, w, h, a, b):
    """khoảng cách từ hộp chữ tâm c, rộng w, cao h tới đoạn ab"""
    G = [c + complex(x * w / 2, y * h / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    trong = lambda p: abs((p - c).real) <= w / 2 and abs((p - c).imag) <= h / 2
    if any(trong(a + (b - a) * t / 40) for t in range(41)): return 0.0
    return min([_kc(g, a, b) for g in G] + [_kc(p, G[i], G[(i + 1) % 4]) for p in (a, b) for i in range(4)])


def doc(tex):
    """-> (điểm {tên: z}, đoạn [(a, b)], nhãn [(chữ, z)], tâm tròn/elip [(z, rx, ry)], mũi tên kích thước) — đơn vị pt"""
    P = {m[1]: complex(float(m[2]), float(m[3])) * PT for m in re.finditer(r'\\coordinate \(([^)]+)\) at \((-?[\d.]+),(-?[\d.]+)\)', tex)}
    z = lambda s: P[s] if s in P else complex(*map(float, s.split(','))) * PT if re.fullmatch(r'-?[\d.]+,-?[\d.]+', s) else None
    S, T, KT = [], [], []                                               # KT: mũi tên kích thước
    for m in re.finditer(r'\\draw(\[[^\]]*\])?\s*([^;]*);', tex):
        if re.search(r'arc\[|circle|ellipse', m[2]):
            q = re.match(r'\(([^)]+)\)', m[2]); c = z(q[1]) if q else None; r = re.search(r'circle\[radius=([\d.]+)', m[2]); e = re.search(r'start angle=(-?[\d.]+).*?radius=([\d.]+)(?:,y radius=([\d.]+))?', m[2]); el = re.search(r'ellipse\[x radius=([\d.]+),y radius=([\d.]+)', m[2])
            if c is not None and r: T.append((c, float(r[1]) * PT, float(r[1]) * PT))
            elif c is not None and e: g = math.radians(float(e[1])); T.append((c - complex(float(e[2]) * math.cos(g), float(e[3] or e[2]) * math.sin(g)) * PT, float(e[2]) * PT, float(e[3] or e[2]) * PT))
            elif c is not None and el: T.append((c, float(el[1]) * PT, float(el[2]) * PT))
            continue
        d = [z(x) for x in re.findall(r'\(([^)]+)\)', m[2])]
        S += [(a, b) for a, b in zip(d, d[1:]) if a is not None and b is not None and abs(a - b) > 1]
        if '<' in (m[1] or '') and len(d) == 2 and None not in d: KT.append(tuple(d))
    N = [(m[3], complex(float(m[1]), float(m[2])) * PT) for m in re.finditer(r'\\node(?:\[[^\]]*\])? at \((-?[\d.]+),(-?[\d.]+)\) \{(.*)\};', tex)]
    return P, S, N, T, KT


def tia(o, S):
    """các tia nét vẽ đi ra từ điểm o -> [(hướng, độ dài)] (gộp tia trùng hướng, lấy dài nhất)"""
    R = []
    for a, b in S:
        if _kc(o, a, b) > 0.6: continue
        for q in (a, b):
            if abs(q - o) > 3:
                for i, (u, l) in enumerate(R):
                    if abs(cmath.phase((q - o) / abs(q - o) / u)) < 0.02: R[i] = (u, max(l, abs(q - o))); break
                else: R.append(((q - o) / abs(q - o), abs(q - o)))
    return R


def xet(tex):
    """-> [câu cảnh báo]"""
    P, S, N, T, KT = doc(tex); ra = []; goc = [t for t, _ in N if re.search(GOC, re.sub(r'\\fontsize\{[^}]*\}\{[^}]*\}\\selectfont', '', t))]
    for t, c in N:
        s = re.sub(r'\\fontsize\{[^}]*\}\{[^}]*\}\\selectfont', '', t)
        if t in goc:
            ok = False
            for o in P.values():
                R = tia(o, S); d = abs(c - o)
                if d < 2 or d > 70: continue
                for i in range(len(R)):
                    for j in range(i):
                        g = cmath.phase(R[i][0] / R[j][0]); x = cmath.phase((c - o) / R[j][0]); rong = abs(g)
                        if 0.09 < rong < 3.1 and g * x > 0 and 0.2 * rong <= abs(x) <= 0.8 * rong and d <= 0.75 * max(R[i][1], R[j][1]): ok = True
            if not ok: ra.append(f'số đo góc {s} không nằm giữa hai cạnh của góc nào (hoặc dính lệch hẳn về một cạnh)')
        elif re.search(BK, s):                                          # chỉ xét đường tròn/vành chứa chữ (nới 1,3 lần) VÀ có vẽ bán kính; bán kính vẽ kiểu khác -> không kết luận
            bk = [(a, b) for q, rx, ry in T if ((c - q).real / rx) ** 2 + ((c - q).imag / max(ry, 0.35 * rx)) ** 2 < 1.7 for a, b in S if _kc(q, a, b) < 1.5 and max(abs(a - q), abs(b - q)) > 0.8 * ry]
            if bk and (k := min(kc_hop(c, 6, 6.5, a, b) for a, b in bk + KT)) > 9: ra.append(f'chữ bán kính {s} cách bán kính gần nhất {k:.0f} pt')
    return ra


if __name__ == '__main__':
    n = 0
    for f in sys.argv[1:]:
        for s in xet(open(f, encoding='utf-8').read()): print(f'{f}: {s}'); n += 1
    print(f'ngu_canh: {n} cảnh báo')
