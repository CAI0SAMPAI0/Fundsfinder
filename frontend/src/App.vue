<script setup lang="ts">
import { ref } from 'vue';
import { listarFiis } from '@/services/fundoService';
import type { FundoImobiliario } from '@/types/Fundo';
import BuscaAtivos from '@/components/BuscaAtivos.vue';

const fundos = ref<FundoImobiliario[]>([]);
const carregando = ref(true);
const erro = ref<string | null>(null);

// Paginação

const paginaAtual = ref(1);
const totalItens = ref(0);
const temProxima = ref(false);
const temAnterior = ref(false);

const formatarSetor = (setor: string) => {
  if (!setor) return 'SEM SETOR';
  return setor.replace(/_/g, ' ').toUpperCase();
};

const carregarPagina = async (pagina: number) => {
  carregando.value = true;
  try {
    const dadosPaginados = await listarFiis({ page: pagina })
    fundos.value = dadosPaginados.results;
    totalItens.value = dadosPaginados.count;
    temProxima.value = dadosPaginados.next !== null;
    temAnterior.value = dadosPaginados.previous !== null;
    paginaAtual.value = pagina;
  } catch (err) {
    erro.value = 'Erro ao buscar os fundos paginados.';
    console.error(err)
  } finally {
    carregando.value = false
  }
};

</script>

<template>
  <main class="min-h-screen bg-slate-950 text-slate-100 p-6 md:p-10">
    <div class="max-w-5xl mx-auto">
      <header class="mb-8 border-b border-slate-800 pb-4">
        <h1 class="text-3xl font-bold text-emerald-400">FundsFinder</h1>
      </header>
      <BuscaAtivos />
    </div>
  </main>
</template>
