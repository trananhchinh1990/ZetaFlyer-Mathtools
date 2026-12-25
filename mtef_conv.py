#!/usr/bin/env python3
import io, os, re, csv, zipfile, struct, hashlib, subprocess, shutil, json
from dataclasses import dataclass, field
from xml.sax.saxutils import escape
from pathlib import Path

FREESECT=0xFFFFFFFF; ENDOFCHAIN=0xFFFFFFFE

def u16(b,o): return struct.unpack_from('<H',b,o)[0]
def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def u64(b,o): return struct.unpack_from('<Q',b,o)[0]

class CFB:
    def __init__(self,data):
        self.data=data
        if data[:8] != b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1': raise ValueError('not CFB/OLE')
        self.ss=1<<u16(data,30); self.mss=1<<u16(data,32)
        self.nfat=u32(data,44); self.dirstart=u32(data,48); self.cutoff=u32(data,56)
        self.mfstart=u32(data,60); self.nmf=u32(data,64); self.difatstart=u32(data,68); self.ndifat=u32(data,72)
        fatsecs=[x for x in struct.unpack_from('<109I',data,76) if x not in (FREESECT,ENDOFCHAIN)]
        sid=self.difatstart
        for _ in range(self.ndifat):
            if sid in (FREESECT,ENDOFCHAIN): break
            vals=struct.unpack('<%dI'%(self.ss//4), self.sector(sid))
            fatsecs += [x for x in vals[:-1] if x not in (FREESECT,ENDOFCHAIN)]
            sid=vals[-1]
        self.fat=[]
        for fs in fatsecs[:self.nfat]: self.fat.extend(struct.unpack('<%dI'%(self.ss//4),self.sector(fs)))
        d=self.chain(self.dirstart); self.entries=[]
        for i in range(0,len(d),128):
            e=d[i:i+128]
            if len(e)<128: break
            nl=u16(e,64); name=e[:max(0,nl-2)].decode('utf-16le','replace') if nl>=2 else ''
            self.entries.append(dict(name=name,type=e[66],start=u32(e,116),size=u64(e,120)))
        self.root=next((e for e in self.entries if e['type']==5),None)
        self.minifat=[]
        if self.nmf and self.mfstart not in (FREESECT,ENDOFCHAIN):
            mb=self.chain(self.mfstart,self.nmf); self.minifat=list(struct.unpack('<%dI'%(len(mb)//4),mb[:len(mb)//4*4]))
        self.ministream=b''
        if self.root and self.root['size']:
            self.ministream=self.chain(self.root['start'])[:self.root['size']]
    def sector(self,sid):
        o=512+sid*self.ss; return self.data[o:o+self.ss]
    def chain(self,start,limit=None):
        out=bytearray(); sid=start; seen=set(); n=0
        while sid not in (FREESECT,ENDOFCHAIN) and sid < len(self.fat) and sid not in seen:
            seen.add(sid); out+=self.sector(sid); n+=1
            if limit and n>=limit: break
            sid=self.fat[sid]
        return bytes(out)
    def minichain(self,start,size):
        out=bytearray(); sid=start; seen=set()
        while sid not in (FREESECT,ENDOFCHAIN) and sid < len(self.minifat) and sid not in seen and len(out)<size:
            seen.add(sid); o=sid*self.mss; out+=self.ministream[o:o+self.mss]; sid=self.minifat[sid]
        return bytes(out[:size])
    def streams(self):
        out={}
        for e in self.entries:
            if e['type']==2:
                out[e['name']]= self.minichain(e['start'],e['size']) if e['size']<self.cutoff else self.chain(e['start'])[:e['size']]
        return out

class RT: END=0;LINE=1;CHAR=2;TMPL=3;PILE=4;MATRIX=5;EMBELL=6;RULER=7;FONT_STYLE_DEF=8;SIZE=9;FULL=10;SUB=11;SUB2=12;SYM=13;SUBSYM=14;COLOR=15;COLOR_DEF=16;FONT_DEF=17;EQN_PREFS=18;ENCODING_DEF=19;FUTURE=100;ROOT=255
class OPT: NUDGE=0x08;CHAR8=0x04;CHAR16=0x10;NOMTCODE=0x20;LINE_NULL=0x01;LP_RULER=0x02;LINE_LSPACE=0x04;CMYK=0x01;COLOR_NAME=0x04
class Sel:
    ANGLE=0;PAREN=1;BRACE=2;BRACK=3;BAR=4;DBAR=5;FLOOR=6;CEILING=7;OBRACK=8;INTERVAL=9;ROOT=10;FRACT=11;UBAR=12;OBAR=13;ARROW=14;INTEG=15;SUM=16;PROD=17;COPROD=18;UNION=19;INTER=20;INTOP=21;SUMOP=22;LIM=23;HBRACE=24;HBRACK=25;LDIV=26;SUB=27;SUP=28;SUBSUP=29;DIRAC=30;VEC=31;TILDE=32;HAT=33;ARC=34
class Emb: DOT=2;PRIME=5;PRIME2=6;HAT=9;OBAR=17;PRIME3=18
EMBLIST=-1
@dataclass
class Node: tag:int; value:dict=field(default_factory=dict); children:list=field(default_factory=list)

def eqbody(ole):
    st=CFB(ole).streams(); eq=st['Equation Native']; h=u16(eq,0); sz=u32(eq,8); return eq[h:h+sz]

class Parser:
    def __init__(self,b): self.r=io.BytesIO(b); self.nodes=[]; self.warnings=[]
    def read(self,n):
        b=self.r.read(n)
        if len(b)!=n: raise EOFError
        return b
    def u8(self): return self.read(1)[0]
    def u16(self): return int.from_bytes(self.read(2),'little')
    def null(self):
        o=bytearray()
        while True:
            c=self.read(1)
            if c==b'\0': return bytes(o)
            o+=c
    def nudge(self):
        # MTEF v5: 2 byte (dx, dy cong 128); neu ca hai = 128 thi theo sau la 2 gia tri 16-bit
        a,b=self.u8(),self.u8()
        if a==128 and b==128: return (self.u16(),self.u16())
        return (a-128,b-128)
    def dim(self,n):
        count=0
        while count<n:
            c=self.u8(); count += ((c>>4)==15)+((c&15)==15)
    def parse(self):
        [self.u8() for _ in range(5)]; self.null(); self.u8()
        while True:
            rb=self.r.read(1)
            if not rb: break
            rec=rb[0]
            if rec>=RT.FUTURE: self.read(self.u8()); continue
            if rec==RT.END: self.nodes.append(Node(rec)); continue
            if rec==RT.LINE:
                op=self.u8(); v={'null':bool(op&OPT.LINE_NULL)}
                if op&OPT.NUDGE:v['nudge']=self.nudge()
                if op&OPT.LINE_LSPACE:self.u8()
                if op&OPT.LP_RULER:
                    for _ in range(self.u8()): self.u8();self.u16()
                self.nodes.append(Node(rec,v)); continue
            if rec==RT.CHAR:
                op=self.u8(); v={'opt':op}
                if op&OPT.NUDGE:v['nudge']=self.nudge()
                v['typeface']=self.u8(); v['mtcode']=None if op&OPT.NOMTCODE else self.u16()
                if op&OPT.CHAR8:v['bits8']=self.u8()
                if op&OPT.CHAR16:v['bits16']=self.u16()
                self.nodes.append(Node(rec,v));continue
            if rec==RT.TMPL:
                op=self.u8();v={}
                if op&OPT.NUDGE:v['nudge']=self.nudge()
                v['selector']=self.u8(); a=self.u8(); v['variation']=((a&127)|(self.u8()<<8)) if a&128 else a; v['options']=self.u8(); self.nodes.append(Node(rec,v));continue
            if rec==RT.PILE:
                op=self.u8();v={}
                if op&OPT.NUDGE:v['nudge']=self.nudge()
                v['halign']=self.u8();v['valign']=self.u8()
                if op&OPT.LP_RULER:
                    for _ in range(self.u8()): self.u8();self.u16()
                self.nodes.append(Node(rec,v));continue
            if rec==RT.MATRIX:
                op=self.u8();v={}
                if op&OPT.NUDGE:v['nudge']=self.nudge()
                v['valign']=self.u8();v['hjust']=self.u8();v['vjust']=self.u8();v['rows']=self.u8();v['cols']=self.u8()
                # [10b] chia hang/cot: (rows+1)*2 bit va (cols+1)*2 bit, lam tron len byte (MTEF v5). Ban cu gia dinh 2 byte (2 ban ghi END
                # + 2 LINE gia), sai voi ma tran 4x1, 1x4, 3x3... lam cac o tach khoi MATRIX.
                self.read(((v['rows'] + 1) * 2 + 7) // 8 + ((v['cols'] + 1) * 2 + 7) // 8)
                self.nodes.append(Node(rec,v));continue
            if rec==RT.EMBELL:
                op=self.u8();v={}
                if op&OPT.NUDGE:v['nudge']=self.nudge()
                v['embell']=self.u8();self.nodes.append(Node(rec,v));continue
            if rec==RT.FONT_STYLE_DEF:self.u8();self.u8();continue   # MTEF v5: [font_def index][char_style] (khong phai chuoi)
            if rec==RT.SIZE:
                # MTEF v5: lsize=101 -> co chu 16-bit (1/32 pt); lsize=100 -> [lsize][dsize 16-bit]; khac -> [dsize]
                s=self.u8()
                if s==101: self.u16()
                elif s==100: self.u8(); self.u16()
                else: self.u8()
                continue
            if rec in (RT.FULL,RT.SUB,RT.SUB2,RT.SYM,RT.SUBSYM):continue
            if rec==RT.COLOR:self.u8();continue
            if rec==RT.COLOR_DEF:
                op=self.u8()
                for _ in range(4 if op&OPT.CMYK else 3):self.u16()
                if op&OPT.COLOR_NAME:self.null()
                continue
            if rec==RT.FONT_DEF:self.u8();self.null();continue
            if rec==RT.EQN_PREFS:
                self.u8();n=self.u8();self.dim(n);n=self.u8();self.dim(n);n=self.u8()
                for _ in range(n):
                    if self.u8()!=0:self.u8()
                continue
            if rec==RT.ENCODING_DEF:self.null();continue
            raise ValueError(f'unknown record {rec} at {self.r.tell()-1}')
        return self
    def ast(self):
        root=Node(RT.ROOT);st=[root]
        for n in self.nodes:
            if n.tag==RT.LINE:
                st[-1].children.append(n)
                if not n.value.get('null',False):st.append(n)
            elif n.tag in (RT.TMPL,RT.PILE,RT.MATRIX):st[-1].children.append(n);st.append(n)
            elif n.tag==RT.END:
                if len(st)>1:st.pop()
            elif n.tag==RT.CHAR:
                st[-1].children.append(n)
                # MTEF v5: ky tu co co xfEMBELL (0x01) duoc theo sau boi DANH SACH dau (EMBELL...) ket thuc bang END
                if n.value.get('opt',0)&0x01: st.append(Node(EMBLIST))
            elif n.tag==RT.EMBELL:
                parent=st[-2] if (st[-1].tag==EMBLIST and len(st)>1) else st[-1]
                parent.children.append(n)
        return root

MAP={'∞':r'\infty ','−':'-','≤':r'\le ','≥':r'\ge ','≠':r'\ne ','∈':r'\in ','∉':r'\notin ','∀':r'\forall ','∃':r'\exists ','⇔':r'\Leftrightarrow ','⇒':r'\Rightarrow ','→':r'\to ','∪':r'\cup ','∩':r'\cap ','∖':r'\setminus ','ℝ':r'\mathbb{R}','ℕ':r'\mathbb{N}','ℤ':r'\mathbb{Z}','ℚ':r'\mathbb{Q}','π':r'\pi ','α':r'\alpha ','β':r'\beta ','θ':r'\theta ','λ':r'\lambda ','μ':r'\mu ','ρ':r'\rho ','σ':r'\sigma ','φ':r'\varphi ','ω':r'\omega ','⋅':r'\cdot ','×':r'\times ','±':r'\pm ','≈':r'\approx ','∼':r'\sim ','∘':r'\circ ','…':r'\ldots ','′':"'",'\uef0a':'','\uec07':'|','\uec08':'|','\uf8f0':r'\lfloor ','\uf8fb':r'\rfloor ','Δ':r'\Delta ','↔':r'\leftrightarrow ','△':r'\triangle ','∗':'*','∨':r'\vee ','∧':r'\wedge ','≡':r'\equiv ','⊂':r'\subset ','⊕':r'\oplus ','⊃':r'\supset ','⊆':r'\subseteq ','\uef03':r'\,','\uef05':r'\,','\uef06':r'\,','\uef01':r'\,','\uef02':r'\,','\uef04':r'\quad ','\uef07':r'\,','\uef08':r'\,',  # [22e] thieu glyph trong font toan -> o trong tren PDF (L12_C5_1_1: 35 cho ⊥, 6 ∥, 4 γ)
    '↦':r'\mapsto ','⊄':r'\not\subset ',
    'Ð':r'\text{Đ}','▱':r'\text{hbh}\,',  # [10d] LT12: y_{CĐ} go bang Eth U+00D0; ▱ (hinh binh hanh) khong co trong font toan -> chu 'hbh'  # [10d] LT11: day so n↦u_n, d⊄(α)
    '⊥':r'\perp ','⟂':r'\perp ','∥':r'\parallel ','∦':r'\nparallel ','\uef00':'','γ':r'\gamma '}
ESC={'#':r'\#','$':r'\$','%':r'\%','&':r'\&','_':r'\_','{':r'\{','}':r'\}','\\':r'\backslash '}
FUNCS={'sin','cos','tan','cot','ln','log','lim','max','min','sup','inf','exp'}

def do_phay(s):
    """[26a] MathType gõ ° và ′ thành chữ thường trên dòng: đưa lên đúng vị trí. f∘g (sau ∘ là chữ hoặc ngoặc) giữ nguyên."""
    s=re.sub(r'(?<=[0-9A-Za-z}])\s?(?:\{\\circ\s?\}|\\circ(?![A-Za-z}]))(?!\s*(?:[A-Za-z(]|\\left))',lambda m:r'^{\circ}',s)
    s=re.sub(r"(?<!\^)(?<!\^\{.\})\{\\prime\s?\}|(?<![\^{])(?<!\\prime)(?<!\^\{.\})\\prime(?![A-Za-z])","'",s)
    return s

def ctex(n):
    cp=n.value.get('mtcode');
    if cp is None:return ''
    ch=chr(cp); tf=n.value.get('typeface',0)-128
    if tf==1:return f'⟦TXT:{ch}⟧'
    if tf==2:return f'⟦FUN:{ch}⟧'
    return MAP.get(ch,ESC.get(ch,ch))
def T(n,i):return latex(n.children[i]) if i<len(n.children) else ''
def fence(n):
    # MTEF v5: variation bit 0x0001 = co ngoac trai, 0x0002 = co ngoac phai; ky tu ngoac la CHAR con theo thu tu
    body=[c for c in n.children if c.tag!=RT.CHAR]
    chars=[ctex(c).strip() for c in n.children if c.tag==RT.CHAR]
    m=latex(body[0]) if body else ''
    var=n.value.get('variation',3)&3
    if n.value.get('selector')==Sel.INTERVAL and len(chars)>=2: var=3   # [10b] khoang: luon du hai ky tu ngoac, vd [a;b) (variation=18)
    if var==2: l,r='.',(chars[0] if chars else '.')
    elif var==1: l,r=(chars[0] if chars else '.'),'.'
    else: l,r=(chars[0] if chars else '.'),(chars[1] if len(chars)>1 else '.')
    l=l or '.';r=r or '.'
    if l=='{':l=r'\{'
    if r=='}':r=r'\}'
    return rf'\left{l} {m} \right{r}'
def latex(n):
    if n.tag in (RT.ROOT,RT.LINE):
        out=[]
        for c in n.children:
            if c.tag==RT.EMBELL:
                e=c.value.get('embell'); prev=out.pop() if out else ''
                post={5:"'",6:"''",18:"'''",7:'`'}
                wrap={2:r'\dot',3:r'\ddot',4:r'\dddot',8:r'\tilde',9:r'\hat',11:r'\overrightarrow',12:r'\overleftarrow',13:r'\overleftrightarrow',14:r'\vec',15:r'\overleftarrow',17:r'\overline',16:r'\overline'}
                if e in post: out.append(prev+post[e])
                elif e in wrap: out.append(wrap[e]+'{'+prev+'}')
                elif e==10: out.append(r'\not '+prev)
                else: out.append(prev+'⟦EMB:%s⟧'%e)
            else: out.append(latex(c))
        return ''.join(out)
    if n.tag==RT.CHAR:return ctex(n)
    if n.tag==RT.TMPL:
        s=n.value['selector']
        if s<=Sel.INTERVAL:return fence(n)
        if s==Sel.ROOT:
            a,b=T(n,0),T(n,1).strip();return rf'\sqrt{{{a}}}' if not b else rf'\sqrt[{b}]{{{a}}}'
        if s==Sel.FRACT:
            if n.value.get('variation',0)&2: return rf'{{{T(n,0)}}}/{{{T(n,1)}}}'   # [3.2B] phan so gach cheo (mg/l), variation 2/6
            return rf'\frac{{{T(n,0)}}}{{{T(n,1)}}}'
        if s in (Sel.SUB,Sel.SUP,Sel.SUBSUP):
            a,b=T(n,0).strip(),T(n,1).strip()
            if s==Sel.SUP:return (rf'^{{{b}}}' if b else '')+(rf'{{{a}}}' if a else '')
            return (rf'_{{{a}}}' if a else '')+(rf'^{{{b}}}' if b else '')
        if s==Sel.LIM:
            # MathType dat chu duoi ngay ben duoi (max/min/lim) -> \limits de giu bo cuc khi o che do inline
            a,b=T(n,0).strip(),T(n,1).strip()
            a=a or r'\lim'
            if not b: return a+' '   # [10b] khoang trang sau lenh: '\to g' khong thanh '\tog'
            # [3.2B] o chinh co the la ',lim' (dau ngan cach go cung) hoac 'lim y' -> \limits sau mot lenh khong phai toan tu gay loi;
            # boc \mathop{} roi clean() rut gon ve \lim\limits khi o chinh chi la toan tu
            return r'\mathop{'+a+r'}\limits_{'+b+'}'
        if s in (Sel.SUM,Sel.PROD,Sel.COPROD,Sel.UNION,Sel.INTER):
            op={Sel.SUM:r'\sum',Sel.PROD:r'\prod',Sel.COPROD:r'\coprod',Sel.UNION:r'\bigcup',Sel.INTER:r'\bigcap'}[s];a,b,c=T(n,0),T(n,1),T(n,2);return op+(rf'_{{{b}}}' if b else '')+(rf'^{{{c}}}' if c else '')+' '+a
        if s==Sel.INTEG:
            a,b,c=T(n,0),T(n,1),T(n,2);return r'\int'+(rf'_{{{b}}}' if b else '')+(rf'^{{{c}}}' if c else '')+' '+a
        if s in (Sel.INTOP,Sel.SUMOP):
            # [14e] toan tu lon co can (tmSUMOP/tmINTOP): o 0 = than, o 1 = can duoi, o 2 = can tren, o 3 = KY TU toan tu (∫ ∑ ∏ ...).
            # Truoc 14e roi vao nhanh mac dinh -> '-10∫f(x)dx' (can in lien truoc ky tu, mat \int_{}^{})
            ls=[c for c in n.children if c.tag==RT.LINE]
            _OPS={'∫':r'\int','∑':r'\sum','∏':r'\prod','∮':r'\oint','∬':r'\iint','∭':r'\iiint','⋃':r'\bigcup','⋂':r'\bigcap'}
            _sym=''.join(chr(c.value['mtcode']) for c in (ls[3].children if len(ls)>=4 else []) if c.tag==RT.CHAR and c.value.get('mtcode')).strip()
            if _sym in _OPS:
                lo,up=latex(ls[1]).strip(),latex(ls[2]).strip()
                return _OPS[_sym]+(rf'_{{{lo}}}' if lo else '')+(rf'^{{{up}}}' if up else '')+' '+latex(ls[0])
        if s==Sel.HBRACE:
            a,b=T(n,0),T(n,1).strip()
            if n.value.get('variation',0)&1:return rf'\overbrace{{{a}}}'+(rf'^{{{b}}}' if b else '')
            return rf'\underbrace{{{a}}}'+(rf'_{{{b}}}' if b else '')
        if s==Sel.ARROW:
            # mui ten co chu tren/duoi: slot 0 = tren, slot 1 = duoi, ky tu mui ten la CHAR con
            lines=[c for c in n.children if c.tag==RT.LINE]
            top=latex(lines[0]).strip() if lines else ''
            bot=latex(lines[1]).strip() if len(lines)>1 else ''
            chs=[chr(c.value['mtcode']) for c in n.children if c.tag==RT.CHAR and c.value.get('mtcode')]
            cmd={'→':r'\xrightarrow','←':r'\xleftarrow','↔':r'\xleftrightarrow','⇒':r'\xRightarrow','⇐':r'\xLeftarrow','⇔':r'\xLeftrightarrow'}.get(chs[0] if chs else '→',r'\xrightarrow')
            return cmd+(rf'[{{{bot}}}]' if bot else '')+rf'{{{top}}}'   # boc ngoac nhon: chu duoi co the chua ']'
        if s==Sel.UBAR:return rf'\underline{{{T(n,0)}}}'
        if s==Sel.OBAR:return rf'\overline{{{T(n,0)}}}'
        if s==Sel.VEC:return rf'\vec{{{T(n,0)}}}'
        if s==Sel.HAT:
            _in=T(n,0)
            return rf'\widehat{{{_in}}}' if r'\left' in _in else rf'\hat{{{_in}}}'
        if s==Sel.TILDE:return rf'\tilde{{{T(n,0)}}}'
        if s==Sel.ARC:return rf'\overset{{\frown}}{{{T(n,0)}}}'
        if s==36:   # [10d] LT12: tmSTRIKE (gach cheo/ngang de len o 0) -> truoc bi bo gach: 'u ⊥̸ n' ra 'u ⊥ n' (SAI NGHIA)
            _in=T(n,0).strip(); _v=n.value.get('variation',0)
            if _v&6 and _in: return r'\not'+(_in if _in.startswith('\\') else '{'+_in+'}')+' '
            return '⟦EMB:strike⟧'+_in   # gach ngang/khac: dua nguoi dung xem (needs_user_check)
        return ''.join(latex(c) for c in n.children)
    if n.tag==RT.PILE:
        rows=[x for x in [latex(c).strip() for c in n.children] if x]
        if len(rows)<=1:return ''.join(rows)
        al={1:'l',2:'c',3:'r'}.get(n.value.get('halign'),'l')
        return r'\begin{array}{'+al+'}'+r' \\ '.join(rows)+r'\end{array}'
    if n.tag==RT.MATRIX:
        rr=max(1,n.value.get('rows',1));cc=max(1,n.value.get('cols',1))
        _ce=[c for c in n.children if c.tag in (RT.LINE,RT.PILE)][-rr*cc:]   # [10d] LT10: o ma tran la PILE (he 4 dong = ma tran 2x1 moi o 2 dong) -> truoc bi bo qua, ra he rong
        if cc==1 and any(c.tag==RT.PILE for c in _ce):   # [10d] cot don: trai phang cac dong cua PILE thanh mot array can trai
            fl=[]
            for c in _ce: fl+=[x for x in ([latex(d).strip() for d in c.children] if c.tag==RT.PILE else [latex(c).strip()]) if x]
            return r'\begin{array}{l}'+r' \\ '.join(fl)+r'\end{array}'
        cells=[latex(c).strip() for c in _ce]; rows=[' & '.join(cells[i*cc:(i+1)*cc]) for i in range(rr)];return r'\begin{array}{'+('c'*cc)+'}'+r'\\'.join(rows)+r'\end{array}'
    if n.tag==RT.EMBELL: return ''
    return ''

def clean(s):
    s=s.replace('\uef0a','')
    for kind in ('FUN','TXT'):
        pat=re.compile(r'(?:⟦'+kind+r':([^⟧]*)⟧)+')
        def rep(m,k=kind):
            w=''.join(re.findall(r'⟦'+k+r':([^⟧]*)⟧',m.group(0))); t=w.strip()
            if k=='FUN' or t in FUNCS:
                if t in FUNCS:return '\\'+t+' '
            if len(t)==1 and t.isalnum():return MAP.get(t,t) if ord(t)>127 else t   # [1B] chu Hy Lap go bang font chu thuong (vd. Δ) -> \Delta, khong de ky tu tho (thieu glyph trong toan hoc)
            if w.strip()=='\\': return r'\backslash '
            if t in ('(',')','[',']'): return t   # [2B] ngoac go bang font chu (Text style) -> ngoac toan hoc, khong doi noi dung
            w=w.replace('\\','\x00').replace('{',r'\{').replace('}',r'\}').replace('\x00',r'\textbackslash{}')
            for _c in '%#&$_': w=w.replace(_c,'\\'+_c)   # [3.2B] \text{%} lam mat phan con lai cua dong
            return r'\text{'+w+'}'
        for _ in range(3):
            ns=pat.sub(rep,s)
            if ns==s:break
            s=ns
    s=s.replace('\uef0a','')
    s=re.sub(r'\\mathop\{\s*(\\(?:lim|max|min|sup|inf))\s*\}\\limits',r'\1\\limits',s)   # [3.2B] LIM thuong
    s=re.sub(r'\\mathop\{\\text\{([,;])\s*lim\s*\}\}\\limits',r'\1\\lim\\limits',s)    # [3.2B] ',lim' go trong o LIM
    s=s.replace(r"\text{'}","'")
    s=do_phay(s.replace("^{'}",r"^{\prime}"))
    # [2B] s' roi mu: s^{\prime}^{2} -> {s^{\prime}}^{2} (tranh "Double superscript")
    s=re.sub(r'(\\[A-Za-z]+|[A-Za-z0-9])\^\{\\prime\}\^\{',lambda m:'{'+m.group(1)+r'^{\prime}}^{',s)
    s=re.sub(r'\\not\s*=',r'\\ne ',s)
    # chu VNI go trong font toan (vd. 'loaïi' = 'loại' o font VNI): boc \text{} de giu nguyen ky tu, gan co vni_text
    # [3.2B] khong boc lai chu da nam trong \text{...} (truoc day ra \text{ \text{vì} })
    _pp=re.split(r'(\\text\{[^{}]*\})', s)
    s=''.join(x if i%2 else re.sub(r'(?<![\\A-Za-z{])([A-Za-z]*[\u00c0-\u00ff][A-Za-z\u00c0-\u00ff]*)', r'\\text{\1}', x) for i,x in enumerate(_pp))
    s=re.sub(r'\s+',' ',s).strip()
    return s

def flags(tex):
    f=[]
    if any(0xE000<=ord(c)<=0xF8FF for c in tex):f.append('font_char_unknown')
    if '\\langle' in tex or '\\rangle' in tex:f.append('angle_bracket_possible_comparison')
    if tex.count('{')!=tex.count('}'):f.append('unbalanced_fence')
    if '\\begin{array}' in tex:f.append('array_structure_check')
    if '⟦EMB:' in tex:f.append('needs_user_check')
    if re.search(r'[\u00c0-\u00ff]',tex):f.append('vni_text')
    return f

_DECOR_RX=re.compile(r'\\(?:overline|bar|vec|hat|widehat|tilde|widetilde|overrightarrow|dot|ddot)(?![A-Za-z])')
def _decor_n(x): return len(_DECOR_RX.findall(x))
def _decor_plain(x): return re.sub(r'[{}\s]','',_DECOR_RX.sub('',x))

def tex_input(body):
    """[11T] Cong thuc MathType nhap bang 'TeX Input Language': ma TeX nam san trong MTEF -> tra ve nguyen van (hoac None)."""
    i=body.find(b'TeX Input Language\x00')
    if i<0: return None
    t=body[i+19:].split(b'\x00')[0].decode('latin1').strip()
    if t.startswith('{') and t.endswith('}'):
        d=0; ok=True
        for k,c in enumerate(t):
            d+=(c=='{')-(c=='}')
            if d==0 and k<len(t)-1: ok=False;break
        if ok: t=t[1:-1].strip()
    t=re.sub(r'\s+',' ',t)
    # [16k] TeX Input + gach tren/mu gan bang MTEF (embellishment): chuoi TeX chi co chu ('A'), MTEF co them \overline -> dung giai ma cau truc
    try: st=clean(latex(Parser(body).parse().ast()))
    except Exception: st=None
    if st and _decor_n(st)>_decor_n(t) and _decor_plain(st)==_decor_plain(t): return None
    return t

def mtef_to_latex(b):
    """MTEF (OLE hoac WMF) -> (tex, flags). Moi cho goi bo giai ma phai qua ham nay (xu ly ca TeX Input Language)."""
    t=tex_input(b)
    if t is not None: return t,['tex_input']
    p=Parser(b).parse(); tex=tcvn3_text(clean(latex(p.ast()))); return tex,flags(tex)

# [10d] LT10: chu trong \text{} go bang font TCVN3 (.VnTime) -> 'BiÓu thøc kh«ng ®èi xøng'. Doi sang Unicode khi \text{}
# co ky tu dac trung TCVN3 va khong co chu Viet Unicode dung san.
_TCVN3 = dict(zip('µ¸¶·¹¨»¾¼½Æ©ÇÊÈÉË®ÌÐÎÏÑªÒÕÓÔÖ×ÝØÜÞßãáâä«åèæçé¬êíëìîïóñòô\u00adõøö÷ùúýûüþ¡¢§£¤¥¦',
                  'àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵĂÂĐÊÔƠƯ'))
_TCVN3_MANH = set('µ¶·¹¨»¾¼½Æ©ÇÊÈÉË®ÌÐÎÏÑªÒÕÓÔÖ×ØÜÞß«åæçé¬êëìîïñòô\u00adõøö÷ùûüþ¡¢§£¤¥¦')
_VN_UNI = re.compile('[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]', re.I)
def tcvn3_text(tex):
    def f(m):
        t = m.group(1)
        if any(c in _TCVN3_MANH for c in t) and not _VN_UNI.search(t): t = ''.join(_TCVN3.get(c, c) for c in t)
        return r'\text{' + t + '}'
    return re.sub(r'\\text\{([^{}]*)\}', f, tex)

def convert_formula(ole):
    return mtef_to_latex(eqbody(ole))

PRE=r'''\documentclass[12pt,a4paper]{article}
\usepackage[margin=2cm]{geometry}
\usepackage{fontspec}
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\IfFontExistsTF{Liberation Serif}{\setmainfont{Liberation Serif}}{\setmainfont{Latin Modern Roman}}}
\usepackage{amsmath,amssymb,mathtools,mathrsfs}
\usepackage{graphicx}
\usepackage{enumitem}
\usepackage[export]{adjustbox}
\usepackage{longtable,booktabs,array,calc,diagbox}
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\setkeys{Gin}{max width=\linewidth,keepaspectratio}
\providecommand{\tightlist}{}
\def~{ }% [3.2B] walk.py ghi moi dau cach cua Word la ~ (giu dau cach lien tiep); dinh nghia lai de van xuong dong duoc
\begin{document}
'''
# (ham main() cu dung pandoc da bi thay boi walk.py + run_all.py; ban day du xem claude/converter/mtef_conv.py trong project)
