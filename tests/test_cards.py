
import unittest

from game.cards import Card, Deck


class TestCard(unittest.TestCase):

    def test_valid_card(self):

        card = Card(14, "D")

        self.assertEqual(card.rank, 14)
        self.assertEqual(card.suit, "D")
        self.assertEqual(card.symbol, "A♦")

    def test_invalid_rank(self):

        with self.assertRaises(ValueError):
            Card(15, "D")

    def test_invalid_suit(self):

        with self.assertRaises(ValueError):
            Card(10, "X")

    def test_rank_comparison(self):

        self.assertGreater(
            Card(10, "C"),
            Card(9, "D")
        )

    def test_suit_comparison(self):

        self.assertGreater(
            Card(10, "D"),
            Card(10, "H")
        )

    def test_unique_card_values(self):

        cards = [
            Card(rank, suit)
            for rank in range(2, 15)
            for suit in ("C", "S", "H", "D")
        ]

        values = [card.value for card in cards]

        self.assertEqual(len(values), 52)
        self.assertEqual(len(set(values)), 52)


class TestDeck(unittest.TestCase):

    def test_deck_has_52_cards(self):

        deck = Deck()

        self.assertEqual(deck.remaining(), 52)

    def test_deal_reduces_deck(self):

        deck = Deck()

        card = deck.deal()

        self.assertIsInstance(card, Card)
        self.assertEqual(deck.remaining(), 51)

    def test_deck_has_no_duplicates(self):

        deck = Deck()

        cards = [
            deck.deal()
            for _ in range(52)
        ]

        self.assertEqual(len(set(cards)), 52)

    def test_empty_deck(self):

        deck = Deck()

        for _ in range(52):
            deck.deal()

        with self.assertRaises(RuntimeError):
            deck.deal()


if __name__ == "__main__":
    unittest.main()
