"""coord_check.py — đối chiếu hình học vẽ lại (loại 6) với TỌA ĐỘ trong đề/lời giải (25t).

Ý tưởng: hình vẽ 3D (hoặc 2D) là một phép chiếu song song của các điểm có tọa độ.
Phép chiếu song song = ánh xạ affine X(3D) -> p(2D): p = M·X + c (8 ẩn; 2D: 6 ẩn).
Máy lấy tọa độ các điểm có tên trên hình từ chữ của record (+ nhãn trong spec, + `toa_do:` khai tay),
khớp affine bằng bình phương tối thiểu với tọa độ 2D đã nắn (spec_r.yaml) và đo độ lệch từng điểm.

  Độ lệch lớn nhất / đường chéo khung các điểm:  <= 1,5% ĐẠT · <= 3% CẢNH BÁO · > 3% LỖI (figflow chặn)
  Cần số điểm > số ẩn tối thiểu (3D không đồng phẳng: >= 5 điểm; đồng phẳng/2D: >= 4) mới kiểm được;
  ít hơn -> KHÔNG ÁP DỤNG (ghi lý do, không chặn).

Lấy tọa độ từ chữ:  A\\left( 1;2;3 \\right), B' \\(\\left( 6;8;3 \\right)\\), \\(A'\\) có tọa độ là \\(\\left(…\\right)\\), C'(4;5;-5), Q_{1}\\left(\\dfrac{\\sqrt{3}}{2};\\dfrac{1}{2};0\\right), 2\\text{,}5
  - bỏ tên đứng sau chữ cái/ngoặc nhọn (vd \\vec{AB}\\left(…\\right) là tọa độ vectơ, không phải điểm);
  - tham số độ dài `a` (cạnh a) đặt a = 1 [25w]; bỏ tọa độ có chữ khác (x; y; z, m…); một tên có hai bộ tọa độ khác nhau -> bỏ, ghi "mơ hồ".
Tên trên hình = chữ nhãn trong spec (A1 có nhãn $A'$ -> A'); điểm phụ (Zt, Xt, Yt…) không có nhãn tên điểm -> bỏ.

Dùng:  python3 coord_check.py SPEC_R.yaml FIG MAIN.tex [--toa-do JSON]   (figflow gọi `run_check`)
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import bieuthuc as BT   # [12g] tính biểu thức an toàn
import json, math, re, sys
import numpy as np, yaml

NAME = r"([A-Z](?:_\{?[0-9A-Za-z]+\}?)?(?:'{1,3}|\^\{?\\prime\}?)?)"
SEP = r"(?:\s*\\\))?(?:\s*có\s+t(?:oạ|ọa)\s+độ\s+(?:là\s+)?)?(?:\s*\\\()?"     # B' \(\left(…  ·  \(A'\) có tọa độ là \(\left(…
PAT = re.compile(r"(?<![A-Za-z}\\])" + NAME + SEP + r"\s*(?:\\left)?\s*\(\s*([^()]{1,120}?)\s*(?:\\right)?\s*\)")
TOL_OK, TOL_ERR = 0.015, 0.03


def _num(s):
    s = s.strip().replace('\\text{,}', '.').replace('{,}', '.').replace('−', '-').replace('\\,', '').replace(' ', '')
    s = re.sub(r'(\d),(\d)', r'\1.\2', s)
    for _ in range(4):
        s = re.sub(r'\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
        s = re.sub(r'\\sqrt\{([^{}]*)\}', r'((\1)**0.5)', s)
    s = s.replace('\\cdot', '*').replace('{', '(').replace('}', ')')
    # [25w] tham số độ dài (cạnh a): đặt a = 1 (phép chiếu song song không đổi khi co giãn đều). 2a -> 2*a, a\sqrt -> a*
    s = re.sub(r'(?<=[0-9)])a', '*a', s); s = re.sub(r'a(?=[0-9(])', 'a*', s)
    if not s or not re.fullmatch(r'[-+*/().0-9 ea]+', s) or re.search(r'[b-df-z]', s): return None
    try: return float(BT.tinh(s, {'a': 1.0}))
    except Exception: return None


def norm(name):
    n = name.replace('^{\\prime}', "'").replace('^\\prime', "'").replace('{', '').replace('}', '')
    return n


def extract(text):
    """{tên: (x,y[,z])} từ chữ LaTeX; tên mơ hồ bị loại (trả về ở khóa thứ 2)."""
    found, amb = {}, set()
    for m in PAT.finditer(text):
        parts = m.group(2).split(';')
        if len(parts) not in (2, 3): continue
        v = [_num(p) for p in parts]
        if any(x is None for x in v): continue
        n = norm(m.group(1)); v = tuple(v)
        if n in found and (len(found[n]) != len(v) or any(abs(a - b) > 1e-9 for a, b in zip(found[n], v))): amb.add(n)
        found.setdefault(n, v)
    for n in amb: found.pop(n, None)
    return found, sorted(amb)


def display_names(fig):
    """điểm spec -> tên in trên hình (theo nhãn)."""
    out, extra = {}, {}
    labs = fig.get('labels') or {}
    for p in fig.get('points', {}):
        lab = labs.get(p)
        txt = lab.get('text') if isinstance(lab, dict) else None
        if txt is None:
            if lab is None and p not in labs: continue        # không có nhãn -> điểm phụ
            txt = p
        t = re.sub(r'\\(footnotesize|small|scriptsize|tiny|large|bf|it)\b', '', txt).replace('$', '').strip().replace('\\equiv', '≡')
        while re.fullmatch(r'\{.*\}', t, re.S) and t.count('{') == t.count('}'): t = t[1:-1].strip()   # [31h] nhan boc {\small $..$}
        for piece in t.split('≡'):
            m = re.match(r"\s*" + NAME + r"\s*(?:\\left)?\s*(\(.*)?$", piece.strip())
            if not m: continue
            out.setdefault(norm(m.group(1)), p)
            if m.group(2):
                e, _ = extract(piece.strip())
                extra.update(e)
    return out, extra


def fit(P2, X):
    X = np.asarray(X, float); P2 = np.asarray(P2, float)
    Xc = X - X.mean(0)
    rank = np.linalg.matrix_rank(Xc, tol=1e-9 * (np.abs(Xc).max() + 1)) if len(X) > 1 else 0
    need = {3: 5, 2: 4, 1: 3}.get(rank, 3)
    if len(X) < need: return None, rank, need
    A = np.hstack([X, np.ones((len(X), 1))])
    sol, *_ = np.linalg.lstsq(A, P2, rcond=None)
    res = np.linalg.norm(A @ sol - P2, axis=1)
    return res, rank, need


def run_check(spec_r, fig_id, main_text, record_text, manual=None):
    d = yaml.safe_load(open(spec_r, encoding='utf-8'))
    fig = (d.get('figures') or d)[fig_id]
    names, from_labels = display_names(fig)
    coords, amb = extract(record_text)
    coords.update(from_labels)
    for k, v in (manual or {}).items():
        if v is None: coords.pop(k, None)
        else: coords[k] = tuple(float(x) for x in v)
    use = [(n, names[n]) for n in names if n in coords]
    dims = {len(coords[n]) for n, _ in use}
    rep = {'diem': {n: list(coords[n]) for n, _ in use}, 'mo_ho': amb}
    if len(dims) > 1:
        rep.update(status='LỖI', ly_do='trộn tọa độ 2 và 3 thành phần'); return rep
    if not use:
        rep.update(status='KHÔNG ÁP DỤNG', ly_do='không có điểm nào trên hình có tọa độ số trong đề/lời giải'); return rep
    import geo_tikz                                       # tọa độ 2D cuối cùng (kể cả điểm suy ra: sum/mid/true…)
    px = geo_tikz.Geo(fig).px
    P2 = [list(px[p])[:2] for _, p in use]; X = [coords[n] for n, _ in use]
    res, rank, need = fit(P2, X)
    if res is None:
        rep.update(status='KHÔNG ÁP DỤNG', ly_do=f'{len(use)} điểm có tọa độ, cần >= {need} để kiểm (hạng {rank})'); return rep
    P2a = np.asarray(P2, float); diag = float(np.hypot(*(P2a.max(0) - P2a.min(0)))) or 1.0
    rel = {n: round(float(r) / diag, 4) for (n, _), r in zip(use, res)}
    worst = max(rel.values())
    rep['lech'] = rel; rep['lech_max'] = worst
    rep['status'] = 'ĐẠT' if worst <= TOL_OK else ('CẢNH BÁO' if worst <= TOL_ERR else 'LỖI')
    if rep['status'] != 'ĐẠT':
        bad = sorted(rel, key=rel.get, reverse=True)[:3]
        rep['ly_do'] = 'lệch nhiều nhất: ' + ', '.join(f'{n} {rel[n]:.1%}' for n in bad)
        loo = {}                                   # bỏ từng điểm, khớp lại, đo điểm đó -> điểm nghi sai
        for i, (n, _) in enumerate(use):
            Xs = [x for j, x in enumerate(X) if j != i]; Ps = [q for j, q in enumerate(P2) if j != i]
            r_, _, _ = fit(Ps, Xs)
            if r_ is None: continue
            A = np.hstack([np.asarray(Xs, float), np.ones((len(Xs), 1))]); sol, *_ = np.linalg.lstsq(A, np.asarray(Ps, float), rcond=None)
            loo[n] = float(np.linalg.norm(np.append(np.asarray(X[i], float), 1) @ sol - np.asarray(P2[i], float))) / diag
        if loo:
            s = max(loo, key=loo.get); rep['nghi_sai'] = s; rep['ly_do'] += f'; điểm nghi sai: {s} (lệch {loo[s]:.1%} khi khớp bằng các điểm còn lại)'
    return rep


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    a = sys.argv[1:]
    man = json.loads(a[a.index('--toa-do') + 1]) if '--toa-do' in a else None
    main = open(a[2], encoding='utf-8').read()
    print(json.dumps(run_check(a[0], a[1], main, main, man), ensure_ascii=False, indent=1))
