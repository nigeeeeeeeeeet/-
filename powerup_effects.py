"""
Визуальные эффекты для power-up
Анимации и частицы при сборе power-up
"""

from kivymd.uix.widget import MDWidget
from kivy.graphics import Color, Ellipse, Line
from kivy.animation import Animation
from kivy.metrics import dp
from kivy.clock import Clock
from random import uniform, randint
from math import sin, cos, radians
from typing import List, Tuple
from config import COLORS


class PowerUpParticle:
    """Частица эффекта power-up"""
    
    def __init__(self, x: float, y: float, color: Tuple[float, ...]):
        self.x = x
        self.y = y
        self.initial_x = x
        self.initial_y = y
        self.color = color
        self.size = uniform(dp(2), dp(6))
        self.velocity = [
            uniform(-dp(100), dp(100)),
            uniform(dp(50), dp(150))
        ]
        self.lifetime = uniform(0.5, 1.5)
        self.max_lifetime = self.lifetime
        self.rotation = uniform(0, 360)
        self.rotation_speed = uniform(-180, 180)
    
    def update(self, dt: float) -> bool:
        """Обновить частицу"""
        # Движение
        self.x += self.velocity[0] * dt
        self.y += self.velocity[1] * dt
        
        # Гравитация
        self.velocity[1] -= dp(200) * dt
        
        # Замедление
        self.velocity[0] *= 0.98
        self.velocity[1] *= 0.98
        
        # Вращение
        self.rotation += self.rotation_speed * dt
        
        # Уменьшение времени жизни
        self.lifetime -= dt
        
        return self.lifetime > 0
    
    def get_opacity(self) -> float:
        """Получить прозрачность частицы"""
        return self.lifetime / self.max_lifetime


class PowerUpGlow(MDWidget):
    """Свечение вокруг power-up"""
    
    def __init__(self, power_type: str, **kwargs):
        super().__init__(**kwargs)
        self.power_type = power_type
        self.base_size = dp(60)
        self.size = (self.base_size, self.base_size)
        self.pulse_time = 0
        self.color = COLORS['powerup_colors'].get(power_type, (1, 1, 1, 1))
        
        self._create_glow_effect()
    
    def _create_glow_effect(self) -> None:
        """Создать эффект свечения"""
        with self.canvas:
            # Внешнее свечение
            Color(*self.color[:3], 0.3)
            self.outer_glow = Ellipse(
                pos=self.pos,
                size=self.size
            )
            
            # Внутреннее свечение
            Color(*self.color[:3], 0.5)
            self.inner_glow = Ellipse(
                pos=self.pos,
                size=(self.size[0] * 0.6, self.size[1] * 0.6)
            )
            
            # Центральная точка
            Color(*self.color[:3], 0.8)
            self.center_dot = Ellipse(
                pos=self.pos,
                size=(self.size[0] * 0.2, self.size[1] * 0.2)
            )
    
    def update(self, dt: float) -> None:
        """Обновить анимацию свечения"""
        self.pulse_time += dt
        
        # Пульсация размера
        pulse_scale = 1.0 + sin(self.pulse_time * 3) * 0.1
        current_size = (self.base_size * pulse_scale, self.base_size * pulse_scale)
        
        # Пульсация прозрачности
        pulse_alpha = 0.3 + sin(self.pulse_time * 2) * 0.1
        
        # Обновляем внешнее свечение
        self.outer_glow.size = current_size
        
        # Обновляем внутреннее свечение
        inner_size = (current_size[0] * 0.6, current_size[1] * 0.6)
        self.inner_glow.size = inner_size


class PowerUpCollectionEffect(MDWidget):
    """Эффект сбора power-up"""
    
    def __init__(self, x: float, y: float, power_type: str, **kwargs):
        super().__init__(**kwargs)
        self.center_x = x
        self.center_y = y
        self.power_type = power_type
        self.particles: List[PowerUpParticle] = []
        self.shockwave_radius = 0
        self.max_shockwave_radius = dp(80)
        self.lifetime = 1.5
        self.current_time = 0
        
        self.color = COLORS['powerup_colors'].get(power_type, (1, 1, 1, 1))
        
        self._create_particles()
        self._create_shockwave()
    
    def _create_particles(self) -> None:
        """Создать частицы эффекта"""
        particle_count = randint(15, 25)
        
        for i in range(particle_count):
            angle = (i / particle_count) * 360
            distance = uniform(dp(10), dp(30))
            
            px = self.center_x + cos(radians(angle)) * distance
            py = self.center_y + sin(radians(angle)) * distance
            
            particle = PowerUpParticle(px, py, self.color)
            self.particles.append(particle)
    
    def _create_shockwave(self) -> None:
        """Создать ударную волну"""
        with self.canvas:
            Color(*self.color[:3], 0.6)
            self.shockwave = Line(
                circle=[self.center_x, self.center_y, 1],
                width=dp(2)
            )
    
    def update(self, dt: float) -> bool:
        """Обновить эффект"""
        self.current_time += dt
        
        # Обновляем частицы
        particles_to_remove = []
        for particle in self.particles:
            if not particle.update(dt):
                particles_to_remove.append(particle)
        
        for particle in particles_to_remove:
            self.particles.remove(particle)
        
        # Обновляем ударную волну
        progress = self.current_time / 0.5  # Ударная волна длится 0.5 сек
        if progress <= 1.0:
            self.shockwave_radius = self.max_shockwave_radius * progress
            alpha = 0.6 * (1 - progress)
            
            # Перерисовываем ударную волну
            self.canvas.clear()
            with self.canvas:
                Color(*self.color[:3], alpha)
                self.shockwave = Line(
                    circle=[self.center_x, self.center_y, self.shockwave_radius],
                    width=dp(2)
                )
        
        # Рисуем частицы
        self._draw_particles()
        
        return self.current_time < self.lifetime
    
    def _draw_particles(self) -> None:
        """Нарисовать частицы"""
        for particle in self.particles:
            with self.canvas:
                Color(*particle.color[:3], particle.get_opacity())
                Ellipse(
                    pos=[particle.x - particle.size/2, particle.y - particle.size/2],
                    size=[particle.size, particle.size]
                )


class PowerUpEffectManager:
    """Менеджер эффектов power-up"""
    
    def __init__(self):
        self.active_effects: List[PowerUpCollectionEffect] = []
        self.glow_effects: dict = {}  # powerup -> PowerUpGlow
        self.parent_widget = None
    
    def set_parent(self, parent_widget) -> None:
        """Установить родительский виджет"""
        self.parent_widget = parent_widget
    
    def add_glow(self, powerup_widget, power_type: str) -> None:
        """Добавить эффект свечения к power-up"""
        if powerup_widget not in self.glow_effects:
            glow = PowerUpGlow(power_type)
            glow.center_x = powerup_widget.center_x
            glow.center_y = powerup_widget.center_y
            
            if self.parent_widget:
                self.parent_widget.add_widget(glow)
            
            self.glow_effects[powerup_widget] = glow
    
    def remove_glow(self, powerup_widget) -> None:
        """Удалить эффект свечения"""
        if powerup_widget in self.glow_effects:
            glow = self.glow_effects[powerup_widget]
            
            if self.parent_widget and glow in self.parent_widget.children:
                self.parent_widget.remove_widget(glow)
            
            del self.glow_effects[powerup_widget]
    
    def create_collection_effect(self, x: float, y: float, power_type: str) -> None:
        """Создать эффект сбора power-up"""
        effect = PowerUpCollectionEffect(x, y, power_type)
        
        if self.parent_widget:
            self.parent_widget.add_widget(effect)
        
        self.active_effects.append(effect)
    
    def update(self, dt: float) -> None:
        """Обновить все эффекты"""
        # Обновляем свечения
        for glow in self.glow_effects.values():
            glow.update(dt)
        
        # Обновляем эффекты сбора
        effects_to_remove = []
        for effect in self.active_effects:
            if not effect.update(dt):
                effects_to_remove.append(effect)
        
        for effect in effects_to_remove:
            if self.parent_widget and effect in self.parent_widget.children:
                self.parent_widget.remove_widget(effect)
            self.active_effects.remove(effect)
    
    def clear_all(self) -> None:
        """Очистить все эффекты"""
        # Удаляем свечения
        for powerup_widget in list(self.glow_effects.keys()):
            self.remove_glow(powerup_widget)
        
        # Удаляем эффекты сбора
        if self.parent_widget:
            for effect in self.active_effects:
                if effect in self.parent_widget.children:
                    self.parent_widget.remove_widget(effect)
        
        self.active_effects.clear()


# Глобальный экземпляр менеджера
powerup_effect_manager = PowerUpEffectManager()
