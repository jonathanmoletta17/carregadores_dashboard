from fastapi import APIRouter
from typing import List
from backend.schemas import ChargerStats, TechnicianRankingItem, ChargerItem
from backend.logic.carregadores_logic import (
    get_charger_stats,
    get_technician_ranking,
    get_chargers_list
)

router = APIRouter(prefix="/api/v1/carregadores", tags=["carregadores"])

@router.get("/stats", response_model=ChargerStats)
async def charger_stats():
    return get_charger_stats()

@router.get("/ranking", response_model=List[TechnicianRankingItem])
async def technician_ranking(inicio: str, fim: str):
    return get_technician_ranking(inicio, fim)

@router.get("/lista", response_model=List[ChargerItem])
async def chargers_list():
    return get_chargers_list()
