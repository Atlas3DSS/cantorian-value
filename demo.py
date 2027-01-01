"""Synthetic starter for Cantorian Value."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cantorian_value as tool

from fractions import Fraction as F
old = [{'keep':0, 'act':1}, {'keep':0, 'act':-3}]
d = tool.perfect(old)
margins = [3, -2]
codes = [tool.margin_code(d, 1, m) for m in margins]
print(d, tool.update(d, margins), tool.screen(d, 1, codes))
print(tool.inspect_value([3,-3], [F(1,2)]*2, ['a','b'], F(1,4)))
