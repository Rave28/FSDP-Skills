import sys,json,unittest,random,itertools
from pathlib import Path
from math import comb
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from language import run

def ex(n):return json.loads((ROOT/'examples'/n).read_text())
class Language(unittest.TestCase):
    def test_attachment(self):
        o=run(ex('attachment.json'));self.assertEqual(o['parse_count'],2);self.assertNotEqual(o['witness_trees'][0],o['witness_trees'][1])
    def test_restrict_attachment(self):
        d=ex('attachment.json');d['binary'].remove(['NP','NP','PP']);self.assertEqual(run(d)['parse_count'],1)
    def test_missing_lexical(self):
        d=ex('attachment.json');d['tokens'][1]='heard';self.assertEqual(run(d)['parse_count'],0)
    def test_duplicate_rule(self):
        d=ex('attachment.json');d['binary']+=d['binary'][:1]
        with self.assertRaises(ValueError):run(d)
    def test_catalan(self):
        for n in range(1,15):
            d={'mode':'parse','tokens':['a']*n,'start':'S','binary':[['S','S','S']],'lexical':[['S','a']],'witness_limit':2};o=run(d);self.assertEqual(o['parse_count'],comb(2*(n-1),n-1)//n);self.assertEqual(o['witnesses_truncated'],o['parse_count']>2)
    def test_generated_counts(self):
        r=random.Random(11)
        for _ in range(50):
            cats=['S','N'];rules=[list(t) for t in itertools.product(cats,repeat=3) if r.random()<.5];lex=[list(t) for t in itertools.product(cats,['a','b']) if r.random()<.7];tokens=[r.choice(['a','b']) for i in range(r.randint(1,6))];d={'mode':'parse','tokens':tokens,'binary':rules,'lexical':lex,'start':'S'}
            def brute(t,a):
                if len(t)==1:return int([a,t[0]] in lex)
                return sum(brute(t[:k],b)*brute(t[k:],c) for aa,b,c in rules if aa==a for k in range(1,len(t)))
            self.assertEqual(run(d)['parse_count'],brute(tokens,'S'))
    def test_scope(self):self.assertEqual([x['truth'] for x in run(ex('scope.json'))['evaluations']],[True,False])
    def test_scope_search(self):
        o=run(ex('scope-search.json'));self.assertEqual(o['status'],'DISTINGUISHING_FINITE_RELATION');self.assertNotEqual(o['evaluations'][0]['truth'],o['evaluations'][1]['truth'])
    def test_same_quantifiers(self):
        d=ex('scope-search.json');d['patterns']=[[['forall','x'],['forall','y']],[['forall','y'],['forall','x']]];self.assertEqual(run(d)['status'],'NO_DISTINCTION_IN_DECLARED_FINITE_DOMAINS')
    def test_invalid_relation(self):
        d=ex('scope.json');d['relation']=[['unknown','reviewer1']]
        with self.assertRaises(ValueError):run(d)
    def test_binding(self):
        d=ex('scope.json');d['patterns'][0]=[['forall','x'],['exists','x']]
        with self.assertRaises(ValueError):run(d)
    def test_all_relations(self):
        d=ex('scope.json');pairs=list(itertools.product(d['domain_x'],d['domain_y']))
        for flags in itertools.product([False,True],repeat=4):
            d['relation']=[list(p) for p,v in zip(pairs,flags) if v];t=[v['truth'] for v in run(d)['evaluations']];self.assertEqual(t,[all(any(flags[2*i+j] for j in range(2)) for i in range(2)),any(all(flags[2*i+j] for i in range(2)) for j in range(2))])

    def test_bad_start(self):
        d=ex('attachment.json');d['start']=[]
        with self.assertRaises(ValueError):run(d)
