import api from './api';
import type { AtivosPaginados, Cotacao } from '@/types/Ativo';

export const ativoService = {
  // Chama: GET http://127.0.0.1:8000/api/v1/ativos/?q=...&tipo=...&page=1&page_size=24
  async buscar(
    query?: string,
    tipo?: string,
    page = 1,
    pageSize = 24,
  ): Promise<AtivosPaginados> {
    const response = await api.get<AtivosPaginados>('/ativos/', {
      params: {
        q: query?.trim() || undefined,
        tipo: tipo || undefined,
        page,
        page_size: pageSize,
      },
    });
    return response.data;
  },

  // Chama: GET http://127.0.0.1:8000/api/v1/cotacao/WEGE3/
  async buscarCotacao(ticker: string): Promise<Cotacao> {
    const response = await api.get<Cotacao>(
      `/cotacao/${encodeURIComponent(ticker)}/`,
    );
    return response.data;
  },
};
