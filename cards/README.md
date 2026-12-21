# Twin Tides

Play a two-to-four-player card game or replay the same match with bots.
In `dsl/`, P1 plays a three with cards remaining in a clockwise
four-player game. Play reverses. P4 draws six and misses a turn, so P3
plays next. In `traditional/`, P2 still draws one and plays next.

| Version | Rules | Program | Tests |
| --- | --- | --- | --- |
| [Traditional](traditional/) | [Python](traditional/feature/rules.py) | [game.py](traditional/game.py) | [Scenarios](traditional/test_cards.py) |
| [DSL](dsl/) | [YAML](dsl/feature/rules.yaml) · [Parser and interpreter](dsl/parser/rules.py) | [game.py](dsl/game.py) | [Scenarios](dsl/test_cards.py) |

## Play a match

From `cards/traditional/` with Python 3.10 or later, run

```sh
python3 game.py --players 4 --auto --seed 22
python3 -m unittest -v
```

From `cards/dsl/`, install PyYAML in a local environment and run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python game.py --players 4 --auto --seed 22
.venv/bin/python -m unittest -v
```

To play as P1, omit `--auto`. Choose a move by number or enter `q` to quit.
With `--auto`, replay the same seed to see where the rules diverge.

## How to play

Each turn, choose a card and one of two docks. A card that can go on
either dock forms a bridge. Your choice changes the next player's options.

The deck has two copies of each number from 1 to 6 in four ports. Each player
gets six cards. Turn up one card per dock and start clockwise. Match the
port or number on either dock. You must play if you can. Otherwise draw once
and pass. When the stock runs out, shuffle the covered cards back in. If
nothing is left to draw, take as many cards as are available.

| Number | Effect |
| --- | --- |
| 1 | Play again if you bridged both docks. |
| 2 | Reverse direction. |
| 3 | `dsl/` reverses play, makes the next player draw six and skips their turn. `traditional/` makes the next player draw one. |
| 4 | Skip the next player. |
| 5 | On a bridge, reverse, give each one-card rival two cards, then skip. |
| 6 | On a bridge, each rival with at most two cards draws one. |

Your last card wins the round immediately, before any effects. If nobody
goes out in 80 turns, fewest cards wins. Break ties by lowest sum of numbers,
then clockwise from the starting seat. The starting seat rotates each round.
Win two rounds to take the match.
