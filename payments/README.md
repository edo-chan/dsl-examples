# Fashion checkout

Follow one fictional $150 order through a discount, a split payment, a stock
shortage, two deliveries and a return. This is an in-memory simulation.
It has no connection to a real store, payment provider or bank.

## The new rule

Standard delivery now earns a wallet credit when at least $75 of merchandise
ships after discounts. Give $5 for three to six days late, or $10 for seven
or more. Award one credit per order, even when several parcels arrive late.

[Checkout before the change](https://github.com/edo-chan/dsl-examples/tree/55cd37d9fad0cea758deabb30c707ba07df5b39d/payments) · [Review the rule and tests](https://github.com/edo-chan/dsl-examples/commit/845bc3e3f20b9b670deea5e287f7099d63378e88)

<table>
<tr><th align="left"><a href="rules.py">Python · 5 lines added</a></th><th align="left"><a href="rules.yaml">YAML · 2 lines added</a></th></tr>
<tr><td valign="top"><pre>if service == "standard" and goods &gt;= 7500:
    if days_late &gt;= 7:
        return 1000
    if days_late &gt;= 3:
        return 500</pre></td><td valign="top"><pre>- {service: standard, min_goods: 7500, days_late: 7, wallet: 1000}
- {service: standard, min_goods: 7500, days_late: 3, wallet: 500}</pre></td></tr>
</table>

The same 28 lines of tests bring the review to **33 lines or 30**.
The [interpreter](dsl.py) stops at the first match. If the three-day rule
comes first, a seven-day delay pays only $5. Try swapping the two rows and
running the tests.

## Replay the order

Run these commands from `payments/` with Python 3.10 or later.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python shop.py --rules python
.venv/bin/python shop.py --rules yaml
.venv/bin/python -m unittest -v
```

Try `.venv/bin/python shop.py --rules yaml --last-day 11`. The last parcel
is now six days late. The credit drops to $5 and the refund stays the same.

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
- Return clothing within 30 days and accessories within 14 days of delivery.
  Final sale items are excluded. Inspection accepts or rejects a whole
  return request. Refund the original tenders for accepted items. Postage
  stays paid. Each item gets one return request.
- State lasts for one order in one process. Authorization and inspection
  are simulated decisions. Warehouses supply the list of items they can ship.

[Python policies](rules.py) · [YAML policies](rules.yaml) · [Interpreter](dsl.py) · [Order](order.py) · [Tests](test_payments.py)
