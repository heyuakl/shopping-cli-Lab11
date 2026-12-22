"""Декораторы для функций обработки товаров."""

import functools
import logging

logger = logging.getLogger("shoppingcli")


def log_calls(func):
    """Декоратор, логирующий вызовы функции."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug("Вызов %s с аргументами args=%s, kwargs=%s",
            func.__name__,
            args,
            kwargs
        )

        result = func(*args, **kwargs)

        logger.debug("Результат функции %s: %s",
            func.__name__,
            result
        )

        return result

    return wrapper



def count_calls(func):
    """Считает количество вызовов функции."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times=3):
    """Повторяет вызов функции при возникновении ошибки."""

    if times < 1:
        raise ValueError("Количество попыток должно быть не меньше 1")
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt == times - 1:
                        raise
        return wrapper
    return decorator
