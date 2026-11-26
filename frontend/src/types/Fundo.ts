export type SetorFundo = 
  | 'titulos_valores_mobiliarios' 
  | 'logistica' 
  | 'shoppings' 
  | 'lajes_corporativas' 
  | (string & {}); // Permite qualquer outro texto caso surja um setor novo no banco

export interface FundoImobiliario {
    id: string;
    codigo: string;
    setor: string;
    dividend_yield_medio_12m: string;
    vacancia_financeira: string;
    vacancia_fisica: string;
    quantidade_ativos: number,
    preco_mercado: number | null;
    ativo: boolean;
}