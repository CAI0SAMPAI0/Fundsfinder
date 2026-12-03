import math
import os
import re
import unicodedata
from typing import ClassVar

import requests
from django.core.cache import cache
from dotenv import load_dotenv

load_dotenv()


def _sem_acento(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", texto)
    return (
        "".join(c for c in normalizado if not unicodedata.combining(c)).strip().lower()
    )


class CatalogoB3Service:
    """
    Lista e filtra todos os ativos da B3 usando o endpoint público de listagem
    da brapi (sem necessidade de token), com cache para respostas rápidas.
    """

    LIST_URL = "https://brapi.dev/api/quote/list"
    HEADERS: ClassVar[dict[str, str]] = {"User-Agent": "Mozilla/5.0"}
    CACHE_KEY = "catalogo_b3_ativos_v1"
    CACHE_KEY_LOGOS = "catalogo_b3_logos_v1"
    CACHE_TIMEOUT = 60 * 30  # 30 minutos
    LOGO_URL = "https://brapi.dev/icons/{ticker}.svg"

    MAPA_SUBTIPO: ClassVar[dict[str, str]] = {
        "stock": "acao",
        "unit": "acao",
        "fii": "fii",
        "fi-agro": "fiagro",
        "fi-infra": "fi-infra",
        "etf": "etf",
        "bdr": "bdr",
        "fip": "fip",
        "fidc": "fidc",
    }

    @classmethod
    def _classificar_brapi(cls, item: dict) -> str | None:
        subtipo = (item.get("subType") or "").strip().lower()
        tipo = (item.get("type") or "").strip().lower()

        if subtipo in cls.MAPA_SUBTIPO:
            return cls.MAPA_SUBTIPO[subtipo]
        if tipo == "stock":
            return "acao"
        if tipo == "bdr":
            return "bdr"
        if tipo == "fund":
            nome = (item.get("name") or "").upper()
            if "FIAGRO" in nome:
                return "fiagro"
            if "FII" in nome:
                return "fii"
            return "etf"
        return None

    @classmethod
    def _logo(cls, item: dict, ticker: str) -> str:
        return item.get("logo") or cls.LOGO_URL.format(ticker=ticker)

    def obter_todos(self) -> list[dict]:
        em_cache = cache.get(self.CACHE_KEY)
        if em_cache is not None:
            return em_cache

        try:
            response = requests.get(
                self.LIST_URL,
                params={"limit": 3000},
                headers=self.HEADERS,
                timeout=15,
            )
        except requests.RequestException:
            return []

        if response.status_code != 200:
            return []

        stocks = response.json().get("stocks", [])
        ativos: list[dict] = []
        vistos: set[str] = set()

        for item in stocks:
            ticker = (item.get("stock") or "").strip().upper()
            if not ticker or ticker in vistos:
                continue

            # Ignora mercado fracionário (ex.: PETR4F, FDES11F)
            if len(ticker) >= 2 and ticker[-1] == "F" and ticker[-2].isdigit():
                continue

            categoria = self._classificar_brapi(item)
            if not categoria:
                continue

            vistos.add(ticker)
            variacao = item.get("change")
            ativos.append(
                {
                    "ticker": ticker,
                    "symbol": f"{ticker}.SA",
                    "nome": item.get("name") or ticker,
                    "tipo": categoria,
                    "preco": item.get("close"),
                    "variacao_percentual": round(variacao, 2)
                    if variacao is not None
                    else None,
                    "setor": item.get("subsector") or item.get("sector"),
                    "logo": self._logo(item, ticker),
                }
            )

        if ativos:
            cache.set(self.CACHE_KEY, ativos, timeout=self.CACHE_TIMEOUT)
            cache.set(
                self.CACHE_KEY_LOGOS,
                {a["ticker"]: a["logo"] for a in ativos},
                timeout=self.CACHE_TIMEOUT,
            )
        return ativos

    @classmethod
    def logo_por_ticker(cls) -> dict[str, str]:
        em_cache = cache.get(cls.CACHE_KEY_LOGOS)
        if em_cache is not None:
            return em_cache

        mapa = {a["ticker"]: a["logo"] for a in cls().obter_todos() if a.get("logo")}
        if mapa:
            cache.set(cls.CACHE_KEY_LOGOS, mapa, timeout=cls.CACHE_TIMEOUT)
        return mapa

    @classmethod
    def logo_do_ticker(cls, ticker: str) -> str:
        ticker = ticker.strip().upper()
        return cls.logo_por_ticker().get(ticker) or cls.LOGO_URL.format(ticker=ticker)

    def listar_e_filtrar(
        self,
        query: str = "",
        tipo: str | None = None,
        page: int = 1,
        page_size: int = 24,
    ) -> dict:
        todos = self.obter_todos()
        filtrados = todos

        tipo_normalizado = _sem_acento(tipo) if tipo else None
        if tipo_normalizado:
            filtrados = [
                ativo for ativo in filtrados if ativo.get("tipo") == tipo_normalizado
            ]

        query_limpa = _sem_acento(query) if query else ""
        if query_limpa:
            filtrados = [
                ativo
                for ativo in filtrados
                if query_limpa in _sem_acento(ativo.get("ticker", ""))
                or query_limpa in _sem_acento(ativo.get("nome") or "")
            ]

        page = max(1, page)
        page_size = max(1, min(page_size, 100))
        total = len(filtrados)
        total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 1
        inicio = (page - 1) * page_size
        fim = inicio + page_size

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "ativos": filtrados[inicio:fim],
        }


class YahooFinanceService:
    CHART_URL = os.getenv(
        "URL_COTACAO", "https://query1.finance.yahoo.com/v8/finance/chart"
    )
    SEARCH_URL = "https://query1.finance.yahoo.com/v1/finance/search"
    HEADERS: ClassVar[dict[str, str]] = {"User-Agent": "Mozilla/5.0"}

    REGRAS_NOMES: ClassVar[dict[str, tuple[str, ...]]] = {
        "fiagro": ("FIAGRO", "AGROINDUSTRIAL", "CADEIAS PRODUTIVAS AGROINDUSTRIAIS"),
        "fi-infra": ("FI-INFRA", "INFRAESTRUTURA", "DEBENTURES INCENTIVADAS"),
        "fii": (
            "FII ",
            " FII",
            "FUNDO DE INVESTIMENTO IMOBILIARIO",
            "FUNDO IMOBILIÁRIO",
            "IMOBILIARO",
        ),
        "etf": ("ETF", "ISHARES", "TREND", "INDEX FUND"),
        "bdr": ("BDR", " DRN", " DR1", " DR2", " DR3"),
    }

    @staticmethod
    def normalizar_ticker(codigo: str) -> str:
        return codigo.strip().upper().removesuffix(".SA")

    def classificar_ativo(self, item: dict) -> str | None:
        symbol = (item.get("symbol") or "").upper()
        shortname = (item.get("shortname") or "").upper()
        longname = (item.get("longname") or "").upper()
        industry = (item.get("industry") or "").upper()
        quote_type = (item.get("quoteType") or "").upper()

        nomes = f"{shortname} {longname}"

        for categoria, termos in self.REGRAS_NOMES.items():
            if any(termo in nomes for termo in termos):
                return categoria

        if symbol.endswith(".SA"):
            if re.search(r"11\.SA$", symbol):
                if quote_type == "ETF":
                    return "etf"
                if "REIT" in industry or "REAL ESTATE" in industry:
                    return "fii"
                if re.search(r"\b(UNT|UNIT|N2)\b", nomes):
                    return "acao"
                return "fii"

            if re.search(r"(32|33|34|35|39)\.SA$", symbol):
                return "bdr"

            if re.search(r"[3456]\.SA$", symbol):
                return "acao"

        if quote_type == "ETF":
            return "etf"
        if "REIT" in industry:
            return "reit"
        if quote_type == "CRYPTOCURRENCY":
            return "cripto"
        if quote_type == "EQUITY":
            return "acao"

        return None

    def buscar_ativos(self, query: str, tipo: str | None = None) -> list[dict]:
        query_limpa = (query or "").strip()
        if not query_limpa:
            return []

        tipo_normalizado = _sem_acento(tipo) if tipo else None
        chave_cache = f"search_{_sem_acento(query_limpa)}_{tipo_normalizado or 'todos'}"
        dados_em_cache = cache.get(chave_cache)
        if dados_em_cache is not None:
            return dados_em_cache

        params = {"q": query_limpa, "quotesCount": 15, "newsCount": 0}
        try:
            response = requests.get(
                self.SEARCH_URL, params=params, headers=self.HEADERS, timeout=5
            )
        except requests.RequestException:
            return []

        if response.status_code != 200:
            return []

        quotes = response.json().get("quotes", [])
        ativos = []

        for item in quotes:
            if item.get("exchange") != "SAO":
                continue

            symbol = (item.get("symbol") or "").upper()
            if not symbol.endswith(".SA"):
                continue

            ticker = self.normalizar_ticker(symbol)

            # Ignora códigos fracionários (F) e duplicados (Q) da B3 (ex.: WEGE3F.SA, HGLG11Q.SA)
            if len(ticker) >= 2 and ticker[-1] in ("F", "Q") and ticker[-2].isdigit():
                continue

            categoria = self.classificar_ativo(item)
            if tipo_normalizado and (
                not categoria or _sem_acento(categoria) != tipo_normalizado
            ):
                continue

            ativos.append(
                {
                    "ticker": ticker,
                    "symbol": symbol,
                    "nome": item.get("longname") or item.get("shortname"),
                    "tipo": categoria,
                }
            )

        cache.set(chave_cache, ativos, timeout=60 * 10)
        return ativos

    def buscar_cotacao(self, codigo: str) -> dict | None:
        ticker = self.normalizar_ticker(codigo)
        chave_cache = f"cotacao_{ticker}"
        dados_em_cache = cache.get(chave_cache)
        if dados_em_cache is not None:
            return dados_em_cache  # retorna os dados em cache se existirem sem ficar buscando novamente.

        url = f"{self.CHART_URL}/{ticker}.SA"
        try:
            response = requests.get(url, headers=self.HEADERS, timeout=5)
        except requests.RequestException:
            return None

        if response.status_code == 200:
            dados = response.json()
            resultados = dados.get("chart", {}).get("result")
            if resultados:
                cotacao = resultados[0].get("meta")
                cache.set(chave_cache, cotacao, timeout=60 * 10)
                return cotacao

        return None
