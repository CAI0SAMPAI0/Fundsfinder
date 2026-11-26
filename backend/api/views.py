from rest_framework import viewsets, permissions, status, filters
from .models import FundoImobiliario
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .serializers import FundoImobiliarioSerializer
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from .services import CatalogoB3Service, YahooFinanceService


class FundoImobiliarioViewSet(viewsets.ModelViewSet):
    # queryset: configura o queryset base para ser utilizado pela API. Ele é utilizado na ação de listar, por exemplo.
    queryset = FundoImobiliario.objects.all()
    serializer_class = FundoImobiliarioSerializer  # configura os dados a serem enviados e utilizados pela API.
    permission_classes = [AllowAny]  # momentaneamente para testes permissions.IsAuthenticated configura as permissões para a API.
    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]  # configura os filtros para a API.
    ordering_fields = [
        "codigo"
        "dividend_yield_medio_12m",
        "setor",
        "vacancia_financeira",
        "vacancia_fisica",
        "quantidade_ativos",
    ]  # ordena os resultados da API.
    filterset_fields = ["codigo", "setor", "ativo"]
    search_fields = ["codigo", "setor"]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if "ativo" not in self.request.query_params:
            queryset = queryset.filter(ativo=True)
        return queryset
    

class BuscarAtivosView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        query = request.query_params.get("q", "").strip()
        tipo = request.query_params.get("tipo")

        try:
            page = int(request.query_params.get("page", 1))
        except ValueError:
            page = 1

        try:
            page_size = int(request.query_params.get("page_size", 24))
        except ValueError:
            page_size = 24

        resultado = CatalogoB3Service().listar_e_filtrar(
            query=query,
            tipo=tipo,
            page=page,
            page_size=page_size,
        )

        # Fallback para o Yahoo Search caso o catálogo público esteja indisponível e haja termo de busca
        if resultado["total"] == 0 and query and not CatalogoB3Service().obter_todos():
            ativos_yahoo = YahooFinanceService().buscar_ativos(query=query, tipo=tipo)
            resultado = {
                "total": len(ativos_yahoo),
                "page": 1,
                "page_size": len(ativos_yahoo) or page_size,
                "total_pages": 1,
                "ativos": ativos_yahoo,
            }

        return Response(resultado)


class CotacaoView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, ticker: str):
        dados = YahooFinanceService().buscar_cotacao(ticker)
        if not dados:
            return Response(
                {"detail": f"Cotação não encontrada para '{ticker}'."},
                status=status.HTTP_404_NOT_FOUND,
            )

        preco = dados.get("regularMarketPrice")
        fechamento_anterior = dados.get("chartPreviousClose")
        variacao_percentual = None
        if preco is not None and fechamento_anterior:
            variacao_percentual = round(
                ((preco - fechamento_anterior) / fechamento_anterior) * 100, 2
            )

        return Response({
            "ticker": YahooFinanceService.normalizar_ticker(ticker),
            "nome": dados.get("longName") or dados.get("shortName"),
            "moeda": dados.get("currency"),
            "preco": preco,
            "fechamento_anterior": fechamento_anterior,
            "variacao_percentual": variacao_percentual,
            "minima_dia": dados.get("regularMarketDayLow"),
            "maxima_dia": dados.get("regularMarketDayHigh"),
            "volume": dados.get("regularMarketVolume"),
            "atualizado_em": dados.get("regularMarketTime"),
        })
