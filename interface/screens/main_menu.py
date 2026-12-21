import pygame

from interface.components.button import Button
from interface import settings


class MainMenuScreen:

    def __init__(self):

        self.title_font = pygame.font.SysFont(
            "arial",
            64,
            bold=True
        )

        self.button_font = pygame.font.SysFont(
            "arial",
            24,
            bold=True
        )

        self.play_button = Button(
            rect=(400, 350, 300, 65),
            text="TWO PLAYERS",
            font=self.button_font,
            background=settings.ACCENT,
            hover_background=settings.ACCENT_HOVER,
            text_color=settings.BLACK
        )

        self.quit_button = Button(
            rect=(400, 440, 300, 65),
            text="QUIT",
            font=self.button_font,
            background=settings.PANEL,
            hover_background=(45, 55, 70),
            text_color=settings.TEXT
        )

    def handle_event(self, event):

        if self.play_button.handle_event(event):
            return "GAME_SETUP"

        if self.quit_button.handle_event(event):
            return "QUIT"

        return None

    def draw(self, surface):

        surface.fill(settings.BACKGROUND)

        title = self.title_font.render(
            "POKERSUBZERO",
            True,
            settings.TEXT
        )

        title_rect = title.get_rect(
            center=(settings.WIDTH // 2, 200)
        )

        surface.blit(title, title_rect)

        self.play_button.draw(surface)
        self.quit_button.draw(surface)
