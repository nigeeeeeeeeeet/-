"""
Менеджер текстур и спрайт-атлас
Оптимизированная загрузка и управление изображениями
"""

from typing import Dict, Optional, Tuple, List
from kivy.core.image import Image as CoreImage
from kivy.uix.image import Image
from kivy.graphics.texture import Texture
from kivy.cache import Cache
from kivy.logger import Logger
import os


class TextureManager:
    """Управление текстурами с кэшированием и оптимизацией"""
    
    def __init__(self):
        self._textures: Dict[str, Texture] = {}
        self._sprite_atlas: Optional[Texture] = None
        self._atlas_regions: Dict[str, Tuple[int, int, int, int]] = {}
        self.cache_category = 'textures'
        
    def load_texture(self, name: str, path: str, force_reload: bool = False) -> Optional[Texture]:
        """Загрузить текстуру с кэшированием"""
        if not force_reload and name in self._textures:
            return self._textures[name]
            
        if not os.path.exists(path):
            Logger.error(f"TextureManager: Файл не найден: {path}")
            return None
            
        try:
            # Проверяем кэш Kivy
            cached_texture = Cache.get(self.cache_category, path)
            if cached_texture and not force_reload:
                self._textures[name] = cached_texture
                return cached_texture
                
            # Загружаем новую текстуру
            core_image = CoreImage(path)
            texture = core_image.texture
            
            # Кэшируем
            Cache.append(self.cache_category, path, texture)
            self._textures[name] = texture
            
            Logger.info(f"TextureManager: Загружена текстура '{name}' из {path}")
            return texture
            
        except Exception as e:
            Logger.error(f"TextureManager: Ошибка загрузки текстуры {path}: {e}")
            return None
    
    def get_texture(self, name: str) -> Optional[Texture]:
        """Получить загруженную текстуру"""
        return self._textures.get(name)
    
    def create_sprite_image(self, texture_name: str) -> Image:
        """Создать Image виджет с текстурой"""
        texture = self.get_texture(texture_name)
        if not texture:
            # Создаем заглушку если текстура не найдена
            img = Image()
            img.color = (1, 0, 1, 1)  # Фиолетовый для отладки
            return img
            
        img = Image()
        img.texture = texture
        return img
    
    def preload_textures(self, asset_paths: Dict[str, str]) -> None:
        """Предзагрузить все текстуры"""
        Logger.info("TextureManager: Предзагрузка текстур...")
        
        loaded_count = 0
        for name, path in asset_paths.items():
            if path.endswith(('.png', '.jpg', '.jpeg', '.gif')):
                if self.load_texture(name, path):
                    loaded_count += 1
                    
        Logger.info(f"TextureManager: Загружено {loaded_count} текстур")
    
    def create_atlas(self, textures: Dict[str, Texture], atlas_size: Tuple[int, int] = (2048, 2048)) -> bool:
        """Создать спрайт-атлас из нескольких текстур"""
        try:
            from kivy.graphics import Fbo, Color, Rectangle, ClearBuffers, Translate
            
            # Создаем FBO для атласа
            fbo = Fbo(size=atlas_size)
            
            with fbo:
                ClearBuffers()
                Color(1, 1, 1, 1)
                
                current_x = 0
                current_y = 0
                max_height = 0
                
                for name, texture in textures.items():
                    # Проверяем помещается ли текстура
                    if current_x + texture.width > atlas_size[0]:
                        current_x = 0
                        current_y += max_height
                        max_height = 0
                        
                    if current_y + texture.height > atlas_size[1]:
                        Logger.warning(f"TextureManager: Атлас переполнен, текстура {name} не помещается")
                        continue
                        
                    # Добавляем текстуру в атлас
                    Rectangle(
                        texture=texture,
                        pos=(current_x, current_y),
                        size=(texture.width, texture.height)
                    )
                    
                    # Сохраняем координаты региона
                    self._atlas_regions[name] = (
                        current_x, current_y,
                        texture.width, texture.height
                    )
                    
                    current_x += texture.width
                    max_height = max(max_height, texture.height)
            
            # Получаем текстуру атласа
            self._sprite_atlas = fbo.texture
            Logger.info(f"TextureManager: Спрайт-атлас создан размером {atlas_size}")
            return True
            
        except Exception as e:
            Logger.error(f"TextureManager: Ошибка создания атласа: {e}")
            return False
    
    def get_atlas_region(self, name: str) -> Optional[Tuple[int, int, int, int]]:
        """Получить координаты региона в атласе"""
        return self._atlas_regions.get(name)
    
    def create_atlas_image(self, region_name: str) -> Image:
        """Создать Image виджет из региона атласа"""
        if not self._sprite_atlas:
            Logger.error("TextureManager: Атлас не создан")
            return Image()
            
        region = self.get_atlas_region(region_name)
        if not region:
            Logger.error(f"TextureManager: Регион '{region_name}' не найден в атласе")
            return Image()
            
        x, y, w, h = region
        
        # Создаем текстуру из региона атласа
        from kivy.graphics.texture import TextureRegion
        region_texture = TextureRegion.create_from_atlas(
            self._sprite_atlas, x, y, w, h
        )
        
        img = Image()
        img.texture = region_texture
        img.size = (w, h)
        
        return img
    
    def clear_cache(self) -> None:
        """Очистить кэш текстур"""
        Cache.remove(self.cache_category)
        self._textures.clear()
        self._atlas_regions.clear()
        self._sprite_atlas = None
        Logger.info("TextureManager: Кэш очищен")
    
    def get_memory_usage(self) -> Dict[str, int]:
        """Получить информацию об использовании памяти"""
        total_memory = 0
        texture_info = {}
        
        for name, texture in self._textures.items():
            memory = texture.width * texture.height * 4  # RGBA
            texture_info[name] = memory
            total_memory += memory
            
        texture_info['total'] = total_memory
        return texture_info


# Глобальный экземпляр менеджера текстур
texture_manager = TextureManager()
