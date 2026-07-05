import pygame 
import cv2
import mediapipe as mp
import random
import os

# Initialize
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Stone Paper Scissors Battle")

# Colors
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (20, 20, 60)
LIGHT_BLUE = (50, 50, 120)

# Fonts
menu_font = pygame.font.SysFont("comicsansms", 40, True)
font = pygame.font.SysFont("Arial", 28, True)
title_font = pygame.font.SysFont("comicsansms", 60, True)

# Load Background
bg = pygame.image.load(os.path.join("images", "background.png"))
bg = pygame.transform.scale(bg, (WIDTH, HEIGHT))

# Sounds
win_sound = pygame.mixer.Sound(os.path.join("sounds", "win.wav"))
lose_sound = pygame.mixer.Sound(os.path.join("sounds", "lose.wav"))
draw_sound = pygame.mixer.Sound(os.path.join("sounds", "draw.wav"))
gameover_sound = pygame.mixer.Sound(os.path.join("sounds", "gameover.wav"))
start_sound = pygame.mixer.Sound(os.path.join("sounds", "start.wav"))

# MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Game Variables
player_score = 0
computer_score = 0
round_num = 1
player_gesture = "-"
computer_gesture = "-"
result_text = "Press SPACE to Play"

# Game States
MENU = 0
GAME = 1
END = 2
state = MENU

# Animation
transition = False
transition_x = 0

# Gesture Detection
def detect_gesture(frame):
    gesture = "Unknown"
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers = []

            if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
                fingers.append(1)
            else:
                fingers.append(0)

            tips = [8, 12, 16, 20]
            for tip in tips:
                if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
                    fingers.append(1)
                else:
                    fingers.append(0)

            total = sum(fingers)

            if total == 0:
                gesture = "Stone"
            elif total == 2:
                gesture = "Scissors"
            elif total == 5:
                gesture = "Paper"

    return frame, gesture

# Winner Logic
def decide(p, c):
    if p == c:
        return "Draw"
    elif (p == "Stone" and c == "Scissors") or \
         (p == "Paper" and c == "Stone") or \
         (p == "Scissors" and c == "Paper"):
        return "Win"
    else:
        return "Lose"

running = True

while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if state == GAME and event.key == pygame.K_SPACE:
                while True:
                    ret, frame = cap.read()
                    frame, player_gesture = detect_gesture(frame)
                    cv2.imshow("Webcam", frame)

                    if player_gesture in ["Stone", "Paper", "Scissors"]:
                        break

                computer_gesture = random.choice(["Stone", "Paper", "Scissors"])
                result = decide(player_gesture, computer_gesture)

                if result == "Win":
                    player_score += 1
                    win_sound.play()
                    result_text = "You Win!"
                elif result == "Lose":
                    computer_score += 1
                    lose_sound.play()
                    result_text = "You Lose!"
                else:
                    draw_sound.play()
                    result_text = "Draw!"

                round_num += 1

            elif event.key == pygame.K_ESCAPE:
                state = END

        # Mouse click start button
        if event.type == pygame.MOUSEBUTTONDOWN and state == MENU:
            if start_button.collidepoint(mouse_pos):
                start_sound.play()
                transition = True

    # Webcam preview
    ret, frame = cap.read()
    frame, _ = detect_gesture(frame)
    cv2.imshow("Webcam", frame)

    # ================= MENU SCREEN =================
    if state == MENU:
        screen.blit(bg, (0, 0))

        # Start Button Bottom Center
        start_button = pygame.Rect(WIDTH//2 - 150, HEIGHT - 120, 300, 70)

        if start_button.collidepoint(mouse_pos):
            pygame.draw.rect(screen, (80, 120, 200), start_button, border_radius=20)
        else:
            pygame.draw.rect(screen, (40, 80, 160), start_button, border_radius=20)

        start_text = menu_font.render("START GAME", True, RED)
        screen.blit(start_text, (WIDTH//2 - 110, HEIGHT - 100))

    # ================= GAME SCREEN =================
    elif state == GAME:
        screen.fill(BLUE)

        pygame.draw.rect(screen, LIGHT_BLUE, (50, 120, 900, 80))
        pygame.draw.rect(screen, LIGHT_BLUE, (50, 220, 900, 80))
        pygame.draw.rect(screen, LIGHT_BLUE, (50, 320, 900, 80))
        pygame.draw.rect(screen, LIGHT_BLUE, (50, 420, 900, 80))

        title = font.render("Stone Paper Scissors Battle", True, WHITE)
        screen.blit(title, (350, 30))

        screen.blit(font.render(f"Round: {round_num}", True, YELLOW), (450, 140))
        screen.blit(font.render(f"You: {player_score}", True, GREEN), (200, 140))
        screen.blit(font.render(f"Computer: {computer_score}", True, RED), (700, 140))

        screen.blit(font.render(f"Your Move: {player_gesture}", True, WHITE), (200, 240))
        screen.blit(font.render(f"Computer Move: {computer_gesture}", True, WHITE), (600, 240))

        screen.blit(menu_font.render(result_text, True, YELLOW), (380, 340))

        screen.blit(font.render("Press SPACE to Play", True, WHITE), (380, 440))
        screen.blit(font.render("Press ESC to Exit", True, RED), (400, 470))

    # ================= END SCREEN =================
    elif state == END:
        screen.fill(BLUE)

        final = title_font.render("GAME OVER", True, RED)
        score = menu_font.render(f"You {player_score} - {computer_score}", True, WHITE)

        screen.blit(final, (300, 250))
        screen.blit(score, (350, 350))

        gameover_sound.play()
        pygame.display.update()
        pygame.time.wait(4000)
        running = False

    # ================= TRANSITION ANIMATION =================
    if transition:
        transition_x += 40
        screen.blit(bg, (-transition_x, 0))

        if transition_x >= WIDTH:
            transition = False
            state = GAME
            transition_x = 0

    pygame.display.update()

cap.release()
cv2.destroyAllWindows()
pygame.quit()