import json
import os
import random
import sys
import pygame

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ゴミ箱バスケ - スコアアタック")
clock = pygame.time.Clock()

font_s = pygame.font.SysFont("meiryo", 18)
font = pygame.font.SysFont("meiryo", 22)
font_b = pygame.font.SysFont("meiryo", 26, bold=True)
font_title = pygame.font.SysFont("meiryo", 42, bold=True)

ROOM_SIDE_COLOR = (210, 215, 225)
BACK_WALL_COLOR = (235, 240, 248)
FLOOR_COLOR = (195, 175, 145)
TRASH_CAN_COLOR = (65, 85, 105)

TIME_LIMIT = 60
RANKING_FILE = "ranking.json"
MAX_RANKING = 10

raw_power_frame = pygame.image.load("images/waku_1.png").convert_alpha()
POWER_W, POWER_H = 90, 180
power_frame = pygame.transform.scale(raw_power_frame, (POWER_W, POWER_H))

HAND_DIR = "images/hand_anim"
HAND_W, HAND_H = 180, 134
hand_left_frames = []
hand_right_frames = []

if os.path.isdir(HAND_DIR):
    for filename in sorted(os.listdir(HAND_DIR)):
        if filename.endswith(".png"):
            path = os.path.join(HAND_DIR, filename)
            img = pygame.image.load(path).convert_alpha()
            left_img = pygame.transform.scale(img, (HAND_W, HAND_H))
            right_img = pygame.transform.flip(left_img, True, False)
            hand_left_frames.append(left_img)
            hand_right_frames.append(right_img)


def load_ranking():
    if not os.path.exists(RANKING_FILE):
        return []
    try:
        with open(RANKING_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return sorted(data, key=lambda r: r.get("score", 0), reverse=True)[:MAX_RANKING]
    except (json.JSONDecodeError, OSError):
        pass
    return []


def save_ranking(name, score):
    ranking = load_ranking()
    clean_name = name.strip() if name.strip() else "NO NAME"
    ranking.append({"name": clean_name, "score": score})
    ranking.sort(key=lambda r: r["score"], reverse=True)
    ranking = ranking[:MAX_RANKING]
    with open(RANKING_FILE, "w", encoding="utf-8") as f:
        json.dump(ranking, f, ensure_ascii=False, indent=2)
    return ranking


class Stage:
    def __init__(self):
        self.wall_flash = 0
        self.hit_effects = []
        self.randomize()

    def randomize(self):
        self.wall_z = random.uniform(0.75, 1.35)
        self.scale = 1.0 / self.wall_z

        self.wall_w = int(460 * self.scale)
        self.wall_h = int(240 * self.scale)
        self.wall_left = WIDTH // 2 - self.wall_w // 2
        self.wall_right = WIDTH // 2 + self.wall_w // 2
        self.wall_bottom = int(280 + (1.0 - self.scale) * 60)
        self.wall_top = self.wall_bottom - self.wall_h

        self.can_w = int(95 * self.scale)
        self.can_h = int(100 * self.scale)
        margin = self.can_w // 2 + int(15 * self.scale)
        self.can_x = random.randint(self.wall_left + margin, self.wall_right - margin)
        self.can_y = self.wall_bottom - self.can_h

    def add_hit_effect(self, x, y, strength):
        self.wall_flash = 8
        self.hit_effects.append({"x": int(x), "y": int(y), "r": 6, "max_r": int(28 + strength * 40), "alpha": 255})

    def update_effects(self):
        if self.wall_flash > 0:
            self.wall_flash -= 1
        alive = []
        for fx in self.hit_effects:
            fx["r"] += 4
            fx["alpha"] -= 18
            if fx["alpha"] > 0 and fx["r"] < fx["max_r"]:
                alive.append(fx)
        self.hit_effects = alive

    def draw_room(self, surface):
        surface.fill(ROOM_SIDE_COLOR)
        pygame.draw.rect(surface, FLOOR_COLOR, (0, self.wall_bottom, WIDTH, HEIGHT - self.wall_bottom))

        pygame.draw.line(surface, (150, 155, 165), (0, 0), (self.wall_left, self.wall_top), 3)
        pygame.draw.line(surface, (150, 155, 165), (WIDTH, 0), (self.wall_right, self.wall_top), 3)
        pygame.draw.line(surface, (150, 155, 165), (0, HEIGHT), (self.wall_left, self.wall_bottom), 3)
        pygame.draw.line(surface, (150, 155, 165), (WIDTH, HEIGHT), (self.wall_right, self.wall_bottom), 3)

        wall_color = (255, 245, 220) if self.wall_flash > 0 else BACK_WALL_COLOR
        pygame.draw.rect(surface, wall_color, (self.wall_left, self.wall_top, self.wall_w, self.wall_h))
        pygame.draw.rect(surface, (140, 145, 155), (self.wall_left, self.wall_top, self.wall_w, self.wall_h), 3)

        for fx in self.hit_effects:
            s = pygame.Surface((fx["r"] * 2 + 4, fx["r"] * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 140, 40, fx["alpha"]), (fx["r"] + 2, fx["r"] + 2), fx["r"], 3)
            surface.blit(s, (fx["x"] - fx["r"] - 2, fx["y"] - fx["r"] - 2))

    def draw_can(self, surface):
        top_w = self.can_w
        bot_w = int(self.can_w * 0.8)
        points = [
            (self.can_x - top_w // 2, self.can_y),
            (self.can_x + top_w // 2, self.can_y),
            (self.can_x + bot_w // 2, self.wall_bottom),
            (self.can_x - bot_w // 2, self.wall_bottom),
        ]
        pygame.draw.polygon(surface, TRASH_CAN_COLOR, points)
        mouth_h = max(8, int(20 * self.scale))
        pygame.draw.ellipse(surface, (35, 45, 60), (self.can_x - top_w // 2, self.can_y - mouth_h // 2, top_w, mouth_h))
        pygame.draw.ellipse(surface, (120, 140, 160), (self.can_x - top_w // 2, self.can_y - mouth_h // 2, top_w, mouth_h), 2)


class Trash:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = WIDTH // 2
        self.y = 490
        self.z = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.vz = 0.0
        self.base_radius = 34
        self.state = "AIM_DIR"
        self.bounced = False
        self.bounce_count = 0
        self.trail = []
        self.floor_y = 490

    def get_draw_pos(self, stage):
        progress = max(0.0, min(1.3, self.z / stage.wall_z))
        scale = max(0.22, 1.0 - progress * (1.0 - stage.scale))
        radius = int(self.base_radius * scale)
        draw_x = int(self.x)
        draw_y = int(self.y - progress * (490 - stage.wall_bottom))
        shadow_y = int(490 - progress * (490 - stage.wall_bottom))
        return draw_x, draw_y, shadow_y, radius

    def launch(self, dir_val, pow_val):
        self.state = "FLYING"
        self.vx = dir_val * (6.5 + pow_val * 3.0)
        self.vz = 0.014 + pow_val * 0.024
        self.vy = -11.0 - pow_val * 7.8
        self.trail = []

    def update(self, stage):
        if self.state != "FLYING":
            return None

        prev_z = self.z
        self.x += self.vx
        self.y += self.vy
        self.z += self.vz
        self.vy += 0.55

        draw_x, draw_y, shadow_y, radius = self.get_draw_pos(stage)
        self.trail.append((draw_x, draw_y, radius, self.bounced))
        if len(self.trail) > 14:
            self.trail.pop(0)

        if prev_z < stage.wall_z and self.z >= stage.wall_z and self.vz > 0:
            if (stage.wall_left <= self.x <= stage.wall_right) and (stage.wall_top <= draw_y <= stage.wall_bottom):
                impact_vz = self.vz
                self.z = stage.wall_z - 0.005
                restitution = 0.42 + min(0.25, impact_vz * 6.0)
                self.vz = -impact_vz * restitution
                self.vx *= 0.68
                self.vy = self.vy * 0.55 - 1.5
                self.bounced = True
                self.bounce_count += 1
                stage.add_hit_effect(draw_x, draw_y, impact_vz * 20)
                return "BOUNCE"

        can_z = stage.wall_z - 0.06
        if abs(self.z - can_z) < 0.095 and self.vy > 0:
            if abs(self.x - stage.can_x) < (stage.can_w * 0.46):
                if abs(draw_y - stage.can_y) < 28:
                    return "BANK_SCORE" if self.bounced else "DIRECT_SCORE"

        if self.z < 0.0:
            return "MISS"
        if draw_y > shadow_y + 25 and self.z > 0.25 and self.vy > 0:
            return "MISS"
        if self.y > HEIGHT + 60 or self.x < -100 or self.x > WIDTH + 100:
            return "MISS"

        return None

    def draw(self, surface, stage):
        for i, (tx, ty, tr, tb) in enumerate(self.trail):
            ratio = (i + 1) / len(self.trail)
            tr_draw = max(2, int(tr * ratio * 0.55))
            color = (255, 165, 80) if tb else (220, 230, 245)
            pygame.draw.circle(surface, color, (tx, ty), tr_draw)

        draw_x, draw_y, shadow_y, radius = self.get_draw_pos(stage)
        pygame.draw.ellipse(surface, (145, 130, 105), (draw_x - radius, shadow_y, radius * 2, max(4, int(radius * 0.5))))

        body_color = (255, 240, 215) if self.bounced else (255, 255, 255)
        outline_color = (220, 120, 40) if self.bounced else (130, 130, 130)
        pygame.draw.circle(surface, body_color, (draw_x, draw_y), radius)
        pygame.draw.circle(surface, outline_color, (draw_x, draw_y), radius, 2)


def draw_button(surface, rect, text, bg_color, hover_color, mouse_pos):
    color = hover_color if rect.collidepoint(mouse_pos) else bg_color
    pygame.draw.rect(surface, color, rect, border_radius=10)
    pygame.draw.rect(surface, (40, 40, 40), rect, 2, border_radius=10)
    label = font_b.render(text, True, (255, 255, 255))
    surface.blit(label, (rect.centerx - label.get_width() // 2, rect.centery - label.get_height() // 2))


def draw_ranking_panel(surface, ranking, rect):
    pygame.draw.rect(surface, (250, 250, 255), rect, border_radius=10)
    pygame.draw.rect(surface, (70, 80, 100), rect, 2, border_radius=10)
    title = font_b.render("TOP 10 ランキング", True, (30, 40, 70))
    surface.blit(title, (rect.centerx - title.get_width() // 2, rect.y + 14))

    if not ranking:
        empty = font.render("まだ記録がありません", True, (120, 120, 120))
        surface.blit(empty, (rect.centerx - empty.get_width() // 2, rect.y + 85))
        return

    for i, entry in enumerate(ranking[:MAX_RANKING]):
        y = rect.y + 62 + i * 33
        rank_color = (210, 140, 20) if i == 0 else ((90, 100, 120) if i == 1 else ((160, 95, 50) if i == 2 else (40, 40, 40)))
        line = font.render(f"{i + 1:2d}. {entry['name'][:10]}", True, rank_color)
        pts = font.render(f"{entry['score']} 点", True, rank_color)
        surface.blit(line, (rect.x + 18, y))
        surface.blit(pts, (rect.right - pts.get_width() - 18, y))


stage = Stage()
trash = Trash()
ranking = load_ranking()

game_state = "HOME"
player_name = ""
name_active = True
ime_text = ""
pygame.key.start_text_input()

score = 0
last_rank = None
start_ticks = 0
message = ""
msg_timer = 0

dir_val = 0.0
dir_speed = 0.035
pow_val = 0.0
pow_speed = 0.025

anim_index = 0.0
anim_speed = 0.4

ranking_rect = pygame.Rect(415, 85, 350, 430)
name_box = pygame.Rect(55, 240, 315, 48)
start_btn = pygame.Rect(55, 325, 260, 62)
retry_btn = pygame.Rect(75, 405, 240, 56)
home_btn = pygame.Rect(75, 475, 240, 56)


def start_game():
    global game_state, score, start_ticks, dir_val, pow_val, message, msg_timer, last_rank, player_name, ime_text
    if ime_text:
        player_name = (player_name + ime_text)[:10]
        ime_text = ""
    pygame.key.stop_text_input()
    game_state = "PLAYING"
    score = 0
    last_rank = None
    start_ticks = pygame.time.get_ticks()
    stage.randomize()
    trash.reset()
    dir_val = 0.0
    pow_val = 0.0
    message = "スペース / クリックで方向を止めよう！"
    msg_timer = 0


running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif game_state == "HOME":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if start_btn.collidepoint(event.pos):
                    start_game()
                elif name_box.collidepoint(event.pos):
                    name_active = True
                    pygame.key.start_text_input()
                else:
                    if ime_text:
                        player_name = (player_name + ime_text)[:10]
                        ime_text = ""
                    name_active = False
                    pygame.key.stop_text_input()
            elif event.type == pygame.TEXTEDITING and name_active:
                ime_text = event.text
            elif event.type == pygame.TEXTINPUT and name_active:
                ime_text = ""
                if len(player_name) < 10:
                    player_name = (player_name + event.text)[:10]
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and not ime_text:
                    start_game()
                elif name_active and event.key == pygame.K_BACKSPACE and not ime_text:
                    player_name = player_name[:-1]

        elif game_state == "PLAYING":
            if (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE) or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
                if trash.state == "AIM_DIR":
                    trash.state = "AIM_POW"
                    message = "もう一度押して威力を決定！"
                elif trash.state == "AIM_POW":
                    trash.launch(dir_val, pow_val)
                    message = "ナイスショットなるか…！？"

        elif game_state == "RESULT":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if retry_btn.collidepoint(event.pos):
                    start_game()
                elif home_btn.collidepoint(event.pos):
                    game_state = "HOME"
                    if name_active:
                        pygame.key.start_text_input()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    start_game()
                elif event.key == pygame.K_ESCAPE:
                    game_state = "HOME"
                    if name_active:
                        pygame.key.start_text_input()

    if game_state == "HOME":
        stage.draw_room(screen)
        stage.draw_can(screen)

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 175))
        screen.blit(overlay, (0, 0))

        title = font_title.render("ゴミ箱バスケ", True, (30, 45, 80))
        sub = font.render(f"制限時間 {TIME_LIMIT}秒 スコアアタック", True, (60, 70, 90))
        screen.blit(title, (50, 85))
        screen.blit(sub, (55, 150))

        name_label = font.render("プレイヤー名（最大10文字）", True, (40, 40, 40))
        screen.blit(name_label, (55, 205))
        box_color = (60, 110, 220) if name_active else (140, 140, 140)
        pygame.draw.rect(screen, (255, 255, 255), name_box, border_radius=6)
        pygame.draw.rect(screen, box_color, name_box, 3, border_radius=6)

        if name_active:
            pygame.key.set_text_input_rect(name_box)

        text_x = name_box.x + 12
        text_y = name_box.y + 6

        if player_name or ime_text:
            base_surf = font.render(player_name, True, (20, 20, 20))
            screen.blit(base_surf, (text_x, text_y + 2))
            cursor_x = text_x + base_surf.get_width()

            if ime_text:
                ime_surf = font.render(ime_text, True, (40, 80, 180))
                screen.blit(ime_surf, (cursor_x, text_y + 2))
                underline_y = text_y + 2 + ime_surf.get_height() - 2
                pygame.draw.line(screen, (40, 80, 180), (cursor_x, underline_y), (cursor_x + ime_surf.get_width(), underline_y), 2)
                cursor_x += ime_surf.get_width()
        else:
            cursor_x = text_x
            if not name_active:
                placeholder = font.render("ここをクリックして入力", True, (160, 160, 160))
                screen.blit(placeholder, (text_x, text_y + 2))

        if name_active and (pygame.time.get_ticks() % 1000 < 500):
            pygame.draw.line(screen, (20, 20, 20), (cursor_x + 2, name_box.y + 10), (cursor_x + 2, name_box.bottom - 10), 2)

        draw_button(screen, start_btn, "スタート！", (50, 150, 80), (70, 180, 100), mouse_pos)
        hint = font_s.render("操作: スペース / 左クリック", True, (70, 70, 70))
        screen.blit(hint, (55, 412))
        hint2 = font_s.render("壁当て: +150点 / 直接: +100点", True, (70, 70, 70))
        screen.blit(hint2, (55, 442))

        draw_ranking_panel(screen, ranking, ranking_rect)

    elif game_state == "PLAYING":
        elapsed = (pygame.time.get_ticks() - start_ticks) / 1000.0
        remaining = max(0.0, TIME_LIMIT - elapsed)

        if remaining <= 0.0:
            ranking = save_ranking(player_name, score)
            last_rank = None
            clean_name = player_name.strip() if player_name.strip() else "NO NAME"
            for i, entry in enumerate(ranking):
                if entry["name"] == clean_name and entry["score"] == score:
                    last_rank = i + 1
                    break
            game_state = "RESULT"
            continue

        stage.update_effects()

        if trash.state == "AIM_DIR":
            dir_val += dir_speed
            if dir_val >= 1.0 or dir_val <= -1.0:
                dir_speed *= -1
        elif trash.state == "AIM_POW":
            pow_val += pow_speed
            if pow_val >= 1.0 or pow_val <= 0.0:
                pow_speed *= -1

        result = trash.update(stage)
        if result == "BOUNCE":
            message = "壁にヒット！跳ね返り中…！"
            msg_timer = 45
        elif result == "DIRECT_SCORE":
            score += 100
            message = "ダイレクトイン！ +100点！"
            msg_timer = 60
            stage.randomize()
            trash.reset()
            pow_val = 0.0
        elif result == "BANK_SCORE":
            score += 150
            message = "バンクシュート成功！ +150点！"
            msg_timer = 60
            stage.randomize()
            trash.reset()
            pow_val = 0.0
        elif result == "MISS":
            message = "ハズレ！次を決めよう！"
            msg_timer = 50
            trash.reset()
            pow_val = 0.0

        if msg_timer > 0:
            msg_timer -= 1
            if msg_timer == 0 and trash.state == "AIM_DIR":
                message = "スペース / クリックで方向を止めよう！"

        stage.draw_room(screen)
        can_z = stage.wall_z - 0.06
        if trash.state == "FLYING" and trash.z >= can_z:
            trash.draw(screen, stage)
            stage.draw_can(screen)
        else:
            stage.draw_can(screen)
            trash.draw(screen, stage)

        if trash.state != "FLYING" and hand_left_frames:
            anim_index += anim_speed
            if anim_index >= len(hand_left_frames):
                anim_index = 0.0
            idx = int(anim_index)
            gap = trash.base_radius - 10
            left_x = int(trash.x - gap - HAND_W)
            right_x = int(trash.x + gap)
            hand_y = int(trash.y - HAND_H // 2)
            screen.blit(hand_left_frames[idx], (left_x, hand_y))
            screen.blit(hand_right_frames[idx], (right_x, hand_y))

        gauge_w, gauge_h = 260, 18
        gx, gy = WIDTH // 2 - gauge_w // 2, 555
        pygame.draw.rect(screen, (50, 50, 50), (gx, gy, gauge_w, gauge_h))
        pygame.draw.rect(screen, (255, 255, 255), (gx, gy, gauge_w, gauge_h), 2)
        cursor_x = int(WIDTH // 2 + dir_val * (gauge_w // 2 - 6))
        pygame.draw.rect(screen, (255, 80, 80), (cursor_x - 5, gy - 4, 10, gauge_h + 8))

        px, py = 680, 360
        border = 12
        inner_x = px + border
        inner_y = py + border
        inner_w = POWER_W - border * 2
        inner_h = POWER_H - border * 2

        pygame.draw.rect(screen, (50, 50, 50), (inner_x, inner_y, inner_w, inner_h))
        fill_h = int(inner_h * pow_val)
        bar_color = (80, 220, 100) if pow_val < 0.5 else ((240, 200, 50) if pow_val < 0.8 else (255, 70, 70))
        pygame.draw.rect(screen, bar_color, (inner_x, inner_y + inner_h - fill_h, inner_w, fill_h))
        screen.blit(power_frame, (px, py))

        pow_label = font.render("威力", True, (30, 30, 30))
        screen.blit(pow_label, (px + 22, py - 32))

        dist_m = round(stage.wall_z * 3.0, 1)
        time_color = (220, 40, 40) if remaining <= 10.0 else (20, 20, 20)
        score_surf = font.render(f"スコア: {score}   壁まで: 約 {dist_m}m", True, (20, 20, 20))
        time_surf = font_b.render(f"残り {remaining:04.1f} 秒", True, time_color)
        msg_surf = font.render(message, True, (20, 40, 120))
        screen.blit(score_surf, (20, 15))
        screen.blit(time_surf, (WIDTH - time_surf.get_width() - 20, 12))
        screen.blit(msg_surf, (20, 48))

    elif game_state == "RESULT":
        stage.draw_room(screen)
        stage.draw_can(screen)

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 195))
        screen.blit(overlay, (0, 0))

        title = font_title.render("タイムアップ！", True, (190, 50, 50))
        screen.blit(title, (50, 85))

        clean_name = player_name.strip() if player_name.strip() else "NO NAME"
        name_surf = font.render(f"{clean_name} の結果", True, (40, 40, 60))
        score_surf = font_title.render(f"{score} 点", True, (20, 60, 150))
        screen.blit(name_surf, (55, 175))
        screen.blit(score_surf, (55, 215))

        if last_rank is not None:
            rank_line1 = font_b.render("TOP10 ランクイン！", True, (210, 120, 10))
            rank_line2 = font_b.render(f"第 {last_rank} 位！", True, (210, 120, 10))
            screen.blit(rank_line1, (55, 295))
            screen.blit(rank_line2, (55, 332))
        else:
            rank_surf = font.render("惜しい！TOP10圏外", True, (90, 90, 90))
            screen.blit(rank_surf, (55, 310))

        draw_button(screen, retry_btn, "もう一回！", (50, 150, 80), (70, 180, 100), mouse_pos)
        draw_button(screen, home_btn, "ホームへ戻る", (80, 95, 120), (105, 120, 150), mouse_pos)

        draw_ranking_panel(screen, ranking, ranking_rect)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
