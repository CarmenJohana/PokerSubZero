from dataclasses import dataclass

from game.cards import Card, Deck
from game.player import Player
from game.betting import BettingRound


@dataclass(frozen=True)
class HandResult:
    winner_id: str
    reason: str
    pot: int
    winner_card: Card | None
    loser_card: Card | None


class Hand:

    CREATED = "CREATED"
    ACTIVE = "ACTIVE"
    COMPLETE = "COMPLETE"

    def __init__(self, players, starting_player, max_raises=3):

        if not isinstance(players, dict):
            raise TypeError("Players must be provided as a dictionary.")

        if set(players.keys()) != {"A", "B"}:
            raise ValueError("Players dictionary must contain A and B.")

        if not all(isinstance(p, Player) for p in players.values()):
            raise TypeError("Both players must be Player instances.")

        if starting_player not in ("A", "B"):
            raise ValueError("Starting player must be A or B.")

        if isinstance(max_raises, bool) or not isinstance(max_raises, int):
            raise TypeError("Maximum raises must be an integer.")

        if max_raises < 0:
            raise ValueError("Maximum raises cannot be negative.")

        self.players = players
        self.starting_player = starting_player
        self.max_raises = max_raises

        self.deck = None
        self.betting_round = None

        self.status = self.CREATED
        self.result = None

    def start(self):

        if self.status != self.CREATED:
            raise RuntimeError("Hand has already been started.")

        if any(not player.can_play for player in self.players.values()):
            raise RuntimeError(
                "Both players must have capital to start a hand."
            )

        for player in self.players.values():
            player.reset_hand()

        self.deck = Deck()

        self.players["A"].receive_card(self.deck.deal())
        self.players["B"].receive_card(self.deck.deal())

        self.betting_round = BettingRound(
            players=self.players,
            starting_player=self.starting_player,
            max_raises=self.max_raises,
        )

        self.status = self.ACTIVE

    def open_bet(self, amount):

        self._ensure_active()

        self.betting_round.open_bet(amount)

    def act(self, action, raise_amount=None):

        self._ensure_active()

        self.betting_round.act(
            action,
            raise_amount=raise_amount,
        )

        if self.betting_round.is_finished:
            self._settle()

    def _settle(self):

        if self.status != self.ACTIVE:
            raise RuntimeError("Hand cannot be settled.")

        pot = self.betting_round.pot

        if self.betting_round.status == BettingRound.FOLDED:

            winner_id = self.betting_round.winner_on_fold

            result = HandResult(
                winner_id=winner_id,
                reason="FOLD",
                pot=pot,
                winner_card=None,
                loser_card=None,
            )

        elif self.betting_round.status == BettingRound.COMPLETE:

            card_a = self.players["A"].card
            card_b = self.players["B"].card

            if card_a > card_b:
                winner_id = "A"
            else:
                winner_id = "B"

            loser_id = "B" if winner_id == "A" else "A"

            result = HandResult(
                winner_id=winner_id,
                reason="SHOWDOWN",
                pot=pot,
                winner_card=self.players[winner_id].card,
                loser_card=self.players[loser_id].card,
            )

        else:
            raise RuntimeError("Betting round has not finished.")

        self.players[winner_id].collect(pot)

        self.result = result
        self.status = self.COMPLETE

    def _ensure_active(self):

        if self.status != self.ACTIVE:
            raise RuntimeError("Hand is not active.")
