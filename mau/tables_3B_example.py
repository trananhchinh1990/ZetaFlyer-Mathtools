# Bảng số liệu 3B (đọc từ 7 ảnh raster; kiểm cứng: tổng tần số = n trong lời giải, tích lũy = tổng dồn, giá trị đại diện = trung điểm,
# dữ liệu thô ghép nhóm phải ra đúng bảng tần số FIG005).
from tab_tex import chk_sum, chk_cum, chk_mid
CODE = 'T3B'
def S(vals, n): return ('sum', lambda: chk_sum(vals, n))
def C(f, c): return ('cum', lambda: chk_cum(f, c))
def M(groups, mids): return ('mid', lambda: chk_mid(groups, mids))
def ivs(lst): return ['[%s; %s)' % p for p in lst]
TABLES = []
def add(**t): t.setdefault('bold_header', False); TABLES.append(t)

# Câu 3 (n = 40 cây; R = 90 - 30 trong lời giải)
g1 = ivs([('30', '40'), ('40', '50'), ('50', '60'), ('60', '70'), ('70', '80'), ('80', '90')])
f1 = ['4', '10', '14', '6', '4', '2']; c1 = ['4', '14', '28', '34', '38', '40']
add(fig='FIG001', header=['Nhóm', 'Tần số', 'Tần số tích lũy'], first='c', bold_header=True,
    rows=[[g1[i], f1[i], c1[i]] for i in range(6)] + [['', '@\\(n=40\\)', '']], checks=[S(f1, 40), C(f1, c1)])

# Câu 4 / TN (n = 56)
g2 = ivs([('9,5', '12,5'), ('12,5', '15,5'), ('15,5', '18,5'), ('18,5', '21,5'), ('21,5', '24,5')]); f2 = ['3', '12', '15', '24', '2']
add(fig='FIG002', header=['Thời gian (phút)'] + g2, rows=[['Số học sinh'] + f2], checks=[S(f2, 56)])

# Câu 9 / TN (n = 500)
g3 = ivs([('150', '154'), ('154', '158'), ('158', '162'), ('162', '166'), ('166', '170')]); m3 = ['152', '156', '160', '164', '168']; f3 = ['25', '50', '200', '175', '50']
add(fig='FIG003', header=['Lớp chiều cao', 'Giá trị đại diện', 'Tần số'], first='c', bold_header=True,
    rows=[[g3[i], m3[i], f3[i]] for i in range(5)], checks=[S(f3, 500), M(g3, m3)])

# Đúng/Sai Câu 1: dữ liệu thô 40 ô tô (4 hàng x 10), nhóm phải ra 4, 11, 7, 8, 8, 2
raw = [['48,5', '43', '50', '55', '45', '60', '53', '55,5', '44', '65'],
       ['51', '62,5', '41', '44,5', '57', '57', '68', '49', '46,5', '53,5'],
       ['61', '49,5', '54', '62', '59', '56', '47', '50', '60', '61'],
       ['49,5', '52,5', '57', '47', '60', '55', '45', '47,5', '48', '61,5']]
g5 = ivs([('40', '45'), ('45', '50'), ('50', '55'), ('55', '60'), ('60', '65'), ('65', '70')]); f5 = ['4', '11', '7', '8', '8', '2']
def _grp():
    v = [float(x.replace(',', '.')) for r in raw for x in r]; e = [40, 45, 50, 55, 60, 65, 70]
    c = [str(sum(e[i] <= x < e[i + 1] for x in v)) for i in range(6)]
    return None if (len(v) == 40 and c == f5) else 'dữ liệu thô (%d số) ghép nhóm ra %s ≠ %s' % (len(v), c, f5)
add(fig='FIG004', rows=raw, border=False, first='c', checks=[('raw', _grp)])
for fg in ('FIG005', 'FIG006'):   # cùng một bảng (ý a đề, và lời giải ý a)
    add(fig=fg, header=['Nhóm', 'Tần số'], first='c', bold_header=True, rows=[[g5[i], f5[i]] for i in range(6)] + [['', '@\\(n=40\\)']], checks=[S(f5, 40), ('raw', _grp)])

# Đúng/Sai Câu 3 (n = 120)
g7 = ivs([('21', '21,5'), ('21,5', '22'), ('22', '22,5'), ('22,5', '23'), ('23', '23,5')]); f7 = ['5', '10', '30', '45', '30']
add(fig='FIG007', header=['Thời gian (giây)'] + g7, rows=[['Số vận động viên'] + f7], checks=[S(f7, 120)])
