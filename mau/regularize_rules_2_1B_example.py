"""Luật chuẩn hoá hình học cho 2.1B (Toán 12, chương II) — dùng với geo_regularize.py apply.
python3 geo_regularize.py apply geo_spec_2_1B_raw.yaml mau/regularize_rules_2_1B_example.py -o geo_spec_2_1B.yaml"""


def rules(R):
    # Hình hộp / lập phương: 12 cạnh song song tuyệt đối; đầu trục + vectơ đơn vị nằm trên trục
    R.cuboid('FIG002', ["B'", "C'", "A'", "D'", 'B', 'C', 'A', 'D'])
    for f, v8, o, ax in [
        ('FIG003', ['C', 'D', 'B', 'A', "C'", "D'", "B'", "A'"], 'C', ('B', 'D', "C'")),
        ('FIG004', ['O', 'B', 'A', 'D', 'C', 'E', 'F', 'M'], 'O', ('A', 'B', 'C')),
        ('FIG006', ['O', "B'", "D'", "C'", 'A', 'B', 'D', 'C'], 'O', ("D'", "B'", 'A')),
        ('FIG013', ['A', 'B', 'D', 'C', "A'", "B'", "D'", "C'"], 'A', ('D', 'B', "A'"))]:
        R.cuboid(f, v8); x, y, z = ax
        R.tips(f, o, [('Xt', x), ('It', x), ('Yt', y), ('Jt', y), ('Zt', z), ('Kt', z)])
    R.cuboid('FIG009', ["D'", "C'", "A'", "B'", 'D', 'C', 'A', 'B'])
    R.cuboid('FIG014', ["O'", "C'", "A'", "B'", 'O', 'C', 'A', 'B'])
    R.prism('FIG008', ['A', 'B', 'C'], ["A'", "B'", "C'"])
    # Tứ diện SABC gốc B: A thuộc By, C thuộc Bx, E thuộc Bz
    f = 'FIG016'; R.horiz(f, 'A', 'C'); R.vert(f, 'S', 'A'); R.vert(f, 'B', 'E', 'Zt')
    R.on(f, 'Yt', 'B', 'A'); R.on(f, 'Xt', 'B', 'C')
    f = 'FIG017'; R.vert(f, 'B', 'E', 'Zt', 'Kt'); R.vert(f, 'A', 'S'); R.horiz(f, 'B', 'A', 'Yt', 'Jt'); R.horiz(f, 'E', 'S')
    R.on(f, 'Xt', 'B', 'C'); R.on(f, 'It', 'B', 'C')
    # Chóp S.ABC gốc O thuộc BC: A thuộc Oy, C thuộc Ox, SH // Oy
    f = 'FIG018'; R.on(f, 'O', 'B', 'C'); R.vert(f, 'S', 'A'); R.horiz(f, 'A', 'C'); R.vert(f, 'O', 'Hz', 'Zt')
    R.on(f, 'Yt', 'O', 'A'); R.on(f, 'Xt', 'O', 'C')
    S, H, A, O = R.get(f, 'S'), R.get(f, 'Hz'), R.get(f, 'A'), R.get(f, 'O')
    R.set(f, 'S', [S[0], H[1] + (S[0] - H[0]) * (A[1] - O[1]) / (A[0] - O[0])])
    f = 'FIG019'; R.on(f, 'O', 'B', 'C'); R.vert(f, 'S', 'A'); R.horiz(f, 'A', 'C'); R.vert(f, 'O', 'H', 'Zt')
    R.on(f, 'Yt', 'O', 'A'); R.on(f, 'E', 'O', 'A'); R.on(f, 'Xt', 'O', 'C'); R.on(f, 'I', 'O', 'C')
    R.spec[f]['right_angle_size'] = 0.26          # ký hiệu góc vuông gốc lớn hơn mặc định (check báo NET_THIEU)
    # Chóp S.ABCD đáy hình thoi: O trung điểm hai đường chéo, SO thẳng đứng, M trung điểm SC
    f = 'FIG020'; R.mid(f, 'O', 'B', 'D'); R.para(f, 'A', 'B', 'C', 'D'); R.horiz(f, 'A', 'D'); R.horiz(f, 'B', 'C')
    R.set(f, 'S', [R.get(f, 'O')[0], R.get(f, 'S')[1]]); R.mid(f, 'M', 'S', 'C')
    R.on(f, 'Kt', 'O', 'S'); R.on(f, 'It', 'O', 'B'); R.on(f, 'Jt', 'O', 'C')
    f = 'FIG021'; R.vert(f, 'O', 'Q', 'Zt'); R.horiz(f, 'O', 'Yt', 'Py'); R.horiz(f, 'Q', 'P'); R.vert(f, 'P', 'Py')
    R.on(f, 'Mf', 'O', 'Xt'); R.vert(f, 'M', 'Mf'); R.vert(f, 'N', 'Nf'); R.horiz(f, 'M', 'N'); R.horiz(f, 'Mf', 'Nf'); R.vert(f, 'K0', 'K1')
    f = 'FIG022'; R.vert(f, 'Q', 'O'); R.vert(f, 'M', 'M1'); R.vert(f, 'N', 'N1'); R.vert(f, 'P', 'P1')
    R.mid(f, "K'", 'M', 'P'); R.mid(f, 'W1', 'O', 'M1'); R.mid(f, 'W2', 'O', 'P1')
    R.vert(f, "K'", 'K0', 'K1', 'K'); R.horiz(f, 'Q', 'P'); R.horiz(f, 'M', 'N'); R.horiz(f, 'O', 'P1', 'W2'); R.horiz(f, 'M1', 'N1')
    f = 'FIG034'; R.horiz(f, 'O', 'Yt', 'Yl', 'A1'); R.vert(f, 'O', 'Zt', 'E')
