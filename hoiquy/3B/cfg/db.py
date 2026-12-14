# cfg mathdb_convert cho 3B: "Cấu trúc nghiệm Đúng/Sai" — Nguyên hàm (Toán 12 KNTT, chương III), Dạng 1–12, 42 câu Đúng/Sai (Dạng 5, 6 xuất hiện hai lần).
import re
ID_PREFIX = 'L12.C3.3B'; GRADE = 12; CHAPTER = 3; SOURCE_FILE = '3B.docx'; ID_SCHEME = 'by_kind'
# Đáp án đối chiếu: đọc từ lời giải/bảng đáp án của nguồn và tính lại từng ý (sympy). Giữ như NGUỒN khi còn mục chờ quyết (DS16, DS22, DS41).
_DS = {
 'DS01':'a)Đ b)Đ c)S d)Đ','DS02':'a)S b)Đ c)Đ d)S','DS03':'a)S b)Đ c)S d)Đ',
 'DS04':'a)S b)Đ c)Đ d)S','DS05':'a)S b)Đ c)S d)Đ','DS06':'a)S b)S c)Đ d)Đ',
 'DS07':'a)Đ b)S c)Đ d)Đ','DS08':'a)Đ b)S c)Đ d)S','DS09':'a)Đ b)S c)Đ d)Đ',
 'DS10':'a)S b)Đ c)S d)Đ','DS11':'a)Đ b)Đ c)S d)S','DS12':'a)S b)Đ c)S d)S',
 'DS13':'a)S b)Đ c)Đ d)S','DS14':'a)S b)Đ c)Đ d)S','DS15':'a)Đ b)S c)Đ d)S',
 'DS16':'a)Đ b)S c)Đ d)S','DS17':'a)Đ b)S c)S d)S','DS18':'a)Đ b)S c)Đ d)Đ',
 'DS19':'a)S b)Đ c)Đ d)S','DS20':'a)S b)Đ c)Đ d)S','DS21':'a)Đ b)S c)Đ d)S',
 'DS22':'a)Đ b)S c)Đ d)S','DS23':'a)Đ b)S c)S d)S','DS24':'a)Đ b)S c)Đ d)Đ',
 'DS25':'a)S b)Đ c)Đ d)S','DS26':'a)Đ b)S c)Đ d)S','DS27':'a)S b)Đ c)Đ d)Đ',
 'DS28':'a)Đ b)S c)S d)Đ','DS29':'a)Đ b)Đ c)S d)S','DS30':'a)S b)Đ c)Đ d)S',
 'DS31':'a)Đ b)Đ c)S d)Đ','DS32':'a)Đ b)S c)Đ d)S','DS33':'a)S b)Đ c)Đ d)Đ',
 'DS34':'a)Đ b)Đ c)S d)Đ','DS35':'a)Đ b)Đ c)Đ d)S','DS36':'a)Đ b)Đ c)S d)Đ',
 'DS37':'a)Đ b)Đ c)Đ d)S','DS38':'a)S b)Đ c)Đ d)S','DS39':'a)Đ b)Đ c)S d)Đ',
 'DS40':'a)Đ b)S c)Đ d)Đ','DS41':'a)Đ b)S c)S d)Đ','DS42':'a)Đ b)Đ c)S d)Đ'}
def answer_for(rid, text):
    s = rid.split('.')[-1]
    return (_DS[s], 'loigiai') if s in _DS else None
# Nhóm 2 (chờ quyết): mỗi mục ≥ 2 phương án, A = đề xuất.
SOURCE_ISSUES = {
 'L12.C3.3B.DS16': 'Ý c) (và lời giải b, c, d): nguồn lấy ∫x^e dx = e·x^{e-1} (là đạo hàm). Đúng: ∫x^e dx = x^{e+1}/(e+1), nên F(x)=e^x+x^{e+1}/(e+1) và F(1)=e+1/(e+1) ≠ 2e → ý c) SAI (ý b, d vẫn Sai). Đề xuất: A = sửa lời giải theo nguyên hàm đúng, đáp án c) = S (a)Đ b)S c)S d)S); B = giữ như nguồn (c) Đúng).',
 'L12.C3.3B.DS22': 'Bản trùng của DS16 (Dạng 6 lần 2): cùng lỗi ∫x^e dx. Đề xuất: A = sửa như DS16; B = giữ như nguồn.',
 'L12.C3.3B.DS27': 'Ý d): đề cho F xác định trên [0;+∞) nhưng hỏi F(−1) (−1 ∉ [0;+∞)); lời giải vẫn tính bằng công thức. Đề xuất: A = giữ đáp án Đ, sửa miền xác định thành ℝ (f(x)=2·2^x−2sin x xác định trên ℝ); B = giữ như nguồn.',
 'L12.C3.3B.DS31': 'Ý c) (Khi F(0)=1): lời giải dùng C=0 (chép từ ý b, F(1)=1) và giải được 3 nghiệm; với F(0)=1 thì F(x)=−x³+x²+x+1, phương trình x³−x²−x−1=0 chỉ có 1 nghiệm thực (≈1,839). Kết luận c) Sai không đổi. Đề xuất: A = viết lại đoạn lời giải c) theo F(0)=1 (1 nghiệm); B = giữ như nguồn.',
 'L12.C3.3B.DS38': 'Phần đề: "Cho hàm số =\\log_2 x+x\\cdot\\frac{1}{x\\cdot\\ln 2}=…, g(x)=…" — thiếu "f(x)" và lẫn đoạn lời giải (đạo hàm của x\\log_2 x). Đáp án không đổi nếu f(x)=\\log_2 x+\\frac{1}{\\ln 2}. Đề xuất: A = sửa đề thành "Cho hàm số f(x)=\\log_2 x+\\frac{1}{\\ln 2}, g(x)=x^2+3x+2"; B = giữ như nguồn.',
 'L12.C3.3B.DS41': 'Bảng đáp án ghi ý c) = Sai, nhưng lời giải ghi S(3)=30 (m) và đề c) nêu s = 30 m → ý c) ĐÚNG. Đề xuất: A = sửa bảng đáp án c) thành Đ (Đ S Đ Đ); B = giữ như nguồn (Đ S S Đ), hoặc đề c) ban đầu có số khác.',
 'L12.C3.3B.DS15': 'Ý d): tan x không xác định tại x=π/2 ∈ (0;π) nên "F(0)=0 ⇒ F(π)" không xác định duy nhất bằng công thức F=tan x−x; kết quả −π chỉ đúng nếu coi F là nguyên hàm trên từng khoảng với cùng hằng số. Đáp án S không đổi. Đề xuất: A = giữ như nguồn, thêm ghi chú miền; B = giữ như nguồn.',
 'L12.C3.3B.DS21': 'Bản trùng của DS15 (Dạng 5 lần 2): cùng vấn đề miền xác định ý d); ngoài ra nhãn ý trong đề và lời giải là e) f) g) h) (nguồn) thay vì a) b) c) d) — presentation_label_issue. Đề xuất: A = đổi nhãn về a) b) c) d); B = giữ như nguồn.',
}
