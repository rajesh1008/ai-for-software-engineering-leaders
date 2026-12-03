import unittest
from retention_lab import Accepted, ROWS, classify

class RetentionTests(unittest.TestCase):
    def test_sixty(self):
        self.assertEqual(classify(ROWS,60),{'horizon_seconds':60,'accepted':6,'removed':2,'survived':2,'unknown':2,'survival_bounds':['1/3','2/3']})
    def test_thirty(self):
        self.assertEqual(classify(ROWS,30)['survival_bounds'],['2/3','5/6'])
    def test_boundary_removal(self):
        self.assertEqual(classify([Accepted('x',10,70,70)],60)['removed'],1)
    def test_later_removal(self):
        self.assertEqual(classify([Accepted('x',10,71,71)],60)['survived'],1)
    def test_immature(self):
        self.assertEqual(classify([Accepted('x',10,None,69)],60)['unknown'],1)
    def test_empty(self):
        self.assertIsNone(classify([],60)['survival_bounds'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): classify(ROWS+[ROWS[0]],60)
    def test_invalid_chronology(self):
        with self.assertRaises(ValueError): classify([Accepted('x',10,9,80)],60)
    def test_removal_beyond_watermark(self):
        with self.assertRaises(ValueError): classify([Accepted('x',10,90,80)],60)
    def test_invalid_horizon(self):
        for value in [0,-1,True,0.5]:
            with self.assertRaises(ValueError): classify(ROWS,value)
