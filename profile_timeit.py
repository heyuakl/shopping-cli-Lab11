import logging
import timeit
from argparse import Namespace

from main import (
    load_data,
    process_products,
    analyze_products,
    show_stats
)


# Загружаем исходные товары
products, exit_code = load_data("data/input.json")

if exit_code != 0:
    raise RuntimeError("Не удалось загрузить товары")


# Настраиваем параметры обработки
args = Namespace(
    discount=10,
    category=None,
    tax=0.2,
    verbose=False
)


# Функция измерения времени
def measure_time(name, function, number=1000):
    times = timeit.repeat(
        stmt=function,
        number=number,
        repeat=5
    )

    best_time = min(times)
    average_time = sum(times) / len(times)

    print(f"\nРежим: {name}")
    print(f"Лучшее время: {best_time:.6f} сек.")
    print(f"Среднее время: {average_time:.6f} сек.")
    print(f"Время одного вызова: {best_time / number:.8f} сек.")


# Измеряем три режима
measure_time(
    "process",
    lambda: process_products(products, args)
)

measure_time(
    "analyze",
    lambda: analyze_products(products, args)
)

measure_time(
    "stats",
    lambda: show_stats(products)
)
