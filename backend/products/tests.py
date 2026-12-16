from urllib import response

from django.test import TestCase

# Create your tests here.
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from .models import Product
from accounts.models import UserProfile
from categories.models import Category
from suppliers.models import Supplier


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
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)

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


    def test_search_products_by_name(self):
        response = self.client.get(
            self.list_url,
            {"search": "Dell Laptop"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["name"],
            "Dell Laptop"
        )

    def test_search_products_by_sku(self):
        response = self.client.get(
            self.list_url,
            {"search": "LAP-DELL-001"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_filter_products_by_category(self):
        category = Category.objects.create(name="Pain Relief")

        self.product.category = category
        self.product.save()

        response = self.client.get(
            self.list_url,
            {"category": category.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_filter_products_by_supplier(self):
        supplier = Supplier.objects.create(
            company_name="ABC Pharmaceuticals"
        )

        self.product.supplier = supplier
        self.product.save()

        response = self.client.get(
            self.list_url,
            {"supplier": supplier.id}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_filter_active_products(self):
        Product.objects.create(
            name="Inactive Product",
            sku="INACTIVE-001",
            price="100.00",
            quantity=5,
            is_active=False
        )

        response = self.client.get(
            self.list_url,
            {"is_active": "true"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_sort_products_by_price_descending(self):
        Product.objects.create(
            name="HP Laptop",
            sku="LAP-HP-001",
            price="1999.99",
            quantity=10
        )

        response = self.client.get(
            self.list_url,
            {"ordering": "-price"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(
            response.data["results"][0]["name"],
            "HP Laptop"
        )

    def test_product_pagination(self):
        Product.objects.create(
            name="HP Laptop",
            sku="LAP-HP-001",
            price="899.99",
            quantity=10
        )

        response = self.client.get(
            self.list_url,
            {"page_size": 1}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertIsNotNone(response.data["next"])

    def test_product_second_page(self):
        Product.objects.create(
            name="HP Laptop",
            sku="LAP-HP-001",
            price="899.99",
            quantity=10
        )

        response = self.client.get(
            self.list_url,
            {"page": 2, "page_size": 1}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertIsNotNone(response.data["previous"])