#!/usr/bin/env python3
"""selftest_25w.py — kiểm nhanh các phần MÁY làm thay model (chạy sau mỗi lần sửa tool):  python3 selftest_25w.py
In ĐẠT/LỖI từng mục; mã thoát 1 nếu có LỖI."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dukien, coord_check
import numpy as np

bad = 0
def ok(name, cond):
    global bad
    print(('ĐẠT ' if cond else 'LỖI ') + name); bad += (not cond)

# 1. đọc dữ kiện từ chữ LaTeX
T = (r"Gọi~\(G\)~trọng~tâm~tam~giác~\(ABC\). Cho~hình~lập~phương~\(ABCD\text{.}A'B'C'D'\)~có~cạnh~\(a\). "
     r"\(M\)~là~trung~điểm~của~cạnh~\(SB\). Đáy~\(ABCD\)~là~hình~vuông. \(I\)~là~giao~điểm~của~\(AC\)~và~\(BD\). "
     r"tam~giác~\(ABC\)~đều. \(K\in AC\). \(MN\)~song~song~với~\(BC\).")
R = {(r['loai'], ' '.join(r['diem'])) for r in dukien.extract(T)}
for want in [('trong_tam', 'G A B C'), ('hop', "A B C D A' B' C' D'"), ('trung_diem', 'M S B'), ('hbh', 'A B C D'),
             ('giao', 'I A C B D'), ('deu', 'A B C'), ('thuoc', 'K A C'), ('song_song', 'M N B C')]:
    ok(f'dukien đọc {want}', want in R)

# 2. kiểm quan hệ trên điểm 2D
px = {'A': (0, 0), 'B': (10, 0), 'C': (13, 6), 'D': (3, 6), 'G': (23 / 3, 2), 'M': (5, 0)}
rows = dukien.check([{'loai': 'hbh', 'diem': ['A', 'B', 'C', 'D'], 'cau': ''},
                     {'loai': 'trong_tam', 'diem': ['G', 'A', 'B', 'C'], 'cau': ''},
                     {'loai': 'trung_diem', 'diem': ['M', 'A', 'C'], 'cau': ''}], px, 20)
ok('hbh đúng', rows[0]['ok'] is True); ok('trọng tâm đúng', rows[1]['ok'] is True); ok('trung điểm sai bị bắt', rows[2]['ok'] is False)

# 3. tọa độ theo tham số a
e, _ = coord_check.extract(r"\(G\left( \frac{2a}{3};\frac{a}{3};0 \right)\), \(A'\left( 0;0;a \right)\), \(\vec{CD}\left( -a;0;0 \right)\)")
ok('coord_check đọc G(2a/3;a/3;0) với a = 1', np.allclose(e.get('G', (9, 9, 9)), (2 / 3, 1 / 3, 0)))
ok('coord_check bỏ tọa độ vectơ', 'D' not in e)

# 4. R.oblique tách nét gần trùng (lập phương, G trọng tâm ABC, A'G vs A'A)
import geo_regularize as GR
pts = {'A': [180, 383], 'B': [75, 485], 'C': [308, 485], 'D': [409, 385], "A'": [175, 121], "B'": [75, 220],
       "C'": [308, 220], "D'": [408, 121], 'G': [188, 451]}
spec = {'F': {'points': {k: list(v) for k, v in pts.items()}, 'dashed': ["A-A'", "A'-G", 'A-G'], 'solid': ['B-C']}}
r = GR.R(spec)
q = r.oblique('F', {'A': (0, 0, 0), 'B': (1, 0, 0), 'C': (1, 1, 0), 'D': (0, 1, 0), "A'": (0, 0, 1), "B'": (1, 0, 1),
                    "C'": (1, 1, 1), "D'": (0, 1, 1), 'G': (2 / 3, 1 / 3, 0)})
u = q['A'] - q["A'"]; v = q['G'] - q["A'"]
ang = np.degrees(np.arccos(u @ v / np.linalg.norm(u) / np.linalg.norm(v)))
ok(f"oblique tách A'A / A'G ({ang:.1f}° >= 5°)", ang >= 5)
ok('oblique giữ G là trọng tâm', np.allclose(q['G'], (q['A'] + q['B'] + q['C']) / 3, atol=1e-6))

print('KẾT QUẢ:', 'ĐẠT' if not bad else f'{bad} LỖI'); sys.exit(1 if bad else 0)
