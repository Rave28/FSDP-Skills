"""Tests of a declared contextual-witness menu; not semantic extraction tests."""
import copy
import itertools
import random
import tempfile
import unittest
from pathlib import Path
from recover_projection import digest, sha
from recover_context import split_lines
import context_witness as cw


def fixture(root, texts, required, alternatives, *, contexts=('C',), conflicts=()):
    """Each alternative is (id, [(source, start, end, roles)], valid contexts)."""
    intent={'schema_version':1,'scope':{'project':'P','branch':'B','question':'Q'},
            'contexts':list(contexts),'required':required,'sources':{}}
    case={'schema_version':1,'sources':{},'spans':{},'bundles':{},'conflicts':[list(x) for x in conflicts]}
    for sid,t in texts.items():
        raw=t.encode('utf-8'); (root/(sid+'.txt')).write_bytes(raw)
        n=len(split_lines(t))
        intent['sources'][sid]={'ref':'source/'+sid,'sha256':sha(raw),'line_count':n}
        case['sources'][sid]={'path':sid+'.txt','access':'AVAILABLE','reviewed_ranges':[[1,n]]}
    for oid,opts in alternatives.items():
        case['bundles'][oid]=[]
        for bid,blocks,valid in opts:
            ids=[]
            for i,(sid,a,b,roles) in enumerate(blocks):
                k=bid+':'+str(i); ids.append(k)
                case['spans'][k]={'source':sid,'range':[a,b], 'roles':list(roles),
                    'sha256':sha(''.join(split_lines(texts[sid])[a-1:b]).encode('utf-8'))}
            case['bundles'][oid].append({'id':bid,'spans':ids,'valid_in':list(valid)})
    return intent,case


def run(root,i,c):
    return cw.assemble(i,c,root,digest(i),digest(c))


class WitnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def test_context_and_joint_cost(self):
        i,c=fixture(self.root,{'S':'aaa\nbbb\nccccc\n'}, {'A':['premise'],'B':['outcome']},
          {'A':[('A_local',[('S',1,1,['premise'])],['C']),('A_shared',[('S',3,3,['premise'])],['C'])],
           'B':[('B_local',[('S',2,2,['outcome'])],['C']),('B_shared',[('S',3,3,['outcome'])],['C'])]})
        r=run(self.root,i,c)
        self.assertEqual(r['status'],'DECLARED_PACKET')
        self.assertEqual(r['selected_bundles'],{'A':'A_shared','B':'B_shared'})
        self.assertEqual(r['excerpt_bytes'],6)
        self.assertEqual(len(r['blocks']),1)
        self.assertEqual(r['blocks'][0]['text'],'ccccc\n')
        self.assertEqual(r['blocks'][0]['sha256'],sha(b'ccccc\n'))
    def test_missing_premise_not_a_packet(self):
        i,c=fixture(self.root,{'S':'outcome\n'}, {'A':['premise','outcome']},
          {'A':[('a',[('S',1,1,['outcome'])],['C'])]})
        r=run(self.root,i,c); self.assertEqual(r['status'],'NO_ELIGIBLE_BUNDLE'); self.assertEqual(r['blocks'],[])
    def test_world_specific_support_not_combined(self):
        i,c=fixture(self.root,{'S':'a\nb\n'}, {'A':['claim']},
          {'A':[('a',[('S',1,1,['claim'])],['a']),('b',[('S',2,2,['claim'])],['b'])]},contexts=['a','b'])
        self.assertEqual(run(self.root,i,c)['status'],'NO_ELIGIBLE_BUNDLE')
    def test_nonpairwise_conflict(self):
        i,c=fixture(self.root,{'S':'a\nb\nc\n'}, {'A':['r'],'B':['r'],'C':['r']},
          {x:[(x,[('S',n,n,['r'])],['C'])] for n,x in enumerate('ABC',1)},conflicts=[['A','B','C']])
        self.assertEqual(run(self.root,i,c)['status'],'NO_JOINT_SELECTION')
        for missing in 'ABC':
            a=copy.deepcopy(i); b=copy.deepcopy(c); del a['required'][missing]; del b['bundles'][missing]; b['conflicts']=[]
            # unused spans must not be admitted or opened for selection
            self.assertEqual(run(self.root,a,b)['status'],'DECLARED_PACKET')
    def test_revisions_denials_and_spans(self):
        i,c=fixture(self.root,{'S':'yes\n','T':'yes\n'}, {'A':['r']},
          {'A':[('s',[('S',1,1,['r'])],['C']),('t',[('T',1,1,['r'])],['C'])]})
        c['sources']['S'].update(access='DENIED',path=None,reviewed_ranges=[])
        r=run(self.root,i,c); self.assertEqual(r['selected_bundles'],{'A':'t'})
        self.assertEqual(r['source_checks']['S']['status'],'DENIED')
        self.assertEqual(r['blocks'][0]['source'],'T')
        (self.root/'T.txt').write_text('changed\n')
        self.assertEqual(run(self.root,i,c)['status'],'NO_ELIGIBLE_BUNDLE')
    def test_unreviewed_and_wrong_span(self):
        i,c=fixture(self.root,{'S':'one\ntwo\n'}, {'A':['r']}, {'A':[('a',[('S',1,2,['r'])],['C'])]})
        c['sources']['S']['reviewed_ranges']=[[2,2]]
        self.assertEqual(run(self.root,i,c)['status'],'NO_ELIGIBLE_BUNDLE')
        c['sources']['S']['reviewed_ranges']=[[1,2]]; c['spans']['a:0']['sha256']='0'*64
        self.assertEqual(run(self.root,i,c)['status'],'NO_ELIGIBLE_BUNDLE')
    def test_identity_and_overlap(self):
        i,c=fixture(self.root,{'S':'a\nb\nc\n','T':'a\nb\nc\n'}, {'A':['a'],'B':['b'],'C':['c']},
          {'A':[('a',[('S',1,2,['a'])],['C'])],'B':[('b',[('S',2,3,['b'])],['C'])], 'C':[('c',[('T',1,1,['c'])],['C'])]})
        r=run(self.root,i,c); self.assertEqual(r['excerpt_bytes'],8); self.assertEqual(len(r['blocks']),2)
        self.assertEqual(r['blocks'][0]['range'],[1,3]); self.assertEqual(r['blocks'][1]['source'],'T')
    def test_pins_scope_and_path(self):
        i,c=fixture(self.root,{'S':'one\n'}, {'A':['r']}, {'A':[('a',[('S',1,1,['r'])],['C'])]})
        with self.assertRaises(ValueError): cw.assemble(i,c,self.root,'0'*64,digest(c))
        bad=copy.deepcopy(c); bad['sources']['S']['path']='../outside.txt'
        self.assertEqual(run(self.root,i,bad)['status'],'NO_ELIGIBLE_BUNDLE')
        bad=copy.deepcopy(c); bad['spans']['a:0']['source']='unadmitted'
        with self.assertRaises(ValueError): run(self.root,i,bad)
    def test_bounded_search(self):
        i,c=fixture(self.root,{'S':'a\nb\n'}, {'A':['r']}, {'A':[('a',[('S',1,1,['r'])],['C']),('b',[('S',2,2,['r'])],['C'])]})
        r=cw.assemble(i,c,self.root,digest(i),digest(c),max_nodes=1)
        self.assertEqual(r['status'],'SEARCH_LIMIT'); self.assertEqual(r['blocks'],[])
    def test_direct_enumeration(self):
        rng=random.Random(7)
        # Independent direct comparison uses actual line-position sets, not interval merging.
        for trial in range(120):
            texts={'S':'a\nbb\nccc\ndddd\neeeee\n'}
            required={k:['r'] for k in 'ABC'}; opts={}
            for k in required:
                opts[k]=[]
                for j in range(3):
                    a=rng.randint(1,5); b=rng.randint(a,5)
                    opts[k].append((k+str(j),[('S',a,b,['r'])],['C']))
            conflicts=[['A0','B0','C0']]+([['A1','B2']] if trial%2 else [])
            i,c=fixture(self.root,texts,required,opts,conflicts=conflicts)
            direct=[]
            for comb in itertools.product(*(opts[k] for k in sorted(opts))):
                ids=tuple(x[0] for x in comb)
                if any(set(f)<=set(ids) for f in conflicts): continue
                ls={(s,n) for _,blocks,_ in comb for s,a,b,_ in blocks for n in range(a,b+1)}
                direct.append((sum(len(split_lines(texts[s])[n-1].encode()) for s,n in ls),ids))
            expected=min(direct); r=run(self.root,i,c)
            self.assertEqual((r['excerpt_bytes'],tuple(r['selected_bundles'][k] for k in sorted(required))),expected)

if __name__=='__main__': unittest.main()
