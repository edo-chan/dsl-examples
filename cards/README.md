# Twin Tides

Play a two-to-four-player card game in the terminal. Each turn, choose a card
and one of two docks. A card that could go on **either** dock forms a bridge.
Your choice changes which bridge the next player can make.

## The new rule

A five used to be an ordinary card. Now if it bridges both docks, reverse
direction, give each rival with one card two more cards in the new turn order,
then skip the next player. Playing your last card still wins immediately.

[Play before the change](https://github.com/edo-chan/dsl-examples/tree/55cd37d9fad0cea758deabb30c707ba07df5b39d/cards) · [Review the rule and tests](https://github.com/edo-chan/dsl-examples/commit/5b25f6a30da5125026d8fb5344ea7cdb5c821900)

<table>
<tr><th align="left"><a href="rules.py">Python · 6 lines added</a></th><th align="left"><a href="rules.yaml">YAML · 5 lines added</a></th></tr>
<tr><td valign="top"><pre>elif card.number == 5 and bridge:
    table.reverse()
    for seat in table.rivals():
        if len(table.hands[seat]) == 1:
            table.draw(seat, 2)
    table.steps = 2</pre></td><td valign="top"><pre>- when: {number: 5, bridge: true}
  then:
    - reverse
    - {draw: 2, target: rivals, at_most: 1}
    - skip</pre></td></tr>
</table>

The same 15 lines of tests bring the review to **21 lines or 20**.
The [interpreter](dsl.py) already knows these actions. No rival can have
zero cards in a live round, so `at_most: 1` selects rivals on their last card.

### What happens on seed 22?

The docks show Bay-5 and Cove-6. P1 and P2 each have one card left. P3 plays
Cove-5 on the second dock. It matches the first by number and the second by
port. Who plays next?

<details>
<summary>Follow the turn</summary>

Before the change, P4 plays next. With the house rule, P2 draws two cards,
then P1 draws two. P2 loses the next turn, so P1 plays. The rule triggers three times
over the match. With the same seed on Python 3.14.6, the winner changes
from P1 to P4.

</details>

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
.venv/bin/python game.py --rules python --players 4 --auto --seed 22
.venv/bin/python game.py --rules yaml --players 4 --auto --seed 22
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
| 5 | On a bridge, reverse, give each one-card rival two cards, then skip. |
| 6 | On a bridge, each rival with at most two cards draws one. |

Your last card wins the round immediately, before any effects. If nobody
goes out in 80 turns, fewest cards wins. Break ties by lowest sum of numbers,
then clockwise from the starting seat. The starting seat rotates each round.
Win two rounds to take the match.

[Python rules](rules.py) · [YAML rules](rules.yaml) · [Interpreter](dsl.py) · [Game](game.py) · [Tests](test_cards.py)
