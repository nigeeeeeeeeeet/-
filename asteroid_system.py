"""
Система астероидов
Астероиды как препятствия и ресурсы
"""

from typing import List, Dict, Optional, Any, Tuple
from kivy.metrics import dp
from kivy.vector import Vector
from kivy.uix.image import Image
from random import uniform, randint, choice, random
from math import sin, cos, radians
from config import *


class Asteroid(Image):
    """Класс астероида"""
    
    def __init__(self, x: float, y: float, size: str = 'medium', **kwargs):
        super().__init__(**kwargs)
        
        # Устанавливаем изображение
        self.source = ASSET_PATHS['asteroid']
        
        # Размеры астероидов
        sizes = {
            'small': {'size': dp(30), 'hp': 1, 'points': 10, 'speed': dp(2)},
            'medium': {'size': dp(50), 'hp': 2, 'points': 25, 'speed': dp(1.5)},
            'large': {'size': dp(80), 'hp': 3, 'points': 50, 'speed': dp(1)},
            'huge': {'size': dp(120), 'hp': 5, 'points': 100, 'speed': dp(0.8)}
        }
        
        asteroid_config = sizes.get(size, sizes['medium'])
        
        self.size = (asteroid_config['size'], asteroid_config['size'])
        self.pos = (x, y)
        self.hp = asteroid_config['hp']
        self.max_hp = asteroid_config['hp']
        self.points = asteroid_config['points']
        self.base_speed = asteroid_config['speed']
        self.rotation = uniform(0, 360)
        self.rotation_speed = uniform(-90, 90)  # градусов в секунду
        self.size_category = size
        
        # Физика
        self.velocity = Vector(
            uniform(-self.base_speed, self.base_speed),
            uniform(-self.base_speed * 0.5, 0)  # Астероиды движутся вниз
        )
        
        # Ресурсы (шанс выпадения power-up)
        self.has_resource = uniform(0, 1) < 0.2  # 20% шанс содержать ресурс
        self.resource_type = choice(['shield', 'rapid_fire', 'health']) if self.has_resource else None
        
        # Тип астероида для визуального разнообразия
        self.asteroid_type = choice(['normal', 'metallic', 'crystal'])
        self._apply_visual_style()
    
    def _apply_visual_style(self) -> None:
        """Применить визуальный стиль астероида"""
        # Разные цвета для разных типов
        color_filters = {
            'normal': 1.0,      # Нормальный
            'metallic': 0.8,     # Более темный
            'crystal': 1.2       # Более яркий
        }
        
        filter_value = color_filters.get(self.asteroid_type, 1.0)
        self.color = (filter_value, filter_value, filter_value, 1.0)
    
    def update(self, dt: float) -> None:
        """Обновить состояние астероида"""
        # Движение
        self.pos = (
            self.pos[0] + self.velocity.x * dt,
            self.pos[1] + self.velocity.y * dt
        )
        
        # Вращение
        self.rotation += self.rotation_speed * dt
        
        # Применяем вращение к изображению
        self.angle = self.rotation
    
    def take_damage(self, damage: int = 1) -> bool:
        """Получить урон, вернуть True если уничтожен"""
        self.hp -= damage
        
        # Визуальный эффект получения урона
        self._show_damage_effect()
        
        if self.hp <= 0:
            return True
        return False
    
    def _show_damage_effect(self) -> None:
        """Показать эффект получения урона"""
        # Визуальная обратная связь - небольшая вспышка
        original_color = self.color
        self.color = (1, 1, 1, 1)  # Белая вспышка
        
        # Возвращаем исходный цвет через короткое время
        from kivy.clock import Clock
        Clock.schedule_once(lambda dt: setattr(self, 'color', original_color), 0.1)
    
    def destroy(self) -> Dict[str, Any]:
        """Уничтожить астероид и вернуть ресурсы"""
        resources = {}
        
        if self.has_resource and self.resource_type:
            resources = {
                'type': self.resource_type,
                'pos': (self.center_x, self.center_y),
                'value': 1  # Количество ресурса
            }
        
        return {
            'points': self.points,
            'resources': resources,
            'debris_count': self.max_hp * 2  # Количество обломков
        }


class AsteroidField:
    """Поле астероидов"""
    
    def __init__(self, width: int = None, height: int = None):
        self.width = width or 800
        self.height = height or 600
        self.asteroids: List[Asteroid] = []
        self.spawn_timer = 0
        self.spawn_interval = 3.0  # Спавн каждые 3 секунды
        self.max_asteroids = 8
        self.wave_number = 1
        
    def update_size(self, width: int, height: int) -> None:
        """Обновить размер поля"""
        self.width = width
        self.height = height
        
    def update_difficulty(self, wave_number: int) -> None:
        """Обновить сложность в зависимости от волны"""
        self.wave_number = wave_number
        
        # Увеличиваем количество и частоту спавна
        self.max_asteroids = min(8 + wave_number // 2, 15)
        self.spawn_interval = max(3.0 - wave_number * 0.2, 1.0)
    
    def spawn_asteroid(self) -> None:
        """Создать новый астероид"""
        if len(self.asteroids) >= self.max_asteroids:
            return
        
        # Выбираем размер (чем дальше волна, тем больше крупных астероидов)
        size_weights = {
            1: {'small': 0.6, 'medium': 0.3, 'large': 0.1, 'huge': 0.0},
            2: {'small': 0.4, 'medium': 0.4, 'large': 0.15, 'huge': 0.05},
            3: {'small': 0.2, 'medium': 0.4, 'large': 0.25, 'huge': 0.15},
            4: {'small': 0.1, 'medium': 0.3, 'large': 0.35, 'huge': 0.25},
            5: {'small': 0.05, 'medium': 0.25, 'large': 0.4, 'huge': 0.3}
        }
        
        weights = size_weights.get(self.wave_number, size_weights[5])
        sizes = list(weights.keys())
        probabilities = list(weights.values())
        
        # Weighted random choice using cumulative distribution
        total_weight = sum(probabilities)
        r = random() * total_weight
        upto = 0
        
        for i, w in enumerate(probabilities):
            if upto + w >= r:
                size = sizes[i]
                break
            upto += w
        else:
            size = sizes[0]  # fallback
        
        # Позиция спавна (случайная по верхнему краю)
        x = uniform(dp(50), self.width - dp(50))
        y = self.height + dp(50)
        
        asteroid = Asteroid(x, y, size)
        self.asteroids.append(asteroid)
    
    def update(self, dt: float) -> List[Dict[str, Any]]:
        """Обновить все астероиды, вернуть список уничтоженных"""
        destroyed_asteroids = []
        asteroids_to_remove = []
        
        # Обновляем спавн
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_asteroid()
            self.spawn_timer = 0
        
        # Обновляем астероиды
        for asteroid in self.asteroids[:]:
            asteroid.update(dt)
            
            # Проверяем выход за границы
            if (asteroid.y < -dp(100) or 
                asteroid.x < -dp(100) or 
                asteroid.x + asteroid.size[0] > self.width + dp(100)):
                
                asteroids_to_remove.append(asteroid)
                continue
            
            # Проверяем столкновения с другими астероидами
            for other in self.asteroids:
                if other != asteroid and self._check_collision(asteroid, other):
                    # Отталкиваем астероиды
                    self._resolve_collision(asteroid, other)
        
        # Удаляем вышедшие за границы астероиды
        for asteroid in asteroids_to_remove:
            if asteroid in self.asteroids:
                self.asteroids.remove(asteroid)
        
        return destroyed_asteroids
    
    def _check_collision(self, ast1: Asteroid, ast2: Asteroid) -> bool:
        """Проверить столкновение двух астероидов"""
        distance = Vector(ast1.center).distance(Vector(ast2.center))
        min_distance = (ast1.size[0] + ast2.size[0]) / 2
        return distance < min_distance
    
    def _resolve_collision(self, ast1: Asteroid, ast2: Asteroid) -> None:
        """Разрешить столкновение двух астероидов"""
        # Простое отталкивание
        center1 = Vector(ast1.center)
        center2 = Vector(ast2.center)
        
        direction = (center1 - center2).normalize()
        
        # Раздвигаем астероиды
        push_distance = (ast1.size[0] + ast2.size[0]) / 2 + dp(5)
        
        new_pos1 = center2 + direction * push_distance
        new_pos2 = center1 - direction * push_distance
        
        ast1.pos = (new_pos1.x - ast1.size[0]/2, new_pos1.y - ast1.size[1]/2)
        ast2.pos = (new_pos2.x - ast2.size[0]/2, new_pos2.y - ast2.size[1]/2)
    
    def check_bullet_collision(self, bullet) -> List[Asteroid]:
        """Проверить столкновение пули с астероидами"""
        hit_asteroids = []
        
        for asteroid in self.asteroids:
            if self._check_point_collision(bullet.center, asteroid):
                hit_asteroids.append(asteroid)
        
        return hit_asteroids
    
    def check_ship_collision(self, ship) -> List[Asteroid]:
        """Проверить столкновение корабля с астероидами"""
        collided_asteroids = []
        
        for asteroid in self.asteroids:
            if self._check_rect_collision(ship, asteroid):
                collided_asteroids.append(asteroid)
        
        return collided_asteroids
    
    def _check_point_collision(self, point: Tuple[float, float], asteroid: Asteroid) -> bool:
        """Проверить столкновение точки с астероидом"""
        return (asteroid.x <= point[0] <= asteroid.right and
                asteroid.y <= point[1] <= asteroid.top)
    
    def _check_rect_collision(self, widget, asteroid: Asteroid) -> bool:
        """Проверить столкновение двух прямоугольников"""
        return (widget.x < asteroid.x + asteroid.size[0] and
                widget.x + widget.size[0] > asteroid.x and
                widget.y < asteroid.y + asteroid.size[1] and
                widget.y + widget.size[1] > asteroid.y)
    
    def clear_all(self) -> None:
        """Очистить все астероиды"""
        self.asteroids.clear()
        self.spawn_timer = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику поля астероидов"""
        size_counts = {'small': 0, 'medium': 0, 'large': 0, 'huge': 0}
        total_hp = sum(ast.hp for ast in self.asteroids)
        
        for asteroid in self.asteroids:
            size_counts[asteroid.size_category] += 1
        
        return {
            'total_count': len(self.asteroids),
            'size_distribution': size_counts,
            'total_hp': total_hp,
            'max_asteroids': self.max_asteroids,
            'spawn_interval': self.spawn_interval,
            'wave_number': self.wave_number
        }


# Глобальный экземпляр системы астероидов
asteroid_field = AsteroidField(800, 600)  # Будет обновлено при инициализации
