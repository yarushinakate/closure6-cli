"""Фабрики-замыкания (Задание 1 ЛР8)."""

from typing import Callable, List, Dict

Purchase = Dict[str, object]


def create_discount_applier(discount_percent: float) -> Callable[[List[Purchase]], List[Purchase]]:
    """Возвращает преобразователь, применяющий скидку к цене каждого товара."""
    def transformer(data: List[Purchase]) -> List[Purchase]:
        factor = 1 - discount_percent / 100
        result = []
        for item in data:
            new_item = dict(item)
            new_item["price"] = round(item["price"] * factor, 2)
            result.append(new_item)
        return result
    transformer.__name__ = f"discount_{discount_percent}%"
    return transformer


def create_price_filter(min_price: float, max_price: float) -> Callable[[List[Purchase]], List[Purchase]]:
    """Возвращает фильтр по цене [min_price, max_price]."""
    def transformer(data: List[Purchase]) -> List[Purchase]:
        return [item for item in data if min_price <= item["price"] <= max_price]
    transformer.__name__ = f"price_filter_{min_price}-{max_price}"
    return transformer


def create_category_filter(category: str) -> Callable[[List[Purchase]], List[Purchase]]:
    """Возвращает фильтр по категории."""
    def transformer(data: List[Purchase]) -> List[Purchase]:
        return [item for item in data if item["category"] == category]
    transformer.__name__ = f"category_{category}"
    return transformer


def create_pipeline(funcs) -> Callable[[List[Purchase]], List[Purchase]]:
    """Применяет список преобразователей последовательно."""
    funcs = list(funcs)
    def transformer(data: List[Purchase]) -> List[Purchase]:
        result = data
        for f in funcs:
            result = f(result)
        return result
    names = " -> ".join(getattr(f, "__name__", "?") for f in funcs)
    transformer.__name__ = f"pipeline[{names}]"
    return transformer