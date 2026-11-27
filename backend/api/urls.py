from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import BuscarAtivosView, CotacaoView

app_name = "api"

router = DefaultRouter(
    trailing_slash=False
)

urlpatterns = [
    path("ativos/", BuscarAtivosView.as_view(), name="buscar_ativos"),
    path("cotacao/<str:ticker>/", CotacaoView.as_view(), name="cotacao"),
]