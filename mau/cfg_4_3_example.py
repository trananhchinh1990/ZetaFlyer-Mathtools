# cfg 4.3 (Toán 12, chương II): Đề ôn tập số 03 — đề thi PHẦN I/II/III
import re
ID_PREFIX = 'L12.C2.4_3'; GRADE = 12; CHAPTER = 2; SOURCE_FILE = '4.3_input_Claude.docx'; ID_SCHEME = 'by_kind'
# đáp án Đúng/Sai lấy từ kết luận trong lời giải (đã tính lại từng ý bằng Python/sympy)
_DS = {'DS01': 'a)S b)S c)Đ d)Đ', 'DS02': 'a)Đ b)S c)Đ d)Đ', 'DS03': 'a)Đ b)S c)Đ d)S', 'DS04': 'a)Đ b)S c)S d)Đ'}
# trả lời ngắn: đáp án tính lại bằng Python; TLN05 đọc từ "Trả lời: 6"
_TLN = {'TLN01': '3{,}74', 'TLN02': '27{,}7', 'TLN03': '-37', 'TLN04': '9{,}69', 'TLN05': '6', 'TLN06': '2'}
def answer_for(rid, text):
    s = rid.split('.')[-1]; k = re.match(r'[A-Z]+', s).group(0)
    if k == 'TLN': return (_TLN[s], 'loigiai') if s in _TLN else None
    if k == 'DS': return (_DS[s], 'loigiai') if s in _DS else None
    return None
SOURCE_ISSUES = {}   # DS1 dòng thừa: người dùng chọn A -> A8

# TN9, TN12: nguồn không có lời giải (đáp án gạch chân D, B; đã tính lại đúng) -> giữ nguyên, không tự viết lời giải
def no_solution_expected(rid): return rid.endswith(('.TN09', '.TN12'))
