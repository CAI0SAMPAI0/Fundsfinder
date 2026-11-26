export type TipoAtivo =
  | 'acao'
  | 'fii'
  | 'fiagro'
  | 'fi-infra'
  | 'etf'
  | 'bdr'
  | 'fip'
  | 'fidc'
  | 'reit'
  | 'cripto';

// Cada item dentro de {"ativos": [...]} do BuscarAtivosView
export interface AtivoBusca {
  ticker: string;
  symbol: string;
  nome: string | null;
  tipo: TipoAtivo | null;
  preco?: number | null;
  variacao_percentual?: number | null;
  setor?: string | null;
  logo?: string | null;
}

// Resposta paginada do GET /api/v1/ativos/
export interface AtivosPaginados {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  ativos: AtivoBusca[];
}

// O objeto retornado pelo CotacaoView
export interface Cotacao {
  ticker: string;
  nome: string | null;
  moeda: string | null;
  preco: number | null;
  fechamento_anterior: number | null;
  variacao_percentual: number | null;
  minima_dia: number | null;
  maxima_dia: number | null;
  volume: number | null;
  atualizado_em: number | null;
}
