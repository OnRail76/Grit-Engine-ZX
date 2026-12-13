"""Run source tests from pinned real games in a temporary checkout."""
import argparse,pathlib,subprocess,sys,tempfile
GAMES={
 "encofreitor":("ENCOFREITOR","4acfa58eda7a96fe6165c5acd1b7a586f1c8ef31","game/ENCOFREITOR_V1.1",("make_font.py","build.py","test_font.py","test_modes.py","test_spark.py","test_death.py","test_endings.py"),("test_routes.py","test_collect.py")),
 "circus":("Circus-Tony-ZX","58e091a1d39f223b9b0daa3471241b2bbee52a30","02_Fuentes",("verificar.py",),()),
}
def run(args,cwd):subprocess.run(args,cwd=cwd,check=True)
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
if __name__=="__main__":main()
