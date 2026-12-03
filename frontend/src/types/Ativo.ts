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

export interface AtivosPaginados {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  ativos: AtivoBusca[];
}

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
  logo?: string | null;
}
