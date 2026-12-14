# format-fix riêng cho 3B (Đề khảo sát chương III Toán 12 KNTT, đề 02): chỉ trình bày, không đổi nội dung toán.
# math_as_text: số/khoảng gõ chữ -> công thức; word_linebreak; space_after_label.
def _int(m): return '{\\centering \\(%s\\)\\par}' % m.group(1)
def _dec(m): return '{\\centering \\(%s\\text{,}%s\\)\\par}' % (m.group(1), m.group(2))
def _ivc(m): return '{\\centering \\([%s;%s)\\)\\par}' % (m.group(1), m.group(2))
def _ivb(m): return '\\([%s;%s)\\)' % (m.group(1), m.group(2))
def _ib(m): return '\\(%s\\)' % m.group(1)
RULES = [
    # ô bảng gõ chữ
    (r're:\{\\centering (\d+)\\par\}', _int, 'math_as_text', None),
    (r're:\{\\centering (\d+),(\d+)\\par\}', _dec, 'math_as_text', None),
    (r're:\{\\centering \[(\d+);~?(\d+)\)\\par\}', _ivc, 'math_as_text', None),
    (r're:(?<=& )\[(\d+);~?(\d+)\)(?= (?:&|\\\\))', _ivb, 'math_as_text', None),
    (r're:(?<=& )(\d+)(?= (?:&|\\\\))', _ib, 'math_as_text', None),
    # nhóm [a;b) gõ chữ trong câu
    (r're:nhóm~\[(\d+);~(\d+)\)~và', lambda m: 'nhóm~\\([%s;%s)\\)~và' % (m.group(1), m.group(2)), 'math_as_text', 2),
    # số gõ chữ trong ý Đúng/Sai
    (r'số~trung~bình~là~54,875~.', r'số~trung~bình~là~\(54\text{,}875\).', 'math_as_text'),
    (r'trên~là~25.', r'trên~là~\(25\).', 'math_as_text'),
    (r'}{40}=\)53,875~(km/h)', r'}{40}=53\text{,}875\)~(km/h)', 'math_as_text'),
    # Câu 4 Đúng/Sai: nhãn ý là A. B. C. D.
    # số đếm / ngưỡng gõ chữ trong đề và lời giải
    (r'của~40~mẫu~cây', r'của~\(40\)~mẫu~cây', 'math_as_text'),
    (r'tích~lũy~lớn~hơn~hoặc~bằng~20.', r'tích~lũy~lớn~hơn~hoặc~bằng~\(20\).', 'math_as_text'),
    (r'tích~lũy~lớn~hơn~hoặc~bằng~10.', r'tích~lũy~lớn~hơn~hoặc~bằng~\(10\).', 'math_as_text'),
    (r'tích~lũy~lớn~hơn~hoặc~bằng~30.', r'tích~lũy~lớn~hơn~hoặc~bằng~\(30\).', 'math_as_text'),
    (r'của~120~vận~động~viên', r'của~\(120\)~vận~động~viên', 'math_as_text'),
    (r'của~125~lượt~truy~cập', r'của~\(125\)~lượt~truy~cập', 'math_as_text'),
    (r'trong~50~ngày~giao~dịch', r'trong~\(50\)~ngày~giao~dịch', 'math_as_text'),
    # space_after_label, word_linebreak
    (r'd)Khoảng~biến~thiên~của~mẫu~số~liệu~là~', r'd)~Khoảng~biến~thiên~của~mẫu~số~liệu~là~', 'space_after_label'),
    ('nên~nhóm~này~chứa~\n\n\\(Q_1\\).~', 'nên~nhóm~này~chứa~\\(Q_1\\).~', 'word_linebreak'),
]
