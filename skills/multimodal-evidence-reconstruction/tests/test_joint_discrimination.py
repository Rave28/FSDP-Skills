"""Synthetic reconstruction and common-reading certificates; no media inspection."""
import copy
from itertools import product
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import reconstruct as base

try:
    from joint_discrimination import discriminate
except ModuleNotFoundError:
    discriminate = None


def constraint(cid, a, b, lo, hi):
    return {'id':cid,'from':a,'to':b,'lower':lo,'upper':hi,'basis':'synthetic declared premise'}


def example(e='3/8', lag=2):
    return {'scope':'Synthetic timing pair; no actual media',
            'variables':{'Z':'time_s','x':'time_s','y':'time_s'},
            'origins':{'time_s':'Z'},
            'constraints':[constraint('x-range','Z','x',0,4),constraint('y-range','Z','y',0,4)],
            'choice_groups':[{'id':'match','basis':'two declared rival histories','options':[
                {'id':'A','constraints':[constraint('lag-A','x','y',0,0)]},
                {'id':'B','constraints':[constraint('lag-B','x','y',lag,lag)]}]}],
            'forbidden':[],
            'queries':[{'id':q,'from':'Z','to':q,'observation_error':e} for q in ('x','y')]}


def verify_witness(test,p,pair):
    for w in pair['worlds']:
        vals={k:F(v) for k,v in w['assignment'].items()}
        for z in p['origins'].values():test.assertEqual(vals[z],0)
        cs=list(p['constraints'])
        for g in p['choice_groups']:
            cs.extend(next(o['constraints'] for o in g['options'] if o['id']==w['choices'][g['id']]))
        for c in cs:
            v=vals[c['to']]-vals[c['from']]
            if c['lower'] is not None:test.assertGreaterEqual(v,F(c['lower']))
            if c['upper'] is not None:test.assertLessEqual(v,F(c['upper']))
        for q in p['queries']:
            if q['id'] in pair['common_readings']:
                v=vals[q['to']]-vals[q['from']]
                test.assertLessEqual(abs(v-F(pair['common_readings'][q['id']])),F(q.get('observation_error',0)))


class TestJointDiscrimination(unittest.TestCase):
    def run_joint(self,p,ids=('x','y'),group='match',**kw):
        self.assertIsNotNone(discriminate,'optional joint operation absent from baseline')
        return discriminate(p,group,list(ids),**kw)

    def test_scalar_overlap_but_joint_separation(self):
        p=example()
        r=base.reconstruct(p)
        for q in ('x','y'):
            self.assertEqual(r['queries'][q]['discrimination']['match']['status'],'OVERLAP')
        j=self.run_joint(p)
        self.assertEqual(j['status'],'DISJOINT')
        self.assertEqual(j['coverage']['checked_pairs'],1)
        pair=j['pairs'][0];cycle=pair['negative_cycle']
        self.assertEqual(F(pair['cycle_weight']),F(-1,2))
        self.assertEqual(sum(F(x['weight']) for x in cycle),F(-1,2))
        self.assertTrue(all(x['to']==y['from'] for x,y in zip(cycle,cycle[1:]+cycle[:1])))
        self.assertEqual(self.run_joint(p,('x',))['status'],'OVERLAP')
        self.assertEqual(self.run_joint(p,('y',))['status'],'OVERLAP')

    def test_touching_is_overlap_with_lifted_witness(self):
        p=example('1/2');r=self.run_joint(p)
        self.assertEqual(r['status'],'OVERLAP')
        verify_witness(self,p,r['pairs'][0])
        q=r['pairs'][0]['common_readings']
        self.assertEqual(F(q['y'])-F(q['x']),1)

    def test_different_reference_anchors_within_dimension_rejected(self):
        p=example();p['queries'][1]['from']='x'
        with self.assertRaisesRegex(ValueError,'common reference anchor'):
            self.run_joint(p)

    def test_non_origin_common_anchor_preserves_translation_gauge(self):
        p=example('1/2')
        p['variables']['C']='time_s';p['constraints'].append(constraint('offset','Z','C',5,5))
        for q in p['queries']:q['from']='C'
        r=self.run_joint(p);self.assertEqual(r['status'],'OVERLAP');verify_witness(self,p,r['pairs'][0])

    def test_multiple_dimensions_have_independent_reference_gauges(self):
        p=example(0,0);p['variables'].update(S='position_m',v='position_m');p['origins']['position_m']='S'
        p['queries'].append({'id':'v','from':'S','to':'v','observation_error':0})
        for o,position in zip(p['choice_groups'][0]['options'],(0,2)):
            o['constraints'].append(constraint('pos-'+o['id'],'S','v',position,position))
        self.assertEqual(self.run_joint(p,('x','v'))['status'],'DISJOINT')

    def test_all_feasible_branch_pairs_including_nuisance_options(self):
        p=example(0,2)
        p['choice_groups'].append({'id':'clock','basis':'explicit nuisance alternatives','options':[{'id':'c0','constraints':[]},{'id':'c1','constraints':[]}]})
        p['forbidden'].append({'id':'forbid','choices':{'match':'A','clock':'c1'},'basis':'declared association exclusion'})
        r=self.run_joint(p);self.assertEqual(r['status'],'DISJOINT');self.assertEqual(r['coverage']['eligible_pairs'],2)
        self.assertEqual(r['coverage']['checked_pairs'],2)
        self.assertEqual(self.run_joint(p,max_pairs=1)['status'],'UNKNOWN_LIMIT')
        self.assertEqual(self.run_joint(p,max_branches=1)['status'],'UNKNOWN_LIMIT')

    def test_unbounded_coordinates_do_not_imply_joint_overlap(self):
        p=example(0);p['constraints']=[]
        self.assertEqual(self.run_joint(p)['status'],'DISJOINT')
        p=example('1/2');p['constraints']=[];r=self.run_joint(p)
        self.assertEqual(r['status'],'OVERLAP');verify_witness(self,p,r['pairs'][0])

    def test_resolved_and_inconsistent_are_not_vacuous_separation(self):
        p=example();p['constraints'].append(constraint('cal','x','y',0,0))
        self.assertEqual(self.run_joint(p)['status'],'ALREADY_RESOLVED')
        p['constraints'].append(constraint('contradict','x','y',1,1))
        self.assertEqual(self.run_joint(p)['status'],'INCONSISTENT_MODEL')

    def test_one_overlapping_pair_blocks_universal_discrimination(self):
        p=example(0)
        for o in p['choice_groups'][0]['options']:o['constraints']=[]
        p['choice_groups'].append({'id':'clock','basis':'explicit nuisance lag alternatives','options':[
            {'id':'c0','constraints':[constraint('lag0','x','y',0,0)]},
            {'id':'c1','constraints':[constraint('lag2','x','y',2,2)]}]})
        p['forbidden']=[{'id':'exclude','choices':{'match':'A','clock':'c1'},'basis':'declared exclusion'}]
        r=self.run_joint(p);self.assertEqual(r['status'],'OVERLAP')
        self.assertEqual(r['coverage']['checked_pairs'],2)
        self.assertEqual(r['coverage']['overlap_pairs'],1)
        verify_witness(self,p,next(x for x in r['pairs'] if x['status']=='OVERLAP'))

    def test_cross_modal_equal_marginals_and_joint_discriminator(self):
        p=base.loads((ROOT/'references/examples/joint_readings.json').read_text())
        r=base.reconstruct(p)
        for q in ('t','x'):
            d=r['queries'][q]['discrimination']['match']
            self.assertEqual(d['true_intervals_by_option']['A'],d['true_intervals_by_option']['B'])
            self.assertEqual(d['status'],'OVERLAP')
        j=self.run_joint(p,('t','x'))
        self.assertEqual(j['status'],'DISJOINT');self.assertEqual(j['coverage']['checked_pairs'],4)
        self.assertEqual(self.run_joint(p,('t',))['status'],'OVERLAP')
        self.assertEqual(self.run_joint(p,('x',))['status'],'OVERLAP')
        for q in p['queries']:q['observation_error']=1
        j=self.run_joint(p,('t','x'));self.assertEqual(j['status'],'OVERLAP')
        for pair in j['pairs']:
            if pair['status']=='OVERLAP':verify_witness(self,p,pair)

    def test_independent_integer_lattice_oracle_225_cases(self):
        # All branch edges and doubled error bounds are integral here.
        # Integral graph potentials therefore supply a bounded integer witness
        # whenever a real common-reading pair exists. Direct grid enumeration
        # does not use the solver's graph, closure, or cycle routines.
        checked=0
        for a,b,ex,ey in product(range(-2,3),range(-2,3),(F(0),F(1,2),F(1)),(F(0),F(1,2),F(1))):
            p=example(0);p['constraints']=[constraint('xr','Z','x',0,3),constraint('yr','Z','y',0,3)]
            for o,k in zip(p['choice_groups'][0]['options'],(a,b)):
                o['constraints'][0].update(lower=k,upper=k)
            p['queries'][0]['observation_error']=str(ex);p['queries'][1]['observation_error']=str(ey)
            A=[(x,y) for x,y in product(range(4),repeat=2) if y-x==a]
            B=[(x,y) for x,y in product(range(4),repeat=2) if y-x==b]
            overlap=any(abs(x-X)<=2*ex and abs(y-Y)<=2*ey for (x,y),(X,Y) in product(A,B))
            r=self.run_joint(p)
            self.assertEqual(r['status'],'OVERLAP' if overlap else 'DISJOINT',(a,b,ex,ey))
            if overlap:verify_witness(self,p,r['pairs'][0])
            checked+=1
        self.assertEqual(checked,225)

    def test_invalid_request_and_original_model_fields_rejected(self):
        p=example()
        for ids in ([],['x','x'],['unknown']):
            with self.assertRaises(ValueError):self.run_joint(p,ids)
        with self.assertRaises(ValueError):self.run_joint(p,group='unknown')
        with self.assertRaises(ValueError):self.run_joint(p,max_pairs=True)
        q=copy.deepcopy(p);q['shared_error']='not modeled'
        with self.assertRaises(ValueError):self.run_joint(q)


class TestBaselineExamples(unittest.TestCase):
    def load(self,name):
        return base.reconstruct(base.loads((ROOT/'references/examples'/name).read_text()))
    def test_camera_audio_disconnected_clock_and_fixed_gap(self):
        r=self.load('camera_audio.json');self.assertEqual(r['feasible_options']['match'],['P','Q']);self.assertEqual(r['queries']['offset']['intervals'],[['2','3'],['6','7']]);self.assertEqual(r['queries']['gap']['intervals'],[['4','4']])
    def test_calibration_selects_Q(self):
        r=self.load('camera_audio_calibrated.json');self.assertEqual(r['feasible_options']['match'],['Q']);self.assertEqual(r['queries']['offset']['intervals'],[['2','3']])
    def test_clock_conflict(self):
        r=self.load('clock_conflict.json');self.assertEqual(r['status'],'INCONSISTENT_MODEL');self.assertLess(sum(F(e['weight']) for e in r['branches'][0]['negative_cycle']),0)
    def test_complementary_modalities(self):
        r=self.load('complementary_modalities.json');self.assertEqual(r['feasible_options']['match'],['Q']);self.assertEqual(r['coverage']['inconsistent_branches'],2)
    def test_one_to_one_joint_association(self):
        r=self.load('one_to_one.json');self.assertEqual(r['coverage']['forbidden_branches'],2);self.assertEqual(r['queries']['gap']['intervals'],[['-4','-4'],['4','4']])
    def test_spacetime_match(self):
        r=self.load('spacetime_match.json');self.assertEqual(r['feasible_options']['match'],['Q']);self.assertEqual(r['queries']['spatial_gap']['intervals'],[['3','3']])


if __name__=='__main__':unittest.main()
