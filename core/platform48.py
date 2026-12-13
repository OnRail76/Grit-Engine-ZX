"""ENCOFREITOR 48K: exact map patches, RLE, differential cells and reference movement."""
from itertools import groupby
from dataclasses import dataclass
from core.formats import screen_addr

CELLS=768
JUMP_ARC=(5,9,13,16,19,21,23,24,24,23,21,19,16,13,9,5,0)

def encode_patch(previous,current):
    previous,current=bytes(previous),bytes(current)
    if len(previous)!=CELLS or len(current)!=CELLS: raise ValueError("32x24 map required")
    out=bytearray(); off=0
    while off<CELLS:
        if previous[off]==current[off]: off+=1; continue
        v=current[off]; end=off+1
        while end<CELLS and end-off<256 and previous[end]!=current[end] and current[end]==v: end+=1
        n=end-off
        if n>=2: out.extend((off>>8,off&255,v,n-1))
        else: out.extend((128|(off>>8),off&255,v))
        off=end
    out.append(255)
    return bytes(out)

def apply_patch(previous,patch):
    out=bytearray(previous); p=0
    if len(out)!=CELLS: raise ValueError("32x24 map required")
    while p<len(patch):
        h=patch[p];p+=1
        if h==255:
            if p!=len(patch): raise ValueError("trailing patch data")
            return bytes(out)
        if h&0x7c or p+2>len(patch): raise ValueError("invalid patch")
        off=((h&3)<<8)|patch[p];v=patch[p+1];p+=2
        n=1
        if not h&128:
            if p>=len(patch): raise ValueError("truncated run")
            n=patch[p]+1;p+=1
            if n<2: raise ValueError("invalid run")
        if off+n>CELLS: raise ValueError("patch outside map")
        out[off:off+n]=bytes([v])*n
    raise ValueError("missing patch terminator")

def pack_stages(base,stages):
    pool=[];indices=[];previous=bytes(base)
    for stage in stages:
        patch=encode_patch(previous,stage)
        if patch not in pool: pool.append(patch)
        indices.append(pool.index(patch));previous=bytes(stage)
    return pool,indices

class Terrain:
    """Independent collision terrain; actors/HUD only overlay display maps."""
    def __init__(self,base,pool,indices):
        self.base=bytes(base);self.pool=tuple(pool);self.indices=tuple(indices)
        if len(self.base)!=CELLS or any(not 0<=i<len(pool) for i in indices): raise ValueError("terrain")
        self.state=-1;self.map=self.base
    def select(self,state):
        if not 0<=state<len(self.indices): raise ValueError("stage")
        if state<self.state: self.state=-1;self.map=self.base
        while self.state<state:
            self.state+=1;self.map=apply_patch(self.map,self.pool[self.indices[self.state]])
        return self.map

def rle(data):
    out=bytearray()
    for v,g in groupby(bytes(data)):
        n=sum(1 for _ in g)
        while n:
            k=min(n,255);out.extend((k,v));n-=k
    out.append(0);return bytes(out)

def unrle(data,size):
    out=bytearray();p=0
    while p<len(data):
        n=data[p];p+=1
        if not n:
            if p!=len(data) or len(out)!=size: raise ValueError("RLE length")
            return bytes(out)
        if p>=len(data) or len(out)+n>size: raise ValueError("RLE bounds")
        out.extend(bytes([data[p]])*n);p+=1
    raise ValueError("missing RLE terminator")

def screen_dictionary(screens):
    bank=[];maps=[]
    for scr in screens:
        if len(scr)!=6912: raise ValueError("SCR size")
        ids=[]
        for y in range(24):
            for x in range(32):
                tile=bytes(scr[screen_addr(y*8+j,x)-0x4000] for j in range(8))+bytes([scr[6144+y*32+x]])
                if tile not in bank:
                    if len(bank)>=256: raise ValueError("8-bit dictionary full")
                    bank.append(tile)
                ids.append(bank.index(tile))
        maps.append(bytes(ids))
    return bank,maps

def draw_dictionary(bank,ids,screen=None,old=None):
    if len(ids)!=CELLS or old is not None and len(old)!=CELLS: raise ValueError("map size")
    if any(i>=len(bank) or len(bank[i])!=9 for i in ids): raise ValueError("tile")
    if old is not None and screen is None: raise ValueError("old map requires existing screen")
    buf=bytearray(6912 if screen is None else screen)
    if len(buf)!=6912: raise ValueError("screen size")
    dirty=[]
    for i,k in enumerate(ids):
        if old is not None and old[i]==k: continue
        y,x=divmod(i,32);t=bank[k]
        for j in range(8): buf[screen_addr(y*8+j,x)-0x4000]=t[j]
        buf[6144+i]=t[8];dirty.append(i)
    return bytes(buf),dirty

@dataclass
class Lift:
    x:int
    top:int
    bottom:int
    y:int
    direction:int=-1
    wait:int=24
    tick:int=0
    def step(self,feet=None,jumping=False):
        if self.wait: self.wait-=1;return feet
        self.tick+=1
        if self.tick<6:return feet
        self.tick=0
        aboard=feet is not None and not jumping and abs(feet[0]-self.x)<=1 and feet[1]==self.y
        self.y+=self.direction
        if self.y==self.top:self.direction=1;self.wait=30
        elif self.y==self.bottom:self.direction=-1;self.wait=30
        elif self.y in (10,13,16,19):self.wait=24
        return (feet[0],self.y) if aboard else feet

class EdgeInput:
    def __init__(self):self.fire=self.down=False
    def update(self,fire,down,ladder_down=False,supported=True,jumping=False):
        jump=bool(fire and not self.fire)
        action=bool(down and not self.down and not ladder_down and supported and not jumping)
        self.fire=bool(fire);self.down=bool(down)
        return jump,action

class Collectibles:
    """Collected items survive a life loss, but not reset of level."""
    def __init__(self,points):
        self.initial=frozenset(map(tuple,points));self.remaining=set(self.initial)
    def pick(self,feet,supported=True,airborne=False):
        p=tuple(feet)
        if supported and not airborne and p in self.remaining:
            self.remaining.remove(p);return True
        return False
    @property
    def exit_open(self):return not self.remaining

def far_edge(player_x,width=32):
    if not 0<=player_x<width:raise ValueError("player position")
    return (width-1,-1) if player_x<width//2 else (0,1)

def fall_is_lethal(origin,landing,threshold=6):
    return landing-origin>=threshold

def stack_place(x,width,support_x,support_width,perfect_run=0,center_variant=False):
    """Original overlap, clipped width, partial/perfect score and five-hit bonus."""
    if min(width,support_width)<=0 or not 0<=perfect_run<5:raise ValueError("stack")
    left=max(x,support_x);right=min(x+width,support_x+support_width)
    if right<=left:return None,0,0
    placed=right-left
    perfect=placed==width and (not center_variant or width==support_width or left==support_x+1)
    if not perfect:return (left,placed),250,0
    n=perfect_run+1
    return (left,placed),500+(2500 if n==5 else 0),n%5

def multi_hit_score(values,streak):
    """Original minigame multiplier and multi-hit bonus, saturating caller score."""
    values=list(values)
    if streak<0 or any(v<0 for v in values):raise ValueError("score")
    if not values:return 0,0
    n=streak+1
    multiplier=5 if n>=10 else 3 if n>=5 else 2 if n>=3 else 1
    return sum(values)*multiplier+(1000 if len(values)>=2 else 0),n

def drop_result(delta):
    """Original crane alignment: perfect <=2px, success <=8px, miss penalties."""
    d=abs(delta)
    return ("perfect",0) if d<=2 else ("valid",0) if d<=8 else ("miss",3 if d<=12 else 5)
