"""Ordinary finite mathematical contrasts, not a new production frontier solver."""
import itertools, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from finite_target import analyze
from winner_property import possible_winner_property

def atom(v): return type(v).__name__, v

def frontier_direct(worlds, records, targets):
    """All reachable partial records, independent cell/deletion oracle."""
    n=len(records[0]);result=set()
    for r in range(n+1):
        for ss in itertools.combinations(range(n),r):
            for values in {tuple(atom(h[i]) for i in ss) for h in records}:
                observed=tuple(zip(ss,values))
                cell=[j for j,h in enumerate(records) if all(atom(h[i])==v for i,v in observed)]
                labels={atom(targets[j]) for j in cell}
                if len(labels)!=1:continue
                label=next(iter(labels))
                if all(any(atom(targets[j])!=label and all(atom(h[i])==v for i,v in observed if i!=removed)
                           for j,h in enumerate(records)) for removed in ss):
                    result.add((observed,label))
                # Existing finite helper is the direct eligible receiver.
                ans=analyze({'models':[{'id':str(j),'target':t} for j,t in enumerate(targets)],
                  'measurements':{str(i):{str(j):h[i] for j,h in enumerate(records)} for i in range(n)},
                  'observations':{str(i):v[1] for i,v in observed}})
                assert ans['status']=='TARGET_IDENTIFIED' and atom(ans['target'])==label
    return result

def frontier_pivot(records,targets):
    n=len(records[0]);result=set()
    for w,h in enumerate(records):
        diffs=[{i for i in range(n) if atom(h[i])!=atom(g[i])} for j,g in enumerate(records) if atom(targets[w])!=atom(targets[j])]
        minimal=[]
        for r in range(n+1):
            for ss in itertools.combinations(range(n),r):
                S=set(ss)
                if any(old<=S for old in minimal):continue
                if all(S&d for d in diffs):
                    minimal.append(S);result.add((tuple((i,atom(h[i])) for i in ss),atom(targets[w])))
    return result

class OutcomeConditionedTests(unittest.TestCase):
    def test_local_certificates_despite_global_obstruction(self):
        busy=list(itertools.combinations(range(5),2))
        readings=[tuple(int(i in pair) for i in range(3)) for pair in busy]
        t=[1 not in pair and 4 not in pair for pair in busy]
        f=frontier_pivot(readings,t)
        self.assertEqual(f,frontier_direct(busy,readings,t))
        self.assertEqual(f,{
            (((0,atom(1)),(2,atom(1))),atom(True)),
            (((1,atom(1)),),atom(False)),
            (((0,atom(0)),(2,atom(0))),atom(False))})
        res=analyze({'models':[{'id':str(j),'target':v} for j,v in enumerate(t)],
          'measurements':{str(i):{str(j):h[i] for j,h in enumerate(readings)} for i in range(3)}})
        self.assertEqual(res['design']['status'],'IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS')
    def test_revision_destroys_and_dominates_old_certificates(self):
        busy=list(itertools.combinations(range(5),2));h=[tuple(int(i in p) for i in range(3)) for p in busy]
        primary=[[90,80,75,70],[35,85,55,65],[125,95,90,95],[45,110,95,115],[50,100,90,100]]
        alt=[r[:] for r in primary];alt[4][1]=110
        self.assertEqual((primary[3][0]+primary[4][1],alt[3][0]+alt[4][1]),(145,155))
        old=[3 not in p and 4 not in p for p in busy];new=[False]*len(busy)
        f=frontier_pivot(h,old);g=frontier_pivot(h,new)
        self.assertEqual(f,frontier_direct(busy,h,old));self.assertEqual(g,frontier_direct(busy,h,new))
        self.assertEqual(sum(t==atom(True) for _,t in f),3)
        self.assertEqual(sum(t==atom(False) for _,t in f),3)
        self.assertEqual(g,{((),atom(False))})
    def test_typed_outcomes_and_typed_targets(self):
        records=[(True,),(1,)];t=[True,1]
        a=frontier_pivot(records,t);self.assertEqual(a,frontier_direct([0,1],records,t))
        self.assertEqual(len(a),2)
        self.assertNotIn(((),atom(True)),a)
        self.assertEqual(frontier_pivot([(1,),(1,)],t),set())
    def test_exhaustive_small_joint_records(self):
        records=list(itertools.product((0,1),repeat=2))
        for targets in itertools.product((False,True),repeat=4):
            self.assertEqual(frontier_pivot(records,targets),frontier_direct(range(4),records,targets))
    def test_marginal_outer_not_exact_under_shared_scalar(self):
        r=possible_winner_property({'0':[0,4],'1':[1,5]},{'0':'repair','1':'replace'},independent=False,attained=True,nonempty=True)
        self.assertEqual(r['possible_winners'],['0','1']);self.assertIsNone(r['identified_property'])
        self.assertEqual(r['status'],'OUTER_COVER')
        # Difference is the constant 1; exact shared-world winner is 0 everywhere.
        self.assertTrue(all(4*x < 4*x+1 for x in (0,1)))
