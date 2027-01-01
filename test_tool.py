"""Synthetic starter for Cantorian Value."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cantorian_value as tool
import unittest

from fractions import Fraction as F
from itertools import product

class Test(unittest.TestCase):
    def test_information(self):
        v=tool.inspect_value([3,-3],[F(1,2)]*2,['a','b'],F(1,4))
        self.assertEqual(v['net'],F(5,4))
        self.assertEqual(tool.inspect_value([3,-3],[F(1,2)]*2,['a','a'],1)['net'],-1)
        self.assertRaises(ValueError,tool.perfect,[{'a':True}])

    def test_budget(self):
        samples=[{'a':(0,2),'b':(0,2)}]*2
        self.assertEqual(tool.bounded(samples,independent_box=True)['interval'],(0,2))
        self.assertFalse(tool.bounded(samples,independent_box=True,cap=3)['exact'])
        self.assertFalse(tool.bounded(samples,independent_box=False)['exact'])
        self.assertEqual(tool.screen(0,1,['up','missing']),'unknown')
        self.assertEqual(tool.request(0,1,lambda i:['middle'][i]),'skip')

    def test_formula_and_threshold(self):
        for a,b,c,d in product(range(-2,3),repeat=4):
            table=[dict(base=0,x=a),dict(base=0,x=b)]
            gap=tool.perfect(table)
            new=tool.perfect([dict(table[0],y=c),dict(table[1],y=d)])
            delta=[c-max(a,0),d-max(b,0)]
            self.assertEqual(tool.update(gap,delta),new)
            for fee in [0,1,2]:
                if gap>fee:continue
                codes=[tool.margin_code(gap,fee,x)for x in delta]
                self.assertEqual(tool.screen(gap,fee,codes)=='headroom',new>fee)

    def test_three(self):
        self.assertEqual(tool.update(0,[F(3,5),F(3,5),F(-3,2)]),F(6,5))
        self.assertRaises(ValueError,tool.screen,0,1,['middle','middle','down'])


if __name__ == "__main__":
    unittest.main()
