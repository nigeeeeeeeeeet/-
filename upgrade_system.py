"""
Система улучшений корабля между волнами
Позволяет игроку улучшать характеристики корабля за очки
"""

from typing import Dict, List, Optional, Any
from kivy.metrics import dp
from config import *


class Upgrade:
    """Класс улучшения"""
    
    def __init__(self, upgrade_id: str, name: str, description: str, 
                 cost: int, max_level: int, effect: Dict[str, Any]):
        self.id = upgrade_id
        self.name = name
        self.description = description
        self.cost = cost
        self.max_level = max_level
        self.effect = effect
        self.current_level = 0
        self.purchased = False
        
    def get_current_cost(self) -> int:
        """Получить текущую стоимость улучшения"""
        return int(self.cost * (1.5 ** self.current_level))
    
    def can_upgrade(self, score: int) -> bool:
        """Проверить можно ли улучшить"""
        return (self.current_level < self.max_level and 
                score >= self.get_current_cost())
    
    def upgrade(self) -> Dict[str, Any]:
        """Применить улучшение"""
        if self.current_level < self.max_level:
            self.current_level += 1
            self.purchased = True
            return self.effect
        return {}
    
    def get_effect_description(self) -> str:
        """Получить описание эффекта"""
        if self.current_level >= self.max_level:
            return f"{self.name} (MAX)"
        
        effect_desc = ""
        for key, value in self.effect.items():
            if key == "hp_bonus":
                effect_desc = f"+{value} HP"
            elif key == "fire_rate_bonus":
                effect_desc = f"Скорострельность +{int((1-value)*100)}%"
            elif key == "speed_bonus":
                effect_desc = f"Скорость +{int((value-1)*100)}%"
            elif key == "damage_bonus":
                effect_desc = f"Урон x{value}"
            elif key == "shield_duration":
                effect_desc = f"Щит {value}с"
                
        return f"{self.name} ({self.current_level}/{self.max_level}) - {effect_desc}"


class UpgradeSystem:
    """Система управления улучшениями"""
    
    def __init__(self):
        self.upgrades: Dict[str, Upgrade] = {}
        self.total_spent = 0
        self._init_upgrades()
        
    def _init_upgrades(self) -> None:
        """Инициализировать доступные улучшения"""
        upgrades_data = [
            {
                'upgrade_id': 'hp_boost',
                'name': 'Усиление корпуса',
                'description': 'Увеличивает максимальное здоровье корабля',
                'cost': 100,
                'max_level': 5,
                'effect': {'hp_bonus': 1}
            },
            {
                'upgrade_id': 'fire_rate_boost',
                'name': 'Улучшенное оружие',
                'description': 'Увеличивает скорострельность',
                'cost': 150,
                'max_level': 5,
                'effect': {'fire_rate_bonus': 0.9}
            },
            {
                'upgrade_id': 'speed_boost',
                'name': 'Улучшенные двигатели',
                'description': 'Увеличивает скорость движения',
                'cost': 120,
                'max_level': 5,
                'effect': {'speed_bonus': 1.1}
            },
            {
                'upgrade_id': 'damage_boost',
                'name': 'Пробивные снаряды',
                'description': 'Увеличивает урон',
                'cost': 200,
                'max_level': 3,
                'effect': {'damage_bonus': 1.5}
            },
            {
                'upgrade_id': 'shield_boost',
                'name': 'Усиленный щит',
                'description': 'Увеличивает время действия щита',
                'cost': 180,
                'max_level': 4,
                'effect': {'shield_duration': 5}
            },
            {
                'upgrade_id': 'multi_shot_upgrade',
                'name': 'Тройной выстрел',
                'description': 'Позволяет стрелять тремя снарядами',
                'cost': 300,
                'max_level': 1,
                'effect': {'multi_shot': True}
            },
            {
                'upgrade_id': 'auto_aim',
                'name': 'Авто-прицел',
                'description': 'Легкое наведение на ближайших врагов',
                'cost': 250,
                'max_level': 1,
                'effect': {'auto_aim': True}
            }
        ]
        
        for data in upgrades_data:
            self.upgrades[data['upgrade_id']] = Upgrade(**data)
    
    def get_upgrade(self, upgrade_id: str) -> Optional[Upgrade]:
        """Получить улучшение по ID"""
        return self.upgrades.get(upgrade_id)
    
    def can_afford_any(self, score: int) -> bool:
        """Проверить есть ли доступные улучшения"""
        for upgrade in self.upgrades.values():
            if upgrade.can_upgrade(score):
                return True
        return False
    
    def get_available_upgrades(self, score: int) -> List[Upgrade]:
        """Получить список доступных для покупки улучшений"""
        available = []
        for upgrade in self.upgrades.values():
            if upgrade.can_upgrade(score):
                available.append(upgrade)
        return available
    
    def purchase_upgrade(self, upgrade_id: str, score: int) -> tuple[bool, int, Dict[str, Any]]:
        """Купить улучшение"""
        upgrade = self.get_upgrade(upgrade_id)
        if not upgrade:
            return False, score, {}
        
        cost = upgrade.get_current_cost()
        if score < cost:
            return False, score, {}
        
        effect = upgrade.upgrade()
        self.total_spent += cost
        
        return True, score - cost, effect
    
    def apply_upgrades_to_ship(self, ship) -> None:
        """Применить все улучшения к кораблю"""
        # Базовые характеристики
        ship.hp = HP_DEF
        ship.max_hp = HP_DEF
        ship.fire_rate = FIRE_RATE_MIN
        ship.speed = SHIP_SPEED
        
        # Применяем улучшения
        hp_boost = self.get_upgrade('hp_boost')
        if hp_boost and hp_boost.current_level > 0:
            bonus_hp = hp_boost.current_level * hp_boost.effect['hp_bonus']
            ship.max_hp += bonus_hp
            ship.hp = ship.max_hp
        
        fire_rate_boost = self.get_upgrade('fire_rate_boost')
        if fire_rate_boost and fire_rate_boost.current_level > 0:
            multiplier = fire_rate_boost.effect['fire_rate_bonus'] ** fire_rate_boost.current_level
            ship.fire_rate *= multiplier
        
        speed_boost = self.get_upgrade('speed_boost')
        if speed_boost and speed_boost.current_level > 0:
            multiplier = speed_boost.effect['speed_bonus'] ** speed_boost.current_level
            ship.speed *= multiplier
        
        damage_boost = self.get_upgrade('damage_boost')
        if damage_boost and damage_boost.current_level > 0:
            ship.damage_multiplier = damage_boost.effect['damage_bonus'] ** damage_boost.current_level
        else:
            ship.damage_multiplier = 1.0
        
        multi_shot = self.get_upgrade('multi_shot_upgrade')
        if multi_shot and multi_shot.current_level > 0:
            ship.multi_shot_enabled = True
        else:
            ship.multi_shot_enabled = False
        
        auto_aim = self.get_upgrade('auto_aim')
        if auto_aim and auto_aim.current_level > 0:
            ship.auto_aim_enabled = True
        else:
            ship.auto_aim_enabled = False
    
    def reset_upgrades(self) -> None:
        """Сбросить все улучшения"""
        for upgrade in self.upgrades.values():
            upgrade.current_level = 0
            upgrade.purchased = False
        self.total_spent = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику улучшений"""
        total_levels = sum(u.current_level for u in self.upgrades.values())
        max_levels = sum(u.max_level for u in self.upgrades.values())
        
        return {
            'total_upgrades_purchased': sum(1 for u in self.upgrades.values() if u.purchased),
            'total_levels_upgraded': total_levels,
            'max_possible_levels': max_levels,
            'completion_percentage': (total_levels / max_levels * 100) if max_levels > 0 else 0,
            'total_points_spent': self.total_spent
        }


# Глобальный экземпляр системы улучшений
upgrade_system = UpgradeSystem()
