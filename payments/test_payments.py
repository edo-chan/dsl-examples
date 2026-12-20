import unittest

import dsl
import rules
from order import Event, captures

PAYMENT_RULES = (rules.capture, dsl.capture)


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
                captures(rules.capture, 12000, [shipment])

    def test_cannot_exceed_the_balance(self):
        events = [Event("order.picked_up", "A"), Event("order.picked_up", "B")]
        for capture in PAYMENT_RULES:
            with self.assertRaisesRegex(ValueError, "exceeds order balance"):
                captures(capture, 12000, events)


class LanguageTests(unittest.TestCase):
    def test_rejects_invalid_payment_rules(self):
        for text, reason in [
            (
                "capture: {shipment.sent: shipment.total, shipment.sent: order.total}",
                "duplicate rule",
            ),
            ("capture: {order.picked_up: shipment.total}", "invalid amount"),
            ("capture: {shipment.sent: shipping.total}", "invalid amount"),
            ("capture: {shipment.packed: order.total}", "unknown event"),
            ("after: {shipment.sent: order.total}", "expected capture table"),
            ("capture: true", "expected capture table"),
        ]:
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, reason):
                dsl.parse(text)
