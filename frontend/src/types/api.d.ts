export interface ChargerStats {
  ocupacao_atual: number;
  tempo_medio_ocupado: number;
  tempo_medio_disponivel: number;
}

export interface TechnicianRankingItem {
  tecnico: string;
  tickets_atribuidos: number;
}

export interface ChargerItem {
  nome: string;
  status: 'ocupado' | 'disponivel';
  localizacao: string;
  tempo_atribuido: number | null;
  ticket_id: string | null;
  categoria: string | null;
}
