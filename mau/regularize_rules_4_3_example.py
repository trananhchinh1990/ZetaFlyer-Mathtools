"""Luật nắn hình L12_C2_4_3 (geo_regularize). Chỉ nắn nhỏ trong ngưỡng chồng hình (QUY_TAC G13)."""


def rules(R):
    for f in ('FIG002', 'FIG003'):   # hình lập phương ABCD.A'B'C'D' (đáy trên ABCD): hình hộp song song tuyệt đối
        R.cuboid(f, ['A', 'D', 'B', 'C', "A'", "D'", "B'", "C'"])
    f = 'FIG004'   # hình hộp ABCD.A'B'C'D'
    R.cuboid(f, ['B', 'C', 'A', 'D', "B'", "C'", "A'", "D'"])
    f = 'FIG005'   # hình lập phương ABCD.A'B'C'D'
    R.cuboid(f, ['A', 'B', 'D', 'C', "A'", "B'", "D'", "C'"])
    f = 'FIG006'   # nhà: OAFE, OCHE hình chữ nhật; hộp O A C B / E F H G; trục đi theo cạnh
    R.cuboid(f, ['O', 'A', 'C', 'B', 'E', 'F', 'H', 'G'])
    R.tips(f, 'O', [('Zt', 'E'), ('Xt', 'A'), ('Yt', 'C')])
    f = 'FIG008'   # hình hộp: O(000) A B E (đáy) C X Y F (đỉnh)
    R.cuboid(f, ['O', 'A', 'B', 'E', 'C', 'X', 'Y', 'F'])
    f = 'FIG010'   # hộp: đáy M1,F,... ; trục Ox,Oy,Oz thuộc các cạnh
    R.vert(f, 'Q', 'Q0', 'Q1', 'O', 'Zt'); R.horiz(f, 'O', 'R', 'Yt')
