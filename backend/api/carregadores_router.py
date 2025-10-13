from fastapi import APIRouter, Query
from typing import List, Optional
from backend.schemas import CarregadorListaResponse, CarregadorTicket, CarregadorRankingItem
from backend.logic.carregadores_logic import (
    get_carregadores,
    get_carregador_tickets,
    get_carregadores_ranking,
)

router = APIRouter(prefix="/carregadores", tags=["carregadores"])

@router.get("/", response_model=CarregadorListaResponse)
async def listar_carregadores():
    return get_carregadores()

@router.get("/{id}/tickets", response_model=List[CarregadorTicket])
async def listar_tickets_por_carregador(id: int):
    return get_carregador_tickets(id)

@router.get("/ranking", response_model=List[CarregadorRankingItem])
async def ranking_carregadores(
    inicio: Optional[str] = Query(None, description="Data inicial (YYYY-MM-DD)"),
    fim: Optional[str] = Query(None, description="Data final (YYYY-MM-DD)"),
    date_field: str = Query("date_creation", description="Campo de referência para atribuições: Item_Ticket.date_creation; para atividade use Ticket.date_mod; para fechados use Ticket.closedate"),
):
    return get_carregadores_ranking(inicio, fim, date_field)
