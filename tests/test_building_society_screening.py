import unittest
from codecounsel.specialists.agents import PATTERNS
import re

class BuildingSocietyScreeningTests(unittest.TestCase):
    def test_discharge_and_society_terms_trigger_registration_review(self):
        pattern = dict(PATTERNS['conveyancing'])['registration']
        for text in ('DS1', 'DS3', 'building society', 'building societies'):
            with self.subTest(text=text):
                self.assertIsNotNone(re.search(pattern, text, re.I))

    def test_pinned_rule_and_registration_guidance(self):
        from codecounsel.specialists.knowledge import Knowledge
        k=Knowledge()
        rule=k.lookup('conveyancing','r-building-society-deeds')
        self.assertTrue(rule)
        source=k.read('conveyancing','knowledge/practice/REGISTRATION.md')
        self.assertIn('1 January 2027',source)
        self.assertEqual(k.ref('conveyancing','knowledge/practice/REGISTRATION.md')['commit'],'cdd84c077311a8e6038ed9c72317b24dfb2653a1')
