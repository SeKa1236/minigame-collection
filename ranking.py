import json
import os
import pygame
from settings import (
    RANKING_FILE,
    PANEL_COLOR,
    BORDER_COLOR,
    TEXT_COLOR,
    SUB_TEXT_COLOR,
    ACCENT_COLOR,
    get_font,
)


class RankingManager:
    def __init__(self, filepath=RANKING_FILE, max_entries=10):
        self.filepath = filepath
        self.max_entries = max_entries
        self.data = self._load()

    def _load(self):
        if not os.path.exists(self.filepath):
            return {}
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, list):
                return {"trash_basket": raw}
            if isinstance(raw, dict):
                return raw
            return {}
        except (json.JSONDecodeError, OSError):
            return {}

    def _save(self):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def get_scores(self, game_id):
        scores = self.data.get(game_id, [])
        return sorted(scores, key=lambda x: x.get("score", 0), reverse=True)[: self.max_entries]

    def add_score(self, game_id, name, score):
        if not name.strip():
            name = "NO NAME"
        scores = self.data.get(game_id, [])
        scores.append({"name": name[:10], "score": int(score)})
        scores.sort(key=lambda x: x.get("score", 0), reverse=True)
        self.data[game_id] = scores[: self.max_entries]
        self._save()

    def draw_panel(self, surface, rect, game_id, title="TOP 10 RANKING"):
        pygame.draw.rect(surface, PANEL_COLOR, rect, border_radius=12)
        pygame.draw.rect(surface, BORDER_COLOR, rect, width=2, border_radius=12)

        title_font = get_font(22, bold=True)
        row_font = get_font(18)

        title_surf = title_font.render(title, True, ACCENT_COLOR)
        surface.blit(title_surf, (rect.centerx - title_surf.get_width() // 2, rect.y + 14))

        scores = self.get_scores(game_id)
        start_y = rect.y + 52
        row_h = 28

        if not scores:
            empty_surf = row_font.render("まだ記録がありません", True, SUB_TEXT_COLOR)
            surface.blit(empty_surf, (rect.centerx - empty_surf.get_width() // 2, start_y + 20))
            return

        for i, entry in enumerate(scores):
            rank_color = ACCENT_COLOR if i < 3 else TEXT_COLOR
            y = start_y + i * row_h
            rank_text = row_font.render(f"{i + 1:>2}. {entry.get('name', 'NO NAME')}", True, rank_color)
            score_text = row_font.render(f"{entry.get('score', 0)} pts", True, TEXT_COLOR)
            surface.blit(rank_text, (rect.x + 20, y))
            surface.blit(score_text, (rect.right - score_text.get_width() - 20, y))