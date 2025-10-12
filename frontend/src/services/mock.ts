import type { ChargerStats, TechnicianRankingItem, ChargerItem } from '../types/api.d';

function wait(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export async function fetchChargerStats(): Promise<ChargerStats> {
  await wait(200);
  return {
    ocupacao_atual: 67,
    tempo_medio_ocupado: 42,
    tempo_medio_disponivel: 18,
  };
}

export async function fetchTechnicianRanking(inicio: string, fim: string): Promise<TechnicianRankingItem[]> {
  await wait(250);
  return [
    { tecnico: 'Ana Paula Souza', tickets_atribuidos: 24 },
    { tecnico: 'Bruno Lima', tickets_atribuidos: 19 },
    { tecnico: 'Carlos Andrade', tickets_atribuidos: 15 },
    { tecnico: 'Daniela Freitas', tickets_atribuidos: 13 },
    { tecnico: 'Eduardo Rocha', tickets_atribuidos: 9 },
  ];
}

export async function fetchChargersList(): Promise<ChargerItem[]> {
  await wait(300);
  const nowMin = (Date.now() / 60000) | 0;
  return [
    {
      nome: 'Carregador A1',
      status: 'ocupado',
      localizacao: 'Garagem 1',
      tempo_atribuido: 35,
      ticket_id: 'GLPI-10234',
      categoria: 'Manutenção',
    },
    {
      nome: 'Carregador B1',
      status: 'disponivel',
      localizacao: 'Garagem 2',
      tempo_atribuido: null,
      ticket_id: null,
      categoria: null,
    },
    {
      nome: 'Carregador C3',
      status: 'ocupado',
      localizacao: 'Pátio Externo',
      tempo_atribuido: 12,
      ticket_id: 'GLPI-10391',
      categoria: 'Atendimento',
    },
    {
      nome: 'Carregador D2',
      status: 'disponivel',
      localizacao: 'Bloco Logístico',
      tempo_atribuido: null,
      ticket_id: null,
      categoria: null,
    },
  ];
}