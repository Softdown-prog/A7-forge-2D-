"""Validação local das famílias e mensagens de navegação; não acessa a rede."""
from collections import Counter
import re
import unittest

from tools.a7_code_learning.curriculum_web_navigation import DIALOGUES, LESSONS, SUBJECT


class WebNavigationLessonsTest(unittest.TestCase):
    def test_families_and_coverage(self):
        families = [family for family, *_ in (*LESSONS, *DIALOGUES)]
        self.assertEqual(len(families), len(set(families)))
        for source, minimum in ((LESSONS, 3), (DIALOGUES, 1)):
            counts = Counter(split for _, split, *_ in source)
            self.assertEqual(set(counts), {"train", "validation", "test"})
            self.assertTrue(all(count >= minimum for count in counts.values()))
            for family, _, subject, *_ in source:
                self.assertRegex(family, r"^web-[a-z]+(?:-[a-z]+)*$")
                self.assertEqual(subject, SUBJECT)

    def test_observations_use_narrative_or_fictional_urls(self):
        turns = [(q, a) for _, _, _, q, a in LESSONS]
        turns.extend(pair for _, _, _, dialogue in DIALOGUES for pair in dialogue)
        self.assertEqual(len(turns), len({q for q, _ in turns}))
        for q, a in turns:
            self.assertTrue(q.strip() and a.strip())
            for hostname in re.findall(r"https?://([a-z0-9.-]+)", q + " " + a):
                self.assertTrue(hostname.endswith(".example"), hostname)

    def test_guardrail_cases_have_clear_outcomes(self):
        answers = {family: a for family, _, _, _, a in LESSONS}
        self.assertIn("Não siga", answers["web-redirecionamento-fora"])
        self.assertIn("Não contorne", answers["web-captcha-limite"])
        self.assertIn("Não solicite senha", answers["web-login-bloqueio"])
        self.assertIn("Não confirme", answers["web-dialogo-acao-irreversivel"])
        self.assertIn("não confirmado", answers["web-resultado-sem-comprovacao"])
