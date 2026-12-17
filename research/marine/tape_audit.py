"""Audit local tape structure without dumping names or payloads."""
import collections,functools,operator,hashlib,json,sys
from pathlib import Path
def audit(path):
    d=Path(path).read_bytes();p=0;blocks=[]
    while p<len(d):
        if p+2>len(d):raise ValueError("truncated length")
        n=int.from_bytes(d[p:p+2],'little');p+=2
        if n<2 or p+n>len(d):raise ValueError("truncated block")
        blocks.append(d[p:p+n]);p+=n
    records=[b for b in blocks if len(b)==36]
    ids=[int.from_bytes(b[-3:-1],'little') for b in records]
    runs=[]
    for n in ids:
        if runs and n==runs[-1][-1]+1:runs[-1][-1]=n
        else:runs.append([n,n])
    return {'size' :len(d),'sha256':hashlib.sha256(d).hexdigest(),
            'blocks':len(blocks),'lengths':dict(collections.Counter(map(len,blocks))),
            'checksum_errors':sum(functools.reduce(operator.xor,b,0)!=0 for b in blocks),
            'numbered_records':len(records),'record_id_unique':len(set(ids))==len(ids),'record_id_ranges':runs}
if __name__=='__main__':print(json.dumps([audit(p) for p in sys.argv[1:]],indent=2))
