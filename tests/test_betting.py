
import unittest

from game.player import Player
from game.betting import BettingRound


class TestBettingRound(unittest.TestCase):

    def setUp(self):

        self.player_a = Player("A", 100)
        self.player_b = Player("B", 100)

        self.players = {
            "A": self.player_a,
            "B": self.player_b,
        }

        self.betting = BettingRound(
            players=self.players,
            starting_player="A",
            max_raises=3,
        )

    def test_initial_state(self):

        self.assertEqual(
            self.betting.status,
            BettingRound.WAITING_FOR_OPEN,
        )
        self.assertEqual(self.betting.current_player, "A")
        self.assertEqual(self.betting.current_bet, 0)
        self.assertEqual(self.betting.pot, 0)
        self.assertEqual(self.betting.raise_count, 0)

    def test_opening_bet(self):

        self.betting.open_bet(10)

        self.assertEqual(self.player_a.capital, 90)
        self.assertEqual(self.player_a.committed, 10)
        self.assertEqual(self.betting.current_bet, 10)
        self.assertEqual(self.betting.pot, 10)
        self.assertEqual(self.betting.current_player, "B")
        self.assertEqual(self.betting.status, BettingRound.ACTIVE)

    def test_invalid_opening_bet(self):

        with self.assertRaises(ValueError):
            self.betting.open_bet(0)

        with self.assertRaises(TypeError):
            self.betting.open_bet(10.5)

        with self.assertRaises(ValueError):
            self.betting.open_bet(101)

    def test_call_does_not_finish_round(self):

        self.betting.open_bet(10)
        self.betting.act("CALL")

        self.assertEqual(self.player_a.committed, 10)
        self.assertEqual(self.player_b.committed, 10)
        self.assertEqual(self.betting.pot, 20)

        self.assertEqual(self.betting.current_player, "A")
        self.assertEqual(self.betting.status, BettingRound.ACTIVE)
        self.assertFalse(self.betting.is_finished)

    def test_fold(self):

        self.betting.open_bet(10)
        self.betting.act("FOLD")

        self.assertEqual(self.betting.status, BettingRound.FOLDED)
        self.assertEqual(self.betting.folded_player, "B")
        self.assertEqual(self.betting.winner_on_fold, "A")
        self.assertEqual(self.betting.pot, 10)

    def test_raise(self):

        self.betting.open_bet(10)
        self.betting.act("RAISE", raise_amount=5)

        self.assertEqual(self.player_b.committed, 15)
        self.assertEqual(self.player_b.capital, 85)

        self.assertEqual(self.betting.current_bet, 15)
        self.assertEqual(self.betting.raise_count, 1)
        self.assertEqual(self.betting.current_player, "A")
        self.assertEqual(self.betting.amount_to_call, 15)

    def test_raise_then_call(self):

        self.betting.open_bet(10)
        self.betting.act("RAISE", raise_amount=5)
        self.betting.act("CALL")

        self.assertEqual(self.player_a.committed, 25)
        self.assertEqual(self.player_b.committed, 15)
        self.assertEqual(self.betting.pot, 40)

        self.assertEqual(self.betting.status, BettingRound.ACTIVE)
        self.assertEqual(self.betting.current_player, "B")

    def test_multiple_raises(self):

        self.betting.open_bet(10)

        self.betting.act("RAISE", raise_amount=5)
        self.betting.act("RAISE", raise_amount=5)
        self.betting.act("RAISE", raise_amount=5)

        self.assertEqual(self.betting.raise_count, 3)
        self.assertEqual(self.betting.current_bet, 25)
        self.assertEqual(self.betting.current_player, "A")
        self.assertEqual(self.betting.amount_to_call, 25)
        self.assertFalse(self.betting.can_raise)

    def test_maximum_raises_reached(self):

        self.betting.open_bet(10)

        self.betting.act("RAISE", raise_amount=5)
        self.betting.act("RAISE", raise_amount=5)
        self.betting.act("RAISE", raise_amount=5)

        with self.assertRaises(ValueError):
            self.betting.act("RAISE", raise_amount=5)

    def test_insufficient_capital_to_call(self):

        self.player_b.capital = 5
        self.betting.open_bet(10)

        self.assertFalse(self.betting.can_call)

        with self.assertRaises(ValueError):
            self.betting.act("CALL")

        self.assertEqual(self.betting.status, BettingRound.ACTIVE)

    def test_insufficient_capital_to_raise(self):

        self.player_b.capital = 12
        self.betting.open_bet(10)

        with self.assertRaises(ValueError):
            self.betting.act("RAISE", raise_amount=5)

    def test_all_in_opening_bet_gives_opponent_last_turn(self):

        self.betting.open_bet(100)

        self.assertEqual(self.player_a.capital, 0)
        self.assertEqual(self.betting.current_player, "B")
        self.assertEqual(self.betting.status, BettingRound.ACTIVE)

    def test_all_in_call_gives_opponent_last_turn(self):

        self.player_b.capital = 10

        self.betting.open_bet(10)
        self.betting.act("CALL")

        self.assertEqual(self.player_b.capital, 0)
        self.assertEqual(self.betting.current_player, "A")
        self.assertEqual(self.betting.status, BettingRound.ACTIVE)

        self.betting.act("CALL")

        self.assertEqual(self.player_a.committed, 20)
        self.assertEqual(self.player_b.committed, 10)
        self.assertEqual(self.betting.pot, 30)
        self.assertEqual(self.betting.status, BettingRound.COMPLETE)

    def test_exhausted_player_allows_one_final_raise(self):

        self.player_b = Player("B", 200)

        self.players = {
            "A": self.player_a,
            "B": self.player_b,
        }

        self.betting = BettingRound(
            players=self.players,
            starting_player="A",
            max_raises=3,
        )

        self.betting.open_bet(50)
        self.betting.act("CALL")
        self.betting.act("CALL")

        self.assertEqual(self.player_a.capital, 0)
        self.assertEqual(self.betting.current_player, "B")
        self.assertEqual(self.betting.status, BettingRound.ACTIVE)

        self.assertTrue(self.betting.can_raise)

        self.betting.act("RAISE", raise_amount=10)

        self.assertEqual(self.player_b.committed, 110)
        self.assertEqual(self.betting.pot, 210)
        self.assertEqual(self.betting.current_player, "A")
        self.assertEqual(self.betting.status, BettingRound.COMPLETE)

    def test_exhausted_player_allows_opponent_to_fold(self):

        self.betting.open_bet(100)

        self.assertEqual(self.player_a.capital, 0)

        self.betting.act("FOLD")

        self.assertEqual(self.betting.status, BettingRound.FOLDED)
        self.assertEqual(self.betting.winner_on_fold, "A")

    def test_invalid_action(self):

        self.betting.open_bet(10)

        with self.assertRaises(ValueError):
            self.betting.act("CHECK")

    def test_raise_requires_amount(self):

        self.betting.open_bet(10)

        with self.assertRaises(ValueError):
            self.betting.act("RAISE")

    def test_public_state(self):

        self.betting.open_bet(10)

        state = self.betting.public_state()

        self.assertEqual(state["current_player"], "B")
        self.assertEqual(state["pot"], 10)
        self.assertEqual(state["current_bet"], 10)
        self.assertEqual(state["amount_to_call"], 10)
        self.assertTrue(state["can_call"])
        self.assertTrue(state["can_raise"])


    def test_multiple_calls_keep_round_active(self):

        self.betting.open_bet(10)

        self.betting.act("CALL")
        self.betting.act("CALL")
        self.betting.act("CALL")

        self.assertEqual(self.betting.status, BettingRound.ACTIVE)
        self.assertEqual(self.betting.current_player, "A")

        self.assertEqual(self.player_a.committed, 20)
        self.assertEqual(self.player_b.committed, 20)

        self.assertEqual(self.betting.pot, 40)
        self.assertEqual(self.betting.amount_to_call, 10)

    def test_calls_are_allowed_after_maximum_raises(self):

        self.betting.open_bet(10)

        self.betting.act("RAISE", raise_amount=5)
        self.betting.act("RAISE", raise_amount=5)
        self.betting.act("RAISE", raise_amount=5)

        self.assertEqual(self.betting.raise_count, 3)
        self.assertFalse(self.betting.can_raise)

        self.betting.act("CALL")
        self.betting.act("CALL")

        self.assertEqual(self.betting.raise_count, 3)
        self.assertEqual(self.betting.status, BettingRound.ACTIVE)

        self.assertEqual(self.player_a.committed, 55)
        self.assertEqual(self.player_b.committed, 65)
        self.assertEqual(self.betting.pot, 120)

        self.assertEqual(self.betting.current_player, "A")
        self.assertFalse(self.betting.can_raise)
    
    def test_player_can_call_but_cannot_raise(self):

        self.player_a.capital = 100
        self.player_b.capital = 90

        self.betting.open_bet(90)

        self.assertTrue(self.betting.can_call)
        self.assertFalse(self.betting.can_raise)

        self.betting.act("CALL")

        self.assertEqual(self.player_b.capital, 0)
        self.assertEqual(self.player_b.committed, 90)

        self.assertEqual(self.betting.status, BettingRound.ACTIVE)
        self.assertEqual(self.betting.current_player, "A")


if __name__ == "__main__":
    unittest.main()

