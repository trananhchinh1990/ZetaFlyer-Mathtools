"""Luật nắn hình L12_C3_3_1_1 (geo_regularize). [25x] Chỉ NẮN NHỎ trong ngưỡng chồng hình (QUY_TAC G13);
quan hệ đề mà ảnh gốc không vẽ đúng -> giữ như gốc, figflow ghi QA."""
import numpy as np


def rules(R):
    f = 'FIG013'   # Bài 45: hình hộp O(000) C(+x) A(+y) B O1(+z) C1 A1 B1; trục đi theo cạnh
    R.cuboid(f, ['O', 'C', 'A', 'B', 'O1', 'C1', 'A1', 'B1'])
    R.tips(f, 'O', [('Zt', 'O1'), ('Yt', 'A'), ('Xt', 'C')])

    f = 'FIG001'   # Ví dụ 9: A ≡ O; B ∈ Ox, D ∈ Oy, S ∈ Oz; ABCD hình chữ nhật
    R.para(f, 'C', 'B', 'A', 'D')            # C = B + D − A
    R.horiz(f, 'A', 'D', 'Yt'); R.vert(f, 'A', 'S', 'Zt')
    R.tips(f, 'A', [('Xt', 'B'), ('Yt', 'D'), ('Zt', 'S')])

    f = 'FIG005'   # Ví dụ 15: lăng trụ đứng OAB.O'A'B'; A ∈ Ox, O' ∈ Oy, Oz thẳng đứng
    R.prism(f, ['O', 'A', 'B'], ['O1', 'A1', 'B1'])
    R.vert(f, 'O', 'Zt')
    R.tips(f, 'O', [('Xt', 'A'), ('Yt', 'O1')])

    f = 'FIG008'   # Bài 19: hình hộp ABCD.A'B'C'D' (A 000, B +u, D +v, C, A' +w ...)
    R.cuboid(f, ['A', 'B', 'D', 'C', 'A1', 'B1', 'D1', 'C1'])

    f = 'FIG011'   # Bài 27: MK ⊥ NP, NP nằm ngang, MK thẳng đứng như hình.
    # [25x] Theo tọa độ đề K nằm NGOÀI đoạn NP; hình gốc vẽ K giữa N, P -> GIỮ NHƯ GỐC, báo QA/nhóm 2 (chồng hình là chuẩn).
    R.horiz(f, 'N', 'K', 'P'); R.vert(f, 'K', 'M')

    f = 'FIG012'   # Bài 33: OACB/EFHG hình hộp. [25x] mái P, Q giữ như gốc (gốc cao hơn z = 4 -> QA, không nắn)
    R.cuboid(f, ['O', 'A', 'C', 'B', 'E', 'F', 'H', 'G'])
    R.tips(f, 'O', [('Zt', 'E'), ('Xt', 'A'), ('Yt', 'C')])

    f = 'FIG014'   # Bài 45: hình hộp O C A B O' C' A' B'; I trung điểm O'B'
    R.cuboid(f, ['O', 'C', 'A', 'B', 'O1', 'C1', 'A1', 'B1'])
    R.tips(f, 'O', [('Zt', 'O1'), ('Yt', 'A'), ('Xt', 'C')])

    f = 'FIG019'   # Bài 49: G trọng tâm ABC (khai trong spec), O và P trên đường thẳng đứng qua G
    R.horiz(f, 'A', 'C'); R.vert(f, 'G', 'O', 'Pt')

    f = 'FIG023'   # Bài 50: A'B'C'D' đồng dạng ABCD qua S cùng tỉ số (SA' = SB' = SC' = SD'); hình gốc vẽ SO xiên — giữ
    S = R.get(f, 'S'); A, A1 = R.get(f, 'A'), R.get(f, 'A1')
    t = float(np.dot(A1 - S, A - S) / np.dot(A - S, A - S))
    for p in ('B', 'C', 'D'):
        R.set(f, p + '1', list(S + t * (R.get(f, p) - S)))
