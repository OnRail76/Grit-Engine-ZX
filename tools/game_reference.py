"""Run source tests from pinned real games in a temporary checkout."""
import argparse,pathlib,subprocess,sys,tempfile
GAMES={
 "encofreitor":("ENCOFREITOR","4acfa58eda7a96fe6165c5acd1b7a586f1c8ef31","game/ENCOFREITOR_V1.1",("make_font.py","build.py","test_font.py","test_modes.py","test_spark.py","test_death.py","test_endings.py"),("test_routes.py","test_collect.py")),
 "circus":("Circus-Tony-ZX","58e091a1d39f223b9b0daa3471241b2bbee52a30","02_Fuentes",("verificar.py",),()),
}
def run(args,cwd):subprocess.run(args,cwd=cwd,check=True)
def verify_enco(folder):
 # Compare all compiled records to the authored level maps, not just round trips.
 import json
 sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
 from core.platform48 import encode_patch,apply_patch
 data=json.loads((folder/"levels.json").read_text())
 labels=json.loads((folder/"symbols.json").read_text())
 code=(folder/"ENCOFREITOR.bin").read_bytes()
 def at(label,n):
  offset=labels[label]-0x8000
  if offset<0 or offset+n>len(code): raise ValueError(label)
  return code[offset:offset+n]
 base=at("base_map",768);count=0
 for li,maps in enumerate(data["maps"]):
  prev=base
  for si,rows in enumerate(maps):
   curr=bytes(v for row in rows for v in row)
   patch=encode_patch(prev,curr)
   assert patch==at(f"patch{li}_{si}",len(patch)),(li,si)
   assert apply_patch(prev,patch)==curr
   prev=curr;count+=1
 print(f"PASS: {count} original compiled terrain patches byte-identical")
def verify_circus(folder):
 root=pathlib.Path(__file__).resolve().parents[1]
 run([sys.executable,"-c",
     "import sys,construir; sys.path.insert(0,sys.argv[1]); "
     "from tools.z80asm import Asm; "
     "s=construir.build_source(); "
     "assert Asm().assemble(s)==construir.Asm().assemble(s); "
     "print('PASS: original game assembles byte-identically with GRIT tool')",
     str(root)],folder)
def main():
 p=argparse.ArgumentParser();p.add_argument("game",choices=GAMES);p.add_argument("--long",action="store_true");a=p.parse_args()
 repo,sha,folder,tests,long=GAMES[a.game]
 with tempfile.TemporaryDirectory(prefix="grit-game-") as d:
  root=pathlib.Path(d)
  run(["git","init","-q"],root)
  run(["git","fetch","--depth=1",f"https://github.com/OnRail76/{repo}.git",sha],root)
  run(["git","checkout","--detach","FETCH_HEAD"],root)
  assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()==sha
  for test in tests+(long if a.long else ()):run([sys.executable,test],root/folder)
  (verify_enco if a.game=="encofreitor" else verify_circus)(root/folder)
if __name__=="__main__":main()
