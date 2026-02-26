import pygame
import sys
import random

pygame.init()
screen = pygame.display.set_mode((600, 600))
pygame.display.set_caption("贪吃蛇")
clock = pygame.time.Clock()
font = pygame.font.SysFont("SimHei", 30)

GRID_SIZE = 30
GRID_WIDTH = 600 // GRID_SIZE
GRID_HEIGHT = 600 // GRID_SIZE

class Snake:
    def __init__(self):
        self.body = [(10, 10)]
        self.direction = (1, 0)
        self.grow = False

    def update(self):
        head_x, head_y = self.body[0]
        dx, dy = self.direction
        new_head = ((head_x + dx) % GRID_WIDTH, (head_y + dy) % GRID_HEIGHT)

        # 碰撞检测：如果新头部撞到自己的身体，返回False（游戏结束）
        if new_head in self.body:
            return False

        # 更新蛇身：新头部插入到蛇身最前面
        self.body.insert(0, new_head)
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False
        return True

    def draw(self, screen):
        for segment in self.body:
            x, y = segment
            rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
            pygame.draw.rect(screen, (0, 255, 0), rect)

class Food:
    def __init__(self, snake_body):
        # 初始化时生成一个不在蛇身上的随机位置
        self.position = self.random_position(snake_body)

    def random_position(self, snake_body):
        # 循环生成随机位置，直到位置不在蛇身上（避免食物出现在蛇身上）
        while True:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            if (x, y) not in snake_body:
                return (x, y)  # 返回有效的食物位置

    def draw(self, screen):
        # 绘制食物（红色矩形）
        x, y = self.position
        rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
        pygame.draw.rect(screen, (255, 0, 0), rect)

def main():
    snake = Snake()
    food = Food(snake.body)
    score = 0
    game_over = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_UP and snake.direction != (0, 1):
                    snake.direction = (0, -1)
                elif event.key == pygame.K_DOWN and snake.direction != (0, -1):
                    snake.direction = (0, 1)
                elif event.key == pygame.K_LEFT and snake.direction != (1, 0):
                    snake.direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and snake.direction != (-1, 0):
                    snake.direction = (1, 0)

        # 游戏未结束时，更新游戏状态
        if not game_over:
            if not snake.update():
                game_over = True

            if snake.body[0] == food.position:
                score += 10
                snake.grow = True
                food = Food(snake.body)

        # 绘制游戏元素
        screen.fill((0, 0, 0))
        snake.draw(screen)
        food.draw(screen)
        score_text = font.render(f"分数: {score}", True, (255, 255, 255))
        screen.blit(score_text, (10, 10))

        if game_over:
            over_text = font.render("游戏结束！按ESC退出", True, (255, 0, 0))
            screen.blit(over_text, (200, 300))
            if pygame.key.get_pressed()[pygame.K_ESCAPE]:
                pygame.quit()
                sys.exit()

        pygame.display.flip()
        clock.tick(10)


if __name__ == "__main__":
    main()