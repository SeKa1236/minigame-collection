import pygame
from settings import (
    CARD_COLOR,
    CARD_HOVER_COLOR,
    BORDER_COLOR,
    ACCENT_COLOR,
    TEXT_COLOR,
    SUB_TEXT_COLOR,
    get_font,
)


class Button:
    def __init__(self, rect, text, font_size=22, bg_color=CARD_COLOR, hover_color=CARD_HOVER_COLOR, text_color=TEXT_COLOR):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = get_font(font_size, bold=True)
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.hovered = False

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, surface):
        color = self.hover_color if self.hovered else self.bg_color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        border = ACCENT_COLOR if self.hovered else BORDER_COLOR
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=10)

        label = self.font.render(self.text, True, self.text_color)
        surface.blit(label, label.get_rect(center=self.rect.center))

    def is_clicked(self, event):
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


class GameCard:
    def __init__(self, rect, title, description, game_id, available=True):
        self.rect = pygame.Rect(rect)
        self.title = title
        self.description = description
        self.game_id = game_id
        self.available = available
        self.hovered = False
        self.title_font = get_font(24, bold=True)
        self.desc_font = get_font(16)
        self.badge_font = get_font(14, bold=True)

    def update(self, mouse_pos):
        self.hovered = self.available and self.rect.collidepoint(mouse_pos)

    def draw(self, surface):
        if self.available:
            bg = CARD_HOVER_COLOR if self.hovered else CARD_COLOR
            border = ACCENT_COLOR if self.hovered else BORDER_COLOR
            title_col = TEXT_COLOR
            desc_col = SUB_TEXT_COLOR
        else:
            bg = (34, 38, 48)
            border = (64, 70, 86)
            title_col = (120, 128, 145)
            desc_col = (95, 102, 118)

        pygame.draw.rect(surface, bg, self.rect, border_radius=14)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=14)

        title_surf = self.title_font.render(self.title, True, title_col)
        surface.blit(title_surf, (self.rect.x + 22, self.rect.y + 20))

        desc_surf = self.desc_font.render(self.description, True, desc_col)
        surface.blit(desc_surf, (self.rect.x + 22, self.rect.y + 58))

        badge_text = "PLAY" if self.available else "COMING SOON"
        badge_col = ACCENT_COLOR if self.available else (110, 118, 136)
        badge_surf = self.badge_font.render(badge_text, True, badge_col)
        surface.blit(badge_surf, (self.rect.right - badge_surf.get_width() - 20, self.rect.y + 24))

    def is_clicked(self, event):
        return (
            self.available
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )