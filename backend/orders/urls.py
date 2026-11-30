
from rest_framework.routers import DefaultRouter

from .views import OrderViewSet


router = DefaultRouter()

router.register(
    prefix="orders",
    viewset=OrderViewSet,
    basename="order"
)

urlpatterns = router.urls
