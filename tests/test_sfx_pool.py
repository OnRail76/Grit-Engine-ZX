import unittest
from core.sfx_pool import Effect,EffectsPool
from core.stream import ay_delta

class EffectsTests(unittest.TestCase):
    def test_priority(self):
        p=EffectsPool()
        self.assertEqual(p.trigger(Effect(1,8,2,1)),0)
        self.assertEqual(p.trigger(Effect(2,8,2,1)),1)
        self.assertEqual(p.trigger(Effect(3,8,2,2)),2)
        self.assertIsNone(p.trigger(Effect(4,8,2,1)))
        self.assertEqual(p.trigger(Effect(4,8,1,3)),0)
        p.tick();self.assertIsNone(p.slots[0]);self.assertEqual(p.slots[1][1],1)
        p.tick();self.assertEqual(p.slots,[None]*3)
    def test_noise_and_delta(self):
        p=EffectsPool();m=bytes([0,0,0,0,0,0,0,0x3f,0,0,0,0,0,0])
        p.trigger(Effect(0x123,12,2,1,3))
        p.trigger(Effect(0x456,9,1,2,11,False))
        v=p.frame(m)
        self.assertEqual((v[0],v[1],v[2],v[3],v[6],v[8],v[9]),(0x23,1,0x56,4,11,12,9))
        self.assertEqual(v[7],0x2e)
        self.assertTrue(ay_delta(m,v))
        p.tick();self.assertEqual(p.frame(m)[6],3)
    def test_invalid(self):
        with self.assertRaises(ValueError):Effect(0,8,1)
        with self.assertRaises(ValueError):EffectsPool().frame(bytes(13))
