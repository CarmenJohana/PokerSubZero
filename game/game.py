from dataclasses import dataclass

from game.config import GameConfig
from game.player import Player
from game.hand import Hand, HandResult


@dataclass(frozen=True)
class GameResult:
    winner_id: str | None
    reason: str
    hands_played: int
    capital_a: int
    capital_b: int


class Game:

    CREATED = "CREATED"
    ACTIVE = "ACTIVE"
    BETWEEN_HANDS = "BETWEEN_HANDS"
    COMPLETE = "COMPLETE"

    def __init__(self, config):

        if not isinstance(config, GameConfig):
            raise TypeError("Config must be a GameConfig instance.")

        self.config = config

        self.players = {
            "A": Player("A", config.initial_capital),
            "B": Player("B", config.initial_capital),
        }

        self.status = self.CREATED

        self.current_hand = None
        self.current_hand_number = 0
        self.hands_played = 0

        self.next_starting_player = config.starting_player

        self.hand_results = []
        self.result = None

    def start(self):

        if self.status != self.CREATED:
            raise RuntimeError("Game has already been started.")

        self._start_hand()

    def _start_hand(self):

        if self.status not in (self.CREATED, self.BETWEEN_HANDS):
            raise RuntimeError("Cannot start a new hand now.")

        if self.hands_played >= self.config.max_hands:
            raise RuntimeError("Maximum number of hands reached.")

        if not all(player.can_play for player in self.players.values()):
            raise RuntimeError("Both players must have capital.")

        self.current_hand_number = self.hands_played + 1

        self.current_hand = Hand(
            players=self.players,
            starting_player=self.next_starting_player,
            max_raises=self.config.max_raises,
        )

        self.current_hand.start()

        self.status = self.ACTIVE

    def start_next_hand(self):

        if self.status != self.BETWEEN_HANDS:
            raise RuntimeError("Game is not between hands.")

        self._start_hand()

    def open_bet(self, amount):

        self._ensure_active()

        self.current_hand.open_bet(amount)

    def act(self, action, raise_amount=None):

        self._ensure_active()

        self.current_hand.act(
            action,
            raise_amount=raise_amount,
        )

        if self.current_hand.status == Hand.COMPLETE:
            self._register_hand_completion()

    def _register_hand_completion(self):

        hand_result = self.current_hand.result

        if not isinstance(hand_result, HandResult):
            raise RuntimeError("Completed hand has no valid result.")

        self.hand_results.append(hand_result)
        self.hands_played += 1

        self.next_starting_player = (
            "B" if self.next_starting_player == "A" else "A"
        )

        player_a = self.players["A"]
        player_b = self.players["B"]
       

        if not player_a.can_play or not player_b.can_play:
            self._finish_game("PLAYER_ELIMINATED")

        elif self.hands_played >= self.config.max_hands:
            self._finish_game("MAX_HANDS")

        else:
            self.status = self.BETWEEN_HANDS
    
        

    def _finish_game(self, reason):

        capital_a = self.players["A"].capital
        capital_b = self.players["B"].capital

        if capital_a > capital_b:
            winner_id = "A"

        elif capital_b > capital_a:
            winner_id = "B"

        else:
            winner_id = None

        self.result = GameResult(
            winner_id=winner_id,
            reason=reason,
            hands_played=self.hands_played,
            capital_a=capital_a,
            capital_b=capital_b,
        )

        self.status = self.COMPLETE

    def _ensure_active(self):

        if self.status != self.ACTIVE:
            raise RuntimeError("Game is not active.")

    @property
    def current_player(self):

        if self.status != self.ACTIVE:
            return None

        return self.current_hand.betting_round.current_player

    def public_state(self):

        return {
            "status": self.status,
            "current_hand_number": self.current_hand_number,
            "hands_played": self.hands_played,
            "current_player": self.current_player,
            "capital_a": self.players["A"].capital,
            "capital_b": self.players["B"].capital,
            "next_starting_player": self.next_starting_player,
            "hand_status": (
                self.current_hand.status
                if self.current_hand is not None
                else None
            ),
        }
