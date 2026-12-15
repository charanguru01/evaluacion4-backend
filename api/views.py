import random
from django.conf import settings
from django.contrib.auth.models import User
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from guardian.shortcuts import assign_perm

# SDK oficial de Transbank (Webpay Plus)
from transbank.webpay.webpay_plus.transaction import Transaction
from transbank.common.options import WebpayOptions
from transbank.common.integration_type import IntegrationType

from .models import Producto
from .serializers import ProductoSerializer, RegistroUsuarioSerializer
from .permissions import EsDuenoObjetoGuardian


class RegistroView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegistroUsuarioSerializer
    permission_classes = [AllowAny]


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer
    permission_classes = [IsAuthenticated, EsDuenoObjetoGuardian]

    def perform_create(self, serializer):
        producto = serializer.save(owner=self.request.user)
        assign_perm('api.change_producto', self.request.user, producto)
        assign_perm('api.delete_producto', self.request.user, producto)

    def _get_transbank_tx(self):
        options = WebpayOptions(
            commerce_code=settings.TRANSBANK_COMMERCE_CODE,
            api_key=settings.TRANSBANK_API_KEY,
            integration_type=IntegrationType.TEST
        )
        return Transaction(options)

    # INTEGRACIÓN EXTERNA 1: Iniciar transacción en Webpay Plus
    @action(detail=True, methods=['post'], url_path='pagar')
    def iniciar_pago_webpay(self, request, pk=None):
        producto = self.get_object()
        tx = self._get_transbank_tx()

        buy_order = f"ORD-{producto.id}-{random.randint(1000, 9999)}"
        session_id = f"SES-{request.user.id}-{random.randint(1000, 9999)}"
        amount = float(producto.precio)
        return_url = request.build_absolute_uri('/api/productos/confirmar-pago/')

        try:
            response = tx.create(buy_order, session_id, amount, return_url)
            return Response({
                "mensaje": "Transacción iniciada en Webpay Plus",
                "producto": producto.nombre,
                "orden_compra": buy_order,
                "monto_clp": amount,
                "token_ws": response.get("token"),
                "url_webpay": response.get("url")
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({
                "error": "Error al conectar con Webpay Plus",
                "detalle": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    # INTEGRACIÓN EXTERNA 2: Confirmar transacción en Webpay Plus
    @action(detail=False, methods=['post', 'get'], url_path='confirmar-pago', permission_classes=[AllowAny])
    def confirmar_pago_webpay(self, request):
        token = request.data.get('token_ws') or request.query_params.get('token_ws')
        if not token:
            return Response({"error": "Debe enviar token_ws"}, status=status.HTTP_400_BAD_REQUEST)

        tx = self._get_transbank_tx()
        try:
            response = tx.commit(token)
            return Response({
                "mensaje": "Respuesta de confirmación Webpay Plus",
                "estado": response.get("status"),
                "orden_compra": response.get("buy_order"),
                "monto": response.get("amount"),
                "codigo_autorizacion": response.get("authorization_code"),
                "detalle_completo": response
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                "error": "No se pudo confirmar el pago en Webpay Plus",
                "detalle": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)