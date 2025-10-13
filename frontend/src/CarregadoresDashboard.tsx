import { useState, useEffect, useRef, useMemo } from 'react';
import { RotateCcw, User, Truck } from "lucide-react";
import { Button } from "./components/ui/button";
import { Badge } from "./components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "./components/ui/card";
import { fetchChargersList, fetchChargersRanking } from './services/api';
import type { ChargerItem, CarregadorRankingItem } from './types/api.d';
import { DateRangePicker } from "./components/DateRangePicker";

export default function CarregadoresDashboard() {
  const [chargersList, setChargersList] = useState<ChargerItem[] | null>(null);
  const [chargerRanking, setChargerRanking] = useState<CarregadorRankingItem[] | null>(null);
  const [loading, setLoading] = useState<{ list: boolean; ranking: boolean }>({ list: false, ranking: false });
  const [error, setError] = useState<{ list: string | null; ranking: string | null }>({ list: null, ranking: null });
  const [time, setTime] = useState<Date>(new Date());
  const refreshInFlight = useRef(false);
  const [range, setRange] = useState<{ inicio: string; fim: string }>(() => {
    const now = new Date();
    const fim = now.toISOString().slice(0, 10);
    const inicio = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10);
    return { inicio, fim };
  });

  // Mescla ranking com lista de carregadores para exibir todos, inclusive com zero
  const rankingMerged = useMemo(() => {
    const base = Array.isArray(chargersList) ? chargersList : [];
    const counts = new Map<number, number>();
    (chargerRanking || []).forEach((r) => counts.set(r.id, r.tickets_atribuidos));
    return base
      .map((c) => ({ id: c.id, nome: c.nome, tickets_atribuidos: counts.get(c.id) ?? 0 }))
      .sort((a, b) => (b.tickets_atribuidos - a.tickets_atribuidos) || a.nome.localeCompare(b.nome));
  }, [chargersList, chargerRanking]);

  const fmt = (n: number | undefined | null) =>
    n !== undefined && n !== null
      ? new Intl.NumberFormat('pt-BR').format(n)
      : '-';

  // Atualiza dados manualmente

  const loadDashboardData = async () => {
    // Lista de carregadores
    try {
      setLoading((l) => ({ ...l, list: true }));
      setError((e) => ({ ...e, list: null }));
      const lista = await fetchChargersList();
      setChargersList(lista);
    } catch (err) {
      console.error('Falha ao buscar lista de carregadores:', err);
      setError((e) => ({ ...e, list: 'Falha ao carregar lista de carregadores.' }));
    } finally {
      setLoading((l) => ({ ...l, list: false }));
    }

    // Ranking de carregadores
    try {
      setLoading((l) => ({ ...l, ranking: true }));
      setError((e) => ({ ...e, ranking: null }));
      const ranking = await fetchChargersRanking(range.inicio, range.fim, 'date_creation');
      setChargerRanking(ranking);
    } catch (err) {
      console.error('Falha ao buscar ranking de carregadores:', err);
      setError((e) => ({ ...e, ranking: 'Falha ao carregar ranking de carregadores.' }));
    } finally {
      setLoading((l) => ({ ...l, ranking: false }));
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  useEffect(() => {
    const intervalMs = 15000;
    const id = setInterval(async () => {
      if (refreshInFlight.current) return;
      refreshInFlight.current = true;
      try {
        await loadDashboardData();
      } catch (err) {
        console.error('Falha ao atualizar automaticamente:', err);
      } finally {
        refreshInFlight.current = false;
      }
    }, intervalMs);
    return () => clearInterval(id);
  }, []);

  useEffect(() => {
    const id = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(id);
  }, []);

  const shortName = (name: string) => {
    const parts = (name || '').trim().split(/\s+/);
    if (parts.length === 0) return '-';
    if (parts.length === 1) return parts[0];
    const first = parts[0];
    const lastInitial = parts[parts.length - 1].charAt(0);
    return `${first} ${lastInitial}.`;
  };

  const formatTempo = (min: number | null | undefined) => {
    if (min === null || min === undefined) return '—';
    const totalMin = Math.max(0, Math.floor(min));
    const days = Math.floor(totalMin / 1440);
    const remAfterDays = totalMin % 1440;
    const hours = Math.floor(remAfterDays / 60);
    const minutes = remAfterDays % 60;

    if (days > 0) {
      const parts: string[] = [];
      parts.push(`${days} d`);
      parts.push(`${hours} hrs`);
      parts.push(`${minutes} min`);
      return parts.join(' ');
    }

    if (hours > 0) {
      const parts: string[] = [];
      parts.push(`${hours} h`);
      parts.push(`${minutes} min`);
      return parts.join(' ');
    }

    return `${minutes} min`;
  };

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-[#0E4C8C] text-white p-3 px-6 flex items-center justify-between shadow-md">
        <div className="flex items-center gap-4">
          <Truck className="w-6 h-6" />
          <div>
            <h1 className="text-xl font-semibold">CARREGADORES</h1>
            <p className="text-sm text-blue-100">Em tempo real</p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <Button variant="ghost" size="sm" className="text-white hover:bg-blue-700" onClick={loadDashboardData}>
            <RotateCcw className="w-4 h-4" />
          </Button>
          <DateRangePicker value={range} onChange={setRange} onApply={loadDashboardData} />
          <div className="flex items-center gap-3 pl-4 border-l border-white/20">
            <div className="w-8 h-8 bg-white/20 rounded-full flex items-center justify-center">
              <User className="w-4 h-4 text-white" />
            </div>
            <div className="text-sm">
              <p className="text-blue-100 text-xs">{time.toLocaleTimeString('pt-BR')}</p>
            </div>
          </div>
        </div>
      </header>

      <div className="p-6 bg-gray-100">
        <div className="grid grid-cols-1 gap-6 mb-6">
          <div className="col-span-1">
            <Card className="bg-white shadow-sm border-0">
              <CardHeader className="pb-2">
                <CardTitle className="flex items-center gap-2 text-[#0E4C8C] text-lg">
                  <Truck className="w-5 h-5" />
                  Lista de Carregadores
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-gray-200">
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Nome</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Status</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Localização</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Tempo</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Ticket</th>
                      </tr>
                    </thead>
                    <tbody>
                      {loading.list ? (
                        <tr>
                          <td colSpan={5} className="py-8 text-center text-gray-500">Carregando…</td>
                        </tr>
                      ) : error.list ? (
                        <tr>
                          <td colSpan={5} className="py-8 text-center text-red-600">{error.list}</td>
                        </tr>
                      ) : chargersList && chargersList.length > 0 ? (
                        chargersList.map((charger, idx) => (
                          <tr key={idx} className="border-b border-gray-100 hover:bg-gray-50">
                            <td className="py-3 px-4 text-sm font-medium text-gray-900">{charger.nome}</td>
                            <td className="py-3 px-4">
                              <Badge
                                className={
                                  charger.status === 'ocupado'
                                    ? 'bg-red-500 text-white'
                                    : 'bg-green-500 text-white'
                                }
                              >
                                {charger.status === 'ocupado' ? '● Ocupado' : '● Disponível'}
                              </Badge>
                            </td>
                            <td className="py-3 px-4 text-sm text-gray-700">{charger.localizacao ?? '—'}</td>
                            <td className="py-3 px-4 text-sm text-gray-700">
                              <div className="flex items-center gap-2">
                                <span
                                  className={
                                    charger.status === 'ocupado'
                                      ? 'text-red-600 font-medium'
                                      : 'text-green-600 font-medium'
                                  }
                                  title={
                                    charger.status === 'disponivel' && charger.ref_date
                                      ? `Último fechado/solucionado: ${charger.ref_date}`
                                      : undefined
                                  }
                                >
                                  {formatTempo(
                                    charger.status === 'ocupado'
                                      ? charger.tempo_atribuido
                                      : charger.tempo_disponivel
                                  )}
                                </span>
                                {charger.status === 'disponivel' && charger.ref_date ? (
                                  <Badge
                                    variant="outline"
                                    className="text-xs text-gray-600"
                                    title={`Último fechado/solucionado: ${charger.ref_date}`}
                                  >
                                    ref
                                  </Badge>
                                ) : null}
                              </div>
                            </td>
                            <td className="py-3 px-4 text-sm text-gray-700">
                              {charger.ticket_id ? `#${charger.ticket_id}` : '—'}
                            </td>
                          </tr>
                        ))
                      ) : (
                        <tr>
                          <td colSpan={5} className="py-8 text-center text-gray-500">
                            Nenhum carregador disponível
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </div>
          <div className="col-span-1">
            <Card className="bg-white shadow-sm border-0">
              <CardHeader className="pb-2">
                <CardTitle className="flex items-center gap-2 text-[#0E4C8C] text-lg">
                  <User className="w-5 h-5" />
                  Ranking de Carregadores (últimos 30 dias)
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-gray-200">
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Carregador</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Tickets atribuídos</th>
                      </tr>
                    </thead>
                    <tbody>
                      {loading.ranking ? (
                        <tr>
                          <td colSpan={2} className="py-8 text-center text-gray-500">Carregando…</td>
                        </tr>
                      ) : error.ranking ? (
                        <tr>
                          <td colSpan={2} className="py-8 text-center text-red-600">{error.ranking}</td>
                        </tr>
                      ) : rankingMerged && rankingMerged.length > 0 ? (
                        rankingMerged.slice(0, 10).map((row, idx) => (
                          <tr key={idx} className="border-b border-gray-100 hover:bg-gray-50">
                            <td className="py-3 px-4 text-sm font-medium text-gray-900">{row.nome}</td>
                            <td className="py-3 px-4 text-sm text-gray-700">{fmt(row.tickets_atribuidos)}</td>
                          </tr>
                        ))
                      ) : (
                        <tr>
                          <td colSpan={2} className="py-8 text-center text-gray-500">Sem dados de ranking</td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}
