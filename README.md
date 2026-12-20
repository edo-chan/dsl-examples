# How much code do I have to read to review a new rule?

Pick a project to see its Python and YAML rules side by side. Each directory
contains everything you need to run that example on its own.

| Project | Python rule | YAML rule | Same tests | Python with tests | YAML with tests |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Card game](cards/) · Draw whenever you gain a life | 2 | 1 | 3 | **5** | **4** |
| [Payments](payments/) · Charge for each shipment | 2 | 1 | 11 | **13** | **12** |

I counted the nonblank lines added for each rule. Reading the whole rule file
for context takes six lines of Python or three lines of YAML in either project.
A Python dictionary could express these lookups just as briefly. The interesting
question is what happens when the new rule interacts with an existing one.

The engine stays the same for both versions of each rule. The YAML versions
require PyYAML and extra Python code to define and check their vocabulary.
That costs [21 lines for cards](cards/dsl.py) and [35 for payments](payments/dsl.py).
Adding a new verb means reviewing that code too.

## Run either project

```sh
git clone https://github.com/edo-chan/dsl-examples.git
cd dsl-examples
```

While [the examples are in review](https://github.com/edo-chan/dsl-examples/pull/1),
run `git switch codex/compare-rules`. Then follow the instructions in
[cards](cards/README.md#run-the-tests) or [payments](payments/README.md#run-the-tests).

## Reproduce the counts

The original [card](https://github.com/edo-chan/dsl-examples/commit/0b7570cf76b31fbb28b29868eda32f3e7ad8c9e3)
and [payment](https://github.com/edo-chan/dsl-examples/commit/c28b1d9fb978ef82ae2e15c893a0049e94d5a098)
commits each add a single rule and its tests. They predate the directory split,
so the diffs show the old filenames. Run this from the repository root.

```sh
for change in 0b7570c c28b1d9; do
  git show --format= --unified=0 "$change" |
    awk '/^\+\+\+ b\// {file = substr($0, 7); next}
         /^\+[[:space:]]*[^[:space:]]/ {count[file]++}
         END {for (file in count) print file, count[file]}'
done
grep -c '[^[:space:]]' cards/dsl.py payments/dsl.py
```
