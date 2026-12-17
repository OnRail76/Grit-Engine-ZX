import unittest,random
from core.ring import *

class RingTests(unittest.TestCase):
    def test_wrap(self):
        rng=random.Random(76);r=MirroredRows()
        expected=[bytes(24)]*192
        for _ in range(600):
            row=rng.randbytes(24);r.push_top(row);expected=[row]+expected[:-1]
            self.assertEqual(r.view(),b''.join(expected))
            self.assertEqual(r.buffer[:r.pitch],r.buffer[r.pitch:])
    def test_initial(self):
        r=MirroredRows(2,2,b'1234')
        self.assertEqual(r.view(),b'1234')
        r.push_top(b'AB');self.assertEqual(r.view(),b'AB12')
    def test_restore(self):
        r=MirroredRows(4,4,bytes(range(16)));dst=bytearray(16)
        r.restore(dst,-1,1,3,2)
        self.assertEqual(dst,bytes([0,0,0,0,4,5,0,0,8,9,0,0,0,0,0,0]))
        r.restore(dst,10,2,4,4)
        self.assertEqual(dst[4:6],bytes([4,5]))
    def test_tiles(self):
        tiles=[bytes(range(32)),bytes(range(32,64))]
        self.assertEqual(tile_scanline(tiles,[1,0,1],15),bytes([62,63,30,31,62,63]))
        with self.assertRaises(ValueError):tile_scanline(tiles,[2],0)
    def test_union(self):
        rects=[DirtyRect(0,0,4,2),DirtyRect(2,0,5,1),DirtyRect(9,0,3,1),DirtyRect(22,0,4,1)]
        self.assertEqual(dirty_rows(rects),[(0,0,7),(0,9,12),(0,22,24),(1,0,4)])
    def test_invalid(self):
        with self.assertRaises(ValueError):MirroredRows(0)
        with self.assertRaises(ValueError):MirroredRows().push_top(b'0')
