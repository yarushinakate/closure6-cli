"""Класс-анализатор (Задание 3 ЛР8)."""

from typing import List, Dict, Callable


class PurchaseAnalyzer:
    """Хранит покупки и ведёт историю преобразователей."""

    def __init__(self, data: List[Dict[str, object]]):
        self.data = list(data)
        self._history: List[str] = []

    def __call__(self, transformer: Callable) -> "PurchaseAnalyzer":
        self.data = transformer(self.data)
        self._history.append(getattr(transformer, "__name__", repr(transformer)))
        return self

    def __len__(self) -> int:
        return len(self.data)

    def __str__(self) -> str:
        if not self.data:
            return "PurchaseAnalyzer(пусто)"
        preview = ", ".join(f"{it['name']} — {it['price']}₽" for it in self.data[:3])
        if len(self.data) > 3:
            preview += f" и ещё {len(self.data) - 3}"
        return f"PurchaseAnalyzer([{preview}])"

    def history(self) -> List[str]:
        return list(self._history)