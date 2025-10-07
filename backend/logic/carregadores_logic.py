from typing import List
from backend.schemas import ChargerStats, TechnicianRankingItem, ChargerItem

def get_charger_stats() -> ChargerStats:
    """
    Retorna estatísticas dos carregadores.
    TODO: Implementar lógica real de consulta ao GLPI.
    """
    return ChargerStats(
        ocupacao_atual=60.0,
        tempo_medio_ocupado=42,
        tempo_medio_disponivel=20
    )

def get_technician_ranking(inicio: str, fim: str) -> List[TechnicianRankingItem]:
    """
    Retorna ranking de técnicos por tickets atribuídos.
    TODO: Implementar lógica real de consulta ao GLPI.
    """
    return [
        TechnicianRankingItem(tecnico="Thiago Silva", tickets_atribuidos=15),
        TechnicianRankingItem(tecnico="Amanda Costa", tickets_atribuidos=12),
        TechnicianRankingItem(tecnico="Kevin Santos", tickets_atribuidos=10),
        TechnicianRankingItem(tecnico="Fernanda Oliveira", tickets_atribuidos=8),
    ]

def get_chargers_list() -> List[ChargerItem]:
    """
    Retorna lista de carregadores com status atual.
    TODO: Implementar lógica real de consulta ao GLPI.
    """
    return [
        ChargerItem(
            nome="Carregador 1",
            status="ocupado",
            localizacao="Predio A",
            tempo_atribuido=35,
            ticket_id="1007",
            categoria="Transporte"
        ),
        ChargerItem(
            nome="Carregador 2",
            status="disponivel",
            localizacao="Predio A",
            tempo_atribuido=25,
            ticket_id=None,
            categoria="Movimentação"
        ),
        ChargerItem(
            nome="Carregador 3",
            status="ocupado",
            localizacao="Predio A",
            tempo_atribuido=20,
            ticket_id="1005",
            categoria=None
        ),
        ChargerItem(
            nome="Carregador 4",
            status="disponivel",
            localizacao="Predio B",
            tempo_atribuido=None,
            ticket_id=None,
            categoria=None
        ),
    ]
