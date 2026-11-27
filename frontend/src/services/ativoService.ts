import api from './api';
import type { AtivosPaginados, Cotacao } from '@/types/Ativo';

export const ativoService = {
  async buscar(
    query?: string,
    tipo?: string,
    page = 1,
    pageSize = 10,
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

  async buscarCotacao(ticker: string): Promise<Cotacao> {
    const response = await api.get<Cotacao>(
      `/cotacao/${encodeURIComponent(ticker)}/`,
    );
    return response.data;
  },
};
