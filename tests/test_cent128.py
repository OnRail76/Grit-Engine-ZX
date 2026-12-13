import unittest
from core.cent128 import *
from core.beat_em_up import Fighter,Pickup,Campaign
from core.dsk128 import build_dsk

class CentTests(unittest.TestCase):
    def test_map(self):
        a=list(range(128)); b=[511-i for i in a]
        data, offsets=compact_map([a,b,a])
        self.assertEqual(offsets,[0,144,0])
        self.assertEqual(expand_map(data,offsets),[a,b,a])
        self.assertEqual(data[144+128:144+144],b"\xff"*16)
    def test_sprite(self):
        record=encode_sprite(b"\x80\0",b"\x3f\xff",8,4)
        self.assertEqual(record,b"\x05\0\x01\0\xf3\x08\0")
        self.assertEqual(decode_sprite(record,2,2),b"\xf3\x08\xff\0\xff\0\xff\0")
        r=encode_sprite(bytes(7),b"\xff"*7,56)
        self.assertEqual(len(decode_sprite(r,9,1)),18)
    def test_bank7(self):
        frames={str(i):bytes([i])*10000 for i in range(5)}
        frames["tail"]=b"x"*9400
        frames["alias"]=frames["tail"]
        b,loc=pack_frames(frames)
        self.assertEqual(loc["tail"],(7,0xdb00))
        self.assertEqual(loc["alias"],loc["tail"])
        self.assertEqual(b[7][:6912],bytes(6912))
    def test_ay(self):
        rows=[bytes(range(11)),bytes(range(1,12)),bytes(range(11))]
        t,d,i=encode_ay(rows)
        self.assertEqual(decode_ay(t,d,i),b"".join(rows))
        self.assertEqual(i[:3],i[6:9])
    def test_intro(self):
        for b in [b"",b"abc"*500,bytes(range(256))*27,b"x"*6912]:
            self.assertEqual(unpack_intro(pack_intro(b),len(b)),b)
        with self.assertRaises(ValueError): unpack_intro(b"\x80\xff\xff\0",3)
    def test_combat(self):
        p=Fighter(32,10,20); b=Fighter(56,15,20,facing=-1,boss=True)
        for _ in range(3): self.assertTrue(b.damage(1))
        self.assertFalse(b.damage(1))
        self.assertTrue(b.counter(p,3))
        self.assertEqual(p.hp,29)
        self.assertTrue(b.damage(1))
        e=Fighter(20,12,20,berserker=True)
        e.damage(1); e.damage(1)
        self.assertEqual(e.counters,2)
        self.assertFalse(p.move(2,0,[e]))
        self.assertEqual(p.walk,0)
        self.assertTrue(p.move(0,10,[e]))
    def test_pickup_campaign(self):
        p=Fighter(10,10,20)
        box=Pickup("health",12,20)
        self.assertTrue(box.break_crate(p))
        self.assertEqual(box.collect(p),0)
        self.assertEqual(p.hp,26)
        self.assertIsNone(box.collect(p))
        c=Campaign([[3,1],[4,1]])
        self.assertFalse(c.advance(0,1))
        for _ in range(4): self.assertTrue(c.advance(0,0))
        self.assertTrue(c.finished)
    def test_disk(self):
        boot=bytes([3])+bytes(511)
        d,index=build_dsk(boot,bytes(1024),[("a",b"z"*513)])
        self.assertEqual(len(d),778496)
        self.assertEqual(index["used_sectors"],5)
        self.assertEqual(d[512+3*512:512+3*512+513],b"z"*513)
if __name__=="__main__": unittest.main()
