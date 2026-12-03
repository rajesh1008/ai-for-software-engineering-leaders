import unittest
from decimal import Decimal
from context_cost_lab import Turn, cost, accepted_unit_cost, parse_envelope, verify, split_guard, demo

class ContextCostTests(unittest.TestCase):
    def test_original(self): self.assertEqual(cost([Turn(12000,0,500),Turn(2000,12000,600),Turn(1000,14000,400)]),Decimal('0.0753'))
    def test_compaction_counterexample(self):
        d=demo(); self.assertLess(d['compacted_input_tokens'],d['original_input_tokens']); self.assertGreater(Decimal(d['compacted_cost_usd']),Decimal(d['original_cost_usd']))
    def test_zero(self): self.assertEqual(cost([]),0)
    def test_negative(self):
        with self.assertRaises(ValueError): cost([Turn(-1,0,0)])
    def test_boolean(self):
        with self.assertRaises(ValueError): cost([Turn(True,0,0)])
    def test_bad_rate(self):
        with self.assertRaises(ValueError): cost([], (Decimal('NaN'),Decimal(0),Decimal(0)))
    def test_unit(self): self.assertEqual(accepted_unit_cost(Decimal('0.3'),2),Decimal('0.15'))
    def test_undefined(self): self.assertIsNone(accepted_unit_cost(Decimal('0.3'),0))
    def test_pass(self): self.assertEqual(parse_envelope('STATUS: pass\nSOURCE: RUN-7@3'),('pass','RUN-7@3'))
    def test_unknown(self): self.assertEqual(parse_envelope('STATUS: unknown\nSOURCE: NONE'),('unknown',None))
    def test_unbound(self): self.assertEqual(verify('STATUS: pass\nSOURCE: NONE',('unknown',None)),'parse_failure')
    def test_revision(self): self.assertEqual(verify('STATUS: pass\nSOURCE: RUN-7@2',('pass','RUN-7@3')),'semantic_mismatch')
    def test_free_prose(self): self.assertEqual(verify('Not a pass.',('fail','RUN-7@3')),'parse_failure')
    def test_duplicate(self): self.assertEqual(verify('STATUS: pass\nSOURCE: RUN-7@3\nSTATUS: fail',('fail','RUN-7@3')),'parse_failure')
    def test_unknown_with_source(self):
        with self.assertRaises(ValueError): parse_envelope('STATUS: unknown\nSOURCE: RUN-7@3')
    def test_group(self): self.assertEqual(split_guard([('A','train'),('A','train'),('B','test')]),{'A':'train','B':'test'})
    def test_leak(self):
        with self.assertRaises(ValueError): split_guard([('A','train'),('A','test')])
    def test_invalid_partition(self):
        with self.assertRaises(ValueError): split_guard([('A','holdout')])
