
from decimal import Decimal

from django.db import transaction
from django.core.exceptions import ValidationError

from products.models import Product
from .models import Order, OrderItem
from stock_movements.models import StockMovement
from stock_movements.services import record_stock_movement

@transaction.atomic
def create_order(
    customer_name,
    customer_email,
    customer_phone,
    shipping_address,
    items,
):
    if not items:
        raise ValidationError("An order must contain at least one item.")

    # Collect unique product IDs and lock products in a consistent order.
    product_ids = sorted({
        item["product"].id for item in items
    })

    products = {
        product.id: product
        for product in Product.objects.select_for_update()
        .filter(id__in=product_ids)
        .order_by("id")
    }

    total_amount = Decimal("0.00")
    order_items = []

    # Validate requested quantities and calculate totals.
    for item in items:
        product = products.get(item["product"].id)
        quantity = item["quantity"]

        if product is None:
            raise ValidationError("One or more products do not exist.")

        if not product.is_active:
            raise ValidationError(
                f"{product.name} is inactive and cannot be ordered."
            )

        if quantity < 1:
            raise ValidationError("Order quantity must be greater than zero.")

        if product.quantity < quantity:
            raise ValidationError(
                f"Insufficient stock for {product.name}. "
                f"Available: {product.quantity}."
            )

        unit_price = product.price
        subtotal = unit_price * quantity

        total_amount += subtotal

        order_items.append(
            OrderItem(
                product=product,
                quantity=quantity,
                unit_price=unit_price,
                subtotal=subtotal,
            )
        )

    # Create the order.
    order = Order.objects.create(
        customer_name=customer_name,
        customer_email=customer_email,
        customer_phone=customer_phone,
        shipping_address=shipping_address,
        total_amount=total_amount,
    )

    # Attach all items to the order.
    for order_item in order_items:
        order_item.order = order

    OrderItem.objects.bulk_create(order_items)

    return order



@transaction.atomic
def confirm_order(order_id):

    # Lock the order to prevent simultaneous confirmations.
    order = Order.objects.select_for_update().get(pk=order_id)

    if order.status != Order.OrderStatus.PENDING:
        raise ValidationError(
            "Only pending orders can be confirmed."
        )

    items = list(
        order.items.select_related("product").order_by("product_id", "id")
    )

    if not items:
        raise ValidationError("Cannot confirm an empty order.")

    # Aggregate quantities in case the same product appears more than once.
    required_quantities = {}

    for item in items:
        product_id = item.product_id
        required_quantities[product_id] = (
            required_quantities.get(product_id, 0) + item.quantity
        )

    # Lock all products in a consistent order.
    products = {
        product.id: product
        for product in Product.objects.select_for_update()
        .filter(id__in=required_quantities.keys())
        .order_by("id")
    }

    # Validate all inventory before making any changes.
    for product_id, required_quantity in required_quantities.items():

        product = products.get(product_id)

        if product is None or not product.is_active:
            raise ValidationError(
                "One or more products are unavailable."
            )

        if product.quantity < required_quantity:
            raise ValidationError(
                f"Insufficient stock for {product.name}. "
                f"Available: {product.quantity}, "
                f"Required: {required_quantity}."
            )

    # Record Stock OUT for every order item.
    for item in items:
        record_stock_movement(
            product_id=item.product_id,
            movement_type=StockMovement.MovementType.STOCK_OUT,
            quantity=item.quantity,
            notes=f"Order #{order.id} confirmed",
        )

    # Update order status only after all movements succeed.
    order.status = Order.OrderStatus.CONFIRMED
    order.save(update_fields=["status", "updated_at"])

    return order
