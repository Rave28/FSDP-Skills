import itertools
import random
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from projected_union_repair import snapshot, compile_report, repair, verify_report, direct_report


def snap(g, atoms, pin='a', contract='required-target-set', names=None):
    return snapshot(tuple(str(i) for i in range(len(g))) if names is None else names,
                    g, atoms, pin*64, contract)


def forward_oracle(s):
    # Separate forward traversal, not the SCC or reverse-ancestor implementation.
    result=[]
    for root in range(len(s.vertices)):
        reached=set(); queue=[root]; value=set()
        while queue:
            u=queue.pop(0)
            if u in reached:continue
            reached.add(u);value.update(s.atoms[u]);queue.extend(s.edges[u])
        result.append(frozenset(value))
    return tuple(result)


class ProjectedUnionRepairTests(unittest.TestCase):
    def check(self, a, b):
        old = compile_report(a)
        self.assertTrue(verify_report(a, old))
        repaired = repair(a, b, old)
        direct = direct_report(b)
        self.assertEqual(repaired.report, direct)
        self.assertEqual(direct.values, forward_oracle(b))
        self.assertTrue(verify_report(b, repaired.report))
        self.assertEqual(repaired.changed, tuple(i for i, (x,y) in enumerate(zip(old.values,direct.values)) if x != y))
        self.assertTrue(set(repaired.changed) <= set(repaired.region))
        return repaired

    def test_duplicate_support_removed_without_output_change(self):
        a = snap([[1,2],[],[]], [[],['x'],['x']])
        b = snap([[2],[],[]], [[],['x'],['x']], 'b')
        r = self.check(a,b)
        self.assertEqual(r.region, (0,))
        self.assertEqual(r.changed, ())
        self.assertEqual(r.report.values[0], frozenset({'x'}))

    def test_cycle_cannot_keep_removed_atom(self):
        a = snap([[1],[0,2],[]], [[],[],['x']])
        b = snap([[1],[0],[]], [[],[],['x']], 'b')
        r = self.check(a,b)
        self.assertEqual(r.region,(0,1))
        self.assertEqual(r.changed,(0,1))
        self.assertEqual(r.report.values,(frozenset(),frozenset(),frozenset({'x'})))

    def test_joint_edge_and_atom_revision(self):
        a = snap([[1],[2],[],[4],[3]], [[],['x'],['y'],['x'],['z']])
        b = snap([[3],[2],[1],[4],[3]], [[],[],['y'],['x'],['z']], 'b')
        r = self.check(a,b)
        self.assertEqual(r.region,(0,1,2))
        self.assertEqual(r.report.values[0],frozenset({'x','z'}))
        self.assertEqual(r.report.values[2],frozenset({'y'}))

    def test_label_only_change_and_reflexivity(self):
        a = snap([[1],[2],[],[3]], [[],['x'],['x'],[]])
        b = snap([[1],[2],[],[3]], [[],[],['x'],[]], 'b')
        r = self.check(a,b)
        self.assertEqual(r.region,(0,1))
        self.assertEqual(r.changed,())
        self.assertEqual(r.report.values[3],frozenset())
        self.assertEqual(r.report.values[2],frozenset({'x'}))

    def test_digest_only_revision_preserves_semantics_not_receipt(self):
        a = snap([[1],[]], [[],['x']])
        b = snap([[1],[]], [[],['x']], 'b')
        old=compile_report(a);r=repair(a,b,old)
        self.assertEqual(r.region,());self.assertEqual(r.changed,())
        self.assertNotEqual(old.snapshot_digest,r.report.snapshot_digest)
        self.assertFalse(verify_report(b,old));self.assertTrue(verify_report(b,r.report))

    def test_identity_and_contract_change_rejected(self):
        a=snap([[1],[]],[[],['x']]);old=compile_report(a)
        for b in [snap([[1],[]],[[],['x']],'b',names=('1','0')),
                  snap([[1],[]],[[],['x']],'b',contract='path-identity'),
                  snap([[]],[['x']],'b')]:
            with self.assertRaises(ValueError):repair(a,b,old)
        with self.assertRaises(ValueError):repair(a,a,compile_report(snap([[1],[]],[[],['x']],'b')))

    def test_invalid_inputs(self):
        for g,atoms in [([[]],[]),([[1]],[[]]),([[True]],[[]]),([[]],[[1]]),([],[])]:
            with self.assertRaises(ValueError):snap(g,atoms)
        with self.assertRaises(ValueError):snap([[],[]],[[],[]],names=('x','x'))
        with self.assertRaises(ValueError):snap([[]],[[]],pin='z')

    def test_tampered_report_does_not_verify(self):
        from dataclasses import replace
        a=snap([[1],[0]], [[],[]]);r=compile_report(a)
        self.assertFalse(verify_report(a,replace(r,values=(frozenset({'ghost'}),)*2)))

    def test_exhaustive_three_vertex_single_edge_edits(self):
        e=list(itertools.permutations(range(3),2))
        for mask in range(1<<len(e)):
            g=[[] for _ in range(3)]
            for i,(u,v) in enumerate(e):
                if mask>>i&1:g[u].append(v)
            for i,(u,v) in enumerate(e):
                h=[row.copy() for row in g]
                if v in h[u]:h[u].remove(v)
                else:h[u].append(v)
                for labs in itertools.product(((),('x',)),repeat=3):
                    self.check(snap(g,labs),snap(h,labs,'b'))

    def test_random_simultaneous_edits(self):
        rng=random.Random(20261211)
        for _ in range(250):
            n=rng.randrange(1,20)
            g=[sorted({rng.randrange(n) for _ in range(rng.randrange(5))}) for _ in range(n)]
            labs=[sorted({str(rng.randrange(5)) for _ in range(rng.randrange(4))}) for _ in range(n)]
            h=[x.copy() for x in g];b=[x.copy() for x in labs]
            for i in rng.sample(range(n),rng.randrange(n+1)):
                h[i]=sorted({rng.randrange(n) for _ in range(rng.randrange(5))})
            for i in rng.sample(range(n),rng.randrange(n+1)):
                b[i]=sorted({str(rng.randrange(5)) for _ in range(rng.randrange(4))})
            self.check(snap(g,labs),snap(h,b,'b'))

if __name__=='__main__':unittest.main()
