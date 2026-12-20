# Fashion checkout

Follow a fictional order through payment, cancellation, two shipments and
a partial refund. LOOK20 discounts the whole cart. CLOTHES20 discounts only
clothing. No money moves.

| Version | Rules | Program | Tests |
| --- | --- | --- | --- |
| [Traditional](traditional/) | [Python](traditional/feature/rules.py) | [order.py](traditional/order.py) | [Scenarios](traditional/test_payments.py) |
| [DSL](dsl/) | [YAML](dsl/feature/rules.yaml) · [Parser and interpreter](dsl/parser/rules.py) | [order.py](dsl/order.py) | [Scenarios](dsl/test_payments.py) |

## Replay the order

From `payments/traditional/` with Python 3.10 or later, run

```sh
python3 shop.py
python3 -m unittest -v
```

From `payments/dsl/`, install PyYAML in a local environment and run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python shop.py
.venv/bin/python -m unittest -v
```

Add `--last-day 11` to either run. The last parcel is now six days late.
The wallet credit drops to $5 and the refund stays the same.

## Try the clothing coupon

Add `--coupon CLOTHES20` to either `shop.py` command. Of the $150 in the
cart, only the $70 jacket and $40 shirt qualify. The discount is $22. The
hat and tights keep their original prices.

In a smaller example, the customer pays $84 for an $80 shirt and a $20 hat.
Returning the hat refunds the full $20. Run this from `payments/traditional/`
or replace `python3` with `.venv/bin/python` in `payments/dsl/`.

```sh
python3 -m unittest test_payments.OrderTests.test_clothing_coupon_preserves_full_hat_refund
```

## Follow the money with LOOK20

The cart has a $70 jacket, a $40 shirt, a $25 hat and $15 tights.
The LOOK20 coupon takes 20% off orders of $100 or more. Standard shipping
is free from $60 after discounts. The order is due on day 5.

| Event | Wallet | Card | Why |
| --- | ---: | ---: | --- |
| Hold | $20 | $100 | The customer uses $20 of store credit first. |
| Release | $0 | $12 | The tights sell out before shipping. |
| Capture east | $20 | $36 | The jacket ships. |
| Capture west | $0 | $52 | The shirt and hat ship together. |
| Credit | $10 | $0 | Only $108 of goods shipped. The last parcel is seven days late. |
| Refund | $20 | $36 | The jacket is too large. It passes inspection. |

The east parcel arrives on day 8, the west on day 12. The script deliberately
replays shipment, delivery and inspection events. Each ledger entry occurs
once. A declined authorization prevents shipment.

## What the model assumes

- Prices include tax. Each physical item has a unique key. The order allocates
  the discount across eligible items in integer cents, then uses wallet
  funds in cart order. Later cancellations leave the original prices intact.
- CLOTHES20 has no minimum spend and requires at least one clothing item.
- The first shipment collects postage. A full cancellation releases the
  entire hold. Each shipment or cancellation has its own reference.
- Delivery compensation is evaluated once, when every item is canceled or
  delivered. Count only shipped goods after discounts, before returns and
  excluding postage. Use the latest arrival date. The first matching rule
  pays one wallet credit. Express costs $12 and takes two days. An express
  order of at least $50 earns $12 back if it arrives at least one day late.
- Return clothing within 30 days and accessories within 14 days of delivery.
  Final sale items are excluded. Inspection accepts or rejects a whole
  return request. Refund the original tenders for accepted items. Postage
  stays paid. Each item gets one return request.
- State lasts for one order in one process. Authorization and inspection
  are simulated decisions. Warehouses supply the list of items they can ship.
