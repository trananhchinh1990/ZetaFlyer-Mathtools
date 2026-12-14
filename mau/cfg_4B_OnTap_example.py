# cfg mathdb_convert cho 4B: Đề khảo sát chương III Toán 12 KNTT, đề 03 (3 phần: TN 12 câu / Đúng-Sai 5 câu / Trả lời ngắn 4 câu; mỗi phần đánh số lại từ Câu 1).
import re, sys
ID_PREFIX='L12.C3.4B'; GRADE=12; CHAPTER=3
_K={}
class _H:
    def match(self, l):
        if re.match(r'^\\textbf\{Phần~[IVX]+:', l): return True
        if l.startswith('{\\centering \\textbf{'):
            t=re.sub(r'\\(textbf|centering|par)|[{}~]','',l)
            if len(t)>=4 and t==t.upper() and any(c.isalpha() for c in t): return True
        return None
HEADING=_H()
def heading_text(l):
    t=re.sub(r'\\[a-zA-Z]+','',l); t=re.sub(r'[{}]','',t).replace('~',' ')
    t=re.sub(r'\s+',' ',t).strip()
    return re.sub(r'^Phần (?=[IVX]+:)','PHẦN ',t)   # nhãn mục (metadata): PHẦN in hoa để v3_slim giữ tên mục
def heading_level(l):
    t=heading_text(l)
    return 0 if (re.match(r'PHẦN [IVX]+:',t) or t.startswith('ĐỀ KHẢO SÁT')) else None
def _kind(section):
    s=section.lower()
    if 'đúng-sai' in s or 'đúng sai' in s: return 'DS'
    if 'trả lời ngắn' in s: return 'TLN'
    return 'TN'
def make_id(m, section):
    k=_kind(section); rid='%s.%s%02d'%(ID_PREFIX,k,int(m.group(2))); _K[rid]=k; return rid
def qtype_for(rid, default):
    return {'DS':'dung_sai','TLN':'tra_loi_ngan','TN':'trac_nghiem_4pa'}.get(_K.get(rid), default)
# đáp án DS lấy từ kết luận trong lời giải (đã tính lại từng ý)
_DS={'DS01':'b1)Đ b2)S b3)S','DS02':'a)Đ b)S c)Đ d)Đ','DS03':'a)Đ b)S c)Đ d)S','DS04':'a)Đ b)S c)Đ d)Đ','DS05':'a)Đ b)Đ c)S d)Đ'}
_DS['DS05']='a)Đ b)S c)S d)Đ'
_TLN={'TLN01':'30','TLN02':'7,4','TLN03':'219,6','TLN04':'0,53'}
def answer_for(rid, text):
    k=_K.get(rid); s=rid.split('.')[-1]
    if k=='DS': return (_DS[s],'loigiai') if s in _DS else None
    if k=='TLN': return (_TLN[s],'loigiai') if s in _TLN else None
    m=re.search(r'\\underline\{\\textbf\{([A-D])\.?(?:~)?\}\}',text)
    if m: return m.group(1),'underline'
    m=re.search(r'Chọn~(?:\\textbf\{)?([A-D])',text)
    if m: return m.group(1),'loigiai'
    return None
# Các mục nhóm 2 đã được người dùng duyệt phương án A (2026-10-24): sửa theo A12–A18; TN04 giữ nguyên.
SOURCE_ISSUES = {}
