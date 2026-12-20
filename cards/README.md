# Twin Tides

Four players sit clockwise in order. P1 plays a three on the first turn.
Threes used to make the next player draw one card. Now the next player draws
six and the direction reverses. Who draws, and who goes next?

[Open the feature diff](https://github.com/edo-chan/dsl-examples/commit/61f012fdc17e80f4bae20521fd4e7f3b38cbd518) · [See the earlier game](https://github.com/edo-chan/dsl-examples/tree/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards)

<table>
<tr><th align="left"><a href="feature/rules.py">Python</a></th><th align="left"><a href="feature/rules.yaml">YAML</a></th></tr>
<tr><td valign="top"><pre>elif card.number == 3:
    table.draw(next(table.rivals()), 6)
    table.reverse()</pre></td><td valign="top"><pre>- when: {number: 3}
  then: [{draw: 6, target: next}, reverse]</pre></td></tr>
</table>

<details>
<summary>Follow the turn</summary>

P2 takes the six cards. The direction then reverses and P4 plays next.
Swap the actions and P4 would draw instead. A final card ends the round
before either effect. If the stock runs out, the game recycles covered
cards and draws as many as it can.

</details>

## What I opened

| Which version | Question and existing source | Old lines | Unchanged |
| --- | --- | ---: | ---: |
| Python | Which Python rules already reverse or draw? [rules.py L11-14](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/rules.py#L11-L14) | 4 | 3 |
| YAML | Which YAML rules already reverse or draw? [rules.yaml L6-9](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/rules.yaml#L6-L9) | 4 | 3 |
| Both | Who counts as the next player? What does reversing do? [game.py L42-49](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/game.py#L42-L49) | 7 | 7 |
| Both | What happens if the stock runs out? [game.py L51-60](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/game.py#L51-L60) | 10 | 10 |
| Both | When does a play end the round? How is the next seat chosen? [game.py L81](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/game.py#L81), [game.py L92-95](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/game.py#L92-L95), [game.py L101](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/game.py#L101), [game.py L111-112](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/game.py#L111-L112) | 8 | 8 |
| YAML interpreter | How does YAML execute a list of actions and select a target? [dsl.py L79-99](https://github.com/edo-chan/dsl-examples/blob/cc6076134a0ba02f1d1a3fb5c4be6a7eaba4e0ae/cards/dsl.py#L79-L99) | 21 | 21 |

I started with a legal play. I checked how the game chooses a rival, how it
draws and when a turn ends. For a valid YAML rule I also followed the action
loop. I skipped input validation, deck setup and tiebreak scoring.

That left **28 unchanged lines for Python and 49 for YAML**. If I trust the
action loop, the YAML path drops to 28 too. If I already know both APIs,
I can understand the order of the actions from the change alone.

[How I counted the lines](../README.md#check-the-count)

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
| 3 | The next player draws six, then direction reverses. |
| 4 | Skip the next player. |
| 5 | On a bridge, reverse, give each one-card rival two cards, then skip. |
| 6 | On a bridge, each rival with at most two cards draws one. |

Your last card wins the round immediately, before any effects. If nobody
goes out in 80 turns, fewest cards wins. Break ties by lowest sum of numbers,
then clockwise from the starting seat. The starting seat rotates each round.
Win two rounds to take the match.

[Python rules](feature/rules.py) · [YAML rules](feature/rules.yaml) · [Parser and interpreter](parser/dsl.py) · [Game](game.py) · [Tests](test_cards.py)
