
import unittest

from game.config import GameConfig


class TestGameConfig(unittest.TestCase):

    def test_valid_configuration(self):

        config = GameConfig(
            initial_capital=100,
            max_hands=20,
            starting_player="B"
        )

        self.assertEqual(config.initial_capital, 100)
        self.assertEqual(config.max_hands, 20)
        self.assertEqual(config.starting_player, "B")
        self.assertEqual(config.max_raises, 3)

    def test_invalid_capital(self):

        with self.assertRaises(ValueError):
            GameConfig(0, 20)

    def test_invalid_max_hands(self):

        with self.assertRaises(ValueError):
            GameConfig(100, 0)

    def test_invalid_starting_player(self):

        with self.assertRaises(ValueError):
            GameConfig(100, 20, "C")

    def test_invalid_max_raises(self):

        with self.assertRaises(ValueError):
            GameConfig(100, 20, max_raises=-1)

    def test_configuration_is_immutable(self):

        config = GameConfig(100, 20)

        with self.assertRaises(AttributeError):
            config.initial_capital = 200


if __name__ == "__main__":
    unittest.main()
