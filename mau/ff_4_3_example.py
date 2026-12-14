# format-fix riêng cho 4.3 (đề ôn tập số 03): chỉ trình bày, không đổi nội dung toán.
RULES = [
    # DS1: nhãn ý b), d) của đề còn là "B." "D." (ds_label_bold chỉ đổi ý đứng đầu dòng)
    ('\\textbf{B.~}\\(\\left| \\vec{a}+\\vec{b} \\right|=20', '\\textbf{b)}~\\(\\left| \\vec{a}+\\vec{b} \\right|=20', 'ds_label_bold'),
    ('\\textbf{D.~}\\(\\left| \\vec{a}+\\vec{b}+\\vec{c} \\right|=30', '\\textbf{d)}~\\(\\left| \\vec{a}+\\vec{b}+\\vec{c} \\right|=30', 'ds_label_bold'),
    # DS1 lời giải: hàng đáp án "A) Sai B) Sai C) Đúng D) Đúng" -> a) b) c) d)
    ('\\textbf{A)~Sai~}', '\\textbf{a)~Sai~}', 'ds_label_bold'),
    ('\\textbf{B)~Sai~}', '\\textbf{b)~Sai~}', 'ds_label_bold'),
    ('\\textbf{C)~Đúng~}', '\\textbf{c)~Đúng~}', 'ds_label_bold'),
    ('\\textbf{D)~}\\textbf{Đúng}', '\\textbf{d)~Đúng}', 'ds_label_bold'),
]
