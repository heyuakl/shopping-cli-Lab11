
import unittest

from debugging.buggy_closure6 import (
    ITEMS,
    create_discount_applier,
    create_category_filter,
    create_tax_calculator,
    create_pipeline,
    ShoppingCart,
    CheckoutPipeline
)

#B4
class TestClosure6Bugs(unittest.TestCase):

    def setUp(self):
        self.items = [item.copy() for item in ITEMS]

    # Баг 1. Проверка скидки
    def test_discount(self):
        discount = create_discount_applier(20)

        result = discount([
            {"name": "Тест", "category": "x", "price": 100.0}
        ])

        self.assertEqual(result[0]["price"], 80.0)

    # Баг 2. Проверка фильтрации
    def test_category_filter(self):
        category_filter = create_category_filter("электроника")

        result = category_filter(self.items)

        self.assertEqual(len(result), 3)

        for item in result:
            self.assertEqual(item["category"], "электроника")

    # Баг 3. Проверка налога
    def test_tax(self):
        tax = create_tax_calculator(0.2)

        result = tax([
            {"name": "Тест", "category": "x", "price": 100.0}
        ])

        self.assertEqual(result[0]["price"], 120.0)

    # Баг 4. Проверка количества выполнений операций
    def test_pipeline_execution(self):
        calls = {
            "first": 0,
            "second": 0
        }

        def first(items):
            calls["first"] += 1
            return items

        def second(items):
            calls["second"] += 1
            return items

        pipeline = create_pipeline([first, second])

        pipeline(self.items)

        self.assertEqual(calls["first"], 1)
        self.assertEqual(calls["second"], 1)

    # Баг 5. Проверка независимости историй корзин
    def test_cart_history_independence(self):
        cart1 = ShoppingCart(self.items)
        cart2 = ShoppingCart(self.items)

        cart1(create_discount_applier(10))

        self.assertEqual(len(cart1.history()), 1)
        self.assertEqual(cart2.history(), [])

    # Баг 6. Проверка строкового представления корзины
    def test_cart_string(self):
        cart = ShoppingCart(self.items)

        result = str(cart)

        for item in self.items[:3]:
            self.assertIn(item["name"], result)

        self.assertNotIn("Ручка", result)

    # Баг 7. Проверка сохранения порядка товаров
    def test_checkout_pipeline_order(self):
        pipeline = CheckoutPipeline([
            create_discount_applier(10)
        ])

        result = pipeline.process(self.items)

        original_names = [
            item["name"] for item in self.items
        ]

        result_names = [
            item["name"] for item in result
        ]

        self.assertEqual(result_names, original_names)


if __name__ == "__main__":
    unittest.main()
