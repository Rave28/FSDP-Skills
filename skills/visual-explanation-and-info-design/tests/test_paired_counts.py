import sys,unittest,tempfile,xml.etree.ElementTree as E
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import paired_counts as p
class TestCounts(unittest.TestCase):
 def test_extrema(self):
  for n in range(1,16):
   for b in range(n+1):
    for a in range(n+1):
     r=p.admit(dict(total=n,before_positive=b,after_positive=a));values=[]
     for k in range(n+1):
      cells=[k,b-k,a-k,n-b-a+k]
      if min(cells)>=0:values.append(cells[1]+cells[2])
     self.assertEqual([r['minimum'],r['maximum']],[min(values),max(values)])
     for c in r['cases']:
      m=c['matrix'];self.assertEqual([sum(x) for x in m],[b,n-b]);self.assertEqual([m[0][j]+m[1][j] for j in range(2)],[a,n-a]);self.assertEqual(c['changed'],m[0][1]+m[1][0])
 def test_example(self):
  r=p.admit(dict(total=10,before_positive=4,after_positive=6));self.assertEqual((r['minimum'],r['maximum']),(2,10))
 def test_invalid_counts(self):self.assertRaises(ValueError,p.admit,dict(total=10,before_positive=11,after_positive=4))
 def test_bool(self):self.assertRaises(ValueError,p.admit,dict(total=True,before_positive=1,after_positive=1))
 def test_export(self):
  with tempfile.TemporaryDirectory() as t:
   p.export(dict(total=10,before_positive=4,after_positive=6),t)
   for f in Path(t).glob('*.svg'):
    r=E.parse(f).getroot();ns={'s':'http://www.w3.org/2000/svg'};self.assertIsNotNone(r.find('s:title',ns));self.assertIn('hypothetical',r.find('s:desc',ns).text.lower());self.assertEqual(r.attrib['role'],'img')
   self.assertIn('range from 2 to 10',(Path(t)/'text-equivalent.md').read_text())
