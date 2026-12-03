import sys,unittest,itertools,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from coding import *
class Test(unittest.TestCase):
    def test_logs(self):
        for x in [F(1,100),F(1,2),F(1),F(3,2),F(2),F(100)]:
            a,b=log2_bounds(x,16);v=math.log2(float(x));self.assertLessEqual(float(a)-1e-14,v);self.assertGreaterEqual(float(b)+1e-14,v)
    def test_bsc(self):
        r=capacity({'channel':[['9/10','1/10'],['1/10','9/10']],'input_distribution':['1/2','1/2'],'log_terms':16});v=1+.1*math.log2(.1)+.9*math.log2(.9);self.assertLessEqual(float(r['capacity_lower_bits']),v);self.assertGreaterEqual(float(r['capacity_upper_bits']),v);self.assertLess(r['gap_bits'],F(1,10**8))
    def test_identity_capacity(self):
        r=capacity({'channel':[[1,0],[0,1]],'input_distribution':['1/2','1/2']});self.assertEqual((r['capacity_lower_bits'],r['capacity_upper_bits']),(1,1))
    def test_zero_capacity(self):
        r=capacity({'channel':[['1/3','2/3'],['1/3','2/3']],'input_distribution':['1/2','1/2']});self.assertEqual(r['capacity_upper_bits'],0)
    def test_support(self):self.assertEqual(capacity({'channel':[[1,0],[0,1]],'input_distribution':[1,0]})['status'],'OUTPUT_SUPPORT_NOT_COVERED')
    def test_zero_error(self):
        r=zero_error({'channel':[['1/2','1/2',0,0],[0,'1/2','1/2',0],[0,0,'1/2','1/2'],['1/2',0,0,'1/2']]});self.assertEqual(r['maximum_messages'],2);self.assertEqual(len(r['decoder']),4)
    def test_repetition(self):self.assertEqual(code({'generator':[[1,1,1]],'received':[1,0,1],'max_errors':1})['candidates'][0]['message'],[1])
    def test_erasure(self):
        r=code({'generator':[[1,1,1]],'received':[None,1,None],'max_errors':0});self.assertTrue(r['uniform_unique_decoding_guarantee']);self.assertEqual(r['decode_status'],'UNIQUE_COMPATIBLE_MESSAGE')
    def test_ambiguous(self):self.assertEqual(code({'generator':[[1,1]],'received':[1,0],'max_errors':1})['decode_status'],'AMBIGUOUS')
    def test_rank(self):
        with self.assertRaises(ValueError):code({'generator':[[1,1],[1,1]]})
    def test_synthesis(self):
        r=synthesize({'length':5,'dimension':2});self.assertEqual(r['minimum_distance'],3);self.assertEqual(code({'generator':r['generator']})['minimum_distance'],3)
        self.assertEqual(r['systematic_generators_checked'],64)
    def test_optimum_brute(self):
        for n in range(2,5):
            D=max(min(a.bit_count(),b.bit_count(),(a^b).bit_count()) for a in range(1,2**n) for b in range(1,2**n) if a!=b);self.assertEqual(synthesize({'length':n,'dimension':2})['minimum_distance'],D)
    def test_bad_probability(self):
        with self.assertRaises(ValueError):channel([[1,1]])
    def test_parser(self):
        with self.assertRaises(ValueError):q('1e99999999')
    def test_duplicate(self):
        with self.assertRaises(ValueError):json.loads('{"x":1,"x":2}',object_pairs_hook=unique)
if __name__=='__main__':unittest.main()
