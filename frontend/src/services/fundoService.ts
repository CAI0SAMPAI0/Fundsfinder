import api from './api';
import type { FundoImobiliario } from '@/types/Fundo';

interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface FiiFiltros {
  setor?: string;
  search?: string;
  ordering?: string;
  page?: number;
}

export const listarFiis = async (filtros: FiiFiltros): Promise<PaginatedResponse<FundoImobiliario>> => {
  const response = await api.get<PaginatedResponse<FundoImobiliario>>('/fundos', {
    params: filtros,
  });
  return response.data
};

export const fundoService = {
  async listarTodos(): Promise<FundoImobiliario[]> {
    const response = await api.get<
      FundoImobiliario[] | PaginatedResponse<FundoImobiliario>
    >('/fundos');
    const lista = Array.isArray(response.data)
      ? response.data
      : (response.data?.results ?? []);

    // Remove qualquer item nulo/inválido caso exista no banco
    return lista.filter(
      (item: FundoImobiliario | null): item is FundoImobiliario =>
        item !== null && Boolean(item.id),
    );
  },
};
