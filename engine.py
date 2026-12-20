"""Deterministic, in-memory examples. Each call starts a new game or order."""

from dataclasses import dataclass


def play(after, deck_size, first="draw"):
    """Record successful actions. Drawing from an empty deck ends the chain."""
    if type(deck_size) is not int or deck_size < 0:
        raise ValueError("invalid deck size")
    history = []
    action = first
    while action is not None:
        if action in ("draw", "put"):
            if not deck_size:
                break
            deck_size -= 1
        elif action == "gain_life":
            if history and history[-1] == "gain_life":
                raise ValueError("life gain triggers itself indefinitely")
        else:
            raise ValueError("unknown card action")
        history.append(action)
        action = after(action)
    return history


@dataclass(frozen=True)
class Event:
    kind: str
    reference: str
    shipment_total: int | None = None


def captures(capture, order_total, events):
    """Plan charges in cents for one order. No payment API is involved."""
    if type(order_total) is not int or order_total <= 0:
        raise ValueError("invalid order total")
    charges = {}
    remaining = order_total
    for event in events:
        if not event.reference:
            raise ValueError("missing reference")
        if event.kind == "shipment.sent" and (
            type(event.shipment_total) is not int or event.shipment_total <= 0
        ):
            raise ValueError("invalid shipment total")
        amount = capture(event, order_total)
        if amount is None:
            continue
        if type(amount) is not int or amount <= 0:
            raise ValueError("invalid charge")
        if event.reference in charges:
            if charges[event.reference] != amount:
                raise ValueError("conflicting delivery")
            continue
        if amount > remaining:
            raise ValueError("charge exceeds order balance")
        charges[event.reference] = amount
        remaining -= amount
    return charges
