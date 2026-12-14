# db.py — sinh bởi onepass --scan [31i]; điền TODO (nếu còn). Đáp án TN/DS/TLN máy tự đọc: answer_for chỉ cho câu máy để trống.
ID_PREFIX = 'L12.C2.4_4'; GRADE = 12; CHAPTER = 2; SOURCE_FILE = '4.4_input_Claude.docx'; ID_SCHEME = 'by_kind'
SOURCE_ISSUES = {}   # nhóm 2: {'<ID>': 'mô tả … Đề xuất: …'}
def no_solution_expected(rid): return rid.endswith(('.TN05', '.TN06',))   # nguồn chỉ có tiêu đề "Lời giải" (SCAN.md)
