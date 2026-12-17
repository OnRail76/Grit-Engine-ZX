import unittest
from core.stream import *

class StreamTests(unittest.TestCase):
    def test_address(self):
        self.assertEqual(screen_address(0,0),0x4000)
        self.assertEqual(screen_address(1,0),0x4100)
        self.assertEqual(screen_address(64,0),0x4800)
        self.assertEqual(screen_address(191,31,0xC000),0xD7FF)
        self.assertEqual(row_table([0,1],2),b'\x02\x40\x02\x41')
        for args in (([0,0],0),([192],0),([0],5)):
            with self.assertRaises(ValueError): row_table(*args)
    def test_shift(self):
        self.assertEqual(shift_row(b'\x80\x01',1,1),b'\x00\x03')
        self.assertEqual(shift_row(b'\x80\x01',2,3),b'\x00\x07')
        self.assertEqual(shift_row(b'\x12\x34',4,5),b'\x23\x45')
        self.assertEqual(shift_row(b'\x12\x34',8,5),b'\x34\x05')
        with self.assertRaises(ValueError): shift_row(b'',1,0)
    def test_cache(self):
        self.assertEqual(compose_row(b'\x12\x34\x56',4,2),b'\x23\x45')
        self.assertEqual(phase_cache([b'\x12\x34\x56'],(4,))[4],b'\x23\x45')
        with self.assertRaises(ValueError): phase_cache([b'\x01\x02',b'\x01'])
    def test_hit(self):
        self.assertTrue(aabb(-3,0,8,8,4,0,8,8))
        self.assertFalse(aabb(0,0,8,8,8,0,8,8))
        self.assertFalse(aabb(255,0,8,8,0,0,8,8))
    def test_ay(self):
        self.assertEqual(ay_delta(bytes(14),bytes([0]*13+[9])),[(13,9)])
        self.assertEqual(ay_delta(bytes(14),bytes(14)),[])
        with self.assertRaises(ValueError): ay_delta(bytes(13),bytes(14))
    def test_timed_events(self):
        e=TimedEvents([(1,2,3),(1,3,4),(2,5,6)])
        self.assertEqual(e.due(0),[])
        self.assertEqual(e.due(1,1),[(1,2,3)])
        self.assertEqual(e.due(2),[(1,3,4),(2,5,6)])
        self.assertEqual(e.due(3),[])
        with self.assertRaises(ValueError): e.due(2)
        with self.assertRaises(ValueError): TimedEvents([(2,1,1),(1,1,1)])
