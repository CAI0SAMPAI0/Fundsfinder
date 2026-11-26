from rest_framework import serializers
from .models import FundoImobiliario
from .services import YahooFinanceService


class FundoImobiliarioSerializer(serializers.ModelSerializer):
    preco_mercado = serializers.SerializerMethodField()

    class Meta:
        model = FundoImobiliario  # define qual modelo esse serializer deve serializar.
        fields = [
            "id",
            "codigo",
            "setor",
            "dividend_yield_medio_12m",
            "vacancia_financeira",
            "vacancia_fisica",
            "quantidade_ativos",
            "preco_mercado",
            "ativo",
        ]  # define os campos que serão serializados.

    def get_preco_mercado(self, obj):
        dados = YahooFinanceService().buscar_cotacao(obj.codigo)
        return dados.get("regularMarketPrice") if dados else None
