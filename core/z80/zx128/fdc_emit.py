"""Original 60 CENT V0.28 uPD765 core, isolated from game-specific service.
Credit: Tony C. Ware / ChatGPT. Source: DSK_FASTLOADER/build_dsk.py and asm.py.
Requires +3 normal paging, DI, fixed bank2 code/stack, scratch 6000..71ff.
Does not implement a complete bootable disk service alone.
"""
import struct
NZ,Z,NC,CY,M,P=0xc2,0xca,0xd2,0xda,0xfa,0xf2

class Asm:
 def __init__(s,base=0x8000):s.base=base;s.b=bytearray();s.labels={};s.fix=[]
 def emit(s,*a):s.b.extend(a)
 def label(s,n):assert n not in s.labels,n;s.labels[n]=s.base+len(s.b)
 def word(s,x):
  if isinstance(x,str):s.fix.append((len(s.b),x));x=0
  s.b.extend(struct.pack('<H',x))
 def op(s,o,x):s.emit(o);s.word(x)
 def jp(s,l,c=0xc3):s.op(c,l)
 def call(s,l,c=0xcd):s.op(c,l)
 def lda(s,l):s.op(0x3a,l)
 def sta(s,l):s.op(0x32,l)
 def hl(s,l):s.op(0x21,l)
 def de(s,l):s.op(0x11,l)
 def bc(s,l):s.op(0x01,l)
 def ix(s,l):s.emit(0xdd,0x21);s.word(l)
 def ldh(s,l):s.op(0x2a,l)
 def sth(s,l):s.op(0x22,l)
 def set(s,l,v):s.emit(0x3e,v);s.sta(l)
 def data(s,x):s.b.extend(x)
 def finish(s):
  for p,l in s.fix:struct.pack_into('<H',s.b,p,s.labels[l])
  return bytes(s.b)

def fdc(a, boot_mode=False):
 E,L,J,C,A,S,H,D,B,SET=a.emit,a.label,a.jp,a.call,a.lda,a.sta,a.hl,a.de,a.bc,a.set
 L('send');E(0xc5,0xd5,0xe5,0x5f);H(0);B(0x2ffd)
 L('send_wait');E(0xed,0x78,0xe6,0xc0,0xfe,0x80);J('send_ok',Z);E(0x2b,0x7c,0xb5);J('send_wait',NZ);J('fatal')
 L('send_ok');E(0x06,0x3f,0x7b,0xed,0x79);E(0,0,0,0,0,0,0,0,0,0);E(0xe1,0xd1,0xc1,0xc9)
 L('recv');E(0xc5,0xe5);H(0);B(0x2ffd)
 L('recv_wait');E(0xed,0x78,0xe6,0xc0,0xfe,0xc0);J('recv_ok',Z);E(0x2b,0x7c,0xb5);J('recv_wait',NZ);J('fatal')
 L('recv_ok');E(0x06,0x3f,0xed,0x78);E(0,0,0,0,0,0,0,0,0,0,0xe1,0xc1,0xc9)
 L('delay');E(0xc5);L('delay_loop');E(0x0b,0x78,0xb1);J('delay_loop',NZ);E(0xc1,0xc9)
 L('motor_on');A('motor');E(0xb7,0xc0);B(0x1ffd);E(0x3e,0x0c,0xed,0x79);B(0);C('delay');C('delay');SET('motor',1)
 for val in (3,0xdf,3):E(0x3e,val);C('send')
 E(0xc9)
 L('motor_off');B(0x1ffd);E(0x3e,4,0xed,0x79,0xaf);S('motor');E(0xc9)
 if not boot_mode:
  L('seek');A('cylinder');E(0x47);A('current');E(0xb8,0xc8)
  E(0x3e,0x0f);C('send');E(0xaf);C('send');A('cylinder');C('send');SET('seek_tries',120)
  L('sense_loop');B(700);C('delay');E(0x3e,8);C('send');C('recv');E(0xfe,0x80);J('sense_again',Z);S('st0');C('recv');E(0x47);A('cylinder');E(0xb8);J('sense_again',NZ);A('st0');E(0xe6,0xf8,0xfe,0x20);J('sense_again',NZ);A('cylinder');S('current');B(1500);C('delay');E(0xc9)
  L('sense_again');A('seek_tries');E(0x3d);S('seek_tries');J('sense_loop',NZ);J('fatal')
 L('read_group');A('track');E(0xe6,1);S('head');A('track');E(0xcb,0x3f);S('cylinder');
 if not boot_mode:C('seek')
 E(0x3e,0x46);C('send');A('head');E(0x87,0x87);C('send');A('cylinder');C('send');A('head');C('send');A('sector');C('send');E(0x3e,2);C('send');A('eot');C('send');E(0x3e,0x2a);C('send');E(0x3e,0xff);C('send')
 a.ldh('buffer');B(0x2ffd);D(0)
 L('transfer');E(0xed,0x78);J('transfer_ready',M);E(0x1b,0x7a,0xb3);J('transfer',NZ);J('fatal')
 L('transfer_ready');E(0xcb,0x6f);J('result',Z);E(0x06,0x3f,0xed,0x78,0x77,0x23,0x06,0x2f);J('transfer')
 L('result');a.sth('received');C('recv');S('st0');C('recv');S('st1');C('recv');S('st2');E(0x06,4);L('result_tail');C('recv');E(0x05);J('result_tail',NZ)
 A('st0');E(0xe6,0xb8);J('bad',NZ);A('st1');E(0xe6,0x7f);J('bad',NZ);A('st2');E(0xb7);J('bad',NZ);a.ldh('expected');E(0xeb);a.ldh('received');E(0x7c,0xba);J('bad',NZ);E(0x7d,0xbb);J('bad',NZ);E(0x37,0xc9)
 L('bad');E(0xaf,0xc9)
 L('fatal');C('motor_off');E(0x3e,2,0xd3,0xfe);L('fatal_loop');J('fatal_loop')
 for name,val in [('motor',0),('current',0),('cylinder',0),('head',0),('track',0),('sector',2),('eot',3),('seek_tries',0),('st0',0),('st1',0),('st2',0)]:L(name);E(val)
 for name,val in [('buffer',0x6000),('expected',0x6400),('received',0)]:L(name);a.word(val)

def emit_fdc(base=0xb900):
    if not 0x8000<=base<0xc000: raise ValueError("fixed bank2 origin required")
    a=Asm(base);fdc(a);b=a.finish()
    if base+len(b)>0xc000: raise ValueError("FDC outside fixed bank2")
    return b,dict(a.labels)
