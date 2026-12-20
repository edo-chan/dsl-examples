# How much code do I have to read to review a new rule?

I built a [playable card game](cards/) and a [fashion checkout](payments/).
Both work at [this starting point](https://github.com/edo-chan/dsl-examples/tree/55cd37d9fad0cea758deabb30c707ba07df5b39d).
Then I changed one rule in each. Follow a diff to see the Python version,
the YAML version and the tests they share.

| New rule | Python | YAML | Same tests | Python with tests | YAML with tests |
| --- | ---: | ---: | ---: | ---: | ---: |
| [A five that matches both docks](https://github.com/edo-chan/dsl-examples/commit/5b25f6a30da5125026d8fb5344ea7cdb5c821900) | 6 | 5 | 15 | **21** | **20** |
| [One credit for a late order](https://github.com/edo-chan/dsl-examples/commit/845bc3e3f20b9b670deea5e287f7099d63378e88) | 5 | 2 | 28 | **33** | **30** |

These are nonblank lines added. Each diff uses actions the interpreter already
supports. A new action would require reviewing its implementation too. Counting
lines tells me the size of the change. It can't tell me how much context I'll
need to understand it.

## Try a change

- **[Twin Tides](cards/)** — Run the same four-player match with seed 22. The
  new rule for bridging fives changes which players draw cards and who wins the match.
- **[Fashion checkout](payments/)** — Replay the same $150 order. Deliver
  the second parcel a day earlier. The credit drops from $10 to $5.

Each directory is a standalone project. The Python and YAML rules for
each project run on the same engine.

```sh
git clone https://github.com/edo-chan/dsl-examples.git
cd dsl-examples
```

While [the examples are in review](https://github.com/edo-chan/dsl-examples/pull/1), run
`git switch codex/compare-rules`. Follow the instructions in the project you
want to try.

To replay the baseline and the updated examples without switching branches,
run these commands at the repository root with Python 3.10 or later. The
Python versions use only the standard library.

```sh
before=$(mktemp -d)
git archive 55cd37d cards payments | tar -x -C "$before"
python3 "$before/cards/game.py" --players 4 --auto --seed 22
python3 cards/game.py --players 4 --auto --seed 22
python3 "$before/payments/shop.py"
python3 payments/shop.py
```

## How much code sits underneath?

| Project | Complete Python rules | Complete YAML rules | Engine and demo used by both | Extra Python for YAML |
| --- | ---: | ---: | ---: | ---: |
| Cards | [22](cards/rules.py) | [18](cards/rules.yaml) | [152](cards/game.py) | [88](cards/dsl.py) |
| Payments | [23](payments/rules.py) | [10](payments/rules.yaml) | [162](payments/order.py) + [49](payments/shop.py) | [88](payments/dsl.py) |

These counts include the new rules. Each YAML version also uses PyYAML.
Both special-rule commits left the engines and interpreters alone.

## Reproduce the counts

Run this in Bash or Zsh at the repository root. The first command counts
additions in the two rule commits. The last counts the current source files.

```sh
for change in 5b25f6a 845bc3e; do
  git show --format= --unified=0 "$change" |
    awk '/^\+\+\+ b\// {file = substr($0, 7); next}
         /^\+[[:space:]]*[^[:space:]]/ {count[file]++}
         END {for (file in count) print file, count[file]}'
done
grep -c '[^[:space:]]' cards/{game,dsl,rules}.py payments/{order,shop,dsl,rules}.py cards/rules.yaml payments/rules.yaml
```
