# db.py — 01B (Nguyên hàm, Toán 12 chương IV): lý thuyết + giải bài tập SGK + 13 dạng
# Nguồn thụt lề nhãn câu / "Lời giải" bằng \quad (Word dùng khoảng trắng): nhận qua REC_START / SOL_LINE; tiêu đề Dạng 9-13 có công thức.
import re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mathdb_convert as MC

ID_PREFIX = 'L12.C3.01B'; GRADE = 12; CHAPTER = 3; SOURCE_FILE = '01B.docx'; ID_SCHEME = 'by_kind'
SOURCE_ISSUES = {}   # nhóm 2: {'<ID>': 'mô tả … Đề xuất: …'}

_PRE = re.compile(r'^(?:\\quad\s*|~|\s)*')


class _M:
    """Kết quả khớp có bù độ lệch do bỏ tiền tố \\quad."""
    def __init__(s, m, off): s.m, s.off = m, off
    def group(s, *a): return s.m.group(*a)
    def end(s, *a): return s.m.end(*a) + s.off
    def start(s, *a): return s.m.start(*a) + s.off


class _RecQuad:
    """Nhãn câu (Ví dụ/Bài/Câu N) đầu dòng, có thể sau \\quad."""
    def match(self, l):
        off = _PRE.match(l).end()
        m = MC.REC_START.match(l[off:])
        return _M(m, off) if m else None


class _SolQuad:
    """'Lời giải' đầu dòng, có thể sau \\quad (Word căn giữa bằng khoảng trắng)."""
    def match(self, l):
        return MC.SOL_LINE.match(l[_PRE.match(l).end():])


REC_START = _RecQuad()
SOL_LINE = _SolQuad()


def _strip(l):
    l = re.sub(r'^\{\\centering\s*', '', l)
    return l[_PRE.match(l).end():]


class _Head:
    """Tiêu đề mục: PHẦN/CHƯƠNG/BÀI n/I./II./1./Dạng n (Dạng 9-13 có công thức nên không 'chỉ in đậm')."""
    def match(self, l):
        s = _strip(l)
        if not s.startswith('\\textbf{'): return None
        n = MC.norm_bold(s)
        if re.match(r'\\textbf\{Dạng~?\d', n): return True
        if re.match(r'\\textbf\{(PHẦN|CHƯƠNG|BÀI~\d+\.|[IVX]+\.|\d+\.)', n) and MC._bold_only(s): return True
        return None


HEADING = _Head()


def heading_text(l):
    l = re.sub(r'\\left|\\right|\\,|\\text(?![a-z])|\\\(|\\\)|\\quad', '', l)
    return MC.default_heading_text(l)


def heading_level(l):
    t = heading_text(l)
    if t.startswith('CHƯƠNG'): return 0
    if re.match(r'BÀI \d+', t): return 1
    if re.match(r'([IVX]+\.|PHẦN)', t): return 2
    if re.match(r'(Dạng ?\d|\d+\.)', t): return 3
    return 3


# Đánh số lại 1..N toàn tài liệu; câu thuộc SGK ghi chú "(4.1 sgk KNTT)" (số gốc trong SGK); nhãn gốc giữ ở %[source_label]
SGK_NOTE = 'sgk KNTT'
_LAB = re.compile(r'^\\textbf\{(?:Ví~dụ|Bài|Câu)~(\d+(?:\.\d+)*)\.\}\\quad ((?:\\textbf\{\[[^\]]*\]\}~)?)(.*)$')


def renumber_label(line, seq, section):
    m = _LAB.match(line)
    if not m: return line
    num, lvl, rest = m.groups()
    note = '\\textit{(%s~%s)}~' % (num, SGK_NOTE.replace(' ', '~')) if ('SGK' in section.upper() and '.' in num) else ''
    return '\\textbf{Câu~%d.}\\quad %s%s%s' % (seq, lvl, note, rest)
