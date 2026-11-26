<script setup lang="ts">
import { ref, onMounted } from 'vue';
import axios from 'axios';
import { ativoService } from '@/services/ativoService';
import type { AtivoBusca, Cotacao } from '@/types/Ativo';

// 1. Estados dos filtros e paginação
const busca = ref('');
const tipo = ref('');
const paginaAtual = ref(1);
const totalPaginas = ref(1);
const totalAtivos = ref(0);
const ITENS_POR_PAGINA = 18;

// 2. Estados da listagem/busca (GET /api/v1/ativos/)
const resultados = ref<AtivoBusca[]>([]);
const buscando = ref(false);
const erroBusca = ref<string | null>(null);

// 3. Estados da cotação selecionada (GET /api/v1/cotacao/<ticker>/)
const cotacao = ref<Cotacao | null>(null);
const carregandoCotacao = ref(false);
const erroCotacao = ref<string | null>(null);

const TIPOS_OPCOES = [
  { valor: '', label: 'Todos' },
  { valor: 'acao', label: 'Ações' },
  { valor: 'fii', label: 'FIIs' },
  { valor: 'fiagro', label: 'FIAGROs' },
  { valor: 'fi-infra', label: 'FI-Infra' },
  { valor: 'etf', label: 'ETFs' },
  { valor: 'bdr', label: 'BDRs' },
];

const formatarMoeda = (valor: number | null | undefined, moeda: string | null = 'BRL') => {
  if (valor == null) return 'N/D';
  const prefixo = moeda === 'BRL' ? 'R$' : (moeda ?? '');
  return `${prefixo} ${Number(valor).toFixed(2)}`;
};

const extrairErro = (err: unknown, padrao: string) => {
  if (axios.isAxiosError(err)) {
    const detail = err.response?.data?.detail;
    if (typeof detail === 'string') return detail;
  }
  return padrao;
};

const carregarAtivos = async (pagina = 1) => {
  buscando.value = true;
  erroBusca.value = null;

  try {
    const resposta = await ativoService.buscar(
      busca.value,
      tipo.value || undefined,
      pagina,
      ITENS_POR_PAGINA,
    );
    resultados.value = resposta.ativos;
    paginaAtual.value = resposta.page;
    totalPaginas.value = resposta.total_pages;
    totalAtivos.value = resposta.total;
  } catch (err) {
    erroBusca.value = extrairErro(
      err,
      'Erro ao carregar os ativos no Django. Verifique se o backend está rodando.',
    );
    resultados.value = [];
  } finally {
    buscando.value = false;
  }
};

const pesquisar = () => {
  carregarAtivos(1);
};

const selecionarTipo = (novoTipo: string) => {
  tipo.value = novoTipo;
  carregarAtivos(1);
};

const mudarPagina = (novaPagina: number) => {
  if (novaPagina < 1 || novaPagina > totalPaginas.value) return;
  carregarAtivos(novaPagina);
};

const verCotacao = async (ticker: string) => {
  carregandoCotacao.value = true;
  erroCotacao.value = null;

  try {
    cotacao.value = await ativoService.buscarCotacao(ticker);
  } catch (err) {
    erroCotacao.value = extrairErro(
      err,
      `Não foi possível carregar a cotação de ${ticker}.`,
    );
    cotacao.value = null;
  } finally {
    carregandoCotacao.value = false;
  }
};

// Carrega todos os ativos da B3 assim que a tela abre
onMounted(() => {
  carregarAtivos(1);
});
</script>

<template>
  <section class="mb-10 bg-slate-900/70 border border-slate-800 rounded-xl p-6">
    <div class="flex flex-wrap items-baseline justify-between gap-2 mb-4">
      <div>
        <h2 class="text-xl font-bold text-white">Ativos e Cotações</h2>
        <p class="text-slate-400 text-sm">
          Filtre por categoria ou pesquise por ticker/nome e clique em um ativo para ver a cotação detalhada.
        </p>
      </div>
      <span class="text-xs text-slate-400">
        {{ totalAtivos.toLocaleString('pt-BR') }} ativos encontrados
      </span>
    </div>

    <!-- Abas rápidas de filtro por tipo (dispara nova consulta imediatamente) -->
    <div class="flex flex-wrap gap-2 mb-4">
      <button
        v-for="opcao in TIPOS_OPCOES"
        :key="opcao.valor"
        type="button"
        @click="selecionarTipo(opcao.valor)"
        class="px-3.5 py-1.5 rounded-lg text-sm font-medium transition cursor-pointer border"
        :class="
          tipo === opcao.valor
            ? 'bg-emerald-500 text-slate-950 border-emerald-400'
            : 'bg-slate-950 text-slate-300 border-slate-800 hover:border-emerald-500/50'
        "
      >
        {{ opcao.label }}
      </button>
    </div>

    <!-- Formulário de busca por texto -->
    <form @submit.prevent="pesquisar" class="flex flex-col sm:flex-row gap-3 mb-5">
      <input
        v-model="busca"
        type="text"
        placeholder="Filtrar por ticker ou nome (ex.: WEGE3, HGLG11, KNCA11)..."
        class="flex-1 bg-slate-950 border border-slate-700 focus:border-emerald-500 focus:outline-none rounded-lg px-4 py-2.5 text-slate-100 placeholder-slate-500"
      />

      <button
        type="submit"
        :disabled="buscando"
        class="bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 text-slate-950 font-semibold px-5 py-2.5 rounded-lg transition cursor-pointer"
      >
        {{ buscando ? 'Carregando...' : 'Buscar' }}
      </button>
    </form>

    <!-- Erro da busca -->
    <div
      v-if="erroBusca"
      class="mb-4 p-3 bg-red-950/60 border border-red-700 text-red-200 rounded-lg text-sm"
    >
      {{ erroBusca }}
    </div>

    <!-- Card da cotação detalhada selecionada (Yahoo Finance) -->
    <div v-if="carregandoCotacao" class="mb-5 text-sm text-slate-400 animate-pulse">
      Consultando cotação em tempo real...
    </div>

    <div
      v-else-if="erroCotacao"
      class="mb-5 p-3 bg-red-950/60 border border-red-700 text-red-200 rounded-lg text-sm"
    >
      {{ erroCotacao }}
    </div>

    <div
      v-else-if="cotacao"
      class="mb-6 bg-slate-950 border border-emerald-500/40 rounded-xl p-5"
    >
      <div class="flex flex-wrap justify-between items-start gap-4 mb-4">
        <div>
          <span class="text-xs uppercase tracking-wider text-emerald-400 font-semibold">
            Cotação Detalhada
          </span>
          <h3 class="text-2xl font-bold text-white">{{ cotacao.ticker }}</h3>
          <p class="text-sm text-slate-400">{{ cotacao.nome || 'Sem nome' }}</p>
        </div>

        <div class="text-right">
          <div class="text-2xl font-bold text-slate-100">
            {{ formatarMoeda(cotacao.preco, cotacao.moeda) }}
          </div>
          <div
            v-if="cotacao.variacao_percentual != null"
            class="text-sm font-semibold"
            :class="cotacao.variacao_percentual >= 0 ? 'text-emerald-400' : 'text-red-400'"
          >
            {{ cotacao.variacao_percentual >= 0 ? '+' : '' }}{{ cotacao.variacao_percentual }}%
          </div>
        </div>
      </div>

      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-4 border-t border-slate-800 text-sm">
        <div>
          <span class="text-xs text-slate-400 block">Fech. Anterior</span>
          <span class="font-medium text-slate-200">
            {{ formatarMoeda(cotacao.fechamento_anterior, cotacao.moeda) }}
          </span>
        </div>
        <div>
          <span class="text-xs text-slate-400 block">Mínima do Dia</span>
          <span class="font-medium text-slate-200">
            {{ formatarMoeda(cotacao.minima_dia, cotacao.moeda) }}
          </span>
        </div>
        <div>
          <span class="text-xs text-slate-400 block">Máxima do Dia</span>
          <span class="font-medium text-slate-200">
            {{ formatarMoeda(cotacao.maxima_dia, cotacao.moeda) }}
          </span>
        </div>
        <div>
          <span class="text-xs text-slate-400 block">Volume</span>
          <span class="font-medium text-slate-200">
            {{ cotacao.volume != null ? cotacao.volume.toLocaleString('pt-BR') : 'N/D' }}
          </span>
        </div>
      </div>
    </div>

    <!-- Carregando listagem -->
    <div v-if="buscando && resultados.length === 0" class="text-sm text-slate-400 animate-pulse py-4">
      Carregando lista de ativos...
    </div>

    <!-- Grade de ativos -->
    <template v-else-if="resultados.length > 0">
      <div
        class="transition-opacity duration-200"
        :class="{ 'opacity-40 pointer-events-none': buscando }"
      >
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 mb-5">
          <button
            v-for="ativo in resultados"
            :key="ativo.ticker"
            type="button"
            @click="verCotacao(ativo.ticker)"
            class="text-left bg-slate-950 border border-slate-800 hover:border-emerald-500/60 rounded-lg p-3.5 transition cursor-pointer"
          >
            <div class="flex items-center justify-between gap-2 mb-1">
              <div class="flex items-center gap-2 min-w-0">
                <span class="font-bold text-white">{{ ativo.ticker }}</span>
                <span
                  v-if="ativo.tipo"
                  class="text-[11px] uppercase font-medium px-2 py-0.5 rounded bg-emerald-950 text-emerald-400"
                >
                  {{ ativo.tipo }}
                </span>
              </div>
              <span v-if="ativo.preco != null" class="text-sm font-semibold text-slate-200 shrink-0">
                {{ formatarMoeda(ativo.preco) }}
              </span>
            </div>

            <div class="flex items-center justify-between gap-2">
              <p class="text-xs text-slate-400 truncate">
                {{ ativo.nome || ativo.symbol }}
              </p>
              <span
                v-if="ativo.variacao_percentual != null"
                class="text-xs font-medium shrink-0"
                :class="ativo.variacao_percentual >= 0 ? 'text-emerald-400' : 'text-red-400'"
              >
                {{ ativo.variacao_percentual >= 0 ? '+' : '' }}{{ ativo.variacao_percentual }}%
              </span>
            </div>
          </button>
        </div>

        <!-- Paginação -->
        <div class="flex items-center justify-between pt-3 border-t border-slate-800 text-sm">
          <button
            type="button"
            :disabled="paginaAtual <= 1"
            @click="mudarPagina(paginaAtual - 1)"
            class="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-emerald-500/50 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer transition"
          >
            Anterior
          </button>

          <span class="text-slate-400">
            Página <strong class="text-slate-200">{{ paginaAtual }}</strong> de
            <strong class="text-slate-200">{{ totalPaginas }}</strong>
          </span>

          <button
            type="button"
            :disabled="paginaAtual >= totalPaginas"
            @click="mudarPagina(paginaAtual + 1)"
            class="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 hover:border-emerald-500/50 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer transition"
          >
            Próxima
          </button>
        </div>
      </div>
    </template>

    <p v-else-if="!erroBusca" class="text-sm text-slate-400">
      Nenhum ativo encontrado para os filtros informados.
    </p>
  </section>
</template>
