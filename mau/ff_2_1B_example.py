# format-fix riêng cho 2.1B (Toán 12, chương II: hệ trục tọa độ trong không gian): chỉ trình bày, không đổi nội dung toán.
# math_as_text: tọa độ điểm / biến có chỉ số / tên trục-mặt phẳng / tên hình gõ chữ -> công thức.
import re
NUM = r"[-–]?[ ~\xa0]*\d+(?:,\d+)?"
def _clean(s):
    s = s.replace('\\textsubscript{', '_{').replace('–', '-')
    s = re.sub(r'_\{(\w) \}', r'_{\1}', s)
    s = s.replace('~', '').replace(' ', '').replace('\xa0', '')
    s = re.sub(r'(\d),(\d)', r'\1\\text{,}\2', s)
    return s
def _pt(m):
    return '\\(' + _clean(m.group(0)) + '\\)'
SUB = r"\\textsubscript\{\w ?\}"
# 1) điểm có tọa độ: A(3; – 2; 0), A\textsubscript{1}(x\textsubscript{1}; y\textsubscript{1}; z\textsubscript{1}), B'(0; 4; 3)
COORD = r"(?<![\w\\}])[A-Z](?:" + SUB + r")?'?\((?:" + NUM + r"|[xyz](?:" + SUB + r")?)(?:;~?(?:" + NUM + r"|[xyz](?:" + SUB + r")?)){2}\)"
# 2) chuỗi đẳng thức x\textsubscript{1} = x\textsubscript{A} = 3
EQ = r"(?<![\w\\}])[xyz]" + SUB + r"(?:[ ~\xa0]*=[ ~\xa0]*(?:[xyz]" + SUB + r"|" + NUM + r"))+"
# 3) tên có chỉ số đứng riêng: A\textsubscript{1}
NAME = r"(?<![\w\\}])[A-Z]" + SUB
def _axes(m): return '\\(' + m.group(1).replace('~', '') + '\\)'
def _plane(m): return '\\((' + m.group(1) + ')\\)'
def _it(m): return '\\(' + m.group(1).replace('~', '') + '\\)'
def _lst(m):   # danh sách tên điểm sau từ khóa: "A, B, C", "B, D và C'", "H, K, P"
    t = m.group(2)
    t = re.sub(r"(?<![\w\\{])([A-Z]'?)(?![\w'])", lambda k: '\\(' + k.group(1) + '\\)', t)
    return m.group(1) + t
RULES = [
    (r"(x\text{';}y\text{';}z\text{')}", r"(x';y';z')", 'math_as_text', 1),
    (r"A\text{'(}0\text{;}0\text{;}2)", r"A'(0;0;2)", 'math_as_text', 2),
    (r"B\text{'(}-1\text{;}0\text{;}0)", r"B'(-1;0;0)", 'math_as_text', 2),
    (r"B\text{'(}0\text{;}0\text{;}3)", r"B'(0;0;3)", 'math_as_text', 1),
    (r'\((Oxy\text{),(}Oyz)\)', r'\((Oxy),(Oyz)\)', 'math_as_text', 1),
    (r'(x\text{;}y\text{;}0\text{),(}0\text{;}y\text{;}z)', r'(x;y;0),(0;y;z)', 'math_as_text', 1),
    (r'~\(\text{Oxz})\)', r'~\((Oxz)\)', 'math_as_text', 1),
    ('re:' + COORD, _pt, 'math_as_text', None),
    ('re:' + EQ, _pt, 'math_as_text', None),
    ('re:' + NAME, _pt, 'math_as_text', None),
    ('re:\\\\textit\\{([A-Z][A-Z.\']*|Ox|Oy|Oz|[xyz])~?\\}', _it, 'math_as_text', None),
    ('re:\\((Oxy|Oyz|Oxz|Ozx)\\)(?!\\\\)', _plane, 'math_as_text', None),
    ('re:(?<![\\w\\\\{À-ỹ])(Oxyz|Oxy|Oyz|Oxz|Ozx|Ox|Oy|Oz)(?![\\wÀ-ỹ\'])', _axes, 'math_as_text', None),
    ('re:(?<![\\w\\\\{À-ỹ])((?:ABCM\\.FODE|OADB\\.CFME|OABC\\.~?O\'A\'B\'C\'|OABC\\.~?O\'|ABCD\\.~?A\'B\'(?:C\'D\')?|ABCD\\.~?A\'B\'~?\'C\'D\'|S\\.ABCD|S\\.ABC|SABC|ABB\'O|ADD\'A\'|OA\'D\'D|OCMH|OBHA|ABCD|ABC|OABC|SA|SC|NQ|BC|BA|AB|CD\'))(?![\\w\\\'À-ỹ])', _axes, 'math_as_text', None),
    ('re:(điểm~|điếm~|Điếm~|Điểm~|đỉnh~|Gọi~|giác~|gốc~|hình~chiếu~của~điểm~|trung~điểm~của~)((?:[A-Z]\'?,~)*[A-Z]\'?(?:~và~[A-Z]\'?|,~[A-Z]\'?)?)(?![\\w\\\'À-ỹ(])', _lst, 'math_as_text', None),
    ('re:(?<![\\w\\\\{À-ỹ\'])([A-Z]\'?)(?=~(?:nằm|là|trùng|thuộc)(?![\\wÀ-ỹ]))', lambda m: '\\(' + m.group(1) + '\\)', 'math_as_text', None),
]
