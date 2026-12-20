import unittest

import cards
import dsl
import payments
from engine import Event, captures, play

CARD_RULES = (cards.after, dsl.after)
PAYMENT_RULES = (payments.capture, dsl.capture)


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


class PaymentTests(unittest.TestCase):
    def test_split_order_with_a_repeated_notification(self):
        first = Event("shipment.sent", "A", 8000)
        last = Event("shipment.sent", "B", 4000)
        for capture in PAYMENT_RULES:
            plan = captures(capture, 12000, [first, first, last])
            self.assertEqual(plan, {"A": 8000, "B": 4000})

    def test_same_shipment_cannot_change_amount(self):
        events = [Event("shipment.sent", "A", 8000), Event("shipment.sent", "A", 4000)]
        for capture in PAYMENT_RULES:
            with self.assertRaisesRegex(ValueError, "conflicting delivery"):
                captures(capture, 12000, events)

    def test_pickup_charges_the_order_once(self):
        pickup = Event("order.picked_up", "desk")
        for capture in PAYMENT_RULES:
            self.assertEqual(
                captures(capture, 12000, [pickup, pickup]), {"desk": 12000}
            )

    def test_packing_does_not_charge(self):
        for capture in PAYMENT_RULES:
            self.assertEqual(captures(capture, 12000, [Event("packed", "A")]), {})

    def test_a_shipment_needs_a_positive_amount_in_cents(self):
        for amount in (None, True, -1, 0, 1.5):
            shipment = Event("shipment.sent", "A", amount)
            with self.assertRaisesRegex(ValueError, "invalid shipment total"):
                captures(payments.capture, 12000, [shipment])

    def test_cannot_exceed_the_balance(self):
        events = [Event("order.picked_up", "A"), Event("order.picked_up", "B")]
        for capture in PAYMENT_RULES:
            with self.assertRaisesRegex(ValueError, "exceeds order balance"):
                captures(capture, 12000, events)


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
                dsl.parse(text, "after", {"draw": {"draw", "gain_life"}})
