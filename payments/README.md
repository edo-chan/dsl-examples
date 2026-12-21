# Fashion checkout

Follow a fictional order through payment, cancellation, two shipments and
a partial refund. LOOK20 discounts the whole cart. No money moves.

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

## Follow the money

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
  the discounted total in integer cents by cumulative price, then uses wallet
  funds in cart order. Later cancellations leave the original prices intact.
- The first shipment collects postage. A full cancellation releases the
  entire hold. Each shipment or cancellation has its own reference.
- Delivery compensation is evaluated once, when every item is canceled or
  delivered. Count only shipped goods after discounts, before returns and
  excluding postage. Use the latest arrival date. The first matching rule
  pays one wallet credit. Express costs $12 and takes two days. An express
  order of at least $50 earns $12 back if it arrives at least one day late.
  In `dsl/`, $100 or more of shipped goods arriving at least two days
  late earns $20 for express delivery. This rule comes first, so an order
  that qualifies for both earns $20 total. In `traditional/` it still earns $12.
- Return clothing within 30 days and accessories within 14 days of delivery.
  Final sale items are excluded. Inspection accepts or rejects a whole
  return request. Refund the original tenders for accepted items. Postage
  stays paid. Each item gets one return request.
- State lasts for one order in one process. Authorization and inspection
  are simulated decisions. Warehouses supply the list of items they can ship.
