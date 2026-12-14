#!/usr/bin/env python3
"""geo_regularize.py — chuẩn hoá HÌNH HỌC cho spec geo_tikz (bước bắt buộc sau snap, trước check/export).

Ảnh gốc đo bằng pixel luôn lệch 1–3px; vẽ lại phải ĐÚNG TOÁN: điểm thuộc trục/cạnh nằm đúng trên đường đó,
vectơ đơn vị nằm trên trục, cạnh hình hộp/lăng trụ song song tuyệt đối, cạnh đứng/ngang thẳng, trung điểm đúng.

  python3 geo_regularize.py audit spec.yaml [--fig FIG016]          # liệt kê điểm lệch khỏi đường, cạnh gần song song
  python3 geo_regularize.py apply spec_raw.yaml rules.py -o spec.yaml # chạy luật trong rules.py, ghi spec mới

rules.py định nghĩa  def rules(R):  và gọi các hàm của R (f = mã hình, tên điểm như trong spec):
  R.on(f, P, A, B)          chiếu P lên đường thẳng AB (P thuộc AB / thuộc trục)
  R.tips(f, O, [(T, E),..]) chiếu đầu trục / mút vectơ đơn vị T lên đường O–E (trục đi theo cạnh OE)
  R.vert(f, *Ps) / R.horiz(f, *Ps)   cùng hoành độ / cùng tung độ (cạnh thẳng đứng / nằm ngang)
  R.mid(f, M, A, B)         M là trung điểm AB
  R.para(f, D, A, B, C)     D = A + C − B (ABCD hình bình hành)
  R.cuboid(f, [8 đỉnh])     hình hộp: thứ tự 000,100,010,110,001,101,011,111 (gốc, +u, +v, +u+v, +w, ...),
                            khớp bình phương tối thiểu → 12 cạnh song song tuyệt đối
  R.prism(f, [A,B,C], [A',B',C'])   lăng trụ: cạnh bên song song, bằng nhau (vectơ trung bình)
  R.oblique(f, toa_do, tips={'Xt': 'B', ...}, tach=True)   [25w; 25x: CHỈ khi không có ảnh gốc để chồng] DỰNG mọi điểm từ TỌA ĐỘ 3D của đề (a = 1) bằng
                            phép chiếu song song khớp với ảnh gốc (bình phương tối thiểu). tach=True: nếu có hai nét chung
                            đầu mút gần trùng (0,6°–5°, vd A'G và A'A) thì tự đổi hướng/độ dài trục lùi (gần gốc nhất) cho tách.
                            tips: đầu trục giữ tỉ lệ |O T| / |O E| như ảnh gốc. In ra phép chiếu đã chọn.
  R.set(f, P, [x, y]) / R.get(f, P)
  R.spec[f][key] = ...      sửa khóa khác (vd. right_angle_size)
Thứ tự gọi có ý nghĩa: dựng khối (cuboid/prism/para/mid) trước, rồi vert/horiz, cuối cùng on/tips.
Sau apply luôn chạy lại audit (chỉ còn các cặp không liên quan) và `geo_tikz.py check` (0 lỗi).
"""
import sys, math, itertools, argparse, importlib.util
import yaml
import numpy as np


def _load(path):
    d = yaml.safe_load(open(path, encoding='utf-8'))
    return d, (d['figures'] if 'figures' in d else d)


class R:
    def __init__(self, figs): self.spec = figs

    def get(self, f, n):
        v = self.spec[f]['points'][n]
        if isinstance(v, dict) and 'px' not in v:   # [31d] điểm dựng (elip/offset/...) không có px: lấy vị trí tính ra
            import geo_tikz
            return np.array(geo_tikz.Geo(self.spec[f]).px[n], float)
        return np.array(v['px'] if isinstance(v, dict) else v, float)

    def set(self, f, n, p):
        p = [round(float(p[0]), 2), round(float(p[1]), 2)]
        v = self.spec[f]['points'][n]
        if isinstance(v, dict): v['px'] = p
        else: self.spec[f]['points'][n] = p

    def on(self, f, n, a, b):
        A, B, P = self.get(f, a), self.get(f, b), self.get(f, n)
        d = (B - A) / np.linalg.norm(B - A)
        self.set(f, n, A + d * np.dot(P - A, d))

    def tips(self, f, o, pairs):
        for t, e in pairs: self.on(f, t, o, e)

    def vert(self, f, *ns):
        x = np.mean([self.get(f, n)[0] for n in ns])
        for n in ns: self.set(f, n, [x, self.get(f, n)[1]])

    def horiz(self, f, *ns):
        y = np.mean([self.get(f, n)[1] for n in ns])
        for n in ns: self.set(f, n, [self.get(f, n)[0], y])

    def mid(self, f, m, a, b): self.set(f, m, (self.get(f, a) + self.get(f, b)) / 2)

    def para(self, f, d, a, b, c): self.set(f, d, self.get(f, a) + self.get(f, c) - self.get(f, b))

    def cuboid(self, f, v8):
        bits = [(i, j, k) for k in (0, 1) for j in (0, 1) for i in (0, 1)]
        P = np.array([self.get(f, n) for n in v8])
        X = np.array([[1, i, j, k] for i, j, k in bits], float)
        c, *_ = np.linalg.lstsq(X, P, rcond=None)
        for n, q in zip(v8, X @ c): self.set(f, n, q)

    def oblique(self, f, coords, tips=None, tach=True, origin=None, lo=0.6, hi=5.0):
        """[25w] Mọi điểm có tọa độ 3D -> pixel bằng p = c + M·X; M, c khớp ảnh gốc; tự tách nét gần trùng."""
        pts = self.spec[f]['points']
        keys = [k for k in coords if k in pts]
        X = np.array([list(coords[k]) + [0] * (3 - len(coords[k])) for k in keys], float)
        P = np.array([self.get(f, k) for k in keys])
        A = np.hstack([X, np.ones((len(X), 1))])
        if np.linalg.matrix_rank(A) < 4: raise ValueError(f'{f}: oblique cần >= 4 điểm không đồng phẳng có tọa độ')
        sol, *_ = np.linalg.lstsq(A, P, rcond=None); M0, c = sol[:3].T.copy(), sol[3]
        tip_ratio = {}
        o = origin or next((k for k in keys if not any(coords[k])), keys[0])
        for t, e in (tips or {}).items():
            if t in pts and e in pts:
                tip_ratio[t] = (e, np.linalg.norm(self.get(f, t) - self.get(f, o)) / max(1e-9, np.linalg.norm(self.get(f, e) - self.get(f, o))))

        def place(M):
            q = {k: c + M @ X[i] for i, k in enumerate(keys)}
            O = q.get(o, self.get(f, o))
            for t, (e, r) in tip_ratio.items():
                if e in q: q[t] = O + r * (q[e] - O)
            return q

        def overlaps(q, h=hi):
            segs = [(a, b) for a, b in _segs(self.spec[f]) if a in q and b in q and a != b]
            bad = []
            for (a, b), (cc, d) in itertools.combinations(segs, 2):
                com = {a, b} & {cc, d}
                if len(com) != 1: continue
                m = com.pop(); u = q[b if a == m else a] - q[m]; v = q[d if cc == m else cc] - q[m]
                lu, lv = np.linalg.norm(u), np.linalg.norm(v)
                if lu < 1 or lv < 1: continue
                ang = math.degrees(math.acos(max(-1, min(1, float(u @ v) / lu / lv))))
                p1, p2 = (b if a == m else a), (d if cc == m else cc)
                if all(n in coords for n in (m, p1, p2)):          # 3D thật sự cùng phương -> trùng là đúng, bỏ qua
                    U = np.subtract(coords[p1], coords[m]); V = np.subtract(coords[p2], coords[m])
                    if np.linalg.norm(np.cross(U, V)) < 1e-9 * (np.linalg.norm(U) * np.linalg.norm(V) + 1e-12): continue
                    if ang < h: bad.append((ang, f'{m}{p1}/{m}{p2}')); continue
                if lo < ang < h: bad.append((ang, f'{m}{b if a == m else a}/{m}{d if cc == m else cc}'))
            return bad

        q = place(M0); bad = overlaps(q); M = M0
        if bad and tach:
            # trục lùi = cột có hướng xiên nhất (không đứng, không ngang)
            col = max(range(3), key=lambda j: min(abs(M0[0, j]), abs(M0[1, j])) / (np.linalg.norm(M0[:, j]) + 1e-9))
            L0 = np.linalg.norm(M0[:, col]); a0 = math.atan2(M0[1, col], M0[0, col]); best = None
            ref = max(np.linalg.norm(M0[:, j]) for j in range(3))
            for da in np.radians(np.arange(-40, 41, 2.5)):
                for k in np.arange(0.35, 0.85, 0.05):
                    Mt = M0.copy(); Mt[:, col] = k * ref * np.array([math.cos(a0 + da), math.sin(a0 + da)])
                    if overlaps(place(Mt), hi + 3): continue   # tách có dư (>= hi + 3°) cho dễ đọc
                    cost = abs(da) + abs(k * ref - L0) / ref
                    if best is None or cost < best[0]: best = (cost, Mt, math.degrees(da), k)
            if best is None: raise ValueError(f'{f}: oblique không tách được nét gần trùng {bad} — xem lại tọa độ/cạnh')
            M = best[1]; q = place(M)
            print(f'{f}: oblique đổi trục lùi (cột {"xyz"[col]}) {best[2]:+.1f}°, dài {best[3]:.2f}·trục dài nhất để tách {[b for _, b in bad]}')
        for k, v in q.items(): self.set(f, k, v)
        return q

    def prism(self, f, base, top):
        w = np.mean([self.get(f, t) - self.get(f, b) for b, t in zip(base, top)], axis=0)
        for b, t in zip(base, top): self.set(f, t, self.get(f, b) + w)


def _pts(f):
    return {k: tuple(v['px'] if isinstance(v, dict) else v) for k, v in f['points'].items()
            if isinstance(v, list) or (isinstance(v, dict) and 'px' in v)}


def _segs(f):
    out = []
    for e in (f.get('solid') or []) + (f.get('dashed') or []):
        ch = e.split('-'); out.append((ch[0], ch[-1]))
        out += [(ch[i], ch[i + 1]) for i in range(len(ch) - 1)] if len(ch) > 2 else []
    for v in f.get('vectors') or []:
        a, b = (v.split('->') if isinstance(v, str) else (v['from'], v['to']))
        out.append((a, b))
    return sorted(set(out))


def audit(figs, only=None):
    """Điểm cách một đường đã vẽ 0.15–4px (gần như thuộc đường) và cặp cạnh lệch song song 0.3–2.5°."""
    rows = []
    for k, f in figs.items():
        if only and k != only: continue
        p, sg = _pts(f), _segs(f)
        for a, b in sg:
            if a not in p or b not in p: continue
            (x1, y1), (x2, y2) = p[a], p[b]; L = math.hypot(x2 - x1, y2 - y1)
            if L < 1: continue
            for n, (x, y) in p.items():
                if n in (a, b): continue
                t = ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / L ** 2
                d = abs((x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)) / L
                if -0.15 < t < 1.15 and 0.15 < d < 4:
                    rows.append(f'{k}: {n} lệch {d:.2f}px khỏi đường {a}-{b} (t={t:.2f})')
        for (a, b), (c, d) in itertools.combinations(sg, 2):
            if len({a, b, c, d}) < 4 or not all(n in p for n in (a, b, c, d)): continue
            u = (p[b][0] - p[a][0], p[b][1] - p[a][1]); v = (p[d][0] - p[c][0], p[d][1] - p[c][1])
            lu, lv = math.hypot(*u), math.hypot(*v)
            if min(lu, lv) < 15: continue
            ang = math.degrees(math.asin(min(1, abs(u[0] * v[1] - u[1] * v[0]) / (lu * lv))))
            if 0.3 < ang < 2.5: rows.append(f'{k}: {a}{b} // {c}{d}? lệch {ang:.2f}°')
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a1 = sub.add_parser('audit'); a1.add_argument('spec'); a1.add_argument('--fig')
    a2 = sub.add_parser('apply'); a2.add_argument('spec'); a2.add_argument('rules'); a2.add_argument('-o', '--out', required=True)
    a = ap.parse_args()
    doc, figs = _load(a.spec)
    if a.cmd == 'audit':
        rows = audit(figs, a.fig)
        print('\n'.join(rows) if rows else 'Không có điểm/cạnh gần-mà-chưa-khớp.')
        print(f'[{len(rows)} mục] Mục là quan hệ toán thật (điểm thuộc trục/cạnh, cạnh song song) → thêm luật vào rules.py; '
              'mục ngẫu nhiên (hai đối tượng không liên quan) → bỏ qua.')
        return
    spec = importlib.util.spec_from_file_location('rules', a.rules); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    r = R(figs); before = {k: _pts(f) for k, f in figs.items()}
    m.rules(r)
    for k, f in figs.items():
        for n, q in _pts(f).items():
            p0 = before[k].get(n)
            if p0 and math.hypot(q[0] - p0[0], q[1] - p0[1]) > 5:
                print(f'CẢNH BÁO {k}: {n} dời {math.hypot(q[0]-p0[0], q[1]-p0[1]):.1f}px (>5px: xem lại luật hoặc tọa độ đo)')
    yaml.safe_dump(doc, open(a.out, 'w', encoding='utf-8'), allow_unicode=True, sort_keys=False)
    print(f'Đã ghi {a.out}')


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main()
