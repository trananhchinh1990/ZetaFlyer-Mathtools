"""Luật nắn hình L12_C2_4_4 (geo_regularize). Chỉ nắn nhỏ trong ngưỡng chồng hình (QUY_TAC G13)."""


def rules(R):
    f = 'FIG001'   # tứ diện ABCD: G trọng tâm BCD, M trung điểm CD (quan hệ khai trong spec)
    f = 'FIG002'   # tứ diện ABCD: M thuộc AD, N thuộc BC (quan hệ khai trong spec)
    f = 'FIG003'   # hình hộp ABCD.A'B'C'D' (gốc B; i: B→C, j: B→A, k: B→B')
    R.cuboid(f, ['B', 'C', 'A', 'D', "B'", "C'", "A'", "D'"])
    f = 'FIG004'   # hình hộp ABCD.A'B'C'D' (gốc D; i: D→C, j: D→A, k: D→D')
    R.cuboid(f, ['D', 'C', 'A', 'B', "D'", "C'", "A'", "B'"])
    f = 'FIG005'   # S.ABC: SA ∥ trục z (thẳng đứng), H thuộc trục z, SH ∥ AO
    R.vert(f, 'S', 'A'); R.vert(f, 'O', 'H')
