import type { ChargerItem, TechnicianRankingItem, CarregadorRankingItem } from '../types/api.d';
import * as mock from './mock';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');
// Corrige interpretação de boolean: 'false' (string) não deve ativar mock
const rawUseMock = (import.meta.env.VITE_USE_MOCK ?? '').toString().toLowerCase();
const USE_MOCK = rawUseMock === 'true';

type BackendCarregadorItem = {
  id: number;
  nome: string;
  location: string | null;
  ocupado: boolean;
  desde: string | null;
  ticket_id: number | null;
  ref_date?: string | null;
  ref_ticket_id?: number | null;
  tempo_disponivel_min?: number | null;
};

type BackendCarregadoresResponse = {
  itens: BackendCarregadorItem[];
};

function minutesSince(iso: string | null): number | null {
  if (!iso) return null;
  try {
    const s = iso.includes('T') ? iso : iso.replace(' ', 'T');
    const d = new Date(s);
    if (isNaN(d.getTime())) return null;
    const diffMs = Date.now() - d.getTime();
    if (diffMs < 0) return 0;
    return Math.round(diffMs / 60000);
  } catch {
    return null;
  }
}

export async function fetchChargersList(): Promise<ChargerItem[]> {
  if (USE_MOCK) return mock.fetchChargersList();
  const url = `${API_BASE}/carregadores/`;
  const response = await fetch(url);
  if (!response.ok) throw new Error('Erro ao consultar lista de carregadores.');
  const data: BackendCarregadoresResponse = await response.json();
  const itens = Array.isArray(data?.itens) ? data.itens : [];
  return itens.map((it) => ({
    id: it.id,
    nome: it.nome,
    status: it.ocupado ? 'ocupado' : 'disponivel',
    localizacao: it.location ?? null,
    tempo_atribuido: it.ocupado ? minutesSince(it.desde) : null,
    tempo_disponivel: !it.ocupado
      ? (it.ref_date ? minutesSince(it.ref_date) : (typeof it.tempo_disponivel_min === 'number' ? it.tempo_disponivel_min : null))
      : null,
    ticket_id: it.ocupado ? (it.ticket_id ?? null) : (it.ref_ticket_id ?? null),
    ref_date: it.ref_date ?? null,
  }));
}

type BackendTechnicianRankingItem = {
  tecnico: string;
  tickets_atribuidos: number;
};

export async function fetchTechnicianRanking(inicio?: string, fim?: string): Promise<TechnicianRankingItem[]> {
  if (USE_MOCK) return mock.fetchTechnicianRanking(inicio || '', fim || '');
  const params = new URLSearchParams();
  if (inicio) params.set('inicio', inicio);
  if (fim) params.set('fim', fim);
  const qs = params.toString();
  const url = `${API_BASE}/tecnicos/ranking${qs ? `?${qs}` : ''}`;
  const response = await fetch(url);
  if (!response.ok) throw new Error('Erro ao consultar ranking de técnicos.');
  const data: BackendTechnicianRankingItem[] = await response.json();
  return Array.isArray(data) ? data.map((it) => ({ tecnico: it.tecnico, tickets_atribuidos: it.tickets_atribuidos })) : [];
}

type BackendCarregadorRankingItem = {
  id: number;
  nome: string;
  tickets_atribuidos: number;
};

export async function fetchChargersRanking(inicio?: string, fim?: string, date_field: string = 'date_creation'): Promise<CarregadorRankingItem[]> {
  if (USE_MOCK) {
    // Reutiliza mock de técnicos apenas para manter UI funcionando em modo mock
    const mocked = await mock.fetchTechnicianRanking(inicio || '', fim || '');
    return mocked.map((m, idx) => ({ id: idx + 1, nome: m.tecnico, tickets_atribuidos: m.tickets_atribuidos }));
  }
  const params = new URLSearchParams();
  if (inicio) params.set('inicio', inicio);
  if (fim) params.set('fim', fim);
  if (date_field) params.set('date_field', date_field);
  const qs = params.toString();
  const url = `${API_BASE}/carregadores/ranking${qs ? `?${qs}` : ''}`;
  const response = await fetch(url);
  if (!response.ok) throw new Error('Erro ao consultar ranking de carregadores.');
  const data: BackendCarregadorRankingItem[] = await response.json();
  return Array.isArray(data) ? data.map((it) => ({ id: it.id, nome: it.nome, tickets_atribuidos: it.tickets_atribuidos })) : [];
}
