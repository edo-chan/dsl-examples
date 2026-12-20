import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import dsl
import rules
from order import Entry, Item, Order
from shop import shop

POLICIES = (rules, dsl)


class OrderTests(unittest.TestCase):
    def test_fashion_order_with_retries_and_a_partial_refund(self):
        for policy in POLICIES:
            with redirect_stdout(io.StringIO()):
                order = shop(policy, 12)
            self.assertEqual(
                (order.subtotal, order.discount, order.total), (15000, 3000, 12000)
            )
            self.assertEqual(
                order.ledger,
                [
                    Entry("hold", "checkout", 2000, 10000),
                    Entry("release", "out-of-stock", 0, 1200),
                    Entry("capture", "east", 2000, 3600),
                    Entry("capture", "west", 0, 5200),
                    Entry("credit", "delivery", 1000, 0),
                    Entry("refund", "too-large", 2000, 3600),
                ],
            )
            self.assertFalse(order.pending)

    def test_clothing_coupon_preserves_full_hat_refund(self):
        items = {"shirt": Item(8000), "hat": Item(2000, "accessories")}
        for policy in POLICIES:
            order = Order(policy, items, coupon="CLOTHES20")
            self.assertEqual((order.discount, order.total), (1600, 8400))
            order.authorize(approved=True)
            order.fulfill("ship", "A", ["shirt"])
            order.fulfill("ship", "B", ["hat"])
            order.deliver("A", 3)
            order.deliver("B", 4)
            order.request_return("R", ["hat"], 5)
            order.inspect("R", accepted=True)
            order.inspect("R", accepted=True)
            self.assertEqual(
                order.ledger,
                [
                    Entry("hold", "checkout", 0, 8400),
                    Entry("capture", "A", 0, 6400),
                    Entry("capture", "B", 0, 2000),
                    Entry("refund", "R", 0, 2000),
                ],
            )

    def test_discount_rounding_skips_ineligible_items_and_preserves_wallet_split(self):
        items = {
            "a": Item(3333),
            "sale": Item(500, "final_sale"),
            "b": Item(6668),
        }
        for policy in POLICIES:
            order = Order(policy, items, coupon="CLOTHES20", wallet=3000)
            self.assertEqual(
                order.tenders, {"a": (2666, 0), "sale": (334, 166), "b": (0, 5335)}
            )
            order.authorize(approved=True)
            order.fulfill("cancel", "C", ["sale"])
            self.assertEqual(order.ledger[-1], Entry("release", "C", 334, 166))
            order.fulfill("ship", "S", ["a", "b"])
            self.assertEqual(order.ledger[-1], Entry("capture", "S", 2666, 5335))
            order.deliver("S", 12)
            self.assertEqual(order.ledger[-1], Entry("credit", "delivery", 1000, 0))

    def test_clothing_coupon_requires_at_least_one_eligible_item(self):
        for policy in POLICIES:
            with self.assertRaisesRegex(ValueError, "no eligible items"):
                Order(policy, {"hat": Item(2000, "accessories")}, coupon="CLOTHES20")
            self.assertEqual(
                Order(policy, {"shirt": Item(7500)}, coupon="CLOTHES20").fee, 0
            )
            self.assertEqual(
                Order(policy, {"shirt": Item(7498)}, coupon="CLOTHES20").fee, 600
            )

    def test_coupon_boundary_for_late_credit_excludes_canceled_goods(self):
        for policy in POLICIES:
            for shipped, expected in [(9374, []), (9375, [1000])]:
                items = {"a": Item(shipped), "b": Item(10000 - shipped)}
                order = Order(policy, items, coupon="LOOK20")
                order.authorize(approved=True)
                order.fulfill("cancel", "C", ["b"])
                order.fulfill("ship", "S", ["a"])
                order.deliver("S", 12)
                self.assertEqual(
                    [e.wallet for e in order.ledger if e.kind == "credit"], expected
                )

    def test_coupon_and_free_shipping_boundaries(self):
        for policy in POLICIES:
            with self.assertRaisesRegex(ValueError, "coupon unavailable"):
                Order(policy, {"a": Item(9999)}, coupon="LOOK20")
            with self.assertRaisesRegex(ValueError, "coupon unavailable"):
                Order(policy, {"a": Item(10000)}, coupon="TYPO")
            self.assertEqual(
                Order(policy, {"a": Item(10000)}, coupon="LOOK20").total, 8000
            )
            self.assertEqual(Order(policy, {"a": Item(5999)}).fee, 600)
            self.assertEqual(Order(policy, {"a": Item(6000)}).fee, 0)

    def test_checkout_and_decline(self):
        for policy in POLICIES:
            for price in (True, -10, 0, 0.5):
                with self.assertRaisesRegex(ValueError, "invalid price"):
                    Order(policy, {"a": Item(price)})
            order = Order(policy, {"a": Item(5000)})
            with self.assertRaisesRegex(ValueError, "not authorized"):
                order.fulfill("ship", "A", ["a"])
            order.authorize(approved=False)
            order.authorize(approved=False)
            with self.assertRaisesRegex(ValueError, "conflicting authorization"):
                order.authorize(approved=True)
            with self.assertRaisesRegex(ValueError, "not authorized"):
                order.fulfill("ship", "A", ["a"])
            self.assertEqual(order.ledger, [Entry("decline", "checkout", 0, 0)])
            self.assertEqual(order.pending, {"a"})

    def test_cancel_everything_releases_postage_and_wallet(self):
        for policy in POLICIES:
            order = Order(policy, {"a": Item(100), "b": Item(200)}, wallet=500)
            order.authorize(approved=True)
            order.fulfill("cancel", "A", ["a"])
            order.fulfill("cancel", "B", ["b"])
            order.fulfill("cancel", "B", ["b"])
            self.assertEqual(
                order.ledger,
                [
                    Entry("hold", "checkout", 500, 400),
                    Entry("release", "A", 100, 0),
                    Entry("release", "B", 400, 400),
                ],
            )
            with self.assertRaisesRegex(ValueError, "unknown parcel"):
                order.deliver("A", 1)

    def test_split_cents_and_refund_in_reverse_order(self):
        for policy in POLICIES:
            for wallet in (0, 2255, 8200, 10000):
                items = {"a": Item(3333), "b": Item(6668)}
                order = Order(
                    policy, items, coupon="LOOK20", wallet=wallet, service="express"
                )
                order.authorize(approved=True)
                order.fulfill("ship", "B", ["b"])
                order.fulfill("ship", "A", ["a"])
                order.deliver("A", 2)
                order.deliver("B", 2)
                order.request_return("both", ["a", "b"], 3)
                order.inspect("both", accepted=True)
                hold, b, a, refund = order.ledger
                self.assertEqual(
                    (a.wallet + b.wallet, a.card + b.card), (hold.wallet, hold.card)
                )
                self.assertEqual(a.wallet + a.card, 2666)
                self.assertEqual(
                    refund,
                    Entry("refund", "both", min(wallet, 8001), max(0, 8001 - wallet)),
                )

    def test_duplicate_or_conflicting_fulfillment_preserves_balances(self):
        for policy in POLICIES:
            order = Order(policy, {"a": Item(4000), "b": Item(2000)})
            order.authorize(approved=True)
            order.fulfill("ship", "A", ["a"])
            order.deliver("A", 1)
            before = order.ledger.copy()
            with self.assertRaisesRegex(ValueError, "expected reference and items"):
                order.fulfill("ship", "B", ["b", 1])
            order.fulfill("ship", "A", ["a"])
            with self.assertRaisesRegex(ValueError, "conflicting fulfillment"):
                order.fulfill("cancel", "A", ["b"])
            for units in ([], ["b", "b"], ["a", "b"], ["missing"]):
                with self.assertRaisesRegex(ValueError, "items unavailable"):
                    order.fulfill("ship", "B", units)
            with self.assertRaisesRegex(ValueError, "conflicting delivery"):
                order.deliver("A", 2)
            self.assertEqual(order.pending, {"b"})
            self.assertEqual(order.ledger, before)
            self.assertEqual(order.deliveries, {"A": 1})

    def test_express_credit_once_on_final_cancellation(self):
        for policy in POLICIES:
            order = Order(policy, {"a": Item(5000), "b": Item(1000)}, service="express")
            order.authorize(approved=True)
            order.fulfill("ship", "A", ["a"])
            order.deliver("A", 3)
            self.assertEqual(order.ledger[-1], Entry("capture", "A", 0, 6200))
            order.fulfill("cancel", "B", ["b"])
            order.fulfill("cancel", "B", ["b"])
            order.deliver("A", 3)
            self.assertEqual(
                order.ledger[2:],
                [Entry("release", "B", 0, 1000), Entry("credit", "delivery", 1200, 0)],
            )

    def test_standard_credit_uses_shipped_goods_and_delay_thresholds(self):
        for policy in POLICIES:
            for goods, delay, expected in [
                (7499, 7, 0),
                (7500, 2, 0),
                (7500, 3, 500),
                (7500, 6, 500),
                (7500, 7, 1000),
            ]:
                order = Order(policy, {"a": Item(goods), "b": Item(1000)})
                order.authorize(approved=True)
                order.fulfill("cancel", "B", ["b"])
                order.fulfill("ship", "A", ["a"])
                order.deliver("A", 5 + delay)
                order.deliver("A", 5 + delay)
                credits = [e.wallet for e in order.ledger if e.kind == "credit"]
                self.assertEqual(credits, [expected] if expected else [])

    def test_wait_for_both_parcels_even_when_notifications_arrive_out_of_order(self):
        for policy in POLICIES:
            order = Order(policy, {"a": Item(4000), "b": Item(4000)})
            order.authorize(approved=True)
            order.fulfill("ship", "A", ["a"])
            order.fulfill("ship", "B", ["b"])
            order.deliver("B", 12)
            self.assertEqual(len(order.ledger), 3)
            order.deliver("A", 8)
            self.assertEqual(order.ledger[3:], [Entry("credit", "delivery", 1000, 0)])

    def test_return_windows_and_rejected_inspection(self):
        for policy in POLICIES:
            items = {"hat": Item(1000, "accessories"), "sale": Item(500, "final_sale")}
            order = Order(policy, items)
            order.authorize(approved=True)
            order.fulfill("ship", "A", ["hat", "sale"])
            with self.assertRaisesRegex(ValueError, "not delivered"):
                order.request_return("R", ["hat"], 1)
            order.deliver("A", 2)
            for units, day in [(["hat", "sale"], 3), (["hat"], 17)]:
                with self.assertRaisesRegex(ValueError, "outside return policy"):
                    order.request_return("R", units, day)
            self.assertEqual(order.returns, {})
            order.request_return("R", ["hat"], 16)
            order.request_return("R", ["hat"], 16)
            with self.assertRaisesRegex(ValueError, "already requested"):
                order.request_return("R2", ["hat"], 16)
            order.inspect("R", accepted=False)
            with self.assertRaisesRegex(ValueError, "conflicting inspection"):
                order.inspect("R", accepted=True)
            self.assertEqual(len(order.ledger), 2)

    def test_malformed_policies_fail_before_checkout(self):
        text = Path(__file__).with_name("rules.yaml").read_text()
        for old, new, reason in [
            ("fee: 600,", "fee: 200, fee: 600,", "duplicate key"),
            ("percent: 20", "percent: 110", "invalid percent"),
            ("category: clothing", "category: clothin", "invalid coupon category"),
            ("category: clothing", "category: null", "invalid coupon category"),
            ("wallet: 1200", "wallet: true", "invalid credit amounts"),
            ("days_late: 1", "days_late: 0", "positive delay"),
            ("service: express", "service: jet", "unknown service"),
        ]:
            with self.subTest(new=new), self.assertRaisesRegex(ValueError, reason):
                dsl.parse(text.replace(old, new))
