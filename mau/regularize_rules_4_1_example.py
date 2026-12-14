"""Luật nắn hình L12_C2_4_1 (geo_regularize). Chỉ nắn nhỏ trong ngưỡng chồng hình (QUY_TAC G13)."""


def rules(R):
    f = 'FIG001'   # tứ diện ABCD: không có quan hệ nắn (hình gốc là tứ diện tự do)
    f = 'FIG002'   # S.ABCD: ABCD hình bình hành tâm O (O trung điểm AC và BD)
    R.para(f, 'D', 'A', 'B', 'C')
    R.mid(f, 'O', 'A', 'C')

    f = 'FIG004'   # hình hộp ABCD.A'B'C'D' (gốc B; i: B→C, j: B→A, k: B→B')
    R.cuboid(f, ['B', 'C', 'A', 'D', "B'", "C'", "A'", "D'"])

    f = 'FIG005'   # hình vuông ABCD, M trung điểm AB
    R.horiz(f, 'A', 'D'); R.horiz(f, 'B', 'C')
    R.vert(f, 'A', 'M', 'B'); R.vert(f, 'D', 'C')

    f = 'FIG006'   # hộp chữ nhật + hệ trục: O gốc, trục đi theo cạnh
    R.cuboid(f, ['O', 'X1', 'Y1', 'XY', 'Z1', 'XZ', 'YZ', 'XYZ'])
    R.tips(f, 'O', [('Zt', 'Z1'), ('Yt', 'Y1'), ('Xt', 'X1')])
