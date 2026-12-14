# db.py — UD1B (Bài 3 Ứng dụng hình học của tích phân, PHẦN 1 Diện tích hình phẳng): lý thuyết + 20 Ví dụ + 4 Vận dụng + Bài 4.14–4.16 (SGK KNTT)
# Nhãn câu của nguồn có 3 dạng: \textbf{Ví dụ N.}, \textbf{Vận dụng 1.1.} và \textit{\textbf{Bài 4.14a:}} (in nghiêng, có khi tách nhiều \textit) -> REC_START tự viết.
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mathdb_convert as MC

ID_PREFIX = 'L12.C4.UD1B'; GRADE = 12; CHAPTER = 4; SOURCE_FILE = '4aeda1cb-1B.Ung_dung_tich_phan_tinh_dien_tich.docx'; ID_SCHEME = 'by_kind'
SOURCE_ISSUES = {}   # 2026-11-06: người dùng chọn A cho cả 5 mục -> A14–A18 (spec.yaml)


class _Num(str):
    """Số nhãn dạng '4.14a' (giữ nguyên để ghi %[source_label]); int() lấy số đầu tiên."""
    def __int__(self): return int(re.match(r'\d+', self).group(0))


class _M:
    def __init__(s, m, lab, num): s.m, s.lab, s.num = m, lab, _Num(num)
    def group(s, i=0):
        return s.m.group(0) if i == 0 else (s.lab if i == 1 else s.num)
    def end(s, *a): return s.m.end(*a)
    def start(s, *a): return s.m.start(*a)


_PATS = (
    re.compile(r'\\textbf\{(Ví~dụ|Bài|Vận~dụng)~(\d+(?:\.\d+)*[a-z]?)\.?[:.]?~?\}'),                          # \textbf{Ví~dụ~1.}  \textbf{Bài~4.14.}  \textbf{Vận~dụng~1.1.~}
    re.compile(r'\\textit\{\\textbf\{(Bài)~(\d+(?:\.\d+)*[a-z]?)[.:]?\}\}'),                                   # \textit{\textbf{Bài~4.14a:}}
    re.compile(r'\\textit\{\\textbf\{(Bài)\}\}\\textit\{\\textbf\{~\}\}\\textit\{\\textbf\{(\d+(?:\.\d+)*[a-z]?)[.:]?\}\}'),   # tách nhiều run
)


class _Rec:
    def match(self, l):
        for p in _PATS:
            m = p.match(l)
            if m:
                lab = m.group(1).replace('~', ' ')
                return _M(m, lab, m.group(2))   # Vận dụng: loại TL theo mặc định của by_kind (mã TL01…)
        return None


REC_START = _Rec()


# Bài (SGK + câu tương tự) đánh số B01…: 4.14=B01, 4.14a=B02 (TN), 4.14b=B03 (TLN), 4.15=B04, 4.15a=B05 (TN), 4.15b=B06 (Đúng/Sai), 4.16=B07, 4.16a=B08, 4.16b=B09
def qtype_for(rid, default):
    s = rid.split('.')[-1]
    return {'B02': 'trac_nghiem_4pa', 'B05': 'trac_nghiem_4pa', 'B03': 'tra_loi_ngan', 'B06': 'dung_sai'}.get(s, default)


# đáp án đã đối chiếu với lời giải: B02/B05 lấy từ chữ gạch chân ở nguồn (C; lời giải: S=∫[-f] và 2/3); B03 "Đáp án: 4"; B06: a Sai, b Đúng, c Sai, d Sai
_ANS = {'B03': ('4', 'loigiai'), 'B06': ('a)S b)Đ c)S d)S', 'loigiai')}
def answer_for(rid, text):
    s = rid.split('.')[-1]
    if s in _ANS: return _ANS[s]
    m = re.search(r'\\underline\{\\textbf\{([A-D])\.?(?:~)?\}\}', text)
    return (m.group(1), 'underline') if m else None
