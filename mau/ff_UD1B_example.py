# ff.py — UD1B: format-fix riêng (chỉ trình bày; luật: (cũ, mới, mã, số lần|None))
RULES = [
    # Bài 4.14 (lời giải): 2.4² là phép nhân 2·4² (=32 − 64/3 = 32/3), máy để dot_ambiguous
    (r'=2\text{.}4^{2}-\frac{1}{3}4^{3}', r'=2\cdot 4^{2}-\frac{1}{3}\cdot 4^{3}', 'dot_mul', None),
    # Bài 4.16: đoạn Word ngắt cứng trước tên riêng (chữ hoa nên máy không tự nối)
    (r're:đường~cong~?\n\nLorenz', 'đường~cong~Lorenz', 'word_linebreak', None),
    # Bài 4.16a: ngoặc đóng và dấu chấm gõ bằng chữ trong công thức
    (r'(6\le x\le 8\text{).}\)', r'(6\le x\le 8)\).', 'math_as_text', None),
]
