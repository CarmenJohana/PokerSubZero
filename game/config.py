
from dataclasses import dataclass


@dataclass(frozen=True)
class GameConfig:

    initial_capital: int
    max_hands: int
    starting_player: str = "A"
    max_raises: int = 3

    def __post_init__(self):

        if (
            isinstance(self.initial_capital, bool)
            or not isinstance(self.initial_capital, int)
        ):
            raise TypeError(
                "Initial capital must be an integer."
            )

        if self.initial_capital <= 0:
            raise ValueError(
                "Initial capital must be positive."
            )

        if (
            isinstance(self.max_hands, bool)
            or not isinstance(self.max_hands, int)
        ):
            raise TypeError(
                "Maximum hands must be an integer."
            )

        if self.max_hands <= 0:
            raise ValueError(
                "Maximum hands must be positive."
            )

        if self.starting_player not in ("A", "B"):
            raise ValueError(
                "Starting player must be A or B."
            )

        if (
            isinstance(self.max_raises, bool)
            or not isinstance(self.max_raises, int)
        ):
            raise TypeError(
                "Maximum raises must be an integer."
            )

        if self.max_raises < 0:
            raise ValueError(
                "Maximum raises cannot be negative."
            )
