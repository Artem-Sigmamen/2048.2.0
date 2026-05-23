import pygame
import random
import sys
import math
import numpy as np
import os

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1)

WIDTH, HEIGHT = 550, 720
FONT_NAME = "Arial"
SAVE_FILE = "score.txt"

STATE_MAIN_MENU = "main_menu"
STATE_LEVEL_SELECT = "level_select"
STATE_GAMEPLAY = "gameplay"
game_state = STATE_MAIN_MENU

GRID_SIZE = 5
CELL_SIZE = 90
PADDING = 12

COLORS = {
    'bg': (20, 24, 33),
    'grid': (11, 14, 20),
    0: (32, 38, 51),
    2: (0, 229, 255),
    4: (0, 184, 212),
    8: (0, 230, 118),
    16: (118, 255, 3),
    32: (255, 214, 0),
    64: (255, 145, 0),
    128: (255, 61, 0),
    256: (245, 0, 87),
    512: (213, 0, 249),
    1024: (101, 31, 255),
    2048: (41, 121, 255),
    'text_dark': (11, 14, 20),
    'text_light': (255, 255, 255),
    'neon_glow': (0, 229, 255),
    'btn_bg': (38, 45, 61),
    'btn_text': (0, 229, 255)
}

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2048: Neon Multi-Mode")

score = 0
high_scores = {}
max_tiles = {}

last_added_tile = None
spawn_animation_step = 0

def load_high_scores():
    global high_scores, max_tiles
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line: continue
                    parts = line.split(",")
                    g_size = parts[0]
                    h_score = int(parts[1])
                    m_tile = int(parts[2]) if len(parts) > 2 else 0
                    high_scores[g_size] = h_score
                    max_tiles[g_size] = m_tile
        except:
            pass

def save_high_scores():
    try:
        with open(SAVE_FILE, "w") as f:
            for g_size in high_scores:
                h_score = high_scores[g_size]
                m_tile = max_tiles.get(g_size, 0)
                f.write(f"{g_size},{h_score},{m_tile}\n")
    except:
        pass

def update_max_tile(board):
    g_size_str = str(GRID_SIZE)
    current_max = max_tiles.get(g_size_str, 0)
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if board[r][c] > current_max:
                current_max = board[r][c]
    max_tiles[g_size_str] = current_max
    save_high_scores()

def get_current_high_score():
    return high_scores.get(str(GRID_SIZE), 0)

def get_current_max_tile():
    return max_tiles.get(str(GRID_SIZE), 0)

def set_current_high_score(val):
    high_scores[str(GRID_SIZE)] = val

def adjust_grid_dimensions():
    global CELL_SIZE, PADDING
    available_width = WIDTH - 24
    PADDING = max(4, 14 - GRID_SIZE)
    total_padding_width = (GRID_SIZE + 1) * PADDING
    CELL_SIZE = (available_width - total_padding_width) // GRID_SIZE

def generate_soft_sound(sound_type="move"):
    sample_rate = 22050
    if sound_type == "move":
        duration = 0.06
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        wave = 2 * np.abs(2 * (t * 110 - np.floor(t * 110 + 0.5))) - 1
        envelope = np.exp(-15 * t)
        wave = wave * envelope
    elif sound_type == "merge":
        duration = 0.12
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        freqs = np.linspace(150, 220, len(t))
        wave = np.sin(2 * np.pi * freqs * t)
        envelope = np.exp(-8 * t)
        wave = wave * envelope
    elif sound_type == "game_over":
        duration = 0.5
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        freqs = np.linspace(120, 60, len(t))
        wave = np.sin(2 * np.pi * freqs * t)
        envelope = np.exp(-4 * t)
        wave = wave * envelope
    wave = wave * 0.4
    audio_buffer = (wave * 16383).astype(np.int16)
    return pygame.mixer.Sound(buffer=audio_buffer)

SOUND_MOVE = generate_soft_sound("move")
SOUND_MERGE = generate_soft_sound("merge")
SOUND_GAMEOVER = generate_soft_sound("game_over")

def init_board():
    global last_added_tile, spawn_animation_step
    board = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
    add_new_tile(board, animate=False)
    add_new_tile(board, animate=True)
    return board

def add_new_tile(board, animate=True):
    global last_added_tile, spawn_animation_step
    empty_cells = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE) if board[r][c] == 0]
    if empty_cells:
        r, c = random.choice(empty_cells)
        board[r][c] = 2 if random.random() < 0.9 else 4
        if animate:
            last_added_tile = (r, c)
            spawn_animation_step = 0

def draw_main_menu():
    screen.fill(COLORS['grid'])
    font_title = pygame.font.SysFont(FONT_NAME, 75, bold=True)
    title_surface = font_title.render("2048", True, COLORS[2])
    title_rect = title_surface.get_rect(center=(WIDTH / 2, HEIGHT / 3 - 30))
    screen.blit(title_surface, title_rect)
    font_subtitle = pygame.font.SysFont(FONT_NAME, 22, bold=False)
    sub_surface = font_subtitle.render("NEON MULTI-MODE", True, COLORS['text_light'])
    sub_rect = sub_surface.get_rect(center=(WIDTH / 2, HEIGHT / 3 + 30))
    screen.blit(sub_surface, sub_rect)
    start_btn = pygame.Rect(WIDTH / 2 - 110, HEIGHT / 2 + 20, 220, 65)
    pygame.draw.rect(screen, COLORS[2], start_btn, border_radius=12, width=3)
    font_btn = pygame.font.SysFont(FONT_NAME, 32, bold=True)
    btn_text = font_btn.render("START", True, COLORS[2])
    btn_rect = btn_text.get_rect(center=start_btn.center)
    screen.blit(btn_text, btn_rect)
    pygame.display.flip()
    return start_btn

def draw_level_select():
    screen.fill(COLORS['grid'])
    font_title = pygame.font.SysFont(FONT_NAME, 40, bold=True)
    title_surface = font_title.render("SELECT MODE", True, COLORS['text_light'])
    title_rect = title_surface.get_rect(center=(WIDTH / 2, 80))
    screen.blit(title_surface, title_rect)
    modes = [3, 4, 5, 6, 7, 8, 9]
    mode_buttons = {}
    button_w, button_h = 130, 60
    start_y = 160
    for i, mode in enumerate(modes):
        row = i // 2
        col = i % 2
        if i == len(modes) - 1:
            x = WIDTH / 2 - button_w / 2
        else:
            x = WIDTH / 2 - button_w - 20 if col == 0 else WIDTH / 2 + 20
        y = start_y + row * (button_h + 20)
        btn_rect = pygame.Rect(x, y, button_w, button_h)
        pygame.draw.rect(screen, COLORS['btn_bg'], btn_rect, border_radius=8)
        h_score = high_scores.get(str(mode), 0)
        font_mode = pygame.font.SysFont(FONT_NAME, 24, bold=True)
        text_mode = font_mode.render(f"{mode} x {mode}", True, COLORS['btn_text'])
        text_rect = text_mode.get_rect(center=(btn_rect.centerx, btn_rect.centery - 8 if h_score > 0 else btn_rect.centery))
        screen.blit(text_mode, text_rect)
        if h_score > 0:
            font_mini = pygame.font.SysFont(FONT_NAME, 12)
            text_mini = font_mini.render(f"HI: {h_score}", True, (130, 140, 160))
            mini_rect = text_mini.get_rect(center=(btn_rect.centerx, btn_rect.centery + 14))
            screen.blit(text_mini, mini_rect)
        mode_buttons[mode] = btn_rect
    back_btn = pygame.Rect(WIDTH / 2 - 80, HEIGHT - 100, 160, 45)
    pygame.draw.rect(screen, (100, 40, 50), back_btn, border_radius=8, width=2)
    font_back = pygame.font.SysFont(FONT_NAME, 20, bold=True)
    text_back = font_back.render("BACK", True, (255, 100, 100))
    back_rect = text_back.get_rect(center=back_btn.center)
    screen.blit(text_back, back_rect)
    pygame.display.flip()
    return mode_buttons, back_btn

def draw_interface(board, score):
    global spawn_animation_step, last_added_tile
    screen.fill(COLORS['grid'])
    menu_btn_rect = pygame.Rect(PADDING * 2, 18, 90, 42)
    pygame.draw.rect(screen, COLORS['btn_bg'], menu_btn_rect, border_radius=6)
    font_menu_btn = pygame.font.SysFont(FONT_NAME, 16, bold=True)
    menu_btn_text = font_menu_btn.render("MENU", True, COLORS['btn_text'])
    menu_rect = menu_btn_text.get_rect(center=menu_btn_rect.center)
    screen.blit(menu_btn_text, menu_rect)
    font_mode_ind = pygame.font.SysFont(FONT_NAME, 18, bold=True)
    mode_ind_text = font_mode_ind.render(f"MODE: {GRID_SIZE}x{GRID_SIZE}", True, COLORS[2])
    screen.blit(mode_ind_text, (125, 15))
    font_score = pygame.font.SysFont(FONT_NAME, 22, bold=True)
    score_text = font_score.render(f"SCORE: {score}", True, COLORS['text_light'])
    screen.blit(score_text, (125, 38))
    font_best = pygame.font.SysFont(FONT_NAME, 14, bold=True)
    best_text = font_best.render(f"BEST: {get_current_high_score()} (MAX: {get_current_max_tile()})", True, (130, 140, 160))
    screen.blit(best_text, (125, 62))
    reset_btn_rect = pygame.Rect(WIDTH - 122, 18, 110, 42)
    pygame.draw.rect(screen, COLORS['btn_bg'], reset_btn_rect, border_radius=6)
    pygame.draw.rect(screen, COLORS['btn_text'], reset_btn_rect, width=1, border_radius=6)
    font_reset = pygame.font.SysFont(FONT_NAME, 16, bold=True)
    reset_text = font_reset.render("RESET", True, COLORS['btn_text'])
    reset_rect = reset_text.get_rect(center=reset_btn_rect.center)
    screen.blit(reset_text, reset_rect)
    board_width = GRID_SIZE * CELL_SIZE + (GRID_SIZE + 1) * PADDING
    board_start_x = (WIDTH - board_width) // 2
    pygame.draw.rect(screen, COLORS['bg'], (board_start_x, 90, board_width, board_width), border_radius=12)
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            val = board[r][c]
            cell_x = board_start_x + PADDING + c * (CELL_SIZE + PADDING)
            cell_y = 90 + PADDING + r * (CELL_SIZE + PADDING)
            current_cell_size = CELL_SIZE
            current_x = cell_x
            current_y = cell_y
            if val != 0 and last_added_tile == (r, c) and spawn_animation_step < 10:
                scale = 0.2 + 0.8 * (spawn_animation_step / 10.0)
                current_cell_size = int(CELL_SIZE * scale)
                current_x = cell_x + (CELL_SIZE - current_cell_size) // 2
                current_y = cell_y + (CELL_SIZE - current_cell_size) // 2
            tile_color = COLORS.get(val, (40, 30, 50))
            pygame.draw.rect(screen, tile_color, (current_x, current_y, current_cell_size, current_cell_size), border_radius=6)
            if val != 0:
                pygame.draw.rect(screen, COLORS['text_light'], (current_x, current_y, current_cell_size, current_cell_size), width=1, border_radius=6)
                base_font_size = int(CELL_SIZE * 0.4) if val < 100 else (int(CELL_SIZE * 0.32) if val < 1000 else int(CELL_SIZE * 0.25))
                if last_added_tile == (r, c) and spawn_animation_step < 10:
                    base_font_size = max(8, int(base_font_size * scale))
                font_tile = pygame.font.SysFont(FONT_NAME, base_font_size, bold=True)
                text_color = COLORS['text_dark'] if val in [2, 4, 32] else COLORS['text_light']
                text_surface = font_tile.render(str(val), True, text_color)
                text_rect = text_surface.get_rect(center=(current_x + current_cell_size / 2, current_y + current_cell_size / 2))
                screen.blit(text_surface, text_rect)
    if spawn_animation_step < 10:
        spawn_animation_step += 1
    return reset_btn_rect, menu_btn_rect

def compress(board):
    new_board = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
    changed = False
    for r in range(GRID_SIZE):
        pos = 0
        for c in range(GRID_SIZE):
            if board[r][c] != 0:
                new_board[r][pos] = board[r][c]
                if pos != c:
                    changed = True
                pos += 1
    return new_board, changed

def merge(board):
    global score
    changed = False
    merged_in_this_turn = False
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE - 1):
            if board[r][c] != 0 and board[r][c] == board[r][c + 1]:
                board[r][c] *= 2
                score += board[r][c]
                if score > get_current_high_score():
                    set_current_high_score(score)
                board[r][c + 1] = 0
                changed = True
                merged_in_this_turn = True
    return board, changed, merged_in_this_turn

def reverse(board):
    return [row[::-1] for row in board]

def transpose(board):
    return [list(row) for row in zip(*board)]

def move_left(board):
    b1, moved1 = compress(board)
    b2, merged, is_merged = merge(b1)
    b3, moved2 = compress(b2)
    return b3, (moved1 or merged or moved2), is_merged

def move_right(board):
    res_board, moved, is_merged = move_left(reverse(board))
    return reverse(res_board), moved, is_merged

def move_up(board):
    res_board, moved, is_merged = move_left(transpose(board))
    return transpose(res_board), moved, is_merged

def move_down(board):
    res_board, moved, is_merged = move_right(transpose(board))
    return transpose(res_board), moved, is_merged

def can_move(board):
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            if board[r][c] == 0:
                return True
            if c < GRID_SIZE - 1 and board[r][c] == board[r][c + 1]:
                return True
            if r < GRID_SIZE - 1 and board[r][c] == board[r + 1][c]:
                return True
    return False

def main():
    global score, last_added_tile, game_state, GRID_SIZE
    clock = pygame.time.Clock()
    load_high_scores()
    game_over = False
    board = None
    start_btn_rect = pygame.Rect(0,0,0,0)
    mode_buttons = {}
    back_btn_rect = pygame.Rect(0,0,0,0)

    while True:
        if game_state == STATE_MAIN_MENU:
            start_btn_rect = draw_main_menu()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_high_scores()
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if start_btn_rect.collidepoint(event.pos):
                        game_state = STATE_LEVEL_SELECT

        elif game_state == STATE_LEVEL_SELECT:
            mode_buttons, back_btn_rect = draw_level_select()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_high_scores()
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if back_btn_rect.collidepoint(event.pos):
                        game_state = STATE_MAIN_MENU
                        break
                    for mode, rect in mode_buttons.items():
                        if rect.collidepoint(event.pos):
                            GRID_SIZE = mode
                            adjust_grid_dimensions()
                            score = 0
                            board = init_board()
                            update_max_tile(board)
                            game_over = False
                            game_state = STATE_GAMEPLAY
                            break

        elif game_state == STATE_GAMEPLAY:
            reset_btn_rect, menu_btn_rect = draw_interface(board, score)
            if game_over:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((11, 14, 20, 200))
                screen.blit(overlay, (0, 0))
                font_over = pygame.font.SysFont(FONT_NAME, 45, bold=True)
                text = font_over.render("GAME OVER", True, COLORS[128])
                text_rect = text.get_rect(center=(WIDTH / 2, HEIGHT / 2 - 20))
                screen.blit(text, text_rect)
                font_restart = pygame.font.SysFont(FONT_NAME, 20)
                text_res = font_restart.render("Нажми Пробел, чтобы выйти в меню", True, COLORS['text_light'])
                res_rect = text_res.get_rect(center=(WIDTH / 2, HEIGHT / 2 + 30))
                screen.blit(text_res, res_rect)
            pygame.display.flip()
            clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_high_scores()
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if reset_btn_rect.collidepoint(event.pos):
                        score = 0
                        board = init_board()
                        update_max_tile(board)
                        game_over = False
                    elif menu_btn_rect.collidepoint(event.pos):
                        save_high_scores()
                        game_state = STATE_LEVEL_SELECT
                if event.type == pygame.KEYDOWN:
                    if game_over and event.key == pygame.K_SPACE:
                        game_state = STATE_LEVEL_SELECT
                        game_over = False
                        break
                    if not game_over:
                        moved = False
                        is_merged = False
                        if event.key == pygame.K_LEFT:
                            board, moved, is_merged = move_left(board)
                        elif event.key == pygame.K_RIGHT:
                            board, moved, is_merged = move_right(board)
                        elif event.key == pygame.K_UP:
                            board, moved, is_merged = move_up(board)
                        elif event.key == pygame.K_DOWN:
                            board, moved, is_merged = move_down(board)
                        if moved:
                            if is_merged:
                                SOUND_MERGE.play()
                            else:
                                SOUND_MOVE.play()
                            add_new_tile(board, animate=True)
                            update_max_tile(board)
                            if not can_move(board):
                                game_over = True
                                SOUND_GAMEOVER.play()

if __name__ == "__main__":
    main()