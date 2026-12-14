import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import bieuthuc as BT   # [12g] tính biểu thức an toàn
import re, sys, math, json
src = open(sys.argv[1], encoding='utf8').read()
lines = src.split('\n')
def to_py(s):
    s = s.replace(r'\left', '').replace(r'\right', '').replace(r'\,', '').replace(r'\quad', '')
    s = re.sub(r'(\\text\{\.\}|\.)\s*$', '', s.strip())
    s = re.sub(r'\\quad\s*[A-Za-z]+\s*$', '', s).strip()
    s = s.replace(r'\text{.(}', '*(').replace(r'\text{.}', '*').replace(r'\text{,}', ',')
    s = re.sub(r'\\text\{\s*([\(\)\[\]])\s*\}', r'\1', s)
    s = re.sub(r'\\text\{[^{}]*\}', '', s)
    s = s.replace(r'\cdot', '*').replace(r'\times', '*').replace('−', '-')
    s = re.sub(r'\\begin\{array\}\{[a-z]*\}', '', s).replace(r'\end{array}', '').replace(r'\\', '')
    s = s.replace('~', ' ')
    for _ in range(8):
        s2 = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
        s2 = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', s2)
        s2 = re.sub(r'\^\{([^{}]*)\}', r'**(\1)', s2)
        if s2 == s: break
        s = s2
    s = re.sub(r'\^(\d)', r'**\1', s)
    s = re.sub(r'(\d),(\d)', r'\1.\2', s)
    s = re.sub(r'(\d)\s+(?=\d{3}\b)', r'\1', s)
    s = s.replace('[', '(').replace(']', ')').replace('{', '(').replace('}', ')')
    s = re.sub(r'(?<=\d)\.(?=\d)', '@', s)   # tam: dau cham giua hai so
    return s
def ev(s):
    if re.search(r'[A-Za-z\\]', s.replace('sqrt', '')): return None
    if not re.search(r'\d', s): return None
    # nhan ngam: )( , 2( , )2
    t = re.sub(r'(\d|\))\s*\(', r'\1*(', s)
    t = re.sub(r'\)\s*(\d)', r')*\1', t)
    res = []
    for mode in ('mul', 'dec'):
        u = t.replace('@', '*' if mode == 'mul' else '.')
        # '.' don le: nhan
        u = re.sub(r'(?<=\d)\.(?=\s*\d)', '*', u) if mode == 'mul' else u
        try:
            v = BT.tinh(u, {'sqrt': math.sqrt})
            res.append((mode, float(v)))
        except Exception:
            pass
    return res
def decs(seg):
    seg = seg.replace(r'\text{,}', ',').replace(r'\text{.}', '*')
    m = re.search(r'(\d+)[,.](\d+)\s*$', re.sub(r'\\text\{[^{}]*\}', '', seg.strip()))
    return len(m.group(2)) if m else 0
out = []
for ln, line in enumerate(lines, 1):
    for m in re.finditer(r'\\\((.*?)\\\)', line):
        f = m.group(1)
        for f in re.split(r'\\text\{;\}|;', f):
          parts = re.split(r'(=|\\approx|\\Rightarrow|\\Leftrightarrow)', f)
          segs = parts[0::2]; ops = parts[1::2]
          vals = []
          for i, sg in enumerate(segs):
              e = ev(to_py(sg))
              if e: vals.append((i, sg, e))
          for (i, a, ea), (j, b, eb) in zip(vals, vals[1:]):
              if j != i + 1: continue
              op = ops[i]
              if op not in ('=', r'\approx'): continue
              ok = False
              d = decs(b)
              for _, x in ea:
                  for _, y in eb:
                      tol = 0.5 * 10 ** (-d) * 1.02 if (op == r'\approx' or d > 0) else 1e-9
                      tol = max(tol, abs(y) * 1e-9)
                      if abs(x - y) <= tol: ok = True
                      if op == '=' and abs(x - y) <= max(1e-6, abs(y) * 1e-4): ok = True
              if not ok:
                  out.append((ln, op, a.strip()[:110], b.strip()[:60], [round(x, 5) for _, x in ea][:2], [round(y, 5) for _, y in eb][:2]))
print(len(out), 'mismatches')
for o in out: print(o)
