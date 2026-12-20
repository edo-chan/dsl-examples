# Card 301

Drawing a card already grants one life. The new card says that whenever you gain
one life, you draw a card. With both cards in play, what happens when you draw
from a deck with three cards left?

<table>
<tr><th align="left"><a href="rules.py">Python</a></th><th align="left"><a href="rules.yaml">YAML</a></th></tr>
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

[Read the card tests](test_cards.py) · [See the game loop](game.py)
</details>

## What changed?

The bold lines are the [new rule](https://github.com/edo-chan/dsl-examples/commit/0b7570cf76b31fbb28b29868eda32f3e7ad8c9e3).
It adds two lines of Python or one line of YAML. The same three lines of tests
bring the review to **five lines or four**. The game loop is the same in both
versions. The YAML version also needs a [21-line interpreter](dsl.py) and PyYAML.

Try deleting `gain_life: draw` from [rules.yaml](rules.yaml) and run the tests
again. The first draw still gives you a life. What would trigger the next draw?

## Run the tests

From this directory with Python 3.10 or later, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
```
