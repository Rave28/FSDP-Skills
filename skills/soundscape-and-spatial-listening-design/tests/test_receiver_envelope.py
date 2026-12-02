"""Exact finite witnesses of the affine endpoint reduction; no hearing claim."""
import copy, itertools, json, sys, unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from soundscape import prepare,evaluate,solve
EX=Path(__file__).resolve().parents[1]/'examples'

def case(name='ribbon-listening.json'):
    return json.loads((EX/name).read_text())

def mixes(values):
    return [{'id':str(i),'mix':[str(p),str(1-p)]} for i,p in enumerate(values)]

class ReceiverEnvelope(unittest.TestCase):
    def test_endpoint_reduction_for_all_offered_assignments(self):
        for a,b in [(F(0),F(1)),(F(1,4),F(3,4)),(F(1,2),F(1,2))]:
            d=case();d['listeners']=mixes(sorted({a,b}));H,ms,C,L,peak,ratio=prepare(d)
            grid=sorted({a+(b-a)*F(i,6) for i in range(7)})
            all_mixes={str(i):(p,1-p) for i,p in enumerate(grid)}
            for opts in itertools.product(*(v['options'] for v in C.values())):
                ass=dict(zip(C,opts));self.assertEqual(evaluate(H,C,L,peak,ratio,ass)['feasible'],evaluate(H,C,all_mixes,peak,ratio,ass)['feasible'])
    def test_full_mix_solution_preserves_selected_assignment(self):
        d=case();baseline=solve(d);d['listeners']=mixes([F(0),F(1)]);r=solve(d)
        self.assertEqual(r['feasible_count'],baseline['feasible_count']);self.assertEqual(r['selected']['assignment'],baseline['selected']['assignment']);self.assertEqual(r['selected']['assignment']['texture'][0],4)
    def test_mono_only_can_miss_zero_signal_at_endpoint(self):
        d=case();d['cues'][0]['options'][0]['gains']=[1,0];d['listeners']=mixes([F(1,2)])
        self.assertIsNotNone(solve(d)['selected']);d['listeners']=mixes([F(0),F(1)]);self.assertIsNone(solve(d)['selected'])
    def test_panning_only_does_not_cover_full_interval(self):
        d=case('panning-alone.json');d['listeners']=mixes([F(0),F(1)]);self.assertEqual(solve(d)['status'],'NO_FEASIBLE_OFFERED_SCENE')
    def test_independent_endpoint_choices_are_not_shared_assignment(self):
        d=case();d['cues']=d['cues'][:1];d['cues'][0]['options']=[{'start':0,'gains':[1,0]},{'start':0,'gains':[0,1]}]
        for p in (F(0),F(1)):
            d['listeners']=mixes([p]);self.assertIsNotNone(solve(d)['selected'])
        d['listeners']=mixes([F(0),F(1)]);self.assertIsNone(solve(d)['selected'])
    def test_channel_peak_budget_not_relaxed_by_receiver_interval(self):
        d=case();d['listeners']=mixes([F(1,2)]);d['peak_limit']='1/10';self.assertIsNone(solve(d)['selected'])
