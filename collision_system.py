"""
Система пространственного разбиения для оптимизации коллизий
Использует сетку для быстрого поиска потенциальных коллизий
"""

from typing import Dict, List, Set, Tuple, Optional, Any
from kivy.vector import Vector
from kivy.metrics import dp
from config import GRID_SIZE


class GridCell:
    """Ячейка пространственной сетки"""
    
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.objects: Set[Any] = set()
        
    def add_object(self, obj: Any) -> None:
        """Добавить объект в ячейку"""
        self.objects.add(obj)
        
    def remove_object(self, obj: Any) -> None:
        """Удалить объект из ячейки"""
        self.objects.discard(obj)
        
    def clear(self) -> None:
        """Очистить ячейку"""
        self.objects.clear()


class SpatialGrid:
    """Пространственная сетка для оптимизации коллизий"""
    
    def __init__(self, width: int, height: int, cell_size: int = GRID_SIZE):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = int((width + cell_size - 1) // cell_size)
        self.rows = int((height + cell_size - 1) // cell_size)
        
        # Создаем сетку ячеек
        self.grid: Dict[Tuple[int, int], GridCell] = {}
        self._init_grid()
        
        # Карта объектов для быстрого удаления
        self.object_cells: Dict[Any, Set[Tuple[int, int]]] = {}
        
    def _init_grid(self) -> None:
        """Инициализировать сетку ячеек"""
        for x in range(self.cols):
            for y in range(self.rows):
                self.grid[(x, y)] = GridCell(x, y)
    
    def _get_cell_coords(self, x: float, y: float) -> Tuple[int, int]:
        """Получить координаты ячейки по мировым координатам"""
        cell_x = int(x // self.cell_size)
        cell_y = int(y // self.cell_size)
        
        # Ограничиваем границы
        cell_x = max(0, min(cell_x, self.cols - 1))
        cell_y = max(0, min(cell_y, self.rows - 1))
        
        return (cell_x, cell_y)
    
    def _get_object_cells(self, obj: Any) -> List[Tuple[int, int]]:
        """Получить все ячейки, которые занимает объект"""
        if hasattr(obj, 'pos') and hasattr(obj, 'size'):
            x, y = obj.pos
            w, h = obj.size
        elif hasattr(obj, 'x') and hasattr(obj, 'y') and hasattr(obj, 'width') and hasattr(obj, 'height'):
            x, y = obj.x, obj.y
            w, h = obj.width, obj.height
        else:
            return []
        
        # Получаем углы объекта
        corners = [
            (x, y),
            (x + w, y),
            (x, y + h),
            (x + w, y + h)
        ]
        
        # Получаем уникальные ячейки
        cells = set()
        for corner_x, corner_y in corners:
            cell = self._get_cell_coords(corner_x, corner_y)
            cells.add(cell)
            
        return list(cells)
    
    def add_object(self, obj: Any) -> None:
        """Добавить объект в сетку"""
        cells = self._get_object_cells(obj)
        self.object_cells[obj] = set(cells)
        
        for cell_coord in cells:
            if cell_coord in self.grid:
                self.grid[cell_coord].add_object(obj)
    
    def remove_object(self, obj: Any) -> None:
        """Удалить объект из сетки"""
        if obj not in self.object_cells:
            return
            
        cells = self.object_cells[obj]
        for cell_coord in cells:
            if cell_coord in self.grid:
                self.grid[cell_coord].remove_object(obj)
        
        del self.object_cells[obj]
    
    def update_object(self, obj: Any) -> None:
        """Обновить позицию объекта в сетке"""
        self.remove_object(obj)
        self.add_object(obj)
    
    def get_nearby_objects(self, obj: Any) -> List[Any]:
        """Получить все объекты в соседних ячейках"""
        cells = self._get_object_cells(obj)
        nearby_objects = set()
        
        for cell_coord in cells:
            if cell_coord in self.grid:
                nearby_objects.update(self.grid[cell_coord].objects)
        
        # Удаляем сам объект из результатов
        nearby_objects.discard(obj)
        
        return list(nearby_objects)
    
    def get_objects_in_area(self, x: float, y: float, width: float, height: float) -> List[Any]:
        """Получить все объекты в указанной области"""
        # Получаем ячейки области
        start_cell = self._get_cell_coords(x, y)
        end_cell = self._get_cell_coords(x + width, y + height)
        
        objects = set()
        for cell_x in range(start_cell[0], end_cell[0] + 1):
            for cell_y in range(start_cell[1], end_cell[1] + 1):
                cell_coord = (cell_x, cell_y)
                if cell_coord in self.grid:
                    objects.update(self.grid[cell_coord].objects)
        
        return list(objects)
    
    def clear(self) -> None:
        """Очистить всю сетку"""
        for cell in self.grid.values():
            cell.clear()
        self.object_cells.clear()
    
    def resize(self, new_width: int, new_height: int) -> None:
        """Изменить размер сетки"""
        self.width = new_width
        self.height = new_height
        self.cols = (new_width + self.cell_size - 1) // self.cell_size
        self.rows = (new_height + self.cell_size - 1) // self.cell_size
        
        # Пересоздаем сетку
        self.clear()
        self.grid.clear()
        self._init_grid()
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику сетки"""
        total_objects = sum(len(cell.objects) for cell in self.grid.values())
        occupied_cells = sum(1 for cell in self.grid.values() if cell.objects)
        
        return {
            'total_cells': len(self.grid),
            'occupied_cells': occupied_cells,
            'total_objects': total_objects,
            'avg_objects_per_cell': total_objects / max(1, occupied_cells),
            'grid_size': f"{self.cols}x{self.rows}",
            'cell_size': self.cell_size
        }


class CollisionDetector:
    """Оптимизированный детектор коллизий"""
    
    def __init__(self, width: int, height: int):
        self.spatial_grid = SpatialGrid(width, height)
        self.collision_pairs: Set[Tuple[Any, Any]] = set()
        
    def check_collisions(self, objects: List[Any]) -> List[Tuple[Any, Any]]:
        """Проверить коллизии между объектами"""
        # Обновляем сетку
        self.spatial_grid.clear()
        for obj in objects:
            self.spatial_grid.add_object(obj)
        
        # Находим потенциальные коллизии
        collision_pairs = set()
        
        for obj in objects:
            nearby_objects = self.spatial_grid.get_nearby_objects(obj)
            
            for other in nearby_objects:
                # Избегаем дублирования пар
                pair = (obj, other) if id(obj) < id(other) else (other, obj)
                
                if pair not in collision_pairs:
                    if self._check_collision(obj, other):
                        collision_pairs.add(pair)
        
        self.collision_pairs = collision_pairs
        return list(collision_pairs)
    
    def _check_collision(self, obj1: Any, obj2: Any) -> bool:
        """Проверить коллизию между двумя объектами"""
        # Проверка AABB (Axis-Aligned Bounding Box)
        if hasattr(obj1, 'collide_widget') and hasattr(obj2, 'collide_widget'):
            return obj1.collide_widget(obj2)
        
        # Ручная проверка AABB
        def get_bounds(obj):
            if hasattr(obj, 'pos') and hasattr(obj, 'size'):
                x, y = obj.pos
                w, h = obj.size
            elif hasattr(obj, 'x') and hasattr(obj, 'y') and hasattr(obj, 'width') and hasattr(obj, 'height'):
                x, y = obj.x, obj.y
                w, h = obj.width, obj.height
            else:
                return None
            return x, y, x + w, y + h
        
        bounds1 = get_bounds(obj1)
        bounds2 = get_bounds(obj2)
        
        if bounds1 is None or bounds2 is None:
            return False
            
        x1_min, y1_min, x1_max, y1_max = bounds1
        x2_min, y2_min, x2_max, y2_max = bounds2
        
        return not (x1_max < x2_min or x2_max < x1_min or 
                   y1_max < y2_min or y2_max < y1_min)
    
    def get_collisions_for_object(self, obj: Any, objects: List[Any]) -> List[Any]:
        """Получить коллизии для конкретного объекта"""
        nearby_objects = self.spatial_grid.get_nearby_objects(obj)
        collisions = []
        
        for other in nearby_objects:
            if other in objects and self._check_collision(obj, other):
                collisions.append(other)
        
        return collisions
    
    def update_size(self, width: int, height: int) -> None:
        """Обновить размер области"""
        self.spatial_grid.resize(width, height)
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику производительности"""
        grid_stats = self.spatial_grid.get_stats()
        grid_stats['collision_pairs'] = len(self.collision_pairs)
        return grid_stats
