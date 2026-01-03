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
from kivy.graphics import Color, Ellipse, Rectangle
from kivy.core.audio import SoundLoader
from math import cos, sin, radians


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
            if self.enemy_type == 'shooting':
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

class ExplosionAnimation(MDWidget):
    def __init__(self, pos, size='normal', **kwargs):
        super().__init__(**kwargs)
        self.pos = pos
        self.size = self.get_explosion_size(size)
        self.source = 'assets/explosion-12681.gif'
        self.allow_stretch = True
        self.keep_ratio = False
        self.anim_duration = 1.0  # Длительность анимации
        self.time_alive = 0
        self.opacity = 1.0
        
        # Добавляем визуальный эффект - прямоугольник с цветом взрыва
        with self.canvas.before:
            Color(1, 0.5, 0, 0.8)  # Оранжевый цвет взрыва
            self.rect = Rectangle(pos=self.pos, size=self.size)
        
    def get_explosion_size(self, size):
        if size == 'small':
            return dp(60), dp(60)
        elif size == 'large':
            return dp(150), dp(150)
        else:  # normal
            return dp(100), dp(100)
            
    def update(self, dt):
        self.time_alive += dt
        
        # Анимация появления и исчезновения
        if self.time_alive < 0.2:
            self.opacity = self.time_alive / 0.2
        elif self.time_alive > self.anim_duration - 0.2:
            self.opacity = (self.anim_duration - self.time_alive) / 0.2
            
        # Анимация расширения для эффекта взрыва
        scale = 1.0 + (self.time_alive / self.anim_duration) * 0.5
        current_size = [self.size[0] * scale, self.size[1] * scale]
        current_pos = [
            self.pos[0] - (current_size[0] - self.size[0]) / 2,
            self.pos[1] - (current_size[1] - self.size[1]) / 2
        ]
        
        # Обновляем прямоугольник
        self.rect.pos = current_pos
        self.rect.size = current_size
        
        # Изменяем цвет во времени
        progress = self.time_alive / self.anim_duration
        if progress < 0.5:
            # От оранжевого к желтому
            r = 1.0
            g = 0.5 + progress * 0.5
            b = progress * 0.5
        else:
            # От желтого к красному
            r = 1.0
            g = 1.0 - (progress - 0.5) * 1.0
            b = 0.5 - (progress - 0.5) * 0.5
            
        self.canvas.before.children[0].rgba = (r, g, b, self.opacity * 0.8)
            
        return self.time_alive < self.anim_duration

class ExplosionSystem:
    def __init__(self):
        self.explosions = []
        
    def create_explosion(self, pos, size='normal'):
        # Получаем размер взрыва для точного центрирования
        if size == 'small':
            explosion_size = dp(60)
        elif size == 'large':
            explosion_size = dp(150)
        else:  # normal
            explosion_size = dp(100)
            
        explosion = ExplosionAnimation(
            pos=[pos[0] - explosion_size/2, pos[1] - explosion_size/2],  # Точный центр
            size=size
        )
        self.explosions.append(explosion)
        return explosion
            
    def update(self, dt):
        # Обновляем все взрывы
        for explosion in self.explosions[:]:
            if not explosion.update(dt):
                self.explosions.remove(explosion)
                
    def clear(self):
        self.explosions.clear()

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
        
        self.updateEvent = Clock.schedule_interval(self.update, 1 / FPS)
        # головний корабель
        self.ship = self.ids.ship
        self.ship.hp = self.ship.max_hp
        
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
        
        # Обновляем систему взрывов и удаляем завершенные
        for explosion in self.explosion_system.explosions[:]:
            if not explosion.update(dt):
                self.explosion_system.explosions.remove(explosion)
                self.ids.front.remove_widget(explosion)
            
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

    def manage_bullets(self):
        for bullet in self.bullets[:]:
            bullet.y += BULLET_SPEED * bullet.direction

            # Перевірка колізії
            self.check_collisions(bullet)
            
            # Перевірка виходу за рамки вікна
            if bullet.top < 0 or bullet.y > Window.height:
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
                    
                    print(self.ship.hp)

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
        self.updateEvent.cancel()
        # Видалення ворогів
        for enemy in self.enemyShips[:]:
            self.enemyShips.remove(enemy)
            self.ids.front.remove_widget(enemy)
        # Видалення куль
        for bullet in self.bullets[:]:
            self.ids.front.remove_widget(bullet)
            self.bullets.remove(bullet)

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
    pass


class MainScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.particles = []
        
    def on_enter(self, *args):
        # Запускаем анимации при входе в главное меню
        self.start_animations()
        # Включаем музыку главного меню
        self.play_menu_music()
        return super().on_enter(*args)
        
    def on_leave(self, *args):
        # Останавливаем музыку при выходе из меню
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
        # Анимация пульсации для кнопки PLAY
        Clock.schedule_once(self.pulse_play_button, 0.5)
        # Анимация частиц фона
        Clock.schedule_interval(self.animate_particles, 0.1)
        
    def pulse_play_button(self, dt):
        # Находим кнопку PLAY и добавляем пульсацию
        for child in self.children:
            if hasattr(child, 'children'):
                for widget in child.children:
                    if hasattr(widget, 'text') and widget.text == "PLAY":
                        # Создаем пульсирующую анимацию
                        pulse = Animation(scale=1.05, duration=0.8) + Animation(scale=1.0, duration=0.8)
                        pulse.repeat = True
                        widget.bind(on_press=self.stop_pulse)
                        pulse.start(widget)
                        break
                        
    def stop_pulse(self, instance):
        # Останавливаем пульсацию при нажатии
        Animation.cancel_all(instance)
        
    def animate_particles(self, dt):
        # Добавляем случайные частицы на фон
        if len(self.particles) < 5 and randint(0, 20) == 0:
            self.add_particle()
            
        # Обновляем позиции частиц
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
            'opacity': 0.3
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
