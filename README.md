# How much code do I have to read to review a new rule?

Two independent projects implement the same policies in Python and a YAML DSL.
Each pair runs on the same engine and has to pass the same tests.

| Project | Try it |
| --- | --- |
| [Twin Tides](cards/) | Play a match against up to three bots, or replay it from a seed. |
| [Fashion checkout](payments/) | Follow an order through a cancellation, two shipments and a partial refund. |

```sh
git clone https://github.com/edo-chan/dsl-examples.git
cd dsl-examples
```

While [the examples are in review](https://github.com/edo-chan/dsl-examples/pull/1),
run `git switch codex/compare-rules`. Each project has its own setup instructions.
