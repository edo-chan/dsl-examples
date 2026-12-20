"""Twin Tides. Play against the computer or replay a seeded match."""

import argparse
from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Card:
    port: str
    number: int

    def __str__(self):
        return f"{self.port}-{self.number}"


class Round:
    def __init__(self, rules, players, rng, starter=0):
        if players not in range(2, 5) or starter not in range(players):
            raise ValueError("invalid seats")
        self.rules = rules
        self.rng = rng
        self.stock = [
            Card(port, number)
            for port in ("Bay", "Cove", "Pier", "Reef")
            for number in range(1, 7)
            for _ in range(2)
        ]
        rng.shuffle(self.stock)
        self.hands = [
            [self.stock.pop() for _ in range(rules.HAND_SIZE)] for _ in range(players)
        ]
        self.docks = [self.stock.pop(), self.stock.pop()]
        self.discards = []
        self.seat = self.starter = starter
        self.direction = 1
        self.steps = 1
        self.turns = 0
        self.winner = None
        self.log = []

    def rivals(self):
        size = len(self.hands)
        for offset in range(1, size):
            yield (self.seat + offset * self.direction) % size

    def draw(self, seat, count):
        for _ in range(count):
            if not self.stock:
                if not self.discards:
                    self.log.append("No cards left to draw.")
                    break
                self.stock, self.discards = self.discards, []
                self.rng.shuffle(self.stock)
            self.hands[seat].append(self.stock.pop())
            self.log.append(f"P{seat + 1} draws.")

    def moves(self):
        return [
            (index, dock)
            for index, card in enumerate(self.hands[self.seat])
            for dock, top in enumerate(self.docks)
            if self.rules.matches(card, top)
        ]

    def take_turn(self, move):
        if self.winner is not None:
            raise ValueError("round over")
        legal = self.moves()
        if move not in (legal or [None]) or (
            move is not None and any(type(i) is not int for i in move)
        ):
            raise ValueError("illegal move")

        self.log = []
        self.turns += 1
        self.steps = 1
        if move is None:
            self.draw(self.seat, 1)
        else:
            index, dock = move
            hand = self.hands[self.seat]
            card = hand.pop(index)
            bridge = self.rules.matches(card, self.docks[1 - dock])
            self.discards.append(self.docks[dock])
            self.docks[dock] = card
            self.log.append(f"P{self.seat + 1} plays {card} on dock {dock + 1}.")
            if not hand:
                self.winner = self.seat
                return
            direction = self.direction
            self.rules.resolve(self, card, bridge)
            if self.direction != direction:
                self.log.append("Direction reverses.")
            if self.steps == 0:
                self.log.append("Play again.")
            elif self.steps == 2:
                self.log.append("Skip the next player.")

        if self.turns == 80:
            self.log.append("High tide. Fewest cards wins.")
            self.winner = min(
                range(len(self.hands)),
                key=lambda seat: (
                    len(self.hands[seat]),
                    sum(card.number for card in self.hands[seat]),
                    (seat - self.starter) % len(self.hands),
                ),
            )
        else:
            self.seat = (self.seat + self.steps * self.direction) % len(self.hands)


def choose_move(table, moves):
    print("Your hand:", " ".join(map(str, table.hands[0])))
    for option, (index, dock) in enumerate(moves, start=1):
        card = table.hands[0][index]
        label = " (bridge)" if table.rules.matches(card, table.docks[1 - dock]) else ""
        print(f"  {option}. {card} → dock {dock + 1}{label}")
    while True:
        answer = input("Pick a move, or q to quit > ").strip()
        if answer.lower() == "q":
            raise SystemExit
        if answer in {str(n) for n in range(1, len(moves) + 1)}:
            return moves[int(answer) - 1]


def play_match(rules, players, seed, human=False):
    rng = Random(seed)
    wins = [0] * players
    starter = 0
    while True:
        table = Round(rules, players, rng, starter)
        print(f"Round {sum(wins) + 1} · first to two wins")
        while table.winner is None:
            moves = table.moves()
            print(
                "Docks:",
                *table.docks,
                "  Hand sizes:",
                *map(len, table.hands),
                "  Direction:",
                "→" if table.direction == 1 else "←",
            )
            if human and table.seat == 0 and moves:
                move = choose_move(table, moves)
            else:
                move = rng.choice(moves) if moves else None
            table.take_turn(move)
            print(" ".join(table.log))
        wins[table.winner] += 1
        print(f"P{table.winner + 1} wins the round. Score:", *wins)
        if wins[table.winner] == 2:
            print(f"P{table.winner + 1} wins the match.")
            return wins
        starter = (starter + 1) % players


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rules", choices=["python", "yaml"], default="python")
    cli.add_argument("--players", choices=[2, 3, 4], type=int, default=3)
    cli.add_argument("--seed", type=int, default=7)
    cli.add_argument("--auto", action="store_true", help="let a bot play your seat")
    args = cli.parse_args()
    if args.rules == "python":
        import rules
    else:
        import dsl as rules
    play_match(rules, args.players, args.seed, human=not args.auto)
