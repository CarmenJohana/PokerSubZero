
import pygame

from interface import settings
from interface.components.button import Button


class PassTurnScreen:

    def __init__(self, next_player):

        self.next_player = next_player

        self.title_font = pygame.font.SysFont(
            "arial", 42, bold=True
        )

        self.info_font = pygame.font.SysFont(
            "arial", 22
        )

        self.button_font = pygame.font.SysFont(
            "arial", 20, bold=True
        )

        self.ready_button = Button(
            rect=(400, 430, 300, 60),
            text="READY",
            font=self.button_font,
            background=settings.ACCENT,
            hover_background=settings.ACCENT_HOVER,
            text_color=settings.BLACK
        )

    def handle_event(self, event):

        if self.ready_button.handle_event(event):
            return "READY"

        return None

    def draw(self, surface):

        surface.fill(settings.BACKGROUND)

        title = self.title_font.render(
            "PASS THE DEVICE",
            True,
            settings.TEXT
        )

        surface.blit(
            title,
            title.get_rect(
                center=(settings.WIDTH // 2, 220)
            )
        )

        message = self.info_font.render(
            f"PLAYER {self.next_player}, IT'S YOUR TURN",
            True,
            settings.TEXT_MUTED
        )

        surface.blit(
            message,
            message.get_rect(
                center=(settings.WIDTH // 2, 310)
            )
        )

        self.ready_button.draw(surface)
