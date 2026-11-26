<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { fundoService } from '@/services/fundoService';
import type { FundoImobiliario } from '@/types/Fundo';
import BuscaAtivos from '@/components/BuscaAtivos.vue';

const fundos = ref<FundoImobiliario[]>([]);
const carregando = ref(true);
const erro = ref<string | null>(null);

const formatarSetor = (setor: string) => {
  if (!setor) return 'SEM SETOR';
  return setor.replace(/_/g, ' ').toUpperCase();
};

onMounted(async () => {
  try {
    fundos.value = await fundoService.listarTodos();
  } catch (err) {
    erro.value = 'Erro ao buscar os fundos no Django. Verifique se o backend está rodando e se o CORS está liberado.';
    console.error(err);
  } finally {
    carregando.value = false;
  }
});
</script>

<template>
  <main class="min-h-screen bg-slate-950 text-slate-100 p-6 md:p-10">
    <div class="max-w-5xl mx-auto">
      <header class="mb-8 border-b border-slate-800 pb-4">
        <h1 class="text-3xl font-bold text-emerald-400">FundsFinder</h1>
        <p class="text-slate-400 text-sm mt-1">Dados em tempo real da API Django</p>
      </header>

      <!-- Busca de ativos + cotação (Yahoo Finance via Django) -->
      <BuscaAtivos />

      <h2 class="text-xl font-bold text-white mb-4">Carteira de FIIs</h2>

      <!-- Estado de Carregamento -->
      <div v-if="carregando" class="text-slate-400 animate-pulse">
        Carregando fundos imobiliários...
      </div>

      <!-- Estado de Erro -->
      <div v-else-if="erro" class="p-4 bg-red-950/60 border border-red-700 text-red-200 rounded-lg">
        {{ erro }}
      </div>

      <!-- Lista de Cards -->
      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        <article v-for="fundo in fundos" :key="fundo.id"
          class="bg-slate-900 border border-slate-800 hover:border-emerald-500/50 transition rounded-xl p-5 shadow-lg">
          <div class="flex justify-between items-start mb-3">
            <div>
              <div class="flex items-center gap-2">
                <h2 class="text-xl font-bold text-white">{{ fundo.codigo }}</h2>
                <span v-if="!fundo.ativo || fundo.preco_mercado == null"
                  class="text-[11px] font-medium text-amber-400 bg-amber-950/80 border border-amber-800/50 px-2 py-0.5 rounded">
                  Encerrado / Sem cotação
                </span>
              </div>
              <span class="text-xs font-medium text-emerald-400 bg-emerald-950/80 px-2 py-0.5 rounded">
                {{ formatarSetor(fundo.setor) }}
              </span>
            </div>

            <div class="text-right">
              <span class="text-xs text-slate-400 block">Preço</span>
              <span class="text-lg font-semibold"
                :class="fundo.preco_mercado != null ? 'text-slate-100' : 'text-slate-500 text-sm'">
                {{ fundo.preco_mercado != null ? `R$ ${Number(fundo.preco_mercado).toFixed(2)}` : 'Indisponível' }}
              </span>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-3 pt-3 border-t border-slate-800 text-sm">
            <div>
              <span class="text-slate-400 block text-xs">DY (12m)</span>
              <span class="font-semibold text-emerald-400">{{ fundo.dividend_yield_medio_12m }}%</span>
            </div>
            <div>
              <span class="text-slate-400 block text-xs">Ativos</span>
              <span class="font-semibold text-slate-200">{{ fundo.quantidade_ativos }}</span>
            </div>
            <div>
              <span class="text-slate-400 block text-xs">Vacância Fin.</span>
              <span class="text-slate-300">{{ fundo.vacancia_financeira }}%</span>
            </div>
            <div>
              <span class="text-slate-400 block text-xs">Vacância Fís.</span>
              <span class="text-slate-300">{{ fundo.vacancia_fisica }}%</span>
            </div>
          </div>
        </article>
      </div>
    </div>
  </main>
</template>
