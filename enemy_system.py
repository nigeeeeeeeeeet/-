"""
Система управления врагами с улучшенным AI
Включает паттерны движения, избегание пуль и инкрементальную сложность
"""

from typing import List, Dict, Optional, Tuple, Any
from random import uniform, randint, random
from math import sin, cos, radians, sqrt
from kivy.metrics import dp
from kivy.vector import Vector
from config import ENEMY_TYPES, WAVE_DIFFICULTY_MULTIPLIER
from collision_system import CollisionDetector


class AIBehavior:
    """Класс для хранения AI поведения врага"""
    
    def __init__(self, enemy_type: str):
        self.enemy_type = enemy_type
        self.movement_pattern = self._get_movement_pattern(enemy_type)
        self.dodge_enabled = self._should_dodge(enemy_type)
        self.aggressiveness = self._get_aggressiveness(enemy_type)
        self.last_dodge_time = 0
        self.pattern_time = 0
        self.pattern_offset = uniform(0, 360)
        
    def _get_movement_pattern(self, enemy_type: str) -> str:
        """Получить паттерн движения для типа врага"""
        patterns = {
            'normal': 'straight',
            'fast': 'zigzag',
            'armored': 'slow_wave',
            'shooting': 'hover',
            'sniper': 'circle',
            'kamikaze': 'dash',
            'healer': 'figure_eight',
            'teleporter': 'teleport_jump',
            'boss': 'complex'
        }
        return patterns.get(enemy_type, 'straight')
    
    def _should_dodge(self, enemy_type: str) -> bool:
        """Должен ли враг избегать пуль"""
        return enemy_type in ['fast', 'shooting', 'boss']
    
    def _get_aggressiveness(self, enemy_type: str) -> float:
        """Получить уровень агрессивности (0-1)"""
        aggressiveness = {
            'normal': 0.3,
            'fast': 0.2,
            'armored': 0.4,
            'shooting': 0.8,
            'sniper': 0.9,
            'kamikaze': 1.0,
            'healer': 0.1,
            'teleporter': 0.6,
            'boss': 0.9
        }
        return aggressiveness.get(enemy_type, 0.3)


class MovementPattern:
    """Паттерны движения врагов"""
    
    @staticmethod
    def straight(enemy: Any, dt: float, time: float) -> None:
        """Прямое движение вниз"""
        enemy.y -= enemy.speed * dt
    
    @staticmethod
    def zigzag(enemy: Any, dt: float, time: float) -> None:
        """Движение зигзагом"""
        enemy.y -= enemy.speed * dt
        amplitude = dp(50)
        frequency = 2
        enemy.x += amplitude * sin(frequency * time + enemy.ai_pattern.pattern_offset) * dt
    
    @staticmethod
    def slow_wave(enemy: Any, dt: float, time: float) -> None:
        """Медленное волнообразное движение"""
        enemy.y -= enemy.speed * dt * 0.7
        amplitude = dp(30)
        frequency = 1
        enemy.x += amplitude * sin(frequency * time + enemy.ai_pattern.pattern_offset) * dt
    
    @staticmethod
    def hover(enemy: Any, dt: float, time: float) -> None:
        """Зависание с медленным спуском"""
        enemy.y -= enemy.speed * dt * 0.5
        amplitude = dp(20)
        frequency = 0.5
        enemy.x += amplitude * cos(frequency * time + enemy.ai_pattern.pattern_offset) * dt
    
    @staticmethod
    def complex(enemy: Any, dt: float, time: float) -> None:
        """Сложное движение для босса"""
        enemy.y -= enemy.speed * dt * 0.3
        
        # Горизонтальное движение
        amplitude = dp(100)
        frequency = 0.3
        target_x = enemy.initial_x + amplitude * sin(frequency * time)
        
        # Плавное движение к цели
        dx = target_x - enemy.x
        enemy.x += dx * dt * 2
    
    @staticmethod
    def circle(enemy: Any, dt: float, time: float) -> None:
        """Круговое движение для снайперов"""
        enemy.y -= enemy.speed * dt * 0.5
        
        # Движение по кругу
        radius = dp(50)
        frequency = 1.0
        enemy.x = enemy.initial_x + radius * cos(frequency * time + enemy.ai_pattern.pattern_offset)
    
    @staticmethod
    def dash(enemy: Any, dt: float, time: float) -> None:
        """Рывковое движение для камикадзе"""
        enemy.y -= enemy.speed * dt
        
        # Периодические рывки в сторону игрока
        if int(time * 2) % 4 == 0:  # Каждые 2 секунды
            from kivy.core.window import Window
            target_x = Window.width / 2
            dx = target_x - enemy.x
            enemy.x += dx * dt * 5  # Быстрый рывок
    
    @staticmethod
    def figure_eight(enemy: Any, dt: float, time: float) -> None:
        """Движение по восьмерке для хилеров"""
        enemy.y -= enemy.speed * dt * 0.6
        
        # Движение по восьмерке
        amplitude_x = dp(60)
        amplitude_y = dp(30)
        frequency = 0.8
        
        enemy.x = enemy.initial_x + amplitude_x * sin(frequency * time)
        # Вертикальная компонента для восьмерки
        extra_y = amplitude_y * sin(frequency * time * 2)
        enemy.y += extra_y * dt
    
    @staticmethod
    def teleport_jump(enemy: Any, dt: float, time: float) -> None:
        """Телепортация для телепортеров"""
        enemy.y -= enemy.speed * dt * 0.7
        
        # Плавное движение
        amplitude = dp(40)
        frequency = 0.5
        enemy.x = enemy.initial_x + amplitude * sin(frequency * time)
        
        # Телепортация каждые 3 секунды
        if int(time * 1.5) % 3 == 0 and not hasattr(enemy, '_last_teleport'):
            from kivy.core.window import Window
            # Случайная телепортация в пределах экрана
            new_x = uniform(dp(50), Window.width - dp(50))
            enemy.x = new_x
            enemy._last_teleport = time
        elif hasattr(enemy, '_last_teleport') and time - enemy._last_teleport > 1.0:
            delattr(enemy, '_last_teleport')


class DodgeSystem:
    """Система избегания пуль"""
    
    def __init__(self, collision_detector: CollisionDetector):
        self.collision_detector = collision_detector
        self.dodge_distance = dp(80)
        self.dodge_speed = dp(150)
        self.dodge_cooldown = 1.0  # секунды
        
    def should_dodge(self, enemy: Any, bullets: List[Any], current_time: float) -> bool:
        """Проверить, нужно ли врагу избегать пуль"""
        if not enemy.ai_behavior.dodge_enabled:
            return False
            
        if current_time - enemy.ai_behavior.last_dodge_time < self.dodge_cooldown:
            return False
        
        # Находим близкие пули
        nearby_bullets = self.collision_detector.get_collisions_for_object(enemy, bullets)
        
        for bullet in nearby_bullets:
            if bullet.owner != enemy:  # Не избегаем своих пуль
                distance = Vector(enemy.center).distance(Vector(bullet.center))
                if distance < self.dodge_distance:
                    return True
        
        return False
    
    def dodge(self, enemy: Any, bullets: List[Any], current_time: float) -> None:
        """Выполнить маневр избегания"""
        # Находим ближайшую угрозу
        nearest_bullet = None
        min_distance = float('inf')
        
        for bullet in bullets:
            if bullet.owner != enemy:
                distance = Vector(enemy.center).distance(Vector(bullet.center))
                if distance < min_distance:
                    min_distance = distance
                    nearest_bullet = bullet
        
        if nearest_bullet:
            # Вычисляем направление уклонения
            bullet_dir = Vector(nearest_bullet.center) - Vector(enemy.center)
            dodge_dir = Vector(-bullet_dir.y, bullet_dir.x).normalize()
            
            # Применяем уклонение
            enemy.x += dodge_dir.x * self.dodge_speed * 0.016  # ~60 FPS
            enemy.y += dodge_dir.y * self.dodge_speed * 0.016
            
            # Ограничиваем границы экрана
            from kivy.core.window import Window
            enemy.x = max(0, min(enemy.x, Window.width - enemy.width))
            
            enemy.ai_behavior.last_dodge_time = current_time


class EnemyManager:
    """Менеджер врагов с улучшенным AI"""
    
    def __init__(self, collision_detector: CollisionDetector):
        self.collision_detector = collision_detector
        self.enemies: List[Any] = []
        self.dodge_system = DodgeSystem(collision_detector)
        self.wave_number = 1
        self.enemies_spawned = 0
        self.boss_spawned = False
        
        # Модификаторы сложности
        self.difficulty_multipliers = {
            'speed': 1.0,
            'hp': 1.0,
            'fire_rate': 1.0,
            'points': 1.0
        }
        
        # Паттерны движения
        self.movement_patterns = {
            'straight': MovementPattern.straight,
            'zigzag': MovementPattern.zigzag,
            'slow_wave': MovementPattern.slow_wave,
            'hover': MovementPattern.hover,
            'circle': MovementPattern.circle,
            'dash': MovementPattern.dash,
            'figure_eight': MovementPattern.figure_eight,
            'teleport_jump': MovementPattern.teleport_jump,
            'complex': MovementPattern.complex
        }
    
    def update_difficulty(self, wave_number: int) -> None:
        """Обновить сложность в зависимости от волны"""
        self.wave_number = wave_number
        
        # Применяем инкрементальную сложность
        wave_multiplier = wave_number - 1
        
        self.difficulty_multipliers['speed'] = WAVE_DIFFICULTY_MULTIPLIER['enemy_speed'] ** wave_multiplier
        self.difficulty_multipliers['hp'] = WAVE_DIFFICULTY_MULTIPLIER['enemy_hp'] ** wave_multiplier
        self.difficulty_multipliers['fire_rate'] = 1.0 / (WAVE_DIFFICULTY_MULTIPLIER['enemy_speed'] ** wave_multiplier)
        self.difficulty_multipliers['points'] = WAVE_DIFFICULTY_MULTIPLIER['points_multiplier'] ** wave_multiplier
    
    def create_enemy(self, enemy_type: str = None, x: float = None, y: float = None) -> Optional[Any]:
        """Создать врага с учетом сложности"""
        if enemy_type is None:
            enemy_type = self._choose_enemy_type()
        
        # Получаем базовые характеристики
        base_stats = ENEMY_TYPES[enemy_type].copy()
        
        # Применяем модификаторы сложности
        stats = self._apply_difficulty_modifiers(base_stats)
        
        # Создаем объект врага
        from entities import EnemyShip, BossShip
        
        if enemy_type == 'boss':
            enemy = BossShip()
        else:
            enemy = EnemyShip(enemy_type=enemy_type)
        
        # Применяем характеристики
        enemy.speed = stats['speed']
        enemy.hp = int(stats['hp'])
        enemy.max_hp = int(stats['hp'])
        enemy.fire_rate = stats['fire_rate']
        enemy.points = int(stats['points'])
        
        # Устанавливаем позицию
        from kivy.core.window import Window
        if x is None:
            x = randint(0, int(Window.width - enemy.width))
        if y is None:
            y = Window.height
            
        enemy.pos = (x, y)
        
        # Добавляем AI поведение
        enemy.ai_behavior = AIBehavior(enemy_type)
        enemy.ai_pattern = enemy.ai_behavior
        
        # Сохраняем начальную позицию для сложных паттернов
        enemy.initial_x = enemy.x
        
        self.enemies.append(enemy)
        return enemy
    
    def _choose_enemy_type(self) -> str:
        """Выбрать тип врага в зависимости от волны"""
        available_types = []
        
        for enemy_type, stats in ENEMY_TYPES.items():
            if enemy_type == 'boss':
                continue
            if stats['min_wave'] <= self.wave_number:
                available_types.append(enemy_type)
        
        # Весовой выбор (более сложные враги появляются реже)
        weights = []
        for enemy_type in available_types:
            base_weight = 1.0
            if enemy_type == 'normal':
                base_weight = 3.0
            elif enemy_type == 'fast':
                base_weight = 2.0
            elif enemy_type == 'armored':
                base_weight = 1.5
            elif enemy_type == 'shooting':
                base_weight = 1.0
            
            weights.append(base_weight)
        
        # Простой взвешенный выбор
        total_weight = sum(weights)
        r = random() * total_weight
        upto = 0
        
        for i, w in enumerate(weights):
            if upto + w >= r:
                return available_types[i]
            upto += w
        
        return available_types[0] if available_types else 'normal'
    
    def _apply_difficulty_modifiers(self, base_stats: Dict) -> Dict:
        """Применить модификаторы сложности к характеристикам"""
        stats = base_stats.copy()
        
        stats['speed'] *= self.difficulty_multipliers['speed']
        stats['hp'] *= self.difficulty_multipliers['hp']
        stats['fire_rate'] *= self.difficulty_multipliers['fire_rate']
        stats['points'] *= self.difficulty_multipliers['points']
        
        return stats
    
    def update_enemies(self, dt: float, bullets: List[Any], current_time: float) -> None:
        """Обновить всех врагов"""
        enemies_to_remove = []
        
        for enemy in self.enemies[:]:
            # Применяем паттерн движения
            pattern_func = self.movement_patterns.get(enemy.ai_behavior.movement_pattern)
            if pattern_func:
                pattern_func(enemy, dt, current_time)
            
            # Проверяем избегание пуль
            if self.dodge_system.should_dodge(enemy, bullets, current_time):
                self.dodge_system.dodge(enemy, bullets, current_time)
            
            # Обновляем врага
            enemy.update(dt)
            
            # Проверяем выход за границы
            if enemy.top < 0:
                enemies_to_remove.append(enemy)
        
        # Удаляем вышедших за границы врагов
        for enemy in enemies_to_remove:
            self.remove_enemy(enemy)
    
    def remove_enemy(self, enemy: Any) -> None:
        """Удалить врага"""
        if enemy in self.enemies:
            self.enemies.remove(enemy)
            self.enemies_spawned += 1
    
    def should_spawn_boss(self) -> bool:
        """Проверить, нужно ли спавнить босса"""
        return (self.enemies_spawned > 0 and 
                self.enemies_spawned % 5 == 0 and 
                not self.boss_spawned)
    
    def spawn_boss(self) -> Optional[Any]:
        """Спавнить босса"""
        if self.should_spawn_boss():
            from kivy.core.window import Window
            boss = self.create_enemy('boss', Window.width // 2 - dp(75), Window.height)
            if boss:
                self.boss_spawned = True
            return boss
        return None
    
    def reset_wave(self) -> None:
        """Сбросить волну"""
        self.enemies_spawned = 0
        self.boss_spawned = False
        self.enemies.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику"""
        return {
            'total_enemies': len(self.enemies),
            'enemies_spawned': self.enemies_spawned,
            'wave_number': self.wave_number,
            'boss_spawned': self.boss_spawned,
            'difficulty_multipliers': self.difficulty_multipliers.copy()
        }
