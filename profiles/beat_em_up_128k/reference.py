#!/usr/bin/env python3
"""Pin, import and exercise the original 60 CENT V0.28 reference locally.
Never uploads game assets. No edits to user ZIP or official GRIT Gold Master.
"""
import argparse, ast, hashlib, pathlib, shutil, subprocess, sys, tempfile, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
UP=ROOT/"upstream"/"60CENT_V0.28"
SHA="c7c9f09040c2dde10c5eb24c0a395c6bb63be567b3ad61b12de68ebd247bf68b"
PREFIX="FUENTES/60CENT_V0.28/"
TESTS=("test_shadow.py","test_walk17.py","test_director28.py","test_boss23.py","test_food20.py","test_music11.py","test_multicarga.py","test_blast18.py","test_loading.py","test_scooter11.py","test_sinclair.py","test_title16.py","test_intro21.py","test_stages.py")
def run(*args,cwd):
    subprocess.run([sys.executable,*map(str,args)],cwd=cwd,check=True)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def import_zip(path):
    if digest(path)!=SHA: raise ValueError("archive differs from approved source")
    if UP.exists(): raise FileExistsError(str(UP))
    UP.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=UP.parent) as temp:
        target=pathlib.Path(temp)/"source"; target.mkdir()
        with zipfile.ZipFile(path) as z:
            for member in z.infolist():
                if not member.filename.startswith(PREFIX): continue
                rel=pathlib.PurePosixPath(member.filename[len(PREFIX):])
                if member.is_dir(): continue
                if rel.is_absolute() or ".." in rel.parts: raise ValueError("unsafe archive path")
                dest=target.joinpath(*rel.parts); dest.parent.mkdir(parents=True,exist_ok=True)
                with z.open(member) as src,dest.open("xb") as dst: shutil.copyfileobj(src,dst)
        if not (target/"FASE1/src/build.py").is_file(): raise ValueError("source missing")
        (target/".grit-source-sha").write_text(SHA+"\n")
        target.rename(UP)
def validate():
    if (UP/".grit-source-sha").read_text().strip()!=SHA: raise ValueError("reference not imported")
def test():
    validate()
    # Historical V0.8 test is retained in the imported archive, but its
    # exact-font assertion fails on V0.28 (glyphs deliberately updated).
    # Run it separately when investigating history, not as a current gate.
    run(ROOT/"profiles/beat_em_up_128k/verify_formats.py",UP,cwd=ROOT)
    for t in TESTS: run(t,cwd=UP/"FASE1/src")
    with tempfile.TemporaryDirectory() as d:
        src=UP/"DSK_FASTLOADER"
        run(src/"build_dsk.py",UP,d,cwd=src)
        name="60CENT_V0.28_FASTLOADER_720K.dsk"
        if digest(pathlib.Path(d)/name)!=digest(src/name): raise ValueError("DSK differs")
        run(src/"test_dsk.py",UP,d,cwd=src)
def extract_fdc(dest):
    """Export exact source emitter, not the game-specific service/patcher.
    fdc() still requires compatible fixed scratch, normal +3 paging and DI.
    """
    validate()
    dest.mkdir(parents=True,exist_ok=True)
    source=(UP/"DSK_FASTLOADER/build_dsk.py").read_text()
    tree=ast.parse(source)
    fdc=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="fdc")
    text="from asm import Asm\nNZ,Z,NC,CY,M,P=0xc2,0xca,0xd2,0xda,0xfa,0xf2\n"+ast.get_source_segment(source,fdc)+"\n"
    (dest/"fdc.py").write_text(text)
    shutil.copyfile(UP/"DSK_FASTLOADER/asm.py",dest/"asm.py")
    # Emit exact relocatable core for a chosen fixed base, caller must initialise variables.
    print("FDC emitter exported; service, boot and game-specific patcher remain in reference")
def main():
    p=argparse.ArgumentParser()
    s=p.add_subparsers(dest="action",required=True)
    a=s.add_parser("import"); a.add_argument("zip",type=pathlib.Path)
    s.add_parser("test")
    a=s.add_parser("extract-fdc"); a.add_argument("directory",type=pathlib.Path)
    a=p.parse_args()
    if a.action=="import": import_zip(a.zip)
    elif a.action=="test": test()
    else: extract_fdc(a.directory)
if __name__=="__main__": main()
