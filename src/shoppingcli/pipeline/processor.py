"""Класс конвейера обработки товаров."""

import logging

logger = logging.getLogger("shoppingcli")

from line_profiler import profile

class CheckoutPipeline:
    """Последовательно применяет операции к товарам."""
    def __init__(self, operations):
        self._operations = list(operations)

    @profile
    def process(self, items):
        """Последовательно выполняет операции и записывает их в лог."""

        current = items.copy()

        for operation in self._operations:
            name = operation.__name__

            current = operation(current)

            logger.debug("[%s] Количество товаров: %d",
                name,
                len(current)
            )

        logger.info(
            "Обработка завершена. Количество товаров: %d",
            len(current)
        )

        return current

    def __len__(self):
        """Возвращает количество операций."""
        return len(self._operations)

    def __iter__(self):
        """Возвращает итератор операций."""
        return iter(self._operations)
