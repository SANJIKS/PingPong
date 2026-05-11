import math
import random
import sys
import pygame

WIDTH, HEIGHT = 800, 600
FPS = 60
WINNING_SCORE = 10

PADDLE_W, PADDLE_H = 12, 80
PADDLE_SPEED = 5
BALL_SIZE = 12
BALL_START_SPEED = 4
BALL_ACCEL = 0.35

BLACK  = (0,   0,   0)
WHITE  = (255, 255, 255)
GRAY   = (40,  40,  40)
DIM    = (150, 150, 150)

class Paddle:

    def __init__(self, x: int, up_key: int, down_key: int) -> None:
        self.rect = pygame.Rect(x, HEIGHT // 2 - PADDLE_H // 2, PADDLE_W, PADDLE_H)
        self.up_key = up_key
        self.down_key = down_key

    def update(self, keys) -> None:
        if keys[self.up_key]:
            self.rect.y = max(0, self.rect.y - PADDLE_SPEED)
        if keys[self.down_key]:
            self.rect.y = min(HEIGHT - PADDLE_H, self.rect.y + PADDLE_SPEED)

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=4)


class Ball:

    def __init__(self) -> None:
        self.rect = pygame.Rect(0, 0, BALL_SIZE, BALL_SIZE)
        self.vx = self.vy = 0.0
        self.speed = BALL_START_SPEED
        self.reset()

    def reset(self) -> None:
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        self.speed = BALL_START_SPEED
        angle = random.uniform(30, 60) * random.choice([-1, 1])
        rad = math.radians(angle)
        self.vx = random.choice([-1, 1]) * self.speed * math.cos(rad)
        self.vy = self.speed * math.sin(rad)

    def update(self) -> None:
        self.rect.x += int(self.vx)
        self.rect.y += int(self.vy)
        if self.rect.top <= 0:
            self.rect.top = 0
            self.vy = abs(self.vy)
        if self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.vy = -abs(self.vy)

    def bounce_off(self, paddle: Paddle) -> None:
        """Отскок от ракетки с небольшим ускорением."""
        self.vx = -self.vx
        if self.vx > 0:
            self.rect.left = paddle.rect.right
        else:
            self.rect.right = paddle.rect.left
        self.speed += BALL_ACCEL
        total = math.hypot(self.vx, self.vy) or 1
        factor = self.speed / total
        self.vx *= factor
        self.vy *= factor

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=3)


class Game:
    def __init__(self) -> None:
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Pong  |  P1: W/S   P2: ↑/↓")
        self.clock = pygame.time.Clock()
        self.font_big   = pygame.font.SysFont("monospace", 52, bold=True)
        self.font_mid   = pygame.font.SysFont("monospace", 30)
        self.font_small = pygame.font.SysFont("monospace", 20)

        self.left  = Paddle(20, pygame.K_w, pygame.K_s)
        self.right = Paddle(WIDTH - 20 - PADDLE_W, pygame.K_UP, pygame.K_DOWN)
        self.ball  = Ball()
        self.score = [0, 0]
        self.state = "start"
        self.winner = ""


    def run(self) -> None:
        while True:
            self._events()
            if self.state == "playing":
                self._update()
            self._draw()
            self.clock.tick(FPS)

    def _events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if event.key == pygame.K_SPACE:
                    if self.state in ("start", "game_over"):
                        self._new_game()

    def _new_game(self) -> None:
        self.score = [0, 0]
        self.ball.reset()
        self.state = "playing"

    def _update(self) -> None:
        keys = pygame.key.get_pressed()
        self.left.update(keys)
        self.right.update(keys)
        self.ball.update()

        if self.ball.rect.colliderect(self.left.rect) and self.ball.vx < 0:
            self.ball.bounce_off(self.left)
        if self.ball.rect.colliderect(self.right.rect) and self.ball.vx > 0:
            self.ball.bounce_off(self.right)

        if self.ball.rect.right < 0:
            self.score[1] += 1
            self._after_goal()
        elif self.ball.rect.left > WIDTH:
            self.score[0] += 1
            self._after_goal()

    def _after_goal(self) -> None:
        if max(self.score) >= WINNING_SCORE:
            self.winner = "Player 1" if self.score[0] > self.score[1] else "Player 2"
            self.state = "game_over"
        else:
            self.ball.reset()


    def _draw(self) -> None:
        self.screen.fill(BLACK)

        if self.state == "start":
            self._draw_centered([
                (self.font_big,   "PONG",                WHITE),
                (self.font_mid,   "Press SPACE to start", DIM),
                (self.font_small, "P1: W / S       P2: ↑ / ↓", DIM),
            ])

        else:
            self._draw_field()
            self.left.draw(self.screen)
            self.right.draw(self.screen)
            self.ball.draw(self.screen)
            self._draw_score()

            if self.state == "game_over":
                self._draw_overlay()
                self._draw_centered([
                    (self.font_big,   f"{self.winner} wins!", WHITE),
                    (self.font_mid,   "SPACE — new game   ESC — quit", DIM),
                ])

        pygame.display.flip()

    def _draw_field(self) -> None:
        x = WIDTH // 2 - 1
        y = 0
        while y < HEIGHT:
            pygame.draw.rect(self.screen, GRAY, (x, y, 2, 14))
            y += 24

    def _draw_score(self) -> None:
        for score, x in zip(self.score, (WIDTH // 4, 3 * WIDTH // 4)):
            surf = self.font_big.render(str(score), True, WHITE)
            self.screen.blit(surf, (x - surf.get_width() // 2, 16))

    def _draw_overlay(self) -> None:
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 160))
        self.screen.blit(ov, (0, 0))

    def _draw_centered(self, items: list) -> None:
        total_h = sum(f.get_height() + 10 for f, _, _ in items)
        y = HEIGHT // 2 - total_h // 2
        for font, text, color in items:
            surf = font.render(text, True, color)
            self.screen.blit(surf, (WIDTH // 2 - surf.get_width() // 2, y))
            y += surf.get_height() + 14


if __name__ == "__main__":
    pygame.init()
    Game().run()
