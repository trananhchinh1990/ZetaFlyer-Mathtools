r"""phang.py — [24c] mẫu `phang` của dung.py: HÌNH HỌC PHẲNG (tam giác, tứ giác, đường tròn, tiếp tuyến, đa giác đều…) dựng bằng CÁC BƯỚC DỰNG của đề.

    python3 tools/phang.py xem GOI FIG001,FIG002,… [-o OUT.png]   # ảnh gốc có lưới tọa độ (px ảnh gốc), 4 hình một tờ -> đọc tọa độ điểm TỰ DO
    python3 tools/phang.py viec GOI FIG001,…                      # như `xem`, in thêm ĐỀ + chữ quanh từng hình
    python3 tools/phang.py tra giao cung to                       # tra cú pháp theo từ khóa (khỏi đọc cả đầu file này)
    python3 tools/phang.py to  GOI FIG001,…                       # tờ gốc | bản dựng của 6 hình (xem lại sau khi dựng)
    python3 tools/dung.py  ve  GOI --cfg CFG FIG001,…             # dựng + kiểm + QA/dung/SO_SANH_F.png

Model CHỈ viết lại đề thành các bước dựng, không đo chính xác, không viết Python. Máy lo: giải hình, nắn điểm tự do theo nét gốc (đọc lệch ~15 px vẫn được),
màu/nét/chấm theo gốc, đặt nhãn cùng phía với gốc và không đè nét, báo nét gốc chưa khai / nét khai mà gốc không có, kiểm tính chất của đề.

FIG001:
  mau_hinh: phang
  dung:                          # theo THỨ TỰ dựng, mỗi dòng `tên = lệnh …`; điểm phụ không ghi chữ: tên bắt đầu bằng _ (vd _1)
    - A = tu_do 66 17            # điểm tự do: x y đọc trên ảnh lưới (px ảnh gốc)
    - B = tu_do 24 190
    - C = tu_do 202 188
    - (O) = ngoai_tiep ABC       # đường tròn: tự có tâm O
    - H = truc_tam ABC
    - D = giao AH BC
    - K = giao AO (O) khac A
  net: [A-B-C-A, A-D, A-K]       # nét liền (đường gấp khúc theo tên điểm)
  dut: [O-H]                     # nét đứt
  goc_vuong: [ADB]               # đỉnh góc ở GIỮA
  kiem: ["AB vuong CH", "A B K C cung_tron"]   # tính chất đề cho / đề bắt chứng minh -> máy thử trên hình

LỆNH DỰNG ĐIỂM (đường thẳng viết AB hoặc tên đường d; đường tròn viết (O)):
  tu_do x y | dat x y (điểm cố định, máy không nắn: khung, sơ đồ) | tren AB x y | tren d x y | tren (O) x y (điểm chạy trên đường, x y = vị trí gần đúng trên ảnh)
  giao AB CD | giao AB (O) khac C | giao (O) (I) khac A | giao AB (O) gan x y (hai nghiệm: ghi `khac <điểm đã có>` hoặc `gan x y`)
  hinh_chieu A BC | trung_diem AB | chia AB 2/3 (A + 2/3·AB) | doi_xung A O | doi_xung A BC | hbh ABC (D để ABCD là hình bình hành)
  truc_tam ABC | trong_tam ABC | tam_ngoai ABC | tam_noi ABC | tam_bang A BC | trung_cung (O) BC gan x y | tinh_tien C AB
  quay B A 90 [k] (điểm quay viết TRƯỚC, tâm viết SAU: quay B quanh A góc 90° NGƯỢC chiều kim đồng hồ, dài gấp k; -90 = cùng chiều)
  C D = vuong AB gan x y         # hình vuông ABCD, C gần x y  ·  B C = tiep_tuyen_chung (O) (I) gan x y  # tiếp tuyến chung ngoài: B trên (O), C trên (I), B gần x y
  A B = tiep_diem M (O)          # hai tiếp điểm kẻ từ M, điểm viết trước ở phía TRÊN (hoặc ghi `gan x y` cho điểm viết trước)
  B C D E = deu A O              # các đỉnh tiếp theo của đa giác đều tâm O, cùng chiều kim đồng hồ (thêm `nguoc` = ngược chiều)
ĐƯỜNG THẲNG:  d = song_song A BC | vuong_goc A BC | tiep_tuyen A (O) | phan_giac BAC | phan_giac_ngoai BAC | trung_truc AB
ĐƯỜNG TRÒN:   (O) = ngoai_tiep ABC | noi_tiep ABC | bang_tiep A BC | duong_kinh AB | tam O A (tâm O đã có, qua A) | tam O tiep BC | tam O r 40 | tu_do x y r
RÀNG BUỘC của điểm tự do theo số đo của đề:  rang_buoc: ["AB = 6", "AB ngang", "AB doc", "AC = 8", "goc BAC = 90", "AB = AC", "AB vuong CD", "AB // CD", "BC = 2*AD"]
KIEM (cùng cú pháp ràng buộc) và: "A B C D cung_tron", "A B C thang_hang", "AB CD EF dong_quy", "AB tiep_xuc (O)", "(O) tiep_xuc (I)", "A thuoc (O)", "A thuoc BC" (đường THẲNG BC), "A thuoc_doan BC",
      "goc BAD = goc DAC", "AB*AC = AD*AE", "R(O) = AB/2", "S(ABC) = 6"; điểm phụ trong độ dài: _H-O
KHỐI TRÒN (mau_hinh: khoi_tron — cùng cú pháp; bán kính và chiều cao trên hình là độ dài THẬT nên rang_buoc/kiem dùng được):
  khoi: ["tru O I A"  (tâm đáy O, tâm đáy kia I, A = mút bán kính trên vành O) , "non O S A" (đáy tâm O, đỉnh S), "non_cut O I A B" (A trên vành O, B trên vành I),
         "cau O A" (tâm O, qua A, có xích đạo), "nua_cau O A tren|duoi", "vanh O A" (chỉ một đường tròn nằm ngang)]  — thêm chữ `trong` = khối nằm BÊN TRONG khối khác (vẽ đứt), `tron` = cau không vẽ xích đạo
  Máy tự vẽ elip, nửa khuất nét đứt, đường sinh tiếp xúc, độ dẹt elip theo gốc. Điểm: C = vanh O A x y (điểm trên vành tâm O bán kính OA, gần x y); C = vanh O A 240 (góc: 0 = phải, 90 = phía sau, 270 = phía trước)
  elip: ["O A 0.3", "O B 0.5 dut"] (elip rời: tâm O, mút trục A, trục kia = 0,3·OA — kinh tuyến, vành xiên); elip: ["noi_tiep A'B'C'D' dut"] (đường tròn nội tiếp mặt vuông của hộp) + lệnh `P Q = tiep_elip O A'B'C'D'` (hai tiếp điểm đường sinh nón đỉnh O, điểm bên TRÁI viết trước) · det: 0.25 (ép độ dẹt vành khi máy khớp nhầm)
  to: ["tru O I A", "non O S A", "cau O A", "nua_cau O A tren", "mat O A" (mặt tròn)] · kich_thuoc: [["O-I", "$30$ cm", x, y]] (mũi tên hai đầu song song OI, đi qua chỗ x y trên ảnh gốc)
KHÁC (đều tùy chọn): an_tron: ["(O)"] (không vẽ cả đường tròn; đường tròn tên (_w): vẽ nhưng không ghi tâm) · dut_tron: ["(O)"] · cung: ["(O) AB qua C", "(O) AB qua 100 20", "(O) AB qua C dut"] (chỉ vẽ cung; nửa đường tròn; thêm chữ `dam` = tô đậm cung CHỒNG lên đường tròn; thêm #CC0000 = màu cung)
  goc: ["BAC", "ABC 2", {goc: AOB, mui: true (cung có mũi tên), mau: "#0000FF", so: 1, nhan: "$60^\\circ$", to: true}] (cung góc, số cung, so: 0 = chỉ ghi chữ trong góc; to: true = tô màu như gốc; thêm `vach: 1` = vạch gạch ngang cung) · to_goc_vuong: true|false (mặc định máy nhìn gốc) · bang: [["AM", "MB"], ["CN", "ND"]] (mỗi nhóm một kiểu vạch bằng nhau; chọn số vạch: {doan: ["AB", "AC"], so: 2})
  to: ["ABC", "quat (O) A B", "vien (O) A B", "tron (O)", "vanh (O) (I)", {vung: "ABC", mau: "#FFC000"}, {vung: "ABC", kieu: gach}] · nhan: {A': "$A'$", O: ""} (hoặc nhan: khong = gốc không ghi chữ nào) · nhan_canh: {AB: "$6$ cm"}
  huong_nhan: {A: tren, AB: duoi_phai} (chữ đặt sai phía: tren | duoi | trai | phai | tren_trai | tren_phai | duoi_trai | duoi_phai | số độ)
  cham: tat_ca | khong | [O, A] (mặc định máy nhìn gốc) · cham_them: [K] (cộng vào chấm máy nhận/hình cha) · cham_rong: true (chấm rỗng) · mui_ten: ["A->B", "A<->B"] · chu: [["a)", x, y]] (chữ rời, px ảnh gốc; KHÔNG dùng cho số đo góc, bán kính: khai `goc … nhan`, `nhan_canh` theo đề) · mau: goc | den · mau_net: {"A-E": "#D06030", dut: "#D06030"} (máy đo màu sai: khai màu từng đoạn / mọi nét đứt)
  ke_thua: FIG025 (lấy khai báo hình khác rồi CỘNG THÊM; dòng dung trùng tên thì thay; `chu`, `cham` khai lại thì THAY) + bo_net: [A-D], bo_diem: [K] · bo_qua: {"B-E": "lý do"} (nét máy báo thiếu nhưng không phải nét)
  parabol: ["V A B", "V A B dut"] (cung parabol đỉnh V, hai mút A B đối xứng qua trục) + lệnh `C = tren_parabol V A B 0.5` (k = -1 tại A, 0 tại V, 1 tại B) · elip thêm chữ `khuat` = nửa sau nét đứt · to: ["parabol V A B", "elip O A 0.3"]
  vat: [["cay", A, 190], ["nha_may", 966, 132, 110]] (biểu tượng phẳng: cay | nha_may | cang | kho; chân giữa đặt tại điểm hoặc x y, chiều cao px ảnh gốc) · mau_net nhận cả tên mũi tên "A->B", "elip …", "parabol …"
  goc_sai: "gốc vẽ AI = 0,6·AO, đề cho AI = 2/3·AO" (gốc trái đề: vẫn vẽ ĐÚNG ĐỀ, chỗ lệch gốc không chặn nữa)
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import re, math, sys, copy, pathlib
import numpy as np

TEN = r"(?:_\w+|[A-Za-z](?:_?\d+)?'*)"
HOA = r"[A-Z](?:_?\d+)?'*"
PT = 28.3465
# [24e] vật minh họa: tên -> (rộng/cao, TikZ trong khung cao 1, chân giữa ở (0,0))
VAT = {
    'cay': (0.86, r'\fill[brown!70!black] (-.09,0)--(-.045,.12)--(-.05,.45)--(.05,.45)--(.045,.12)--(.09,0)--cycle;'
                  r'\fill[green!45!black] (-.2,.56) circle[radius=.2] (.2,.56) circle[radius=.2] (0,.78) circle[radius=.22] (-.17,.7) circle[radius=.18] (.18,.7) circle[radius=.18];'
                  r'\fill[green!60!black] (-.22,.62) circle[radius=.11] (.1,.6) circle[radius=.12] (.02,.84) circle[radius=.12];'),
    'nha_may': (1.15, r'\draw[fill=white] (-.5,0)--(-.5,.45)--(-.42,.45)--(-.4,1)--(-.28,1)--(-.26,.45)--(-.14,.45)--(-.12,1)--(0,1)--(.02,.45)--(.12,.45)--(.12,.6)--(.34,.45)--(.34,.6)--(.56,.45)--(.56,0)--cycle;'
                      r'\draw (-.5,.45)--(.12,.45);\foreach \x in {-.4,-.16,.08,.32} \draw (\x,.13) rectangle +(.14,.16);\draw (.14,.95) circle[radius=.055] (.27,.99) circle[radius=.07];'),
    'cang': (1.1, r'\draw[fill=white] (-.5,0) rectangle (-.32,1);\draw (-.5,0)--(-.32,.2)--(-.5,.4)--(-.32,.6)--(-.5,.8)--(-.32,1) (-.32,1)--(.3,.78)--(.3,.7)--(-.32,.82) (.24,.7)--(.24,.58);'
                  r'\draw[fill=white] (-.2,0) rectangle (.14,.42) (.14,0) rectangle (.52,.5);\foreach \x in {-.13,.01} \foreach \y in {.08,.24} \draw (\x,\y) rectangle +(.07,.09);\foreach \x in {.22,.37} \foreach \y in {.08,.29} \draw (\x,\y) rectangle +(.08,.11);'),
    'kho': (1.05, r'\draw[fill=white] (-.5,0)--(-.5,.8)--(0,1)--(.5,.8)--(.5,0)--cycle;\draw (-.5,.72)--(.5,.72) (-.34,0)--(-.34,.6)--(.34,.6)--(.34,0) (-.34,.5)--(.34,.5);\draw (-.24,0) rectangle +(.22,.18) (.02,0) rectangle +(.22,.18) (-.11,.18) rectangle +(.22,.18);'),
}
KHUNG = """mau_hinh: phang          # hình học phẳng: viết lại ĐỀ thành các bước dựng (cú pháp đủ: đầu tools/phang.py). Đọc x y trên ảnh: python3 tools/phang.py xem GOI FIG
  dung:
    - A = tu_do …            # điểm tự do: x y (px ảnh gốc, gần đúng); điểm khác dựng theo đề: giao, hinh_chieu, trung_diem, truc_tam, tiep_diem…
  net: []                    # nét liền: [A-B-C-A, A-D]
  dut: []                    # nét đứt
  goc_vuong: []              # [ADB] — đỉnh góc ở giữa
  kiem: []                   # tính chất đề cho / phải chứng minh: ["AB vuong CD", "A B C D cung_tron"]"""


KHUNG_KT = """mau_hinh: khoi_tron      # hình trụ, nón, cầu (và ghép): cú pháp đủ ở đầu tools/phang.py. Đọc x y: python3 tools/phang.py xem GOI FIG
  dung:
    - O = tu_do …            # tâm đáy
    - A = tu_do …            # mút bán kính đáy (nằm ngang với O)
    - d = vuong_goc O OA
    - S = tren d …           # đỉnh nón / tâm đáy kia
  khoi: []                   # ["non O S A"], ["tru O I A"], ["cau O A"], ["nua_cau O A tren"]
  dut: []                    # [O-A, O-S]
  nhan_canh: {}              # {OA: "$R$", OS: "$h$"}"""


class Loi(Exception): pass


def tach(s):
    """'ABC' -> [A,B,C]; "A'B_1" -> [A', B_1]; 'A-x' | 'A' | 'x' -> tách theo '-'"""
    s = s.strip()
    if '-' in s: return [t.strip() for t in s.split('-') if t.strip()]
    if re.fullmatch(f'(?:{HOA})+', s): return re.findall(HOA, s)
    if re.fullmatch(TEN, s): return [s]
    ds = re.findall(rf"_[A-Za-z]\d*'*|{HOA}|[a-z]\d*'*", s)              # điểm phụ viết liền: E_pM, _HOK
    if ''.join(ds) == s: return ds
    raise Loi(f'không đọc được tên điểm "{s}"')


def so(t):
    t = t.replace(',', '.')
    if re.fullmatch(r'-?[\d.]+(/[\d.]+)?', t): a, *b = t.split('/'); return float(a) / (float(b[0]) if b else 1)
    m = re.fullmatch(r'(-?[\d.]*)\*?sqrt\(([\d.]+)\)(?:/([\d.]+))?', t)
    if m: return float(m.group(1) or 1) * math.sqrt(float(m.group(2))) / float(m.group(3) or 1)
    raise Loi(f'không đọc được số "{t}"')


dot = lambda a, b: a.real * b.real + a.imag * b.imag
cr = lambda a, b: a.real * b.imag - a.imag * b.real


# ---------------------------------------------------------------- giải các bước dựng (điểm = số phức, trục y hướng LÊN: z = x - i·y_px)
class Dung:
    def __init__(s, dong, khoi=None, det=None):
        s.dong, s.khoi, s.e, s.det = [], khoi, 0.28, det
        for d in dong:
            m = re.fullmatch(r'\s*(.+?)\s*=\s*([a-z_]+)\s*(.*?)\s*', str(d))
            if not m: raise Loi(f'dòng dựng sai cú pháp: "{d}" (dạng đúng: `H = hinh_chieu A BC`)')
            trai = re.findall(r'\([^)]*\)|[^\s,]+', m.group(1)); ar = re.findall(r'\([^)]*\)|[^\s,()]+(?:\([^)]*\)\S*)?', m.group(3)); s.dong.append((str(d), trai, m.group(2), ar))

    def chay(s, th=None):
        """th=None: lần đầu, lấy tham số từ x y khai; trả env. s.th = tham số, s.moc = [(tên, z mốc)]"""
        s.P, s.L, s.C, s.lap = {}, {}, {}, th is None
        if s.lap: s.th, s.moc = [], []
        s.t_, s.i = (s.th if s.lap else th), 0
        if s.det: s.e = s.det
        elif s.khoi: s.e = min(max(abs(s.ts(28)) / 100, 0.08), 0.6)
        for goc, trai, lenh, ar in s.dong:
            try: s._mot(trai, lenh, list(ar))
            except Loi as e: raise Loi(f'dòng "{goc}": {e}')
            except (ValueError, IndexError, ZeroDivisionError): raise Loi(f'dòng "{goc}": thiếu/sai tham số của lệnh {lenh}, hoặc hình suy biến')
        return s

    def ts(s, v):
        if s.lap: s.th.append(float(v))
        s.i += 1; return s.t_[s.i - 1]

    def p(s, t):
        if t in s.P: return s.P[t]
        raise Loi(f'điểm {t} chưa dựng (phải dựng TRƯỚC khi dùng)')

    def ps(s, t, n):
        d = tach(t)
        if len(d) != n: raise Loi(f'"{t}" phải gồm {n} điểm')
        return [s.p(k) for k in d]

    def dt(s, t):
        """-> (điểm, vectơ chỉ phương)"""
        if t in s.L: return s.L[t]
        a, b = s.ps(t, 2)
        if abs(a - b) < 1e-9: raise Loi(f'đường thẳng {t}: hai điểm trùng nhau')
        return a, b - a

    def tr(s, t):
        k = t.strip('() ')
        if k in s.C: return s.C[k]
        raise Loi(f'đường tròn ({k}) chưa dựng')

    def chon(s, ds, ar, ten):
        """hai nghiệm -> 'khac X' | 'gan x y'"""
        if not ds: raise Loi('không có giao điểm (hai đường không cắt nhau)')
        if 'khac' in ar:
            x = [s.p(q) for q in tach(ar[ar.index('khac') + 1])]
            return max(ds, key=lambda z: min(abs(z - q) for q in x))
        if 'gan' in ar: i = ar.index('gan'); g = complex(so(ar[i + 1]), -so(ar[i + 2])); return min(ds, key=lambda z: abs(z - g))
        if len(ds) == 1 or abs(ds[0] - ds[-1]) < 1e-6: return ds[0]
        raise Loi(f'có hai giao điểm: thêm `khac <điểm đã có>` hoặc `gan x y`')

    @staticmethod
    def _dd(l, m):
        d = cr(l[1], m[1])
        if abs(d) < 1e-12 * abs(l[1]) * abs(m[1]): raise Loi('hai đường thẳng song song')
        return l[0] + l[1] * cr(m[0] - l[0], m[1]) / d

    @staticmethod
    def _chieu(a, l): return l[0] + l[1] * dot(a - l[0], l[1]) / abs(l[1]) ** 2

    def _dc(s, l, c):
        h = s._chieu(c[0], l); d2 = c[1] ** 2 - abs(h - c[0]) ** 2; u = l[1] / abs(l[1])
        if d2 < -1e-6 * c[1] ** 2: raise Loi('đường thẳng không cắt đường tròn')
        k = math.sqrt(max(d2, 0)); return [h - u * k, h + u * k]

    @staticmethod
    def _cc(c, e):
        d = abs(e[0] - c[0])
        if d < 1e-9: raise Loi('hai đường tròn đồng tâm')
        a = (c[1] ** 2 - e[1] ** 2 + d * d) / 2 / d; h2 = c[1] ** 2 - a * a
        if h2 < -1e-4 * c[1] ** 2: raise Loi('hai đường tròn không cắt nhau')
        u = (e[0] - c[0]) / d; return [c[0] + u * complex(a, math.sqrt(max(h2, 0))), c[0] + u * complex(a, -math.sqrt(max(h2, 0)))]

    @staticmethod
    def _ngoai(a, b, c):
        b, c = b - a, c - a; d = 2 * cr(b, c)
        if abs(d) < 1e-9 * max(abs(b), abs(c)) ** 2: raise Loi('ba điểm thẳng hàng')
        return a + complex(c.imag * abs(b) ** 2 - b.imag * abs(c) ** 2, b.real * abs(c) ** 2 - c.real * abs(b) ** 2) / d

    def _mot(s, trai, lenh, ar):
        T = trai[0]
        if T.startswith('('): return s._tron(T.strip('() '), lenh, ar)
        if lenh in ('song_song', 'vuong_goc', 'tiep_tuyen', 'phan_giac', 'phan_giac_ngoai', 'trung_truc'):
            if lenh == 'song_song': s.L[T] = (s.p(ar[0]), s.dt(ar[1])[1])
            elif lenh == 'vuong_goc': s.L[T] = (s.p(ar[0]), s.dt(ar[1])[1] * 1j)
            elif lenh == 'tiep_tuyen':
                a, c = s.p(ar[0]), s.tr(ar[1])
                if abs(abs(a - c[0]) - c[1]) > 1e-6 * c[1]: raise Loi(f'{ar[0]} không nằm trên đường tròn {ar[1]} (kẻ từ ngoài: dùng tiep_diem)')
                s.L[T] = (a, (a - c[0]) * 1j)
            elif lenh == 'trung_truc': a, b = s.ps(ar[0], 2); s.L[T] = ((a + b) / 2, (b - a) * 1j)
            else:
                b, a, c = s.ps(ar[0], 3); u = (b - a) / abs(b - a) + (c - a) / abs(c - a)
                if abs(u) < 1e-9: u = (b - a) * 1j
                s.L[T] = (a, u if lenh == 'phan_giac' else u * 1j)
            return
        if len(trai) > 1:
            if lenh == 'tiep_diem':
                a, b = s._tiep(s.p(ar[0]), s.tr(ar[1]))
                if a.imag < b.imag: a, b = b, a
                if 'gan' in ar and s.chon([a, b], ar, '') is b: a, b = b, a
                s.P[trai[0]], s.P[trai[1]] = a, b; return
            if lenh == 'tiep_elip':                                     # tiếp điểm kẻ từ S tới elip nội tiếp hình bình hành ABCD
                o, u, w = s.elip_nt(ar[1]); z = s.p(ar[0]) - o; d = cr(u, w); x, y = cr(z, w) / d, cr(u, z) / d; h = math.hypot(x, y)
                if h <= 1: raise Loi('tiep_elip: điểm nằm trong elip')
                g, e = math.atan2(y, x), math.acos(1 / h); a, b = (o + u * math.cos(t) + w * math.sin(t) for t in (g + e, g - e))
                if a.real > b.real: a, b = b, a
                s.P[trai[0]], s.P[trai[1]] = a, b; return
            if lenh == 'deu':
                a, o = s.p(ar[0]), s.p(ar[1]); n = len(trai) + 1; g = 2 * math.pi / n * (1 if 'nguoc' in ar else -1)
                for i, k in enumerate(trai, 1): s.P[k] = o + (a - o) * complex(math.cos(i * g), math.sin(i * g))
                return
            if lenh == 'vuong':
                a, b = s.ps(ar[0], 2); d = (b - a) * 1j; c = s.chon([b + d, b - d], ar, ''); s.P[trai[0]], s.P[trai[1]] = c, a + c - b; return
            if lenh == 'tiep_tuyen_chung':
                (o, r), (i, q) = s.tr(ar[0]), s.tr(ar[1]); d = i - o; L = abs(d); c = (r - q) / L
                if abs(c) >= 1: raise Loi('hai đường tròn chứa nhau, không có tiếp tuyến chung ngoài')
                h = [d / L * complex(c, e * math.sqrt(1 - c * c)) for e in (1, -1)]; b = s.chon([o + r * x for x in h], ar, ''); n = (b - o) / r; s.P[trai[0]], s.P[trai[1]] = b, i + q * n; return
            raise Loi(f'lệnh {lenh} chỉ cho một điểm')
        s.P[T] = s._diem(T, lenh, ar)

    def elip_nt(s, t):
        """elip nội tiếp hình bình hành ABCD (ảnh của đường tròn nội tiếp mặt vuông) -> tâm, hai bán kính liên hợp"""
        a, b, c, d = s.ps(t, 4)
        if abs(a + c - b - d) > 1e-6 * abs(a - c): raise Loi(f'{t} không phải hình bình hành')
        return (a + c) / 2, (b - a) / 2, (d - a) / 2

    def _tiep(s, m, c):
        d = abs(m - c[0])
        if d <= c[1]: raise Loi('điểm nằm trong đường tròn, không có tiếp tuyến')
        return s._cc(c, ((m + c[0]) / 2, d / 2))

    def _diem(s, T, l, ar):
        if l == 'tu_do':
            x, y = so(ar[0]), so(ar[1]); z = complex(s.ts(x), -s.ts(y))
            if s.lap: s.moc.append((T, complex(x, -y)))
            return z
        if l == 'tren':
            g = complex(so(ar[1]), -so(ar[2])) if s.lap and len(ar) >= 3 else None
            if s.lap and g is None: raise Loi('thiếu x y (vị trí gần đúng trên ảnh)')
            if s.lap: s.moc.append((T, g))
            if ar[0].startswith('('):
                c = s.tr(ar[0]); q = s.ts(math.atan2((g - c[0]).imag, (g - c[0]).real) * 60 if s.lap else 0) / 60; return c[0] + c[1] * complex(math.cos(q), math.sin(q))
            a, u = s.dt(ar[0]); return a + u * s.ts(dot(g - a, u) / abs(u) ** 2 * 100 if s.lap else 0) / 100
        if l == 'giao':
            k = [s.tr(t) if t.startswith('(') else s.dt(t) for t in ar[:2]]; tron = [t.startswith('(') for t in ar[:2]]
            if tron == [False, False]: return s._dd(*k)
            ds = s._cc(*k) if all(tron) else s._dc(*(k if tron[1] else k[::-1]))
            return s.chon(ds, ar, T)
        if l == 'vanh':
            o, a, b, r = s.vanh(*[s.p(t) for t in ar[:2]])
            if len(ar) == 3: g = math.radians(so(ar[2]))
            else:
                z = complex(so(ar[2]), -so(ar[3])) - o; g = s.ts(math.atan2(dot(z, b) / abs(b) ** 2, dot(z, a) / abs(a) ** 2) * 60 if s.lap else 0) / 60
                if s.lap: s.moc.append((T, z + o))
            return o + a * math.cos(g) + b * math.sin(g)
        if l == 'hinh_chieu': return s._chieu(s.p(ar[0]), s.dt(ar[1]))
        if l == 'trung_diem': a, b = s.ps(ar[0] if len(ar) == 1 else '-'.join(ar), 2); return (a + b) / 2
        if l == 'dat': return complex(so(ar[0]), -so(ar[1]))                 # [24e] điểm CỐ ĐỊNH (khung, sơ đồ chữ): máy không nắn
        if l == 'tren_parabol': return para(s.p(ar[0]), s.p(ar[1]), s.p(ar[2]), so(ar[3]))      # đỉnh V qua A, B; k = -1 tại A, 1 tại B
        if l == 'chia': a, b = s.ps(ar[0], 2); return a + (b - a) * so(ar[1])
        if l == 'doi_xung':
            a = s.p(ar[0])
            if ar[1] in s.L or len(tach(ar[1])) == 2: return 2 * s._chieu(a, s.dt(ar[1])) - a
            return 2 * s.p(ar[1]) - a
        if l == 'hbh': a, b, c = s.ps(ar[0], 3); return a + c - b
        if l == 'tinh_tien': a, b = s.ps(ar[1], 2); return s.p(ar[0]) + b - a
        if l == 'quay': b, a = s.p(ar[0]), s.p(ar[1]); g = math.radians(so(ar[2])); return a + (b - a) * complex(math.cos(g), math.sin(g)) * (so(ar[3]) if len(ar) > 3 else 1)
        if l in ('truc_tam', 'trong_tam', 'tam_ngoai', 'tam_noi'):
            a, b, c = s.ps(ar[0], 3)
            if l == 'trong_tam': return (a + b + c) / 3
            if l == 'tam_noi': x, y, z = abs(b - c), abs(c - a), abs(a - b); return (a * x + b * y + c * z) / (x + y + z)
            o = s._ngoai(a, b, c); return o if l == 'tam_ngoai' else a + b + c - 2 * o
        if l == 'tam_bang': return s._bang(ar)
        if l == 'tiep_diem': return s.chon(s._tiep(s.p(ar[0]), s.tr(ar[1])), ar, T)
        if l == 'trung_cung':
            c = s.tr(ar[0]); a, b = s.ps(ar[1], 2); return s.chon(s._dc((c[0], (b - a) * 1j), c), ar, T)
        raise Loi(f'không có lệnh "{l}" (danh sách lệnh: đầu tools/phang.py)')

    def vanh(s, o, a_):
        """vành tròn tâm o, mút a_ -> (o, bán trục lớn (sang PHẢI), bán trục nhỏ (ra SAU), r)"""
        a = a_ - o; r = abs(a); b = a * 1j * s.e
        if b.imag < -0.02 * abs(b) or (abs(b.imag) <= 0.02 * abs(b) and b.real < 0): a, b = -a, -b      # +b = phía sau (trục đứng: lên trên; trục ngang: thấy mặt phải)
        return o, a, b, r

    def _bang(s, ar):
        a = s.p(ar[0]); b, c = s.ps(ar[1], 2); x, y, z = abs(b - c), abs(c - a), abs(a - b); return (-a * x + b * y + c * z) / (-x + y + z)

    def _tron(s, k, l, ar):
        if l == 'tu_do':
            x, y, r = map(so, ar[:3]); o = complex(s.ts(x), -s.ts(y)); R = abs(s.ts(r))
            if s.lap: s.moc.append((k, complex(x, -y)))
        elif l in ('ngoai_tiep', 'qua'): a, b, c = s.ps(ar[0], 3); o = s._ngoai(a, b, c); R = abs(o - a)
        elif l == 'noi_tiep': o = s._diem(k, 'tam_noi', ar); a, b, c = s.ps(ar[0], 3); R = abs(s._chieu(o, (b, c - b)) - o)
        elif l == 'bang_tiep': o = s._bang(ar); R = abs(s._chieu(o, s.dt(ar[1])) - o)
        elif l == 'duong_kinh': a, b = s.ps(ar[0], 2); o = (a + b) / 2; R = abs(a - b) / 2
        elif l == 'tam':
            o = s.p(ar[0])
            if ar[1] == 'tiep': R = abs(s._chieu(o, s.dt(ar[2])) - o)
            elif ar[1] == 'r': R = abs(s.ts(so(ar[2])))
            else: R = abs(s.p(ar[1]) - o)
        else: raise Loi(f'không có lệnh đường tròn "{l}"')
        s.C[k] = (o, R)
        if k in s.P and abs(s.P[k] - o) > 1e-6 * R: raise Loi(f'điểm {k} đã dựng ở chỗ khác tâm của ({k})')
        s.P[k] = o


# ---------------------------------------------------------------- quan hệ (ràng buộc + kiểm)
def _bt(s, D, u):
    """biểu thức độ dài/góc -> số. u = đơn vị độ dài (px cho 1 đơn vị đề)"""
    t = s.replace('^', '**').replace('²', '**2').replace('·', '*').replace('×', '*').replace('góc', 'goc')
    if re.search(r'\d\s+\d', t): raise Loi(f'"{s}": số có khoảng trắng — viết liền (2000)')
    t = re.sub(r'(?<=\d),(?=\d)', '.', t); t = re.sub(r"(?<=[A-Z'\d])\.(?=[A-Z_])", '*', t)      # 6,5 ; AB.AC
    t = re.sub(r"(?<![\w'.])(\d+(?:\.\d+)?)\s*(?=[A-Z_])", r'\1*', t)                             # 2AB
    if re.search(r'__|[^\w\s.+\-*/()\'°]', t): raise Loi(f'biểu thức lạ "{s}" (dạng đúng: "AB*AC = AD*AE", "goc BAC = 60", "BC = 2*AD")')
    t = t.replace('°', '')
    L = []; giu = lambda v: (L.append(float(v)), f' @{len(L) - 1}@ ')[1]
    def goc(m): b, a, c = D.ps(m.group(1), 3); return giu(math.degrees(abs(math.atan2(cr(b - a, c - a), dot(b - a, c - a)))))
    def dt_(m):
        z = [D.p(k) for k in tach(m.group(1))]; n_ = len(z)
        if n_ < 3: raise Loi(f'S({m.group(1)}): cần ≥ 3 đỉnh')
        cat = lambda a, b, c, d: cr(b - a, c - a) * cr(b - a, d - a) < 0 and cr(d - c, a - c) * cr(d - c, b - c) < 0
        if any(cat(z[i], z[(i + 1) % n_], z[j], z[(j + 1) % n_]) for i in range(n_) for j in range(i + 2, n_) if (j + 1) % n_ != i): raise Loi(f'S({m.group(1)}): đa giác tự cắt — viết đỉnh theo vòng')
        return giu(abs(sum(cr(z[i], z[(i + 1) % len(z)]) for i in range(len(z)))) / 2 / (u * u))
    t = re.sub(rf'\bgoc\s+({TEN}(?:-?{TEN}){{2}})', goc, t); t = re.sub(r"\bS\(([^)]*)\)", dt_, t); t = re.sub(r"\bR\(([^)]*)\)", lambda m: giu(D.tr(m.group(1))[1] / u), t)
    t = re.sub(rf"(?<![\w@'])({HOA}|_\w+(?=-))-?({HOA}|_\w+)(?![\w'])", lambda m: giu(abs(D.p(m.group(1)) - D.p(m.group(2))) / u), t)
    if re.search(r'/\s*@\d+@\s+[@\d(]', t): raise Loi(f'"{s}": sau dấu / viết rõ ngoặc: AB/(AN*AC) hoặc AB/AN*AC')
    t = re.sub(r'(\d|@|\))\s+(?=[@\d(])', r'\1*', t); t = re.sub(r'@(\d+)@', lambda m: repr(L[int(m.group(1))]), t)
    if re.search(r"[A-Za-z_@']", re.sub(r'sqrt|\de[-+]?\d', '', t)): raise Loi(f'không hiểu "{s}"')
    try: return float(eval(compile(t.strip(), '<phang>', 'eval'), {'__builtins__': {}, 'sqrt': math.sqrt}))   # chỉ còn số, + - * / ( ) sqrt
    except Exception: raise Loi(f'không tính được "{s}"')


def co_do(q):
    """quan hệ có độ dài tuyệt đối (AB = 6)?"""
    if q.count('=') != 1 or re.search(r'\bg[oó]c\b|:', q): return False
    a, b = q.split('=', 1); c = [bool(re.search(rf'{HOA}{HOA}|_\w+-|-_\w+|[RS]\(', x)) for x in (a, b)]; return c[0] != c[1]


def lech(q, D, u):
    """-> danh sách sai lệch không thứ nguyên (0 = đúng); cú pháp sai / hình suy biến -> Loi (không traceback)"""
    try: return _lech(q.replace('⊥', ' vuong ').replace('∥', ' // ').replace('  ', ' '), D, u)
    except (ZeroDivisionError, ValueError, IndexError): raise Loi(f'quan hệ "{q}": thiếu/trùng điểm hoặc sai cú pháp (mẫu: đầu tools/phang.py, mục KIEM)')


class _Nhieu(dict):
    """điểm / đường / đường tròn NGẪU NHIÊN theo tên — dùng để phát hiện quan hệ luôn đúng"""


def rong_nghia(q, D):
    """quan hệ đúng với cả điểm đặt bừa (AB = BA, A B C cung_tron) -> không kiểm được gì"""
    import random
    for hat in (3, 11):
        g = random.Random(hat); z = lambda: complex(g.uniform(0, 400), g.uniform(0, 400)); E = Dung([]); E.P = {t: z() for t in sorted(D.P)}; E.L = {t: (z(), z() - 200) for t in sorted(D.L)}; E.C = {t: (E.P.get(t, z()), g.uniform(20, 150)) for t in sorted(D.C)}
        try:
            if max(map(abs, lech(q, E, 1.0))) > 1e-9: return False
        except Loi: return False
    return True


def co_don_vi(q, D):
    """quan hệ phụ thuộc đơn vị độ dài (AB = 6, BC = AB + 1)?"""
    a, b = lech(q, D, 1.0), lech(q, D, 2.0); return any(abs(x - y) > 1e-9 for x, y in zip(a, b))


def _lech(q, D, u):
    q = q.strip()
    m = re.fullmatch(r'(\S+)\s+(ngang|doc)', q)
    if m: l = D.dt(m.group(1))[1]; return [(l.imag if m.group(2) == 'ngang' else l.real) / abs(l)]
    m = re.fullmatch(r'(\S+)\s+(vuong|//|song_song|tiep_xuc|thuoc_doan|thuoc)\s+(.+)', q)
    if m:
        a, k, b = m.groups(); b = b.strip()
        if k == 'tiep_xuc' and a.startswith('(') and not b.startswith('('): a, b = b, a
        if k == 'tiep_xuc' and a.startswith('('):
            c, e = D.tr(a), D.tr(b); d = abs(c[0] - e[0]); return [min(abs(d - c[1] - e[1]), abs(d - abs(c[1] - e[1]))) / max(c[1], e[1])]
        if k == 'thuoc_doan':
            z, (l0, w) = D.p(a), D.dt(b); t_ = dot(z - l0, w) / abs(w) ** 2; return [cr(z - l0, w) / abs(w) ** 2, max(0, -t_, t_ - 1)]
        if k == 'thuoc':
            z = D.p(a)
            if b.startswith('('): c = D.tr(b); return [(abs(z - c[0]) - c[1]) / c[1]]
            l = D.dt(b); return [cr(z - l[0], l[1]) / abs(l[1]) ** 2]
        l = D.dt(a)
        if k == 'tiep_xuc': c = D.tr(b); return [(abs(D._chieu(c[0], l) - c[0]) - c[1]) / c[1]]
        m_ = D.dt(b); n = abs(l[1]) * abs(m_[1]); return [(dot if k == 'vuong' else cr)(l[1], m_[1]) / n]
    m = re.fullmatch(r'(.+?)\s+(cung_tron|thang_hang|dong_quy)', q)
    if m:
        t = m.group(1).split(); t = tach(t[0]) if len(t) == 1 and m.group(2) != 'dong_quy' else t; it = {'cung_tron': 4, 'thang_hang': 3, 'dong_quy': 3}[m.group(2)]
        if len(set(t)) < it: raise Loi(f'"{q}": {m.group(2)} cần ≥ {it} {"đường" if it == 3 and m.group(2) == "dong_quy" else "điểm"} khác nhau')
        if m.group(2) == 'dong_quy': k = [D.dt(x) for x in t]; g = D._dd(k[0], k[1]); return [cr(g - l[0], l[1]) / abs(l[1]) ** 2 for l in k[2:]]
        z = [D.p(x) for x in t]
        if m.group(2) == 'thang_hang':
            a, b = max(((x, y) for x in z for y in z), key=lambda e: abs(e[0] - e[1])); return [cr(x - a, b - a) / abs(b - a) ** 2 for x in z]
        a, b, c = max(((x, y, w) for i, x in enumerate(z) for j, y in enumerate(z[:i]) for w in z[:j]), key=lambda e: abs(cr(e[1] - e[0], e[2] - e[0])))
        o = D._ngoai(a, b, c); r = abs(o - a); return [(abs(x - o) - r) / r for x in z]
    if '=' in q:
        v = [x.strip() for x in q.split('=')]; ds = []
        if any(not x for x in v): raise Loi(f'quan hệ "{q}": một vế trống')
        if any(':' in x for x in v):                                    # tỉ số: AB:AC = 3:4 | AB:AC = 4/3 | AB:AC:BC = 3:4:5
            w = [[_bt(y, D, u) for y in x.split(':')] for x in v]; n = max(map(len, w))
            if any(len(x) not in (1, n) for x in w) or (n > 2 and any(len(x) == 1 for x in w)): raise Loi(f'quan hệ "{q}": số thành phần tỉ số không khớp')
            ts = [[x[i] / x[i + 1] for i in range(n - 1)] if len(x) > 1 else x for x in w]
            for x, y in zip(ts, ts[1:]): ds += [(e - f) / max(abs(e), abs(f), 1e-9) for e, f in zip(x, y)]
            return ds
        for a, b in zip(v, v[1:]):
            x, y = _bt(a, D, u), _bt(b, D, u); ds.append((x - y) / 60 if re.search(r'g[oó]c', a + b) else (x - y) / max(abs(y), abs(x), 1e-9))
        return ds
    raise Loi(f'quan hệ không đọc được: "{q}"')


# ---------------------------------------------------------------- mực ảnh gốc
class Muc:
    def __init__(s, im):
        import cv2
        s.im = im; s.H, s.W = im.shape[:2]; d = 255 - im.min(axis=2).astype(np.uint8); s.cheo = math.hypot(s.W, s.H)
        for r in range(max(2, s.H // 25)):                              # đường kẻ đầu trang Word lọt vào mép trên ảnh cắt
            x = np.nonzero(d[r] > 25)[0]
            if len(x) > 0.6 * s.W: d[max(0, r - 1):r + 2] = 0
        nh = cv2.morphologyEx(d, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))    # bỏ miền tô, giữ nét
        v = nh[nh > 12]; ng = float(np.clip(0.4 * (np.percentile(v, 97) if len(v) else 80), 16, 90))
        s.muc = nh > ng; s.d = d
        t = cv2.distanceTransform(s.muc.astype(np.uint8), cv2.DIST_L2, 5); sk = t[(t > 0) & (t >= cv2.dilate(t, np.ones((3, 3))))]
        s.w = float(np.clip(2 * np.median(sk) if len(sk) else 2, 1, 8))
        s.wto = float(np.clip(2 * np.percentile(sk, 80) if len(sk) else 2, s.w, 12))      # nét đậm nhất hay gặp
        s.dt = cv2.distanceTransform((~s.muc).astype(np.uint8), cv2.DIST_L2, 5)
        s.dt = np.maximum(s.dt - 0.5, 0); s.sy = 1.0                    # sy: hệ số kéo giãn dọc của ảnh gốc (chỉ dùng khi dò méo)

    def do(s, z):
        """khoảng cách tới mực tại các điểm (nội suy)"""
        from scipy.ndimage import map_coordinates
        return map_coordinates(s.dt, [-z.imag * s.sy, z.real], order=1, mode='constant', cval=60.0)

    def phu(s, z): return s.do(z) <= max(1.2, 0.6 * s.w)

    def sac(s, z, R):
        """màu của nét nhạt: điểm có sắc rõ nhất trong ô ±R quanh từng điểm; đa số cùng một sắc -> màu đó"""
        a = []
        for q in z[:: max(1, len(z) // 60)]:
            x, y = int(round(q.real)), int(round(-q.imag)); o = s.im[max(0, y - R):y + R + 1, max(0, x - R):x + R + 1].reshape(-1, 3).astype(int)
            if len(o): t = o.max(1) - o.min(1); i = t.argmax(); a.append((t[i], *o[i]))
        a = sorted(a, reverse=True)[: max(5, len(a) // 3)]
        if len(a) < 5 or a[-1][0] < 35: return None
        return ten_mau(tuple(np.median(np.array([c[1:] for c in a]), axis=0)))

    def noi_sac(s, z):
        """nét màu RẤT nhạt: sắc dọc nét trội hơn hai bên, ở cả hai nửa nét?"""
        if len(z) < 30: return False
        t = s.im.astype(int); t = t.max(2) - t.min(2); z = z[len(z) // 10: -(len(z) // 10)][:: max(1, len(z) // 80)]; n = np.gradient(z) * 1j; n = n / np.maximum(abs(n), 1e-9); k = max(4.0, s.cheo / 50)
        def muc(w): return np.array([t[max(0, y - 1):y + 2, max(0, x - 1):x + 2].max(initial=0) for x, y in zip(np.round(w.real).astype(int), np.round(-w.imag).astype(int))], float)
        g = muc(z); b = np.median([muc(z + e * k * n) for e in (-1.5, -1, 1, 1.5)], axis=0); h = len(z) // 2
        return all(x.mean() >= 12 and x.mean() - y.mean() >= 6 for x, y in ((g[:h], b[:h]), (g[h:], b[h:])))

    def nhip(s, z):
        """nét ĐỨT bị nhòe (ảnh nhỏ, phủ ~100% mực) vẫn có độ đậm lên xuống ĐỀU theo nhịp -> True"""
        from scipy.ndimage import map_coordinates
        if len(z) < 40: return False
        z = z[len(z) // 20: -(len(z) // 20)]; n = np.gradient(z) * 1j; n = n / np.maximum(abs(n), 1e-9); g = 255 - s.im.astype(float).mean(2)
        v = np.mean([map_coordinates(g, [-(z + e * n).imag, (z + e * n).real], order=1, mode='nearest') for e in (-0.6, 0, 0.6)], axis=0)
        f = np.abs(np.fft.rfft(v - v.mean())) ** 2; f[:4] = 0; k = int(f.argmax()); f0 = np.abs(np.fft.rfft(v - v.mean())) ** 2
        return bool(v.std() > 0.3 * max(v.mean(), 1) and k >= 5 and f0[max(0, k - 1):k + 2].sum() > 0.4 * f0.sum())

    def deu(s, z):
        """độ đều của mực dọc nét: nét liền ~1; nét đứt nhòe (ảnh quét) < 0,75"""
        import cv2; from scipy.ndimage import map_coordinates
        v = map_coordinates(cv2.dilate(s.d, np.ones((3, 3), np.uint8)).astype(float), [-z.imag, z.real], order=1); return float(np.percentile(v, 12) / max(np.percentile(v, 88), 1))

    def mau(s, z):
        x = np.clip(np.round(z.real).astype(int), 0, s.W - 1); y = np.clip(np.round(-z.imag).astype(int), 0, s.H - 1); P = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): P.append(s.im[np.clip(y + dy, 0, s.H - 1), np.clip(x + dx, 0, s.W - 1)])
        P = np.array(P).astype(int); i = P.min(axis=2).argmin(axis=0); q = P[i, np.arange(P.shape[1])]; q = q[q.min(axis=1) < 200]
        if len(q) < 3: return None
        q = np.median(q, axis=0); return tuple(int(c) for c in q)


def ten_mau(rgb):
    """màu đo -> None (đen/xám) | 'RRGGBB' (khử nhòe: kéo về đậm nhất cùng sắc)"""
    if rgb is None: return None
    a = np.array(rgb, float); s = a.max() - a.min()
    if s < 38 or s < 0.22 * (255 - a.min()): return None
    k = (255 - a.min()) / 255.0
    if k < 0.75: a = 255 - (255 - a) / max(k, 0.2) * 0.8                # nét mảnh bị nhòe trắng
    a = np.clip(np.round(a / 17) * 17, 0, 255).astype(int); return '%02X%02X%02X' % tuple(a)


# ---------------------------------------------------------------- nét vẽ của hình
def doan(ds): return [(a, b) for t in ds or [] for p in [tach(str(t))] for a, b in zip(p, p[1:])]


def cung_cua(t, D):
    """'(O) AB qua C [dut]' -> (tâm, r, góc đầu, góc cuối, đứt)"""
    ar = re.findall(r'\([^)]*\)|\S+', t); o, r = D.tr(ar[0]); a, b = D.ps(ar[1], 2)
    if 'qua' not in ar: raise Loi(f'cung "{t}": thiếu `qua <điểm>` hoặc `qua x y`')
    i = ar.index('qua'); q = D.p(ar[i + 1]) if ar[i + 1] in D.P else complex(so(ar[i + 1]), -so(ar[i + 2]))
    g = lambda z: math.atan2((z - o).imag, (z - o).real); g0, g1, gq = g(a), g(b), g(q)
    if (gq - g0) % (2 * math.pi) > (g1 - g0) % (2 * math.pi): g0, g1 = g1, g0
    return o, r, g0, g0 + (g1 - g0) % (2 * math.pi), 'dut' in ar


def para(V, A, B, t):
    """điểm tham số t của parabol đỉnh V qua A (t=-1), B (t=1); trục = đường nối V với trung điểm AB"""
    return V + t * (B - A) / 2 + t * t * ((A + B) / 2 - V)


def khoi_net(v, D):
    """khối tròn -> nét: ('k', tên, (z1, z2), đứt) | ('e', tên, (o, a, b, t0, t1), đứt) | ('c', …). Nhìn từ trên xuống; trục nằm ngang: thấy mặt phải"""
    N, V = [], {}; PI = math.pi
    def them(o, a_, len_, kieu, trong):                                 # vành: gom các khối cùng dùng
        o, a, b, r = D.vanh(o, a_); k = next((x for x in V if abs(x[0] - o) < 1e-6 * r and abs(x[1] - r) < 1e-6 * r), None)
        if k is None: k = (o, r); V[k] = [a, b, [], True]
        if kieu: V[k][2].append((len_, kieu))
        V[k][3] = V[k][3] and trong; return a, b, r
    phia = lambda w, b: dot(w, b) > 0
    for t in v.get('khoi') or []:
        ar = str(t).split(); lo = ar[0]; tr = 'trong' in ar; tron = 'tron' in ar; huong = next((x for x in ar if x in ('tren', 'duoi')), None); q = [D.p(x) for x in ar[1:] if x not in ('trong', 'tron', 'tren', 'duoi')]
        can = {'tru': 3, 'non': 3, 'non_cut': 4, 'cau': 2, 'nua_cau': 2, 'vanh': 2}.get(lo)
        if can is None or len(q) != can: raise Loi(f'khoi "{t}": sai cú pháp (tru O I A | non O S A | non_cut O I A B | cau O A | nua_cau O A tren | vanh O A)')
        if lo in ('tru', 'non_cut'):
            O, I, A = q[:3]; a, b, r = them(O, A, I - O, None, tr); r2 = r if lo == 'tru' else abs(q[3] - I)
            if abs(dot(I - O, a)) > 0.03 * abs(I - O) * r: raise Loi(f'khoi "{t}": trục phải vuông góc bán kính (dựng tâm kia trên đường vuông góc với OA)')
            them(I, I + a / r * r2, O - I, None, tr)
            for (o, w) in ((O, I - O), (I, O - I)): V[next(k for k in V if abs(k[0] - o) < 1e-6 * r and abs(k[1] - (r if o is O else r2)) < 1e-6 * r)][2].append((w, 0.0))
            for g in (-1, 1): N.append(('k', f'đường sinh {t}', (O + g * a, I + g * a / r * r2), tr))
        elif lo == 'non':
            O, S, A = q; a, b, r = them(O, A, S - O, None, tr); h = abs(S - O); t0 = math.asin(min(0.98, abs(b) / h)); V[next(k for k in V if abs(k[0] - O) < 1e-6 * r and abs(k[1] - r) < 1e-6 * r)][2].append((S - O, t0))
            sg = 1 if phia(S - O, b) else -1
            for g in (t0, PI - t0): N.append(('k', f'đường sinh {t}', (O + a * math.cos(g) + sg * b * math.sin(g), S), tr))
        elif lo == 'cau':
            O, A = q; r = abs(A - O); N.append(('c', f'bóng {t}', (O, r, 0, 2 * PI), tr))
            if not tron: a, b, r = them(O, A, 0, None, tr); V[next(k for k in V if abs(k[0] - O) < 1e-6 * r and abs(k[1] - r) < 1e-6 * r)][2].append((b, 0.0))
        elif lo == 'nua_cau':
            O, A = q; a, b, r = them(O, A, 0, None, tr); g = math.atan2(a.imag, a.real); w = b if huong != 'duoi' else -b; g0 = g if huong != 'duoi' else g + PI
            V[next(k for k in V if abs(k[0] - O) < 1e-6 * r and abs(k[1] - r) < 1e-6 * r)][2].append((w, 0.0)); N.append(('c', f'cung {t}', (O, r, g0, g0 + PI), tr))
        else: them(q[0], q[1], 0, None, tr)
    ds = list(V.items())
    for (o, r), (a, b, kh, tr) in ds:
        tr = tr and bool(kh); sau = [t0 for w, t0 in kh if phia(w, b)]; ten = f'vành {next((t for t, z in D.P.items() if abs(z - o) < 1e-6 * r), "?")}'
        if tr: N.append(('e', ten, (o, a, b, 0, 2 * PI), True)); continue
        if not sau: N.append(('e', ten, (o, a, b, 0, 2 * PI), False)); continue
        nho = [k[1] for k, x in ds if abs(k[0] - o) < 1e-6 * r and k[1] < r * 0.999 and any(phia(w, b) for w, _ in x[2])]
        t0 = min(sau); N.append(('e', ten + ' (trước)', (o, a, b, PI - t0, 2 * PI + t0), False)); N.append(('e', ten + ' (sau)', (o, a, b, t0, PI - t0), True))
    for i, n in enumerate(N):                                           # vành bị khối nhỏ hơn đặt lên trên che một phần
        if n[0] != 'e' or n[3] or abs(n[2][4] - n[2][3]) < 6.2: continue
        o, a, b = n[2][:3]; r = abs(a); nho = [k[1] for k, x in ds if abs(k[0] - o) < 1e-6 * r and k[1] < r * 0.999 and any(phia(w, b) for w, _ in x[2])]
        if nho: t0 = math.acos(max(nho) / r); N[i] = ('e', n[1], (o, a, b, PI - t0, 2 * PI + t0), False); N.append(('e', n[1] + ' (sau)', (o, a, b, t0, PI - t0), True))
    return N


def cac_net(v, D):
    """[(kiểu 'd'|'c', tên, dữ liệu, đứt)]"""
    N = [('d', f'{a}-{b}', (D.p(a), D.p(b)), k) for ds, k in ((v.get('net'), False), (v.get('dut'), True)) for a, b in doan(ds)]
    cung = v.get('cung') or []; co = {re.match(r'\s*\(([^)]*)\)', c).group(1) for c in cung if re.match(r'\s*\(', c) and 'dam' not in c.split()}; an = {str(x).strip('() ') for x in v.get('an_tron') or []} | co; dt = {str(x).strip('() ') for x in v.get('dut_tron') or []}
    N += [('c', f'({k})', (*c, 0, 2 * math.pi), k in dt) for k, c in D.C.items() if k not in an]
    N += [('c', f'cung {c}', cung_cua(c, D)[:4], cung_cua(c, D)[4]) for c in cung]
    for t in v.get('elip') or []:                                       # elip rời: "O A 0.3 [dut]"
        ar = str(t).split()
        if ar[0] == 'noi_tiep':                                          # [24c] elip nội tiếp mặt ABCD: đổi hai bán kính liên hợp -> hai trục
            o, u, w = D.elip_nt(ar[1]); g = math.atan2(2 * dot(u, w), abs(u) ** 2 - abs(w) ** 2) / 2; a, b = u * math.cos(g) + w * math.sin(g), w * math.cos(g) - u * math.sin(g)
            if cr(a, b) < 0: b = -b
            N.append(('e', f'elip {t}', (o, a, b, 0, 2 * math.pi), 'dut' in ar)); continue
        if 'khuat' in ar:                                                # [24e] nửa phía sau (phía trên) nét đứt
            o, a = D.p(ar[0]), D.p(ar[1]) - D.p(ar[0]); b = a * 1j * so(ar[2]); N += [('e', f'elip {t} (trước)', (o, a, b, math.pi, 2 * math.pi), False), ('e', f'elip {t} (sau)', (o, a, b, 0, math.pi), True)]; continue
        if len(ar) < 3: raise Loi(f'elip "{t}": dạng đúng "O A 0.3" (tâm O, mút trục A, trục kia = 0.3·OA), thêm `dut` nếu nét đứt')
        o, a = D.p(ar[0]), D.p(ar[1]) - D.p(ar[0]); N.append(('e', f'elip {t}', (o, a, a * 1j * so(ar[2]), 0, 2 * math.pi), 'dut' in ar))
    for t in v.get('parabol') or []:                                    # "V A B [dut]"
        ar = str(t).split()
        if len(ar) < 3: raise Loi(f'parabol "{t}": dạng đúng "V A B" (đỉnh V, hai mút A B đối xứng qua trục)')
        z = [D.p(x) for x in ar[:3]]
        if abs(dot((z[1] + z[2]) / 2 - z[0], z[2] - z[1])) > 2e-3 * abs(z[2] - z[1]) * abs((z[1] + z[2]) / 2 - z[0]): raise Loi(f'parabol "{t}": A, B phải đối xứng nhau qua trục đi qua đỉnh V (dựng B = doi_xung A <trục>)')
        N.append(('b', f'parabol {t}', tuple(z), 'dut' in ar))
    for t in v.get('mui_ten') or []:
        m = re.fullmatch(r'\s*(\S+?)\s*(<?->)\s*(\S+)\s*', str(t))
        if not m: raise Loi(f'mui_ten "{t}": dạng đúng "A->B" hoặc "A<->B"')
        N.append(('m', m.group(1) + m.group(2) + m.group(3), (D.p(m.group(1)), D.p(m.group(3))), False))
    return N + (khoi_net(v, D) if v.get('khoi') else [])


def mau_net(n, buoc=2.0, dau=0.0):
    if n[0] == 'b': V, A, B = n[2]; return para(V, A, B, np.linspace(-1, 1, max(24, int((abs(V - A) + abs(V - B)) / buoc))))
    if n[0] == 'e': o, a, b, g0, g1 = n[2]; t = np.linspace(g0, g1, max(24, int(abs(a) * abs(g1 - g0) / buoc))); return o + a * np.cos(t) + b * np.sin(t)
    if n[0] in 'dkm': a, b = n[2]; L = abs(b - a); t = np.linspace(dau, 1 - dau, max(8, int(L * (1 - 2 * dau) / buoc))); return a + (b - a) * t
    o, r, g0, g1 = n[2]; t = np.linspace(g0, g1, max(24, int(r * (g1 - g0) / buoc))); return o + r * np.exp(1j * t)


def do_meo(v, M):
    """ảnh gốc bị kéo giãn một chiều (đường tròn thành elip): dò hệ số dọc/ngang -> số | None"""
    from scipy.optimize import least_squares
    phu = lambda D: float(np.mean([M.phu(mau_net(n)).mean() for n in cac_net(v, D)]))
    D = Dung(v['dung']); v0 = {k: x for k, x in v.items() if k != 'rang_buoc'}
    try: nan(D, v0, M)
    except Loi: return None
    a = phu(D)
    if a > 0.99 or not (D.C or v.get('goc_vuong')): return None
    if v.get('goc_sai'): a = max(a, 0.92)                              # gốc trái đề: chỉ tin là méo khi khử giãn xong khớp gần hết
    D.chay(); n = len(D.th); tot = (max(min(a + 0.03, (1 + a) / 2), 0.9) if D.C else max(a + 0.1, 0.95), None)   # không có đường tròn: chỉ tin khi khử giãn xong khớp ≥ 95%
    def f(t, tran, wm):
        M.sy = min(max(t[n], 0.7), 1.4)
        try: D.chay(t[:n]); N = cac_net(v, D)
        except Loi: return np.full(m_ + 2 * len(moc) + 1, 1e3)
        r_ = [np.minimum(M.do((lambda z_: z_[np.linspace(0, len(z_) - 1, 40).astype(int)])(mau_net(k)) if k[0] in 'be' else k[2][0] + (k[2][1] - k[2][0]) * np.linspace(0, 1, 40) if k[0] in 'dkm' else k[2][0] + k[2][1] * np.exp(1j * np.linspace(k[2][2], k[2][3], 40))), tran) for k in N]
        e = np.array([D.P[t_] for t_, _ in moc]) - np.array([z_ for _, z_ in moc]) if moc else np.zeros(0); e = e.real, np.array([D.P[t_].imag * M.sy - z_.imag for t_, z_ in moc])
        return np.concatenate(r_ + [wm * e[0], wm * e[1], [3 * (t[n] - 1)]])
    moc = list(D.moc); m_ = 40 * len(cac_net(v, D))
    for s0 in (1.0, 0.88, 1.13):
        th = np.append(np.array(D.th, float), s0)
        try:
            for tran, wm in ((30, 0.15), (10, 0.05), (4, 0.01)): th = least_squares(f, th, args=(tran, wm), diff_step=1e-4, x_scale='jac', max_nfev=30).x
            M.sy = min(max(th[n], 0.7), 1.4); D.chay(th[:n]); b = phu(D)
        except (Loi, ValueError): b = 0
        if b > tot[0] and abs(th[n] - 1) > 0.012: tot = (b, float(M.sy))
        M.sy = 1.0; D.chay()
        if tot[1] and tot[0] > 0.97: break
    return tot[1]


def gian_khai(v, sy):
    """đổi mọi y khai (px ảnh gốc) sang ảnh đã khử giãn"""
    g = lambda m: f'{m.group(1)} {m.group(2)} {float(m.group(3)) / sy:.2f}'
    v['dung'] = [re.sub(r'((?:tu_do|dat|gan|tren\s+(?:\([^)]*\)|\S+)|vanh\s+\S+\s+\S+))\s+(-?[\d.]+)\s+(-?[\d.]+)', g, str(d)) for d in v['dung']]
    v['cung'] = [re.sub(r'(qua)\s+(-?[\d.]+)\s+(-?[\d.]+)', g, str(c)) for c in v.get('cung') or []]
    if v.get('chu'): v['chu'] = [[t, x, float(y) / sy] for t, x, y in v['chu']]
    if v.get('kich_thuoc'): v['kich_thuoc'] = [[a, b, x, float(y) / sy] for a, b, x, y in v['kich_thuoc']]


def nan(D, v, M):
    """nắn tham số tự do: nét khai nằm trên mực gốc + ràng buộc đúng tuyệt đối -> đơn vị u"""
    from scipy.optimize import least_squares
    rb = [str(q) for q in v.get('rang_buoc') or []]; do = [q for q in rb if co_do(q)]
    D.chay(); th = np.array(D.th, float); moc = [(t, z) for t, z in D.moc]; u0 = 1.0
    if do:
        a, b = do[0].split('=', 1); x, y = _bt(a, D, 1.0), _bt(b, D, 1.0); u0 = (x / y if re.search(rf'{HOA}{HOA}|R\(', a) else y / x)
    th = np.append(th, 1.0) if do else th; n = len(D.th)
    U = lambda t: u0 * (abs(t[-1]) + 1e-9 if do else 1.0)
    rbf = lambda D_, t: np.array([e for q in rb for e in lech(q, D_, U(t))])
    if not len(th): return 1.0
    ng_ = []                                                            # khối tròn: bán kính khai nằm ngang (đứng) thì giữ ngang (đứng) khi nắn
    for t in v.get('khoi') or []:
        q_ = [x for x in str(t).split()[1:] if x in D.P]
        if len(q_) >= 2:
            a_, o_ = (q_[2] if str(t).split()[0] in ('tru', 'non', 'non_cut') and len(q_) > 2 else q_[1]), q_[0]; w_ = D.P[a_] - D.P[o_]
            if abs(w_) > 1e-6 and min(abs(w_.real), abs(w_.imag)) < 0.025 * abs(w_): ng_.append((o_, a_, abs(w_.imag) < abs(w_.real)))
    gian_ = lambda: np.array([200 * ((D.P[a] - D.P[o]).imag if h else (D.P[a] - D.P[o]).real) / max(abs(D.P[a] - D.P[o]), 1e-6) for o, a, h in ng_])
    BIG = None; L0 = {}
    def f(t, tran, wm, wr):
        nonlocal BIG
        try: D.chay(t[:n]); N = cac_net(v, D)
        except Loi:
            if BIG is None: raise
            return BIG
        r = []
        for k in N:
            if k[0] == 'm': continue                                    # mũi tên chú thích: giữ chỗ khai, không để nét gần đó hút
            m = 40 if k[0] in 'dkm' else 90
            if k[0] == 'e': o, a_, b_, g0, g1 = k[2]; tt = np.linspace(g0, g1, m); z = o + a_ * np.cos(tt) + b_ * np.sin(tt); L = abs(a_) * abs(g1 - g0) * 0.7
            elif k[0] == 'b': z = para(*k[2], np.linspace(-1, 1, m)); L = abs(k[2][0] - k[2][1]) + abs(k[2][0] - k[2][2])
            elif k[0] in 'dkm': z = k[2][0] + (k[2][1] - k[2][0]) * np.linspace(0, 1, m); L = abs(k[2][1] - k[2][0])
            else: o, R, g0, g1 = k[2]; z = o + R * np.exp(1j * np.linspace(g0, g1, m)); L = R * (g1 - g0)
            L = L0.setdefault(k[1], L)                                 # trọng số theo độ dài LÚC ĐẦU: hình không "co sụp" để giảm sai số
            r.append(np.minimum(M.do(z), tran) * math.sqrt(L / m / 100))
        r.append(np.array([wm * abs(D.P[t_] - z_) for t_, z_ in moc])); r.append(wr * rbf(D, t)); r.append(gian_())
        out = np.concatenate(r)
        if BIG is not None and out.shape != BIG.shape: out = np.concatenate([out, np.zeros(max(0, len(BIG) - len(out)))])[:len(BIG)]   # số nét đổi khi vành trùng/không trùng nhau
        BIG = np.full(out.shape, 1e3) if BIG is None or BIG.shape != out.shape else BIG; return out
    gs = 6 if v.get('goc_sai') else 1                                   # gốc trái đề: giữ điểm gần chỗ khai, không bị nét sai của gốc kéo méo
    for tran, wm in ((40, 0.15 * gs), (15, 0.06 * gs), (6, 0.02 * gs), (3, 0.005 * gs)):
        th = least_squares(f, th, args=(tran, wm, 400.0), diff_step=1e-4, x_scale='jac', max_nfev=40).x
    if rb:                                                              # chiếu về đúng ràng buộc tuyệt đối (Gauss–Newton chuẩn nhỏ nhất)
        for _ in range(40):
            D.chay(th[:n]); r = rbf(D, th)
            if np.abs(r).max() < 1e-11: break
            J = np.zeros((len(r), len(th)))
            for i in range(len(th)): h = 1e-6 * max(1, abs(th[i])); t2 = th.copy(); t2[i] += h; D.chay(t2[:n]); J[:, i] = (rbf(D, t2) - r) / h
            th = th - np.linalg.lstsq(J, r, rcond=1e-10)[0]
        D.chay(th[:n]); r = rbf(D, th)
        if np.abs(r).max() > 1e-6: raise Loi('rang_buoc mâu thuẫn nhau hoặc điểm không còn tự do để thỏa: ' + '; '.join(q for q in rb if max(map(abs, lech(q, D, U(th)))) > 1e-6))
    D.chay(th[:n]); D.th = list(th[:n]); return U(th)


# ---------------------------------------------------------------- so với gốc
def khe_deu(p):
    """khe hở ĐỀU như nét đứt (không phải nét lệch mực: ít khe, dài)"""
    d = np.diff(np.concatenate([[1], p.astype(int), [1]])); a, b = np.nonzero(d < 0)[0], np.nonzero(d > 0)[0]; k = (b - a)[:len(a)]
    return len(k) >= 5 and k.max() <= max(0.12 * len(p), 6) and k.max() <= 5 * np.median(k)


def so_goc(v, D, M, N, bq):
    """-> (chặn, qa, mực lạ)"""
    import cv2
    ch, qa = [], []; co = set(); P = {k: z for k, z in D.P.items()}
    mk = np.zeros((M.H, M.W), np.uint8); day = int(round(M.wto)) + 5
    pt = lambda z: (int(round(z.real)), int(round(-z.imag)))
    def ke(z): cv2.polylines(mk, [np.array([pt(q) for q in z], np.int32)], False, 1, day)
    bien = None
    if v.get('to'):                                                     # hình tô màu: mép miền tô cũng là "nét" của gốc
        g_ = cv2.GaussianBlur(M.im, (3, 3), 0).astype(np.int16); bien = np.zeros((M.H, M.W), np.uint8); bien[:, 1:-1] |= (np.abs(g_[:, 2:] - g_[:, :-2]).max(2) > 22); bien[1:-1] |= (np.abs(g_[2:] - g_[:-2]).max(2) > 22); bien = cv2.dilate(bien, np.ones((3, 3), np.uint8))
    for n in N:
        z = mau_net(n, 1.0, 0.04 if n[0] in 'dkm' else 0); p = M.phu(z)
        if bien is not None: p = p | (bien[np.clip(np.round(-z.imag).astype(int), 0, M.H - 1), np.clip(np.round(z.real).astype(int), 0, M.W - 1)] > 0)
        ti = p.mean(); ke(mau_net(n))
        if n[1] in bq: continue
        gap = int(((~p[1:]) & p[:-1]).sum()); dai = len(z)
        if ti < 0.45 and not (n[3] and ti > 0.3) and n[0] != 'm' and (M.sac(z, 1) or M.noi_sac(z)): ti = 0.5; p = np.ones(len(z), bool); gap = 0          # nét màu nhạt: có sắc dọc nét
        hut = 0
        if n[0] in 'cd' and not n[3] and n[1][:4] != 'bóng' and len(z) > 30:                        # đoạn/cung LIÊN TỤC dài không nằm trên mực
            q_ = np.concatenate([[0], (~p).astype(int), [0]]); e_ = np.diff(q_); a_, b_ = np.nonzero(e_ > 0)[0], np.nonzero(e_ < 0)[0]; hut = (b_ - a_).max() / len(z) if len(a_) else 0
        if (ti < 0.45 and not (n[3] and ti > 0.3)) or hut > (0.17 if n[0] == 'c' else 0.45): (qa if n[0] in 'mke' else ch).append(f'nét {n[1]} khai nhưng gốc không có ({"một đoạn dài " + format(hut, ".0%") + " không có mực" if ti >= 0.45 else f"chỉ {ti:.0%} trên mực gốc"})')
        elif n[0] in 'ke' or n[1][:4] in ('bóng', 'cung') and v.get('khoi'):          # khối tròn: nét khuất do MÁY tính, khác gốc chỉ ghi QA
            if (n[3] and ti > 0.97 and dai > 40 and M.deu(z) > 0.78 and not M.nhip(z)) or (not n[3] and 0.45 <= ti < 0.85 and gap >= 6): qa.append(f'{n[1]}: gốc vẽ {"liền" if n[3] else "đứt"}, máy vẽ {"đứt" if n[3] else "liền"} (nét khuất tính theo khối)')
        elif not n[3] and 0.45 <= ti < 0.88 and gap >= 5 and gap >= dai / 60 and khe_deu(p) and M.deu(z) < 0.55: (qa if v.get('to') else ch).append(f'nét {n[1]}: gốc vẽ ĐỨT -> chuyển sang ' + ('`dut_tron`' if n[0] == 'c' and n[1][0] == '(' else 'thêm `dut` cuối dòng cung' if n[0] == 'c' else '`dut`'))
        elif n[3] and ti > 0.97 and dai > 40 and M.deu(z) > 0.78 and not M.nhip(z): (ch if M.cheo > 500 and dai > 80 else qa).append(f'nét {n[1]}: gốc vẽ LIỀN -> chuyển sang `net`')
        elif not n[3] and ti >= 0.88 and M.nhip(z): qa.append(f'nét {n[1]}: gốc có vẻ vẽ ĐỨT (đậm nhạt đều theo nhịp) — nhìn lại gốc, đúng thì chuyển sang `dut`')
    ta = M.muc & (mk == 0)
    ten = list(P); lm = M.w * 0.6 + 1.2
    dt2 = cv2.distanceTransform((~ta).astype(np.uint8), cv2.DIST_L2, 5) if ta.any() else np.full((M.H, M.W), 99.0)
    from scipy.ndimage import map_coordinates
    thieu = []
    for i, a in enumerate(ten):
        for b in ten[:i]:
            L = abs(P[a] - P[b])
            if L < 0.06 * M.cheo or f'{a}-{b}' in bq or f'{b}-{a}' in bq: continue
            z = P[a] + (P[b] - P[a]) * np.linspace(0.08, 0.92, max(12, int(L)))
            t2 = (map_coordinates(dt2, [-z.imag, z.real], order=1, mode='constant', cval=99) <= lm).mean(); t1 = M.phu(z).mean()
            ph = M.phu(z); gap = int(((~ph[1:]) & ph[:-1]).sum()); phu_ = a[0] == '_' or b[0] == '_'
            if v.get('to') and t1 < 0.93 and a[0] != '_' and b[0] != '_' and t2 >= 0.5 and t1 >= 0.55: qa.append(f'có thể gốc có nét {b}-{a} chưa khai (hình tô màu, phủ {t1:.0%}) — nhìn lại gốc')
            if (v.get('to') and t1 < 0.93) or (a[0] == '_' and b[0] == '_' and len(ten) > 30): continue
            if t2 >= 0.4 and (t1 >= (0.9 if phu_ else 0.8) or (t1 >= 0.5 and gap >= 5 and gap >= len(z) / 60 and not phu_)): thieu.append((t1 * L, a, b, t1))
    thieu.sort(reverse=True)
    for _, a, b, t in thieu:                                            # bỏ đoạn con của đoạn đã báo
        if any(abs(cr(P[a] - P[c], P[e] - P[c])) + abs(cr(P[b] - P[c], P[e] - P[c])) < 3 * abs(P[e] - P[c]) * 2 for c, e in co): continue
        co.add((a, b)); ch.append(f'gốc CÓ nét {b}-{a} chưa khai (phủ {t:.0%}{", nét đứt" if t < 0.85 else ""})'); ke(np.array([P[a], P[b]]))
    return ch, qa, M.muc & (mk == 0)


def cum(ta, w, H, W):
    """cụm mực lạ -> [(tâm z, rộng, cao, số px)]"""
    import cv2
    m = cv2.dilate(ta.astype(np.uint8), np.ones((3, 3), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    ds = []
    for i in range(1, n):
        x, y, a, b, k = st[i]
        if k >= 14 and max(a, b) >= 5: ds.append((complex(x + a / 2, -(y + b / 2)), a, b, int(k)))
    return ds


def _sac(a, b):
    """khác sắc (độ) giữa hai màu HEX"""
    import colorsys
    h = [colorsys.rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)))[0] * 360 for c in (a, b)]; d = abs(h[0] - h[1]) % 360; return min(d, 360 - d)


def _nghieng(v, D, N, D0=None):
    """góc xoay (radian) đưa cạnh dài nhất mà gốc vẽ ngang/đứng về đúng ngang/đứng; 0 = không cần"""
    moc = dict(D0.P if D0 else D.moc); tot = (0, 0)
    for n in N:
        if n[0] != 'd': continue
        a, b = n[2]; g = math.atan2((b - a).imag, (b - a).real); l = (g + math.pi / 4) % (math.pi / 2) - math.pi / 4; t = n[1].split('-'); m = 0.026
        if all(x in moc for x in t) and (v.get('rang_buoc') or D0):
            for mo in (moc, dict(D.moc)):
                if not all(x in mo for x in t): continue
                k = mo[t[1]] - mo[t[0]]; h = (math.atan2(k.imag, k.real) + math.pi / 4) % (math.pi / 2) - math.pi / 4; m = 0.6 if abs(h) < 0.02 else m
        if abs(l) < m and abs(b - a) > tot[0]: tot = (abs(b - a), l)
    return tot[1] if abs(tot[1]) > 1e-4 else 0


# ---------------------------------------------------------------- dựng hình ra TikZ
HUONG = {'tren': 90, 'duoi': -90, 'trai': 180, 'phai': 0, 'tren_phai': 45, 'tren_trai': 135, 'duoi_phai': -45, 'duoi_trai': -135}


def rong_chu(t, co):
    t = re.sub(r'\\(?:hat|widehat|vec|text|mathrm|overline)\b', '', t); t = re.sub(r'\\[a-zA-Z]+', 'x', t); n = len(re.sub(r"[{}$^_'\\ ]", '', t)) + 0.4 * t.count("'") + 0.3 * t.count(' ') + 0.9 * len(re.findall(r'[=+]', t))
    return max(0.62, 0.62 * n) * co


def ke_thua(v, plan, f=None, anh=None, sau=0):
    """khai báo của hình cha + phần thêm; x y của cha đổi sang ảnh của hình này (từng tầng một)"""
    k = v.get('ke_thua')
    if not k: return v
    if k not in plan or sau > 6: raise Loi(f'ke_thua: {k} không có trong dung.yaml (hoặc vòng lặp)')
    g = ke_thua(copy.deepcopy(plan[k]), plan, k, anh, sau + 1)
    if anh: khop_ke_thua(g, anh(f), anh(k))
    ra = {x: y for x, y in g.items() if x not in ('ke_thua', 'qa_da_bao', 'goc_sai', 'bo_qua', 'tu_kho', 'gan_trung')}
    ten = lambda d: re.sub(r'\s', '', str(d).split('=')[0])
    for x, y in v.items():
        if x in ('ke_thua', 'bo_net', 'bo_diem'): continue
        if x == 'dung': moi = {ten(d): d for d in y or []}; cu = [moi.pop(ten(d), d) for d in ra.get('dung', [])]; ra['dung'] = cu + list(moi.values())
        elif x in ('chu', 'cham'): ra[x] = y
        elif isinstance(y, list) and isinstance(ra.get(x), list): ra[x] = ra[x] + [e for e in y if e not in ra[x]]
        elif isinstance(y, dict) and isinstance(ra.get(x), dict): ra[x] = {**ra[x], **y}
        else: ra[x] = y
    bo = {frozenset(e) for e in doan(v.get('bo_net'))}; bd = {str(x) for x in v.get('bo_diem') or []}
    for x in ('net', 'dut'): ra[x] = [f'{a}-{b}' for a, b in doan(ra.get(x)) if frozenset((a, b)) not in bo and not {a, b} & bd]
    ra['dung'] = xep([d for d in ra['dung'] if ten(d) not in bd])
    ra['goc_vuong'] = [e for e in ra.get('goc_vuong') or [] if not set(tach(str(e))) & bd]
    ra['kiem'] = [e for e in ra.get('kiem') or [] if not any(re.search(rf"{re.escape(b)}(?![\d'])", str(e)) for b in bd)]
    return ra


def xep(ds):
    """sắp dòng dựng theo phụ thuộc (dòng thay thế có thể dùng điểm dựng sau nó); không xếp được thì giữ nguyên"""
    trai = lambda d: [t.strip('() ') for t in re.findall(r'\([^)]*\)|[^\s,]+', str(d).split('=')[0])]; co = {t for d in ds for t in trai(d)}
    def can(d):
        ra = set()
        for t in re.findall(r'\([^)]*\)|[^\s,()]+', str(d).split('=', 1)[1])[1:]:
            t = t.strip('() ')
            if t in co: ra.add(t); continue
            try: ra |= set(tach(t)) & co
            except Loi: pass
        return ra - set(trai(d))
    con, xong, kq = list(ds), set(), []
    while con:
        i = next((i for i, d in enumerate(con) if can(d) <= xong), None)
        if i is None: return ds
        d = con.pop(i); kq.append(d); xong |= set(trai(d))
    return kq


def khop_ke_thua(g, im_moi, im_cu):
    """x y đo trên ảnh cha -> ảnh con: thử vài phép co giãn đều + tịnh tiến, lấy phép làm nét của cha phủ mực con nhiều nhất"""
    M, A = Muc(im_moi), Muc(im_cu)
    if M.im.shape == A.im.shape and (M.im == A.im).all(): return
    k = lambda m: (np.nonzero(m.muc.any(0))[0][[0, -1]], np.nonzero(m.muc.any(1))[0][[0, -1]]); (x0, x1), (y0, y1) = k(A); (u0, u1), (w0, w1) = k(M)
    try: D = Dung(g['dung'], g.get('khoi'), g.get('det')); nan(D, {t: x for t, x in g.items() if t != 'rang_buoc'}, A); N = cac_net(g, D)
    except Loi: N = []
    Z = np.concatenate([mau_net(n, 4) for n in N]) if N else None; ung = [(1.0, 0.0, 0.0)]
    tron = [(o, r_) for o, r_ in D.C.values()][:1] if N else []
    for s_ in {(u1 - u0) / max(x1 - x0, 1), (w1 - w0) / max(y1 - y0, 1), 1.0}:
        ung += [(s_, a, b) for a in (u0 - x0 * s_, u1 - x1 * s_) for b in (w0 - y0 * s_, w1 - y1 * s_)]
    if Z is not None:                                                   # tinh chỉnh quanh từng ứng viên bằng lưới thưa
        diem = lambda c: float(np.minimum(M.do(Z * c[0] + complex(c[1], -c[2])), 12).mean()); tot = min(ung, key=diem)
        for b in (24, 12, 6, 3, 1.5):
            for _ in range(3): tot = min([tot] + [(tot[0] * h, tot[1] + (1 - h) * tot[0] * Z.real.mean() + i * b, tot[2] + (1 - h) * tot[0] * -Z.imag.mean() + j * b) for h in (1 - b / 200, 1, 1 + b / 200) for i in (-1, 0, 1) for j in (-1, 0, 1)], key=diem)
    else: s_ = min((u1 - u0) / max(x1 - x0, 1), (w1 - w0) / max(y1 - y0, 1)); tot = (s_, u0 - x0 * s_, w0 - y0 * s_)
    s_, a, b = tot
    def f(m): return f'{m.group(1)} {float(m.group(2)) * s_ + a:.1f} {float(m.group(3)) * s_ + b:.1f}' + (f' {float(m.group(4)) * s_:.1f}' if m.group(4) else '')
    mau = r"((?:tu_do|dat|gan|qua|tren\s+(?:\([^)]*\)|\S+)|vanh\s+\S+\s+\S+))\s+(-?[\d.]+)\s+(-?[\d.]+)(?:\s+([\d.]+))?"
    g['dung'] = [re.sub(mau, f, str(d)) for d in g['dung']]; g['cung'] = [re.sub(mau, f, str(d)) for d in g.get('cung') or []]
    if g.get('chu'): g['chu'] = [[t, float(x) * s_ + a, float(y) * s_ + b] for t, x, y in g['chu']]


def ve(DG, pkg, f, v, kt, de):
    import cfg_yaml, os
    try: return _ve(DG, pkg, f, v, kt, de, cfg_yaml.doc(pathlib.Path(os.environ['MATHDB_CFG']) / 'dung.yaml') if v.get('ke_thua') else {})
    except Loi as e: DG.die(f'{f}: phang — {e}')


def _ve(DG, pkg, f, v, kt, de, plan):
    import cv2
    im = DG.anh(DG.goc_png(pkg, f)); M = Muc(im); v = ke_thua(v, plan, f, lambda k_: DG.anh(DG.goc_png(pkg, k_)))
    la = set(v) - {'mau_hinh', 'dung', 'net', 'dut', 'goc_vuong', 'kiem', 'rang_buoc', 'an_tron', 'dut_tron', 'cung', 'goc', 'bang', 'to', 'nhan', 'nhan_canh', 'cham', 'mui_ten', 'parabol', 'vat', 'chu', 'mau', 'bo_qua', 'qa_da_bao', 'goc_sai', 'phong', 'huong_nhan', 'co_chu', 'khoi', 'kich_thuoc', 'to_goc_vuong', 'cham_rong', 'cham_them', 'mau_net', 'elip', 'det', '_sy', '_meo'}
    if la: raise Loi(f'khóa lạ: {", ".join(sorted(la))} (cú pháp: đầu tools/phang.py)')
    for t in v.get('huong_nhan') or {}:
        h_ = v['huong_nhan'][t]
        if isinstance(h_, str) and re.sub(r'[\s-]+', '_', h_.strip()) not in HUONG: raise Loi(f'huong_nhan {t}: "{h_}" — chỉ nhận {" | ".join(HUONG)} hoặc số độ')
    if v.get('_sy'): im = cv2.resize(im, (M.W, max(8, round(M.H / v['_sy']))), interpolation=cv2.INTER_AREA); M = Muc(im)
    elif not v.get('khoi'):
        sy = do_meo(v, M)
        if sy:
            v = copy.deepcopy(v); v['_sy'] = sy; im = cv2.resize(im, (M.W, max(8, round(M.H / sy))), interpolation=cv2.INTER_AREA if sy > 1 else cv2.INTER_CUBIC); sy = M.H / im.shape[0]; gian_khai(v, sy); M = Muc(im)
            meo_ = (f'ảnh gốc bị kéo giãn {"dọc" if sy > 1 else "ngang"} {abs(max(sy, 1 / sy) - 1):.0%} (đường tròn thành elip) -> đã khử giãn, vẽ đường tròn thật'); v['_meo'] = meo_
    D = Dung(v.get('dung') or [], v.get('khoi'), v.get('det')); D0 = None
    if v.get('goc_sai'):
        try: v0 = {k: x for k, x in v.items() if k != 'rang_buoc'}; D0 = Dung(v['dung'], v.get('khoi'), v.get('det')); nan(D0, v0, M); N0 = cac_net(v, D0)   # hình GỐC vẽ (bỏ ràng buộc của đề): để lấy màu, phương ngang/đứng
        except Loi: D0 = None
    for q in v.get('rang_buoc') or []:
        D.chay()
        if not any(co_do(str(e)) for e in v['rang_buoc']) and co_don_vi(str(q), D): raise Loi(f'rang_buoc "{q}" có số đo độ dài nhưng chưa có đơn vị: cần ít nhất một dòng dạng "AB = 6"')
    u = nan(D, v, M); P = D.P; xa_ = [t for t, z in P.items() if not abs(z) < 40 * M.cheo]
    if xa_: raise Loi(f'KHÁC GỐC: điểm {", ".join(xa_[:4])} chạy ra xa vô hạn (hai đường gần song song / quan hệ mâu thuẫn) -> xem lại bước dựng, `rang_buoc`')
    bq = {str(k) for k in v.get('bo_qua') or {}}
    # 1. toán: ký hiệu + tính chất phải đúng
    sai = []; ds_q = [str(q) for q in (v.get('kiem') or []) + (v.get('rang_buoc') or [])]; do_ = any(co_do(str(q)) for q in v.get('rang_buoc') or [])
    for q in ds_q:
        if rong_nghia(q, D): raise Loi(f'quan hệ "{q}" luôn đúng với mọi hình — không kiểm được gì, thay bằng tính chất của ĐỀ')
        if not do_ and co_don_vi(q, D): raise Loi(f'"{q}" có số đo độ dài mà hình chưa có đơn vị: thêm số đo của đề vào rang_buoc (vd "AB = 6")')
    for q in v.get('kiem') or []:
        e = max(map(abs, lech(str(q), D, u)))
        if e > 2e-4: sai.append(f'"{q}" lệch {e:.2%}')
    for g in v.get('goc_vuong') or []:
        a, o, b = D.ps(str(g), 3); e = abs(dot(a - o, b - o)) / abs(a - o) / abs(b - o)
        if e > 2e-4: sai.append(f'góc vuông {g}: đang là {math.degrees(math.acos(max(-1, min(1, dot(a - o, b - o) / abs(a - o) / abs(b - o))))):.1f}°')
    bang_ = [(e['doan'], int(e.get('so', 0))) if isinstance(e, dict) else (e, 0) for e in v.get('bang') or []]
    for nh, _ in bang_:
        d = [abs(x - y) for x, y in (D.ps(str(t), 2) for t in nh)]
        if max(d) - min(d) > 2e-4 * max(d): sai.append(f'vạch bằng nhau {nh}: độ dài {", ".join(f"{x / u:.4g}" for x in d)}')
    if sai: raise Loi('HÌNH CHƯA ĐÚNG TOÁN: ' + '; '.join(sai) + '. Sửa bước dựng / thêm rang_buoc theo ĐỀ; tính chất chép nhầm -> sửa `kiem`')
    dk = (de.get(f) or (0, 0, ''))[2]
    if not v.get('kiem') and re.search(r'[Cc]hứng\s+minh', dk): DG.qa(f, 'chưa khai `kiem` dù đề có "chứng minh" — chưa thử tính chất nào')
    # 2. so với gốc
    N = cac_net(v, D); ch, qa, ta = so_goc(v, D, M, N, bq)
    if not N: raise Loi('hình không có nét nào (net/dut/đường tròn đều trống)')
    d_ = [abs(P[t] - z) for t, z in D.moc if t in P]
    if d_ and max(d_) > 0.12 * M.cheo: (qa if v.get('goc_sai') else ch).append('điểm tự do bị kéo xa chỗ khai (' + ', '.join(f'{t} {abs(P[t] - z):.0f}px' for t, z in D.moc if abs(P[t] - z) > 0.12 * M.cheo) + ') -> xem lại x y')
    # [xoay] hình nắn theo đề bị nghiêng: cạnh gốc vẽ nằm ngang/thẳng đứng -> xoay cả hình cho đúng ngang/đứng; vg(z) = chỗ tương ứng trên ảnh gốc
    xo = _nghieng(v, D, N, D0); c0 = np.mean(list(P.values())) if P else 0; vg = lambda z: (z - c0) * np.exp(1j * xo) + c0
    if D0 or v.get('khoi'):                                             # nắn hỏng: hai điểm khai cách xa nhau mà nay dính nhau
        D1 = Dung(v['dung'], v.get('khoi'), v.get('det')).chay(); tn = [t for t in P if not t.startswith('_') and t in D1.P]
        dinh = [f'{a}, {b}' for i, a in enumerate(tn) for b in tn[:i] if abs(P[a] - P[b]) < 0.012 * M.cheo and abs(D1.P[a] - D1.P[b]) > 0.05 * M.cheo]
        if dinh: raise Loi('HÌNH BỊ CO SỤP khi nắn: điểm ' + '; '.join(dinh[:4]) + ' dính nhau -> xem lại x y, hoặc đặt điểm đó bằng lệnh dựng (chia, trung_diem…)')
    # mực của ký hiệu đã khai
    mk = np.zeros((M.H, M.W), np.uint8); pt = lambda z: (int(round(z.real)), int(round(-z.imag)))
    for g in [str(x) for x in v.get('goc_vuong') or []] + [str(g if isinstance(g, str) else g['goc']).split()[0] for g in v.get('goc') or []]:
        a, o, b = D.ps(g, 3); r = min(0.09 * M.cheo, 0.6 * min(abs(a - o), abs(b - o)))
        cv2.fillPoly(mk, [np.array([pt(o), pt(o + r * (a - o) / abs(a - o)), pt(o + r * ((a - o) / abs(a - o) + (b - o) / abs(b - o))), pt(o + r * (b - o) / abs(b - o))], np.int32)], 1)
    for z in P.values(): cv2.circle(mk, pt(z), int(2 * M.w + 3), 1, -1)
    vat = []
    for e in v.get('vat') or []:                                        # [24e] vật minh họa (biểu tượng phẳng): [tên, chân giữa (điểm hoặc x, y), chiều cao px]
        if len(e) not in (3, 4) or e[0] not in VAT: raise Loi(f'vat {e}: dạng đúng [{" | ".join(VAT)}, A, cao] hoặc [tên, x, y, cao] (x y = giữa chân vật, cao theo px ảnh gốc)')
        z = P[e[1]] if len(e) == 3 and e[1] in P else complex(so(str(e[1])), -so(str(e[2]))) if len(e) == 4 else D.p(str(e[1])); h = so(str(e[-1]))
        if not 0 < h <= 0.4 * M.cheo: raise Loi(f'vat {e}: chiều cao phải > 0 và ≤ 40% đường chéo ảnh (vật chỉ là minh họa, không che nét của hình)')
        w = h * VAT[e[0]][0] / 2; vat.append((e[0], z, h))
        cv2.rectangle(mk, (int(z.real - 1.25 * w - 4), int(-z.imag - 1.06 * h - 4)), (int(z.real + 1.25 * w + 4), int(-z.imag + 2)), 1, -1)
    chu_goc = cum(ta & (mk == 0), M.w, M.H, M.W)
    Nn, Pn = N, dict(P); DG.CUOI = (Nn, Pn, M)                            # [25a] cho nhap.doi_chieu
    if xo:
        e = np.exp(-1j * xo); xx = lambda z: (z - c0) * e + c0
        for t in P: P[t] = xx(P[t])
        D.L = {t: (xx(a), b * e) for t, (a, b) in D.L.items()}; D.C = {t: (xx(o), r) for t, (o, r) in D.C.items()}; chu_goc = [(xx(c[0]), *c[1:]) for c in chu_goc]
        try: N = cac_net(v, D)                                          # cung `qua x y`: x y gần đúng, xoay ít không đổi phía
        except Loi: pass
        pt = lambda z: (int(round(vg(z).real)), int(round(-vg(z).imag)))
    # 3. cỡ in, kiểu
    ti_ = 1.0
    if D0 and N0:                                                       # hình đúng đề khác tỉ lệ gốc: phóng cho vừa khổ hình gốc
        h_ = lambda ns: (lambda z: (np.ptp(z.real) + 1, np.ptp(z.imag) + 1))(np.concatenate([mau_net(n, 4) for n in ns])); (a0, b0), (a1, b1) = h_(N0), h_(N); ti_ = float(np.clip(min(a0 / a1, b0 / b1), 0.6, 2.5))
    k = DG.khung_in(kt, f, M.W, M.H) * float(v.get('phong', 1)) * ti_; mau_goc = v.get('mau', 'goc') != 'den'; MAU = {}
    def mau(z):
        c = ten_mau(M.mau(vg(z))) if mau_goc else None
        if not c: return ''
        for e in cum_mau:                                               # gộp màu gần nhau về màu gặp nhiều nhất
            if _sac(c, e) < 26: c = e; break
        return MAU.setdefault(c, f'phm{chr(97 + len(MAU))}')
    dem_ = {}
    NM = N0 if D0 and len(N0) == len(N) else N; vm = (lambda z: z) if NM is not N else vg; from scipy.spatial import cKDTree
    PT_ = [vm(mau_net(n)) for n in NM]; mau_n = []
    for i, z in enumerate(PT_):
        ok = M.phu(z)
        if not mau_goc: mau_n.append(None); continue
        if ok.mean() < 0.5 or N[i][0] == 'm':                            # nét nhạt / mũi tên khai gần đúng: tìm sắc màu quanh nét
            mau_n.append(M.sac(z, 4 if N[i][0] == 'm' else 1) or ('?' if N[i][0] != 'm' else None)); continue
        kh = [p_ for j, p_ in enumerate(PT_) if j != i]; xa = np.ones(len(z), bool)
        if kh: d_, _ = cKDTree(np.c_[np.concatenate(kh).real, np.concatenate(kh).imag]).query(np.c_[z.real, z.imag]); xa = d_ > M.w + 2.5
        z2 = z[ok & xa] if (ok & xa).sum() >= 8 else z[ok]; m0 = M.mau(z2) if len(z2) > 5 else None; c_ = ten_mau(m0)
        mau_n.append(c_ or (M.sac(z, 1) if m0 is None or min(m0) > 110 else None))
    mt_ = [c for n, c in zip(N, mau_n) if n[0] == 'm' and c]
    if mt_: mau_n = [max(set(mt_), key=mt_.count) if n[0] == 'm' and not c else c for n, c in zip(N, mau_n)]   # mũi tên không đo được màu -> theo mũi tên khác cùng hình
    dd_ = [c for n, c in zip(N, mau_n) if n[3] and n[0] == 'd' and c not in (None, '?')]
    if dd_ and M.cheo < 420:                                            # ảnh nhỏ: nét đứt màu nhạt lúc đo được lúc không -> cả nhóm nét đứt một màu
        ch__ = max(set(dd_), key=lambda c: sum(_sac(c, e) < 26 for e in dd_))
        if sum(_sac(ch__, e) < 26 for e in dd_) >= 0.4 * sum(n[3] and n[0] == 'd' for n in N): mau_n = [ch__ if n[3] and n[0] == 'd' and c in (None, '?') else c for n, c in zip(N, mau_n)]
    for lo_ in ('c', 'd'):                                              # nét không đo được màu -> màu gặp nhiều nhất của nét cùng loại
        co_ = [c for n, c in zip(N, mau_n) if c != '?' and (n[0] in 'ce') == (lo_ == 'c')] or [c for c in mau_n if c != '?'] or [None]; ch__ = max(set(co_), key=co_.count)
        mau_n = [ch__ if c == '?' and (n[0] in 'ce') == (lo_ == 'c') else c for n, c in zip(N, mau_n)]
    kh_ = {frozenset(tach(str(t))): str(c).lstrip('#').upper() for t, c in (v.get('mau_net') or {}).items() if t != 'dut'}; md_ = str((v.get('mau_net') or {}).get('dut', '')).lstrip('#').upper()
    kx_ = {str(t).replace(' ', ''): str(c).lstrip('#').upper() for t, c in (v.get('mau_net') or {}).items()}   # [24e] mũi tên "A->B", "elip O A 0.3", "parabol V A B"
    mau_n = [kx_.get(re.sub(r'\((?:trước|sau)\)$', '', n[1]).replace(' ', '')) or kh_.get(frozenset(n[1].split('-')) if n[0] == 'd' else None) or (md_ if md_ and n[3] else c) for n, c in zip(N, mau_n)]
    for n, c in zip(N, mau_n):
        if c: dem_[c] = dem_.get(c, 0) + 1
    cum_mau = sorted(dem_, key=lambda c: -sum(m for e, m in dem_.items() if _sac(c, e) < 15) - 0.1 * dem_[c])
    def gop(c):
        if not c: return ''
        c = next((e for e in cum_mau if _sac(c, e) < 26), c); return MAU.setdefault(c, f'phm{chr(97 + len(MAU))}')
    co = float(v.get('co_chu', 9.5)); L = []
    if v.get('nhan') == 'khong': v['nhan'] = {t: '' for t in P}
    ten_ghi = [t for t in P if not t.startswith('_') and (v.get('nhan') or {}).get(t, 1) not in ('', None) and (t not in D.C or True)]
    chu_ = lambda t: (v.get('nhan') or {}).get(t) or '$' + re.sub(r"^([A-Za-z])_?(\d+)('*)$", r'\1_{\2}\3', t) + '$'
    # chấm: nhìn gốc
    loi = cv2.erode(M.muc.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(M.w / 2 + 1.2) + 1,) * 2))
    d8 = cv2.dilate((M.d > 60).astype(np.uint8) & cv2.erode((M.d > 60).astype(np.uint8), np.ones((3, 3), np.uint8)), np.ones((1, 1), np.uint8))
    def co_cham(z):
        x, y = pt(z); r = int(M.w + 2); o = loi[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]; return bool(o.any())
    gan_net = lambda z: any(np.abs(mau_net(n, 2.0) - z).min() < 3 for n in N)
    ch_ = v.get('cham'); dd = [t for t in P if not t.startswith('_')]
    if ch_ == 'tat_ca': cham = dd
    elif ch_ == 'khong': cham = []
    elif isinstance(ch_, list): cham = [str(t) for t in ch_]
    else:
        c1 = [t for t in dd if co_cham(P[t])]; to_ = cv2.distanceTransform((M.d > 60).astype(np.uint8), cv2.DIST_L2, 5) if not v.get('to') else np.zeros((M.H, M.W))
        def day_(z): x, y = pt(z); r = int(M.w + 1); o = to_[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]; return float(o.max()) if o.size else 0
        c2 = [t for t in dd if day_(P[t]) > max(1.35 * M.w, 2.8)]                  # chấm to hẳn hơn chỗ nhiều nét chụm
        cham = dd if len(c2) >= 0.6 * len(dd) or (len(c1) >= 0.8 * len(dd) and M.cheo > 380) else c2
        cham = list(dict.fromkeys(cham + [t for t in dd if not gan_net(P[t]) and t.isupper()]))
    B = []
    q = lambda z: f'({z.real * k / PT:.3f},{z.imag * k / PT:.3f})'
    # tọa độ điểm có tên -> \coordinate (LaTeX là dữ liệu: đọc lại được)
    tk = {t: 'p' + re.sub(r'\W', lambda m: 'p' if m.group(0) == "'" else '', t) for t in P}
    dung_ = {t for a in N if a[0] == 'd' for t in a[1].split('-')} | set(cham) | set(ten_ghi)
    for t in P:
        if t in dung_: B.append(f'\\coordinate ({tk[t]}) at {q(P[t])};')
    def elip(o, a, b, g0, g1, noi=''):
        """cung elip TikZ; trục nghiêng -> rotate around"""
        gn = math.degrees(math.atan2(a.imag, a.real)); ra, rb = abs(a) * k / PT, abs(b) * k / PT; ng = abs(gn) > 0.05; f_ = lambda z: q(z)
        if abs(g1 - g0) > 6.28 and not noi: return f'{q(o)} ellipse[x radius={ra:.3f},y radius={rb:.3f}{f",rotate={gn:.2f}" if ng else ""}]'
        if ng: return '--'.join(q(o + a * math.cos(x) + b * math.sin(x)) for x in np.linspace(g0, g1, 40))
        return f'{f_(o + a * math.cos(g0) + b * math.sin(g0)) if noi != "-" else ""} arc[start angle={math.degrees(g0):.2f},end angle={math.degrees(g1):.2f},x radius={ra:.3f},y radius={rb:.3f}]'
    # miền tô
    def vung(t):
        k4 = t.split()
        if k4[0] in ('tru', 'non', 'non_cut', 'cau', 'nua_cau', 'mat'):
            z = [D.p(x) for x in k4[1:] if x not in ('tren', 'duoi')]; o, a, b, r = D.vanh(z[0], z[2] if k4[0] in ('tru', 'non', 'non_cut') else z[1]); PI = math.pi
            if k4[0] == 'mat': return elip(o, a, b, 0, 2 * PI), o + 0.45 * a
            if k4[0] == 'cau': return f'{q(o)} circle[radius={r * k / PT:.3f}]', o + 0.5 * a - 1.6 * b
            if k4[0] == 'nua_cau':
                d = 'duoi' in k4; g = math.degrees(math.atan2(a.imag, a.real)); e_ = f'{q(o + a)} arc[start angle={g:.2f},end angle={g + (-180 if d else 180):.2f},radius={r * k / PT:.3f}]'
                return e_ + '--' + '--'.join(q(o + a * math.cos(x) + b * math.sin(x)) for x in np.linspace(PI, 2 * PI, 24)) + '--cycle', o + (-1 if d else 1) * b / abs(b) * 0.65 * r + 0.2 * a
            w = z[1] - o; sg = 1 if dot(w, b) > 0 else -1
            if k4[0] == 'non': t0 = math.asin(min(.98, abs(b) / abs(w))); vg_ = [o + a * math.cos(x) + sg * b * math.sin(x) for x in np.linspace(PI - t0, 2 * PI + t0, 30)]; return '--'.join(q(x) for x in [z[1], *vg_]) + '--cycle', o + 0.3 * w + 0.25 * a
            r2 = r if k4[0] == 'tru' else abs(z[3] - z[1]); c1 = [o + a * math.cos(x) - sg * b * math.sin(x) for x in np.linspace(0, PI, 24)]; c2 = [z[1] + r2 / r * (a * math.cos(x) + sg * b * math.sin(x)) for x in np.linspace(PI, 0, 24)]
            return '--'.join(q(x) for x in c1 + c2) + '--cycle', o + 0.4 * w + 0.6 * a
        if k4[0] == 'parabol': z = [D.p(x) for x in k4[1:4]]; return '--'.join(q(para(*z, x)) for x in np.linspace(-1, 1, 40)) + '--cycle', para(*z, 0) * 0.5 + (z[1] + z[2]) * 0.25
        if k4[0] == 'elip': n_ = cac_net({'elip': [' '.join(x for x in k4[1:] if x not in ('khuat', 'dut'))]}, D)[-1][2]; return elip(*n_), n_[0] + 0.45 * n_[1]
        ar = re.findall(r'\([^)]*\)|\S+', t); w = lambda z, r: f'{q(z)} circle[radius={r * k / PT:.3f}]'
        if ar[0] in ('quat', 'vien'):
            o, r = D.tr(ar[1]); a, b = [D.p(x) for x in (ar[2:4] if len(ar) > 3 else tach(ar[2]))]; g0 = math.atan2((a - o).imag, (a - o).real); g1 = g0 + (math.atan2((b - o).imag, (b - o).real) - g0 + math.pi) % (2 * math.pi) - math.pi
            z = o + r * 0.97 * np.exp(1j * (g0 + g1) / 2); s_ = f'{q(a)} arc[start angle={math.degrees(g0):.2f},end angle={math.degrees(g1):.2f},radius={r * k / PT:.3f}]'
            return (f'{q(o)}--{s_}--cycle', o + r * 0.7 * np.exp(1j * (g0 + g1) / 2)) if ar[0] == 'quat' else (f'{s_}--cycle', z)
        if ar[0] == 'tron': o, r = D.tr(ar[1]); return w(o, r), o + r * 0.6 * np.exp(0.7j)
        if ar[0] == 'vanh': (o, r), (i, s_) = sorted((D.tr(ar[1]), D.tr(ar[2])), key=lambda e: -e[1]); return f'[even odd rule] {w(o, r)} {w(i, s_)}', i + (r + s_) / 2 * np.exp(0.7j)
        z = [D.p(x) for x in tach(t)]; mk_ = np.zeros((M.H, M.W), np.uint8); cv2.fillPoly(mk_, [np.array([pt(x) for x in z], np.int32)], 1); d_ = cv2.distanceTransform(np.pad(mk_ * (cv2.dilate(M.muc.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0), 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]
        y_, x_ = np.unravel_index(d_.argmax(), d_.shape); return '--'.join(q(x) for x in z) + '--cycle', (complex(x_, -y_) - c0) * np.exp(-1j * xo) + c0
    for t in v.get('to') or []:
        m_ = None
        if isinstance(t, dict) and t.get('kieu') == 'gach': B.append(f'\\path[mdb soc] {vung(str(t["vung"]))[0]};'); continue
        if isinstance(t, dict): m_ = str(t.get('mau', '')).lstrip('#') or None; t = t['vung']
        s_, z = vung(str(t)); x, y = pt(z); o = im[max(0, y - 6):y + 7, max(0, x - 6):x + 7].reshape(-1, 3)
        c = m_ or ('%02X%02X%02X' % tuple(int(i) for i in np.median(o[np.argsort(-o.min(axis=1))][:max(1, len(o) * 2 // 3)], axis=0)) if len(o) and mau_goc else 'D9D9D9')
        if c.upper() >= 'FAFAFA' and min(int(c[i:i + 2], 16) for i in (0, 2, 4)) > 245: DG.qa(f, f'miền tô {t}: gốc không thấy màu tại đó -> tô xám nhạt'); c = 'DDDDDD'
        B.append(f'\\fill[fill={{rgb,255:red,{int(c[:2], 16)};green,{int(c[2:4], 16)};blue,{int(c[4:], 16)}}}] {s_};')
    # góc vuông, cung góc
    def vuong(g, xam_='dem'):
        a, o, b = D.ps(g, 3); r = min(5.4 / k, 0.3 * min(abs(a - o), abs(b - o))); s1, s2 = r * (a - o) / abs(a - o), r * (b - o) / abs(b - o); c = o + s1 + s2
        n_ = min(0.03 * M.cheo, 0.5 * min(abs(a - o), abs(b - o))); ds = []
        for i in (.3, .45, .6, .75):
            for j in (.3, .5, .7):
                x, y = pt(o + n_ * (i * (a - o) / abs(a - o) + j * (b - o) / abs(b - o)))
                if 0 < x < M.W and 0 < y < M.H: ds.append(im[y, x].astype(int))
        xam = sum(140 < c_.min() < 238 and c_.max() - c_.min() < 40 for c_ in ds) >= 6 and np.percentile([c_.min() for c_ in ds], 75) - np.percentile([c_.min() for c_ in ds], 35) < 14
        if xam_ == 'dem': return xam
        xam = bool(xam_)
        L.append([o, o + s1, c, o + s2, o]); return f'\\draw[mdb vach{",fill=black!22" if xam else ""}] {q(o + s1)}--{q(c)}--{q(o + s2)}' + (f'--{q(o)}--cycle;' if xam else ';')
    gv = [str(g) for g in v.get('goc_vuong') or []]; xam_ = v.get('to_goc_vuong')
    if xam_ is None: xam_ = bool(gv) and M.cheo > 380 and sum(vuong(g) for g in gv) >= 0.4 * len(gv)
    vs = [vuong(g, xam_) for g in gv]; cg, ng = [], []
    dem = {}
    for g in v.get('goc') or []:
        e = {'goc': g} if isinstance(g, str) else dict(g); t = str(e['goc']).split(); a, o, b = D.ps(t[0], 3); n = int(e.get('so', t[1] if len(t) > 1 else 1))
        g0 = math.atan2((a - o).imag, (a - o).real); dg = (math.atan2((b - o).imag, (b - o).real) - g0 + math.pi) % (2 * math.pi) - math.pi
        if e.get('lom'): dg -= math.copysign(2 * math.pi, dg)
        kb = (round(o.real, 2), round(o.imag, 2)); r0 = min(9 / k, 0.35 * min(abs(a - o), abs(b - o))) + dem.get(kb, 0) * 2.4 / k; dem[kb] = dem.get(kb, 0) + 1
        if n == 0: ng.append((str(e.get('nhan', '')), o, g0 + dg / 2, 0, abs(dg))); continue
        mc_ = None
        if mau_goc and not v.get('to') and not e.get('mau') and not e.get('nhan'):              # [24c] sắc cung góc: quét cả dải bán kính trong góc, bỏ các nét đã khai
            Rr = np.arange(3 * M.w, min(0.16 * M.cheo, 0.8 * min(abs(a - o), abs(b - o))), 0.7); zz = vg(o + (Rr[:, None] * np.exp(1j * (g0 + dg * np.linspace(.15, .85, 25)))[None, :]).ravel()) if len(Rr) else np.zeros(0)
            if len(zz):
                zz = zz[cKDTree(np.c_[np.concatenate(PT_).real, np.concatenate(PT_).imag]).query(np.c_[zz.real, zz.imag])[0] > M.w + 1.5]; px = M.im[np.clip(np.round(-zz.imag).astype(int), 0, M.H - 1), np.clip(np.round(zz.real).astype(int), 0, M.W - 1)].astype(int)
                px = px[(px.max(1) - px.min(1)) > 90] if len(px) else px
                if len(px) >= 12: mc_ = ten_mau(tuple(np.median(px, axis=0)))
        m_ = MAU.setdefault(mc_, f'phm{chr(97 + len(MAU))}') if mc_ else mau(o + min(0.05 * M.cheo, 0.4 * min(abs(a - o), abs(b - o))) * np.exp(1j * (g0 + dg * np.array([.3, .4, .5, .6, .7])))) if mau_goc else ''
        if e.get('mau'): c_ = str(e['mau']).lstrip('#').upper(); m_ = MAU.setdefault(c_, f'phm{chr(97 + len(MAU))}')
        ct = 'black!22'
        if e.get('to') and mau_goc:                                      # màu tô góc như gốc
            tt_ = [pt(o + f_ * M.cheo * np.exp(1j * (g0 + dg * h_))) for f_ in (.018, .025, .032, .04) for h_ in (.3, .4, .5, .6, .7)]
            o_ = np.array([im[y, x] for x, y in tt_ if 0 <= x < M.W and 0 <= y < M.H and M.dt[y, x] > 0.8])          # bỏ điểm rơi vào nét
            if len(o_) >= 3: h_ = np.median(o_, axis=0).astype(int); ct = '{rgb,255:red,%d;green,%d;blue,%d}' % tuple(h_) if h_.max() - h_.min() > 40 else ct
        mt = ',-{Stealth[length=1.3mm]}' if e.get('mui') else ''
        for i in range(n):
            r = r0 + i * 1.7 / k; z = o + r * np.exp(1j * np.linspace(g0, g0 + dg, 12)); L.append(list(z))
            fi = f'\\fill[{"fill=" + ct if ct[0] == "{" else ct}] {q(o)}--{q(o + r * np.exp(1j * g0))} arc[start angle={math.degrees(g0):.2f},end angle={math.degrees(g0 + dg):.2f},radius={r * k / PT:.3f}]--cycle;' if e.get('to') and i == 0 else ''
            cg.append(fi + f'\\draw[mdb vach{"," + m_ if m_ else ""}{mt}] {q(o + r * np.exp(1j * g0))} arc[start angle={math.degrees(g0):.2f},end angle={math.degrees(g0 + dg):.2f},radius={r * k / PT:.3f}];')
        for i in range(int(e.get('vach', 0))):
            w = np.exp(1j * (g0 + dg / 2 + (i - (int(e['vach']) - 1) / 2) * 0.16)); r = r0 + (n - 1) * 0.85 / k; cg.append(f'\\draw[mdb vach{"," + m_ if m_ else ""}] {q(o + (r - 1.7 / k) * w)}--{q(o + (r + 1.7 / k) * w)};')
        if e.get('nhan'): ng.append((str(e['nhan']), o, g0 + dg / 2, r0 + (n - 1) * 1.7 / k, abs(dg)))
    B += vs + cg
    for te, z, h in vat:                                                 # vật vẽ dưới nét; nhãn tránh khung vật
        z = (z - c0) * np.exp(-1j * xo) + c0; w = h * VAT[te][0] / 2; L.append([z + complex(a_ * w, b_ * h) for a_ in np.linspace(-1, 1, 9) for b_ in np.linspace(0.04, 1, 9)]); B.append(f'\\begin{{scope}}[shift={{{q(z)}}},scale={h * k / PT:.3f},line width=0.45pt]{VAT[te][1]}\\end{{scope}}')
    # nét
    for (loai, ten, dl, dt), c_ in zip(N, mau_n):
        m_ = gop(c_); st = ('mdb phu' if dt else 'mdb canh') + (',' + m_ if m_ else '')
        L.append(list(mau_net((loai, ten, dl, dt), 4.0)))
        if loai == 'd': a, b = ten.split('-'); B.append(f'\\draw[{st}] ({tk[a]})--({tk[b]});')
        elif loai == 'm': B.append(f'\\draw[line width=0.5pt{"," + m_ if m_ else ""},{"{Stealth[length=1.8mm]}" if "<" in ten else ""}-{{Stealth[length=1.8mm]}}] {q(dl[0])}--{q(dl[1])};')
        elif loai == 'k': B.append(f'\\draw[{st}] {q(dl[0])}--{q(dl[1])};')
        elif loai == 'b': V_, A_, B_ = dl; q_ = 2 * V_ - (A_ + B_) / 2; B.append(f'\\draw[{st}] {q(A_)}..controls {q(A_ + 2 / 3 * (q_ - A_))} and {q(B_ + 2 / 3 * (q_ - B_))}..{q(B_)};')
        elif loai == 'e': B.append(f'\\draw[{st}] {elip(*dl)};')
        elif loai == 'c' and re.search(r'#[0-9A-Fa-f]{6}\b', ten):            # cung tự khai màu
            c_ = re.search(r'#([0-9A-Fa-f]{6})', ten).group(1).upper(); m_ = MAU.setdefault(c_, f'phm{chr(97 + len(MAU))}')
            B.append(f'\\draw[mdb canh,{m_}{",line width=1.5pt" if " dam" in ten else ""}] {q(dl[0] + dl[1] * np.exp(1j * dl[2]))} arc[start angle={math.degrees(dl[2]):.2f},end angle={math.degrees(dl[3]):.2f},radius={dl[1] * k / PT:.3f}];')
        elif dl[3] - dl[2] > 6.28: B.append(f'\\draw[{st}] {q(dl[0])} circle[radius={dl[1] * k / PT:.3f}];')
        else: B.append(f'\\draw[{st}{",line width=1.5pt" if " dam" in ten else ""}] {q(dl[0] + dl[1] * np.exp(1j * dl[2]))} arc[start angle={math.degrees(dl[2]):.2f},end angle={math.degrees(dl[3]):.2f},radius={dl[1] * k / PT:.3f}];')
    kt_ = []
    for e in v.get('kich_thuoc') or []:                                 # đường kích thước: mũi tên hai đầu song song đoạn, chân gióng mảnh
        a, b = D.ps(str(e[0]), 2); w = complex(so(str(e[2])), -so(str(e[3]))); w = (w - c0) * np.exp(-1j * xo) + c0; n_ = (b - a) / abs(b - a) * 1j; h = dot(w - a, n_) * n_
        L.append(list(np.linspace(a + h, b + h, 40)))
        if abs(h) * k > 3: B.append(f'\\draw[mdb phu,black!60] {q(a)}--{q(a + h * (1 + 2 / k / abs(h)))} {q(b)}--{q(b + h * (1 + 2 / k / abs(h)))};')
        B.append(f'\\draw[line width=0.45pt,{{Stealth[length=1.6mm]}}-{{Stealth[length=1.6mm]}}] {q(a + h)}--{q(b + h)};'); kt_.append((str(e[1]), (a + b) / 2 + h, math.degrees(np.angle(h if abs(h) > 1e-6 else -n_))))
    for i, nh in enumerate(bang_):                                       # vạch bằng nhau: 1, 2, 3 vạch, chéo, x
        for t in nh[0]:
            a, b = D.ps(str(t), 2); d = (b - a) / abs(b - a); n = nh[1] or i % 3 + 1; m_ = (a + b) / 2
            if any(abs(z - m_) * k < 4 for z in P.values()): m_ = a + (b - a) * 0.36
            for j in range(n):
                c = m_ + d * (j - (n - 1) / 2) * 2 / k; h = d * np.exp(1.2j) * 2.5 / k; B.append(f'\\draw[mdb vach] {q(c - h)}--{q(c + h)};'); L.append([c - h, c, c + h])
    # chấm
    mc = [M.im[pt(P[t])[1], pt(P[t])[0]] for t in cham if 0 <= pt(P[t])[0] < M.W and 0 <= pt(P[t])[1] < M.H]
    mch = ten_mau(tuple(int(x) for x in np.median(np.array(mc), axis=0))) if mau_goc and len(mc) and np.median(np.array(mc), axis=0).min() < 170 else None
    if mch: MAU.setdefault(mch, f'phm{chr(97 + len(MAU))}')
    cham += [str(t) for t in v.get('cham_them') or [] if str(t) not in cham]
    if cham: B.append('\\foreach \\p in {' + ','.join(tk[t] for t in cham) + '} ' + (f'\\filldraw[draw={MAU.get(mch, "black")},fill=white,line width=0.4pt]' if v.get('cham_rong') else f'\\fill[{MAU.get(mch, "black")}]') + ' (\\p) circle[radius=1.15pt];')
    # 4. nhãn: cùng phía với chữ của gốc, không đè nét, gần điểm của mình nhất
    V = np.concatenate([np.asarray(z) for z in L]) if L else np.zeros(0, complex); V = V * k; hop = []
    from scipy.optimize import linear_sum_assignment
    cg_ = [c for c in chu_goc if max(c[1], c[2]) < 0.16 * M.cheo + 12]; hg = {}
    if cg_ and ten_ghi:
        C = np.array([[abs(c[0] - P[t]) for c in cg_] for t in ten_ghi]); C2 = np.where(C > 0.13 * M.cheo + 6, 1e4, C); i_, j_ = linear_sum_assignment(C2)
        hg = {ten_ghi[i]: cg_[j] for i, j in zip(i_, j_) if C2[i, j] < 1e4}
    dung_cum = {id(c) for c in hg.values()}
    dg_ = {t for ds in (v.get('net'), v.get('dut')) for e in doan(ds) for t in e} | set(v.get('nhan') or {}) | {t for d in D.dong for t in d[1] if not t.startswith('(')}
    ten_ghi = [t for t in ten_ghi if t in hg or t in dg_ or t in cham]   # tâm tự sinh của đường tròn mà gốc không ghi chữ, không nét nào tới -> không ghi
    pts = np.array([P[t] for t in P if not t.startswith('_')]) * k if P else np.zeros(0, complex)
    def dat(txt, neo, huong, rmin, rmax, cho_giua=False, dai=None):
        w, h = rong_chu(txt, co) / 2, 0.36 * co; tot = None
        for r in np.arange(rmin, rmax, 1.0):
            for a in range(0, 360, 10):
                e = np.exp(1j * math.radians(a)); c = neo * k + e * (r + (0 if cho_giua else 1 / max(abs(e.real) / w, abs(e.imag) / h)))
                z = V - c; tu = np.hypot(np.maximum(np.abs(z.real) - w, 0), np.maximum(np.abs(z.imag) - h, 0)).min() if len(V) else 9
                nh = min((max(abs(c.real - c2.real) - w - w2, abs(c.imag - c2.imag) - h - h2) for c2, w2, h2 in hop), default=9)
                lk = 0 if huong is None else abs((a - huong + 180) % 360 - 180)
                pd = max(0, 1 + abs(c - neo * k) - 0.85 * min((abs(c - z2) for z2 in pts if abs(z2 - neo * k) > 1), default=99)) if not cho_giua else 0
                s_ = 60 * max(0, 2.3 - tu) + 60 * max(0, 2.2 - nh) + 0.04 * lk + 1.6 * (r - rmin) + 3 * pd
                if tot is None or s_ < tot[0]: tot = (s_, c, tu, nh)
        hop.append((tot[1], w, h)); return tot
    chat = []; NO = []; chat_ = 0.9
    def hn_(t): h_ = (v.get('huong_nhan') or {}).get(t); return HUONG[re.sub(r'[\s-]+', '_', h_.strip())] if isinstance(h_, str) else h_
    def tk_(t):                                                         # điểm nhiều nét đặt trước
        return -int((np.abs(V - P[t] * k) < 12).sum()) if len(V) else 0
    for t in sorted(ten_ghi, key=tk_):
        hu = hn_(t)
        if hu is None and t in hg: hu = math.degrees(np.angle(hg[t][0] - P[t]))
        if hu is None: s_ = P[t] - np.mean(list(P.values())); hu = math.degrees(np.angle(s_)) if abs(s_) > 1 else -90
        r = dat(chu_(t), P[t], hu, 1.9, 11)
        if r[2] < 1.6 or r[3] < 1.2: chat.append(t)
        NO.append((r[1], chu_(t)))
    def dat_goc(t, o, g, r0, dg):                                       # chữ của góc: PHẢI nằm trong góc, quanh tia phân giác
        w, h = rong_chu(t, co) / 2, 0.36 * co; tot = None
        for r in np.arange(r0 + 3, r0 + 46, 1.0):
            for l_ in np.linspace(-0.28, 0.28, 9) * dg:
                c = o * k + r * np.exp(1j * (g + l_)); z = V - c; tu = np.hypot(np.maximum(np.abs(z.real) - w, 0), np.maximum(np.abs(z.imag) - h, 0)).min() if len(V) else 9
                nh = min((max(abs(c.real - c2.real) - w - w2, abs(c.imag - c2.imag) - h - h2) for c2, w2, h2 in hop), default=9); s_ = 60 * max(0, 1.8 - tu) + 60 * max(0, 1.5 - nh) + 0.8 * r + 3 * abs(l_)
                if tot is None or s_ < tot[0]: tot = (s_, c, tu, nh)
        hop.append((tot[1], w, h)); return tot
    for t, o, g, r, dg in ng:
        r_ = dat_goc(t, o, g, r * k, dg); NO.append((r_[1], t))
        if r_[2] < chat_: chat.append(t)
    for txt, m_, hu in kt_:
        r_ = dat(txt, m_, hu, 1.8, 14); NO.append((r_[1], txt))
    for t, txt in (v.get('nhan_canh') or {}).items():
        a, b = D.ps(str(t), 2); m_ = (a + b) / 2; n_ = (b - a) / abs(b - a) * 1j
        gx = min((c for c in cg_ if id(c) not in dung_cum), key=lambda c: abs(c[0] - m_), default=None); ph = np.mean(list(P.values())) - m_
        hu = math.degrees(np.angle(n_ if (dot(gx[0] - m_, n_) > 0 if gx and abs(gx[0] - m_) < 0.2 * M.cheo else dot(ph, n_) < 0) else -n_))
        if gx and abs(gx[0] - m_) < 0.2 * M.cheo: dung_cum.add(id(gx))
        if hn_(t) is not None: hu = hn_(t)
        r_ = dat(str(txt), m_, hu, 1.6, 12); NO.append((r_[1], str(txt)))
        if r_[2] < chat_: chat.append(str(txt))
    dc = lambda z: (z - c0) * np.exp(-1j * xo) + c0
    if D0:                                                              # hình đúng đề khác tỉ lệ gốc: chữ rời đi theo phép đồng dạng gần nhất gốc -> bản dựng
        kq = [t for t in P if t in D0.P]; A_ = np.array([[D0.P[t], 1] for t in kq]); h_ = np.linalg.lstsq(A_, np.array([P[t] for t in kq]), rcond=None)[0]; dc = lambda z: z * h_[0] + h_[1]
    for t, x, y in v.get('chu') or []: NO.append((dc(complex(x, -y)) * k, str(t))); hop.append((NO[-1][0], rong_chu(str(t), co) / 2, 0.36 * co))
    B += [f'\\node at ({c.real / PT:.3f},{c.imag / PT:.3f}) {{{t}}};' for c, t in NO]
    # 5. mực gốc còn lại
    da_ = [complex(vg(P[t]).real, vg(P[t]).imag) for t in ten_ghi] + [(vg(D.ps(str(e), 2)[0]) + vg(D.ps(str(e), 2)[1])) / 2 for nh, _ in bang_ for e in nh] + [complex(x, -y) for _, x, y in v.get('chu') or []] + [(vg(D.ps(str(e), 2)[0]) + vg(D.ps(str(e), 2)[1])) / 2 for e in v.get('nhan_canh') or {}]
    cum_la = [] if M.cheo < 420 or v.get('goc_sai') or v.get('khoi') or any(str(b).startswith('mực') for b in bq) else [c for c in chu_goc if id(c) not in dung_cum and 0.012 * M.cheo < max(c[1], c[2]) < 0.1 * M.cheo and (not da_ or min(abs(vg(c[0]) - z) for z in da_) > 0.075 * M.cheo)]
    nd = [c for c in chu_goc if id(c) not in dung_cum and max(c[1], c[2]) >= 0.18 * M.cheo and c[3] > 3 * M.w * max(c[1], c[2]) * 0.4]
    for c in nd[:4]:
        m = f'gốc còn nét chưa khai: khung x {c[0].real - c[1] / 2:.0f}–{c[0].real + c[1] / 2:.0f}, y {-c[0].imag - c[2] / 2:.0f}–{-c[0].imag + c[2] / 2:.0f} px'
        if not any(str(b).startswith('mực') for b in bq): ch.append(m)
    cv2.imwrite(str((pkg / 'QA' / 'dung').mkdir(parents=True, exist_ok=True) or pkg / 'QA' / 'dung' / f'{f}_net.png'), _chong(M, Nn, Pn))
    if v.get('goc_sai'):
        if len(str(v['goc_sai'])) < 15: raise Loi('goc_sai phải nêu rõ "gốc vẽ …, đề cho …"')
        if D0 and N0 and np.mean([M.phu(mau_net(n)).mean() for n in N0]) >= 0.85:      # hình theo gốc khớp tốt -> thiếu nét vẫn CHẶN
            c0_ = [x for x in so_goc(v, D0, M, N0, bq)[0] if 'chưa khai' in x]
            if c0_: raise Loi('THIẾU NÉT của gốc (goc_sai không miễn việc này): ' + '; '.join(c0_[:5]) + '. Thêm vào net/dut, hoặc bo_qua kèm lý do')
    if v.get('goc_sai') and len(qa) + len(ch) > 1: qa = [f'{len(qa) + len(ch)} chỗ lệch gốc vì gốc khác đề (xem QA/dung/{f}_net.png)']; ch = []
    if chat:
        if float(v.get('phong', 1)) < 1.29 and 'phong' not in (v.get('bo_qua') or {}):                 # chật: phóng dần tới 1,5 lần khung Word
            return _phong(DG, pkg, f, v, kt, de, ch, chat)
        DG.qa(f, f'nhãn {", ".join(chat)} còn sát nét (hết chỗ)')
    if v.get('_meo'): DG.qa(f, v['_meo'])
    bl = [f'{a} ({b})' for a, b in (v.get('bo_qua') or {}).items()]
    if bl: DG.qa(f, 'đã bỏ qua theo khai báo: ' + '; '.join(bl)[:300])
    if cum_la: DG.qa(f, f'gốc còn {len(cum_la)} cụm chữ/ký hiệu chưa ứng với khai báo, vd tại ' + ', '.join(f'({c[0].real:.0f}, {-c[0].imag:.0f})' for c in cum_la[:3]) + ' px — thiếu ô vuông, cung góc, vạch, chữ? nhìn lại gốc')
    for s_ in dict.fromkeys(qa): DG.qa(f, 'KHÁC GỐC: ' + s_)
    if ch and v.get('goc_sai'):
        for s_ in ch: DG.qa(f, 'KHÁC GỐC (gốc khác đề): ' + s_)
        ch = []
    if ch and not v.get('goc_sai') and (v.get('rang_buoc') or any('không có' in s_ for s_ in ch)): print('  (nếu gốc vẽ KHÔNG đúng số đo/tỉ lệ của đề: giữ hình theo đề, khai goc_sai: "gốc vẽ …, đề cho …")')
    if ch: raise Loi('KHÁC GỐC, phải xử lý: ' + '; '.join(ch) + f'. Xem QA/dung/{f}_net.png (đỏ = nét đang khai, xám = gốc). Thật sự không phải nét của hình -> bo_qua: {{"B-E": "lý do"}} (khung mực: "mực": "lý do")')
    ph = ''.join(f'\\definecolor{{{t}}}{{HTML}}{{{c}}}' for c, t in MAU.items())
    gc = '\n'.join('% ' + str(d) for d in v['dung'] if not re.search(r'tu_do|tren', str(d)))
    bo_goc = f'% {f} — hình phẳng dựng theo đề (dung.py mẫu phang). Các bước dựng:\n{gc}\n'
    if v.get('kiem'): bo_goc += '% đã kiểm: ' + '; '.join(map(str, v['kiem'])) + '\n'
    tex_ = bo_goc + ph + f'\\begin{{tikzpicture}}[line cap=round,line join=round,every node/.style={{inner sep=0pt,font=\\fontsize{{{co:g}}}{{{co * 1.2:g}}}\\selectfont}}]\n' + '\n'.join(B) + '\n\\end{tikzpicture}%\n'
    import ngu_canh                                                     # [29b] số đo góc phải nằm giữa hai cạnh, chữ bán kính phải sát bán kính
    sai_ = [] if 'ngữ cảnh' in (v.get('bo_qua') or {}) else ngu_canh.xet(tex_)
    if sai_: raise Loi('NHÃN SAI NGỮ CẢNH: ' + '; '.join(sai_) + '. Đọc lại ĐỀ xem số đo đó của góc nào, bán kính nào, rồi bỏ dòng `chu` và khai goc: [{goc: ABC, so: 0, nhan: "$30^\\circ$"}] / nhan_canh: {OA: "$R$"} (máy tự đặt đúng chỗ). Chữ ấy không phải số đo góc/bán kính -> bo_qua: {"ngữ cảnh": "lý do"}')
    print(f'  toán: {len(v.get("kiem") or [])} tính chất + {len(v.get("goc_vuong") or [])} góc vuông ĐÚNG · nét trên mực gốc {np.mean([M.phu(vg(mau_net(n))).mean() for n in N if not n[3]] or [1]):.0%}' + (f' · phóng {v["phong"]:.2f}' if v.get('phong') else ''))
    return tex_


def _phong(DG, pkg, f, v, kt, de, ch, chat):
    p = round(float(v.get('phong', 1)) + 0.15, 2); v = {k: x for k, x in v.items() if k != 'ke_thua'}; v['phong'] = p; DG.QA[:] = []
    if p > 1.2: v['co_chu'] = min(8.5, float(v.get('co_chu', 9.5)))
    t = _ve(DG, pkg, f, v, kt, de, {}); return t


def _chong(M, N, P):
    import cv2
    k = 2 if max(M.W, M.H) < 700 else 1; g = 255 - (255 - cv2.cvtColor(M.im, cv2.COLOR_RGB2GRAY)) // 2; a = cv2.cvtColor(cv2.resize(g, (M.W * k, M.H * k)), cv2.COLOR_GRAY2BGR)
    for n in N:
        z = mau_net(n) * k; cv2.polylines(a, [np.array([[round(q.real), round(-q.imag)] for q in z], np.int32)], False, (40, 40, 230) if not n[3] else (230, 120, 0), 1, cv2.LINE_AA)
    for t, z in P.items(): cv2.putText(a, t, (int(z.real * k) + 3, int(-z.imag * k) - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 0, 0), 1, cv2.LINE_AA)
    return a


# ---------------------------------------------------------------- xem: ảnh có lưới px
def xem(pkg, figs, out):
    from PIL import Image, ImageDraw, ImageFont
    import dung; O = 760; F = ImageFont.load_default(15); FB = ImageFont.load_default(20); ds = []
    for f in figs:
        a = Image.fromarray(dung.anh(dung.goc_png(pkg, f))); W, H = a.size; s = min((O - 40) / W, (O - 60) / H); b = a.resize((round(W * s), round(H * s)), Image.LANCZOS)
        t = Image.new('RGB', (O, round(H * s) + 60), 'white'); t.paste(b, (36, 44)); d = ImageDraw.Draw(t, 'RGBA'); bu = next(x for x in (5, 10, 20, 25, 50, 100, 200, 250, 500, 1000) if x * s >= 42)
        for x in range(0, W + 1, bu): X = 36 + x * s; d.line((X, 44, X, 44 + H * s), fill=(0, 110, 220, 60)); d.text((X - 8, 26), str(x), fill=(0, 90, 200), font=F)
        for y in range(0, H + 1, bu): Y = 44 + y * s; d.line((36, Y, 36 + W * s, Y), fill=(0, 110, 220, 60)); d.text((2, Y - 8), str(y), fill=(0, 90, 200), font=F)
        d.text((4, 2), f'{f}  ({W} x {H} px) - doc SO GHI TREN LUOI', fill='red', font=FB); d.rectangle((0, 0, t.width - 1, t.height - 1), outline='gray'); ds.append(t)
    hg = [max(t.height for t in ds[i:i + 2]) for i in range(0, len(ds), 2)]; im = Image.new('RGB', (O * min(2, len(ds)), sum(hg)), 'white'); y = 0
    for i, h in enumerate(hg):
        for j, t in enumerate(ds[2 * i:2 * i + 2]): im.paste(t, (j * O, y))
        y += h
    out.parent.mkdir(parents=True, exist_ok=True); im.save(out); print(f'-> {out}')


def chu_thuong(t):
    t = re.sub(r'\\begin\{(?:longtable|tabular|tabularx)\}(?:\[[^\]]*\])?(?:\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})?', ' ', t); t = re.sub(r'\\(?:dimexpr|linewidth|tabcolsep|arraybackslash|hline|hspace|raggedright|leavevmode|raisebox)\b(?:\{[^}]*\})*|>\{[^}]*\}', ' ', t)
    t = re.sub(r'%[^\n]*', '', t); t = re.sub(r'\\(?:includegraphics|input)(?:\[[^\]]*\])?\{[^}]*\}', ' [HÌNH] ', t); t = re.sub(r'\\(?:textbf|textit|text|mathrm|centering|par|quad|left|right|displaystyle|mathbf|overset|limits)\b', '', t)
    t = re.sub(r'\\(?:widehat|hat)\s*\{([^}]*)\}', r'góc \1', t); t = re.sub(r'\\[()\[\]]|[{}~]', ' ', t).replace('\\Delta', 'tam giác ').replace('\\bot', '⊥').replace('\\perp', '⊥'); return re.sub(r'\s+', ' ', t).strip()


def viec(pkg, figs):
    """in đề + chữ quanh hình của từng hình (đã bỏ lệnh LaTeX)"""
    import dung, hashlib; de = dung.de_bai(pkg); tex = (pkg / 'main.tex').read_text(encoding='utf-8'); bam = {}
    for p in sorted((pkg / 'media' / 'fig').glob('FIG*.*')): bam.setdefault(hashlib.md5(p.read_bytes()).hexdigest(), p.stem)
    for f in figs:
        g = bam[hashlib.md5(dung.goc_png(pkg, f).read_bytes()).hexdigest()]; print(f'\n=== {f}' + (f'  TRÙNG ẢNH với {g} -> chỉ khai `ke_thua: {g}`' if g != f else ''))
        if f in de: print('ĐỀ: ' + chu_thuong(de[f][2])[:1100])
        i = tex.find('fig/' + f)
        if i >= 0: print('TRƯỚC HÌNH: …' + chu_thuong(tex[max(0, i - 900):i].rsplit('\\include', 1)[0])[-(260 if f in de else 600):]); print('SAU HÌNH: ' + chu_thuong(tex[i:i + 700].split('}', 1)[-1])[:260 if f in de else 400])


def to(pkg, figs, out):
    """tờ gốc | bản dựng của tối đa 6 hình (xem một lần)"""
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.load_default(18); ds = []
    for f in figs:
        p = pkg / 'QA' / 'dung' / f'SO_SANH_{f}.png'
        if not p.exists(): print(f'{f}: chưa dựng được'); continue
        a = Image.open(p).convert('RGB'); a.thumbnail((900, 520), Image.LANCZOS); t = Image.new('RGB', (910, a.height + 30), 'white'); t.paste(a, (5, 26)); d = ImageDraw.Draw(t); d.text((6, 2), f'{f}   goc | moi', fill='red', font=F); d.rectangle((0, 0, 909, t.height - 1), outline='gray'); ds.append(t)
    if not ds: return
    h = [max(t.height for t in ds[i:i + 2]) for i in range(0, len(ds), 2)]; im = Image.new('RGB', (910 * min(2, len(ds)), sum(h)), 'white'); y = 0
    for i, k in enumerate(h):
        for j, t in enumerate(ds[2 * i:2 * i + 2]): im.paste(t, (910 * j, y))
        y += k
    im.save(out); print(f'-> {out}')


if __name__ == '__main__':
    import bao_loi  # noqa: F401
    if len(sys.argv) >= 3 and sys.argv[1] == 'tra':                      # [25a] tra cú pháp theo từ khóa, khỏi đọc cả đầu file
        tk = [x.lower() for x in sys.argv[2:]]; ra = []
        for l in __doc__.split('\n')[13:]:
            for q in re.split(r'  ·  | · |  \| | \| ', l.strip()):
                if any(re.search(rf'(?<!\w){re.escape(x)}', q.lower()) for x in tk) and q.strip() not in ra: ra.append(q.strip())
        print('\n'.join('  ' + x for x in ra) or 'không có từ đó; các mục: ' + ' '.join(re.findall(r'^\s*([A-ZÀ-Ỹ ]{5,}):', __doc__, re.M))); raise SystemExit(0)
    if len(sys.argv) < 4 or sys.argv[1] not in ('xem', 'viec', 'to'): raise SystemExit(__doc__)
    pk = pathlib.Path(sys.argv[2]); fs = sys.argv[3].split(','); o = pathlib.Path(sys.argv[sys.argv.index('-o') + 1]) if '-o' in sys.argv else None
    if sys.argv[1] == 'to':
        for i in range(0, len(fs), 6): to(pk, fs[i:i + 6], pk / 'QA' / 'dung' / f'TO_{fs[i]}.png')
        raise SystemExit(0)
    if sys.argv[1] == 'viec': viec(pk, fs)
    for i in range(0, len(fs), 4): xem(pk, fs[i:i + 4], o if o and len(fs) <= 4 else pk / 'QA' / 'dung' / f'XEM_{fs[i]}.png')
