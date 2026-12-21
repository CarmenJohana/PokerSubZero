
from game.player import Player


class BettingRound:

    WAITING_FOR_OPEN = "WAITING_FOR_OPEN"
    ACTIVE = "ACTIVE"
    COMPLETE = "COMPLETE"
    FOLDED = "FOLDED"

    def __init__(self, players, starting_player, max_raises=3):

        if not isinstance(players, dict):
            raise TypeError("Players must be provided as a dictionary.")

        if set(players.keys()) != {"A", "B"}:
            raise ValueError("Players dictionary must contain A and B.")

        if not all(isinstance(player, Player) for player in players.values()):
            raise TypeError("Both players must be Player instances.")

        if starting_player not in ("A", "B"):
            raise ValueError("Starting player must be A or B.")

        if isinstance(max_raises, bool) or not isinstance(max_raises, int):
            raise TypeError("Maximum raises must be an integer.")

        if max_raises < 0:
            raise ValueError("Maximum raises cannot be negative.")

        self.players = players
        self.starting_player = starting_player
        self.current_player = starting_player
        self.max_raises = max_raises

        self.current_bet = 0
        self.raise_count = 0

        self.status = self.WAITING_FOR_OPEN

        self.last_aggressor = None
        self.folded_player = None

        self.last_contribution = {
            "A": 0,
            "B": 0,
        }

        self.action_history = []

    @property
    def opponent_id(self):
        return "B" if self.current_player == "A" else "A"

    @property
    def pot(self):
        return sum(
            player.committed
            for player in self.players.values()
        )

    @property
    def amount_to_call(self):

        if self.status != self.ACTIVE:
            return 0

        return self.last_contribution[self.opponent_id]

    @property
    def can_call(self):

        if self.status != self.ACTIVE:
            return False

        player = self.players[self.current_player]
        amount = self.amount_to_call

        return amount > 0 and player.capital >= amount

    @property
    def can_raise(self):

        if self.status != self.ACTIVE:
            return False

        player = self.players[self.current_player]

        minimum_raise_cost = self.amount_to_call + 1

        return (
            self.raise_count < self.max_raises
            and player.capital >= minimum_raise_cost
        )

    @property
    def winner_on_fold(self):

        if self.status != self.FOLDED:
            return None

        return "B" if self.folded_player == "A" else "A"

    @property
    def is_finished(self):
        return self.status in (self.COMPLETE, self.FOLDED)

    def _switch_player(self):
        self.current_player = self.opponent_id

    def _check_completion(self):
        """
        The player whose turn has just arrived cannot act
        if their capital is exhausted.

        This means the opponent has had their final opportunity.
        """

        player = self.players[self.current_player]

        if player.capital == 0:
            self.status = self.COMPLETE

    def open_bet(self, amount):

        if self.status != self.WAITING_FOR_OPEN:
            raise RuntimeError("The opening bet has already been made.")

        if isinstance(amount, bool) or not isinstance(amount, int):
            raise TypeError("Opening bet must be an integer.")

        if amount <= 0:
            raise ValueError("Opening bet must be positive.")

        player = self.players[self.current_player]

        player.contribute(amount)

        self.current_bet = amount
        self.last_contribution[self.current_player] = amount

        self.last_aggressor = self.current_player

        self.action_history.append({
            "player": self.current_player,
            "action": "OPEN",
            "amount": amount,
        })

        self._switch_player()
        self.status = self.ACTIVE

    def act(self, action, raise_amount=None):

        if self.status != self.ACTIVE:
            raise RuntimeError("Betting round is not active.")

        if not isinstance(action, str):
            raise TypeError("Action must be a string.")

        action = action.upper()

        if action not in ("CALL", "RAISE", "FOLD"):
            raise ValueError("Invalid betting action.")

        player = self.players[self.current_player]

        if action == "FOLD":

            self.folded_player = self.current_player

            self.action_history.append({
                "player": self.current_player,
                "action": "FOLD",
                "amount": 0,
            })

            self.status = self.FOLDED
            return

        if action == "CALL":

            if raise_amount is not None:
                raise ValueError("CALL does not accept a raise amount.")

            amount = self.amount_to_call

            if amount <= 0:
                raise RuntimeError("There is no contribution to call.")

            if player.capital < amount:
                raise ValueError("Insufficient capital. Player must fold.")

            player.contribute(amount)

            self.last_contribution[self.current_player] = amount

            self.action_history.append({
                "player": self.current_player,
                "action": "CALL",
                "amount": amount,
            })

            self._switch_player()
            self._check_completion()
            return

        if action == "RAISE":

            if raise_amount is None:
                raise ValueError("RAISE requires a raise amount.")

            if isinstance(raise_amount, bool) or not isinstance(
                raise_amount, int
            ):
                raise TypeError("Raise amount must be an integer.")

            if raise_amount <= 0:
                raise ValueError("Raise amount must be positive.")

            if self.raise_count >= self.max_raises:
                raise ValueError("Maximum number of raises reached.")

            amount_to_call = self.amount_to_call
            total_contribution = amount_to_call + raise_amount

            if player.capital < total_contribution:
                raise ValueError(
                    "Insufficient capital to make this raise."
                )

            player.contribute(total_contribution)

            self.current_bet += raise_amount
            self.last_contribution[self.current_player] = (
                total_contribution
            )

            self.raise_count += 1

            self.action_history.append({
                "player": self.current_player,
                "action": "RAISE",
                "amount": total_contribution,
                "raise_amount": raise_amount,
            })

            self.last_aggressor = self.current_player

            self._switch_player()
            self._check_completion()

    def public_state(self):

        return {
            "status": self.status,
            "current_player": self.current_player,
            "pot": self.pot,
            "current_bet": self.current_bet,
            "amount_to_call": self.amount_to_call,
            "raise_count": self.raise_count,
            "can_call": self.can_call,
            "can_raise": self.can_raise,
            "last_aggressor": self.last_aggressor,
            "folded_player": self.folded_player,
        }

