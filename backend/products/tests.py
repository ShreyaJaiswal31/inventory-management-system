from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from .models import Product
from accounts.models import UserProfile


class ProductAPITests(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="product_test_user",
            password="TestPass@123"
        )

        UserProfile.objects.create(
            user=self.user,
            role=UserProfile.Role.ADMIN
    )

        self.client.force_authenticate(user=self.user)
        
        self.product = Product.objects.create(
            name="Dell Laptop",
            sku="LAP-DELL-001",
            description="Business laptop",
            price="1299.99",
            quantity=25,
            reorder_level=10,
            is_active=True
        )

        self.list_url = reverse("product-list")
        self.detail_url = reverse(
            "product-detail",
            kwargs={"pk": self.product.pk}
        )

    def test_get_products(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_create_product(self):
        data = {
            "name": "HP Laptop",
            "sku": "LAP-HP-001",
            "description": "HP business laptop",
            "price": "899.99",
            "quantity": 15,
            "reorder_level": 5,
            "is_active": True
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
        self.assertEqual(Product.objects.count(), 2)

    def test_reject_zero_price(self):
        data = {
            "name": "Invalid Laptop",
            "sku": "LAP-INVALID-001",
            "price": "0",
            "quantity": 10,
            "reorder_level": 2,
            "is_active": True
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_reject_duplicate_sku(self):
        data = {
            "name": "Another Dell Laptop",
            "sku": "LAP-DELL-001",
            "price": "500.00",
            "quantity": 10,
            "reorder_level": 2,
            "is_active": True
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_quantity_cannot_be_changed_directly(self):
        original_quantity = self.product.quantity

        response = self.client.patch(
            f"/api/products/{self.product.id}/",
            {"quantity": 50},
            format="json",
        )

        self.product.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.product.quantity, original_quantity)