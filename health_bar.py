"""
Индикаторы здоровья для врагов
Показывают HP врагов над ними
"""

from kivymd.uix.widget import MDWidget
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from typing import Optional


class HealthBar(MDWidget):
    """Индикатор здоровья"""
    
    def __init__(self, target_widget, **kwargs):
        super().__init__(**kwargs)
        self.target = target_widget
        self.size = (dp(40), dp(4))
        self.max_hp = getattr(target_widget, 'max_hp', 1)
        self.current_hp = getattr(target_widget, 'hp', self.max_hp)
        
        # Цвета для разных уровней здоровья
        self.colors = {
            'high': (0, 1, 0, 1),      # Зеленый
            'medium': (1, 1, 0, 1),    # Желтый
            'low': (1, 0.5, 0, 1),    # Оранжевый
            'critical': (1, 0, 0, 1)    # Красный
        }
        
        self._create_graphics()
        
    def _create_graphics(self) -> None:
        """Создать графику индикатора"""
        with self.canvas:
            # Фон (темная полоса)
            Color(0.2, 0.2, 0.2, 0.8)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
            
            # Полоса здоровья
            Color(*self._get_health_color())
            self.health_rect = Rectangle(pos=self.pos, size=self.size)
    
    def _get_health_color(self) -> tuple:
        """Получить цвет в зависимости от уровня здоровья"""
        hp_percent = self.current_hp / self.max_hp
        
        if hp_percent > 0.6:
            return self.colors['high']
        elif hp_percent > 0.3:
            return self.colors['medium']
        elif hp_percent > 0.1:
            return self.colors['low']
        else:
            return self.colors['critical']
    
    def update_health(self, new_hp: int) -> None:
        """Обновить здоровье"""
        self.current_hp = max(0, min(new_hp, self.max_hp))
        
        # Обновляем размер полосы здоровья
        health_width = self.size[0] * (self.current_hp / self.max_hp)
        self.health_rect.size = (health_width, self.size[1])
        
        # Обновляем цвет
        new_color = self._get_health_color()
        with self.canvas:
            Color(*new_color)
            Rectangle(pos=self.health_rect.pos, size=self.health_rect.size)
    
    def update_position(self) -> None:
        """Обновить позицию индикатора"""
        if self.target:
            # Размещаем индикатор над врагом
            self.center_x = self.target.center_x
            self.y = self.target.top + dp(5)
            
            # Обновляем позицию графики
            self.bg_rect.pos = self.pos
            self.health_rect.pos = self.pos
    
    def show(self) -> None:
        """Показать индикатор"""
        self.opacity = 1
        self.disabled = False
    
    def hide(self) -> None:
        """Скрыть индикатор"""
        self.opacity = 0
        self.disabled = True


class HealthBarManager:
    """Менеджер индикаторов здоровья"""
    
    def __init__(self):
        self.health_bars = {}  # widget -> HealthBar
        self.parent_widget = None
        
    def set_parent(self, parent_widget) -> None:
        """Установить родительский виджет для индикаторов"""
        self.parent_widget = parent_widget
    
    def add_health_bar(self, target_widget) -> Optional[HealthBar]:
        """Добавить индикатор здоровья для виджета"""
        if target_widget in self.health_bars:
            return self.health_bars[target_widget]
        
        if not self.parent_widget:
            return None
        
        # Создаем индикатор
        health_bar = HealthBar(target_widget)
        health_bar.update_position()
        
        # Добавляем на родительский виджет
        self.parent_widget.add_widget(health_bar)
        
        # Сохраняем ссылку
        self.health_bars[target_widget] = health_bar
        
        return health_bar
    
    def update_health_bar(self, target_widget, new_hp: int) -> None:
        """Обновить индикатор здоровья"""
        if target_widget in self.health_bars:
            self.health_bars[target_widget].update_health(new_hp)
    
    def update_positions(self) -> None:
        """Обновить позиции всех индикаторов"""
        for health_bar in self.health_bars.values():
            health_bar.update_position()
    
    def remove_health_bar(self, target_widget) -> None:
        """Удалить индикатор здоровья"""
        if target_widget in self.health_bars:
            health_bar = self.health_bars[target_widget]
            
            # Удаляем с родительского виджета
            if self.parent_widget and health_bar in self.parent_widget.children:
                self.parent_widget.remove_widget(health_bar)
            
            # Удаляем из словаря
            del self.health_bars[target_widget]
    
    def clear_all(self) -> None:
        """Очистить все индикаторы"""
        if self.parent_widget:
            for health_bar in self.health_bars.values():
                if health_bar in self.parent_widget.children:
                    self.parent_widget.remove_widget(health_bar)
        
        self.health_bars.clear()
    
    def show_all(self) -> None:
        """Показать все индикаторы"""
        for health_bar in self.health_bars.values():
            health_bar.show()
    
    def hide_all(self) -> None:
        """Скрыть все индикаторы"""
        for health_bar in self.health_bars.values():
            health_bar.hide()


# Глобальный экземпляр менеджера
health_bar_manager = HealthBarManager()
