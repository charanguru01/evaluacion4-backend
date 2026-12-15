from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductoViewSet, RegistroView

router = DefaultRouter()
router.register(r'productos', ProductoViewSet, basename='producto')

urlpatterns = [
    path('registro/', RegistroView.as_view(), name='registro'),
    path('', include(router.urls)),
]