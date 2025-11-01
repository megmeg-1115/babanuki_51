import pygame
import sys
import os
import random
import time
from collections import defaultdict

WIDTH, HEIGHT = 900, 600
FPS = 60
CARD_W, CARD_H = 70, 100
CARD_GAP = 16

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Babanuki Casino Style")
clock = pygame.time.Clock()

FONT_SMALL = pygame.font.Font(None, 26)
FONT_LARGE = pygame.font.Font(None, 44)

# --------------------------
# カードクラス
# --------------------------
class Card:
    def __init__(self, suit, rank, img):
        self.suit = suit
        self.rank = rank
        self.img = img
    def label(self):
        return f"{self.suit} {self.rank}"

# --------------------------
# カード画像読み込み
# --------------------------
def load_card_images(base_dir):
    suits = ["clubs", "diamonds", "hearts", "spades"]
    ranks = ["2","3","4","5","6","7","8","9","10","J","Q","K","A"]
    deck = []
    for s in suits:
        for r in ranks:
            path = os.path.join(base_dir, f"{s}_{r}.png")
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.smoothscale(img, (CARD_W, CARD_H))
                deck.append(Card(s, r, img))
    back_dark = pygame.image.load(os.path.join(base_dir, "back_dark.png")).convert_alpha()
    back_dark = pygame.transform.smoothscale(back_dark, (CARD_W, CARD_H))
    return deck, back_dark

BASE_DIR = os.path.dirname(__file__)
DECK_ALL, CARD_BACK = load_card_images(BASE_DIR)
DECK = [c for c in DECK_ALL if not (c.suit == "spades" and c.rank == "Q")]

# --------------------------
# 手札配り・ペア削除
# --------------------------
def deal_cards(deck):
    cards = deck[:]
    random.shuffle(cards)
    p, c = [], []
    flag = True
    for card in cards:
        (p if flag else c).append(card)
        flag = not flag
    return p, c

def remove_pairs(hand):
    rank_map = defaultdict(list)
    for card in hand:
        rank_map[card.rank].append(card)
    new_hand = [v[0] for v in rank_map.values() if len(v) % 2 == 1]
    random.shuffle(new_hand)
    return new_hand

# --------------------------
# 明るめフェルト調の背景（ライトなし）
# --------------------------
def draw_felt_background():
    top_color = (35, 130, 70)
    bottom_color = (15, 90, 45)
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(top_color[0]*(1-ratio) + bottom_color[0]*ratio)
        g = int(top_color[1]*(1-ratio) + bottom_color[1]*ratio)
        b = int(top_color[2]*(1-ratio) + bottom_color[2]*ratio)
        pygame.draw.line(screen, (r,g,b), (0,y), (WIDTH,y))

def draw_text_center(text, y, font, color=(255,255,255)):
    if not text: return
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH//2, y))
    screen.blit(surf, rect)

def draw_player_hand(hand, highlight=None):
    start_x = (WIDTH - (CARD_W + CARD_GAP)*len(hand) + CARD_GAP)//2
    y = HEIGHT - CARD_H - 30
    for i, card in enumerate(hand):
        x = start_x + i*(CARD_W + CARD_GAP)
        screen.blit(card.img, (x,y))
        if highlight == i:
            pygame.draw.rect(screen, (255,255,100), (x-3,y-3,CARD_W+6,CARD_H+6), 4, border_radius=6)

def draw_cpu_hand(hand, highlight=None):
    start_x = (WIDTH - (CARD_W + CARD_GAP)*len(hand) + CARD_GAP)//2
    y = 40
    for i in range(len(hand)):
        x = start_x + i*(CARD_W + CARD_GAP)
        screen.blit(CARD_BACK, (x,y))
        if highlight == i:
            pygame.draw.rect(screen, (255,255,0), (x,y,CARD_W,CARD_H), 3)

def get_cpu_card_index_from_pos(hand, pos):
    start_x = (WIDTH - (CARD_W + CARD_GAP)*len(hand) + CARD_GAP)//2
    y = 40
    mx,my = pos
    for i in range(len(hand)):
        rect = pygame.Rect(start_x + i*(CARD_W + CARD_GAP), y, CARD_W, CARD_H)
        if rect.collidepoint(mx,my):
            return i
    return None

def draw_taken_card_preview(card_img):
    w,h = int(CARD_W*1.4), int(CARD_H*1.4)
    big = pygame.transform.smoothscale(card_img, (w,h))
    rect = big.get_rect(center=(WIDTH//2, HEIGHT//2+100))
    pygame.draw.rect(screen, (0,0,0,70), rect.inflate(6,6), border_radius=8)
    screen.blit(big, rect)

def check_winner(p, c):
    if not p and not c: return "draw"
    if not p: return "player"
    if not c: return "cpu"
    return None

# --------------------------
# メインループ
# --------------------------
def main():
    player, cpu = deal_cards(DECK)
    player, cpu = remove_pairs(player), remove_pairs(cpu)
    state = "player_wait"
    winner = None
    msg = ""
    pause_start = 0
    last_img = None
    cpu_target_index = None

    while True:
        clock.tick(FPS)
        mx,my = pygame.mouse.get_pos()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if state == "player_wait" and e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                idx = get_cpu_card_index_from_pos(cpu, (mx,my))
                if idx is not None:
                    take = cpu.pop(idx)
                    player.append(take)
                    player = remove_pairs(player)
                    msg = f"You took {take.label()}"
                    last_img = take.img
                    pause_start = time.time()
                    w = check_winner(player,cpu)
                    if w: winner, state = w, "result"
                    else: state = "player_show"

            if state == "result" and e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                player, cpu = deal_cards(DECK)
                player, cpu = remove_pairs(player), remove_pairs(cpu)
                state, winner, msg, last_img = "player_wait", None, "", None

        now = time.time()

        if state == "player_show" and now - pause_start > 1.0:
            pause_start = time.time()
            state = "cpu_think"

        elif state == "cpu_think" and now - pause_start > random.uniform(1.0, 2.0):
            if player:
                cpu_target_index = random.randrange(len(player))
            pause_start = time.time()
            state = "cpu_glow"

        elif state == "cpu_glow" and now - pause_start > 1.2:
            if player:
                take = player.pop(cpu_target_index)
                cpu.append(take)
                cpu = remove_pairs(cpu)
                msg = f"CPU took {take.label()}"
            w = check_winner(player, cpu)
            if w: winner, state = w, "result"
            else:
                pause_start = time.time()
                cpu_target_index = None
                state = "cpu_show"

        elif state == "cpu_show" and now - pause_start > 1.0:
            msg = ""
            state = "player_wait"

        # ---- 描画 ----
        draw_felt_background()
        cpu_high = get_cpu_card_index_from_pos(cpu, (mx,my)) if state == "player_wait" else None
        draw_cpu_hand(cpu, cpu_high)
        if state == "cpu_glow" and cpu_target_index is not None:
            draw_player_hand(player, cpu_target_index)
        else:
            draw_player_hand(player)
        if state == "player_show" and last_img:
            draw_taken_card_preview(last_img)

        # 中央メッセージ
        if winner:
            txt = "YOU WIN" if winner=="player" else "YOU LOSE" if winner=="cpu" else "DRAW"
            draw_text_center(txt, HEIGHT//2 - 60, FONT_LARGE, (255,240,180))
            draw_text_center("Press R to restart", HEIGHT//2 - 20, FONT_SMALL)
        else:
            if state == "cpu_think":
                draw_text_center("CPU is thinking...", HEIGHT//2 - 40, FONT_SMALL)
            elif state == "cpu_glow":
                draw_text_center("CPU will take this card", HEIGHT//2 - 40, FONT_SMALL)
            elif state == "player_wait":
                draw_text_center("Your turn", HEIGHT//2 - 40, FONT_SMALL)
            else:
                draw_text_center("CPU turn", HEIGHT//2 - 40, FONT_SMALL)
            if msg:
                draw_text_center(msg, HEIGHT//2 - 10, FONT_SMALL, (255,255,200))

        pygame.display.flip()

if __name__ == "__main__":
    main()
