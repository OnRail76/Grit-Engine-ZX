import unittest
from core.marine import *
class MarineTests(unittest.TestCase):
    def test_selectors(self):
        for m in range(256):
            a=bytes([0xa5]*9);b=bytes([0x5a]*9)
            got=compose_band([a]*32,[b]*32,[m]*32,[7]*32)
            self.assertEqual(got,bytes([(0xa5&~m)|(0x5a&m)])*256+bytes([7])*32)
    def test_copy(self):
        a=bytes(range(9)); self.assertEqual(compose_band([a]*32),b''.join(bytes([x])*32 for x in a))
    def test_addresses(self):
        a=band_addresses(range(24));self.assertEqual(len(a),216)
        self.assertEqual(set(a),set(range(0x4000,0x5b00,32)))
        self.assertEqual(band_addresses(range(24),0xc000),tuple(x+0x8000 for x in a))
    def test_dirty_bands(self):
        source=bytes([9])*288+bytes([11])*288
        s=present_bands(bytes(6912),[0,23],source)
        self.assertEqual(s.count(9),288);self.assertEqual(s.count(11),288);self.assertEqual(s.count(0),6336)
    def test_height(self):
        for heights in [(0,2,4,8),(8,7,3,1),(0,0,0,0)]:
            p=pack_ground(heights)
            self.assertEqual([height_at(p,x) for x in range(16)],[h for h in heights for _ in range(4)])
    def test_landing(self):
        p=pack_ground((0,2,4,8));lookup=lambda x,y:p if (x,y)==(0,2) else None
        self.assertEqual(landing_y(lookup,0,16,10,30),16)
        self.assertEqual(landing_y(lookup,4,8,10,30),22)
        self.assertIsNone(landing_y(lookup,0,4,10,30))
        self.assertIsNone(landing_y(lookup,4,8,30,10))
        self.assertIsNone(landing_y(lookup,4,8,23,30))
    def test_column_ring(self):
        r=ColumnRing(3,[b'abc',b'def'])
        for expected in [b'bcx',b'cxx',b'xxx',b'xxx']:
            r.advance(b'xy');self.assertEqual(r.row(0),expected)
        self.assertEqual(r.row(1),b'yyy')
        with self.assertRaises(ValueError):r.advance(b'x')
    def test_wrap_overlap(self):
        for x in range(13):
            for y in range(13):
                for w in range(1,14):
                    a=(x,0,w,2);b=(y,1,3,2)
                    truth=bool({(x+i)%13 for i in range(w)} & {(y+i)%13 for i in range(3)})
                    self.assertEqual(wrapped_overlap(a,b,13),truth)
        self.assertFalse(wrapped_overlap((12,0,2,2),(0,2,2,2),13))
    def test_bad_arguments(self):
        for f,args in [(pack_ground,([0,2,9,0],)),(height_at,(b'\xff\xff',0)),(band_addresses,([2,2],)),(compose_band,([bytes(9)]*31,)),(present_bands,(bytes(6912),[1],b''))]:
            with self.assertRaises(ValueError):f(*args)
