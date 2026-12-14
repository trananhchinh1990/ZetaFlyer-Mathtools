"""Lay MTEF tu anh WMF cua MathType (ban ghi chu thich AppsMFCC) va chuyen sang LaTeX."""
import struct, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import mtef_conv as m

SIG = b'Design Science, Inc.\x00'


def wmf_mtef(b):
    data = bytearray(); p = 0; total = None
    while True:
        p = b.find(b'AppsMFCC', p)
        if p < 0: break
        # ban ghi WMF escape: [size dword][0x0626][esc 0x000F][bytecount][AppsMFCC...]
        nbytes = struct.unpack_from('<H', b, p - 2)[0]
        data += b[p + 18:p + nbytes]
        p += nbytes
    if not data: return None
    data = bytes(data)
    if data.startswith(SIG): data = data[len(SIG):]
    return data


def wmf_to_latex(path):
    b = open(path, 'rb').read()
    mt = wmf_mtef(b)
    if mt is None: return None, None
    return m.mtef_to_latex(mt)
