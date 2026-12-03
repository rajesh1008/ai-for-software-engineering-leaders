import unittest
from dataclasses import replace
from material_change_gateway_lab import fixture, project, client_trace, subject, demo, digest, DraftReceipt, recheck_action

class GatewayTests(unittest.TestCase):
    def setUp(self): self.i,self.f,self.k=fixture()
    def project(self, i=None, f=None, **kw):
        return project(i or self.i, self.f if f is None else f, **({'current_generation':7,'current_policy':'p3'}|kw))
    def trace(self, **kw): return client_trace(**(self.k|kw))
    def test_projection(self): self.assertEqual(set(self.project()),{'change_id','review_event'})
    def test_red(self):
        with self.assertRaises(ValueError): self.project(f=[replace(self.f[0],state='red'),*self.f[1:]])
    def test_unknown(self):
        with self.assertRaises(ValueError): self.project(f=[replace(self.f[0],state='unknown'),*self.f[1:]])
    def test_missing(self):
        with self.assertRaises(ValueError): self.project(f=self.f[1:])
    def test_denied(self):
        with self.assertRaises(ValueError): self.project(f=[replace(self.f[0],entitled=False),*self.f[1:]])
    def test_scope(self):
        with self.assertRaises(ValueError): self.project(f=[replace(self.f[0],scope='other'),*self.f[1:]])
    def test_revision(self):
        with self.assertRaises(ValueError): self.project(f=[replace(self.f[0],revision='old'),*self.f[1:]])
    def test_generation(self):
        with self.assertRaises(ValueError): self.project(current_generation=8)
    def test_field_generation(self):
        with self.assertRaises(ValueError): self.project(f=[replace(self.f[0],generation=6),*self.f[1:]])
    def test_policy(self):
        with self.assertRaises(ValueError): self.project(current_policy='p4')
    def test_unknown_action(self):
        with self.assertRaises(ValueError): self.project(i=replace(self.i,action='execute'))
    def test_duplicate(self):
        with self.assertRaises(ValueError): self.project(f=self.f+[self.f[0]])
    def test_trace_minimal(self):
        t=str(self.trace()); self.assertNotIn('private/',t); self.assertNotIn('reviewer2',t); self.assertNotIn('new-a',t); self.assertNotIn('SYNTHETIC-RESTRICTED',t)
    def test_changed_head(self):
        with self.assertRaises(ValueError): self.trace(head='r3')
    def test_changed_base(self):
        with self.assertRaises(ValueError): self.trace(base='r0')
    def test_changed_diff(self):
        with self.assertRaises(ValueError): self.trace(changes=[replace(self.k['changes'][0],after='newer'),self.k['changes'][1]])
    def test_review_actor(self):
        with self.assertRaises(ValueError): self.trace(review=replace(self.k['review'],role='agent'))
    def test_self_review(self):
        with self.assertRaises(ValueError): self.trace(submitter='reviewer2')
    def test_review_denied(self):
        with self.assertRaises(ValueError): self.trace(review=replace(self.k['review'],decision='reject'))
    def test_revoked_reviewer(self):
        with self.assertRaises(ValueError): self.trace(allowed_reviewers=set())
    def test_review_policy(self):
        with self.assertRaises(ValueError): self.trace(policy='p4')
    def test_bad_map(self):
        with self.assertRaises(ValueError): self.trace(public_ids={'private/a':'C1'})
    def test_duplicate_public_id(self):
        with self.assertRaises(ValueError): self.trace(public_ids={'private/a':'C1','private/b':'C1'})
    def test_subject_order(self):
        c=self.k['changes']; self.assertEqual(subject(self.k['scope'],'r1','r2',c),subject(self.k['scope'],'r1','r2',c[::-1]))
    def test_wrong_audience(self):
        with self.assertRaises(ValueError): self.trace(permitted_scope='other')
    def test_demo(self): self.assertEqual(demo()['red_required_field'],'denied')

    def action(self, **kw):
        proposal={'action':self.i.action,'scope':self.i.scope,'revision':self.i.revision,'text':'Synthetic draft'}
        receipt=DraftReceipt(self.i,digest(self.project()),digest(proposal))
        return recheck_action(**(dict(intent=self.i,fields=self.f,proposal=proposal,receipt=receipt,current_generation=7,current_policy='p3')|kw))
    def test_action_eligible(self): self.assertEqual(self.action(),'eligible_for_draft_storage')
    def test_action_revoked(self):
        with self.assertRaises(ValueError): self.action(fields=[replace(self.f[0],entitled=False),*self.f[1:]])
    def test_action_generation(self):
        with self.assertRaises(ValueError): self.action(current_generation=8)
    def test_action_changed_value(self):
        with self.assertRaises(ValueError): self.action(fields=[replace(self.f[0],value='different'),*self.f[1:]])
    def test_action_changed_proposal(self):
        with self.assertRaises(ValueError): self.action(proposal={'action':'execute'})
    def test_action_extra_argument(self):
        p={'action':self.i.action,'scope':self.i.scope,'revision':self.i.revision,'text':'draft','command':'unrecognised'}
        with self.assertRaises(ValueError): self.action(proposal=p,receipt=DraftReceipt(self.i,digest(self.project()),digest(p)))
