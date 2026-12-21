
import pygame

from game.cards import Card


class CardView:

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

    RED_SUITS = ("H", "D")

    def __init__(self, x, y, width=90, height=130):

        self.rect = pygame.Rect(
            x, y, width, height
        )

        self.card = None
        self.hidden = True

        self.font = pygame.font.SysFont(
            "arial", 30, bold=True
        )

    def set_card(self, card):

        if not isinstance(card, Card):
            raise TypeError("CardView requires a Card instance.")

        self.card = card
        self.hidden = False

    def hide(self):

        self.hidden = True

    def draw(self, surface):

        pygame.draw.rect(
            surface,
            (235, 235, 225),
            self.rect,
            border_radius=8,
        )

        pygame.draw.rect(
            surface,
            (30, 35, 45),
            self.rect,
            width=2,
            border_radius=8,
        )

        if self.hidden:

            pygame.draw.rect(
                surface,
                (35, 65, 95),
                self.rect.inflate(-10, -10),
                border_radius=5,
            )

            return

        rank = self.RANK_SYMBOLS.get(
            self.card.rank,
            str(self.card.rank),
        )

        suit = self.SUIT_SYMBOLS[self.card.suit]

        color = (
            (190, 40, 45)
            if self.card.suit in self.RED_SUITS
            else (20, 25, 30)
        )

        rank_surface = self.font.render(
            rank,
            True,
            color,
        )

        suit_surface = self.font.render(
            suit,
            True,
            color,
        )

        surface.blit(
            rank_surface,
            (self.rect.x + 10, self.rect.y + 8),
        )

        surface.blit(
            suit_surface,
            (self.rect.x + 10, self.rect.y + 42),
        )

