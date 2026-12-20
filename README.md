# How much code do you read to review one new rule?

Start with a working game or checkout. Each one runs in two ways. In
`traditional/`, Python functions express the rules. In `dsl/`, a small
domain-specific language expresses them in YAML, and Python interprets them.
Each folder contains its own program and tests. You can copy one folder
out of the repository and run it on its own.

| Working example | Traditional Python | YAML DSL |
| --- | --- | --- |
| [Twin Tides](cards/) | [Card effects](cards/traditional/feature/rules.py) | [Card effects](cards/dsl/feature/rules.yaml) · [Interpreter](cards/dsl/parser/rules.py) |
| [Fashion checkout](payments/) | [Store policies](payments/traditional/feature/rules.py) | [Store policies](payments/dsl/feature/rules.yaml) · [Interpreter](payments/dsl/parser/rules.py) |

## Try a review

The `main` branch is the starting point. Open the [feature pull requests](https://github.com/edo-chan/dsl-examples/pulls)
and pick a question. Each PR changes both versions of one system.

- **Cards.** A three makes the next player draw one. Change it to draw six
  and then reverse play. Who draws, and whose turn is it?
- **Checkout.** A coupon currently discounts the entire cart. Give 20% off
  clothing only. If I buy an $80 shirt and a $20 hat, how much do I get
  back when I return the hat?

Start with **Files changed**. Then follow the calls you need to answer the
question. Which existing rules did you check? Which parts of the engine or
interpreter did you already trust?

The PR descriptions link the sections I opened on `main`. I count each
nonblank line once per version, including comments, and exclude lines the
feature removes or replaces. I leave out tests and command-line demos.
The result measures one reading path. Yours may be shorter or longer.

## Run locally

Use Python 3.10 or later. The traditional versions use the standard library.
Only the DSL versions need PyYAML. The [game instructions](cards/README.md#play-a-match)
and [checkout instructions](payments/README.md#replay-the-order) include
commands for both versions and their tests.
