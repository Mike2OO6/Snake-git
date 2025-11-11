import pygame
import math
from .settings import (
    WHITE, BLACK, LARGE_FONT_SIZE, FONT_SIZE,
    SCREEN_WIDTH, SCREEN_HEIGHT
)
from .high_scores import load_high_scores


class GameUI:
    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.SysFont('Arial', FONT_SIZE, bold=False)
        self.big_font = pygame.font.SysFont('Arial', LARGE_FONT_SIZE, bold=True)
        self.animation_time = 0
        self.pulse_intensity = 0

    def draw(self, surface, score, level, speed, paused=False, game_over=False, snake=None):
        self.animation_time = (self.animation_time + 1) % 60
        self.pulse_intensity = 0.5 + 0.5 * math.sin(self.animation_time * math.pi / 30)

        self._draw_hud_panel(surface)

        # Dibujar puntuación, nivel y velocidad en la parte superior
        score_text = self.font.render(f'Puntos: {score}', True, WHITE)
        level_text = self.font.render(f'Nivel: {level}', True, WHITE)
        speed_text = self.font.render(f'Velocidad: {speed}', True, WHITE)

        surface.blit(score_text, (20, 15))
        surface.blit(level_text, (20, 45))
        surface.blit(speed_text, (20, 75))

        if hasattr(snake, 'effects') and snake.effects:
            self._draw_effects_indicator(surface, snake.effects)

        # Dibujar menú de pausa
        if paused:
            self._draw_centered_message(
                surface,
                'PAUSA',
                'Presiona P para continuar',
                'o R para reiniciar'
            )

        # Dibujar pantalla de fin de juego con puntuaciones
        if game_over:
            self._draw_game_over(surface, score)

    def _draw_hud_panel(self, surface):
        """Draw a subtle HUD panel background"""
        panel_height = 110
        # Semi-transparent dark overlay for HUD area
        hud_surface = pygame.Surface((SCREEN_WIDTH, panel_height), pygame.SRCALPHA)
        hud_surface.fill((0, 0, 0, 60))
        surface.blit(hud_surface, (0, 0))

        # <CHANGE> Removed blue accent line that was horizontal across screen

    def _draw_effects_indicator(self, surface, effects):
        """Draw active effects with better visual styling"""
        effects_text = "Efectos: " + ", ".join(effects.keys())
        effects_surface = self.font.render(effects_text, True, (255, 215, 0))

        # Draw background for effects indicator
        text_rect = effects_surface.get_rect()
        text_rect.topleft = (10, 100)

        # Background box with padding
        box_rect = text_rect.inflate(10, 5)
        pygame.draw.rect(surface, (50, 50, 50), box_rect, border_radius=4)
        pygame.draw.rect(surface, (255, 215, 0), box_rect, 1)

        surface.blit(effects_surface, text_rect)

    def _draw_game_over(self, surface, final_score):
        """Enhanced game over screen with better visual design"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        surface.blit(overlay, (0, 0))

        # Título de fin de juego with pulse effect
        pulse_scale = 1.0 + 0.1 * self.pulse_intensity
        title = self.big_font.render('¡JUEGO TERMINADO!', True, (255, 100, 100))
        title_scaled = pygame.transform.scale(
            title,
            (int(title.get_width() * pulse_scale), int(title.get_height() * pulse_scale))
        )
        title_rect = title_scaled.get_rect(center=(SCREEN_WIDTH // 2, 80))
        surface.blit(title_scaled, title_rect)

        # Puntuación final with highlight
        score_text = self.font.render(f'Puntuación final: {final_score}', True, (255, 255, 150))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 160))

        # Draw background for score
        score_bg = pygame.Surface((score_rect.width + 20, score_rect.height + 10), pygame.SRCALPHA)
        score_bg.fill((100, 100, 50, 150))
        surface.blit(score_bg, (score_rect.x - 10, score_rect.y - 5))
        surface.blit(score_text, score_rect)

        # Título de puntuaciones altas
        hs_title = self.font.render('Mejores Puntuaciones:', True, (255, 215, 0))
        hs_title_rect = hs_title.get_rect(center=(SCREEN_WIDTH // 2, 230))
        surface.blit(hs_title, hs_title_rect)

        # Cargar y mostrar puntuaciones altas with improved styling
        high_scores = load_high_scores()
        for i, score in enumerate(high_scores[:5], 1):
            color = (100, 255, 100) if score == final_score and score > 0 else (200, 200, 200)

            # Medal/rank indicator
            rank_text = self.font.render(f"{i}.", True, (255, 215, 0) if i <= 3 else color)
            rank_rect = rank_text.get_rect(center=(SCREEN_WIDTH // 2 - 80, 270 + i * 30))
            surface.blit(rank_text, rank_rect)

            # Score text
            hs_text = self.font.render(f"{score}", True, color)
            hs_rect = hs_text.get_rect(center=(SCREEN_WIDTH // 2, 270 + i * 30))
            surface.blit(hs_text, hs_rect)

        # Instrucciones con animación
        restart_text = self.font.render("Presiona R para reiniciar", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))

        # Pulse animation for restart text
        alpha = int(150 + 100 * self.pulse_intensity)
        surface.blit(restart_text, restart_rect)

    def _draw_centered_message(self, surface, *lines):
        """Draw centered message with improved styling"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        # Draw each line of text centered
        for i, line in enumerate(lines):
            if i == 0:  # Primera línea en fuente grande
                text = self.big_font.render(line, True, (100, 200, 255))
            else:
                text = self.font.render(line, True, WHITE)

            text_rect = text.get_rect(
                center=(SCREEN_WIDTH // 2,
                        SCREEN_HEIGHT // 2 + (i - len(lines) // 2) * 50)
            )
            surface.blit(text, text_rect)