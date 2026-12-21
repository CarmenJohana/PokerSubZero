import pygame


class Button:

    def __init__(
        self,
        rect,
        text,
        font,
        background,
        hover_background,
        text_color
    ):

        self.rect = pygame.Rect(rect)

        self.text = text
        self.font = font

        self.background = background
        self.hover_background = hover_background
        self.text_color = text_color

    def draw(self, surface):

        mouse_position = pygame.mouse.get_pos()

        hovered = self.rect.collidepoint(mouse_position)

        color = (
            self.hover_background
            if hovered
            else self.background
        )

        pygame.draw.rect(
            surface,
            color,
            self.rect,
            border_radius=6
        )

        label = self.font.render(
            self.text,
            True,
            self.text_color
        )

        label_rect = label.get_rect(
            center=self.rect.center
        )

        surface.blit(label, label_rect)

    def handle_event(self, event):

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                return self.rect.collidepoint(event.pos)

        return False
