import pygame
import random
import os
import time
import cv2
import numpy as np

# --- 1. Sabitler ve Ayarlar ---

# Ekran Boyutları
S_WIDTH = 500
S_HEIGHT = 800

# Oyun Hızı (FPS)
FPS = 15

# Renkler
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED_SQUARE = (255, 0, 0)   # Kuş
GREEN_PIPE = (0, 150, 0)   # Boru
BROWN_BASE = (139, 69, 19) # Zemin
YELLOW_TEXT = (255, 255, 0) # Menü metni için

# Kuş ve Zemin Boyutları
SQUARE_SIZE = 40 
BASE_HEIGHT = 70 
PIPE_WIDTH = 60 

# Zıplama Limiti Ayarları
MAX_JUMPS = 2                 
JUMP_RECHARGE_TIME = 1000    

# Pygame Font Ayarı
pygame.font.init()
SCORE_FONT = pygame.font.SysFont("comicsans", 50)
MENU_FONT = pygame.font.SysFont("comicsans", 70)
INSTRUCTION_FONT = pygame.font.SysFont("comicsans", 30)

# --- Kamera Kontrol Ayarları ---
JUMP_THRESHOLD_Y = 250  
JUMP_DEBOUNCE_MS = 300  
last_jump_time = 0      
CAP_WIDTH, CAP_HEIGHT = 640, 480 

# Kırmızı renk aralığı (HSV)
lower_color = np.array([0, 100, 100])
upper_color = np.array([10, 255, 255])


# --- 2. Kuş Sınıfı (Bird Class) ---

class Bird:
    MAX_ROTATION = 25
    ROT_VEL = 20
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tilt = 0
        self.tick_count = 0
        self.vel = 0
        self.height = self.y
        self.score = 0
        self.surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE))
        self.surface.fill(RED_SQUARE)
        self.w = SQUARE_SIZE
        self.h = SQUARE_SIZE
        
        self.jumps_left = MAX_JUMPS
        self.last_recharge = pygame.time.get_ticks()

    def jump(self):
        if self.jumps_left > 0:
            self.vel = -10.5
            self.tick_count = 0
            self.height = self.y
            self.jumps_left -= 1 
            return True
        return False 

    def move(self):
        self.tick_count += 1
        # Yer çekimi faktörü 1.2 (%20 azaltılmış zorluk)
        displacement = self.vel * self.tick_count + 1.2 * self.tick_count**2

        if displacement >= 16:
            displacement = 16
        if displacement < 0:
            displacement -= 2

        self.y += displacement

        if displacement < 0 or self.y < self.height + 50:
            if self.tilt < self.MAX_ROTATION:
                self.tilt = self.MAX_ROTATION
        else:
            if self.tilt > -90:
                self.tilt -= self.ROT_VEL

    def recharge_jumps(self):
        now = pygame.time.get_ticks()
        if now - self.last_recharge > JUMP_RECHARGE_TIME:
            self.jumps_left = MAX_JUMPS
            self.last_recharge = now

    def draw(self, win):
        win.blit(self.surface, (self.x, self.y)) 
        
    def get_mask(self):
        return pygame.mask.from_surface(self.surface)

# --- 3. Boru Sınıfı (Pipe Class) ---
class Pipe:
    GAP = 250  # Boru aralığı (%25 arttırılmış zorluk)
    VEL = 5
    PIPE_WIDTH = 60

    def __init__(self, x):
        self.x = x
        self.height = 0
        self.top = 0
        self.bottom = 0
        self.passed = False
        self.set_height()

    def set_height(self):
        self.height = random.randrange(50, S_HEIGHT - BASE_HEIGHT - self.GAP - 50)
        self.top = self.height - S_HEIGHT 
        self.bottom = self.height + self.GAP

    def move(self):
        self.x -= self.VEL

    def draw(self, win):
        pygame.draw.rect(win, GREEN_PIPE, (self.x, self.top, self.PIPE_WIDTH, S_HEIGHT))
        pygame.draw.rect(win, GREEN_PIPE, (self.x, self.bottom, self.PIPE_WIDTH, S_HEIGHT))

    def collide(self, bird):
        bird_rect = pygame.Rect(bird.x, bird.y, bird.w, bird.h)
        top_pipe_rect = pygame.Rect(self.x, self.top, self.PIPE_WIDTH, S_HEIGHT)
        bottom_pipe_rect = pygame.Rect(self.x, self.bottom, self.PIPE_WIDTH, S_HEIGHT)

        if bird_rect.colliderect(top_pipe_rect) or bird_rect.colliderect(bottom_pipe_rect):
            return True
        return False

# --- 4. Zemin Sınıfı (Base Class) ---

class Base:
    VEL = 5
    
    def __init__(self, y):
        self.y = y
        self.x1 = 0

    def move(self):
        self.x1 -= self.VEL
        if self.x1 <= -S_WIDTH: 
            self.x1 = 0 

    def draw(self, win):
        pygame.draw.rect(win, BROWN_BASE, (self.x1, self.y, S_WIDTH, BASE_HEIGHT))
        pygame.draw.rect(win, BROWN_BASE, (self.x1 + S_WIDTH, self.y, S_WIDTH, BASE_HEIGHT))

# --- 5. Kamera Kontrol Fonksiyonu ---

def detect_hand_movement(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    mask = cv2.inRange(hsv, lower_color, upper_color)
    mask = cv2.erode(mask, None, iterations=2)
    mask = cv2.dilate(mask, None, iterations=2)

    contours = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[-2]
    
    center_y = None
    if len(contours) > 0:
        c = max(contours, key=cv2.contourArea)
        ((x, y), radius) = cv2.minEnclosingCircle(c)
        
        if radius > 10:
            M = cv2.moments(c)
            if M["m00"] != 0:
                center_y = int(M["m01"] / M["m00"])
                
                cv2.circle(frame, (int(x), int(y)), int(radius), (0, 255, 255), 2)
                cv2.putText(frame, f"Y: {center_y}", (int(x) + 10, int(y)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
    
    return center_y, frame

# --- 6. Çizim ve Arayüz Fonksiyonları ---

def draw_window(win, bird, pipes, base, score, camera_frame=None):
    win.fill(BLACK)
    
    if camera_frame is not None:
        camera_frame_rgb = cv2.cvtColor(camera_frame, cv2.COLOR_BGR2RGB)
        camera_surface = pygame.surfarray.make_surface(np.rot90(camera_frame_rgb))
        camera_surface = pygame.transform.flip(camera_surface, True, False)
        camera_surface = pygame.transform.scale(camera_surface, (CAP_WIDTH // 3, CAP_HEIGHT // 3))
        win.blit(camera_surface, (S_WIDTH - (CAP_WIDTH // 3) - 10, S_HEIGHT - (CAP_HEIGHT // 3) - 10 - BASE_HEIGHT)) 

    for pipe in pipes:
        pipe.draw(win)
        
    base.draw(win)
    bird.draw(win)
    
    text = SCORE_FONT.render(f"Skor: {score}", 1, WHITE)
    win.blit(text, (S_WIDTH - 10 - text.get_width(), 10))
    
    jumps_text = INSTRUCTION_FONT.render(f"Hak: {bird.jumps_left}/{MAX_JUMPS}", 1, YELLOW_TEXT)
    win.blit(jumps_text, (10, 10)) 

    pygame.display.update()

def draw_menu(win, text_message, restart_message):
    win.fill(BLACK)
    
    title_text = MENU_FONT.render(text_message, 1, WHITE)
    win.blit(title_text, (S_WIDTH/2 - title_text.get_width()/2, S_HEIGHT/3))
    
    restart_text = INSTRUCTION_FONT.render(restart_message, 1, YELLOW_TEXT)
    win.blit(restart_text, (S_WIDTH/2 - restart_text.get_width()/2, S_HEIGHT/3 + 120))
    
    pygame.display.update()


# --- 7. Ana Oyun Döngüsü ---

def run_game(win, cap):
    global last_jump_time

    bird = Bird(230, 350)
    base = Base(S_HEIGHT - BASE_HEIGHT)
    pipes = [Pipe(600)]
    clock = pygame.time.Clock()
    score = 0
    run = True
    collided = False

    while run:
        clock.tick(FPS)
        
        bird.recharge_jumps()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return score, False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    bird.jump()

        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1) 
        frame = cv2.resize(frame, (CAP_WIDTH, CAP_HEIGHT))

        hand_y, processed_frame = detect_hand_movement(frame)

        current_time = pygame.time.get_ticks()
        
        if hand_y is not None:
            if hand_y < JUMP_THRESHOLD_Y and (current_time - last_jump_time > JUMP_DEBOUNCE_MS):
                if bird.jump():
                    last_jump_time = current_time
                
            cv2.line(processed_frame, (0, JUMP_THRESHOLD_Y), (CAP_WIDTH, JUMP_THRESHOLD_Y), (0, 0, 255), 2)
            cv2.putText(processed_frame, f"Jump Threshold: {JUMP_THRESHOLD_Y}", (10, JUMP_THRESHOLD_Y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

        bird.move()
        base.move()

        add_pipe = False
        rem_pipes = []

        for pipe in pipes:
            if pipe.collide(bird):
                run = False
                collided = True
            
            pipe.move()
            
            if pipe.x + pipe.PIPE_WIDTH < 0:
                rem_pipes.append(pipe)
                
            if not pipe.passed and pipe.x < bird.x - SQUARE_SIZE/2:
                pipe.passed = True
                add_pipe = True
                
        if add_pipe:
            score += 1
            pipes.append(Pipe(600))

        for r in rem_pipes:
            pipes.remove(r)
            
        if bird.y + bird.h >= base.y or bird.y < -50:
            run = False
            collided = True

        draw_window(win, bird, pipes, base, score, processed_frame)
    
    return score, True

def main():
    
    pygame.init()
    
    win = pygame.display.set_mode((S_WIDTH, S_HEIGHT))
    pygame.display.set_caption("Flappy Bird Kamera Kontrollü")
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Kamera açılamadı! Lütfen kamera bağlantınızı kontrol edin.")
        pygame.quit()
        quit()
        
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAP_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAP_HEIGHT)

    running = True
    while running:
        draw_menu(win, "FLAPPY BIRD", "Oyuna Başlamak İçin SPACE'e Basın")
        waiting_for_start = True
        while waiting_for_start:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    waiting_for_start = False
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        waiting_for_start = False

        if not running:
            break

        final_score, continue_game = run_game(win, cap)
        
        if not continue_game:
            running = False

        game_over = True
        while game_over:
            draw_menu(win, "OYUN BITTI", f"Nihai Skor: {final_score} - Yeniden Oyna (SPACE)")
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    game_over = False
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        game_over = False

    cap.release()
    cv2.destroyAllWindows()
    pygame.quit()
    quit()

if __name__ == '__main__':
    main()