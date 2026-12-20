# Fashion checkout

Follow one fictional $150 order through a discount, a split payment, a stock
shortage, two deliveries and a return. This is an in-memory simulation.
It has no connection to a real store, payment provider or bank.

## Replay the order

Run these commands from `payments/` with Python 3.10 or later.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python shop.py --rules python
.venv/bin/python shop.py --rules yaml
.venv/bin/python -m unittest -v
```

## Follow the money

[The cart](shop.py) has a $70 jacket, a $40 shirt, a $25 hat and $15 tights.
The LOOK20 coupon takes 20% off orders of $100 or more. Standard shipping
is free from $60 after discounts. The order is due on day 5.

| Event | Wallet | Card | Why |
| --- | ---: | ---: | --- |
| Hold | $20 | $100 | The customer uses $20 of store credit first. |
| Release | $0 | $12 | The tights sell out before shipping. |
| Capture east | $20 | $36 | The jacket ships. |
| Capture west | $0 | $52 | The shirt and hat ship together. |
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
- Return clothing within 30 days and accessories within 14 days of delivery.
  Final sale items are excluded. Inspection accepts or rejects a whole
  return request. Refund the original tenders for accepted items. Postage
  stays paid. Each item gets one return request.
- State lasts for one order in one process. Authorization and inspection
  are simulated decisions. Warehouses supply the list of items they can ship.

[Python policies](rules.py) · [YAML policies](rules.yaml) · [Interpreter](dsl.py) · [Order](order.py) · [Tests](test_payments.py)
