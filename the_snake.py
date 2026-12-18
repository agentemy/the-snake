"""Игра с перемещением по клеткам и сбором яблок."""

from random import choice

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20
CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
screen = None
clock = None


class GameObject:
    """Объект на игровом поле."""

    def __init__(self, position=CENTER, body_color=None):
        """Задать положение и цвет объекта."""
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Отрисовать объект."""

    def draw_cell(self, position):
        """Отрисовать клетку с рамкой."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко, которое появляется на свободной клетке."""

    def __init__(self):
        """Создать яблоко на случайной клетке."""
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position()

    def randomize_position(self, occupied=()):
        """Выбрать свободную клетку или отметить заполнение поля."""
        occupied = set(occupied)
        free_cells = [
            (x, y)
            for y in range(0, SCREEN_HEIGHT, GRID_SIZE)
            for x in range(0, SCREEN_WIDTH, GRID_SIZE)
            if (x, y) not in occupied
        ]
        self.position = choice(free_cells) if free_cells else None

    def draw(self):
        """Отрисовать яблоко, если оно есть на поле."""
        if self.position is not None:
            self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка с головой в начале списка сегментов."""

    def __init__(self):
        """Создать змейку в центре поля."""
        super().__init__(body_color=SNAKE_COLOR)
        self.reset()

    def reset(self):
        """Восстановить начальное положение."""
        self.position = CENTER
        self.positions = [CENTER]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Вернуть координаты головы."""
        return self.positions[0]

    def update_direction(self):
        """Применить допустимое направление перед шагом."""
        if self.next_direction is not None:
            dx, dy = self.direction
            if self.next_direction != (-dx, -dy):
                self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Сместить голову и удалить лишний хвостовой сегмент."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        self.position = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, self.position)
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Отрисовать все сегменты."""
        for position in self.positions:
            self.draw_cell(position)


def handle_keys(game_object):
    """Обработать выход и первый допустимый поворот текущего кадра."""
    directions = {
        pygame.K_UP: UP, pygame.K_DOWN: DOWN,
        pygame.K_LEFT: LEFT, pygame.K_RIGHT: RIGHT,
    }
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type != pygame.KEYDOWN:
            continue
        if event.key == pygame.K_ESCAPE:
            return False
        direction = directions.get(event.key)
        dx, dy = game_object.direction
        if (
            game_object.next_direction is None
            and direction not in (None, game_object.direction, (-dx, -dy))
        ):
            game_object.next_direction = direction
    return True


def step(snake, apple):
    """Выполнить один шаг, обработать рост и столкновение."""
    snake.update_direction()
    snake.move()
    head = snake.get_head_position()
    if head in snake.positions[1:]:
        snake.reset()
        apple.randomize_position(snake.positions)
    elif head == apple.position:
        snake.length += 1
        if snake.last is not None:
            snake.positions.append(snake.last)
            snake.last = None
        apple.randomize_position(snake.positions)


def main():
    """Запустить игру."""
    global screen, clock
    pygame.init()
    try:
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
        pygame.display.set_caption('Змейка')
        clock = pygame.time.Clock()
        snake, apple = Snake(), Apple()
        apple.randomize_position(snake.positions)
        while handle_keys(snake):
            if apple.position is not None:
                step(snake, apple)
            screen.fill(BOARD_BACKGROUND_COLOR)
            apple.draw()
            snake.draw()
            pygame.display.flip()
            clock.tick(SPEED)
    finally:
        pygame.quit()


if __name__ == '__main__':
    main()
