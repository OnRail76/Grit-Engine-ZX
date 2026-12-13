import unittest
from pathlib import Path
from core.platform48 import *
from core.platform_routes import astar
from core.arcade48 import *
from tools.z80asm import Asm

class ArcadeTests(unittest.TestCase):
 def test_patch(self):
  base=bytes(768);a=bytearray(base);a[1]=7;a[256:512]=bytes([9])*256;a[767]=4
  p=encode_patch(base,a)
  self.assertEqual(p,bytes([128,1,7,1,0,9,255,130,255,4,255]))
  self.assertEqual(apply_patch(base,p),bytes(a))
  with self.assertRaises(ValueError):apply_patch(base,b"\x03\0\x01\x01\xff")
  pool,idx=pack_stages(base,[a,base,a]);self.assertEqual(idx,[0,1,0])
  terrain=Terrain(base,pool,idx);self.assertEqual(terrain.select(2),bytes(a));self.assertEqual(terrain.select(1),base)
 def test_rle(self):
  a=b"a"*6912;self.assertEqual(unrle(rle(a),len(a)),a)
  with self.assertRaises(ValueError):unrle(b"\x02a\0",1)
 def test_tiles(self):
  a=bytes(6912);b=bytearray(a);b[6144+767]=66
  bank,maps=screen_dictionary([a,b])
  out,dirty=draw_dictionary(bank,maps[1],a,maps[0]);self.assertEqual(out,bytes(b));self.assertEqual(dirty,[767])
 def test_lift(self):
  l=Lift(10,19,22,22,wait=0);p=(10,22)
  for _ in range(6):p=l.step(p)
  self.assertEqual(p,(10,21))
 def test_edges(self):
  e=EdgeInput();self.assertEqual(e.update(True,True,True),(True,False));self.assertEqual(e.update(True,True),(False,False));e.update(False,False)
  self.assertEqual(e.update(False,True),(False,True))
 def test_collect(self):
  c=Collectibles([(2,22),(3,22)]);self.assertFalse(c.pick((2,22),airborne=True));self.assertTrue(c.pick((2,22)));self.assertFalse(c.pick((2,22)));c.pick((3,22));self.assertTrue(c.exit_open)
  self.assertEqual(far_edge(15),(31,-1));self.assertEqual(far_edge(16),(0,1));self.assertTrue(fall_is_lethal(16,22))
 def test_route(self):
  g=[[0]*32 for _ in range(24)]
  g[22][2]=g[22][3]=g[22][6]=1
  self.assertEqual(astar(g,(2,22),(6,22),None,{1,2},2)[-1],((6,22),("jump",1)))
 def test_circus(self):
  frame=bytes([0x80,1,0])*16;p=xor_preshift16(frame)
  self.assertEqual(len(p),384);self.assertEqual(p[:48],frame);self.assertEqual(p[7*48:7*48+3],b"\x01\x00\x02")
  self.assertEqual(rank_insert([9,8,7,6,5],7),[9,8,7,7,6]);self.assertEqual(combo_points(100,4),(255,5))
  self.assertFalse(spawn_allowed([dict(weight=1,lane=1,entry=True)],1,1,4))
  self.assertTrue(spawn_allowed([],0,1,1))
  shots=DescendingShots();self.assertTrue(shots.spawn(10,17));self.assertEqual(shots.tick(72),1)
 def test_more_rules(self):
  self.assertEqual(stack_place(5,4,5,4,4),((5,4),3000,0))
  self.assertEqual(stack_place(6,4,5,4),((6,3),250,0))
  self.assertEqual(stack_place(20,4,5,4),(None,0,0))
  self.assertEqual(multi_hit_score([100,250],0),(1350,1))
  self.assertEqual(multi_hit_score([100],4),(300,5))
  self.assertEqual(drop_result(-9),("miss",3))
  self.assertEqual(runner_crossing(41,40,7,0),(True,1,50))
  self.assertEqual(runner_crossing(41,40,23,2),(False,0,0))
  self.assertEqual(giant_period(3,True),2)
 def test_assemble(self):
  root=Path(__file__).resolve().parents[1]
  for file in ("platform48/patch.asm","platform48/rle.asm","circus/cell.asm"):
   org,code=Asm().assemble("ORG 0x8000\n"+(root/"core/z80"/file).read_text());self.assertEqual(org,0x8000);self.assertTrue(code)
  fixtures={
    "circus/preshift.asm":"NFRAMES EQU 1\nSPR_RAM EQU 0xb000\nspr_data EQU 0xa000\n",
    "circus/rank.asm":"score EQU 0xa000\nrank_table EQU 0xa002\n",
    "circus/kempston.asm":"kdet EQU 0xa000\n",
    "circus/beeper.asm":"fx_ptr EQU 0xa000\nbordr EQU 0xa002\ntn_o EQU 0xa003\n",
    "circus/xor_rows.asm":"sd_cnt EQU 0xa000\n",
  }
  for file,defs in fixtures.items():
   org,code=Asm().assemble("ORG 0x8000\n"+defs+(root/"core/z80"/file).read_text());self.assertEqual(org,0x8000);self.assertTrue(code)
if __name__=="__main__":unittest.main()
