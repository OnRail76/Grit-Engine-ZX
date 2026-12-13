import unittest
from core.zx128 import *

class ZX128Tests(unittest.TestCase):
    def test_paging(self):
        for p in (7,0x17,0x0d,0x1d):
            q=shadow_page(p)
            self.assertEqual(shadow_page(q),p)
            self.assertEqual(q&7,5 if not p&8 else 7)
            self.assertEqual(q&16,p&16)
        with self.assertRaises(ValueError): shadow_page(0x37)
    def test_banks(self):
        b,i=pack_banks({"a":bytes(16384),"b":b"x"})
        self.assertEqual(i["b"],(1,0,1))
        self.assertEqual(b[1],b"x")
        with self.assertRaises(ValueError): pack_banks({"a":bytes(16385)})
        with self.assertRaises(ValueError): pack_banks({"a":b"x"},(5,))
    def test_map(self):
        ids=[0,1,255,256,511]*5
        self.assertEqual(unpack_map9(pack_map9(ids),len(ids)),ids)
        with self.assertRaises(ValueError): pack_map9([512])
        with self.assertRaises(ValueError): unpack_map9(b"\x00\x80",1)
    def test_tiles(self):
        a,b=bytes(8),b"\x01"+bytes(7)
        with self.assertRaises(ValueError): reduce_tiles([a,b],1)
        self.assertEqual(reduce_tiles([a,b],1,1),([a],[0,0],[0,1]))
    def test_masks(self):
        p=preshift_masked(b"\x80",b"\x3f",8)
        self.assertEqual(p[0],b"\x3f\x80")
        self.assertEqual(p[4],b"\xf3\x08\xff\x00")
        self.assertEqual(preshift_masked(b"\x80",b"\x3f",8,(0,),True)[0],b"\xfc\x01")
        with self.assertRaises(ValueError): preshift_masked(b"\xff",b"\xff",8)
    def test_dirty_both_screens(self):
        m=ShadowModel(bytes(6912))
        for x in (0,1):
            m.begin()
            m.draw(x,0,1,b"\x00\xff")
            m.present()
        for _ in range(2):
            m.begin()
            self.assertEqual(m.present(),bytes(6912))
    def test_camera_and_clipping(self):
        m=ShadowModel(bytes(6912))
        m.begin()
        m.draw(-1,191,2,b"\x00\xff\x00\x80")
        self.assertEqual(m.present()[screen_addr(191,0)-0x4000],128)
        for _ in range(2):
            m.begin(bytes([42])*6912)
            self.assertEqual(m.present(),bytes([42])*6912)
    def test_depth_and_pivot(self):
        a=[{"feet_y":90,"id":1},{"feet_y":80,"id":2},{"feet_y":90,"id":3}]
        self.assertEqual([x["id"] for x in depth_order(a)],[2,1,3])
        self.assertEqual(animation_origin(50,90,8,24,10),(42,56))
    def test_combat(self):
        a={"x":10,"feet_y":20,"facing":1}
        b={"x":20,"feet_y":22}
        self.assertTrue(hit(a,b,10,2))
        self.assertFalse(hit(a,b,10,1))
        self.assertFalse(hit(a,{**b,"invulnerable":True},10,2))
        self.assertFalse(hit(a,{**b,"x":9},10,2))
    def test_wave(self):
        w=Wave(41)
        seen=[]
        while w.locked:
            for i,side in w.refill():
                seen.append(i)
                self.assertEqual(side,i%2)
            self.assertLessEqual(len(w.active),4)
            w.defeated(next(iter(w.active)))
        self.assertEqual(seen,list(range(41)))
    def test_ay(self):
        m=bytes(14)
        o=ay_mix(m,(4095,31,15,True,False))
        self.assertEqual((o[4],o[5],o[6],o[7],o[10]),(255,15,31,32,15))
        self.assertEqual(o[:4],m[:4])
        self.assertEqual(ay_mix(m),m)
    def test_disk(self):
        self.assertEqual(disk_plan([512,513]),[(1,1),(2,2)])
        with self.assertRaises(ValueError): disk_plan([737280])
if __name__=="__main__": unittest.main()
