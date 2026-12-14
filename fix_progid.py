"""Khoi phuc ProgID cho OLE sau khi LibreOffice chuyen .doc -> .docx (LibreOffice ghi ProgID="").

ProgID lay tu stream \\x01CompObj cua chinh file OLE (vd. 'Equation.DSMT4', 'GraphFile').
Dung: python3 fix_progid.py IN.docx OUT.docx
"""
import re, sys, zipfile
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import mtef_conv as M


def progid_of(data):
    try:
        st = M.CFB(data).streams()
    except Exception:
        return None
    co = st.get('\x01CompObj', b'')
    names = [x.decode('latin1') for x in re.findall(rb'[\x20-\x7e]{4,}', co)]
    if names: return names[-1]
    if 'Equation Native' in st: return 'Equation.DSMT4'
    if 'Graph' in st: return 'GraphFile'
    return None


def main(src, dst):
    zin = zipfile.ZipFile(src)
    rels = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', zin.read('word/_rels/document.xml.rels').decode('utf8')))
    doc = zin.read('word/document.xml').decode('utf8')
    stat = {}

    def rep(m):
        tag = m.group(0)
        rid = re.search(r'r:id="([^"]+)"', tag)
        if not rid or rid.group(1) not in rels: return tag
        pid = progid_of(zin.read('word/' + rels[rid.group(1)])) or ''
        stat[pid] = stat.get(pid, 0) + 1
        return tag.replace('ProgID=""', 'ProgID="%s"' % pid)
    doc = re.sub(r'<o:OLEObject\b[^>]*ProgID=""[^>]*/?>', rep, doc)
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zout:
        for n in zin.namelist():
            zout.writestr(n, doc.encode('utf8') if n == 'word/document.xml' else zin.read(n))
    print('progid_restored', stat)


if __name__ == '__main__':
    import bao_loi  # noqa: F401  [10c] lỗi chưa bắt -> LỖI + MODEL_CAN_LAM (không traceback)
    main(sys.argv[1], sys.argv[2])
