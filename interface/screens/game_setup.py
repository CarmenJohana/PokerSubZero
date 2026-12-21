
import pygame

from game.config import GameConfig

from interface import settings
from interface.components.button import Button


class GameSetupScreen:

    def __init__(self):

        self.title_font = pygame.font.SysFont(
            "arial", 42, bold=True
        )

        self.label_font = pygame.font.SysFont(
            "arial", 21
        )

        self.input_font = pygame.font.SysFont(
            "arial", 24
        )

        self.button_font = pygame.font.SysFont(
            "arial", 20, bold=True
        )

        self.small_font = pygame.font.SysFont(
            "arial", 17
        )

        self.capital = "100"
        self.max_hands = "20"

        self.starting_player = "A"

        self.active_field = None
        self.error_message = ""

        self.config = None

        self.capital_rect = pygame.Rect(
            430, 230, 240, 48
        )

        self.hands_rect = pygame.Rect(
            430, 320, 240, 48
        )

        self.player_a_button = Button(
            rect=(430, 420, 110, 48),
            text="PLAYER A",
            font=self.button_font,
            background=settings.PANEL,
            hover_background=(45, 55, 70),
            text_color=settings.TEXT
        )

        self.player_b_button = Button(
            rect=(560, 420, 110, 48),
            text="PLAYER B",
            font=self.button_font,
            background=settings.PANEL,
            hover_background=(45, 55, 70),
            text_color=settings.TEXT
        )

        self.start_button = Button(
            rect=(430, 520, 240, 55),
            text="START GAME",
            font=self.button_font,
            background=settings.ACCENT,
            hover_background=settings.ACCENT_HOVER,
            text_color=settings.BLACK
        )

        self.back_button = Button(
            rect=(30, 30, 120, 45),
            text="BACK",
            font=self.button_font,
            background=settings.PANEL,
            hover_background=(45, 55, 70),
            text_color=settings.TEXT
        )

    def handle_event(self, event):

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if self.capital_rect.collidepoint(event.pos):
                    self.active_field = "capital"
                    self.error_message = ""
                    return None

                if self.hands_rect.collidepoint(event.pos):
                    self.active_field = "hands"
                    self.error_message = ""
                    return None

                if self.player_a_button.rect.collidepoint(event.pos):
                    self.starting_player = "A"
                    return None

                if self.player_b_button.rect.collidepoint(event.pos):
                    self.starting_player = "B"
                    return None

                self.active_field = None

        if event.type == pygame.KEYDOWN:

            if self.active_field is not None:

                if event.key == pygame.K_BACKSPACE:

                    if self.active_field == "capital":
                        self.capital = self.capital[:-1]

                    elif self.active_field == "hands":
                        self.max_hands = self.max_hands[:-1]

                elif event.unicode.isdigit():

                    if self.active_field == "capital":
                        self.capital += event.unicode

                    elif self.active_field == "hands":
                        self.max_hands += event.unicode

                elif event.key == pygame.K_RETURN:
                    self.active_field = None

                return None

        if self.back_button.handle_event(event):
            return "BACK"

        if self.start_button.handle_event(event):

            try:

                config = GameConfig(
                    initial_capital=int(self.capital),
                    max_hands=int(self.max_hands),
                    starting_player=self.starting_player
                )

                self.config = config
                self.error_message = ""

                return "START_GAME"

            except (ValueError, TypeError):

                self.error_message = (
                    "Please enter valid positive numbers."
                )

        return None

    def _draw_input(self, surface, rect, value, label, active):

        label_surface = self.label_font.render(
            label,
            True,
            settings.TEXT
        )

        surface.blit(
            label_surface,
            (rect.x, rect.y - 32)
        )

        border_color = (
            settings.ACCENT
            if active
            else settings.TEXT_MUTED
        )

        pygame.draw.rect(
            surface,
            settings.PANEL,
            rect,
            border_radius=5
        )

        pygame.draw.rect(
            surface,
            border_color,
            rect,
            width=2,
            border_radius=5
        )

        value_surface = self.input_font.render(
            value,
            True,
            settings.TEXT
        )

        surface.blit(
            value_surface,
            (rect.x + 12, rect.y + 9)
        )

    def draw(self, surface):

        surface.fill(settings.BACKGROUND)

        title = self.title_font.render(
            "GAME SETUP",
            True,
            settings.TEXT
        )

        surface.blit(
            title,
            title.get_rect(
                center=(settings.WIDTH // 2, 125)
            )
        )

        self._draw_input(
            surface,
            self.capital_rect,
            self.capital,
            "INITIAL CAPITAL",
            self.active_field == "capital"
        )

        self._draw_input(
            surface,
            self.hands_rect,
            self.max_hands,
            "MAXIMUM HANDS",
            self.active_field == "hands"
        )

        player_label = self.label_font.render(
            "STARTING PLAYER",
            True,
            settings.TEXT
        )

        surface.blit(
            player_label,
            (430, 385)
        )

        self.player_a_button.draw(surface)
        self.player_b_button.draw(surface)

        # Highlight the selected starting player.

        selected_button = (
            self.player_a_button
            if self.starting_player == "A"
            else self.player_b_button
        )

        pygame.draw.rect(
            surface,
            settings.ACCENT,
            selected_button.rect,
            width=2,
            border_radius=6
        )

        self.start_button.draw(surface)
        self.back_button.draw(surface)

        if self.error_message:

            error = self.small_font.render(
                self.error_message,
                True,
                (240, 90, 90)
            )

            surface.blit(
                error,
                error.get_rect(
                    center=(settings.WIDTH // 2, 495)
                )
            )
