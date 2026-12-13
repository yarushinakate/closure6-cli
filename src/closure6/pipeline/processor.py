"""Класс-конвейер (Задание 4 ЛР8)."""

from typing import List, Dict, Callable, Iterator


class PurchasePipeline:
    """Применяет преобразователи последовательно с логированием."""

    def __init__(self, transformers: List[Callable]):
        self._transformers = list(transformers)

    def process(self, data: List[Dict[str, object]]) -> List[Dict[str, object]]:
        current = data
        for t in self._transformers:
            current = t(current)
            name = getattr(t, "__name__", repr(t))
            print(f"[PIPELINE] {name} -> {current}")
        return current

    def __len__(self) -> int:
        return len(self._transformers)

    def __iter__(self) -> Iterator[Callable]:
        return iter(self._transformers)