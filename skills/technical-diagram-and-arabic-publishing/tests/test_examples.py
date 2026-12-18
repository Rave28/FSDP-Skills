import unittest,sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from compose_figure import audit
from seed_station import svg,labels
from functional_diagrams import global_diagram,child_diagram
from connected_logic import evaluate,drawing
class Examples(unittest.TestCase):
 def test_station_boxes(self):self.assertEqual(audit(svg,labels,178)['labels'],5)
 def test_station_ids(self):
  for name in ('M1','M2','A','B','p','a','b','c','s1','s2'):self.assertIn('>'+name+'</text>',svg)
 def test_functional_arabic(self):self.assertIn('فحص وفرز أكياس البذور',global_diagram().split('</svg>')[1])
 def test_student_blanks(self):
  s=child_diagram(False)
  for val in ('قدّم','انقل','افحص','افرز','M1','M2'):self.assertNotIn(val,s)
 def test_teacher_labels(self):
  for val in ('قدّم','انقل','افحص','افرز'):self.assertIn(val,child_diagram(True))
 def test_gate_cases(self):
  for p,a,b,c in itertools.product((0,1),repeat=4):self.assertEqual(evaluate((p,a,b,c)),int(p and a+b+c>=2))
 def test_gate_drawing(self):self.assertIn('≥1',drawing())
if __name__=='__main__':unittest.main()
