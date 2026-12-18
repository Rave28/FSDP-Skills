import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from revise_school_exam import isolate_supply_label

class SupplyLabel(unittest.TestCase):
 def test_ltr_supply_label_only(self):
  source='<text x="955" y="28" text-anchor="middle" font-family="DejaVu Sans" font-size="19" fill="#111">0 V</text>'
  expected=source.replace('<text ','<text direction="ltr" unicode-bidi="embed" ',1)
  self.assertEqual(isolate_supply_label(source),expected)
 def test_missing_or_ambiguous_supply_label_refused(self):
  with self.assertRaises(ValueError):isolate_supply_label('missing')
  label='<text x="955" y="28" text-anchor="middle" font-family="DejaVu Sans" font-size="19" fill="#111">0 V</text>'
  with self.assertRaises(ValueError):isolate_supply_label(label+label)
