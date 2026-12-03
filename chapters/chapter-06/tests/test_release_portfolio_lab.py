import unittest
from release_portfolio_lab import rank,audit,run

class PortfolioTests(unittest.TestCase):
    def setUp(self): self.u=tuple('abcdefghijk')
    def test_empty_rank(self): self.assertEqual(rank([],3),0)
    def test_exact_rank(self): self.assertEqual(rank([[1,2],[2,4]],2),1)
    def test_pivot(self): self.assertEqual(rank([[0,1],[1,0]],2),2)
    def test_first(self): self.assertEqual(run()['first']['status'],'eligible_for_review')
    def test_second(self): self.assertEqual(run()['second']['combined_isolatable'],0)
    def test_third(self): self.assertEqual(run()['third']['combined_isolatable'],1)
    def test_third_withhold(self): self.assertEqual(run()['third']['status'],'withhold')
    def test_prior_rank(self): self.assertEqual(run()['third']['prior_rank'],2)
    def test_combined_rank(self): self.assertEqual(run()['third']['combined_rank'],3)
    def test_missing_history(self): self.assertIn('history_unverified',run()['missing_history']['reasons'])
    def test_no_authority(self): self.assertTrue(all(not v['release_authority'] for v in run().values() if isinstance(v,dict)))
    def test_duplicate_query(self): self.assertEqual(audit(self.u,['abcde'],'abcde',history_complete=True)['combined_rank'],1)
    def test_small(self): self.assertIn('small_cohort',audit(self.u,[],'abcd',history_complete=True)['reasons'])
    def test_prior_small(self): self.assertIn('small_cohort',audit(self.u,['a'],'bcdef',history_complete=True)['reasons'])
    def test_prior_isolation(self): self.assertEqual(audit(self.u,['a'],'bcdef',history_complete=True)['prior_isolatable'],1)
    def test_unknown(self):
        with self.assertRaises(ValueError): audit(self.u,[],'abcdz',history_complete=True)
    def test_duplicate_member(self):
        with self.assertRaises(ValueError): audit(self.u,[],'abcdee',history_complete=True)
    def test_empty(self):
        with self.assertRaises(ValueError): audit(self.u,[],'',history_complete=True)
    def test_duplicate_universe(self):
        with self.assertRaises(ValueError): audit(('a','a'),[],'a',history_complete=True)
    def test_minimum(self):
        with self.assertRaises(ValueError): audit(self.u,[],'abcde',history_complete=True,minimum=4)
    def test_order_invariance(self): self.assertEqual(audit(self.u,['abcde','fghij'],'abcdefghijk',history_complete=True),audit(self.u,['fghij','abcde'],'abcdefghijk',history_complete=True))
