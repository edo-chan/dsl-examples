# How much of the old code do I need to read?

Take two feature requests. Open the change and try answering the question
before you follow the links to the existing code.

- **[Draw six, then reverse](cards/)** — P1 plays a three. Who draws six cards and who plays next?
- **[20% off clothing](payments/)** — An $80 shirt and a $20 hat cost $84 after the coupon. How much do I get back if I return the hat?

In each project, open `feature/` to compare `rules.py` and `rules.yaml` side
by side. Open `parser/dsl.py` to see how Python reads and runs the YAML rules.

## What I opened

I traced both features through the [code before either change](https://github.com/edo-chan/dsl-examples/tree/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae).
Each row counts **unchanged lines** in the linked excerpts. The Python and
YAML columns include the same shared code. The YAML column also includes the
specific interpreter code I opened to check how the language works.

| Question | Python | YAML | Where the numbers come from |
| --- | ---: | ---: | --- |
| [Who draws and who goes next?](cards/README.md#what-i-opened) | **28** | **49** | 3 existing rule lines each, 25 shared game lines, 21 more to trace YAML execution |
| [What happens to the hat?](payments/README.md#what-i-opened) | **30** | **39** | 3 Python or 2 YAML rule lines, 27 shared checkout lines, 10 more to trace the YAML coupon |

This is one reading path. It measures how much code is in the excerpts I
chose, so it depends on the questions you ask. It can't tell how long you
spent reading, or what you already knew.

For instance, if you trust how both versions execute an ordered sequence of
actions, you can skip the interpreter. If you already know how drawing and
reversing work, you can skip those game methods too. The coupon changes how
the checkout divides money between items. Even an experienced reviewer has
a reason to follow the amount all the way to the refund.

## Check the count

Start with the [game diff](https://github.com/edo-chan/dsl-examples/commit/61f012fdc17e80f4bae20521fd4e7f3b38cbd518) or [coupon diff](https://github.com/edo-chan/dsl-examples/commit/a7554393523cacc8ded9fc8f8ca7bdf90c659c73).
The project pages link every source range to the same starting revision.
Count each nonblank line once, including comments. Drop the old lines
removed or replaced in that feature's diff. Unchanged lines shown as
surrounding context in GitHub still count. New code, tests, command-line
demos and unrelated paths are outside this measure.

| Reading path | Baseline lines opened | Old lines replaced | Unchanged lines |
| --- | ---: | ---: | ---: |
| Game in Python | 29 | 1 | 28 |
| Game in YAML | 50 | 1 | 49 |
| Checkout in Python | 42 | 12 | 30 |
| Checkout in YAML | 52 | 13 | 39 |

## Run the examples

```sh
git clone https://github.com/edo-chan/dsl-examples.git
cd dsl-examples
```

While [the examples are in review](https://github.com/edo-chan/dsl-examples/pull/1), run
`git switch codex/compare-rules`. Each project runs on its own with Python
3.10 or later. Follow [the game instructions](cards/README.md#play-a-match)
or [the checkout instructions](payments/README.md#replay-the-order).
