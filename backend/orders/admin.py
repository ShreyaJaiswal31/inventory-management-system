from django.contrib import admin
from .models import Order, OrderItem

# Register your models here.


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "customer_name",
        "customer_email",
        "status",
        "total_amount",
        "created_at",
    )

    search_fields = (
        "customer_name",
        "customer_email",
    )

    list_filter = (
        "status",
        "created_at",
    )

    readonly_fields = (
        "total_amount",
        "created_at",
        "updated_at",
    )

    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "order",
        "product",
        "quantity",
        "unit_price",
        "subtotal",
    )

    search_fields = (
        "product__name",
        "order__customer_name",
    )
