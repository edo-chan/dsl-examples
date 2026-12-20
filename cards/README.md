# Twin Tides

Play a two-to-four-player card game in the terminal. Each turn, choose a card
and one of two docks. A card that could go on **either** dock forms a bridge.
Your choice changes which bridge the next player can make.

## Play a match

Run these commands from `cards/` with Python 3.10 or later.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python game.py --rules yaml --players 4
```

You are P1. Enter a move number, or `q` to leave. The other seats play
random legal moves. To let the bots play every seat and compare versions, run

```sh
.venv/bin/python game.py --rules python --players 4 --auto --seed 7
.venv/bin/python game.py --rules yaml --players 4 --auto --seed 7
.venv/bin/python -m unittest -v
```

## How to play

The deck has two copies of each number from 1 to 6 in four ports. Each player
gets six cards. Turn up one card per dock and start clockwise. Match the
port or number on either dock. You must play if you can. Otherwise draw once
and pass. When the stock runs out, shuffle the covered cards back in. If
nothing is left to draw, take as many cards as are available.

| Number | Effect |
| --- | --- |
| 1 | Play again if you bridged both docks. |
| 2 | Reverse direction. |
| 3 | The next player draws one. |
| 4 | Skip the next player. |
| 5 | No special effect. |
| 6 | On a bridge, each rival with at most two cards draws one. |

Your last card wins the round immediately, before any effects. If nobody
goes out in 80 turns, fewest cards wins. Break ties by lowest sum of numbers,
then clockwise from the starting seat. The starting seat rotates each round.
Win two rounds to take the match.

[Python rules](rules.py) · [YAML rules](rules.yaml) · [Interpreter](dsl.py) · [Game](game.py) · [Tests](test_cards.py)
