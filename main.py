import sys
import subprocess
import pygame
from settings import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    FPS,
    APP_TITLE,
    BG_COLOR,
    TEXT_COLOR,
    SUB_TEXT_COLOR,
    ACCENT_COLOR,
    get_font,
    resource_path,
)
from ui import Button, GameCard
from ranking import RankingManager


class GameLauncher:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(APP_TITLE)
        self.clock = pygame.time.Clock()
        self.ranking = RankingManager()

        self.title_font = get_font(42, bold=True)
        self.sub_font = get_font(18)

        self.cards = [
            GameCard(
                rect=(60, 160, 500, 108),
                title="1. ゴミ箱バスケ",
                description="奥の壁に当てて狙うバンクシュート型スコアアタック",
                game_id="trash_basket",
                available=True,
            ),
            GameCard(
                rect=(60, 290, 500, 108),
                title="2. ミニゲーム #2",
                description="今後追加予定のゲーム",
                game_id="game2",
                available=False,
            ),
            GameCard(
                rect=(60, 420, 500, 108),
                title="3. ミニゲーム #3",
                description="今後追加予定のゲーム",
                game_id="game3",
                available=False,
            ),
        ]

        self.quit_button = Button(
            rect=(60, 556, 160, 48),
            text="終了",
            font_size=20,
        )
        self.selected_game_id = "trash_basket"
        self.running = True

    def launch_game(self, game_id):
        game_scripts = {
            "trash_basket": resource_path("games", "Game1", "trash_basket.py"),
        }
        script_path = game_scripts.get(game_id)
        if not script_path:
            return

        # サブプロセスで起動し、終了後にランチャーへ戻る
        pygame.display.iconify()
        try:
            subprocess.run([sys.executable, script_path], check=False)
        finally:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            pygame.display.set_caption(APP_TITLE)
            self.ranking = RankingManager()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
                return

            if self.quit_button.is_clicked(event):
                self.running = False
                return

            for card in self.cards:
                if card.is_clicked(event):
                    self.selected_game_id = card.game_id
                    self.launch_game(card.game_id)

    def update(self):
        mouse_pos = pygame.mouse.get_pos()
        self.quit_button.update(mouse_pos)
        for card in self.cards:
            card.update(mouse_pos)
            if card.hovered:
                self.selected_game_id = card.game_id

    def draw(self):
        self.screen.fill(BG_COLOR)

        title = self.title_font.render("MINI GAME COLLECTION", True, ACCENT_COLOR)
        self.screen.blit(title, (60, 44))

        sub = self.sub_font.render("遊びたいゲームをクリックしてスタート（Escで終了）", True, SUB_TEXT_COLOR)
        self.screen.blit(sub, (62, 102))

        for card in self.cards:
            card.draw(self.screen)

        self.ranking.draw_panel(
            self.screen,
            pygame.Rect(595, 160, 305, 368),
            self.selected_game_id,
            title="TOP 10 RANKING",
        )

        self.quit_button.draw(self.screen)

        footer = self.sub_font.render("Python / Pygame", True, SUB_TEXT_COLOR)
        self.screen.blit(footer, (SCREEN_WIDTH - footer.get_width() - 60, 568))

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    GameLauncher().run()