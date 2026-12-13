"""Circus Tony reference utilities, independent of character or artwork."""
from dataclasses import dataclass

def xor_preshift16(frame):
    if len(frame)!=48 or any(frame[i] for i in range(2,48,3)):raise ValueError("16x16 frame with zero pad required")
    result=[]
    for shift in range(8):
        result.append(b"".join((int.from_bytes(frame[i:i+3],"big")>>shift).to_bytes(3,"big") for i in range(0,48,3)))
    return b"".join(result)

def rank_insert(table,score):
    if len(table)!=5 or any(not 0<=x<=65535 for x in (*table,score)) or sorted(table,reverse=True)!=list(table):
        raise ValueError("rank table")
    return sorted([*table,score],reverse=True)[:5]

def combo_points(base,combo):
    if not 0<=base<=255 or not 0<=combo<=5:raise ValueError("combo")
    combo=min(5,combo+1)
    return min(255,base*combo),combo

def spawn_allowed(active,lane,cost,phase,hard=0,loop=0,boss=False):
    """Deterministic subset of original director: pool count, lanes, danger budget.
    Active items carry weight, lane, entry flag; pickups excluded by caller.
    Random selection, repeated-lane/type rejection and event bursts are upstream.
    """
    if lane not in (0,1,2) or min(cost,phase,hard,loop)<0:raise ValueError("director")
    return (len(active)<(3 if boss else 5)
            and not any(a["entry"] and a["lane"]==lane for a in active)
            and sum(a["weight"] for a in active)+cost<=3+phase//2+hard+loop)

@dataclass
class DescendingShots:
    capacity:int=3
    bottom:int=18
    def __post_init__(self):
        if self.capacity<1 or self.bottom<2:raise ValueError("shot pool")
        self.shots=[]
    def spawn(self,column,row=1):
        if not 0<=column<32 or not 1<=row<self.bottom:raise ValueError("shot")
        if len(self.shots)>=self.capacity:return False
        self.shots.append((column,row));return True
    def tick(self,player_x,invulnerable=False):
        hits=0;live=[]
        for col,row in self.shots:
            row+=1
            if row>=self.bottom:
                if not invulnerable and abs(player_x+8-col*8)<=8:hits+=1
            else:live.append((col,row))
        self.shots=live
        return hits

def runner_crossing(old_x,new_x,jump_timer,chain,threshold=41):
    """One crossing per obstacle, original jump window [7,23)."""
    if not new_x<threshold<=old_x:return None,chain,0
    if 7<=jump_timer<23:
        chain=min(chain+1,30);return True,chain,10*(chain+4)
    return False,0,0

def giant_period(boss_index,hard=False):
    """Original projectile update interval, in logic ticks."""
    return max(1,5-min(max(boss_index-1,0),2)-int(bool(hard)))
