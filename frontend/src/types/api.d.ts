export interface ChargerItem {
  id: number;
  nome: string;
  status: 'ocupado' | 'disponivel';
  localizacao: string | null;
  tempo_atribuido: number | null;
  // Minutos disponíveis quando o carregador está livre
  tempo_disponivel: number | null;
  ticket_id: number | null;
  // Referência para disponíveis: data do último fechado/solucionado
  ref_date?: string | null;
}

export interface TechnicianRankingItem {
  tecnico: string;
  tickets_atribuidos: number;
}

export interface CarregadorRankingItem {
  id: number;
  nome: string;
  tickets_atribuidos: number;
}
