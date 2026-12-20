# How much code do I have to read to review a new rule?

I added the same two rules in Python and in a small YAML language. Each link opens the
commit for just that rule, including the tests both versions have to pass.

| Change | New Python | New YAML | Shared tests | Python + tests | YAML + tests |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Draw on life gain](https://github.com/edo-chan/dsl-examples/commit/0b7570cf76b31fbb28b29868eda32f3e7ad8c9e3) | 2 | 1 | 3 | **5** | **4** |
| [Charge per shipment](https://github.com/edo-chan/dsl-examples/commit/c28b1d9fb978ef82ae2e15c893a0049e94d5a098) | 2 | 1 | 11 | **13** | **12** |

These are nonblank lines added. If I read the entire rule file for context, each
example is **6 lines of Python or 3 lines of YAML**, plus the same tests. I still
have to understand how the rules interact. Try predicting each outcome before
opening the answer.

## Card 301

Drawing a card already grants one life. The new card says that whenever you gain
one life, you draw a card. With both cards in play, what happens when you draw
from a deck with three cards left?

<table>
<tr><th align="left"><a href="cards.py">Python</a></th><th align="left"><a href="cards.yaml">YAML</a></th></tr>
<tr><td valign="top"><pre>def after(event):
    if event == "draw":
        return "gain_life"
<strong>    if event == "gain_life":
        return "draw"</strong>
    return None</pre></td><td valign="top"><pre>after:
  draw: gain_life
<strong>  gain_life: draw</strong></pre></td></tr>
</table>

<details>
<summary>Follow the three draws</summary>

The first draw grants one life. That life triggers a second draw, which grants
another life. You draw all three cards and gain three life. The next draw fails
because the deck is empty, so the chain ends. Putting a card into your hand
with <code>put</code> consumes a card without starting the chain.

[Read the card tests](test_rules.py#L12-L31) · [See the game loop](engine.py#L6-L24)
</details>

## Twelve chairs in two shipments

Pickup already charges the full order. Now a customer orders twelve chairs at
$10 each for delivery. A warehouse ships eight on Monday and four on Tuesday.
Monday’s notification arrives twice. How much should the customer pay each day?

<table>
<tr><th align="left"><a href="payments.py">Python</a></th><th align="left"><a href="payments.yaml">YAML</a></th></tr>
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

[Read the payment tests](test_rules.py#L34-L69) · [See the charge planner](engine.py#L27-L60)
</details>

## What the comparison costs

Both implementations use the same [53-line Python engine](engine.py). The YAML
version also needs [45 lines of Python](dsl.py) to read and interpret the rules,
plus PyYAML. Those counts include all nonblank lines, including comments and
docstrings. Both rule commits leave the engine and interpreter untouched.

The examples save one line per change. A Python dictionary could express these
particular lookups just as briefly. What I find useful about the YAML version
is that I can see all the permitted actions and amount fields in [one place](dsl.py#L32-L45).
Adding a new verb means reviewing that implementation too. Line counts measure
the size of the change. They can’t tell us how long a review takes.

## Run it locally

Use Python 3.10 or later. The examples run in memory with a single player or a
single order per call. Amounts are integer cents. No payments are sent.

```sh
git clone --branch codex/compare-rules https://github.com/edo-chan/dsl-examples.git
cd dsl-examples
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
```

To reproduce the counts, run this in the clone. Each commit adds lines only.
The final two counts cover the entire shared engine and YAML interpreter.

```sh
for change in 0b7570c c28b1d9; do
  git show --format= --unified=0 "$change" |
    awk '/^\+\+\+ b\// {file = substr($0, 7); next}
         /^\+[[:space:]]*[^[:space:]]/ {count[file]++}
         END {for (file in count) print file, count[file]}'
done
grep -c '[^[:space:]]' engine.py dsl.py
```
