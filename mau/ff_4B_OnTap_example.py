# format-fix riêng cho 4B (Đề khảo sát chương III Toán 12 KNTT, đề 03): chỉ trình bày, không đổi nội dung toán.
# math_as_text: số/khoảng/đáp án gõ chữ -> công thức; space_after_label; fence_balance.
def _num(s): return s.replace(',', '\\text{,}')
def _cn(m): return '{\\centering \\(%s\\)\\par}' % _num(m.group(1))
def _iv(m): return '\\([%s;%s%s\\)' % (m.group(1), m.group(2), m.group(3))
def _ivc(m): return '{\\centering \\([%s;%s%s\\)\\par}' % (m.group(1), m.group(2), m.group(3))
def _cell(m): return '\\(%s\\)' % _num(m.group(1))
def _opt(m): return '\\(%s\\)' % _num(m.group(1))
RULES = [
    # ô bảng gõ chữ: số, số thập phân, khoảng [a, b)
    (r're:\{\\centering ~?(\d+(?:,\d+)?)~?\\par\}', _cn, 'math_as_text', None),
    (r're:\{\\centering \[(\d+),~(\d+)([)\]])\\par\}', _ivc, 'math_as_text', None),
    (r're:(?<=& )(\d+(?:,\d+)?)(?= (?:&|\\\\))', _cell, 'math_as_text', None),
    (r're:(?m)^(\d+)(?= &)', _cell, 'math_as_text', None),
    (r're:(?<=& )\[(\d+);~(\d+)([)\]])(?= (?:&|\\\\))', _iv, 'math_as_text', None),
    # đáp án trắc nghiệm gõ chữ ("A. 25.")
    (r're:(?:(?<=\}~)|(?<=\}))(\d+(?:,\d+)?)(?=\.(?:\\quad|\n|$))', _opt, 'math_as_text', None),
    # khoảng gõ chữ ngay sau công thức
    ('\\in\\)\xa0[10;~12)', '\\in [10;12)\\)', 'math_as_text'),
    ('\\in\\)~[14;~16)', '\\in [14;16)\\)', 'math_as_text'),
    # số đếm trong đề / lời giải
    ('đào~6~năm~tuổi', 'đào~\\(6\\)~năm~tuổi', 'math_as_text'),
    ('của~bác~Hương~trong~20~ngày~được~thống', 'của~bác~Hương~trong~\\(20\\)~ngày~được~thống', 'math_as_text'),
    ('của~bác~Hương~trong~20~ngày~được~xếp', 'của~bác~Hương~trong~\\(20\\)~ngày~được~xếp', 'math_as_text'),
    ('hàng~trong~20~ngày~được~lựa', 'hàng~trong~\\(20\\)~ngày~được~lựa', 'math_as_text'),
    ('mà~44~khách~hàng', 'mà~\\(44\\)~khách~hàng', 'math_as_text'),
    ('Chi~trong~30~ngày.', 'Chi~trong~\\(30\\)~ngày.', 'math_as_text'),
    ('nhóm~với~6~nhóm~có', 'nhóm~với~\\(6\\)~nhóm~có', 'math_as_text'),
    ('+~Chia~thành~6~nhóm', '+~Chia~thành~\\(6\\)~nhóm', 'math_as_text'),
    ('trong~60~buổi~chiếu', 'trong~\\(60\\)~buổi~chiếu', 'math_as_text'),
    ('của~Chi~là~25~(phút)', 'của~Chi~là~\\(25\\)~(phút)', 'math_as_text'),
    ('nhóm~là~26.', 'nhóm~là~\\(26\\).', 'math_as_text'),
    ('tần~số~bằng:~4.\n', 'tần~số~bằng:~\\(4\\).\n', 'math_as_text'),
    ('tần~số~bằng:~4\n', 'tần~số~bằng:~\\(4\\)\n', 'math_as_text'),
    ('đã~cho~là:~13\n', 'đã~cho~là:~\\(13\\)\n', 'math_as_text'),
    ('trên~bằng:~2,92\n', 'trên~bằng:~\\(2\\text{,}92\\)\n', 'math_as_text'),
    ('trên~bằng:~4,57\n', 'trên~bằng:~\\(4\\text{,}57\\)\n', 'math_as_text'),
    # thiếu dấu cách sau số thứ tự ý
    (r're:(\\textbf\{[1-4]\.\})(?=[A-ZÀ-Ỵ])', lambda m: m.group(1) + '~', 'space_after_label', 7),
    # DS2 ý d: ngoặc \left( ... \right) ghép sai cặp; dấu thập phân gõ "."
    ('\\frac{1}{30}\\left( 1(30-35\\text{,}4 \\right)^{2}+4(32-35\\text{.}4)^{2}+5(34-35\\text{,}4)^{2}+13(36-35\\text{.}4)^{2}+7(38-35\\text{.}4)^{2})=4\\text{,}57',
     '\\frac{1}{30}( 1(30-35\\text{,}4)^{2}+4(32-35\\text{,}4)^{2}+5(34-35\\text{,}4)^{2}+13(36-35\\text{,}4)^{2}+7(38-35\\text{,}4)^{2} )=4\\text{,}57', 'fence_balance'),
    # công thức dài vượt lề: dùng ngoặc thường (không \left \right) để TeX ngắt dòng; phân thức quá rộng thì thu nhỏ vừa dòng
    ('\\left( 1\\text{.}30+32\\text{.}4+34\\text{.}5+36\\text{.}13+38\\text{.}7 \\right)', '( 1\\text{.}30+32\\text{.}4+34\\text{.}5+36\\text{.}13+38\\text{.}7 )', 'layout_fit'),
    ('\\left[ 2\\cdot 147\\text{,}5+1\\cdot 152\\text{,}5+15\\cdot 157\\text{,}5+11\\cdot 162\\text{,}5+9\\cdot 167\\text{,}5+3\\cdot 172\\text{,}5 \\right]\\approx',
     '[ 2\\cdot 147\\text{,}5+1\\cdot 152\\text{,}5+15\\cdot 157\\text{,}5+11\\cdot 162\\text{,}5+9\\cdot 167\\text{,}5+3\\cdot 172\\text{,}5 ]\\approx', 'layout_fit'),
    ('\\left[ 0\\cdot 147\\text{,}5+1\\cdot 152\\text{,}5+16\\cdot 157\\text{,}5+11\\cdot 162\\text{,}5+10\\cdot 167\\text{,}5+4\\cdot 172\\text{,}5 \\right]=',
     '[ 0\\cdot 147\\text{,}5+1\\cdot 152\\text{,}5+16\\cdot 157\\text{,}5+11\\cdot 162\\text{,}5+10\\cdot 167\\text{,}5+4\\cdot 172\\text{,}5 ]=', 'layout_fit'),
    ('\\left[ 0\\cdot 147\\text{,}5^{2}+1\\cdot 152\\text{,}5^{2}+16\\cdot 157\\text{,}5^{2}+11\\cdot 162\\text{,}5^{2}+10\\cdot 167\\text{,}5^{2}+4\\cdot 172\\text{,}5^{2} \\right]-',
     '[ 0\\cdot 147\\text{,}5^{2}+1\\cdot 152\\text{,}5^{2}+16\\cdot 157\\text{,}5^{2}+11\\cdot 162\\text{,}5^{2}+10\\cdot 167\\text{,}5^{2}+4\\cdot 172\\text{,}5^{2} ]-', 'layout_fit'),
    ('\\(=\\frac{5(5-32\\text{,}3)^{2}+9(15-32\\text{,}3)^{2}+11(25-32\\text{,}3)^{2}+15(35-32\\text{,}3)^{2}+12(45-32\\text{,}3)^{2}+8(55-32\\text{,}3)^{2}}{60}\\)',
     '\\par\\noindent\\adjustbox{max width=\\linewidth}{\\(=\\frac{5(5-32\\text{,}3)^{2}+9(15-32\\text{,}3)^{2}+11(25-32\\text{,}3)^{2}+15(35-32\\text{,}3)^{2}+12(45-32\\text{,}3)^{2}+8(55-32\\text{,}3)^{2}}{60}\\)}', 'layout_fit'),
    ('\\(s_{x}^{2}=\\frac{n_{1}(c_{1}-\\overline{x})^{2}+n_{2}(c_{2}-\\overline{x})^{2}+n_{3}(c_{3}-\\overline{x})^{2}+n_{4}(c_{4}-\\overline{x})^{2}+n_{5}(c_{5}-\\overline{x})^{2}+n_{6}(c_{6}-\\overline{x})^{2}}{n}\\)',
     '\\par\\noindent\\adjustbox{max width=\\linewidth}{\\(s_{x}^{2}=\\frac{n_{1}(c_{1}-\\overline{x})^{2}+n_{2}(c_{2}-\\overline{x})^{2}+n_{3}(c_{3}-\\overline{x})^{2}+n_{4}(c_{4}-\\overline{x})^{2}+n_{5}(c_{5}-\\overline{x})^{2}+n_{6}(c_{6}-\\overline{x})^{2}}{n}\\)}', 'layout_fit'),
    ('\\text{);}x_{10}\\text{;}\\ldots', '\\text{);}\\) \\(x_{10}\\text{;}\\ldots', 'layout_fit'),
    ('3\\text{,}9)\\text{;}x_{19}', '3\\text{,}9)\\text{;}\\) \\(x_{19}', 'layout_fit'),
]
