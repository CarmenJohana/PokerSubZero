
import unittest
from unittest.mock import patch

from game.hand import Hand, HandResult
from game.player import Player
from game.cards import Card


class TestHand(unittest.TestCase):

    def setUp(self):

        self.player_a = Player("A", 100)
        self.player_b = Player("B", 100)

        self.players = {
            "A": self.player_a,
            "B": self.player_b,
        }

        self.hand = Hand(
            players=self.players,
            starting_player="A",
            max_raises=3,
        )

    def start_with_cards(self, card_a, card_b):

        with patch("game.hand.Deck") as mock_deck_class:

            mock_deck = mock_deck_class.return_value

            mock_deck.deal.side_effect = [
                card_a,
                card_b,
            ]

            self.hand.start()

    def test_initial_state(self):

        self.assertEqual(self.hand.status, Hand.CREATED)
        self.assertIsNone(self.hand.result)
        self.assertIsNone(self.hand.deck)
        self.assertIsNone(self.hand.betting_round)

    def test_start_deals_cards(self):

        self.start_with_cards(
            Card(14, "D"),
            Card(10, "H"),
        )

        self.assertEqual(self.hand.status, Hand.ACTIVE)
        self.assertEqual(self.player_a.card, Card(14, "D"))
        self.assertEqual(self.player_b.card, Card(10, "H"))

        self.assertIsNotNone(self.hand.betting_round)

    def test_start_only_once(self):

        self.start_with_cards(
            Card(14, "D"),
            Card(10, "H"),
        )

        with self.assertRaises(RuntimeError):
            self.hand.start()

    def test_cannot_start_without_capital(self):

        self.player_b.capital = 0

        with self.assertRaises(RuntimeError):
            self.hand.start()

    def test_open_bet(self):

        self.start_with_cards(
            Card(14, "D"),
            Card(10, "H"),
        )

        self.hand.open_bet(10)

        self.assertEqual(self.player_a.committed, 10)
        self.assertEqual(self.hand.betting_round.current_bet, 10)

    def test_fold_settles_pot(self):

        self.start_with_cards(
            Card(5, "C"),
            Card(14, "D"),
        )

        self.hand.open_bet(10)
        self.hand.act("FOLD")

        self.assertEqual(self.hand.status, Hand.COMPLETE)
        self.assertIsInstance(self.hand.result, HandResult)

        self.assertEqual(self.hand.result.winner_id, "A")
        self.assertEqual(self.hand.result.reason, "FOLD")
        self.assertEqual(self.hand.result.pot, 10)

        self.assertEqual(self.player_a.capital, 100)
        self.assertEqual(self.player_b.capital, 100)

        self.assertIsNone(self.hand.result.winner_card)
        self.assertIsNone(self.hand.result.loser_card)

    def test_call_does_not_automatically_settle_hand(self):

        self.start_with_cards(
            Card(14, "D"),
            Card(10, "H"),
        )

        self.hand.open_bet(10)
        self.hand.act("CALL")

        self.assertEqual(self.hand.status, Hand.ACTIVE)
        self.assertIsNone(self.hand.result)

        self.assertEqual(self.hand.betting_round.current_player, "A")

    def test_showdown_player_a_wins(self):

        self.start_with_cards(
            Card(14, "D"),
            Card(10, "H"),
        )

        self.hand.open_bet(100)

        self.assertEqual(self.player_a.capital, 0)
        self.assertEqual(self.hand.status, Hand.ACTIVE)

        # B receives the final opportunity.
        self.hand.act("CALL")

        self.assertEqual(self.hand.status, Hand.COMPLETE)
        self.assertEqual(self.hand.result.winner_id, "A")
        self.assertEqual(self.hand.result.reason, "SHOWDOWN")
        self.assertEqual(self.hand.result.pot, 200)

        self.assertEqual(self.player_a.capital, 200)
        self.assertEqual(self.player_b.capital, 0)

        self.assertEqual(
            self.hand.result.winner_card,
            Card(14, "D"),
        )

        self.assertEqual(
            self.hand.result.loser_card,
            Card(10, "H"),
        )

    def test_showdown_player_b_wins(self):

        self.start_with_cards(
            Card(10, "H"),
            Card(14, "D"),
        )

        self.hand.open_bet(100)
        self.hand.act("CALL")

        self.assertEqual(self.hand.status, Hand.COMPLETE)
        self.assertEqual(self.hand.result.winner_id, "B")
        self.assertEqual(self.hand.result.reason, "SHOWDOWN")
        self.assertEqual(self.hand.result.pot, 200)

        self.assertEqual(self.player_a.capital, 0)
        self.assertEqual(self.player_b.capital, 200)

    def test_raise_then_call_settles_pot(self):

        # B has accumulated additional capital.
        self.player_b.capital = 200

        self.start_with_cards(
            Card(14, "D"),
            Card(10, "H"),
        )

        self.hand.open_bet(100)

        # B raises by 30.
        self.hand.act("RAISE", raise_amount=30)

        # A has no capital. The round ends immediately.
        self.assertEqual(self.hand.status, Hand.COMPLETE)

        self.assertEqual(self.hand.result.pot, 230)
        self.assertEqual(self.hand.result.winner_id, "A")

        self.assertEqual(self.player_a.capital, 230)
        self.assertEqual(self.player_b.capital, 70)

    def test_all_in_player_opponent_can_fold(self):

        self.start_with_cards(
            Card(14, "D"),
            Card(10, "H"),
        )

        self.hand.open_bet(100)
        self.hand.act("FOLD")

        self.assertEqual(self.hand.status, Hand.COMPLETE)
        self.assertEqual(self.hand.result.reason, "FOLD")
        self.assertEqual(self.hand.result.winner_id, "A")
        self.assertEqual(self.hand.result.pot, 100)

    def test_cannot_act_before_start(self):

        with self.assertRaises(RuntimeError):
            self.hand.open_bet(10)

        with self.assertRaises(RuntimeError):
            self.hand.act("FOLD")

    def test_cannot_act_after_completion(self):

        self.start_with_cards(
            Card(14, "D"),
            Card(10, "H"),
        )

        self.hand.open_bet(10)
        self.hand.act("FOLD")

        with self.assertRaises(RuntimeError):
            self.hand.act("CALL")


if __name__ == "__main__":
    unittest.main()

