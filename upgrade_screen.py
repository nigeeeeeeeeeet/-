"""
Экран улучшений между волнами
Позволяет игроку покупать улучшения за очки
"""

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.card import MDCard
from kivymd.uix.scrollview import MDScrollView
from kivy.metrics import dp
from kivy.clock import Clock
from typing import Dict, Any, Optional
from upgrade_system import upgrade_system
from kivymd.app import MDApp


class UpgradeCard(MDCard):
    """Карточка улучшения"""
    
    def __init__(self, upgrade, on_purchase_callback, **kwargs):
        super().__init__(**kwargs)
        self.upgrade = upgrade
        self.on_purchase_callback = on_purchase_callback
        self.size_hint_y = None
        self.height = dp(120)
        self.padding = dp(10)
        self.spacing = dp(5)
        
        self._build_content()
    
    def _build_content(self) -> None:
        """Построить содержимое карточки"""
        main_layout = MDBoxLayout(orientation='vertical', spacing=dp(5))
        
        # Название и уровень
        title_layout = MDBoxLayout(size_hint_y=None, height=dp(30))
        title_label = MDLabel(
            text=self.upgrade.get_effect_description(),
            font_size='16sp',
            bold=True,
            size_hint_x=0.8
        )
        cost_label = MDLabel(
            text=f"{self.upgrade.get_current_cost()} pts",
            font_size='14sp',
            size_hint_x=0.2,
            halign='right'
        )
        
        title_layout.add_widget(title_label)
        title_layout.add_widget(cost_label)
        
        # Описание
        desc_label = MDLabel(
            text=self.upgrade.description,
            font_size='12sp',
            size_hint_y=None,
            height=dp(40),
            color=(0.7, 0.7, 0.7, 1)
        )
        
        # Кнопка покупки
        self.purchase_btn = MDRaisedButton(
            text="КУПИТЬ",
            size_hint_x=None,
            width=dp(100),
            size_hint_y=None,
            height=dp(35),
            font_size='12sp',
            on_press=self._on_purchase_press
        )
        
        main_layout.add_widget(title_layout)
        main_layout.add_widget(desc_label)
        main_layout.add_widget(self.purchase_btn)
        
        self.add_widget(main_layout)
        self._update_state()
    
    def _update_state(self, available_score: int = 0) -> None:
        """Обновить состояние карточки"""
        can_upgrade = self.upgrade.can_upgrade(available_score)
        
        if self.upgrade.current_level >= self.upgrade.max_level:
            self.purchase_btn.text = "МАКС"
            self.purchase_btn.disabled = True
            self.md_bg_color = (0.3, 0.3, 0.3, 1)
        elif not can_upgrade:
            self.purchase_btn.text = "НЕДОСТАТОЧНО ОЧКОВ"
            self.purchase_btn.disabled = True
            self.md_bg_color = (0.5, 0.3, 0.3, 1)
        else:
            self.purchase_btn.text = "КУПИТЬ"
            self.purchase_btn.disabled = False
            self.md_bg_color = (0.2, 0.6, 0.2, 1)
    
    def _on_purchase_press(self, instance) -> None:
        """Обработать нажатие покупки"""
        if self.on_purchase_callback:
            self.on_purchase_callback(self.upgrade)
    
    def update_score(self, available_score: int) -> None:
        """Обновить доступные очки"""
        self._update_state(available_score)


class UpgradeScreen(MDScreen):
    """Экран улучшений"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.available_score = 0
        self.upgrade_cards: Dict[str, UpgradeCard] = {}
        
    def on_enter(self, *args) -> None:
        """Вызывается при входе на экран"""
        # Получаем очки из игры без циклического импорта
        app = MDApp.get_running_app()
        if hasattr(app, 'sm') and app.sm:
            game_screen = app.sm.get_screen('game')
            if hasattr(game_screen, 'get_score'):
                self.available_score = game_screen.get_score()
            else:
                # Fallback через глобальную переменную
                from config import SCORE
                self.available_score = SCORE
        else:
            from config import SCORE
            self.available_score = SCORE
        
        self._build_ui()
        self._update_all_cards()
        
        return super().on_enter(*args)
    
    def _build_ui(self) -> None:
        """Построить интерфейс"""
        # Главный layout
        main_layout = MDBoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        
        # Заголовок
        header_layout = MDBoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10))
        
        back_btn = MDIconButton(
            icon="arrow-left",
            size_hint_x=None,
            width=dp(50),
            on_press=self._go_back
        )
        
        title_label = MDLabel(
            text="УЛУЧШЕНИЯ КОРАБЛЯ",
            font_size='24sp',
            bold=True,
            size_hint_x=0.8,
            halign='center'
        )
        
        score_label = MDLabel(
            text=f"ОЧКИ: {self.available_score}",
            font_size='18sp',
            size_hint_x=0.2,
            halign='right',
            color=(1, 0.8, 0, 1)
        )
        
        header_layout.add_widget(back_btn)
        header_layout.add_widget(title_label)
        header_layout.add_widget(score_label)
        
        # Содержимое с прокруткой
        scroll_content = MDBoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None)
        scroll_content.bind(minimum_height=scroll_content.setter('height'))
        
        # Добавляем карточки улучшений
        for upgrade_id, upgrade in upgrade_system.upgrades.items():
            card = UpgradeCard(upgrade, self._on_purchase_upgrade)
            self.upgrade_cards[upgrade_id] = card
            scroll_content.add_widget(card)
        
        # ScrollView
        scroll_view = MDScrollView(size_hint=(1, 1))
        scroll_view.add_widget(scroll_content)
        
        # Кнопка продолжения
        continue_btn = MDRaisedButton(
            text="ПРОДОЛЖИТЬ",
            size_hint_x=None,
            width=dp(200),
            size_hint_y=None,
            height=dp(50),
            font_size='18sp',
            pos_hint={'center_x': 0.5},
            on_press=self._continue_game
        )
        
        # Собираем все вместе
        main_layout.add_widget(header_layout)
        main_layout.add_widget(scroll_view)
        main_layout.add_widget(continue_btn)
        
        self.add_widget(main_layout)
    
    def _on_purchase_upgrade(self, upgrade) -> None:
        """Обработать покупку улучшения"""
        success, new_score, effect = upgrade_system.purchase_upgrade(upgrade.id, self.available_score)
        
        if success:
            self.available_score = new_score
            self._update_all_cards()
            self._update_score_display()
            
            # Показываем эффект покупки
            self._show_purchase_effect(upgrade)
        else:
            # Показываем сообщение об ошибке
            self._show_error_message("Недостаточно очков для покупки!")
    
    def _update_all_cards(self) -> None:
        """Обновить все карточки"""
        for card in self.upgrade_cards.values():
            card.update_score(self.available_score)
    
    def _update_score_display(self) -> None:
        """Обновить отображение очков"""
        # Находим label с очками и обновляем
        for widget in self.walk():
            if isinstance(widget, MDLabel) and "ОЧКИ:" in widget.text:
                widget.text = f"ОЧКИ: {self.available_score}"
                break
    
    def _show_purchase_effect(self, upgrade) -> None:
        """Показать эффект покупки"""
        # Здесь можно добавить анимацию или звук
        print(f"Куплено улучшение: {upgrade.name}")
    
    def _show_error_message(self, message: str) -> None:
        """Показать сообщение об ошибке"""
        # Здесь можно добавить диалоговое окно
        print(f"Ошибка: {message}")
    
    def _go_back(self, instance) -> None:
        """Вернуться назад"""
        self.manager.current = 'game_over'
    
    def _continue_game(self, instance) -> None:
        """Продолжить игру со следующей волной"""
        # Применяем улучшения к кораблю
        game_screen = self.manager.get_screen('game')
        if game_screen and hasattr(game_screen, 'ship'):
            upgrade_system.apply_upgrades_to_ship(game_screen.ship)
        
        # Возвращаемся в игру
        self.manager.current = 'game'
    
    def on_leave(self, *args) -> None:
        """Вызывается при выходе с экрана"""
        # Очищаем виджеты
        self.clear_widgets()
        self.upgrade_cards.clear()
        
        return super().on_leave(*args)
