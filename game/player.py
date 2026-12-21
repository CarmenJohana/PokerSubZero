
from game.cards import Card


class Player:

    def __init__(self, player_id, initial_capital):

        if player_id not in ("A", "B"):
            raise ValueError(
                "Player ID must be A or B."
            )

        if (
            isinstance(initial_capital, bool)
            or not isinstance(initial_capital, int)
        ):
            raise TypeError(
                "Initial capital must be an integer."
            )

        if initial_capital <= 0:
            raise ValueError(
                "Initial capital must be positive."
            )

        self.player_id = player_id

        self.initial_capital = initial_capital
        self.capital = initial_capital

        self.card = None

        self.committed = 0

    def receive_card(self, card):

        if not isinstance(card, Card):
            raise TypeError(
                "Player must receive a Card instance."
            )

        self.card = card

    def clear_card(self):

        self.card = None

    def contribute(self, amount):

        if (
            isinstance(amount, bool)
            or not isinstance(amount, int)
        ):
            raise TypeError(
                "Contribution must be an integer."
            )

        if amount <= 0:
            raise ValueError(
                "Contribution must be positive."
            )

        if amount > self.capital:
            raise ValueError(
                "Insufficient capital."
            )

        self.capital -= amount
        self.committed += amount

    def collect(self, amount):

        if (
            isinstance(amount, bool)
            or not isinstance(amount, int)
        ):
            raise TypeError(
                "Collection must be an integer."
            )

        if amount < 0:
            raise ValueError(
                "Collection cannot be negative."
            )

        self.capital += amount

    def reset_hand(self):

        self.committed = 0

        self.clear_card()

    @property
    def can_play(self):

        return self.capital > 0

    def __repr__(self):

        return (
            f"Player("
            f"id={self.player_id}, "
            f"capital={self.capital}"
            f")"
        )
