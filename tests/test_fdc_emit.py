import unittest
from core.z80.zx128.fdc_emit import emit_fdc
class FDCTests(unittest.TestCase):
    def test_relocation(self):
        a,sa=emit_fdc(0xb900);b,sb=emit_fdc(0x9000)
        self.assertEqual(len(a),len(b))
        self.assertEqual(set(sa),set(sb))
        for n in sa:self.assertEqual(sa[n]-0xb900,sb[n]-0x9000)
        self.assertIn("read_group",sa)
        self.assertIn("motor_off",sa)
        self.assertIn("expected",sa)
        self.assertLessEqual(len(a),1024)
        self.assertNotEqual(a,b)
        with self.assertRaises(ValueError):emit_fdc(0xbfff)
if __name__=="__main__":unittest.main()
