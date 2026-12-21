
from dataclasses import dataclass
import random


RANKS = tuple(range(2, 15))

SUITS = (
    "C",  # Clubs
    "S",  # Spades
    "H",  # Hearts
    "D",  # Diamonds
)

RANK_SYMBOLS = {
    11: "J",
    12: "Q",
    13: "K",
    14: "A",
}

SUIT_SYMBOLS = {
    "C": "♣",
    "S": "♠",
    "H": "♥",
    "D": "♦",
}

SUIT_VALUES = {
    "C": 0,
    "S": 1,
    "H": 2,
    "D": 3,
}


@dataclass(frozen=True)
class Card:

    rank: int
    suit: str

    def __post_init__(self):

        if isinstance(self.rank, bool) or not isinstance(self.rank, int):
            raise TypeError("Card rank must be an integer.")

        if self.rank not in RANKS:
            raise ValueError("Invalid card rank.")

        if self.suit not in SUITS:
            raise ValueError("Invalid card suit.")

    @property
    def value(self):

        return self.rank * 4 + SUIT_VALUES[self.suit]

    @property
    def symbol(self):

        rank_symbol = RANK_SYMBOLS.get(
            self.rank,
            str(self.rank)
        )

        return f"{rank_symbol}{SUIT_SYMBOLS[self.suit]}"

    def __lt__(self, other):

        if not isinstance(other, Card):
            return NotImplemented

        return self.value < other.value

    def __str__(self):

        return self.symbol


class Deck:

    def __init__(self):

        self.cards = [
            Card(rank, suit)
            for rank in RANKS
            for suit in SUITS
        ]

        self.shuffle()

    def shuffle(self):

        random.shuffle(self.cards)

    def deal(self):

        if not self.cards:
            raise RuntimeError("The deck is empty.")

        return self.cards.pop()

    def remaining(self):

        return len(self.cards)
