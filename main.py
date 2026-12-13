#!/usr/bin/env python3
"""CLI-утилита для обработки товаров/корзины (вариант Closure_6, ЛР 10)."""

import sys
from pathlib import Path

# Добавляем папку src в пути, чтобы Python видел наш пакет closure6
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import json
import argparse
import logging
from typing import List, Dict

from closure6 import __version__
from closure6.factories import (
    create_discount_applier,
    create_price_filter,
    create_category_filter,
)
from closure6.pipeline import PurchasePipeline
from closure6.analyzers import PurchaseAnalyzer


LOG_FILE = Path("data/app.log")
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Обработка товаров/корзины (вариант Closure_6, ЛР 10)",
        epilog="Пример: python main.py -i data/input.json --mode process --category еда --discount 10",
    )
    parser.add_argument("-i", "--input", required=True, help="Путь к входному JSON-файлу")
    parser.add_argument("-o", "--output", default="data/output.json", help="Путь к выходному файлу")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"], default="process",
                        help="Режим работы: process / analyze / stats")
    parser.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод")
    parser.add_argument("--category", help="Фильтр по категории (например, еда)")
    parser.add_argument("--min-price", type=float, help="Минимальная цена")
    parser.add_argument("--max-price", type=float, help="Максимальная цена")
    parser.add_argument("--discount", type=float, help="Скидка в процентах (0-100)")
    return parser.parse_args()


def load_data(path: Path) -> List[Dict]:
    """Читает JSON-файл, возвращает список словарей."""
    if not path.exists():
        print(f"Ошибка: файл {path} не существует.", file=sys.stderr)
        logger.error(f"Файл не найден: {path}")
        sys.exit(1)
    if path.is_dir():
        print(f"Ошибка: путь {path} указывает на папку.", file=sys.stderr)
        logger.error(f"Указан путь к папке: {path}")
        sys.exit(1)
    try:
        text = path.read_text(encoding="utf-8")
    except PermissionError:
        print(f"Ошибка: нет прав на чтение {path}.", file=sys.stderr)
        logger.error(f"Нет прав на чтение: {path}")
        sys.exit(1)

    if not text.strip():
        print(f"Предупреждение: файл {path} пуст.", file=sys.stderr)
        logger.warning(f"Пустой файл: {path}")
        return []

    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        print(f"Ошибка: некорректный JSON: {e}", file=sys.stderr)
        logger.error(f"Ошибка парсинга JSON: {e}")
        sys.exit(3)

    if not isinstance(data, list):
        print(f"Ошибка: ожидался список, получен {type(data).__name__}.", file=sys.stderr)
        logger.error(f"Неверная структура JSON: {type(data).__name__}")
        sys.exit(3)

    logger.info(f"Загружен файл: {path} ({len(text)} символов, {len(data)} записей)")
    return data


def save_data(data: List[Dict], path: Path) -> None:
    """Сохраняет данные в JSON."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info(f"Сохранён файл: {path} ({len(data)} записей)")
    except PermissionError:
        print(f"Ошибка: нет прав на запись в {path}.", file=sys.stderr)
        logger.error(f"Нет прав на запись: {path}")
        sys.exit(2)
    except Exception as e:
        print(f"Ошибка при сохранении: {e}", file=sys.stderr)
        logger.error(f"Ошибка сохранения: {e}")
        sys.exit(2)


def build_transformers(args: argparse.Namespace) -> list:
    """Собирает список фильтров/преобразователей по аргументам."""
    transformers = []
    if args.category:
        transformers.append(create_category_filter(args.category))
        if args.verbose:
            print(f"Фильтр по категории: {args.category}")
    if args.min_price is not None or args.max_price is not None:
        min_p = args.min_price if args.min_price is not None else 0
        max_p = args.max_price if args.max_price is not None else float("inf")
        transformers.append(create_price_filter(min_p, max_p))
        if args.verbose:
            print(f"Фильтр по цене: {min_p}..{max_p}")
    if args.discount is not None:
        transformers.append(create_discount_applier(args.discount))
        if args.verbose:
            print(f"Скидка: {args.discount}%")
    return transformers


def mode_process(data: List[Dict], args: argparse.Namespace) -> List[Dict]:
    transformers = build_transformers(args)
    if not transformers:
        print("Фильтры не заданы — возвращаю исходные данные.")
        return data
    return PurchasePipeline(transformers).process(data)


def mode_analyze(data: List[Dict], args: argparse.Namespace) -> List[Dict]:
    transformers = build_transformers(args)
    analyzer = PurchaseAnalyzer(data)
    for t in transformers:
        analyzer(t)
    print(f"Итог: {analyzer}")
    print(f"Размер: {len(analyzer)}")
    print("История:")
    for h in analyzer.history():
        print(f"  - {h}")
    return analyzer.data


def mode_stats(data: List[Dict], args: argparse.Namespace) -> None:
    if not data:
        print("Нет данных.")
        return
    prices = [item["price"] for item in data]
    cats: Dict[str, int] = {}
    for item in data:
        c = item.get("category", "—")
        cats[c] = cats.get(c, 0) + 1
    print("Статистика:")
    print(f"  Всего позиций: {len(data)}")
    print(f"  Сумма: {sum(prices):.2f}₽")
    print(f"  Средняя цена: {sum(prices)/len(prices):.2f}₽")
    print(f"  Мин/макс: {min(prices)}₽ / {max(prices)}₽")
    print(f"  Категории: {cats}")


def main() -> int:
    args = parse_args()
    logger.info(f"Запуск closure6-cli версии {__version__}")
    logger.info(f"Аргументы: {args}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    data = load_data(input_path)
    logger.info(f"Загружено записей: {len(data)}")

    if args.mode == "process":
        result = mode_process(data, args)
        save_data(result, output_path)
        print(f"Готово: {len(result)} записей → {output_path}")
    elif args.mode == "analyze":
        result = mode_analyze(data, args)
        save_data(result, output_path)
        print(f"Готово → {output_path}")
    elif args.mode == "stats":
        mode_stats(data, args)

    logger.info("Работа завершена.")
    return 0


if __name__ == "__main__":
    sys.exit(main())