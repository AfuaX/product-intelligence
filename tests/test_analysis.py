import unittest
from analysis_tools import compare
class TestCompare(unittest.TestCase):
    def test_direction(self):
        r=compare([0,.1,.2],[.3,.4,.5]); self.assertAlmostEqual(r['effect'],.3); self.assertLess(r['low'],r['high'])
    def test_constant(self):
        self.assertEqual(compare([0,0],[1,1])['effect'],1)
if __name__=='__main__': unittest.main()
