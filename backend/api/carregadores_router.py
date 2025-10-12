from fastapi import APIRouter, Query
from typing import List, Any, Dict, Optional
from backend.schemas import CarregadorListaResponse, CarregadorTicket, CarregadorRankingItem
from backend.logic.carregadores_logic import (
    get_carregadores,
    get_carregador_tickets,
    get_carregadores_ranking,
    _start_session,
    _safe_search_rows,
)
from backend.utils.glpi_client import GLPIClient

router = APIRouter(prefix="/carregadores", tags=["carregadores"])

@router.get("/", response_model=CarregadorListaResponse)
async def listar_carregadores():
    return get_carregadores()

@router.get("/{id}/tickets", response_model=List[CarregadorTicket])
async def listar_tickets_por_carregador(id: int):
    return get_carregador_tickets(id)

@router.get("/{id}/debug_links", response_model=List[Dict[str, Any]])
async def listar_vinculos_item_ticket(id: int):
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    qlinks = client.build_item_ticket_por_carregador_query(id, token)
    rows = _safe_search_rows(client, qlinks, token)
    return rows

@router.get("/{id}/debug_tickets_meta")
async def listar_tickets_meta_query(id: int):
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    q = client.build_tickets_ativos_meta_por_carregador_query(id, token)
    rows = _safe_search_rows(client, q, token)
    return {
        "curl": q.to_curl(client.base_url, token),
        "rows": rows,
    }

@router.get("/{id}/debug_ticket_links/{ticket_id}")
async def listar_vinculos_item_ticket_por_ticket(id: int, ticket_id: int):
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    items = client.list_item_tickets_for_ticket(ticket_id, token)
    return items

@router.get("/{id}/debug_item_ticket/{item_ticket_id}")
async def obter_item_ticket(id: int, item_ticket_id: int):
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    det = client.get_item_ticket_by_id(item_ticket_id, token)
    return det

@router.get("/{id}/debug_item_ticket_dates/{item_ticket_id}")
async def obter_item_ticket_datas(id: int, item_ticket_id: int):
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    det = client.search_item_ticket_dates_by_id(item_ticket_id, token)
    return det

@router.get("/debug_log_options")
async def listar_opcoes_busca_log():
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    opts = client.list_search_options("Log", token) if token else {}
    return opts

@router.get("/debug_search_options_item_ticket")
async def listar_opcoes_busca_item_ticket():
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    opts = client.list_search_options("Item_Ticket", token) if token else {}
    return opts

@router.get("/debug_search_options_ticket")
async def listar_opcoes_busca_ticket():
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    opts = client.list_search_options("Ticket", token) if token else {}
    return opts

@router.get("/debug_item_ticket_itemtypes_sample")
async def amostra_item_ticket_itemtypes():
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    vals = client.sample_item_ticket_itemtypes(token) if token else []
    return {"itemtype_config": client.itemtype_carregador, "amostra": vals}

@router.get("/ranking", response_model=List[CarregadorRankingItem])
async def ranking_carregadores(
    inicio: Optional[str] = Query(None, description="Data inicial (YYYY-MM-DD)"),
    fim: Optional[str] = Query(None, description="Data final (YYYY-MM-DD)"),
    date_field: str = Query("date_creation", description="Campo de referência para atribuições: Item_Ticket.date_creation; para atividade use Ticket.date_mod; para fechados use Ticket.closedate"),
):
    return get_carregadores_ranking(inicio, fim, date_field)

@router.get("/debug_ranking_query")
async def debug_ranking_query(
    inicio: Optional[str] = Query(None, description="Data inicial (YYYY-MM-DD)"),
    fim: Optional[str] = Query(None, description="Data final (YYYY-MM-DD)"),
    date_field: str = Query("date_mod", description="Campo de referência: Ticket.closedate/solvedate/date_mod/date"),
):
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    if not token:
        return {"error": "Sem token de sessão"}
    if not inicio or not fim:
        from datetime import datetime, timedelta
        fim = datetime.now().strftime("%Y-%m-%d")
        inicio = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    # Usar consulta em Ticket com meta Item_Ticket para garantir abrangência
    q = client.build_tickets_por_periodo_meta_carregador_query(inicio, fim, token, date_field_name=date_field)
    rows = _safe_search_rows(client, q, token)
    # Coletar vínculos dos primeiros tickets da amostra
    sample_links: List[Dict[str, Any]] = []
    ticket_id_key = client.get_search_option_id("Ticket", "id", token) or "id"
    for tr in rows[:3]:
        tid = tr.get(ticket_id_key) or tr.get("id")
        try:
            tid_int = int(str(tid))
        except Exception:
            continue
        links = client.list_item_tickets_for_ticket(tid_int, token) or []
        # Filtrar apenas vínculos de carregadores
        carg_links = [l for l in links if str(l.get("itemtype")) == client.itemtype_carregador]
        sample_links.append({"ticket_id": tid_int, "links": carg_links})
    return {
        "curl": q.to_curl(client.base_url, token),
        "rows_count": len(rows),
        "sample": rows[:5],
        "sample_links": sample_links,
    }

@router.get("/debug_diagnostico_ranking")
async def diagnostico_ranking(
    inicio: Optional[str] = Query(None, description="Data inicial (YYYY-MM-DD)"),
    fim: Optional[str] = Query(None, description="Data final (YYYY-MM-DD)"),
):
    s = _start_session()
    client: GLPIClient = s["client"]
    token = s.get("token")
    if not token:
        return {"error": "Sem token de sessão"}
    if not inicio or not fim:
        from datetime import datetime, timedelta
        fim = datetime.now().strftime("%Y-%m-%d")
        inicio = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    # Entidades
    active = client.get_active_entities(token)
    myents = client.get_my_entities(token)

    # Contagens por Ticket (meta Item_Ticket)
    ticket_fields = ["closedate", "solvedate", "date_mod", "date"]
    ticket_counts = {}
    ticket_curls = {}
    best_rows: List[Dict[str, Any]] = []
    best_field: Optional[str] = None
    for f in ticket_fields:
        q = client.build_tickets_por_periodo_meta_carregador_query(inicio, fim, token, date_field_name=f)
        rows = _safe_search_rows(client, q, token)
        ticket_counts[f] = len(rows)
        ticket_curls[f] = q.to_curl(client.base_url, token)
        if (best_field is None or ticket_counts[f] > ticket_counts.get(best_field, 0)) and rows:
            best_field = f
            best_rows = rows

    # Links da amostra para melhor campo
    sample_links: List[Dict[str, Any]] = []
    if best_rows:
        ticket_id_key = client.get_search_option_id("Ticket", "id", token) or "id"
        for tr in best_rows[:3]:
            tid = tr.get(ticket_id_key) or tr.get("id")
            try:
                tid_int = int(str(tid))
            except Exception:
                continue
            links = client.list_item_tickets_for_ticket(tid_int, token) or []
            carg_links = [l for l in links if str(l.get("itemtype")) == client.itemtype_carregador]
            sample_links.append({"ticket_id": tid_int, "links": carg_links})

    # Contagens por Item_Ticket
    item_ticket_fields = ["date_creation", "date_mod"]
    item_ticket_counts = {}
    item_ticket_curls = {}
    for f in item_ticket_fields:
        q = client.build_item_ticket_ranking_query(inicio, fim, token, date_field_name=f)
        rows = _safe_search_rows(client, q, token)
        item_ticket_counts[f] = len(rows)
        item_ticket_curls[f] = q.to_curl(client.base_url, token)

    # Amostra dos itemtypes usados em Item_Ticket
    amostra_itemtypes = client.sample_item_ticket_itemtypes(token)

    return {
        "itemtype_config": client.itemtype_carregador,
        "active_entities": active,
        "my_entities": myents,
        "ticket_counts": ticket_counts,
        "ticket_curls": ticket_curls,
        "item_ticket_counts": item_ticket_counts,
        "item_ticket_curls": item_ticket_curls,
        "sample_links": sample_links,
        "item_ticket_itemtypes_sample": amostra_itemtypes,
        "period": {"inicio": inicio, "fim": fim},
    }
