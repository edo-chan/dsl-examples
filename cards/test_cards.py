import unittest

import dsl
import rules
from game import play

CARD_RULES = (rules.after, dsl.after)


class CardTests(unittest.TestCase):
    def test_card_301_drains_the_deck(self):
        for after in CARD_RULES:
            self.assertEqual(play(after, 3), ["draw", "gain_life"] * 3)

    def test_drawing_the_last_card_gains_one_life(self):
        for after in CARD_RULES:
            self.assertEqual(play(after, 1), ["draw", "gain_life"])

    def test_put_is_not_a_draw(self):
        for after in CARD_RULES:
            self.assertEqual(play(after, 3, first="put"), ["put"])

    def test_empty_deck_does_not_trigger_a_draw(self):
        for after in CARD_RULES:
            self.assertEqual(play(after, 0), [])

    def test_a_loop_that_never_drains_the_deck_stops(self):
        with self.assertRaisesRegex(ValueError, "indefinitely"):
            play(lambda event: "gain_life", 2)


class LanguageTests(unittest.TestCase):
    def test_bad_rules_cannot_silently_change_the_game(self):
        for text, reason in [
            ("after: {draw: gain_life, draw: draw}", "duplicate rule"),
            ("after: {draw: fly}", "invalid after rule"),
            ("after: {drew: draw}", "unknown event"),
            ("before: {draw: gain_life}", "expected after table"),
            ("after: true", "expected after table"),
        ]:
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, reason):
                dsl.parse(text)
