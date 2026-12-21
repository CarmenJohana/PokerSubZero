import unittest
from unittest.mock import patch

from game.game import Game, GameResult
from game.config import GameConfig
from game.cards import Card


class TestGame(unittest.TestCase):

    def setUp(self):
        self.config = GameConfig(
            initial_capital=100,
            max_hands=5,
            starting_player="A",
            max_raises=3,
        )

        self.game = Game(self.config)

    def start_with_cards(self, cards):

        self.deck_patcher = patch("game.hand.Deck")
        mock_deck_class = self.deck_patcher.start()

        mock_deck = mock_deck_class.return_value
        mock_deck.deal.side_effect = cards

        self.addCleanup(self.deck_patcher.stop)

        self.game.start()

    def test_initial_state(self):

        self.assertEqual(self.game.status, Game.CREATED)
        self.assertEqual(self.game.hands_played, 0)
        self.assertEqual(self.game.current_hand_number, 0)

        self.assertEqual(self.game.players["A"].capital, 100)
        self.assertEqual(self.game.players["B"].capital, 100)

        self.assertIsNone(self.game.current_hand)
        self.assertIsNone(self.game.result)

    def test_start_game(self):

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
        ])

        self.assertEqual(self.game.status, Game.ACTIVE)
        self.assertEqual(self.game.current_hand_number, 1)
        self.assertEqual(self.game.current_player, "A")

    def test_start_only_once(self):

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
        ])

        with self.assertRaises(RuntimeError):
            self.game.start()

    def test_opening_bet(self):

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
        ])

        self.game.open_bet(10)

        self.assertEqual(self.game.players["A"].committed, 10)
        self.assertEqual(self.game.current_player, "B")

    def test_fold_finishes_hand(self):

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
        ])

        self.game.open_bet(10)
        self.game.act("FOLD")

        self.assertEqual(self.game.status, Game.BETWEEN_HANDS)
        self.assertEqual(self.game.hands_played, 1)
        self.assertEqual(len(self.game.hand_results), 1)

        self.assertEqual(
            self.game.hand_results[0].winner_id,
            "A",
        )

        self.assertEqual(self.game.next_starting_player, "B")

    def test_start_next_hand_alternates_player(self):

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
            Card(12, "S"),
            Card(8, "C"),
        ])

        self.game.open_bet(10)
        self.game.act("FOLD")

        self.game.start_next_hand()

        self.assertEqual(self.game.status, Game.ACTIVE)
        self.assertEqual(self.game.current_hand_number, 2)
        self.assertEqual(self.game.current_player, "B")

    def test_cannot_start_next_hand_while_active(self):

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
        ])

        with self.assertRaises(RuntimeError):
            self.game.start_next_hand()

    def test_maximum_hands_finishes_game(self):

        self.game = Game(
            GameConfig(
                initial_capital=100,
                max_hands=1,
                starting_player="A",
            )
        )

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
        ])

        self.game.open_bet(10)
        self.game.act("FOLD")

        self.assertEqual(self.game.status, Game.COMPLETE)
        self.assertIsInstance(self.game.result, GameResult)

        self.assertEqual(self.game.result.reason, "MAX_HANDS")
        self.assertEqual(self.game.result.hands_played, 1)
        self.assertIsNone(self.game.result.winner_id)

    def test_player_elimination_finishes_game(self):

        self.start_with_cards([
            Card(10, "H"),
            Card(14, "D"),
        ])

        self.game.open_bet(100)
        self.game.act("CALL")

        self.assertEqual(self.game.status, Game.COMPLETE)

        self.assertEqual(
            self.game.result.reason,
            "PLAYER_ELIMINATED",
        )

        self.assertEqual(self.game.result.winner_id, "B")
        self.assertEqual(self.game.result.capital_a, 0)
        self.assertEqual(self.game.result.capital_b, 200)

    def test_cannot_act_after_game_completion(self):

        self.game = Game(
            GameConfig(
                initial_capital=100,
                max_hands=1,
                starting_player="A",
            )
        )

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
        ])

        self.game.open_bet(10)
        self.game.act("FOLD")

        with self.assertRaises(RuntimeError):
            self.game.act("CALL")

    def test_public_state(self):

        self.start_with_cards([
            Card(14, "D"),
            Card(10, "H"),
        ])

        state = self.game.public_state()

        self.assertEqual(state["status"], Game.ACTIVE)
        self.assertEqual(state["current_hand_number"], 1)
        self.assertEqual(state["hands_played"], 0)
        self.assertEqual(state["current_player"], "A")
        self.assertEqual(state["capital_a"], 100)
        self.assertEqual(state["capital_b"], 100)

        self.assertNotIn("card_a", state)
        self.assertNotIn("card_b", state)


    def test_player_elimination_after_opponent_raises(self):

        self.game.players["B"].capital = 200

        self.start_with_cards([
            Card(10, "H"),
            Card(14, "D"),
        ])

        self.game.open_bet(100)
        self.game.act("RAISE", raise_amount=30)

        self.assertEqual(self.game.status, Game.COMPLETE)
        self.assertEqual(self.game.hands_played, 1)

        self.assertEqual(
            self.game.result.reason,
            "PLAYER_ELIMINATED",
        )

        self.assertEqual(self.game.result.winner_id, "B")
        self.assertEqual(self.game.result.capital_a, 0)
        self.assertEqual(self.game.result.capital_b, 300)
if __name__ == "__main__":
    unittest.main()
