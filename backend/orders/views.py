
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import Order
from .serializers import OrderSerializer
from .services import create_order, confirm_order
from rest_framework.decorators import action
from accounts.permissions import OrderPermission


class OrderViewSet(viewsets.ModelViewSet):

    http_method_names = ["get", "post", "head", "options"]
    permission_classes = [OrderPermission]
    
    queryset = Order.objects.prefetch_related(
        "items__product"
    ).all().order_by("-id")

    serializer_class = OrderSerializer

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        try:
            order = create_order(
                customer_name=data["customer_name"],
                customer_email=data["customer_email"],
                customer_phone=data.get("customer_phone", ""),
                shipping_address=data["shipping_address"],
                items=data["items"],
            )

        except DjangoValidationError as exc:
            raise ValidationError(exc.messages)

        output_serializer = self.get_serializer(order)

        return Response(
            output_serializer.data,
            status=status.HTTP_201_CREATED
        )


    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):

        try:
            order = confirm_order(order_id=pk)

        except DjangoValidationError as exc:
            raise ValidationError(exc.messages)

        output_serializer = self.get_serializer(order)

        return Response(
            output_serializer.data,
            status=status.HTTP_200_OK
        )
