"""Liet ke khung clip (W/W* n) va hop bao net ve cua tung trang PDF (toa do pt, goc tren-trai).

Dung de dinh vi hinh EMF/WMF trong ban in "Microsoft Print to PDF" cua Word.
"""
import re, sys, json
from pypdf import PdfReader

TOK = re.compile(rb'\((?:\\.|[^\\)])*\)|<[0-9A-Fa-f\s]*>|\[|\]|/[^\s/\[\]()<>]+|[-+]?\d*\.?\d+|[A-Za-z\'"*]+')


def mul(a, b):
    a0, a1, a2, a3, a4, a5 = a; b0, b1, b2, b3, b4, b5 = b
    return (a0 * b0 + a1 * b2, a0 * b1 + a1 * b3, a2 * b0 + a3 * b2, a2 * b1 + a3 * b3,
            a4 * b0 + a5 * b2 + b4, a4 * b1 + a5 * b3 + b5)


def apply(m, x, y):
    return (m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])


def scan(page, H):
    data = page.get_contents().get_data()
    ctm = (1, 0, 0, 1, 0, 0); stack = []
    nums = []; path = []; clips = []; strokes = []
    pending_clip = False
    in_text = False
    for t in TOK.findall(data):
        if re.fullmatch(rb'[-+]?\d*\.?\d+', t):
            nums.append(float(t)); continue
        op = t.decode('latin1')
        if op.startswith(('(', '<', '/', '[', ']')):
            nums = [] if op in ('[', ']') else nums; continue
        if op == 'q': stack.append(ctm)
        elif op == 'Q': ctm = stack.pop() if stack else ctm
        elif op == 'cm' and len(nums) >= 6: ctm = mul(tuple(nums[-6:]), ctm)
        elif op == 'BT': in_text = True
        elif op == 'ET': in_text = False
        elif op in ('m', 'l') and len(nums) >= 2 and not in_text:
            path.append(apply(ctm, nums[-2], nums[-1]))
        elif op == 'c' and len(nums) >= 6 and not in_text:
            path.append(apply(ctm, nums[-2], nums[-1]))
        elif op == 're' and len(nums) >= 4:
            x, y, w, h = nums[-4:]
            path += [apply(ctm, x, y), apply(ctm, x + w, y + h)]
        elif op in ('W', 'W*'):
            pending_clip = True
        elif op in ('n', 'S', 's', 'f', 'F', 'f*', 'B', 'B*', 'b', 'b*'):
            if path:
                xs = [p[0] for p in path]; ys = [H - p[1] for p in path]
                box = [min(xs), min(ys), max(xs), max(ys)]
                if pending_clip: clips.append(box)
                elif op in ('S', 's'): strokes.append(box)
            path = []; pending_clip = False
        nums = []
    return clips, strokes


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    r = PdfReader(sys.argv[1]); out = []
    for i, pg in enumerate(r.pages):
        H = float(pg.mediabox.height)
        clips, strokes = scan(pg, H)
        out.append({'page': i + 1, 'clips': clips, 'strokes': strokes})
    json.dump(out, open(sys.argv[2], 'w'), indent=0)
    for o in out:
        big = [c for c in o['clips'] if (c[2] - c[0]) > 30 and (c[3] - c[1]) > 30 and (c[2] - c[0]) < 550]
        print(o['page'], 'clips', len(o['clips']), 'big', len(big), [(round(c[2] - c[0]), round(c[3] - c[1])) for c in big][:12])
