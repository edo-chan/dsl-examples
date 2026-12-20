# Twelve chairs in two shipments

Pickup already charges the full order. Now a customer orders twelve chairs at
$10 each for delivery. A warehouse ships eight on Monday and four on Tuesday.
Monday’s notification arrives twice. How much should the customer pay each day?

<table>
<tr><th align="left"><a href="rules.py">Python</a></th><th align="left"><a href="rules.yaml">YAML</a></th></tr>
<tr><td valign="top"><pre>def capture(event, order_total):
    if event.kind == "order.picked_up":
        return order_total
<strong>    if event.kind == "shipment.sent":
        return event.shipment_total</strong>
    return None</pre></td><td valign="top"><pre>capture:
  order.picked_up: order.total
<strong>  shipment.sent: shipment.total</strong></pre></td></tr>
</table>

<details>
<summary>Check the charge amounts and the duplicate</summary>

The plan is $80 on Monday and $40 on Tuesday. The rule selects the amount.
The engine remembers each shipment reference within the order. An identical
retry is ignored. A different amount for the same reference raises an error.

Try changing <code>shipment.total</code> to <code>order.total</code> in the
YAML file. The first shipment now consumes the whole $120, so the second
shipment exceeds the balance and the test fails.

[Read the payment tests](test_payments.py) · [See the charge planner](order.py)
</details>

## What changed?

The bold lines are the [new rule](https://github.com/edo-chan/dsl-examples/commit/c28b1d9fb978ef82ae2e15c893a0049e94d5a098).
It adds two lines of Python or one line of YAML. Both versions need the same
eleven lines of tests, bringing the review to **thirteen lines or twelve**.
They share the charge planner. The YAML version also needs a
[35-line interpreter](dsl.py) and PyYAML.

Each call plans charges in cents for a single order in memory. No money moves.

## Run the tests

From this directory with Python 3.10 or later, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
```
