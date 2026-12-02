import sys,unittest,json,copy,tempfile,wave,struct,itertools,random
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).parents[1]/'scripts'))
from soundscape import *
EX=Path(__file__).parents[1]/'examples'
class SoundTests(unittest.TestCase):
 def case(self):return json.loads((EX/'ribbon-listening.json').read_text())
 def test_timing_repairs(self):
  r=solve(self.case());self.assertEqual(r['feasible_count'],1);self.assertEqual(r['selected']['assignment']['texture'][0],4);self.assertFalse(r['first_offered']['audit']['feasible']);self.assertEqual(r['first_offered']['audit']['worst_finite_nominal_ratio'],F(2,3));self.assertEqual(r['selected']['audit']['peak_bounds'],[F(3,10),F(1,5)])
 def test_panning_alone(self):self.assertEqual(solve(json.loads((EX/'panning-alone.json').read_text()))['status'],'NO_FEASIBLE_OFFERED_SCENE')
 def test_protected_missing_on_right(self):
  a=self.case();a['cues'][0]['options'][0]['gains']=[1,0];self.assertIsNone(solve(a)['selected'])
 def test_peak_budget(self):
  a=self.case();a['peak_limit']='1/10';self.assertIsNone(solve(a)['selected'])
 def test_direct_enumeration_oracle(self):
  rng=random.Random(913)
  for _ in range(35):
   a=self.case();a['cues'][1]['amplitude']=str(F(rng.randint(1,5),10));a['minimum_ratio']=rng.randint(1,4);a['peak_limit']=str(F(rng.randint(3,10),10));r=solve(a);valid=[]
   for opts in itertools.product(*(c['options'] for c in a['cues'])):
    ok=True
    for t in range(a['ticks']):
     ch=[[F(c['amplitude'])*F(g) if o['start']<=t<o['start']+c['duration'] else F(0) for g in o['gains']] for c,o in zip(a['cues'],opts)]
     if any(sum(z)>F(a['peak_limit']) for z in zip(*ch)):ok=False
     if t<4:
      for p in [(1,0),(0,1),(F(1,2),F(1,2))]:
       sig=ch[0][0]*p[0]+ch[0][1]*p[1];bg=sum(z[0]*p[0]+z[1]*p[1] for z in ch[1:]);ok&=sig>0 and sig>=a['minimum_ratio']*bg
    if ok:valid.append(sum(abs(c['preferred_start']-o['start']) for c,o in zip(a['cues'],opts)))
   self.assertEqual(r['feasible_count'],len(valid));self.assertEqual(r['selected']['total_tick_shift'] if valid else None,min(valid) if valid else None)
 def test_wav_readback(self):
  a=self.case();r=solve(a)
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'x.wav';result=render(a,r['selected']['assignment'],p)
   with wave.open(str(p),'rb') as f:
    self.assertEqual((f.getframerate(),f.getnchannels(),f.getsampwidth(),f.getnframes()),(16000,2,2,48000));pcm=struct.unpack('<'+'h'*(f.getnframes()*2),f.readframes(f.getnframes()))
   self.assertEqual(max(map(abs,pcm)),result['maximum_absolute_pcm']);self.assertLessEqual(max(map(abs,pcm[0::2])),9831);self.assertLessEqual(max(map(abs,pcm[1::2])),6554)
 def test_invalid_mix(self):
  a=self.case();a['listeners'][0]['mix']=[1,1]
  with self.assertRaises(ValueError):solve(a)
 def test_unoffered_render(self):
  a=self.case();r=solve(a);r['selected']['assignment']['texture']=(5,F(1),F(0))
  with tempfile.TemporaryDirectory() as tmp:
   with self.assertRaises(ValueError):render(a,r['selected']['assignment'],Path(tmp)/'x.wav')
if __name__=='__main__':unittest.main()
