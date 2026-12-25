import os
import pygame

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60

APP_TITLE = "Mini Game Collection"
RANKING_FILE = "ranking.json"
IMAGE_DIR = "images"

# カラー定義
BG_COLOR = (24, 28, 38)
PANEL_COLOR = (36, 42, 58)
CARD_COLOR = (48, 56, 78)
CARD_HOVER_COLOR = (64, 76, 108)
ACCENT_COLOR = (255, 196, 61)
TEXT_COLOR = (240, 244, 250)
SUB_TEXT_COLOR = (170, 180, 200)
BORDER_COLOR = (90, 104, 138)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DANGER_COLOR = (235, 92, 92)


def get_font(size, bold=False):
    """日本語対応フォントを取得（見つからなければデフォルト）"""
    candidates = [
        "meiryo",
        "yu gothic ui",
        "yu gothic",
        "msgothic",
        "hiragino sans",
        "noto sans cjk jp",
    ]
    for name in candidates:
        path = pygame.font.match_font(name, bold=bold)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)


def resource_path(*parts):
    """プロジェクトルートからの相対パスを返す"""
    return os.path.join(*parts)