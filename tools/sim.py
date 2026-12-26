"""Runs the real game program without a PC-98: a processor emulator (pip install unicorn) plus the few machine parts the
game uses (disk reads/writes, keyboard, screen memory, palette). Needs no ROM files, no window, about 10x real time.
Good for: does the English fit, does a scene run, what is on screen as text. NOT a proof for a real PC-98 or its timing, no
sound: confirm important things in the real emulator.

  python -X utf8 tools/sim.py NAME DISK1 DISK2 STEP [STEP ...]     (DISK = file, or jp1 jp2 en1 en2)
Steps: run:N (frames) | key:K (N1-N9 = number pad, Space, Esc) | shot:NAME (work/sim/NAME_*.png and the text) | text"""
import collections, os, random, struct, sys
import numpy as np
from PIL import Image
from unicorn import *
from unicorn.x86_const import *
import disk, game
FONT = np.array(Image.open(game.FONT).convert('L')) < 128 if os.path.exists(game.FONT) else None
if FONT is not None and FONT.mean() > .5: FONT = ~FONT
KEYS = dict(Space=0x34, Esc=0, N0=0x4e, N1=0x4a, N2=0x4b, N3=0x4c, N4=0x46, N5=0x47, N6=0x48, N7=0x42, N8=0x43, N9=0x44)
class Sim:
    def __init__(s,disk1,disk2,opn=False,seed=1):
        random.seed(seed)
        s.u=u=Uc(UC_ARCH_X86,UC_MODE_16); u.mem_map(0,0x110000)
        s.dk=[bytearray(b''.join(d.track(t) for t in range(154))) for d in (disk1,disk2)]; s.log=[];s.pal=[0x37,0x15,0x26,0x04];s.ports=collections.Counter();s.kq=[];s.opn=opn;s.lastk=0;s.fault=None;s.t=0
        u.mem_write(0x501,b'\x07')
        for v in range(256): u.mem_write(v*4,struct.pack('<HH',0x0,0xF000)) 
        u.mem_write(0xF0000,b'\xcf')
        for c,sg in((55,0),(56,0x3400)): u.mem_write(0x3000+sg,bytes(s.sec(0,c,0,1,0x3400)))
        for r in(UC_X86_REG_CS,UC_X86_REG_DS,UC_X86_REG_ES,UC_X86_REG_SS): u.reg_write(r,0x300)
        u.reg_write(UC_X86_REG_SP,0xfe); u.reg_write(UC_X86_REG_EFLAGS,0x202)
        s.pc=0x3000
        u.hook_add(UC_HOOK_INTR,s.intr); u.hook_add(UC_HOOK_INSN,s.inp,None,1,0,UC_X86_INS_IN); u.hook_add(UC_HOOK_INSN,s.out,None,1,0,UC_X86_INS_OUT)
    def sec(s,d,c,h,r,n):
        t=c*2+h; o=(3328+(t-1)*6656 if t else 0)+(r-1)*256; return s.dk[d][o:o+n]
    def intr(s,u,no,_):
        ax=u.reg_read(UC_X86_REG_AX)
        fl=u.reg_read(UC_X86_REG_EFLAGS)
        if no==0x1b:
            cx,dx,bx=(u.reg_read(r) for r in(UC_X86_REG_CX,UC_X86_REG_DX,UC_X86_REG_BX)); a=(u.reg_read(UC_X86_REG_ES)<<4)+u.reg_read(UC_X86_REG_BP)
            f=ax>>8; d=ax&3
            if f&0xf in(5,6): assert a>>16==(a+bx-1)>>16,('disk access crosses a 64 KB line',hex(a),hex(bx))
            if f&0xf==6: b=s.sec(d,cx&255,dx>>8,dx&255,bx); u.mem_write(a,bytes(b)); s.log.append(('R',d,(cx&255)*2+(dx>>8),dx&255,bx//256,hex(a)))
            elif f&0xf==5: s.log.append(('W',d,(cx&255)*2+(dx>>8),dx&255,bx//256,hex(a))); t=(cx&255)*2+(dx>>8); o=(3328+(t-1)*6656 if t else 0)+((dx&255)-1)*256; s.dk[d][o:o+bx]=u.mem_read(a,bx)
            u.reg_write(UC_X86_REG_AX,ax&255); u.reg_write(UC_X86_REG_EFLAGS,fl&~1)
        elif no==0x18: u.reg_write(UC_X86_REG_AX,ax&0xff00)
    def inp(s,u,p,sz,_):
        s.ports[('i',p)]+=1
        if p==0x73: return random.randrange(256)
        if p==0x41: return s.lastk
        if p==0x43: return 0x02
        if p==0x188: return 0
        if p==0x18a: return 0x17 if s.opn else 0xff
        return 0
    def out(s,u,p,sz,v,_):
        s.ports[('o',p)]+=1
        if p in(0xa8,0xaa,0xac,0xae): s.pal[(p-0xa8)//2]=v&255
    def irq(s,vec):
        u=s.u; ip,cs=struct.unpack('<HH',u.mem_read(vec*4,4))
        if cs==0xF000: return
        fl=u.reg_read(UC_X86_REG_EFLAGS)
        if not fl&0x200: return
        sp=u.reg_read(UC_X86_REG_SP); ss=u.reg_read(UC_X86_REG_SS)
        c0=u.reg_read(UC_X86_REG_CS)
        for w in(fl&0xffff,c0,s.pc-(c0<<4)): sp=(sp-2)&0xffff; u.mem_write((ss<<4)+sp,struct.pack('<H',w&0xffff))
        u.reg_write(UC_X86_REG_SP,sp); u.reg_write(UC_X86_REG_EFLAGS,fl&~0x200); u.reg_write(UC_X86_REG_CS,cs); s.pc=(cs<<4)+ip
    def frame(s,n=1,ins=60000):
        for _ in range(n):
            s.t+=1
            if s.kq and s.t%6==0: s.lastk=s.kq.pop(0); s.irq(9); s.step(3000)
            else: s.irq(0xa)
            s.step(ins)
            if s.fault: return
    def step(s,ins):
        try: s.u.emu_start(s.pc,0xFFFFF,count=ins)
        except UcError as e: s.fault=(str(e),hex(s.u.reg_read(UC_X86_REG_CS)),hex(s.u.reg_read(UC_X86_REG_IP)))
        s.pc=(s.u.reg_read(UC_X86_REG_CS)<<4)+s.u.reg_read(UC_X86_REG_IP)
    def key(s,k,hold=1): s.kq+= [k]*hold+[k|0x80]
    def shot(s,fn=None,text=True):
        P=[np.unpackbits(np.frombuffer(bytes(s.u.mem_read(a,32000)),np.uint8).reshape(400,80),axis=1) for a in(0xA8000,0xB0000,0xB8000)]
        i=P[0]+2*P[1]+4*P[2]; pal=np.zeros((8,3),np.uint8)
        for k,(hi,lo) in enumerate(((3,7),(1,5),(2,6),(0,4))):
            v=s.pal[k]
            for idx,c in((hi,v>>4),(lo,v&15)): pal[idx]=[255*(c>>1&1),255*(c>>2&1),255*(c&1)]
        im=np.repeat(pal[i][:200],2,axis=0)
        tv=np.frombuffer(bytes(s.u.mem_read(0xA0000,4000)),np.uint16).reshape(25,80); at=np.frombuffer(bytes(s.u.mem_read(0xA2000,4000)),np.uint16).reshape(25,80)
        im=im.copy(); txt=[]
        for y in range(25):
            l=''; x=0
            while x<80:
                w=int(tv[y,x])
                if w&0xff00:
                    hi=(w&0x7f)+0x20; lo=(w>>8)&0x7f
                    try: ch=(b'\x1b$B'+bytes([hi,lo])).decode('iso2022_jp')
                    except: ch='?'
                    l+=ch
                    if text and FONT is not None:
                        gx=(hi-0x20)*16; gy=lo*16; g=FONT[gy:gy+16,gx:gx+16]; c=at[y,x]
                        if g.shape==(16,16):
                            col=[255*(c>>6&1),255*(c>>7&1),255*(c>>5&1)]
                            r=im[y*16:y*16+16,x*8:x*8+16]; r[g]=col
                    x+=2
                else:
                    l+=chr(w) if 32<w<127 else ' '
                    if text and FONT is not None and 32<w<127:
                        g=FONT[0:16,w*8:w*8+8]; c=at[y,x]; im[y*16:y*16+16,x*8:x*8+8][g]=[255*(c>>6&1),255*(c>>7&1),255*(c>>5&1)]
                    x+=1
            txt.append(l.rstrip())
        if fn: Image.fromarray(im).save(fn)
        return [t for t in txt if t.strip()]

def open_disk(n, name):
    p = {'jp': None, 'en': os.path.join(game.WORK, 'test', f'bgc_en_{n}.d88')}.get(name[:2], name)
    return disk.Disk(n, open(p, 'rb').read() if p else None)
if __name__ == '__main__':
    name, a, b, *steps = sys.argv[1:]; g = Sim(open_disk(1, a), open_disk(2, b)); out = os.path.join(game.WORK, 'sim'); os.makedirs(out, exist_ok=True)
    for st in steps:
        k, _, v = st.partition(':')
        if k == 'run': g.frame(int(v))
        elif k == 'key': g.key(KEYS[v], 3); g.frame(60)
        elif k in ('shot', 'text'): print(f'--- {st}', *g.shot(os.path.join(out, f'{name}_{v}.png') if k == 'shot' else None), sep='\n')
        if g.fault: print('stopped:', g.fault); break
    w = [x for x in g.log if x[0] == 'W']
    if w: print('disk writes (drive, track, sector, sectors):', sorted({x[1:5] for x in w}))
