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

On this branch, only the Python rules in `traditional/` change. The programs in
`dsl/` still use the original rules. For a quick comparison, open the
first commit of each PR to see just the two rules.

The `main` branch is the starting point. Open the [feature pull requests](https://github.com/edo-chan/dsl-examples/pulls)
and pick a question.

- **Cards.** A three used to make the next player draw one. Now reverse
  direction, make the next player draw six and skip their turn. With four
  players going clockwise, P1 plays a three. Who draws and who plays next?
- **Checkout.** Express orders of at least $50 earn $12 for a delay of at
  least one day. Add a $20 credit for express orders of at least $100 that
  arrive two or more days late. What happens when both rules match?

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
