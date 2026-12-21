
import unittest

from game.player import Player
from game.cards import Card


class TestPlayer(unittest.TestCase):

    def setUp(self):

        self.player = Player("A", 100)

    def test_initial_state(self):

        self.assertEqual(self.player.player_id, "A")
        self.assertEqual(self.player.initial_capital, 100)
        self.assertEqual(self.player.capital, 100)
        self.assertEqual(self.player.committed, 0)
        self.assertIsNone(self.player.card)

    def test_invalid_player_id(self):

        with self.assertRaises(ValueError):
            Player("C", 100)

    def test_invalid_initial_capital(self):

        with self.assertRaises(ValueError):
            Player("A", 0)

    def test_receive_card(self):

        card = Card(14, "D")

        self.player.receive_card(card)

        self.assertEqual(self.player.card, card)

    def test_receive_invalid_card(self):

        with self.assertRaises(TypeError):
            self.player.receive_card("A♦")

    def test_contribute(self):

        self.player.contribute(20)

        self.assertEqual(self.player.capital, 80)
        self.assertEqual(self.player.committed, 20)

    def test_insufficient_capital(self):

        with self.assertRaises(ValueError):
            self.player.contribute(101)

    def test_invalid_contribution(self):

        with self.assertRaises(ValueError):
            self.player.contribute(0)

    def test_collect(self):

        self.player.contribute(20)
        self.player.collect(40)

        self.assertEqual(self.player.capital, 120)

    def test_reset_hand(self):

        self.player.receive_card(Card(10, "H"))
        self.player.contribute(20)

        self.player.reset_hand()

        self.assertEqual(self.player.committed, 0)
        self.assertIsNone(self.player.card)

    def test_can_play(self):

        self.assertTrue(self.player.can_play)

        self.player.contribute(100)

        self.assertFalse(self.player.can_play)


if __name__ == "__main__":
    unittest.main()
