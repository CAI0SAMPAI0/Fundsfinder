from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import FundoImobiliarioViewSet, BuscarAtivosView, CotacaoView

app_name = "api"

router = DefaultRouter(
    trailing_slash=False
)
router.register(
    r"fundos", FundoImobiliarioViewSet, basename="fundoimobiliario"
)

urlpatterns = [
    path("ativos/", BuscarAtivosView.as_view(), name="buscar_ativos"),
    path("cotacao/<str:ticker>/", CotacaoView.as_view(), name="cotacao"),
] + router.urls