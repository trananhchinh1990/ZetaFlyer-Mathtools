# cfg 4.2 (Toán 12, chương II): Đề ôn tập số 02 — mẫu tối giản cho đề thi PHẦN I/II/III (31c: tiêu đề PHẦN, "Chọn X" là mặc định)
import re
ID_PREFIX = 'L12.C2.4_2'; GRADE = 12; CHAPTER = 2; SOURCE_FILE = '4.2_input_Claude.docx'; ID_SCHEME = 'by_kind'
# đáp án Đúng/Sai lấy từ kết luận trong lời giải (đã tính lại từng ý)
_DS = {'DS01': 'a)Đ b)S c)S d)Đ', 'DS02': 'a)S b)S c)Đ d)Đ', 'DS03': 'a)S b)Đ c)S d)S', 'DS04': 'a)S b)Đ c)S d)Đ'}
_TLN = {'TLN01': '3', 'TLN02': '-0{,}125', 'TLN03': '\\vec{OM}=0\\vec{i}+2\\vec{j}+1\\vec{k}', 'TLN04': '\\vec{EF}=(1;\\sqrt{3};\\sqrt{2})', 'TLN06': '187'}
def answer_for(rid, text):
    s = rid.split('.')[-1]; k = re.match(r'[A-Z]+', s).group(0)
    if k == 'TLN':
        if s == 'TLN05': return ('D', 'underline')       # câu dạng 4 phương án trong phần Trả lời ngắn; D gạch chân
        return (_TLN[s], 'loigiai') if s in _TLN else None
    if k == 'DS': return (_DS[s], 'loigiai') if s in _DS else None
    return None
SOURCE_ISSUES = {
    'TN11': 'Lời giải ra B(-3;4;0) (x=-3, y=4, z=0) nhưng dòng kết luận ghi B(3;-4;0) và nguồn gạch chân C; '
            'tính lại: B = A + u = (1-4; 2+2; 3-3) = (-3;4;0) = phương án B. '
            'Đề xuất A: sửa đáp án thành B (và kết luận B(-3;4;0)). Phương án B: giữ nguyên (đáp án C).',
    'TLN04': 'Lời giải: EF = ½[(3;0;0)+(0;√3;0)−(1;0;2√2)−(0;−√3;0)] = (1; √3; −√2) nhưng nguồn ghi +√2 (hai chỗ). '
             'Đề xuất A: sửa thành EF = (1; √3; −√2). Phương án B: giữ nguyên (1; √3; √2).',
}
