"""Декораторы (Задание 2 ЛР8)."""

import functools
from typing import Callable


def log_calls(func: Callable) -> Callable:
    """Логирует вызов и результат функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        line = f"[LOG] Вызов '{func.__name__}' с аргументами {args}"
        if kwargs:
            line += f" {kwargs}"
        print(line)
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает количество вызовов функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Повторяет вызов до times раз при исключении."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
            raise last_exception
        return wrapper
    return decorator