"""
Менеджер звуковых эффектов
"""

from config import SOUND_ENABLED, VOLUME, SHOT_SOUND, EXPLOSION_SOUND, HIT_SOUND


def play_sound(sound_name: str) -> None:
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
