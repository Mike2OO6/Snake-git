import random
import pygame
import math
from .settings import FOOD_TYPES, GRID_SIZE, CELL_SIZE, WHITE, MAX_FOOD_COUNT


class FoodManager:
    def __init__(self, snake):
        self.foods = []
        self.snake = snake
        self.last_spawn_time = 0
        self.spawn_interval = 1000  # 1 segundo
        self.max_food = MAX_FOOD_COUNT

    def update(self):
        current_time = pygame.time.get_ticks()

        # Generar nueva comida periódicamente
        if (len(self.foods) < self.max_food and
                current_time - self.last_spawn_time > self.spawn_interval):
            self.foods.append(self._create_food())
            self.last_spawn_time = current_time

        # Actualizar estado de las comidas
        current_time = pygame.time.get_ticks()
        self.foods = [food for food in self.foods if not food.is_expired()]

    def _create_food(self):
        return Food(self.snake, self)

    def get_collided_food(self, position):
        """Devuelve la comida con la que colisionó la serpiente, o None"""
        for i, food in enumerate(self.foods):
            if food.position == position:
                return self.foods.pop(i)
        return None

    def draw(self, surface):
        for food in self.foods:
            food.draw(surface)


class Food:
    def __init__(self, snake, manager):
        self.snake = snake
        self.manager = manager
        self.type = self.choose_food_type()
        self.color = self.type['color']
        self.position = self.generate_position()
        self.spawn_time = pygame.time.get_ticks()
        self.duration = self.type.get('duration', 0)
        self.animation_frame = 0
        self.rotation_angle = 0
        self.pulse_scale = 1.0

    def choose_food_type(self):
        rand = random.random()
        cumulative = 0
        for food_type, props in FOOD_TYPES.items():
            cumulative += props['spawn_chance']
            if rand <= cumulative:
                return {**props, 'name': food_type}
        return {**FOOD_TYPES['normal'], 'name': 'normal'}

    def generate_position(self):
        while True:
            position = (
                random.randint(0, GRID_SIZE - 1),
                random.randint(0, GRID_SIZE - 1)
            )
            # Verificar que no esté en la serpiente ni en otra comida
            if (position not in self.snake.positions and
                    position not in [f.position for f in self.manager.foods]):
                return position

    def is_expired(self):
        if self.duration == 0:  # La comida normal no expira
            return False
        return (pygame.time.get_ticks() - self.spawn_time) > self.duration

    def update_animation(self):
        """Actualizar frame de animación"""
        self.animation_frame = (self.animation_frame + 1) % 60
        # Efecto de pulsación
        self.pulse_scale = 1.0 + 0.3 * math.sin(self.animation_frame * math.pi / 30)
        # Rotación suave
        self.rotation_angle = (self.rotation_angle + 6) % 360

    def draw(self, surface):
        self.update_animation()

        rect = pygame.Rect(
            self.position[0] * CELL_SIZE,
            self.position[1] * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE
        )

        if self.type['name'] == 'bonus':
            # Bonus food with rotating star-like pattern
            self._draw_bonus_food(surface, rect)
        elif self.type['name'] == 'speed':
            # Speed food with pulsing effect
            self._draw_speed_food(surface, rect)
        else:
            # Normal food with simple pulsation
            self._draw_normal_food(surface, rect)

        # Mostrar temporizador para comidas especiales
        if self.duration > 0:
            time_left = (self.duration - (pygame.time.get_ticks() - self.spawn_time)) / 1000
            if time_left > 0:
                font = pygame.font.SysFont('Arial', 12)
                text = font.render(f"{time_left:.1f}s", True, WHITE)
                text_rect = text.get_rect(center=rect.center)
                surface.blit(text, text_rect)

    def _draw_normal_food(self, surface, rect):
        """Draw normal food with pulsing effect"""
        center = rect.center
        size = int(CELL_SIZE * self.pulse_scale / 2)

        # Outer pulsing circle
        pygame.draw.circle(surface, self.color, center, size)
        pygame.draw.circle(surface, WHITE, center, size, 2)

        # Inner highlight
        highlight_size = max(size - 4, 2)
        pygame.draw.circle(surface, (255, 255, 255), (center[0] - 2, center[1] - 2), highlight_size // 2)

    def _draw_bonus_food(self, surface, rect):
        """Draw bonus food with rotating diamond pattern"""
        center = rect.center
        size = int(CELL_SIZE * self.pulse_scale / 2)

        # Draw rotating square
        import math
        angle_rad = math.radians(self.rotation_angle)

        # Draw golden square with rotation
        points = []
        for i in range(4):
            angle = angle_rad + (i * math.pi / 2)
            x = center[0] + size * math.cos(angle)
            y = center[1] + size * math.sin(angle)
            points.append((x, y))

        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, WHITE, points, 2)

        # Add sparkles around bonus food
        for i in range(4):
            sparkle_angle = angle_rad + (i * math.pi / 2)
            sparkle_x = center[0] + (size + 6) * math.cos(sparkle_angle)
            sparkle_y = center[1] + (size + 6) * math.sin(sparkle_angle)
            pygame.draw.circle(surface, self.color, (int(sparkle_x), int(sparkle_y)), 2)

    def _draw_speed_food(self, surface, rect):
        """Draw speed food with pulsing rings effect"""
        center = rect.center
        size = int(CELL_SIZE * self.pulse_scale / 2)

        # Main speed circle
        pygame.draw.circle(surface, self.color, center, size)
        pygame.draw.circle(surface, WHITE, center, size, 2)

        # Pulsing rings around it
        ring_size = int(size + 4 + 3 * math.sin(self.animation_frame * math.pi / 30))
        pygame.draw.circle(surface, self.color, center, ring_size, 1)
        ring_size_2 = int(size + 8 + 3 * math.cos(self.animation_frame * math.pi / 30))
        pygame.draw.circle(surface, self.color, center, ring_size_2, 1)
