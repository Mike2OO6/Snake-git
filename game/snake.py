import pygame
from .settings import (
    GRID_SIZE, SNAKE_COLOR, SNAKE_HEAD_COLOR,
    BLACK, CELL_SIZE, INITIAL_SPEED, INITIAL_LENGTH
)


class Snake:
    def __init__(self):
        # Inicializar con 5 segmentos
        start_x = GRID_SIZE // 2
        start_y = GRID_SIZE // 2
        self.positions = [(start_x - i, start_y) for i in range(INITIAL_LENGTH)]
        self.direction = (1, 0)
        self.color = SNAKE_COLOR
        self.head_color = SNAKE_HEAD_COLOR
        self.base_speed = INITIAL_SPEED
        self.boosted_speed = INITIAL_SPEED * 2
        self.speed = self.base_speed
        self.length = INITIAL_LENGTH
        self.score = 0
        self.effects = {}
        self.head_glow_intensity = 0
        self.animation_time = 0

    def get_head_position(self):
        return self.positions[0]

    def update_effects(self):
        current_time = pygame.time.get_ticks()
        # Eliminar efectos expirados
        self.effects = {
            effect: end_time
            for effect, end_time in self.effects.items()
            if end_time > current_time
        }

        # Aplicar efectos activos
        if 'speed_boost' in self.effects:
            self.speed = self.boosted_speed
        else:
            self.speed = self.base_speed

        self.animation_time = (self.animation_time + 1) % 60
        self.head_glow_intensity = 0.5 + 0.5 * (pygame.math.Vector2(1, 0).rotate(self.animation_time * 6).x)

    def add_effect(self, effect_name, duration):
        """Añadir un efecto a la serpiente"""
        self.effects[effect_name] = pygame.time.get_ticks() + duration

    def move(self):
        self.update_effects()

        cur = self.positions[0]
        x = (cur[0] + self.direction[0]) % GRID_SIZE
        y = (cur[1] + self.direction[1]) % GRID_SIZE
        new_pos = (x, y)

        # Verificar colisión consigo misma
        if new_pos in self.positions[1:]:
            return False

        self.positions.insert(0, new_pos)
        if len(self.positions) > self.length:
            self.positions.pop()

        return True

    def grow(self, amount=1):
        self.length += amount
        self.score += 10 * amount

    def _draw_glow(self, surface, x, y, color, radius):
        """Dibuja un efecto de brillo alrededor de una posición"""
        # Crear una superficie con canal alfa para el brillo
        glow_surface = pygame.Surface((CELL_SIZE + radius * 2, CELL_SIZE + radius * 2), pygame.SRCALPHA)

        # Dibujar múltiples círculos con opacidad decreciente
        for i in range(radius, 0, -1):
            alpha = int(100 * (1 - i / radius))
            pygame.draw.circle(
                glow_surface,
                (*color, alpha),
                (CELL_SIZE // 2 + radius, CELL_SIZE // 2 + radius),
                CELL_SIZE // 2 + i
            )

        # Blit del glow sobre la superficie principal
        surface.blit(glow_surface, (x * CELL_SIZE - radius, y * CELL_SIZE - radius))

    def render(self, surface):
        head_pos = self.positions[0]
        glow_radius = int(8 * self.head_glow_intensity)
        self._draw_glow(surface, head_pos[0], head_pos[1], self.head_color, glow_radius)

        # Render all segments
        for i, p in enumerate(self.positions):
            rect = pygame.Rect(
                p[0] * CELL_SIZE,
                p[1] * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )

            if i == 0:
                # Head with enhanced color
                pygame.draw.rect(surface, self.head_color, rect)
                pygame.draw.rect(surface, (*self.head_color, 128), rect, 2)
            else:
                # Body with fading effect based on distance from head
                fade_ratio = 1 - (i / len(self.positions))
                faded_color = tuple(int(c * fade_ratio) for c in self.color)
                pygame.draw.rect(surface, faded_color, rect)
                pygame.draw.rect(surface, BLACK, rect, 1)
