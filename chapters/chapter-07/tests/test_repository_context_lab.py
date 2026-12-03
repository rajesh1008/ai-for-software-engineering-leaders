import unittest
from dataclasses import replace
from repository_context_lab import fixture, admit, assess, digest, outcome, demo


class RepositoryContextTests(unittest.TestCase):
    def setUp(self):
        self.c, self.docs, self.m, self.p = fixture()
    def test_order(self):
        self.assertEqual(admit(self.c, reversed(self.docs)), self.m)
    def test_stale_adr(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,policy='inclusive_60')), 'requirement mismatch')
    def test_boundary(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,policy='exclusive_30')), 'requirement mismatch')
    def test_good(self):
        self.assertEqual(assess(self.c,self.m,self.p),'eligible for review')
    def test_missing(self):
        with self.assertRaises(PermissionError): admit(self.c,self.docs[1:])
    def test_duplicate(self):
        with self.assertRaises(ValueError): admit(self.c,self.docs+[self.docs[0]])
    def test_conflicting(self):
        with self.assertRaises(PermissionError): admit(self.c,[self.docs[0],replace(self.docs[1],kind='normative',active=True)])
    def test_revision(self):
        with self.assertRaises(PermissionError): admit(self.c,[replace(self.docs[0],revision='new')])
    def test_owner(self):
        with self.assertRaises(PermissionError): admit(self.c,[replace(self.docs[0],owner='contributor')])
    def test_mutated(self):
        with self.assertRaises(PermissionError): admit(self.c,[replace(self.docs[0],rule='inclusive_60')])
    def test_inactive(self):
        with self.assertRaises(PermissionError): admit(self.c,[replace(self.docs[0],active=False)])
    def test_branch(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,branch='main')),'wrong workspace')
    def test_repository(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,repository='other')),'wrong workspace')
    def test_base(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,base='new')),'wrong workspace')
    def test_extra(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,paths=self.p.paths+('tests/acceptance.py',))),'write scope mismatch')
    def test_empty(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,paths=())),'write scope mismatch')
    def test_manifest(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,context_digest=digest({}))),'stale context')
    def test_unknown(self):
        self.assertEqual(assess(self.c,self.m,replace(self.p,policy='anything')),'unknown variant')
    def test_bad_age(self):
        for age in (-1,True,30.0):
            with self.subTest(age=age), self.assertRaises(ValueError): outcome('inclusive_30',age)
    def test_no_execution(self):
        self.assertFalse(demo()['execution_authorised'])
