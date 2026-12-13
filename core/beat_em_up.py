"""Data-driven reference combat rules, independent of game art.
Native game implementation is kept in the source-reference adapter.
"""
from dataclasses import dataclass

@dataclass
class Fighter:
    hp:int
    x:int
    y:int
    facing:int=1
    attack_range:int=12
    depth:int=12
    invulnerable:bool=False
    jumping:bool=False
    boss:bool=False
    berserker:bool=False
    hits:int=0
    guard:int=0
    counters:int=0
    retreat:int=0
    walk:int=0
    recovery:bool=False
    def move(self,dx,dy,others=(),bounds=(0,255,0,191),spacing=(8,8)):
        if self.hp<=0 or self.guard: return False
        nx=max(bounds[0],min(bounds[1],self.x+dx))
        ny=max(bounds[2],min(bounds[3],self.y+dy))
        if (nx,ny)==(self.x,self.y) or any(
            o is not self and o.hp>0 and abs(o.x-nx)<spacing[0] and abs(o.y-ny)<spacing[1]
            for o in others):
            self.walk=0; return False
        self.x,self.y=nx,ny
        if dx: self.facing=1 if dx>0 else -1
        self.walk=self.walk%4+1
        return True
    def damage(self,amount,special=False):
        if amount<=0 or self.hp<=0 or self.invulnerable or (self.guard and not special):
            return False
        self.hp=max(0,self.hp-amount)
        self.recovery=True; self.walk=0
        if not self.hp: self.guard=self.counters=0; return True
        if special: self.guard=self.counters=self.hits=0; return True
        self.hits+=1
        if (self.boss and self.hits>=3) or (self.berserker and self.hits>=2):
            self.guard=1; self.counters=1 if self.boss else 2
        return True
    def can_hit(self,target):
        return (self.hp>0 and target.hp>0 and not target.invulnerable
                and not target.jumping and 0<=(target.x-self.x)*self.facing<=self.attack_range
                and abs(target.y-self.y)<=self.depth)
    def counter(self,target,base_damage):
        if not self.guard or not self.counters: return False
        hit=self.can_hit(target) and target.damage(base_damage+(3 if self.berserker else 0))
        self.counters-=1
        if not self.counters: self.guard=self.hits=0
        return hit

@dataclass
class Pickup:
    kind:str
    x:int
    y:int
    active:bool=False
    used:bool=False
    def break_crate(self,actor):
        if self.active or self.used or actor.hp<=0 or actor.jumping: return False
        if not 0<=(self.x-actor.x)*actor.facing<=actor.attack_range or abs(self.y-actor.y)>actor.depth: return False
        self.active=True; return True
    def collect(self,actor,max_hp=32,amount=16):
        if not self.active or self.used or actor.jumping or actor.hp<=0: return None
        if abs(actor.x-self.x)>4 or abs(actor.y-self.y)>4: return None
        if self.kind not in ("health","burst"): raise ValueError("unknown pickup")
        self.used=True; self.active=False
        if self.kind=="health":
            actor.hp=min(max_hp,actor.hp+amount); return 0
        return 3

class Campaign:
    """Transport-independent room gate; no fixed five-level assumption."""
    def __init__(self,rooms):
        self.rooms=tuple(tuple(r) for r in rooms)
        if not self.rooms or any(not r or any(n<0 for n in r) for r in self.rooms):
            raise ValueError("invalid campaign")
        self.phase=self.room=0; self.finished=False
    def advance(self,remaining,active):
        if self.finished or remaining or active: return False
        self.room+=1
        if self.room==len(self.rooms[self.phase]):
            self.room=0; self.phase+=1
            if self.phase==len(self.rooms): self.finished=True
        return True
