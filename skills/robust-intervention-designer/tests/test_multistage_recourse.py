import copy,itertools,random,sys,unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from multistage_recourse import solve

def row(obs,actions):return {'observation':obs,'actions':{a:{'next':n,'reward':r} for a,(n,r) in actions.items()}}
def world(obs,initial_reward,opts):return {'initial':'s','layers':[{'s':row('same',{'start':('m',initial_reward)})},{'m':row(obs,{a:('z',r) for a,r in opts.items()})}],'terminal':{'z':0}}
def case():return {'worlds':{'a':world('same',10,{'x':-5,'y':2}),'b':world('same',0,{'x':4,'y':0})}}
class TestMultistage(unittest.TestCase):
    def test_accumulated_world_offsets(self):
        r=solve(case());self.assertEqual(r['adaptive']['value'],'4');self.assertEqual(r['adaptive']['payoffs'],{'a':'5','b':'4'});self.assertEqual(r['adaptive']['policy']['cells'][0]['action'],'start');self.assertEqual(r['adaptive']['policy']['cells'][0]['next']['cells'][0]['action'],'x')
    def test_information_comparators(self):
        d={'worlds':{'a':world('left',0,{'x':8,'y':1}),'b':world('right',0,{'x':2,'y':7})}};r=solve(d);self.assertEqual([r[k]['value'] for k in ['blind','adaptive','perfect_after_first']],['2','7','7'])
    def test_infeasible_not_zero(self):
        d={'worlds':{'a':world('same',0,{'x':-2}),'b':world('same',0,{'y':-3})}};r=solve(d);self.assertEqual(r['adaptive']['status'],'INFEASIBLE');self.assertEqual(r['perfect_after_first']['value'],'-3')
    def test_action_dependent_observation(self):
        d={'worlds':{}}
        for w in 'ab':
            obs='left' if w=='a' else 'right'; opts={'x':('z',5 if w=='a' else -5),'y':('z',5 if w=='b' else -5)}
            d['worlds'][w]={'initial':'s','layers':[{'s':row('same',{'sense':('i',-1),'skip':('u',0)})},{'i':row(obs,opts),'u':row('same',opts)}],'terminal':{'z':0}}
        r=solve(d);self.assertEqual(r['adaptive']['value'],'4');self.assertEqual(r['adaptive']['policy']['cells'][0]['action'],'sense');self.assertEqual(r['blind']['value'],'-5');self.assertEqual(r['perfect_after_first']['value'],'5')
    def test_history_does_not_merge_after_same_observation(self):
        d={'worlds':{}}
        for w in 'ab':
            d['worlds'][w]={'initial':'s','layers':[{'s':row('same',{'go':('m',0)})},{'m':row(w,{'wait':('n',0)})},{'n':row('same',{'x' if w=='a' else 'y':('z',0)})}],'terminal':{'z':0}}
        r=solve(d);self.assertEqual(r['adaptive']['value'],'0');self.assertEqual(r['blind']['status'],'INFEASIBLE')
    def test_oracle_random_two_stage(self):
        rng=random.Random(21)
        for _ in range(60):
            vals={w:{a:rng.randrange(-5,6) for a in 'xy'} for w in 'ab'};offs={w:rng.randrange(-5,6) for w in 'ab'};obs={w:rng.choice('LR') for w in 'ab'}
            d={'worlds':{w:world(obs[w],offs[w],vals[w]) for w in 'ab'}};r=solve(d);groups=sorted(set(obs.values()))
            best=max(min(offs[w]+vals[w][dict(zip(groups,acts))[obs[w]]] for w in 'ab') for acts in itertools.product('xy',repeat=len(groups)))
            self.assertEqual(F(r['adaptive']['value']),F(best))
    def test_invalid_next(self):
        d=case();d['worlds']['a']['layers'][0]['s']['actions']['start']['next']='no'
        with self.assertRaises(ValueError):solve(d)
if __name__=='__main__':unittest.main()
