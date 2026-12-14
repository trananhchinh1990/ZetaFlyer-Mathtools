#!/usr/bin/env python3
"""[25f] gocsai.py — gom lý do "HÌNH GỐC VẼ KHÔNG ĐÚNG" cho PDF so sánh hình (người dùng chốt 2026-11-26).

Mọi hình mà gốc khác đề, thuộc BẤT KỲ đường vẽ nào (dung, sgk, g0, loại 6, 11, tay…), đều có khung đỏ trên trang so sánh:
  "HÌNH GỐC VẼ KHÔNG ĐÚNG, NÊN VẼ THEO NỘI DUNG TOÁN." + từng lý do ghi rõ loại lỗi.

Nguồn lý do (gộp, bỏ trùng):
  1. khai tay: `goc_sai: "…"` trong CFG/dung.yaml (hình dung) hoặc trong dòng figplan của hình (mọi loại) — ghi có số liệu;
  2. dòng QA máy đã ghi (figflow state.json, QA/dung/ket_qua.yaml) mà nói GỐC sai so với đề.
Không tính: "KHÁC GỐC" (bản vẽ lệch pixel so với gốc — không phải gốc sai), "HƯỚNG NHÌN KHÁC GỐC" (cả hai đúng đề).

  ly_do(qa_dong, khai=None) -> [chuỗi lý do], rỗng = gốc không sai
"""
import re

# (mẫu nhận dạng, nhãn loại lỗi) — xét theo thứ tự, dòng QA khớp mẫu đầu tiên
LOAI = [
    (r'HÌNH DẠNG khác gốc', 'Hình gốc sai vị trí/hình dạng so với tọa độ đề'),
    (r'GỐC KHÁC ĐỀ — nét', 'Hình gốc sai toán (nét thấy/khuất)'),
    (r'GỐC KHÁC ĐỀ \(hoặc máy khớp sai\)', 'Hình gốc có thể sai toán (máy nghi, xem ảnh)'),
    (r'GỐC KHÁC ĐỀ: hướng cạnh', 'Hình gốc sai hướng cạnh so với tọa độ đề'),
    (r'GỐC KHÁC ĐỀ', 'Hình gốc sai toán'),
    (r'hình gốc khác tọa độ đề', 'Hình gốc sai tọa độ đề'),
    (r'hình gốc khác đề', 'Hình gốc sai dữ kiện đề'),
    (r'HƯỚNG KHÁC GỐC', 'Hình gốc vẽ trục/hướng mâu thuẫn với đề'),
]
BO = re.compile(r'HƯỚNG NHÌN KHÁC GỐC')


def _gon(s, n=220):
    s = re.sub(r'^\S+ QA (G\d+ )?', '', s.strip())                       # bỏ tiền tố "FIG002 QA G20 "
    s = re.sub(r'\s*[;—-]\s*(giữ bản đúng đề|vẽ theo đề|đã vẽ ĐÚNG ĐỀ|xem ảnh so sánh).*$', '', s)   # bỏ đuôi "đã vẽ đúng đề"
    s = re.sub(r'^(GỐC KHÁC ĐỀ( \(hoặc máy khớp sai\))?|HƯỚNG KHÁC GỐC|HÌNH DẠNG khác gốc[^:]*|hình gốc khác (tọa độ )?đề)\s*[:—-]?\s*', '', s)
    return (s[:n] + '…') if len(s) > n else s


def ly_do(qa_dong, khai=None):
    out = []
    for k in ([khai] if isinstance(khai, str) else (khai or [])):        # khai tay = lý do người viết, thắng dòng máy
        k = str(k or '').strip()
        if k: out.append(k if k.lower().startswith('hình gốc') else f'Hình gốc sai toán: {k}')
    if out: return out
    for q in qa_dong or []:
        if BO.search(q): continue
        for mau, nhan in LOAI:
            if re.search(mau, q):
                ct = _gon(q)
                if nhan.startswith('Hình gốc sai vị trí'):                # giữ 3 mục lệch đầu cho gọn
                    ct = '; '.join(ct.split('; ')[:3])
                dong = f'{nhan}: {ct}' if ct else nhan
                if dong not in out: out.append(dong)
                break
    return out


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    import json, sys
    print(json.dumps(ly_do(json.loads(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None), ensure_ascii=False, indent=1))
