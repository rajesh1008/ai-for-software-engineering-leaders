import unittest
from fractions import Fraction as F
from dataclasses import replace
from itertools import combinations
from stratified_inference_lab import Cluster,fixture,inference,exact_test,prepare,variance,contrast

class StratifiedTests(unittest.TestCase):
    def test_team(self): self.assertEqual(inference(fixture())['estimate'],1)
    def test_individual(self): self.assertEqual(inference(fixture(),'individual')['estimate'],F(-7,5))
    def test_team_variance(self): self.assertEqual(inference(fixture())['neyman_variance'],F(9,2))
    def test_count(self): self.assertEqual(exact_test(fixture())['allocations'],36)
    def test_exact_bounds(self): self.assertTrue(0<exact_test(fixture())['p']<=1)
    def test_reverse(self):
        r=[replace(x,assigned=1-x.assigned) for x in fixture()]
        for m in ('cluster','individual'):
            self.assertEqual(inference(r,m)['estimate'],-inference(fixture(),m)['estimate'])
            self.assertEqual(exact_test(r,m)['p'],exact_test(fixture(),m)['p'])
    def test_order(self): self.assertEqual(exact_test(fixture()),exact_test(reversed(fixture())))
    def test_duplicate(self):
        with self.assertRaises(ValueError): inference(fixture()*2)
    def test_invalid_size(self):
        with self.assertRaises(ValueError): replace(fixture()[0],n=0)
    def test_missing(self):
        with self.assertRaises(ValueError): replace(fixture()[0],outcome=None)
    def test_cap(self):
        with self.assertRaises(ValueError): exact_test(fixture(),max_allocations=35)
    def test_no_overlap(self):
        with self.assertRaises(ValueError): exact_test([replace(x,assigned=1) for x in fixture()])
    def test_one_per_arm(self):
        with self.assertRaises(ValueError): inference(fixture()[::2])
    def test_zero_variance(self):
        r=[replace(x,outcome=F(2)) for x in fixture()];self.assertIsNone(inference(r)['welch_df']);self.assertEqual(exact_test(r)['p'],1)
    def test_equal_size(self):
        r=[replace(x,n=20) for x in fixture()];self.assertEqual(inference(r),inference(r,'individual'))
    def test_weighted_unbiased_under_enumeration(self):
        # Each fixed potential outcome mean has treatment increment 1; exact expectation over all assignments.
        ys=(F(2),F(3),F(7),F(11));ns=(1,2,3,4);vals=[]
        for a in combinations(range(4),2):
            r=[Cluster(str(i),'x',ns[i],int(i in a),ys[i]+int(i in a)) for i in range(4)]
            vals.append(inference(r,'individual')['estimate'])
        self.assertEqual(sum(vals)/6,1)
    def test_invalid_mode(self):
        with self.assertRaises(ValueError): inference(fixture(),'ticket')
    def test_variance(self): self.assertEqual(variance([F(1),F(3)]),2)
