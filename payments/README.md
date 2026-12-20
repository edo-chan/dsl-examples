# Fashion checkout

Apply `CLOTHES20` to an $80 shirt and a $20 hat. The shirt is clothing and
the hat is an accessory. Checkout shows $84. If the customer returns the hat,
how much do they get back?

[Open the feature diff](https://github.com/edo-chan/dsl-examples/commit/a7554393523cacc8ded9fc8f8ca7bdf90c659c73) · [See the earlier checkout](https://github.com/edo-chan/dsl-examples/tree/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments)

<table>
<tr><th align="left"><a href="feature/rules.py">Python policy</a></th><th align="left"><a href="feature/rules.yaml">YAML policy</a></th></tr>
<tr><td valign="top"><pre>if code == "CLOTHES20":
    return 20, "clothing"</pre></td><td valign="top"><pre>CLOTHES20: {minimum: 0, percent: 20, category: clothing}</pre></td></tr>
</table>

<details>
<summary>Follow the refund</summary>

The hat should get a $20 refund. Give the old checkout the correct $16
discount and it spreads the remaining $84 across both items. It assigns
$67.20 to the shirt and $16.80 to the hat. The customer loses $3.20 on
the return even though the original total was right.

The [new checkout](order.py#L46-L77) allocates the discount among eligible
items only. It assigns $64 to the shirt and $20 to the hat. The same
per-item amounts drive captures, cancellations and refunds.

</details>

## What I opened

| Which version | Question and existing source | Old lines | Unchanged |
| --- | --- | ---: | ---: |
| Python | How is the existing Python coupon priced? [rules.py L1-6](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments/rules.py#L1-L6) | 6 | 3 |
| YAML | What does the existing YAML coupon specify? [rules.yaml L1-2](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments/rules.yaml#L1-L2) | 2 | 2 |
| Both | Does each item already have a category? [order.py L6-9](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments/order.py#L6-L9) | 4 | 4 |
| Both | Where is the discount divided among the items? [order.py L46-63](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments/order.py#L46-L63) | 17 | 8 |
| Both | Which amounts are captured for a shipment? [order.py L100-109](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments/order.py#L100-L109) | 10 | 10 |
| Both | What amount goes back for an accepted return? [order.py L176-180](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments/order.py#L176-L180) | 5 | 5 |
| YAML interpreter | Does the coupon schema allow a category? [dsl.py L29-35](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments/dsl.py#L29-L35) | 7 | 6 |
| YAML interpreter | What does the interpreter give checkout? [dsl.py L74-80](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/payments/dsl.py#L74-L80) | 7 | 4 |

I traced a valid order with free shipping through two captures and an
accepted return. I skipped shipping eligibility, return windows and late
delivery credits. I checked the YAML schema because the old language
could only describe a percentage and a minimum spend.

That left **30 unchanged lines for Python and 39 for YAML**. The shared
checkout accounts for 27 in each version. The first category coupon
requires a change to the allocation logic and the YAML interpreter. A
second coupon for a different category can reuse both.

[How I counted the lines](../README.md#check-the-count)

## Replay the order

Run these commands from `payments/` with Python 3.10 or later.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python shop.py --rules python
.venv/bin/python shop.py --rules yaml
.venv/bin/python -m unittest -v
```

The demo uses a fictional store and never sends a payment. Run the same
$150 order with the new coupon to see the jacket and shirt qualify while
the accessory and final-sale item stay full price.

```sh
.venv/bin/python shop.py --rules python --coupon CLOTHES20
.venv/bin/python shop.py --rules yaml --coupon CLOTHES20
.venv/bin/python -m unittest test_payments.OrderTests.test_clothing_coupon_preserves_full_hat_refund
```

The two demo runs discount $110 of clothing by $22. The focused test uses
the $80 shirt and $20 hat from the question above.

## Follow the money with the original LOOK20 coupon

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
  the discount across eligible items in integer cents by cumulative price, then uses wallet
  funds in cart order. Later cancellations leave the original prices intact.
- CLOTHES20 has no minimum. A cart without clothing is ineligible.
  Each item has one category. LOOK20 continues to apply to all items.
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

[Python policies](feature/rules.py) · [YAML policies](feature/rules.yaml) · [Parser and interpreter](parser/dsl.py) · [Order](order.py) · [Tests](test_payments.py)
