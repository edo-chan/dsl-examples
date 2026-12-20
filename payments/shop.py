"""Replay one fictional fashion order, from checkout through a partial refund."""

import argparse

from order import Item, Order


def shop(rules, last_day, coupon="LOOK20"):
    order = Order(
        rules,
        {
            "jacket": Item(7000),
            "shirt": Item(4000),
            "hat": Item(2500, "accessories"),
            "tights": Item(1500, "final_sale"),
        },
        coupon=coupon,
        wallet=2000,
    )
    print(
        f"Cart ${order.subtotal / 100:.2f}  Coupon ${order.discount / 100:.2f}  "
        f"Shipping ${order.fee / 100:.2f}  Due day {order.promised_day}"
    )
    order.authorize(approved=True)
    order.fulfill("cancel", "out-of-stock", ["tights"])
    order.fulfill("ship", "east", ["jacket"])
    order.fulfill("ship", "west", ["shirt", "hat"])
    order.fulfill("ship", "east", ["jacket"])
    order.deliver("east", day=8)
    order.deliver("west", day=last_day)
    order.deliver("west", day=last_day)
    order.request_return("too-large", ["jacket"], day=14)
    order.inspect("too-large", accepted=True)
    order.inspect("too-large", accepted=True)
    print(f"East delivered day 8. West delivered day {last_day}. Jacket returned.")
    print("Event      Reference          Wallet       Card")
    for entry in order.ledger:
        print(
            f"{entry.kind:10} {entry.reference:16} ${entry.wallet / 100:7.2f}   ${entry.card / 100:7.2f}"
        )
    return order


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rules", choices=["python", "yaml"], default="python")
    cli.add_argument(
        "--last-day", type=int, default=12, help="delivery day for the west parcel"
    )
    cli.add_argument(
        "--coupon", default="LOOK20", help="coupon code to apply at checkout"
    )
    args = cli.parse_args()
    if args.rules == "python":
        from feature import rules
    else:
        from parser import dsl as rules
    shop(rules, args.last_day, args.coupon)
