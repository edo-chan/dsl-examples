"""One in-memory order. Amounts are in cents, days are relative to checkout."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    price: int
    category: str = "clothing"


@dataclass(frozen=True)
class Entry:
    kind: str
    reference: str
    wallet: int
    card: int


def validate_request(reference, units):
    if (
        not isinstance(reference, str)
        or not reference
        or not isinstance(units, (list, tuple))
        or any(not isinstance(unit, str) for unit in units)
    ):
        raise ValueError("expected reference and items")
    return tuple(sorted(units))


class Order:
    def __init__(self, rules, items, *, service="standard", coupon=None, wallet=0):
        if not items or any(not isinstance(k, str) or not k for k in items):
            raise ValueError("expected named items")
        if any(
            type(item.price) is not int or item.price <= 0 for item in items.values()
        ):
            raise ValueError("invalid price")
        if type(wallet) is not int or wallet < 0:
            raise ValueError("invalid wallet")
        self.rules = rules
        self.service = service
        self.windows = {
            key: rules.return_days(item.category) for key, item in items.items()
        }
        self.subtotal = sum(item.price for item in items.values())
        self.discount = rules.discount(coupon, self.subtotal)
        goods = self.subtotal - self.discount
        self.fee, self.promised_day = rules.shipping(service, goods)
        self.total = goods + self.fee
        self.wallet = min(wallet, self.total)

        # Split the discounted total by cumulative price so no cent goes missing.
        # Reserve wallet funds in cart order, then use the card for the rest.
        self.tenders = {}
        gross = allocated = 0
        for key, item in items.items():
            gross += item.price
            cumulative = gross * goods // self.subtotal
            wallet_part = min(cumulative, self.wallet) - min(allocated, self.wallet)
            self.tenders[key] = (wallet_part, cumulative - allocated - wallet_part)
            allocated = cumulative
        self.fee_wallet = max(0, self.wallet - goods)

        self.ledger = []
        self.pending = set(items)
        self.fulfillments = {}
        self.deliveries = {}
        self.returns = {}
        self.inspections = {}

    def authorize(self, *, approved):
        if type(approved) is not bool:
            raise ValueError("missing authorization decision")
        result = "hold" if approved else "decline"
        if self.ledger:
            if self.ledger[0].kind != result:
                raise ValueError("conflicting authorization")
            return
        if approved:
            self.ledger.append(
                Entry("hold", "checkout", self.wallet, self.total - self.wallet)
            )
        else:
            self.ledger.append(Entry("decline", "checkout", 0, 0))

    def fulfill(self, action, reference, units):
        if not self.ledger or self.ledger[0].kind != "hold":
            raise ValueError("order not authorized")
        if action not in ("ship", "cancel"):
            raise ValueError("unknown action")
        keys = validate_request(reference, units)
        if reference in self.fulfillments:
            if self.fulfillments[reference] != (action, keys):
                raise ValueError("conflicting fulfillment")
            return
        if not keys or len(set(keys)) != len(keys) or not self.pending.issuperset(keys):
            raise ValueError("items unavailable")

        wallet = sum(self.tenders[key][0] for key in keys)
        card = sum(self.tenders[key][1] for key in keys)
        shipped = any(kind == "ship" for kind, _ in self.fulfillments.values())
        # Charge postage once, or release it when the entire order is canceled.
        if not shipped and (action == "ship" or len(keys) == len(self.pending)):
            wallet += self.fee_wallet
            card += self.fee - self.fee_wallet
        self.ledger.append(
            Entry("capture" if action == "ship" else "release", reference, wallet, card)
        )
        self.fulfillments[reference] = (action, keys)
        self.pending.difference_update(keys)
        self._settle_delivery()

    def deliver(self, parcel, day):
        if type(day) is not int or day < 0:
            raise ValueError("invalid day")
        if parcel not in self.fulfillments or self.fulfillments[parcel][0] != "ship":
            raise ValueError("unknown parcel")
        if parcel in self.deliveries:
            if self.deliveries[parcel] != day:
                raise ValueError("conflicting delivery")
            return
        self.deliveries[parcel] = day
        self._settle_delivery()

    def _settle_delivery(self):
        if self.pending or not self.deliveries:
            return
        if any(
            action == "ship" and ref not in self.deliveries
            for ref, (action, _) in self.fulfillments.items()
        ):
            return
        goods = sum(
            sum(self.tenders[unit])
            for ref in self.deliveries
            for unit in self.fulfillments[ref][1]
        )
        delay = max(self.deliveries.values()) - self.promised_day
        credit = self.rules.late_credit(self.service, goods, delay)
        if credit:
            self.ledger.append(Entry("credit", "delivery", credit, 0))

    def request_return(self, reference, units, day):
        if type(day) is not int or day < 0:
            raise ValueError("invalid day")
        keys = validate_request(reference, units)
        if reference in self.returns:
            if self.returns[reference] != (keys, day):
                raise ValueError("conflicting return")
            return
        if not keys or len(set(keys)) != len(keys):
            raise ValueError("invalid items")
        delivered = {
            key: arrival
            for ref, arrival in self.deliveries.items()
            for key in self.fulfillments[ref][1]
        }
        for key in keys:
            if key not in delivered or day < delivered[key]:
                raise ValueError("item not delivered")
            if not self.windows[key] or day - delivered[key] > self.windows[key]:
                raise ValueError("outside return policy")
            if any(key in previous for previous, _ in self.returns.values()):
                raise ValueError("return already requested")
        self.returns[reference] = (keys, day)

    def inspect(self, reference, *, accepted):
        if reference not in self.returns or type(accepted) is not bool:
            raise ValueError("invalid inspection")
        if reference in self.inspections:
            if self.inspections[reference] != accepted:
                raise ValueError("conflicting inspection")
            return
        self.inspections[reference] = accepted
        if accepted:
            keys, _ = self.returns[reference]
            wallet = sum(self.tenders[key][0] for key in keys)
            card = sum(self.tenders[key][1] for key in keys)
            self.ledger.append(Entry("refund", reference, wallet, card))
