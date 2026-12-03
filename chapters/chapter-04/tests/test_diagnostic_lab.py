import unittest
from dataclasses import replace
from diagnostic_lab import *

class DiagnosticTest(unittest.TestCase):
    def test_contradiction(self): self.assertEqual(assess(NOTES)['rows'][0]['status'],'contradictory')
    def test_two_claims_retained(self): self.assertEqual(len(assess(NOTES)['rows'][0]['claims']),2)
    def test_not_ready(self): self.assertFalse(assess(NOTES)['diagnostic_ready'])
    def test_complete(self): self.assertTrue(assess(NOTES,COMPLETE)['diagnostic_ready'])
    def test_no_authorisation(self): self.assertFalse(assess(NOTES,COMPLETE)['production_authorised'])
    def test_missing_role(self): self.assertEqual(assess(NOTES[:-1])['missing_roles'],['Finance'])
    def test_missing_role_blocks(self): self.assertFalse(assess(NOTES[:-1],COMPLETE)['diagnostic_ready'])
    def test_missing_subject(self): self.assertEqual(assess([])['rows'][0]['status'],'missing')
    def test_bad_role(self):
        with self.assertRaises(ValueError): assess([replace(NOTES[0],role='unknown')])
    def test_duplicate_note(self):
        with self.assertRaises(ValueError): assess(NOTES+[NOTES[0]])
    def test_no_reference(self):
        with self.assertRaises(ValueError): assess([replace(NOTES[0],reference='')])
    def test_wrong_owner(self): self.assertFalse(assess(NOTES,[replace(COMPLETE[0],accountable_role='CTO')]+COMPLETE[1:])['diagnostic_ready'])
    def test_omitted_dissent(self): self.assertEqual(assess(NOTES,[replace(COMPLETE[0],note_ids=('N2',))])['rows'][0]['status'],'contradictory')
    def test_not_reviewed(self): self.assertFalse(assess(NOTES,[replace(COMPLETE[0],reviewed=False)]+COMPLETE[1:])['diagnostic_ready'])
    def test_string_reviewed(self): self.assertFalse(assess(NOTES,[replace(COMPLETE[0],reviewed='true')]+COMPLETE[1:])['diagnostic_ready'])
    def test_missing_evidence(self): self.assertFalse(assess(NOTES,[replace(COMPLETE[0],evidence_id='')]+COMPLETE[1:])['diagnostic_ready'])
    def test_wrong_revision_value(self): self.assertFalse(assess(NOTES,[COMPLETE[0],replace(COMPLETE[1],value='latest build passed')]+COMPLETE[2:])['diagnostic_ready'])
    def test_duplicate_finding(self):
        with self.assertRaises(ValueError): assess(NOTES,COMPLETE+[COMPLETE[0]])
    def test_unknown_finding(self):
        with self.assertRaises(ValueError): assess(NOTES,[replace(COMPLETE[0],subject='not a field')])
    def test_dissent_survives_resolution(self): self.assertEqual(assess(NOTES,COMPLETE)['rows'][0]['note_ids'],['N2','N3'])
