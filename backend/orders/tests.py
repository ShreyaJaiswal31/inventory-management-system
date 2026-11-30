from django.test import TestCase
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase
from orders.models import Order
from orders.services import create_order, confirm_order
from products.models import Product
from stock_movements.models import StockMovement

# Create your tests here.
class OrderServiceTests(TestCase):

    def setUp(self):
        self.product = Product.objects.create(
            name="Test Product",
            sku="TEST-001",
            price=Decimal("25.00"),
            quantity=10,
            is_active=True,
        )

        self.order_data = {
            "customer_name": "John Smith",
            "customer_email": "john@example.com",
            "customer_phone": "2175550123",
            "shipping_address": "123 Main Street, Decatur, IL",
        }

    def create_test_order(self, quantity=2):
        return create_order(
            **self.order_data,
            items=[
                {
                    "product": self.product,
                    "quantity": quantity,
                }
            ],
        )

    def test_create_order_calculates_total(self):
        order = self.create_test_order(quantity=2)

        self.assertEqual(order.total_amount, Decimal("50.00"))
        self.assertEqual(order.status, Order.OrderStatus.PENDING)
        self.assertEqual(order.items.count(), 1)

    def test_create_order_does_not_reduce_stock(self):
        self.create_test_order(quantity=2)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    def test_confirm_order_reduces_stock(self):
        order = self.create_test_order(quantity=3)

        confirm_order(order.id)

        self.product.refresh_from_db()
        order.refresh_from_db()

        self.assertEqual(self.product.quantity, 7)
        self.assertEqual(order.status, Order.OrderStatus.CONFIRMED)

    def test_confirm_order_creates_stock_out_movement(self):
        order = self.create_test_order(quantity=3)

        confirm_order(order.id)

        movement = StockMovement.objects.get(
            product=self.product,
            movement_type=StockMovement.MovementType.STOCK_OUT,
        )

        self.assertEqual(movement.quantity, 3)
        self.assertIn(f"Order #{order.id}", movement.notes)

    def test_cannot_confirm_order_twice(self):
        order = self.create_test_order(quantity=2)

        confirm_order(order.id)

        with self.assertRaises(ValidationError):
            confirm_order(order.id)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 8)

    
    def test_cannot_create_order_with_insufficient_stock(self):
        with self.assertRaises(ValidationError):
            self.create_test_order(quantity=20)

        self.assertEqual(Order.objects.count(), 0)

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    def test_cannot_create_order_with_inactive_product(self):
        self.product.is_active = False
        self.product.save()

        with self.assertRaises(ValidationError):
            self.create_test_order(quantity=2)

        self.assertEqual(Order.objects.count(), 0)

    def test_cannot_create_order_without_items(self):
        with self.assertRaises(ValidationError):
            create_order(
                **self.order_data,
                items=[],
            )

        self.assertEqual(Order.objects.count(), 0)

    def test_cannot_confirm_order_with_insufficient_stock(self):
        order = self.create_test_order(quantity=8)

        self.product.quantity = 5
        self.product.save()

        with self.assertRaises(ValidationError):
            confirm_order(order.id)

        self.product.refresh_from_db()
        order.refresh_from_db()

        self.assertEqual(self.product.quantity, 5)
        self.assertEqual(order.status, Order.OrderStatus.PENDING)
        self.assertEqual(StockMovement.objects.count(), 0)

    

