"""
Сущности игры: корабли, пули, power-up и т.д.
Вынесены из main.py для избежания циклических импортов
"""

from kivymd.uix.widget import MDWidget
from kivy.uix.image import Image
from kivy.metrics import dp
from kivy.properties import NumericProperty
from kivy.core.window import Window
from random import uniform, randint
from config import *


class Shot(MDWidget):
    def __init__(self, direction: int, owner, **kwargs):
        super().__init__(**kwargs)
        self.direction = direction
        self.owner = owner  # кто стрелял (игрок или враг)


class Ship(Image):
    hp = NumericProperty()
    max_hp = NumericProperty()

    def __init__(self, direction: int = DIR_UP, hp: int = HP_DEF, fire_rate: float = FIRE_RATE_MEDIUM, **kwargs):
        super().__init__(**kwargs)
        self.direction = direction
        self.hp = self.max_hp = hp
        # Скорострельность
        self.fire_rate = fire_rate
        self._last_shot = self.fire_rate

    def moveLeft(self) -> None:
        self.pos[0] -= SHIP_SPEED

    def moveRight(self) -> None:
        self.pos[0] += SHIP_SPEED

    def shot(self) -> None:
        from sound_manager import play_sound
        play_sound('shot')
        shot = Shot(self.direction, owner=self)
        shot.center_x = self.center_x
        shot.y = self.top if self.direction == DIR_UP else self.y - shot.height
        self.parent.parent.parent.parent.bullets.append(shot)
        self.parent.add_widget(shot)

        self._last_shot = 0

    def update(self, dt: float) -> None:
        self._last_shot += dt


class PlayerShip(Ship):
    def __init__(self, **kwargs):
        super().__init__(direction=DIR_UP, fire_rate=FIRE_RATE_MIN, **kwargs)

    def update(self, dt: float, keys: dict) -> None:
        super().update(dt)

        for key in keys:
            if keys[key]:
                if key == 'left' and self.center_x > 0:
                    self.moveLeft()
                if key == 'right' and self.center_x < Window.width:
                    self.moveRight()
                if key == 'shot':
                    if self._last_shot >= self.fire_rate:
                        self.shot()
                    keys[key] = False


class EnemyShip(Ship):
    def __init__(self, enemy_type: str = 'normal', **kwargs):
        super().__init__(direction=DIR_DOWN, **kwargs)
        self.enemy_type = enemy_type
        self.setup_enemy_type()
        
    def setup_enemy_type(self) -> None:
        enemy_config = ENEMY_TYPES.get(self.enemy_type, ENEMY_TYPES['normal'])
        
        self.speed = enemy_config['speed']
        self.hp = enemy_config['hp']
        self.max_hp = enemy_config['hp']
        self.fire_rate = enemy_config['fire_rate']
        self.points = enemy_config['points']
        self.shoot_chance = enemy_config['shoot_chance']

    def update(self, dt: float) -> None:
        super().update(dt)
        self.y -= self.speed
        
        if self._last_shot >= self.fire_rate:
            if uniform(0, 1) < self.shoot_chance:
                self.shot()


class BossShip(EnemyShip):
    def __init__(self, **kwargs):
        super().__init__(enemy_type='boss', **kwargs)
        boss_config = ENEMY_TYPES['boss']
        self.hp = boss_config['hp']
        self.max_hp = boss_config['hp']
        self.speed = boss_config['speed']
        self.fire_rate = boss_config['fire_rate']
        self.points = boss_config['points']
        self.size = boss_config['size']
        
    def shot(self) -> None:
        # Boss стреляет тремя пулями
        for angle in [-15, 0, 15]:
            shot = Shot(self.direction, owner=self)
            shot.center_x = self.center_x
            shot.y = self.y - shot.height
            self.parent.parent.parent.parent.bullets.append(shot)
            self.parent.add_widget(shot)
        self._last_shot = 0


class PowerUp(MDWidget):
    def __init__(self, power_type: str, pos: tuple, **kwargs):
        super().__init__(**kwargs)
        self.power_type = power_type
        self.pos = pos
        self.size = POWERUP_SIZE
        self.speed = POWERUP_SPEED
        self.collected = False
        
    def update(self, dt: float) -> None:
        self.y -= self.speed
        
    def apply_effect(self, player) -> None:
        global SHIELD_ACTIVE, RAPID_FIRE_ACTIVE, MULTI_SHOT_ACTIVE
        
        if self.power_type == 'shield':
            SHIELD_ACTIVE = True
            player.hp = min(player.hp + 2, player.max_hp + 2)
        elif self.power_type == 'rapid_fire':
            RAPID_FIRE_ACTIVE = True
        elif self.power_type == 'multi_shot':
            MULTI_SHOT_ACTIVE = True
        elif self.power_type == 'health':
            player.hp = min(player.hp + 1, player.max_hp)
            
        self.collected = True
