from kivymd.app import MDApp
from kivymd.uix.widget import MDWidget
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.screen import MDScreen
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy import platform
from kivy.uix.image import Image
from kivy.uix.label import Label
from random import randint, choice, uniform
from kivymd.uix.button import MDFlatButton
from kivymd.uix.dialog import MDDialog
from kivy.core.window import Keyboard
from kivy.properties import NumericProperty, ObjectProperty, ListProperty
from kivymd.uix.floatlayout import MDFloatLayout
from kivymd.uix.fitimage import FitImage
from kivy.animation import Animation
from kivy.graphics import Color, Ellipse, Rectangle, PushMatrix, PopMatrix, Rotate, Translate
from kivy.core.audio import SoundLoader
from math import cos, sin, radians, sqrt
from kivy.vector import Vector


FPS = 60
BULLET_SPEED = dp(10)
SHIP_SPEED = dp(5)
DIR_UP = 1
DIR_DOWN = -1

SPAWN_ENEMY_TIME = 2

HP_DEF = 3

FIRE_RATE_MIN = 0.5
FIRE_RATE_MEDIUM = 2
FIRE_RATE_DEF = FIRE_RATE_MIN

PLAYER_NAME = "Игрок"

# Музыка и звук
BACKGROUND_MUSIC = None
SOUND_ENABLED = True
VOLUME = 0.5

# Звуковые эффекты
SHOT_SOUND = None
EXPLOSION_SOUND = None
HIT_SOUND = None

# Геймплей
SCORE = 0
HIGH_SCORE = 0
ENEMIES_KILLED = 0
WAVE_NUMBER = 1
POWERUPS = []
SHIELD_ACTIVE = False
RAPID_FIRE_ACTIVE = False
MULTI_SHOT_ACTIVE = False

def play_sound(sound_name):
    """Воспроизвести звуковой эффект"""
    global SOUND_ENABLED, VOLUME, SHOT_SOUND, EXPLOSION_SOUND, HIT_SOUND
    
    if not SOUND_ENABLED:
        return
        
    try:
        if sound_name == 'shot' and SHOT_SOUND:
            SHOT_SOUND.volume = VOLUME * 0.7
            SHOT_SOUND.play()
        elif sound_name == 'explosion' and EXPLOSION_SOUND:
            EXPLOSION_SOUND.volume = VOLUME * 0.8
            EXPLOSION_SOUND.play()
        elif sound_name == 'hit' and HIT_SOUND:
            HIT_SOUND.volume = VOLUME * 0.6
            HIT_SOUND.play()
    except Exception as e:
        print(f"Ошибка воспроизведения звука: {e}")

class Shot(MDWidget):
    def __init__(self, direction, owner, **kwargs):
        super().__init__(**kwargs)
        self.direction = direction
        self.owner = owner  # хто стріляв (гравець або ворог)


class Ship(Image):
    hp = NumericProperty()
    max_hp = NumericProperty()

    def __init__(self, direction=DIR_UP, hp=HP_DEF, fire_rate = FIRE_RATE_MEDIUM,**kwargs):
        super().__init__(**kwargs)
        self.direction = direction
        self.hp = self.max_hp = hp
        # Швидкострільність
        self.fire_rate = fire_rate
        self._last_shot = self.fire_rate

    def moveLeft(self):
        self.pos[0] -= SHIP_SPEED

    def moveRight(self):
        self.pos[0] += SHIP_SPEED

    def shot(self):
        play_sound('shot')
        shot = Shot(self.direction, owner=self)
        shot.center_x = self.center_x
        shot.y = self.top if self.direction == DIR_UP else self.y - shot.height
        self.parent.parent.parent.parent.bullets.append(shot)
        self.parent.add_widget(shot)

        self._last_shot = 0

    def update(self, dt):
        self._last_shot += dt


class PlayerShip(Ship):
    def __init__(self, **kwargs):
        super().__init__(direction=DIR_UP, fire_rate=FIRE_RATE_MIN, **kwargs)

    def update(self, dt, keys):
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
    def __init__(self, enemy_type='normal', **kwargs):
        super().__init__(direction=DIR_DOWN, **kwargs)
        self.enemy_type = enemy_type
        self.setup_enemy_type()
        
    def setup_enemy_type(self):
        if self.enemy_type == 'fast':
            self.speed = dp(5)
            self.hp = 1
            self.max_hp = 1
            self.fire_rate = 3.0
            self.points = 150
        elif self.enemy_type == 'armored':
            self.speed = dp(1)
            self.hp = 3
            self.max_hp = 3
            self.fire_rate = 1.5
            self.points = 300
        elif self.enemy_type == 'shooting':
            self.speed = dp(2)
            self.hp = 2
            self.max_hp = 2
            self.fire_rate = 1.0
            self.points = 250
        else:  # normal
            self.speed = dp(3)
            self.hp = 2
            self.max_hp = 2
            self.fire_rate = 2.0
            self.points = 100

    def update(self, dt):
        super().update(dt)
        self.y -= self.speed
        
        if self._last_shot >= self.fire_rate:
            # Все враги стреляют с разной вероятностью
            shoot_chance = 0.02  # 2% шанс каждый кадр для обычных врагов
            
            if self.enemy_type == 'shooting':
                shoot_chance = 0.05  # 5% для стреляющих врагов
            elif self.enemy_type == 'fast':
                shoot_chance = 0.01  # 1% для быстрых врагов
            elif self.enemy_type == 'armored':
                shoot_chance = 0.03  # 3% для бронированных врагов
                
            if uniform(0, 1) < shoot_chance:
                self.shot()

class BossShip(EnemyShip):
    def __init__(self, **kwargs):
        super().__init__(enemy_type='boss', **kwargs)
        self.hp = 10
        self.max_hp = 10
        self.speed = dp(1)
        self.fire_rate = 0.8
        self.points = 1000
        self.size = dp(150), dp(150)
        
    def shot(self):
        # Boss стреляет тремя пулями
        for angle in [-15, 0, 15]:
            shot = Shot(self.direction, owner=self)
            shot.center_x = self.center_x
            shot.y = self.y - shot.height
            self.parent.parent.parent.parent.bullets.append(shot)
            self.parent.add_widget(shot)
        self._last_shot = 0

class DebrisParticle:
    def __init__(self, pos, velocity, rotation_speed, color, size, lifetime):
        self.pos = list(pos)
        self.velocity = list(velocity)
        self.rotation = 0
        self.rotation_speed = rotation_speed
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.initial_size = size
        
    def update(self, dt):
        self.pos[0] += self.velocity[0] * dt
        self.pos[1] += self.velocity[1] * dt
        self.rotation += self.rotation_speed * dt
        self.lifetime -= dt
        
        # Замедление
        self.velocity[0] *= 0.99
        self.velocity[1] *= 0.99
        
        # Гравитация
        self.velocity[1] -= 100 * dt
        
        # Вращение размера
        progress = 1 - (self.lifetime / self.max_lifetime)
        self.size = self.initial_size * (1 - progress * 0.3)
        
        return self.lifetime > 0

class Particle:
    def __init__(self, pos, velocity, color, size, lifetime):
        self.pos = list(pos)
        self.velocity = list(velocity)
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.initial_size = size
        
    def update(self, dt):
        self.pos[0] += self.velocity[0] * dt
        self.pos[1] += self.velocity[1] * dt
        self.lifetime -= dt
        
        # Замедление частиц
        self.velocity[0] *= 0.98
        self.velocity[1] *= 0.98
        
        # Гравитация
        self.velocity[1] -= 50 * dt
        
        # Изменение размера
        progress = 1 - (self.lifetime / self.max_lifetime)
        self.size = self.initial_size * (1 - progress * 0.5)
        
        return self.lifetime > 0

class ExplosionAnimation(MDWidget):
    def __init__(self, pos, size='normal', **kwargs):
        super().__init__(**kwargs)
        self.pos = pos
        self.size = self.get_explosion_size(size)
        self.source = 'assets/explosion-12681.gif'
        self.allow_stretch = True
        self.keep_ratio = False
        self.anim_duration = 1.5 if size == 'large' else 1.0
        self.time_alive = 0
        self.opacity = 1.0
        self.particles = []
        self.debris_particles = []
        self.shockwave_radius = 0
        self.max_shockwave_radius = self.size[0] * 1.5
        
        # Создаем частицы и обломки
        self.create_particles()
        self.create_debris()
        
        # Добавляем визуальный эффект - прямоугольник с цветом взрыва
        with self.canvas.before:
            Color(1, 0.5, 0, 0.8)
            self.rect = Rectangle(pos=self.pos, size=self.size)
            
        # Ударная волна
        with self.canvas.before:
            self.shockwave_color = Color(1, 1, 1, 0.3)
            self.shockwave = Ellipse(pos=self.center, size=(0, 0))
            
    def create_debris(self):
        debris_count = 8 if self.size[0] > dp(100) else 5
        
        for i in range(debris_count):
            angle = uniform(0, 360)
            speed = uniform(150, 400)
            velocity = [
                cos(radians(angle)) * speed,
                sin(radians(angle)) * speed
            ]
            
            # Серые цвета для обломков
            gray_shade = uniform(0.3, 0.7)
            color = (gray_shade, gray_shade, gray_shade, 1)
            size = uniform(dp(4), dp(12))
            lifetime = uniform(0.8, 1.5)
            rotation_speed = uniform(-360, 360)  # градусов в секунду
            
            debris = DebrisParticle(
                pos=[self.center_x, self.center_y],
                velocity=velocity,
                rotation_speed=rotation_speed,
                color=color,
                size=size,
                lifetime=lifetime
            )
            self.debris_particles.append(debris)
            
    def create_particles(self):
        particle_count = 30 if self.size[0] > dp(100) else 20
        
        for i in range(particle_count):
            angle = (i / particle_count) * 360 + uniform(-10, 10)
            speed = uniform(100, 300)
            velocity = [
                cos(radians(angle)) * speed,
                sin(radians(angle)) * speed
            ]
            
            # Разнообразные цвета частиц
            colors = [
                (1, 0.8, 0, 1),  # Желтый
                (1, 0.4, 0, 1),  # Оранжевый
                (1, 0, 0, 1),    # Красный
                (0.8, 0.8, 1, 1) # Голубой (для пламени)
            ]
            color = choice(colors)
            size = uniform(dp(2), dp(8))
            lifetime = uniform(0.5, 1.2)
            
            particle = Particle(
                pos=[self.center_x, self.center_y],
                velocity=velocity,
                color=color,
                size=size,
                lifetime=lifetime
            )
            self.particles.append(particle)
            
    def get_explosion_size(self, size):
        if size == 'small':
            return dp(80), dp(80)
        elif size == 'large':
            return dp(200), dp(200)
        else:  # normal
            return dp(120), dp(120)
            
    def update(self, dt):
        self.time_alive += dt
        progress = self.time_alive / self.anim_duration
        
        # Анимация появления и исчезновения
        if self.time_alive < 0.1:
            self.opacity = self.time_alive / 0.1
        elif self.time_alive > self.anim_duration - 0.3:
            self.opacity = (self.anim_duration - self.time_alive) / 0.3
            
        # Анимация расширения для эффекта взрыва
        scale = 1.0 + progress * 0.8
        current_size = [self.size[0] * scale, self.size[1] * scale]
        current_pos = [
            self.pos[0] - (current_size[0] - self.size[0]) / 2,
            self.pos[1] - (current_size[1] - self.size[1]) / 2
        ]
        
        # Обновляем прямоугольник
        self.rect.pos = current_pos
        self.rect.size = current_size
        
        # Ударная волна
        if progress < 0.3:
            self.shockwave_radius = self.max_shockwave_radius * (progress / 0.3)
            shockwave_size = (self.shockwave_radius * 2, self.shockwave_radius * 2)
            shockwave_pos = [
                self.center_x - self.shockwave_radius,
                self.center_y - self.shockwave_radius
            ]
            self.shockwave.pos = shockwave_pos
            self.shockwave.size = shockwave_size
            self.shockwave_color.rgba = (1, 1, 1, (1 - progress / 0.3) * 0.5)
        else:
            self.shockwave_color.rgba = (1, 1, 1, 0)
            
        # Динамическое изменение цвета
        if progress < 0.3:
            # Бело-желтый взрыв
            r = 1.0
            g = 1.0
            b = 0.8 - progress * 2
        elif progress < 0.6:
            # Оранжевый
            local_progress = (progress - 0.3) / 0.3
            r = 1.0
            g = 0.8 - local_progress * 0.4
            b = 0.2 - local_progress * 0.2
        else:
            # Красно-черный
            local_progress = (progress - 0.6) / 0.4
            r = 1.0 - local_progress * 0.5
            g = 0.4 - local_progress * 0.4
            b = 0
            
        self.canvas.before.children[0].rgba = (r, g, b, self.opacity * 0.9)
        
        # Оптимизированное обновление частиц
        particles_to_remove = []
        for particle in self.particles:
            if not particle.update(dt):
                particles_to_remove.append(particle)
                
        for particle in particles_to_remove:
            self.particles.remove(particle)
                
        # Оптимизированное обновление обломков
        debris_to_remove = []
        for debris in self.debris_particles:
            if not debris.update(dt):
                debris_to_remove.append(debris)
                
        for debris in debris_to_remove:
            self.debris_particles.remove(debris)
                
        return self.time_alive < self.anim_duration
        
    def draw_particles(self):
        """Отрисовка частиц на собственном канвасе"""
        self.canvas.after.clear()
        with self.canvas.after:
            # Рисуем огненные частицы
            for particle in self.particles:
                alpha = particle.lifetime / particle.max_lifetime
                color = (*particle.color[:3], alpha)
                Color(*color)
                Ellipse(
                    pos=[particle.pos[0] - particle.size/2, particle.pos[1] - particle.size/2],
                    size=[particle.size, particle.size]
                )
            
            # Рисуем обломки
            for debris in self.debris_particles:
                alpha = debris.lifetime / debris.max_lifetime
                color = (*debris.color[:3], alpha)
                Color(*color)
                
                # Сохраняем матрицу трансформации
                PushMatrix()
                Translate(debris.pos[0], debris.pos[1])
                Rotate(angle=debris.rotation)
                
                # Рисуем прямоугольный обломок
                Rectangle(
                    pos=[-debris.size/2, -debris.size/2],
                    size=[debris.size, debris.size * 0.6]
                )
                
                # Восстанавливаем матрицу
                PopMatrix()

class ExplosionSystem:
    def __init__(self):
        self.explosions = []
        self.screen_shake_intensity = 0
        self.screen_shake_duration = 0
        self.shake_offset_x = 0
        self.shake_offset_y = 0
        
    def create_explosion(self, pos, size='normal'):
        # Получаем размер взрыва для точного центрирования
        if size == 'small':
            explosion_size = dp(80)
        elif size == 'large':
            explosion_size = dp(200)
        else:  # normal
            explosion_size = dp(120)
            
        explosion = ExplosionAnimation(
            pos=[pos[0] - explosion_size/2, pos[1] - explosion_size/2],  # Точный центр
            size=size
        )
        self.explosions.append(explosion)
        
        # Добавляем тряску экрана для больших взрывов
        if size == 'large':
            self.add_screen_shake(intensity=dp(15), duration=0.4)
        elif size == 'normal':
            self.add_screen_shake(intensity=dp(8), duration=0.25)
            
        return explosion
        
    def add_screen_shake(self, intensity, duration):
        self.screen_shake_intensity = intensity
        self.screen_shake_duration = duration
            
    def update(self, dt):
        # Обновляем все взрывы
        for explosion in self.explosions[:]:
            if not explosion.update(dt):
                self.explosions.remove(explosion)
                
        # Обновляем тряску экрана
        if self.screen_shake_duration > 0:
            self.screen_shake_duration -= dt
            if self.screen_shake_duration <= 0:
                self.screen_shake_intensity = 0
                self.shake_offset_x = 0
                self.shake_offset_y = 0
            else:
                # Генерируем смещение для тряски
                self.shake_offset_x = uniform(-self.screen_shake_intensity, self.screen_shake_intensity)
                self.shake_offset_y = uniform(-self.screen_shake_intensity, self.screen_shake_intensity)
                
    def get_shake_offset(self):
        return self.shake_offset_x, self.shake_offset_y
                
    def clear(self):
        self.explosions.clear()
        self.screen_shake_intensity = 0
        self.screen_shake_duration = 0
        self.shake_offset_x = 0
        self.shake_offset_y = 0

class PowerUp(MDWidget):
    def __init__(self, power_type, pos, **kwargs):
        super().__init__(**kwargs)
        self.power_type = power_type
        self.pos = pos
        self.size = dp(40), dp(40)
        self.speed = dp(2)
        self.collected = False
        
    def update(self, dt):
        self.y -= self.speed
        
    def apply_effect(self, player):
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

# Фон з прокруткою для створення паралакс-ефекту
class MoveBackground(MDFloatLayout):
    def __init__(self, source, speed=dp(1), scale=1, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.speed = speed
        self.add_widget(FitImage(source=source, size_hint_y=scale))
        self.add_widget(FitImage(source=source, size_hint_y=scale, pos=(0, Window.size[1] * scale)))

    def move(self):
        for img in self.children:
            img.pos[1] -= self.speed
            if img.top <= 0:
                img.pos[1] = img.size[1]


class GameScreen(MDScreen):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.eventkeys = {}
        self.ship = None
        self.enemyShips = []
        self.bullets = []
        self.powerups = []
        self.asteroids = []
        self.explosion_system = ExplosionSystem()

        self._hp_heart_mode = None

        self._death_update_event = None
        self._pending_game_over = False

        self.pauseMenu = None

        # Для спавну ворожих кораблів
        self.spawn_delay = SPAWN_ENEMY_TIME
        self.time_last_spawn = 0
        self.enemies_in_wave = 5
        self.enemies_spawned = 0
        self.boss_spawned = False

        # Додавання на задній план картинок з прокруткою
        self.backBack = MoveBackground(source='assets/images/cosmos.jpg', speed=0.2)
        self.backFront = MoveBackground(source='assets/images/planets.png', speed=1, scale=3)

        self.ids.back.add_widget(self.backBack)
        self.ids.back.add_widget(self.backFront)

        # Керування з клавіатури під час тестування з комп'ютера
        Window.bind(on_key_down=self._on_key_down)
        Window.bind(on_key_up=self._on_key_up)

    def on_enter(self, *args):
        global SCORE, ENEMIES_KILLED, WAVE_NUMBER, SHIELD_ACTIVE, RAPID_FIRE_ACTIVE, MULTI_SHOT_ACTIVE
        
        # Сброс геймплея
        SCORE = 0
        ENEMIES_KILLED = 0
        WAVE_NUMBER = 1
        SHIELD_ACTIVE = False
        RAPID_FIRE_ACTIVE = False
        MULTI_SHOT_ACTIVE = False
        self.enemies_spawned = 0
        self.boss_spawned = False
        
        # Очищаем все предыдущие остатки
        self.enemyShips.clear()
        self.bullets.clear()
        self.powerups.clear()
        self.asteroids.clear()
        self.explosion_system.clear()
        
        # Сбрасываем позиции интерфейса
        self.ids.front.pos = (0, 0)
        self.ids.interface.pos = (0, 0)
        
        self.updateEvent = Clock.schedule_interval(self.update, 1 / FPS)
        # головний корабель
        self.ship = self.ids.ship
        
        # ВАЖНО: Устанавливаем HP корабля из глобальных настроек
        global HP_DEF
        self.ship.hp = HP_DEF
        self.ship.max_hp = HP_DEF
        
        # Обновляем имя игрока в интерфейсе
        global PLAYER_NAME
        for child in self.ids.interface.children:
            if hasattr(child, 'id') and child.id == 'player_name_label':
                child.text = PLAYER_NAME
                break

        return super().on_enter(*args)

    def spawn_enemy(self):
        global ENEMIES_KILLED, WAVE_NUMBER
        
        # Проверяем, нужно спавнить босса
        if ENEMIES_KILLED > 0 and ENEMIES_KILLED % 5 == 0 and not self.boss_spawned:
            self.spawn_boss()
            return
            
        # Выбираем тип врага в зависимости от волны
        enemy_types = ['normal']
        if WAVE_NUMBER >= 2:
            enemy_types.append('fast')
        if WAVE_NUMBER >= 3:
            enemy_types.append('armored')
        if WAVE_NUMBER >= 4:
            enemy_types.append('shooting')
            
        enemy_type = choice(enemy_types)
        enemy = EnemyShip(enemy_type=enemy_type)
        enemy.pos = (randint(0, int(Window.width - enemy.width)), Window.height)
        self.enemyShips.append(enemy)
        self.ids.front.add_widget(enemy)
        self.enemies_spawned += 1
        
    def spawn_boss(self):
        boss = BossShip()
        boss.pos = (Window.width // 2 - boss.width // 2, Window.height)
        self.enemyShips.append(boss)
        self.ids.front.add_widget(boss)
        self.boss_spawned = True
        
    def spawn_powerup(self, pos):
        power_types = ['shield', 'rapid_fire', 'multi_shot', 'health']
        power_type = choice(power_types)
        powerup = PowerUp(power_type=power_type, pos=pos)
        self.powerups.append(powerup)
        self.ids.front.add_widget(powerup)
        
    def add_score(self, points):
        global SCORE, HIGH_SCORE
        SCORE += points
        if SCORE > HIGH_SCORE:
            HIGH_SCORE = SCORE

    def update(self, dt):
        global RAPID_FIRE_ACTIVE, MULTI_SHOT_ACTIVE, SCORE, WAVE_NUMBER
        
        # головний корабель
        self.ship.update(dt, self.eventkeys)
        
        # Применяем эффекты power-ups к стрельбе
        if RAPID_FIRE_ACTIVE:
            self.ship.fire_rate = FIRE_RATE_MIN * 0.5
        else:
            self.ship.fire_rate = FIRE_RATE_MIN
            
        # Обновляем интерфейс
        self.update_ui()
        
        # Обновляем систему взрывов и удаляем завершенные (оптимизировано)
        explosions_to_remove = []
        for explosion in self.explosion_system.explosions:
            if not explosion.update(dt):
                explosions_to_remove.append(explosion)
            else:
                # Отрисовываем частицы для активных взрывов
                explosion.draw_particles()
                
        # Удаляем завершенные взрывы
        for explosion in explosions_to_remove:
            self.explosion_system.explosions.remove(explosion)
            # Удаляем взрыв с экрана
            if explosion in self.ids.front.children:
                self.ids.front.remove_widget(explosion)
                
        # Обновляем систему взрывов (тряска экрана)
        self.explosion_system.update(dt)
        
        # Применяем тряску экрана к игровым элементам
        shake_x, shake_y = self.explosion_system.get_shake_offset()
        self.ids.front.pos = (shake_x, shake_y)
        self.ids.interface.pos = (shake_x, shake_y)
            
        # вороги - спавн кожні [self.spawn_delay] секунд
        self.time_last_spawn += dt
        if self.time_last_spawn >= self.spawn_delay:
            self.spawn_enemy()
            self.time_last_spawn = 0

        # вороги - рух
        for ship in self.enemyShips[:]:
            ship.update(dt)
            if ship.top < 0:
                self.enemyShips.remove(ship)
                self.ids.front.remove_widget(ship)

            # колізія з гравцем 
            if ship.collide_widget(self.ship):
                if not SHIELD_ACTIVE:
                    self.game_over()

        # Power-ups - рух и столкновения
        for powerup in self.powerups[:]:
            powerup.update(dt)
            if powerup.top < 0:
                self.powerups.remove(powerup)
                self.ids.front.remove_widget(powerup)
        
        self.check_powerup_collisions()

        # кулі
        self.manage_bullets()

        # Прокрутка фону
        self.backBack.move()
        self.backFront.move()
        
    def update_ui(self):
        global SCORE, WAVE_NUMBER
        # Обновляем очки и волну
        for child in self.ids.interface.children:
            if hasattr(child, 'id'):
                if child.id == 'score_label':
                    child.text = f"SCORE: {SCORE}"
                elif child.id == 'wave_label':
                    child.text = f"WAVE: {WAVE_NUMBER}"

        self.update_hp_heart()

    def update_hp_heart(self):
        heart = self.ids.get('hp_heart_icon') if hasattr(self, 'ids') else None
        if not heart or not self.ship or not getattr(self.ship, 'max_hp', 0):
            return

        hp_percent = (self.ship.hp / self.ship.max_hp) * 100
        if hp_percent <= 40:
            mode = 'fast'
        elif hp_percent <= 70:
            mode = 'medium'
        else:
            mode = 'none'

        if mode == self._hp_heart_mode:
            return

        self._hp_heart_mode = mode
        Animation.cancel_all(heart)

        if mode == 'none':
            heart.font_size = '60sp'
            heart.color = (1, 0, 0, 1)
            return

        if mode == 'fast':
            up, down, cdur = 70, 60, 0.12
        else:
            up, down, cdur = 66, 60, 0.22

        beat = Animation(font_size=up, duration=cdur) + Animation(font_size=down, duration=cdur)
        beat.repeat = True
        beat.start(heart)

        color_beat = Animation(color=(1, 0.35, 0.35, 1), duration=cdur) + Animation(color=(1, 0, 0, 1), duration=cdur)
        color_beat.repeat = True
        color_beat.start(heart)

    def manage_bullets(self):
        bullets_to_remove = []
        
        for bullet in self.bullets:
            bullet.y += BULLET_SPEED * bullet.direction

            # Перевірка колізії
            self.check_collisions(bullet)
            
            # Перевірка виходу за рамки вікна
            if bullet.top < 0 or bullet.y > Window.height:
                bullets_to_remove.append(bullet)
                
        # Удаляем пули одной операцией
        for bullet in bullets_to_remove:
            self.remove_bullet(bullet)

    def check_collisions(self, bullet):
        global ENEMIES_KILLED, WAVE_NUMBER
        
        if bullet.owner == self.ship:
            # проверіяем потрапляння у врага
            for enemy in self.enemyShips[:]:
                if bullet.collide_widget(enemy):
                    enemy.hp -= 1
                    play_sound('hit')
                    if enemy.hp <= 0:
                        play_sound('explosion')
                        
                        # Создаем GIF взрыв
                        explosion_size = 'large' if enemy.enemy_type == 'boss' else 'normal'
                        explosion = self.explosion_system.create_explosion(
                            pos=[enemy.center_x, enemy.center_y],
                            size=explosion_size
                        )
                        
                        # Добавляем взрыв в интерфейс
                        self.ids.front.add_widget(explosion)

                        self.add_score(enemy.points)
                        ENEMIES_KILLED += 1
                        
                        # Шанс спавна power-up
                        if randint(1, 10) <= 3:  # 30% шанс
                            self.spawn_powerup(enemy.pos)
                        
                        self.enemyShips.remove(enemy)
                        self.ids.front.remove_widget(enemy)
                        
                        # Проверяем переход на новую волну
                        if ENEMIES_KILLED % 5 == 0:
                            WAVE_NUMBER += 1
                            self.boss_spawned = False

                    self.remove_bullet(bullet)
                    break
        else:
            # проверіяем потрапляння у гравця
            if bullet.collide_widget(self.ship):
                if not SHIELD_ACTIVE:
                    self.ship.hp -= 1
                    play_sound('hit')
                    
                    # Маленький GIF взрыв при попадании в игрока
                    explosion = self.explosion_system.create_explosion(
                        pos=[self.ship.center_x, self.ship.center_y],
                        size='small'
                    )
                    self.ids.front.add_widget(explosion)

                    if self.ship.hp <= 0:
                        play_sound('explosion')
                        
                        # Большой GIF взрыв при уничтожении игрока
                        explosion = self.explosion_system.create_explosion(
                            pos=[self.ship.center_x, self.ship.center_y],
                            size='large'
                        )
                        self.ids.front.add_widget(explosion)
                        
                        self.game_over()

                self.remove_bullet(bullet)
                
    def check_powerup_collisions(self):
        for powerup in self.powerups[:]:
            if powerup.collide_widget(self.ship):
                powerup.apply_effect(self.ship)
                self.powerups.remove(powerup)
                self.ids.front.remove_widget(powerup)

    def remove_bullet(self, bullet):
        if bullet in self.bullets:
            self.bullets.remove(bullet)
            self.ids.front.remove_widget(bullet)

    def game_over(self):
        if getattr(self, '_pending_game_over', False):
            return
        self._pending_game_over = True

        # Останавливаем основной апдейт геймплея, но оставим отдельный апдейт эффектов смерти
        self.updateEvent.cancel()
        
        # Создаем большой взрыв при уничтожении игрока
        play_sound('explosion')
        explosion = self.explosion_system.create_explosion(
            pos=[self.ship.center_x, self.ship.center_y],
            size='large'
        )
        self.ids.front.add_widget(explosion)

        # Запускаем легкий апдейт взрывов/тряски, чтобы не выглядело как зависание
        if self._death_update_event is not None:
            self._death_update_event.cancel()
        self._death_update_event = Clock.schedule_interval(self._death_update, 1 / FPS)
        
        # Ждем окончания анимации взрыва, затем очищаем всё
        Clock.schedule_once(self._cleanup_and_show_game_over, 1.5)  # 1.5 сек для большого взрыва

    def _death_update(self, dt):
        # Обновляем взрывы и тряску экрана, без логики врагов/пуль/спавна
        explosions_to_remove = []
        for explosion in self.explosion_system.explosions:
            if not explosion.update(dt):
                explosions_to_remove.append(explosion)
            else:
                explosion.draw_particles()

        for explosion in explosions_to_remove:
            self.explosion_system.explosions.remove(explosion)
            if explosion in self.ids.front.children:
                self.ids.front.remove_widget(explosion)

        self.explosion_system.update(dt)
        shake_x, shake_y = self.explosion_system.get_shake_offset()
        self.ids.front.pos = (shake_x, shake_y)
        self.ids.interface.pos = (shake_x, shake_y)
        
    def _cleanup_and_show_game_over(self, dt):
        # Останавливаем death-update loop
        if self._death_update_event is not None:
            self._death_update_event.cancel()
            self._death_update_event = None
        self._pending_game_over = False

        # Полная очистка игровых объектов
        self.enemyShips.clear()
        self.bullets.clear()
        self.powerups.clear()
        self.asteroids.clear()
        
        # Сначала очищаем систему взрывов
        self.explosion_system.clear()
        
        # Затем очищаем все виджеты с игрового поля
        self.ids.front.clear_widgets()
        self.ids.front.add_widget(self.ship)  # Возвращаем корабль для следующей игры
        
        # Сбрасываем позицию интерфейса
        self.ids.front.pos = (0, 0)
        self.ids.interface.pos = (0, 0)
        
        # Переходим на экран game over
        self.manager.current = 'game_over'

    def pressKey(self, key):
        self.eventkeys[key] = True

    def releaseKey(self, key):
        self.eventkeys[key] = False

    def show_menu(self):
        self.updateEvent.cancel()
        
        if not self.pauseMenu:
            self.pauseMenu = MDDialog(
                title="Game Paused",
                text="Resume the game?",
                on_dismiss=self.resumeGame,
                buttons=[
                    MDFlatButton(
                        text="RESUME",
                        theme_text_color="Custom",
                        text_color=app.theme_cls.primary_color,
                        on_press=self.pauseStop
                    )
                ],
            )
        self.pauseMenu.open()

    def pauseStop(self, *args):
        self.pauseMenu.dismiss()

    def resumeGame(self, *args):
        self.updateEvent = Clock.schedule_interval(self.update, 1 / FPS)
    
    # Керування з клавіатури під час тестування з комп'ютера
    def _on_key_down(self, window, keycode, *args, **kwargs):
        key = key if (key := Keyboard.keycode_to_string(window, keycode)) != 'spacebar' else 'shot'
        self.eventkeys[key] = True

    def _on_key_up(self, window, keycode, *args, **kwargs):
        key = key if (key := Keyboard.keycode_to_string(window, keycode)) != 'spacebar' else 'shot'
        self.eventkeys[key] = False


class GameOverScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.particles = []
        self.game_over_animation = None
        self.final_score = 0
        self.enemies_killed = 0
        self.wave_reached = 1
        self.countdown = 0
        self.countdown_event = None
        self.auto_transition_event = None
        
    def on_enter(self, *args):
        global SCORE, ENEMIES_KILLED, WAVE_NUMBER, HIGH_SCORE
        
        # Сохраняем статистику игры
        self.final_score = SCORE
        self.enemies_killed = ENEMIES_KILLED
        self.wave_reached = WAVE_NUMBER
        
        # Проверяем и обновляем high score
        if SCORE > HIGH_SCORE:
            HIGH_SCORE = SCORE
        
        # Обновляем интерфейс с результатами
        self.update_game_over_stats()
        
        # Запускаем анимации
        self.start_game_over_animations()
        
        # Запускаем частицы фона (оптимизировано)
        Clock.schedule_interval(self.animate_background_particles, 0.2)
        
        self.start_countdown()
        
        return super().on_enter(*args)
        
    def start_countdown(self):
        # Сбрасываем старые события, если они остались
        if self.countdown_event is not None:
            self.countdown_event.cancel()
            self.countdown_event = None
        if self.auto_transition_event is not None:
            self.auto_transition_event.cancel()
            self.auto_transition_event = None

        self.countdown = 10
        self._render_countdown()
        self.countdown_event = Clock.schedule_interval(self.update_countdown, 1.0)
        self.auto_transition_event = Clock.schedule_once(self._auto_go_to_menu, 10.0)

    def _render_countdown(self):
        self.ids['countdown_label'].text = str(self.countdown)
        if self.countdown <= 3:
            self.ids['countdown_label'].color = (1, 0.2, 0.2, 1)
        else:
            self.ids['countdown_label'].color = (0.7, 0.7, 0.7, 1)

    def update_countdown(self, dt):
        self.countdown -= 1
        self._render_countdown()
        if self.countdown <= 0 and self.countdown_event is not None:
            self.countdown_event.cancel()
            self.countdown_event = None

    def _auto_go_to_menu(self, dt):
        self.manager.current = 'main'
        
    def on_leave(self, *args):
        # Полностью очищаем все при выходе с экрана
        Clock.unschedule(self.animate_background_particles)
        if self.auto_transition_event is not None:
            self.auto_transition_event.cancel()
            self.auto_transition_event = None
        if self.countdown_event is not None:
            self.countdown_event.cancel()
            self.countdown_event = None
        if self.game_over_animation:
            self.game_over_animation.cancel_all(self)
        
        # Очищаем только частицы game over, но не трогаем другие элементы
        self.particles.clear()
        self.canvas.after.clear()
        
        # Сбрасываем только анимации этого экрана
        Animation.cancel_all(self)
        
        return super().on_leave(*args)
        
    def update_game_over_stats(self):
        """Обновляет статистику на экране game over"""
        global HIGH_SCORE
        
        # Находим и обновляем метки статистики
        self.ids['final_score_label'].text = f"FINAL SCORE: {self.final_score}"
        self.ids['enemies_killed_label'].text = f"ENEMIES DESTROYED: {self.enemies_killed}"
        self.ids['wave_reached_label'].text = f"WAVE REACHED: {self.wave_reached}"
        if self.final_score >= HIGH_SCORE and self.final_score > 0:
            self.ids['high_score_label'].text = f" NEW HIGH SCORE: {HIGH_SCORE} "
            self.ids['high_score_label'].color = (1, 0.8, 0, 1)  # Золотой цвет
        else:
            self.ids['high_score_label'].text = f"HIGH SCORE: {HIGH_SCORE}"
            self.ids['high_score_label'].color = (1, 0.8, 0, 1)  # Золотой цвет

    def start_game_over_animations(self):
        """Запускает анимации game over"""
        # В Game Over должна анимироваться только иконка сердца
        heart = self.ids.get('heart_icon') if hasattr(self, 'ids') else None
        if heart is None:
            return

        Animation.cancel_all(heart)
        beat = Animation(font_size=66, duration=0.12) + Animation(font_size=56, duration=0.18)
        beat.repeat = True
        beat.start(heart)

        color_beat = Animation(color=(1, 0.35, 0.35, 1), duration=0.18) + Animation(color=(1, 0.15, 0.15, 1), duration=0.18)
        color_beat.repeat = True
        color_beat.start(heart)

    def animate_background_particles(self, dt):
        """Анимация частиц на фоне (оптимизировано)"""
        if len(self.particles) < 10 and randint(0, 20) == 0:
            self.add_background_particle()

        for particle in self.particles[:]:
            particle['y'] -= dp(2)
            particle['opacity'] -= 0.01
            particle['rotation'] += particle['rotation_speed']

            if particle['opacity'] <= 0 or particle['y'] < -dp(50):
                self.particles.remove(particle)

        if self.particles:
            self.canvas.after.clear()
            with self.canvas.after:
                for particle in self.particles:
                    Color(*particle['color'][:3], particle['opacity'])
                    PushMatrix()
                    Translate(particle['x'], particle['y'])
                    Rotate(angle=particle['rotation'])
                    Ellipse(
                        pos=[-particle['size'] / 2, -particle['size'] / 2],
                        size=[particle['size'], particle['size']],
                    )
                    PopMatrix()

    def add_background_particle(self):
        """Добавляет частицу на фон"""
        particle = {
            'x': randint(0, int(Window.width)),
            'y': Window.height + dp(50),
            'size': randint(int(dp(3)), int(dp(8))),
            'opacity': uniform(0.3, 0.7),
            'rotation': 0,
            'rotation_speed': uniform(-5, 5),
            'color': choice([
                (1, 0.2, 0.2, 1),
                (0.8, 0.2, 0.2, 1),
                (0.5, 0.1, 0.1, 1),
            ]),
        }
        self.particles.append(particle)


class MainScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.particles = []

    def on_enter(self, *args):
        self.start_animations()
        self.play_menu_music()
        return super().on_enter(*args)

    def on_leave(self, *args):
        self.stop_menu_music()
        return super().on_leave(*args)

    def play_menu_music(self):
        global BACKGROUND_MUSIC, SOUND_ENABLED, VOLUME
        if SOUND_ENABLED and BACKGROUND_MUSIC is None:
            try:
                BACKGROUND_MUSIC = SoundLoader.load('nasa-z_uki-otkrytogo-kosmosa-chast-3.mp3')
                if BACKGROUND_MUSIC:
                    BACKGROUND_MUSIC.volume = VOLUME
                    BACKGROUND_MUSIC.loop = True
                    BACKGROUND_MUSIC.play()
            except Exception as e:
                print(f"Ошибка загрузки музыки: {e}")

    def stop_menu_music(self):
        global BACKGROUND_MUSIC
        if BACKGROUND_MUSIC:
            BACKGROUND_MUSIC.stop()
            BACKGROUND_MUSIC = None

    def start_animations(self):
        Clock.schedule_once(self.pulse_play_button, 0.5)
        Clock.schedule_interval(self.animate_particles, 0.1)

    def pulse_play_button(self, dt):
        for widget in self.walk():
            if hasattr(widget, 'text') and widget.text == "PLAY":
                Animation.cancel_all(widget)
                # У MDRaisedButton нет scale, используем opacity
                pulse = Animation(opacity=0.75, duration=0.6) + Animation(opacity=1.0, duration=0.6)
                pulse.repeat = True
                widget.bind(on_press=self.stop_pulse)
                pulse.start(widget)
                break

    def stop_pulse(self, instance):
        Animation.cancel_all(instance)

    def animate_particles(self, dt):
        if len(self.particles) < 5 and randint(0, 20) == 0:
            self.add_particle()

        for particle in self.particles[:]:
            particle['y'] -= dp(2)
            particle['opacity'] -= 0.01
            if particle['opacity'] <= 0:
                self.particles.remove(particle)

    def add_particle(self):
        particle = {
            'x': randint(0, int(Window.width)),
            'y': Window.height,
            'size': randint(5, 15),
            'opacity': 0.3,
        }
        self.particles.append(particle)


class SettingsScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.difficulty = 'normal'
        self.player_name = 'Игрок'
        self.sound_enabled = True
        self.volume = 50
        self.current_theme = 'Dark'
        
    def on_enter(self, *args):
        # Обновляем состояние кнопок при входе
        self.update_button_states()
        return super().on_enter(*args)
        
    def update_button_states(self):
        # Обновляем кнопки звука
        if hasattr(self.ids, 'sound_on_btn') and hasattr(self.ids, 'sound_off_btn'):
            if self.sound_enabled:
                self.ids.sound_on_btn.md_bg_color = self.theme_cls.primary_color
                self.ids.sound_off_btn.md_bg_color = (0.5, 0.5, 0.5, 1)
            else:
                self.ids.sound_on_btn.md_bg_color = (0.5, 0.5, 0.5, 1)
                self.ids.sound_off_btn.md_bg_color = self.theme_cls.error_color
        
        # Обновляем кнопки сложности
        if hasattr(self.ids, 'easy_btn') and hasattr(self.ids, 'normal_btn') and hasattr(self.ids, 'hard_btn'):
            # Сбрасываем все кнопки
            self.ids.easy_btn.md_bg_color = (0.5, 0.5, 0.5, 1)
            self.ids.normal_btn.md_bg_color = (0.5, 0.5, 0.5, 1)
            self.ids.hard_btn.md_bg_color = (0.5, 0.5, 0.5, 1)
            
            # Подсвечиваем выбранную
            if self.difficulty == 'easy':
                self.ids.easy_btn.md_bg_color = self.theme_cls.primary_color
            elif self.difficulty == 'normal':
                self.ids.normal_btn.md_bg_color = self.theme_cls.primary_color
            elif self.difficulty == 'hard':
                self.ids.hard_btn.md_bg_color = self.theme_cls.error_color
        
        # Обновляем кнопки темы
        if hasattr(self.ids, 'dark_theme_btn') and hasattr(self.ids, 'light_theme_btn'):
            if self.current_theme == 'Dark':
                self.ids.dark_theme_btn.md_bg_color = self.theme_cls.primary_color
                self.ids.light_theme_btn.md_bg_color = (0.5, 0.5, 0.5, 1)
                self.ids.light_theme_btn.text_color = (1, 1, 1, 1)
            else:
                self.ids.dark_theme_btn.md_bg_color = (0.5, 0.5, 0.5, 1)
                self.ids.light_theme_btn.md_bg_color = (0.9, 0.9, 0.9, 1)
                self.ids.light_theme_btn.text_color = (0, 0, 0, 1)
        
    def toggle_sound(self, enabled):
        global SOUND_ENABLED, BACKGROUND_MUSIC
        self.sound_enabled = enabled
        SOUND_ENABLED = enabled
        
        # Управляем музыкой
        if BACKGROUND_MUSIC:
            if SOUND_ENABLED:
                BACKGROUND_MUSIC.play()
            else:
                BACKGROUND_MUSIC.stop()
                
        self.update_button_states()
        
    def update_volume(self, value):
        global VOLUME, BACKGROUND_MUSIC
        self.volume = int(value)
        VOLUME = self.volume / 100.0
        
        # Обновляем громкость музыки
        if BACKGROUND_MUSIC:
            BACKGROUND_MUSIC.volume = VOLUME
            
        if hasattr(self.ids, 'volume_label'):
            self.ids.volume_label.text = f"Громкость: {self.volume}%"
        
    def set_difficulty(self, level):
        self.difficulty = level
        # Изменяем параметры игры в зависимости от сложности
        if level == 'easy':
            global SPAWN_ENEMY_TIME, HP_DEF, FIRE_RATE_MIN
            SPAWN_ENEMY_TIME = 3
            HP_DEF = 5
            FIRE_RATE_MIN = 0.3
        elif level == 'normal':
            SPAWN_ENEMY_TIME = 2
            HP_DEF = 3
            FIRE_RATE_MIN = 0.5
        elif level == 'hard':
            SPAWN_ENEMY_TIME = 1
            HP_DEF = 2
            FIRE_RATE_MIN = 0.7
            
        self.update_button_states()
            
    def set_theme(self, theme):
        self.current_theme = theme
        app = MDApp.get_running_app()
        app.theme_cls.theme_style = theme
        self.update_button_states()
        
    def save_name(self, name):
        if name.strip():
            self.player_name = name.strip()
            # Сохраняем имя в глобальную переменную для доступа в игре
            global PLAYER_NAME
            PLAYER_NAME = self.player_name


class ShooterApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Purple"

        self.sm = MDScreenManager()

        self.sm.add_widget(MainScreen(name='main'))
        self.sm.add_widget(SettingsScreen(name='settings'))
        self.sm.add_widget(GameScreen(name='game'))
        self.sm.add_widget(GameOverScreen(name='game_over'))

        return self.sm


if platform != 'android':
    Window.size = (450, 900)
    Window.top = 100
    Window.left = 600

app = ShooterApp()
app.run()
