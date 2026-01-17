"""
Конфигурационный файл игры
Содержит все константы и настройки
"""

from typing import Dict, Tuple
from kivy.metrics import dp

# Игровые константы
FPS = 60
BULLET_SPEED = dp(10)
SHIP_SPEED = dp(5)

# Направления
DIR_UP = 1
DIR_DOWN = -1

# Настройки спавна врагов
SPAWN_ENEMY_TIME = 2
ENEMIES_PER_WAVE = 5
BOSS_SPAWN_INTERVAL = 5  # Каждые N врагов

# Характеристики корабля
HP_DEF = 3
FIRE_RATE_MIN = 0.5
FIRE_RATE_MEDIUM = 2
FIRE_RATE_DEF = FIRE_RATE_MIN

# Игрок
PLAYER_NAME = "Игрок"

# Звуковые настройки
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

# Пути к ресурсам
ASSET_PATHS = {
    'player_ship': 'assets/images/rocket.png',
    'enemy_ship': 'assets/images/ufo.png',
    'cosmos_bg': 'assets/images/cosmos.jpg',
    'planets_bg': 'assets/images/planets.png',
    'explosion_gif': 'assets/explosion-12681.gif',
    'background_music': 'nasa-z_uki-otkrytogo-kosmosa-chast-3.mp3',
    'asteroid': 'assets/images/asteroid.png'
}

# Типы врагов и их характеристики
ENEMY_TYPES: Dict[str, Dict] = {
    'normal': {
        'speed': dp(3),
        'hp': 2,
        'fire_rate': 2.0,
        'points': 100,
        'shoot_chance': 0.02,
        'min_wave': 1
    },
    'fast': {
        'speed': dp(5),
        'hp': 1,
        'fire_rate': 3.0,
        'points': 150,
        'shoot_chance': 0.01,
        'min_wave': 2
    },
    'armored': {
        'speed': dp(1),
        'hp': 3,
        'fire_rate': 1.5,
        'points': 300,
        'shoot_chance': 0.03,
        'min_wave': 3
    },
    'shooting': {
        'speed': dp(2),
        'hp': 2,
        'fire_rate': 1.0,
        'points': 250,
        'shoot_chance': 0.05,
        'min_wave': 4
    },
    'sniper': {
        'speed': dp(1.5),
        'hp': 2,
        'fire_rate': 2.5,
        'points': 200,
        'shoot_chance': 0.08,
        'min_wave': 5,
        'special': 'precise_shots'
    },
    'kamikaze': {
        'speed': dp(8),
        'hp': 1,
        'fire_rate': 999.0,  # Не стреляет
        'points': 180,
        'shoot_chance': 0.0,
        'min_wave': 6,
        'special': 'explosive'
    },
    'healer': {
        'speed': dp(2),
        'hp': 2,
        'fire_rate': 3.0,
        'points': 220,
        'shoot_chance': 0.03,
        'min_wave': 7,
        'special': 'heals_allies'
    },
    'teleporter': {
        'speed': dp(4),
        'hp': 2,
        'fire_rate': 1.8,
        'points': 280,
        'shoot_chance': 0.04,
        'min_wave': 8,
        'special': 'teleport'
    },
    'boss': {
        'speed': dp(1),
        'hp': 10,
        'fire_rate': 0.8,
        'points': 1000,
        'shoot_chance': 0.1,
        'min_wave': 1,
        'size': (dp(150), dp(150))
    }
}

# Power-up типы
POWERUP_TYPES = ['shield', 'rapid_fire', 'multi_shot', 'health']
POWERUP_SPAWN_CHANCE = 0.3  # 30% шанс
POWERUP_SIZE = (dp(40), dp(40))
POWERUP_SPEED = dp(2)

# Настройки сложности
DIFFICULTY_SETTINGS = {
    'easy': {
        'spawn_time': 3,
        'player_hp': 5,
        'fire_rate': 0.3
    },
    'normal': {
        'spawn_time': 2,
        'player_hp': 3,
        'fire_rate': 0.5
    },
    'hard': {
        'spawn_time': 1,
        'player_hp': 2,
        'fire_rate': 0.7
    }
}

# Настройки взрывов
EXPLOSION_SIZES = {
    'small': (dp(80), dp(80)),
    'normal': (dp(120), dp(120)),
    'large': (dp(200), dp(200))
}

# Настройки частиц
PARTICLE_COUNTS = {
    'small': 20,
    'normal': 30,
    'large': 40
}

DEBRIS_COUNTS = {
    'small': 5,
    'normal': 8,
    'large': 12
}

# Настройки тряски экрана
SCREEN_SHAKE = {
    'small': {'intensity': dp(8), 'duration': 0.25},
    'normal': {'intensity': dp(15), 'duration': 0.4},
    'large': {'intensity': dp(25), 'duration': 0.6}
}

# Настройки пространственного разбиения для коллизий
GRID_SIZE = dp(100)  # Размер ячейки сетки

# Цветовые схемы
COLORS = {
    'explosion_colors': [
        (1, 0.8, 0, 1),  # Желтый
        (1, 0.4, 0, 1),  # Оранжевый
        (1, 0, 0, 1),    # Красный
        (0.8, 0.8, 1, 1) # Голубой
    ],
    'debris_colors': [
        (0.3, 0.3, 0.3, 1),
        (0.5, 0.5, 0.5, 1),
        (0.7, 0.7, 0.7, 1)
    ],
    'powerup_colors': {
        'shield': (0, 1, 1, 1),      # Голубой
        'rapid_fire': (1, 1, 0, 1),   # Желтый
        'multi_shot': (1, 0, 1, 1),   # Пурпурный
        'health': (0, 1, 0, 1)        # Зеленый
    }
}

# Настройки UI
UI_SETTINGS = {
    'button_sizes': {
        'control': (dp(60), dp(60)),
        'shoot': (dp(70), dp(70)),
        'pause': (dp(50), dp(50))
    },
    'font_sizes': {
        'title': '48sp',
        'subtitle': '32sp',
        'normal': '24sp',
        'small': '16sp'
    }
}

# Настройки инкрементальной сложности
WAVE_DIFFICULTY_MULTIPLIER = {
    'spawn_rate': 0.9,      # Уменьшение времени спавна на 10% за волну
    'enemy_speed': 1.05,    # Увеличение скорости врагов на 5% за волну
    'enemy_hp': 1.1,        # Увеличение HP врагов на 10% за волну
    'points_multiplier': 1.15 # Увеличение очков на 15% за волну
}
