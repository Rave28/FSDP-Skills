import sys,unittest,json,copy,itertools,collections,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]/'scripts'))
from pattern import *
EX=Path(__file__).parents[1]/'examples'
class PatternTests(unittest.TestCase):
 def case(self):return json.loads((EX/'ribbon-variants.json').read_text())
 def test_equal_inventory_distinct_topology(self):
  r=solve(self.case());self.assertEqual(r['status'],'ALL_REQUESTED_WITNESSES');a,b=r['variants']['1'],r['variants']['2'];self.assertEqual(a['inventory'],b['inventory']);self.assertEqual(a['cycle_lengths'],[16]);self.assertEqual(b['cycle_lengths'],[4,12]);self.assertEqual(a['inventory'],{'turn':8,'straight':8})
 def test_edge_oracle(self):
  # Independent enumeration of edge subsets, with component counts from a flood fill.
  for h,w in [(2,3),(3,3)]:
   edges=[((r,c),(r+dr,c+dc)) for r in range(h) for c in range(w) for dr,dc in [(1,0),(0,1)] if r+dr<h and c+dc<w];oracle=collections.defaultdict(set)
   for bits in itertools.product([0,1],repeat=len(edges)):
    G=collections.defaultdict(list)
    for yes,(a,b) in zip(bits,edges):
     if yes:G[a].append(b);G[b].append(a)
    if any(len(v)!=2 for v in G.values()):continue
    straights=sum(int(v[0][0]==v[1][0] or v[0][1]==v[1][1]) for v in G.values());turns=len(G)-straights;remain=set(G);comp=0
    while remain:
     comp+=1;q=[remain.pop()]
     while q:
      for n in G[q.pop()]:
       if n in remain:remain.remove(n);q.append(n)
    oracle[(turns,straights,h*w-len(G))].add(comp)
   for t in range(h*w+1):
    for s in range(h*w-t+1):
     b=h*w-t-s;goals=list(range(h*w//4+1));r=solve({'size':[h,w],'inventory':{'turn':t,'straight':s,'blank':b},'loop_counts':goals});self.assertNotEqual(r['status'],'SEARCH_LIMIT');self.assertEqual(set(map(int,r['variants'])),oracle.get((t,s,b),set()))
 def test_boundary_and_seam(self):
  with self.assertRaises(ValueError):inspect([[1|2,0],[0,0]])
  with self.assertRaises(ValueError):inspect([[2|4,4|8],[1|2,0]])
 def test_fixed_tile(self):
  a=self.case();a['fixed']=[{'row':0,'col':0,'mask':0}];r=solve(a);self.assertEqual(r['status'],'EXHAUSTED_OFFERED_GRAMMAR')
 def test_limit_distinct(self):
  a=self.case();a['search_limit']=1;self.assertEqual(solve(a)['status'],'SEARCH_LIMIT')
 def test_template_structure(self):
  a=solve(self.case())['variants']['1'];root=ET.fromstring(svg(a['grid']));ns={'s':'http://www.w3.org/2000/svg'};self.assertEqual(root.attrib['width'],'160mm');self.assertEqual(len(root.findall('s:g',ns)),16)
  for g,mask in zip(root.findall('s:g',ns),sum(a['grid'],[])):
   self.assertEqual(len(g.findall('s:path',ns)),2 if mask else 0)
 def test_bad_inventory(self):
  a=self.case();a['inventory']['turn']=True
  with self.assertRaises(ValueError):solve(a)
 def test_blank_loop(self):
  a=json.loads((EX/'blank-contrast.json').read_text());r=solve(a);self.assertEqual(set(r['variants']),{'1'});self.assertEqual(r['missing_loop_counts'],[2])
if __name__=='__main__':unittest.main()
