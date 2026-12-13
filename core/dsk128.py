"""CPCEMU standard DSK transport builder; boot and service are caller supplied."""
import struct
from hashlib import sha256

def build_dsk(boot,service,blocks,creator=b"GRIT ZX 128K"):
    if len(boot)!=512 or sum(boot)&255!=3 or len(service)!=1024:
        raise ValueError("invalid boot/service")
    sectors=[boot,service[:512],service[512:]]
    index=[]
    for name,data in blocks:
        data=bytes(data)
        if not data: raise ValueError("empty block")
        index.append(dict(name=name,sector_index=len(sectors),length=len(data),sha256=sha256(data).hexdigest()))
        sectors.extend(data[i:i+512].ljust(512,b"\0") for i in range(0,len(data),512))
        if len(sectors)>1440: raise ValueError("720KiB capacity exceeded")
    used=len(sectors)
    sectors.extend([b"\xe5"*512]*(1440-used))
    hdr=bytearray(256); sig=b"MV - CPCEMU Disk-File\r\nDisk-Info\r\n"
    hdr[:len(sig)]=sig; hdr[34:48]=creator[:14].ljust(14,b" ")
    hdr[48:52]=bytes((80,2))+struct.pack("<H",4864)
    out=bytearray(hdr)
    for t in range(160):
        c,h=divmod(t,2)
        th=bytearray(256); th[:12]=b"Track-Info\r\n"; th[16:18]=bytes((c,h))
        th[19:24]=bytes((2,2,9,0x52,0xe5))
        for j in range(9): th[24+8*j:32+8*j]=bytes((c,h,j+1,2,0,0,0,0))
        out.extend(th); out.extend(b"".join(sectors[t*9:t*9+9]))
    return bytes(out),dict(geometry=[80,2,9,512],used_sectors=used,blocks=index)
