#!/usr/bin/env python3
"""dukien.py — [25w] TỰ ĐỘNG đọc DỮ KIỆN HÌNH từ chữ của record (đề + lời giải) và KIỂM chúng trên hình đã nắn.

Mục đích: không phụ thuộc khả năng suy luận của model. Model không cần tự nghĩ ra quan hệ — máy đọc từ đề,
máy kiểm trên hình, máy in đúng dòng luật cần thêm vào rules.py khi hình sai.

Quan hệ đọc được (chữ tiếng Việt trong LaTeX):
  trung_diem   "M là trung điểm (của) (đoạn thẳng|cạnh) AB", "trung điểm M của AB"           -> M = (A+B)/2
  trong_tam    "G là trọng tâm (của) tam giác ABC", "trọng tâm G của tam giác ABC"           -> G = (A+B+C)/3
  hbh          "hình bình hành|chữ nhật|vuông|thoi ABCD" (cả "đáy ABCD là hình vuông")       -> A + C = B + D
  hop          "hình hộp (chữ nhật)|lập phương ABCD.A'B'C'D'"                                   -> 2 đáy hbh, 4 cạnh bên bằng nhau
  lang_tru     "lăng trụ (đứng|đều) ABC.A'B'C'"                                                -> 3 cạnh bên bằng nhau (vectơ)
  giao         "I là giao điểm (của) AC và BD", "AC cắt BD tại I"                             -> I thuộc AC và BD
  thuoc        "M thuộc (cạnh|đoạn thẳng|đường thẳng|trục) AB", "M ∈ AB"                     -> A, B, M thẳng hàng
  song_song    "AB song song (với) CD", "AB // CD", "AB ∥ CD"                                 -> AB ∥ CD
  deu          "tam giác ABC đều", "tam giác đều ABC"   (KHÔNG kiểm được trên hình chiếu 3D: chỉ báo; hình phẳng / vẽ tay
               phải dựng bằng góc 120° hoặc tọa độ, xem QUY_TAC_VE_HINH G16)
Chỉ kiểm các quan hệ BẤT BIẾN qua phép chiếu song song (trung điểm, trọng tâm, song song, thẳng hàng, hình bình hành)
nên đúng cho mọi hình không gian vẽ theo phép chiếu song song.

Dùng:
  python3 dukien.py MAIN.tex FIG [--spec SPEC.yaml]     in dữ kiện + dòng luật gợi ý (R.mid / R.para / R.cuboid ...)
  (figflow gọi extract() + check() sau bước nắn; quan hệ sai -> CHẶN, kèm dòng luật cần thêm)
"""
import math, re, sys

NM = r"[A-Z](?:_\{?[0-9]+\}?)?(?:'{1,3}|\^\{?\\prime\}?)?"
SEQ = r"((?:%s){2,8})" % NM
ONE = r"(%s)" % NM


def names(seq):
    return [n.replace('^{\\prime}', "'").replace('^\\prime', "'").replace('{', '').replace('}', '')
            for n in re.findall(NM, seq)]


def plain(t):
    """LaTeX -> chữ phẳng đủ để dò quan hệ."""
    t = t.replace('~', ' ').replace('\\text{.}', '.').replace('\\,', '').replace('\\ ', ' ')
    t = re.sub(r'\\(?:\(|\)|left|right|mathrm|text)\b', ' ', t)
    t = t.replace('\\(', ' ').replace('\\)', ' ').replace('\\parallel', '//').replace('∥', '//')
    t = re.sub(r'\\in\b', '∈', t)
    t = re.sub(r'\\textbf\{([^{}]*)\}', r'\1', t)
    t = re.sub(r"\(\s*([A-Z][A-Z0-9_{}'.]*)\s*\)", r'\1', t)            # (ABCD) -> ABCD
    t = re.sub(r'(?<=[A-Z\'}])\s*\.\s*(?=[A-Z])', '.', t)          # S.ABCD / ABCD.A'B'C'D'
    t = re.sub(r'[ \t]+', ' ', t)
    return t


PATS = [
    ('trung_diem', r"%s (?:là )?trung điểm (?:của )?(?:đoạn thẳng |đoạn |cạnh )?%s" % (ONE, SEQ), lambda m: [names(m[1])[0]] + names(m[2])[:2]),
    ('trung_diem', r"trung điểm %s (?:của )?(?:đoạn thẳng |đoạn |cạnh )?%s" % (ONE, SEQ), lambda m: [names(m[1])[0]] + names(m[2])[:2]),
    ('trong_tam', r"%s (?:là )?trọng tâm (?:của )?(?:tam giác |tứ diện )?%s" % (ONE, SEQ), lambda m: [names(m[1])[0]] + names(m[2])),
    ('trong_tam', r"trọng tâm %s (?:của )?(?:tam giác |tứ diện )?%s" % (ONE, SEQ), lambda m: [names(m[1])[0]] + names(m[2])),
    ('hop', r"hình (?:hộp(?: chữ nhật)?|lập phương) %s\.%s" % (SEQ, SEQ), lambda m: names(m[1])[:4] + names(m[2])[:4]),
    ('lang_tru', r"lăng trụ(?: đứng| đều| tam giác)* %s\.%s" % (SEQ, SEQ), lambda m: names(m[1]) + names(m[2])),
    ('hbh', r"(?:hình (?:bình hành|chữ nhật|vuông|thoi)) %s" % SEQ, lambda m: names(m[1])[:4]),
    ('hbh', r"(?:[Đđ]áy|[Tt]ứ giác) %s (?:là )?hình (?:bình hành|chữ nhật|vuông|thoi)" % SEQ, lambda m: names(m[1])[:4]),
    ('giao', r"%s (?:là )?giao điểm (?:của )?(?:hai )?(?:đường thẳng |đường chéo )?%s và %s" % (ONE, SEQ, SEQ),
     lambda m: [names(m[1])[0]] + names(m[2])[:2] + names(m[3])[:2]),
    ('giao', r"%s cắt %s tại %s" % (SEQ, SEQ, ONE), lambda m: [names(m[3])[0]] + names(m[1])[:2] + names(m[2])[:2]),
    ('thuoc', r"%s ?(?:thuộc|∈|nằm trên) ?(?:cạnh |đoạn thẳng |đoạn |đường thẳng |tia )?%s" % (ONE, SEQ), lambda m: [names(m[1])[0]] + names(m[2])[:2]),
    ('song_song', r"%s ?(?:song song(?: với)?|//) ?%s" % (SEQ, SEQ), lambda m: names(m[1])[:2] + names(m[2])[:2]),
    ('deu', r"tam giác %s (?:là tam giác )?đều" % SEQ, lambda m: names(m[1])[:3]),
    ('deu', r"tam giác đều %s" % SEQ, lambda m: names(m[1])[:3]),
]


def extract(text):
    """-> list of {'loai', 'diem': [...], 'cau': đoạn chữ}. Bỏ trùng."""
    t = plain(text); out, seen = [], set()
    for loai, pat, get in PATS:
        for m in re.finditer(pat, t):
            try: d = get(m)
            except IndexError: continue
            need = {'trung_diem': 3, 'trong_tam': 4, 'hop': 8, 'hbh': 4, 'giao': 5, 'thuoc': 3, 'song_song': 4, 'deu': 3}.get(loai)
            if loai == 'lang_tru' and (len(d) < 6 or len(d) % 2): continue
            if need and len(d) != need: continue
            if loai == 'trong_tam' and len(d) != 4: continue
            k = (loai, tuple(d))
            if k in seen: continue
            seen.add(k); out.append({'loai': loai, 'diem': d, 'cau': m.group(0)[:90]})
    return out


RULE_HINT = {
    'trung_diem': lambda d: f"R.mid(f, '{d[0]}', '{d[1]}', '{d[2]}')",
    'trong_tam': lambda d: f"spec: {d[0]}: {{centroid: {d[1:]}}}",
    'hbh': lambda d: f"R.para(f, '{d[3]}', '{d[0]}', '{d[1]}', '{d[2]}')   # {d[3]} = {d[0]} + {d[2]} − {d[1]}",
    'hop': lambda d: f"R.cuboid(f, {[d[0], d[1], d[3], d[2], d[4], d[5], d[7], d[6]]})   # thứ tự 000,100,010,110,001,..."
                     f"  hoặc R.oblique(f, toa_do, ...)",
    'lang_tru': lambda d: f"R.prism(f, {d[:len(d)//2]}, {d[len(d)//2:]})",
    'giao': lambda d: f"spec: {d[0]}: {{inter: [[{d[1]}, {d[2]}], [{d[3]}, {d[4]}]]}}",
    'thuoc': lambda d: f"R.on(f, '{d[0]}', '{d[1]}', '{d[2]}')",
    'song_song': lambda d: f"đặt {d[3]} = {d[2]} + k·({d[1]} − {d[0]}) (R.set) hoặc dựng bằng R.para",
    'deu': lambda d: "không kiểm được trên hình chiếu: dựng bằng tọa độ (R.oblique) hoặc góc 120° (vẽ tay, assert)",
}


def _d(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])


def _line_dist(p, a, b):
    L = _d(a, b)
    return abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / L if L > 1e-9 else _d(p, a)


def _ang(u, v):
    lu, lv = math.hypot(*u), math.hypot(*v)
    if lu < 1e-9 or lv < 1e-9: return 0.0
    return math.degrees(math.asin(min(1.0, abs(u[0] * v[1] - u[1] * v[0]) / (lu * lv))))


def check(rels, px, diag, tol=0.012, tol_deg=1.0):
    """px: {tên hiển thị: (x,y)}. -> list of {'loai','diem','ok':True/False/None,'lech','goi_y'} (None = không kiểm)."""
    res = []
    T = max(2.0, tol * diag)
    for r in rels:
        d, L = r['diem'], r['loai']
        row = dict(r, ok=None, lech='', goi_y=RULE_HINT.get(L, lambda d: '')(d))
        if L == 'deu' or not all(n in px for n in d):
            row['lech'] = 'không kiểm (quan hệ không bất biến qua phép chiếu)' if L == 'deu' else \
                'thiếu điểm trên hình: ' + ','.join(n for n in d if n not in px)
            res.append(row); continue
        P = [px[n] for n in d]
        if L == 'trung_diem':
            e = _d(P[0], ((P[1][0] + P[2][0]) / 2, (P[1][1] + P[2][1]) / 2)); ok = e <= T; row['lech'] = f'{e:.1f}px'
        elif L == 'trong_tam':
            c = (sum(p[0] for p in P[1:]) / 3, sum(p[1] for p in P[1:]) / 3)
            e = _d(P[0], c); ok = e <= T; row['lech'] = f'{e:.1f}px'
        elif L == 'hbh':
            e = _d((P[0][0] + P[2][0], P[0][1] + P[2][1]), (P[1][0] + P[3][0], P[1][1] + P[3][1])) / 2
            ok = e <= T; row['lech'] = f'{e:.1f}px'
        elif L == 'hop':
            A, B, C, D, A1, B1, C1, D1 = P
            es = [_d((A[0] + C[0], A[1] + C[1]), (B[0] + D[0], B[1] + D[1])) / 2,
                  _d((A1[0] + C1[0], A1[1] + C1[1]), (B1[0] + D1[0], B1[1] + D1[1])) / 2]
            w = (A1[0] - A[0], A1[1] - A[1])
            es += [_d((Q1[0] - Q[0], Q1[1] - Q[1]), w) for Q, Q1 in ((B, B1), (C, C1), (D, D1))]
            e = max(es); ok = e <= T; row['lech'] = f'{e:.1f}px'
        elif L == 'lang_tru':
            k = len(P) // 2; w = (P[k][0] - P[0][0], P[k][1] - P[0][1])
            e = max(_d((P[k + i][0] - P[i][0], P[k + i][1] - P[i][1]), w) for i in range(k)); ok = e <= T; row['lech'] = f'{e:.1f}px'
        elif L == 'giao':
            e = max(_line_dist(P[0], P[1], P[2]), _line_dist(P[0], P[3], P[4])); ok = e <= T; row['lech'] = f'{e:.1f}px'
        elif L == 'thuoc':
            e = _line_dist(P[0], P[1], P[2]); ok = e <= T; row['lech'] = f'{e:.1f}px'
        elif L == 'song_song':
            a = _ang((P[1][0] - P[0][0], P[1][1] - P[0][1]), (P[3][0] - P[2][0], P[3][1] - P[2][1]))
            ok = a <= tol_deg; row['lech'] = f'{a:.2f}°'
        else:
            ok = None
        row['ok'] = ok; res.append(row)
    return res


def fig_px(fd):
    """{tên hiển thị: (x, y)} của mọi điểm (kể cả điểm suy ra) — dùng geo_tikz.Geo + nhãn trong spec."""
    import pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import geo_tikz, coord_check
    px = {k: (float(v[0]), float(v[1])) for k, v in geo_tikz.Geo(fd).px.items()}
    try: disp, _ = coord_check.display_names(fd)          # tên in trên hình -> khóa spec (A1 có nhãn $A'$ -> A')
    except Exception: disp = {}
    out = dict(px)
    for n, k in disp.items():
        if k in px: out[n] = px[k]
    return out


def summary(rows):
    bad = [r for r in rows if r['ok'] is False]
    ok = [r for r in rows if r['ok'] is True]
    return ('LỖI' if bad else ('ĐẠT' if ok else 'KHÔNG ÁP DỤNG')), ok, bad


def main():
    import argparse, yaml
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('main'); ap.add_argument('fig'); ap.add_argument('--spec')
    a = ap.parse_args()
    t = open(a.main, encoding='utf-8').read()
    i = t.find('fig/' + a.fig); i = i if i >= 0 else t.find(a.fig)
    s = t.rfind('\\begin{ex}', 0, i); e = t.find('\\end{ex}', i)
    rels = extract(t[s:e] if s >= 0 and e > 0 else t)
    print(f'{a.fig}: {len(rels)} dữ kiện hình đọc từ record')
    for r in rels: print(f"  {r['loai']:<10} {' '.join(r['diem']):<24} « {r['cau']} »\n             luật: {RULE_HINT[r['loai']](r['diem'])}")
    if a.spec:
        d = yaml.safe_load(open(a.spec, encoding='utf-8')); fd = d['figures'][a.fig] if 'figures' in d else d[a.fig]
        px = fig_px(fd); xs = [p[0] for p in px.values()]; ys = [p[1] for p in px.values()]
        rows = check(rels, px, math.hypot(max(xs) - min(xs), max(ys) - min(ys)))
        st, ok, bad = summary(rows); print('KIỂM:', st)
        for r in rows: print(f"  {'ĐẠT ' if r['ok'] else ('SAI ' if r['ok'] is False else '--  ')}{r['loai']:<10} {' '.join(r['diem']):<20} {r['lech']}"
                             + (f"  -> thêm: {r['goi_y']}" if r['ok'] is False else ''))


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
