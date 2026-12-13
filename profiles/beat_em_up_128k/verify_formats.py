#!/usr/bin/env python3
"""Byte-for-byte comparison of new codecs with the original five phase banks."""
import ast, json, pathlib, struct, sys, importlib.util
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from core.cent128 import compact_map,encode_sprite,encode_ay,decode_ay,pack_intro
from core.z80.zx128.fdc_emit import emit_fdc
from core.dsk128 import build_dsk

def verify(src):
    total=0
    for phase in range(1,6):
        p=src/f"FASE{phase}"
        manifest=json.loads((p/"bancos/MANIFEST.json").read_text())
        banks={int(k):(p/f"bancos/BANK_{k}.bin").read_bytes() for k in manifest["banks"]}
        raw=(p/"assets/street/MAP.bin").read_bytes()
        ids=struct.unpack("<"+"H"*(len(raw)//2),raw)
        rows=[ids[i:i+128] for i in range(0,len(ids),128)]
        packed,_=compact_map(rows)
        attr=p/"assets/street/ATTR_TOP.bin"
        # Phase 4/5 append scenery attributes before the compressed title.
        expected=packed+(attr.read_bytes() if phase>=4 else b"")
        assert expected==banks[0][manifest["map"]-0xc000:manifest["title"]-0xc000],("map",phase)
        for key,(bank,address) in manifest["frames"].items():
            actor,pose,face,shift=key.split("/")
            d=p/"assets"/actor
            m=json.loads((d/"frames.json").read_text())
            f=next(f for f in m["frames"] if f["name"]==pose+"_"+face)
            o,n=f["offset"],f["size"]
            ink=(d/"SPRITES.bin").read_bytes()[o:o+n]
            mask=(d/"MASKS_AND.bin").read_bytes()[o:o+n]
            record=encode_sprite(ink,mask,m["width"],int(shift))
            offset=address-(0xa200 if bank==2 else 0xc000)
            assert record==banks[bank][offset:offset+len(record)],(phase,key)
            total+=1
    print("PASS",total,"sprite records and five compact maps byte-identical")
    for song in sorted((src/"BSO_AY").glob("*.bin")):
        if not song.name[:2].isdigit(): continue
        data=song.read_bytes()
        t,d,i=encode_ay(data[o:o+11] for o in range(0,len(data),11))
        assert decode_ay(t,d,i)==data,song
    print("PASS original AY stream round trips")
    # Execute only the pinned original assembler and emitter definitions.
    orig=(src/"DSK_FASTLOADER/build_dsk.py").read_text()
    namespace={}
    exec((src/"DSK_FASTLOADER/asm.py").read_text(),namespace)
    namespace.update(zip(("NZ","Z","NC","CY","M","P"),(0xc2,0xca,0xd2,0xda,0xfa,0xf2)))
    node=next(n for n in ast.parse(orig).body if isinstance(n,ast.FunctionDef) and n.name=="fdc")
    exec(ast.get_source_segment(orig,node),namespace)
    for base in (0x9000,0xb900):
        a=namespace["Asm"](base);namespace["fdc"](a)
        actual,labels=emit_fdc(base)
        assert actual==a.finish() and labels==a.labels
    print("PASS native FDC isolated emitter byte-identical at two origins")
    # Independent generic disk writer against the original disk sectors.
    disk=src/"DSK_FASTLOADER"
    raw=(disk/"60CENT_V0.28_FASTLOADER_720K.dsk").read_bytes()
    index=json.loads((disk/"DISK_INDEX.json").read_text())
    sectors=[raw[256+t*4864+256+j*512:256+t*4864+256+(j+1)*512] for t in range(160) for j in range(9)]
    blocks=[]
    for b in index["blocks"]:
        start=b["sector_index"];n=b["length"]
        blocks.append((b["name"],b"".join(sectors[start:start+(n+511)//512])[:n]))
    rebuilt,_=build_dsk(sectors[0],sectors[1]+sectors[2],blocks,raw[34:48])
    assert rebuilt==raw
    print("PASS generic DSK writer reproduces original image byte-for-byte")
if __name__=="__main__":verify(pathlib.Path(sys.argv[1]))
