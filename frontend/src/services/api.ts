import type { ChargerStats, TechnicianRankingItem, ChargerItem } from '../types/api.d';

const BASE_URL = '/api/v1';

async function fetchFromAPI<T>(endpoint: string): Promise<T> {
  const response = await fetch(`${BASE_URL}${endpoint}`);
  if (!response.ok) {
    throw new Error('Erro ao consultar dados do GLPI.');
  }
  return response.json();
}

export async function fetchChargerStats(): Promise<ChargerStats> {
  return fetchFromAPI<ChargerStats>('/carregadores/stats');
}

export async function fetchTechnicianRanking(inicio: string, fim: string): Promise<TechnicianRankingItem[]> {
  return fetchFromAPI<TechnicianRankingItem[]>(`/carregadores/ranking?inicio=${inicio}&fim=${fim}`);
}

export async function fetchChargersList(): Promise<ChargerItem[]> {
  return fetchFromAPI<ChargerItem[]>('/carregadores/lista');
}
