# format-fix riêng cho 3B (Nguyên hàm — Đúng/Sai): chỉ trình bày. ds_label_bold: nhãn ý a)–d) ở đầu dòng (đề lẫn lời giải) luôn in đậm;
# nguồn gõ "d)\textbf{~}…" hoặc "a) …" không đậm nên luật chung không bắt. Bỏ qua ô bảng đáp án (dòng có \hline).
def _lab(m): return '\\textbf{%s)}~' % m.group(1)
RULES = [
    (r're:(?m)^([a-d])\)(?:\\textbf\{~\})?[~ ]?(?!.*\\hline)(?=\S|$)', _lab, 'ds_label_bold', None),
]
