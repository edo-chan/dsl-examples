import io
import unittest
from collections import Counter
from contextlib import redirect_stdout
from random import Random

from game import Card, Round, play_match
from parser import rules


def position(number, *, bridge=True):
    table = Round(4, Random(7))
    table.docks = [Card("Bay", 2), Card("Cove", number if bridge else 1)]
    table.hands = [
        [Card("Bay", number), Card("Cove", 4)],
        [Card("Reef", 4)],
        [Card("Pier", 3), Card("Reef", 1)],
        [Card("Cove", 6)],
    ]
    return table


class GameTests(unittest.TestCase):
    def test_replaying_a_seed_produces_the_same_match(self):
        for players in (2, 3, 4):
            for seed in (*range(10), 22):
                transcripts = []
                for _ in range(2):
                    with redirect_stdout(io.StringIO()) as output:
                        scores = play_match(players, seed)
                    self.assertEqual(max(scores), 2)
                    self.assertLessEqual(sum(scores), players + 1)
                    transcripts.append(output.getvalue())
                self.assertEqual(*transcripts, (players, seed))

    def test_deal_and_card_conservation_after_each_turn(self):
        table = Round(4, Random(2))
        self.assertEqual(list(map(len, table.hands)), [6] * 4)
        self.assertEqual(len(table.stock), 22)
        deck = Counter(
            {
                Card(p, n): 2
                for p in ("Bay", "Cove", "Pier", "Reef")
                for n in range(1, 7)
            }
        )
        while table.winner is None:
            moves = table.moves()
            table.take_turn(moves[0] if moves else None)
            self.assertEqual(
                Counter(
                    table.stock
                    + table.discards
                    + table.docks
                    + [card for hand in table.hands for card in hand]
                ),
                deck,
            )
            self.assertLessEqual(table.turns, 80)

    def test_match_by_either_field_and_reject_illegal_play_before_mutation(self):
        table = position(3)
        self.assertEqual(table.moves(), [(0, 0), (0, 1), (1, 1)])
        for move in (None, (1, 0), (-1, 0), (0, 0.0), (False, 1)):
            with self.assertRaisesRegex(ValueError, "illegal move"):
                table.take_turn(move)
        self.assertEqual(table.turns, 0)
        self.assertEqual(len(table.hands[0]), 2)
        self.assertEqual(table.discards, [])

    def test_forced_draw_recycles_only_covered_cards(self):
        table = position(3)
        table.hands[0] = [Card("Reef", 1)]
        table.stock = []
        table.discards = [Card("Bay", 1)]
        table.take_turn(None)
        self.assertEqual(table.hands[0][-1], Card("Bay", 1))
        self.assertEqual(table.docks, [Card("Bay", 2), Card("Cove", 3)])
        self.assertEqual(table.seat, 1)

    def test_ordinary_powers(self):
        for number, seat, sizes in [
            (1, 0, [1, 1, 2, 1]),
            (2, 3, [1, 1, 2, 1]),
            (4, 2, [1, 1, 2, 1]),
            (6, 1, [1, 2, 3, 2]),
        ]:
            table = position(number)
            table.take_turn((0, 0))
            self.assertEqual(table.seat, seat)
            self.assertEqual(list(map(len, table.hands)), sizes)

    def test_three_reverses_then_forces_a_draw_of_six_and_skips(self):
        for direction, recipient in [(1, 3), (-1, 1)]:
            table = position(3, bridge=False)
            table.direction = direction
            drawn = table.stock[-6:][::-1]
            table.take_turn((0, 0))
            self.assertEqual(table.hands[recipient][1:], drawn)
            self.assertEqual((table.direction, table.seat), (-direction, 2))
            self.assertEqual(
                table.log[1:],
                ["Direction reverses."]
                + [f"P{recipient + 1} draws."] * 6
                + ["Skip the next player."],
            )

    def test_three_skips_even_when_fewer_than_six_cards_remain(self):
        table = position(3)
        table.stock = table.stock[:2]
        table.discards = []
        table.take_turn((0, 0))
        # The old dock card is the only one available to recycle.
        self.assertEqual(list(map(len, table.hands)), [1, 1, 2, 4])
        self.assertEqual((table.direction, table.seat), (-1, 2))
        self.assertEqual(
            table.log[-2:], ["No cards left to draw.", "Skip the next player."]
        )

    def test_three_skips_the_only_opponent(self):
        table = position(3)
        table.hands = table.hands[:2]
        table.take_turn((0, 0))
        self.assertEqual(list(map(len, table.hands)), [1, 7])
        self.assertEqual((table.direction, table.seat), (-1, 0))

    def test_bridging_five_reverses_before_drawing_then_skips(self):
        table = position(5)
        first_draw = table.stock[-1]
        table.take_turn((0, 0))
        self.assertEqual((table.direction, table.seat), (-1, 2))
        self.assertEqual(list(map(len, table.hands)), [1, 3, 2, 3])
        self.assertEqual(table.hands[3][1], first_draw)
        self.assertEqual(table.log[1:3], ["Direction reverses.", "P4 draws."])

    def test_five_on_one_dock_has_no_effect(self):
        table = position(5, bridge=False)
        table.take_turn((0, 0))
        self.assertEqual((table.direction, table.seat), (1, 1))
        self.assertEqual(list(map(len, table.hands)), [1, 1, 2, 1])

    def test_final_card_wins_before_effects(self):
        table = position(3)
        table.hands[0].pop()
        table.take_turn((0, 1))
        self.assertEqual(table.winner, 0)
        self.assertEqual(table.direction, 1)
        self.assertEqual(list(map(len, table.hands)), [0, 1, 2, 1])
        self.assertEqual(table.log[1:], [])
        with self.assertRaisesRegex(ValueError, "round over"):
            table.take_turn(None)

    def test_high_tide_does_not_announce_another_turn(self):
        for number in (1, 4):
            table = position(number)
            table.turns = 79
            table.take_turn((0, 0))
            self.assertEqual(table.log[1:], ["High tide. Fewest cards wins."])

    def test_high_tide_breaks_a_tie_by_rank_then_starting_seat(self):
        # Seats 0 and 1 hold a four after the play. Seat 3 holds a six.
        for starter, winner in [(3, 0), (1, 1)]:
            with self.subTest(starter=starter):
                table = position(4)
                table.turns = 79
                table.starter = starter
                table.take_turn((0, 0))
                self.assertEqual(table.winner, winner)

    def test_invalid_rule_files(self):
        source = "hand_size: 6\nmatch_any: [port]\nplays:\n"
        for line, reason in [
            ("- {when: {number: 3, number: 2}, then: [skip]}", "duplicate key"),
            ("- {when: {number: 2}, then: [jump]}", "unknown action"),
            (
                "- {when: {number: 2}, then: [{draw: true, target: next}]}",
                "invalid draw",
            ),
            ("- {when: {number: 3, bridge: 0}, then: [again]}", "invalid bridge"),
        ]:
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, reason):
                rules.parse(source + line)
