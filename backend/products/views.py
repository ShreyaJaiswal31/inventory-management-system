from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend

from .models import Product
from .serializers import ProductSerializer
from accounts.permissions import ProductPermission
from .pagination import ProductPagination


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("-id")
    serializer_class = ProductSerializer
    permission_classes = [ProductPermission]
    pagination_class = ProductPagination

    # Enable filtering, searching, and sorting
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    # Filter products by these fields
    filterset_fields = [
        "category",
        "supplier",
        "is_active",
    ]

    # Search products by name and SKU
    search_fields = [
        "name",
        "sku",
    ]

    # Allow sorting by these fields
    ordering_fields = [
        "name",
        "price",
        "quantity",
        "created_at",
        "updated_at",
    ]

    # Default sorting
    ordering = ["-id"]