# cfg mathdb_convert cho 3B: Đề khảo sát chương III Toán 12 KNTT, đề 02 (3 phần: TN 12 câu / Đúng-Sai 5 câu / Trả lời ngắn 6 câu; mỗi phần đánh số lại từ Câu 1).
import re
ID_PREFIX='L12.C3.3B'; GRADE=12; CHAPTER=3
_K={}
def _kind(section):
    if 'ĐÚNG' in section: return 'DS'
    if 'TRẢ LỜI NGẮN' in section: return 'TLN'
    return 'TN'                      # phần I không có dòng tiêu đề trong nguồn
def make_id(m, section):
    k=_kind(section); rid='%s.%s%02d'%(ID_PREFIX,k,int(m.group(2))); _K[rid]=k; return rid
def qtype_for(rid, default):
    return {'DS':'dung_sai','TLN':'tra_loi_ngan','TN':'trac_nghiem_4pa'}.get(_K.get(rid), default)
# đáp án lấy từ kết luận trong lời giải (đã đối chiếu từng ý); nguồn không có ô đáp số cho TLN
_DS={'DS01':'a)Đ b)S c)Đ d)S','DS02':'a)Đ b)Đ c)S d)S','DS03':'a)S b)Đ c)S d)S',
     'DS04':'a)S b)Đ c)S d)S',   # nhãn nguồn A–D; ý C: sửa A16–A17 (phương sai chính xác 49,17 ≠ 48,88)
    'DS05':'a)Đ b)Đ c)S d)Đ'}
_TLN={'TLN01':'10','TLN02':'3,89','TLN03':'30,64','TLN04':'0,29',
      'TLN05':'S_A^2=7,5216; S_B^2=12,4096; cổ phiếu A rủi ro thấp hơn','TLN06':'lớp 10A'}
def answer_for(rid, text):
    k=_K.get(rid); s=rid.split('.')[-1]
    if k=='DS': return (_DS[s],'loigiai') if s in _DS else None
    if k=='TLN': return (_TLN[s],'loigiai') if s in _TLN else None
    if s=='TN10': return ('A','loigiai')      # "Dùng Casio chọn đáp án A"
    m=re.search(r'\\underline\{\\textbf\{([A-D])\.?(?:~)?\}\}',text)
    if m: return m.group(1),'underline'
    m=re.search(r'Chọn~(?:\\textbf\{)?([A-D])',text)
    if m: return m.group(1),'loigiai'
    return None
# Không còn mục chờ quyết: TN11/TN12 (A11–A12), DS01 ký tự lạc (A13–A15), DS04 ý C/D (A16–A20) đã sửa theo quyết định của người dùng 2026-10-23.
SOURCE_ISSUES = {}
