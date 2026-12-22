
import argparse
import json
import logging
import sys
from pathlib import Path

from shoppingcli import (
    discount,
    filter,
    tax,
    ShoppingCart,
    CheckoutPipeline
)

from shoppingcli.logger import setup_logging


logger = logging.getLogger("shoppingcli")

from line_profiler import profile

# Создание аргументов командной строки
def create_parser():
    parser = argparse.ArgumentParser(
        description="Программа для обработки товаров интернет-магазина"
    )

    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Путь к входному JSON-файлу"
    )

    parser.add_argument(
        "--output", "-o",
        default="data/output.json",
        help="Путь для сохранения результата"
    )

    parser.add_argument(
        "--mode", "-m",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы программы"
    )

    parser.add_argument(
        "--discount",
        type=float,
        help="Размер скидки в процентах"
    )

    parser.add_argument(
        "--category",
        help="Категория товаров для фильтрации"
    )

    parser.add_argument(
        "--tax",
        type=float,
        help="Ставка налога (например, 0.2 для 20 процентов)"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Подробный вывод работы программы"
    )

    return parser


# Загрузка данных из JSON-файла
@profile
def load_data(input_path):
    path = Path(input_path)

    if not path.exists():
        logger.error("Файл %s не найден", path)
        return None, 1

    if path.is_dir():
        logger.error("%s является папкой, а не файлом", path)
        return None, 1

    try:
        with path.open("r", encoding="utf-8") as file:
            content = file.read()

        # Проверяем, пустой ли файл
        if not content.strip():
            logger.warning("Файл %s пустой, список товаров пуст",path)
            return [], 0

        # Преобразуем JSON в Python-объект
        try:
            data = json.loads(content)

        except json.JSONDecodeError as error:
            logger.error(
                "Некорректный JSON в файле %s: %s",path,error)
            return None, 3

        # Проверяем структуру данных
        if not isinstance(data, list):
            logger.error("JSON должен содержать список товаров")
            return None, 3

        if data == []:
            logger.warning("Список товаров пуст")

        for item in data:

            if not isinstance(item, dict):
                logger.error("Каждый товар должен быть объектом")
                return None, 3

            if not all(
                key in item for key in ("name", "category", "price")
            ):
                logger.error("У товара отсутствуют обязательные поля")
                return None, 3

            if (
                not isinstance(item["price"], (int, float))
                or isinstance(item["price"], bool)
            ):
                logger.error("Цена товара должна быть числом")
                return None, 3

            if (
                not isinstance(item["name"], str)
                or not isinstance(item["category"], str)
            ):
                logger.error("Название и категория должны быть строками")
                return None, 3

        logger.info(
            "Загружен файл: %s (%d символов)",
            path,
            len(content)
        )

        return data, 0

    except UnicodeDecodeError:
        logger.error(
            "Файл %s имеет неправильную кодировку",path)
        return None, 3

    except PermissionError:
        logger.error(
            "Нет разрешения на чтение файла: %s",path)
        return None, 1

    except OSError as error:
        logger.error(
            "Ошибка чтения файла: %s",error)
        return None, 1


# Сохранение данных в JSON-файл
@profile
def save_data(output_path, data):
    path = Path(output_path)

    try:
        # Создаём папку, если её ещё нет
        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Открываем файл для записи
        with path.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

        logger.info(
            "Данные сохранены в файл: %s",path)

        return True

    except PermissionError:
        logger.error("Нет разрешения на запись в файл: %s",path)
        return False

    except (OSError, TypeError, ValueError) as error:
        logger.error(
            "Ошибка записи файла: %s",error)
        return False


# Создание списка операций
@profile
def build_operations(args):
    operations = []

    if args.discount is not None:

        if args.discount < 0 or args.discount > 100:
            logger.error("Скидка должна быть от 0 до 100 процентов")
            return None

        operations.append(discount(args.discount))

    if args.category is not None:
        operations.append(filter(args.category))

    if args.tax is not None:

        if args.tax < 0:
            logger.error("Налог не может быть отрицательным")
            return None

        operations.append(tax(args.tax))

    return operations


# Режим обработки товаров
@profile
def process_products(products, args):
    operations = build_operations(args)

    if operations is None:
        return None

    if len(operations) == 0:
        logger.warning("Операции не выбраны. Данные не изменены.")

    pipeline = CheckoutPipeline(operations)

    logger.debug("Запуск обработки товаров")

    result = pipeline.process(products)

    logger.debug("Обработка товаров завершена")

    return result


# Режим анализа корзины
@profile
def analyze_products(products, args):
    operations = build_operations(args)

    if operations is None:
        return None

    if len(operations) == 0:
        logger.warning("Операции не выбраны. Данные не изменены.")

    cart = ShoppingCart(products)

    # Последовательно выполняем операции
    for operation in operations:
        cart(operation)

        logger.debug(
            "К корзине применена операция: %s",operation.__name__)

    logger.info("%s", cart)

    logger.info(
        "Количество товаров: %d",
        len(cart)
    )

    logger.info(
        "История операций: %s",
        cart.history()
    )

    return cart._items


# Вывод статистики
@profile
def show_stats(products):

    if len(products) == 0:
        logger.warning("Список товаров пуст")
        return

    prices = []
    categories = []

    for item in products:
        prices.append(item["price"])

        if item["category"] not in categories:
            categories.append(item["category"])

    average = sum(prices) / len(prices)

    logger.info("Статистика товаров:")

    logger.info(
        "Количество товаров: %d",
        len(products)
    )

    logger.info(
        "Средняя цена: %.2f",
        average
    )

    logger.info(
        "Минимальная цена: %s",
        min(prices)
    )

    logger.info(
        "Максимальная цена: %s",
        max(prices)
    )

    logger.info(
        "Категории: %s",
        categories
    )


# Главная часть программы
if __name__ == "__main__":

    parser = create_parser()
    args = parser.parse_args()

    # Настраиваем логирование
    setup_logging(
        Path("data/app.log"),
        args.verbose
    )

    logger.info("Программа запущена")

    if args.verbose:
        logger.debug("Включён подробный режим")

    # Загружаем данные
    products, exit_code = load_data(args.input)

    if exit_code != 0:
        sys.exit(exit_code)
    result = None
    # Выбираем режим работы
    if args.mode == "process":

        result = process_products(products, args)

    elif args.mode == "analyze":

        result = analyze_products(products, args)

    elif args.mode == "stats":

        show_stats(products)
        result = products

    # Проверяем результат выполнения
    if result is None:
        sys.exit(1)

    # Сохраняем результат
    if not save_data(args.output, result):
        sys.exit(2)

    logger.info("Программа завершила работу")

    sys.exit(0)