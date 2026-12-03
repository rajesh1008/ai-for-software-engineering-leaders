import json
import unittest
from dataclasses import asdict, replace
from git_scope_lab import Fixture, Contract, git, impact, GRAPH, demo


class GitScopeTests(unittest.TestCase):
    def test_correct(self):
        with Fixture() as f:
            f.commit(); self.assertTrue(f.check()['eligible'])
    def test_wrong_semantics(self):
        with Fixture() as f:
            f.commit('def eligible(age):\n    return 0 <= age <= 60\n'); self.assertEqual(f.check()['disposition'], 'requirement mismatch')
    def test_protected(self):
        with Fixture() as f:
            f.commit(extra='policy.md'); self.assertEqual(f.check()['disposition'], 'write scope mismatch')
    def test_untracked(self):
        with Fixture() as f:
            f.commit(); (f.work/'extra.txt').write_text('x'); self.assertEqual(f.check()['disposition'], 'dirty workspace')
    def test_ignored(self):
        with Fixture() as f:
            f.commit(); (f.work/'extra.tmp').write_text('x'); self.assertEqual(f.check()['disposition'], 'dirty workspace')
    def test_staged(self):
        with Fixture() as f:
            f.commit(); (f.work/'policy.md').write_text('x'); git(f.work,'add','policy.md'); self.assertEqual(f.check()['disposition'], 'dirty workspace')
    def test_unstaged(self):
        with Fixture() as f:
            f.commit(); (f.work/'returns.py').write_text('x'); self.assertEqual(f.check()['disposition'], 'dirty workspace')
    def test_branch(self):
        with Fixture() as f:
            f.commit(); git(f.work,'switch','-c','task/other'); self.assertEqual(f.check()['disposition'], 'wrong branch')
    def test_wrong_root(self):
        with Fixture() as f:
            f.commit(); self.assertEqual(f.check(root=f.main)['disposition'], 'wrong worktree')
    def test_base(self):
        with Fixture() as f:
            f.commit(); self.assertEqual(f.check(contract=replace(f.contract,base='0'*40))['disposition'], 'wrong parent')
    def test_second_commit(self):
        with Fixture() as f:
            f.commit(); git(f.work,'commit','--allow-empty','-m','another'); self.assertEqual(f.check()['disposition'], 'wrong parent')
    def test_mode(self):
        with Fixture() as f:
            (f.work/'returns.py').chmod(0o755); f.commit(); self.assertEqual(f.check()['disposition'], 'unsupported file mode')
    def test_graph(self):
        self.assertEqual(impact({'returns.py'},GRAPH), ['checkout-api','contract-suite','returns.py','support-ui'])
    def test_cycle(self):
        self.assertEqual(impact({'a'},{'a':['b'],'b':['a']}), ['a','b'])
    def test_unknown(self):
        with self.assertRaises(ValueError): impact({'x'},GRAPH)
    def test_unknown_endpoint(self):
        with self.assertRaises(ValueError): impact({'a'},{'a':['x']})
    def test_contract(self):
        with Fixture() as f:
            self.assertEqual(Contract.load(json.dumps(asdict(f.contract))), f.contract)
    def test_path_traversal(self):
        with Fixture() as f:
            d=asdict(f.contract); d['editable']=['../returns.py']; self.assertRaises(ValueError, Contract.load,json.dumps(d))
    def test_roles(self):
        with Fixture() as f:
            d=asdict(f.contract); d['protected']=['returns.py']; self.assertRaises(ValueError, Contract.load,json.dumps(d))
    def test_duplicate(self):
        with self.assertRaises(ValueError): Contract.load('{"base":"a","base":"b"}')
    def test_demo(self):
        result=demo(); self.assertTrue(all(x['main_unchanged'] for x in result.values())); self.assertTrue(result['correct']['eligible']); self.assertFalse(result['stale']['eligible']); self.assertFalse(result['extra']['eligible'])
