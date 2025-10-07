import { useState, useEffect, useRef } from 'react';
import {
  RotateCcw,
  User,
  Gauge,
  Clock,
  Award,
  Truck,
} from "lucide-react";
import { Button } from "./components/ui/button";
import { Badge } from "./components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "./components/ui/card";
import { fetchChargerStats, fetchTechnicianRanking, fetchChargersList } from './services/api';
import type { ChargerStats, TechnicianRankingItem, ChargerItem } from './types/api.d';
import { DateRangePicker } from './components/DateRangePicker';

export default function CarregadoresDashboard() {
  const [chargerStats, setChargerStats] = useState<ChargerStats | null>(null);
  const [technicianRanking, setTechnicianRanking] = useState<TechnicianRankingItem[] | null>(null);
  const [chargersList, setChargersList] = useState<ChargerItem[] | null>(null);
  const [time, setTime] = useState<Date>(new Date());
  const [dateRange, setDateRange] = useState<{ inicio: string; fim: string }>(() => {
    const toYmd = (d: Date) => d.toISOString().slice(0, 10);
    const now = new Date();
    const end = new Date(now);
    const start = new Date(now);
    start.setDate(start.getDate() - 30);
    return { inicio: toYmd(start), fim: toYmd(end) };
  });

  const refreshInFlight = useRef(false);
  const dateRangeRef = useRef(dateRange);

  useEffect(() => {
    dateRangeRef.current = dateRange;
  }, [dateRange]);

  const fmt = (n: number | undefined | null) =>
    n !== undefined && n !== null
      ? new Intl.NumberFormat('pt-BR').format(n)
      : '-';

  const applyDateRange = () => {
    loadDashboardData();
  };

  const loadDashboardData = async () => {
    const { inicio, fim } = dateRangeRef.current;

    try {
      const stats = await fetchChargerStats();
      setChargerStats(stats);
    } catch (err) {
      console.error('Falha ao buscar estatísticas:', err);
    }

    try {
      const ranking = await fetchTechnicianRanking(inicio, fim);
      setTechnicianRanking(ranking);
    } catch (err) {
      console.error('Falha ao buscar ranking de técnicos:', err);
    }

    try {
      const lista = await fetchChargersList();
      setChargersList(lista);
    } catch (err) {
      console.error('Falha ao buscar lista de carregadores:', err);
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
        <div className="grid grid-cols-3 gap-4 mb-6">
          <Card className="bg-[#5A9BD4] text-white shadow-sm">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-blue-100 mb-1">Ocupação Atual</p>
                  <p className="text-4xl font-bold">{chargerStats ? `${chargerStats.ocupacao_atual}%` : '-'}</p>
                </div>
                <div className="w-12 h-12 bg-white/20 rounded-lg flex items-center justify-center">
                  <Gauge className="w-6 h-6 text-white" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-[#5A9BD4] text-white shadow-sm">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-blue-100 mb-1">Tempo Médio Ocupados</p>
                  <p className="text-4xl font-bold">{chargerStats ? `${chargerStats.tempo_medio_ocupado} min` : '-'}</p>
                </div>
                <div className="w-12 h-12 bg-white/20 rounded-lg flex items-center justify-center">
                  <Clock className="w-6 h-6 text-white" />
                </div>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-[#5A9BD4] text-white shadow-sm">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-blue-100 mb-1">Tempo Médio disponíveis</p>
                  <p className="text-4xl font-bold">{chargerStats ? `${chargerStats.tempo_medio_disponivel} min` : '-'}</p>
                </div>
                <div className="w-12 h-12 bg-white/20 rounded-lg flex items-center justify-center">
                  <Clock className="w-6 h-6 text-white" />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-3 gap-6 mb-6">
          <div className="col-span-1">
            <Card className="bg-white shadow-sm border-0">
              <CardHeader className="pb-2 flex flex-row items-center justify-between">
                <CardTitle className="flex items-center gap-2 text-[#0E4C8C] text-lg">
                  <Award className="w-5 h-5" />
                  Ranking de Técnicos
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="mb-4">
                  <DateRangePicker
                    value={dateRange}
                    onChange={setDateRange}
                    onApply={applyDateRange}
                    className="w-full"
                  />
                </div>
                <div className="space-y-2 max-h-[400px] overflow-y-auto">
                  {technicianRanking && technicianRanking.length > 0 ? (
                    technicianRanking.map((tech, idx) => (
                      <div
                        key={idx}
                        className="flex items-center justify-between p-3 bg-[#5A9BD4] text-white rounded-lg"
                      >
                        <span className="font-medium">{shortName(tech.tecnico)}</span>
                        <Badge className="bg-white text-[#0E4C8C] px-3">
                          {tech.tickets_atribuidos}
                        </Badge>
                      </div>
                    ))
                  ) : (
                    <div className="text-center text-gray-500 py-4">
                      Ranking indisponível
                    </div>
                  )}
                </div>
                <p className="text-xs text-center text-gray-500 mt-3">Tickets atribuídos</p>
              </CardContent>
            </Card>
          </div>

          <div className="col-span-2">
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
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Categoria</th>
                      </tr>
                    </thead>
                    <tbody>
                      {chargersList && chargersList.length > 0 ? (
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
                            <td className="py-3 px-4 text-sm text-gray-700">{charger.localizacao}</td>
                            <td className="py-3 px-4 text-sm text-gray-700">
                              {charger.tempo_atribuido ? `${charger.tempo_atribuido} min` : '—'}
                            </td>
                            <td className="py-3 px-4 text-sm text-gray-700">
                              {charger.ticket_id ? `#${charger.ticket_id}` : '—'}
                            </td>
                            <td className="py-3 px-4 text-sm text-gray-700">{charger.categoria || '—'}</td>
                          </tr>
                        ))
                      ) : (
                        <tr>
                          <td colSpan={6} className="py-8 text-center text-gray-500">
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
        </div>
      </div>
    </div>
  );
}
