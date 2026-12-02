import json, sys, tempfile, unittest, xml.etree.ElementTree as X
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import score
ROOT=Path(__file__).resolve().parents[1]
class TestScore(unittest.TestCase):
 def load(self,n='theme'):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
 def test_exports(self):
  for name in ('theme','lantern','shadow'):
   s=self.load(name); model=score.validate(s)
   with tempfile.TemporaryDirectory() as t:
    self.assertEqual(score.export(s,t)['quarter_notes'],'32')
    r=X.parse(Path(t)/'score.musicxml').getroot(); self.assertEqual(len(r.findall('part')),2)
    for p in r.findall('part'):
     self.assertEqual(len(p.findall('measure')),8)
     for m in p.findall('measure'):self.assertEqual(sum(int(e.text) for e in m.findall('note/duration')),32)
    import mido
    m=mido.MidiFile(Path(t)/'score.mid');self.assertEqual(m.type,1);self.assertEqual(m.ticks_per_beat,480);self.assertEqual(len(m.tracks),3)
    for track,part in zip(m.tracks[1:],model['parts']):
     self.assertEqual(sum(e.time for e in track),32*480)
     expected=[];pos=0
     for bar in part['measures']:
      for p,d in bar:
       ticks=int(d*480)
       if p is not None:expected.extend([(pos,'note_on',score.pitch(p)[3]),(pos+ticks,'note_off',score.pitch(p)[3])])
       pos+=ticks
     found=[];pos=0
     for e in track:
      pos+=e.time
      if e.type in ('note_on','note_off'):found.append((pos,e.type,e.note))
     self.assertEqual(found,expected)
 def test_transposition(self):self.assertEqual(score.transform([['C4','1'],['E4','1']],'transpose',7),[['G4','1'],['B4','1']])
 def test_inversion(self):self.assertEqual(score.transform([['C4','1'],['D4','1']],'invert',axis='D4'),[['E4','1'],['D4','1']])
 def test_rhythm(self):self.assertEqual(score.transform([[None,'1'],['C4','1/2']],'scale-rhythm',factor='2'),[[None,'2'],['C4','1']])
 def test_retrograde(self):self.assertEqual(score.transform([['C4','1'],[None,'2']],'retrograde'),[[None,'2'],['C4','1']])
 def test_bad_duration(self):
  s=self.load();s['parts'][0]['measures'][0][0][1]='1/3';self.assertRaises(ValueError,score.validate,s)
 def test_bar_length(self):
  s=self.load();s['parts'][0]['measures'][0].pop();self.assertRaises(ValueError,score.validate,s)
 def test_range(self):
  s=self.load();s['parts'][0]['measures'][0][0][0]='C2';self.assertRaises(ValueError,score.validate,s)
 def test_part_counts(self):
  s=self.load();s['parts'][0]['measures'].pop();self.assertRaises(ValueError,score.validate,s)
