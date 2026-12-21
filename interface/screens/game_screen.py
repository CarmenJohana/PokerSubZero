
import pygame

from interface import settings
from interface.components.button import Button
from interface.components.card_view import CardView


class GameScreen:

    def __init__(self, game):

        self.game = game
        self.perspective_player = game.current_player

        self.title_font = pygame.font.SysFont(
            "arial", 32, bold=True
        )
        self.label_font = pygame.font.SysFont(
            "arial", 21, bold=True
        )
        self.info_font = pygame.font.SysFont(
            "arial", 18
        )
        self.small_font = pygame.font.SysFont(
            "arial", 15
        )

        self.card_a = CardView(760, 435)
        self.card_b = CardView(760, 105)

        self.amount = ""
        self.input_active = False
        self.error_message = ""
        self.history_font = pygame.font.SysFont(
            "arial", 15
        )

        self.input_rect = pygame.Rect(390, 555, 150, 42)

        self.back_button = Button(
            rect=(25, 25, 120, 45),
            text="MENU",
            font=self.info_font,
            background=settings.PANEL,
            hover_background=(45, 55, 70),
            text_color=settings.TEXT
        )

        self.open_button = Button(
            rect=(560, 555, 150, 42),
            text="OPEN BET",
            font=self.info_font,
            background=settings.ACCENT,
            hover_background=settings.ACCENT_HOVER,
            text_color=settings.BLACK
        )

        self.call_button = Button(
            rect=(300, 610, 120, 42),
            text="CALL",
            font=self.info_font,
            background=settings.ACCENT,
            hover_background=settings.ACCENT_HOVER,
            text_color=settings.BLACK
        )

        self.raise_button = Button(
            rect=(440, 610, 120, 42),
            text="RAISE",
            font=self.info_font,
            background=settings.ACCENT,
            hover_background=settings.ACCENT_HOVER,
            text_color=settings.BLACK
        )

        self.fold_button = Button(
            rect=(580, 610, 120, 42),
            text="FOLD",
            font=self.info_font,
            background=(150, 55, 60),
            hover_background=(190, 65, 70),
            text_color=settings.WHITE
        )

        self.next_hand_button = Button(
            rect=(400, 590, 300, 50),
            text="NEXT HAND",
            font=self.info_font,
            background=settings.ACCENT,
            hover_background=settings.ACCENT_HOVER,
            text_color=settings.BLACK
        )
        self.new_game_button = Button(
            rect=(400, 650, 300, 40),
            text="NEW GAME",
            font=self.info_font,
            background=settings.ACCENT,
            hover_background=settings.ACCENT_HOVER,
            text_color=settings.BLACK
        )

        self.reveal_current_card()

    def reveal_current_card(self):

        self.card_a.hide()
        self.card_b.hide()

        player_id = self.game.current_player

        if player_id is None:
            return

        player_card = self.game.players[player_id].card

        if player_id == "A":
            self.card_a.set_card(player_card)
        else:
            self.card_b.set_card(player_card)

    def hide_cards(self):

        self.card_a.hide()
        self.card_b.hide()

    def reveal_showdown(self):

        hand_result = self.game.current_hand.result

        if hand_result is None:
            return

        if hand_result.reason == "SHOWDOWN":

            self.card_a.set_card(
                self.game.players["A"].card
            )

            self.card_b.set_card(
                self.game.players["B"].card
            )

        else:
            self.hide_cards()

    def prepare_for_new_hand(self):

        self.hide_cards()
        self.amount = ""
        self.input_active = False
        self.error_message = ""
        self.perspective_player = self.game.current_player

    def _submit_opening_bet(self):

        try:
            amount = int(self.amount)

            self.game.open_bet(amount)

            self.amount = ""
            self.input_active = False
            self.error_message = ""

            self.hide_cards()

            return "PASS_TURN"

        except (ValueError, TypeError, RuntimeError) as error:

            self.error_message = str(error)

        return None

    def _submit_action(self, action):

        try:

            if action == "RAISE":
                raise_amount = int(self.amount)

                self.game.act(
                    action,
                    raise_amount=raise_amount
                )

            else:
                self.game.act(action)

            self.amount = ""
            self.input_active = False
            self.error_message = ""

            if self.game.status == self.game.ACTIVE:

                self.hide_cards()
                return "PASS_TURN"

            self.reveal_showdown()

        except (ValueError, TypeError, RuntimeError) as error:

            self.error_message = str(error)

        return None

    def handle_event(self, event):

        if self.back_button.handle_event(event):
            return "MENU"

        if self.game.status == self.game.BETWEEN_HANDS:

            if self.next_hand_button.handle_event(event):
                return "NEXT_HAND"

            return None

        if self.game.status == self.game.COMPLETE:

            if self.new_game_button.handle_event(event):
                return "GAME_SETUP"

            return None

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                self.input_active = self.input_rect.collidepoint(
                    event.pos
                )

        if event.type == pygame.KEYDOWN and self.input_active:

            if event.key == pygame.K_BACKSPACE:
                self.amount = self.amount[:-1]

            elif event.key == pygame.K_RETURN:
                self.input_active = False

            elif event.unicode.isdigit():
                self.amount += event.unicode

            return None

        betting = self.game.current_hand.betting_round

        if betting.status == betting.WAITING_FOR_OPEN:

            if self.open_button.handle_event(event):
                return self._submit_opening_bet()

        elif betting.status == betting.ACTIVE:

            if betting.can_call:
                if self.call_button.handle_event(event):
                    return self._submit_action("CALL")

            if betting.can_raise:
                if self.raise_button.handle_event(event):
                    return self._submit_action("RAISE")

            if self.fold_button.handle_event(event):
                return self._submit_action("FOLD")

        return None

    def _draw_text(
        self,
        surface,
        text,
        font,
        color,
        position,
        center=False
    ):

        rendered = font.render(
            str(text),
            True,
            color
        )

        rect = rendered.get_rect()

        if center:
            rect.center = position
        else:
            rect.topleft = position

        surface.blit(rendered, rect)

    def _draw_player(self, surface, player_id, y):

        player = self.game.players[player_id]
        is_active = self.game.current_player == player_id

        color = (
            settings.ACCENT
            if is_active
            else settings.TEXT_MUTED
        )

        self._draw_text(
            surface,
            f"PLAYER {player_id}",
            self.label_font,
            color,
            (settings.WIDTH // 2, y),
            center=True
        )

        self._draw_text(
            surface,
            f"Capital: {player.capital}",
            self.info_font,
            settings.TEXT,
            (settings.WIDTH // 2, y + 32),
            center=True
        )

        if is_active:

            self._draw_text(
                surface,
                "CURRENT PLAYER",
                self.small_font,
                settings.ACCENT,
                (settings.WIDTH // 2, y + 60),
                center=True
            )

    def _draw_table(self, surface):

        table_rect = pygame.Rect(
            180, 80, 740, 550
        )

        pygame.draw.ellipse(
            surface,
            (20, 75, 65),
            table_rect
        )

        pygame.draw.ellipse(
            surface,
            (100, 160, 140),
            table_rect,
            width=4
        )

    def _draw_input(self, surface):

        border_color = (
            settings.ACCENT
            if self.input_active
            else settings.TEXT_MUTED
        )

        pygame.draw.rect(
            surface,
            settings.PANEL,
            self.input_rect,
            border_radius=5
        )

        pygame.draw.rect(
            surface,
            border_color,
            self.input_rect,
            width=2,
            border_radius=5
        )

        value = self.amount if self.amount else "Amount"

        self._draw_text(
            surface,
            value,
            self.info_font,
            settings.TEXT,
            (self.input_rect.x + 10, self.input_rect.y + 10)
        )

    def _draw_result(self, surface):

        result = self.game.current_hand.result

        if result is None:
            return

        winner = result.winner_id
        loser = "B" if winner == "A" else "A"

        if result.reason == "SHOWDOWN":

            title = f"PLAYER {winner} WINS BY SHOWDOWN"

            detail = (
                f"Winning card: {result.winner_card}"
            )

        else:

            title = f"PLAYER {winner} WINS BY FOLD"

            detail = "Opponent folded"

        self._draw_text(
            surface,
            title,
            self.label_font,
            settings.ACCENT,
            (settings.WIDTH // 2, 505),
            center=True
        )

        self._draw_text(
            surface,
            detail,
            self.info_font,
            settings.TEXT,
            (settings.WIDTH // 2, 535),
            center=True
        )

        self._draw_text(
            surface,
            f"Pot collected: {result.pot}",
            self.info_font,
            settings.TEXT,
            (settings.WIDTH // 2, 565),
            center=True
        )

        self._draw_text(
            surface,
            f"PLAYER A CAPITAL: {self.game.players['A'].capital}",
            self.small_font,
            settings.TEXT_MUTED,
            (settings.WIDTH // 2, 600),
            center=True
        )

        self._draw_text(
            surface,
            f"PLAYER B CAPITAL: {self.game.players['B'].capital}",
            self.small_font,
            settings.TEXT_MUTED,
            (settings.WIDTH // 2, 625),
            center=True
        )
        
        
        
    def _draw_history(self, surface):

        history = self.game.current_hand.betting_round.action_history

        self._draw_text(
            surface,
            "HAND HISTORY",
            self.info_font,
            settings.ACCENT,
            (990, 145),
            center=True
        )

        if not history:

            self._draw_text(
                surface,
                "No actions yet",
                self.history_font,
                settings.TEXT_MUTED,
                (965, 185),
                center=True
            )

            return

        for index, entry in enumerate(history[-8:]):

            player = entry["player"]
            action = entry["action"]
            amount = entry["amount"]

            if action == "OPEN":
                message = f"{player}: OPEN {amount}"

            elif action == "RAISE":
                message = (
                    f"{player}: RAISE +{entry['raise_amount']}"
                )

            elif action == "CALL":
                message = f"{player}: CALL {amount}"

            else:
                message = f"{player}: FOLD"

            self._draw_text(
                surface,
                message,
                self.history_font,
                settings.TEXT,
                (900, 185 + index * 30)
            )

    def draw(self, surface):

        surface.fill(settings.BACKGROUND)

        self._draw_table(surface)

        self._draw_text(
            surface,
            "POKERSUBZERO",
            self.title_font,
            settings.TEXT,
            (settings.WIDTH // 2, 45),
            center=True
        )

        # Determine the current perspective.

        active_player = self.game.current_player

        if active_player is not None:
            self.perspective_player = active_player
        else:
            active_player = self.perspective_player

        opponent = "B" if active_player == "A" else "A"

        # The active player is always at the bottom.

        top_player = opponent
        bottom_player = active_player

        player_positions = {
            top_player: 105,
            bottom_player: 435,
        }

        self._draw_player(
            surface,
            top_player,
            player_positions[top_player]
        )

        self._draw_player(
            surface,
            bottom_player,
            player_positions[bottom_player]
        )

        # Position cards according to their owners.

        self.card_a.rect.y = player_positions["A"]
        self.card_b.rect.y = player_positions["B"]

        self.card_a.draw(surface)
        self.card_b.draw(surface)
        self._draw_history(surface)

        betting = self.game.current_hand.betting_round

        self._draw_text(
            surface,
            f"POT: {betting.pot}",
            self.title_font,
            settings.TEXT,
            (settings.WIDTH // 2, 285),
            center=True
        )

        self._draw_text(
            surface,
            f"HAND {self.game.current_hand_number} "
            f"/ {self.game.config.max_hands}",
            self.info_font,
            settings.TEXT_MUTED,
            (settings.WIDTH // 2, 325),
            center=True
        )

        if self.game.status == self.game.ACTIVE:

            self._draw_text(
                surface,
                f"RAISES: {betting.raise_count} "
                f"/ {betting.max_raises}",
                self.info_font,
                settings.TEXT_MUTED,
                (settings.WIDTH // 2, 355),
                center=True
            )

            if betting.status == betting.WAITING_FOR_OPEN:

                self._draw_text(
                    surface,
                    "ENTER OPENING BET",
                    self.small_font,
                    settings.TEXT,
                    (465, 535),
                    center=True
                )

                self._draw_input(surface)
                self.open_button.draw(surface)

            elif betting.status == betting.ACTIVE:

                self._draw_text(
                    surface,
                    f"AMOUNT TO CALL: {betting.amount_to_call}",
                    self.info_font,
                    settings.TEXT,
                    (settings.WIDTH // 2, 535),
                    center=True
                )
                if betting.can_raise:
                    self._draw_input(surface)
                    self.raise_button.draw(surface)

                if betting.can_call:
                    self.call_button.draw(surface)

                self.fold_button.draw(surface)

        elif self.game.status == self.game.BETWEEN_HANDS:

            self._draw_result(surface)
            self.next_hand_button.draw(surface)

        elif self.game.status == self.game.COMPLETE:

            result = self.game.result

            self._draw_text(
                surface,
                "GAME OVER",
                self.title_font,
                settings.TEXT,
                (settings.WIDTH // 2, 480),
                center=True
            )

            if result.winner_id is None:
                message = "THE GAME ENDED IN A DRAW"
            else:
                message = f"PLAYER {result.winner_id} IS THE CHAMPION"

            self._draw_text(
                surface,
                message,
                self.label_font,
                settings.ACCENT,
                (settings.WIDTH // 2, 530),
                center=True
            )

            self._draw_text(
                surface,
                f"FINAL CAPITAL A: {self.game.players['A'].capital}",
                self.info_font,
                settings.TEXT,
                (settings.WIDTH // 2, 575),
                center=True
            )

            self._draw_text(
                surface,
                f"FINAL CAPITAL B: {self.game.players['B'].capital}",
                self.info_font,
                settings.TEXT,
                (settings.WIDTH // 2, 610),
                center=True
            )
            
            self.new_game_button.draw(surface)

        if self.error_message:

            self._draw_text(
                surface,
                self.error_message,
                self.small_font,
                (240, 90, 90),
                (settings.WIDTH // 2, 680),
                center=True
            )

        self.back_button.draw(surface)

