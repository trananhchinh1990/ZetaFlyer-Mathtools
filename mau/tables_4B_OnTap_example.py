# Bảng số liệu 4B (đọc từ 3 ảnh raster; kiểm cứng: tổng tần số = n, giá trị đại diện = trung điểm).
from tab_tex import chk_sum, chk_cum, chk_mid
CODE = 'T4B'
def S(vals, n): return ('sum', lambda: chk_sum(vals, n))
def M(groups, mids): return ('mid', lambda: chk_mid(groups, mids))
def ivs(lst): return ['[%s; %s)' % p for p in lst]
TABLES = []
def add(**t): t.setdefault('bold_header', False); TABLES.append(t)

# TN Câu 1 (n = 42: Q1 = x_11 trong lời giải)
g1 = ivs([('0', '20'), ('20', '40'), ('40', '60'), ('60', '80'), ('80', '100')]); f1 = ['5', '9', '12', '10', '6']
add(fig='FIG001', header=['Thời gian (phút)'] + g1, rows=[['Số học sinh'] + f1], checks=[S(f1, 42)])

# TN Câu 9 (Bảng 18, n = 44); ảnh gốc ghi nhóm cuối [60; 75) nhưng giá trị đại diện 62,5 => [60; 65) (sửa A5)
g2 = ivs([('40', '45'), ('45', '50'), ('50', '55'), ('55', '60'), ('60', '65'), ('65', '70')]); f2 = ['4', '14', '8', '10', '6', '2']
m2 = ['42,5', '47,5', '52,5', '57,5', '62,5', '67,5']
add(fig='FIG002', header=['Nhóm', 'Giá trị đại diện', 'Tần số'], bold_header=True, first='c',
    rows=[[g2[i], m2[i], f2[i]] for i in range(6)] + [['', '', '@\\(n=44\\)']], caption='Bảng 18', checks=[S(f2, 44), M(g2, m2)])

# Đúng/Sai Câu 3 (n = 100)
g3 = ivs([('50', '52'), ('52', '54'), ('54', '56'), ('56', '58'), ('58', '60')]); f3 = ['15', '20', '45', '15', '5']
add(fig='FIG003', header=['Các lớp giá trị của X'] + g3 + ['Cộng'], rows=[['@Tần số \\(n_i\\)'] + f3 + ['100']], checks=[S(f3, 100)])
