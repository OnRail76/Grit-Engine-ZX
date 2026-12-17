"""Three-channel AY effects arbitration model; feed to GRIT SKW ay_delta.
Not a native driver. No borrowed music, instrument data or effect presets.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Effect:
    period:int
    volume:int
    ticks:int
    priority:int=0
    noise:int|None=None
    tone:bool=True
    def __post_init__(self):
        if not (1<=self.period<=4095 and 0<=self.volume<=15 and 1<=self.ticks<=65535 and 0<=self.priority<=255):
            raise ValueError("invalid effect")
        if self.noise is not None and not 0<=self.noise<=31:
            raise ValueError("invalid noise")

class EffectsPool:
    """Slots ordered A,B,C. Free slot first; preempt oldest lowest-priority
    effect only if new priority is higher. Noise generator shared: highest
    priority noise effect wins; other active effects use tone only.
    Music channels not occupied by effects retain their register settings.
    """
    def __init__(self):
        self.slots=[None,None,None];self.serial=0
    def trigger(self,e):
        if not isinstance(e,Effect):raise ValueError("expected Effect")
        free=next((i for i,s in enumerate(self.slots) if s is None),None)
        if free is None:
            free=min(range(3),key=lambda i:(self.slots[i][0].priority,self.slots[i][2]))
            if e.priority<=self.slots[free][0].priority:return None
        self.serial+=1;self.slots[free]=(e,e.ticks,self.serial)
        return free
    def frame(self,music):
        if len(music)!=14:raise ValueError("14 AY registers")
        out=bytearray(music)
        candidates=[(s[0].priority,s[2],i,s[0].noise) for i,s in enumerate(self.slots) if s is not None and s[0].noise is not None]
        owner=None
        if candidates:
            _,_,owner,noise=max(candidates);out[6]=noise
        for i,s in enumerate(self.slots):
            if s is None:continue
            e,left,serial=s
            out[2*i]=e.period&255;out[2*i+1]=(e.period>>8)&15;out[8+i]=e.volume
            if e.tone:out[7]&=~(1<<i)
            else:out[7]|=1<<i
            if i==owner:out[7]&=~(1<<(i+3))
            else:out[7]|=1<<(i+3)
        return bytes(out)
    def tick(self):
        for i,s in enumerate(self.slots):
            if s is None:continue
            e,left,serial=s
            self.slots[i]=(e,left-1,serial) if left>1 else None
