from django.test import TestCase

# Create your tests here.

from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import UserProfile


class AuthenticationTests(APITestCase):

    def test_user_registration(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "testuser",
                "email": "test@example.com",
                "first_name": "Test",
                "last_name": "User",
                "password": "StrongPass@123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            User.objects.filter(username="testuser").exists()
        )
        self.assertNotIn("password", response.data)

    def test_unauthenticated_user_cannot_access_products(self):
        response = self.client.get("/api/products/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_authenticated_user_can_access_products(self):
        user =User.objects.create_user(
            username="testuser",
            password="StrongPass@123",
        )

        UserProfile.objects.create(
            user=user,
            role=UserProfile.Role.VIEWER
        )

        login_response = self.client.post(
            "/api/auth/token/",
            {
                "username": "testuser",
                "password": "StrongPass@123",
            },
            format="json",
        )

        self.assertEqual(login_response.status_code, status.HTTP_200_OK)

        access_token = login_response.data["access"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)


class RolePermissionTests(APITestCase):

    def create_user_with_role(self, username, role):
        user = User.objects.create_user(
            username=username,
            password="TestPass@123"
        )

        UserProfile.objects.create(
            user=user,
            role=role
        )

        return user

    def test_admin_can_create_product(self):
        user = self.create_user_with_role(
            "admin_test",
            UserProfile.Role.ADMIN
        )
        self.client.force_authenticate(user=user)

        response = self.client.post("/api/products/", {
            "name": "Admin Medicine",
            "sku": "ADMIN001",
            "price": "10.00",
            "quantity": 10,
            "reorder_level": 5
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_pharmacist_can_create_product(self):
        user = self.create_user_with_role(
            "pharmacist_test",
            UserProfile.Role.PHARMACIST
        )
        self.client.force_authenticate(user=user)

        response = self.client.post("/api/products/", {
            "name": "Pharmacist Medicine",
            "sku": "PHARM001",
            "price": "15.00",
            "quantity": 10,
            "reorder_level": 5
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_inventory_staff_cannot_create_product(self):
        user = self.create_user_with_role(
            "inventory_test",
            UserProfile.Role.INVENTORY_STAFF
        )
        self.client.force_authenticate(user=user)

        response = self.client.post("/api/products/", {
            "name": "Restricted Medicine",
            "sku": "RESTRICT001",
            "price": "10.00",
            "quantity": 10,
            "reorder_level": 5
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_viewer_cannot_create_product(self):
        user = self.create_user_with_role(
            "viewer_test",
            UserProfile.Role.VIEWER
        )
        self.client.force_authenticate(user=user)

        response = self.client.post("/api/products/", {
            "name": "Viewer Medicine",
            "sku": "VIEWER001",
            "price": "10.00",
            "quantity": 10,
            "reorder_level": 5
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_viewer_can_read_products(self):
        user = self.create_user_with_role(
            "viewer_read_test",
            UserProfile.Role.VIEWER
        )
        self.client.force_authenticate(user=user)

        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    
    def test_inventory_staff_can_create_stock_movement(self):
        from products.models import Product

        user = self.create_user_with_role(
            "inventory_stock_test",
            UserProfile.Role.INVENTORY_STAFF
        )

        product = Product.objects.create(
            name="Inventory Test Medicine",
            sku="INVSTOCK001",
            price="20.00",
            quantity=10,
            reorder_level=5
        )

        self.client.force_authenticate(user=user)

        response = self.client.post("/api/stock-movements/", {
            "product": product.id,
            "movement_type": "IN",
            "quantity": 5,
            "notes": "RBAC permission test"
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_viewer_cannot_create_stock_movement(self):
        from products.models import Product

        user = self.create_user_with_role(
            "viewer_stock_test",
            UserProfile.Role.VIEWER
        )

        product = Product.objects.create(
            name="Viewer Test Medicine",
            sku="VIEWSTOCK001",
            price="20.00",
            quantity=10,
            reorder_level=5
        )

        self.client.force_authenticate(user=user)

        response = self.client.post("/api/stock-movements/", {
            "product": product.id,
            "movement_type": "IN",
            "quantity": 5,
            "notes": "RBAC permission test"
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    
    def test_inventory_staff_can_create_supplier(self):
        user = self.create_user_with_role(
            "supplier_staff_test",
            UserProfile.Role.INVENTORY_STAFF
        )
        self.client.force_authenticate(user=user)

        response = self.client.post("/api/suppliers/", {
            "company_name": "Test Pharmacy Supplier",
            "contact_name": "John Smith",
            "email": "supplier@example.com",
            "phone": "1234567890",
            "address": "Chicago, Illinois"
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_pharmacist_cannot_create_supplier(self):
        user = self.create_user_with_role(
            "supplier_pharmacist_test",
            UserProfile.Role.PHARMACIST
        )
        self.client.force_authenticate(user=user)

        response = self.client.post("/api/suppliers/", {
            "company_name": "Restricted Supplier",
            "contact_name": "John Smith",
            "email": "restricted@example.com",
            "phone": "1234567890",
            "address": "Chicago, Illinois"
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_category(self):
        user = self.create_user_with_role(
            "category_admin_test",
            UserProfile.Role.ADMIN
        )
        self.client.force_authenticate(user=user)

        response = self.client.post("/api/categories/", {
            "name": "RBAC Test Category",
            "description": "Category permission test"
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_pharmacist_cannot_create_category(self):
        user = self.create_user_with_role(
            "category_pharmacist_test",
            UserProfile.Role.PHARMACIST
        )
        self.client.force_authenticate(user=user)

        response = self.client.post("/api/categories/", {
            "name": "Restricted Category",
            "description": "Category permission test"
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


    def test_pharmacist_can_create_order(self):
        from products.models import Product

        user = self.create_user_with_role(
            "order_pharmacist_test",
            UserProfile.Role.PHARMACIST
        )

        product = Product.objects.create(
            name="Order Test Medicine",
            sku="ORDERPHARM001",
            price="25.00",
            quantity=20,
            reorder_level=5
        )

        self.client.force_authenticate(user=user)

        response = self.client.post("/api/orders/", {
            "customer_name": "Test Customer",
            "customer_email": "customer@example.com",
            "customer_phone": "1234567890",
            "shipping_address": "Chicago, Illinois",
            "items": [
                {
                    "product": product.id,
                    "quantity": 2
                }
            ]
        }, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_inventory_staff_cannot_create_order(self):
        user = self.create_user_with_role(
            "order_inventory_test",
            UserProfile.Role.INVENTORY_STAFF
        )

        self.client.force_authenticate(user=user)

        response = self.client.post("/api/orders/", {
            "customer_name": "Test Customer",
            "items": []
        }, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_viewer_cannot_create_order(self):
        user = self.create_user_with_role(
            "order_viewer_test",
            UserProfile.Role.VIEWER
        )

        self.client.force_authenticate(user=user)

        response = self.client.post("/api/orders/", {
            "customer_name": "Test Customer",
            "items": []
        }, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


    def test_user_without_profile_cannot_read_products(self):
        user = User.objects.create_user(
            username="no_profile_user",
            password="TestPass@123"
        )

        self.client.force_authenticate(user=user)

        response = self.client.get("/api/products/")

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_user_without_profile_cannot_create_product(self):
        user = User.objects.create_user(
            username="no_profile_writer",
            password="TestPass@123"
        )

        self.client.force_authenticate(user=user)

        response = self.client.post("/api/products/", {
            "name": "Unauthorized Medicine",
            "sku": "NOPROFILE001",
            "price": "10.00",
            "quantity": 10,
            "reorder_level": 5
        })

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_superuser_can_create_product_without_profile(self):
        user = User.objects.create_superuser(
            username="rbac_superuser",
            email="superuser@example.com",
            password="TestPass@123"
        )

        self.client.force_authenticate(user=user)

        response = self.client.post("/api/products/", {
            "name": "Superuser Medicine",
            "sku": "SUPERUSER001",
            "price": "10.00",
            "quantity": 10,
            "reorder_level": 5
        })

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )
