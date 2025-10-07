from pydantic import BaseModel
from typing import Optional, Literal

class ChargerStats(BaseModel):
    ocupacao_atual: float
    tempo_medio_ocupado: float
    tempo_medio_disponivel: float

class TechnicianRankingItem(BaseModel):
    tecnico: str
    tickets_atribuidos: int

class ChargerItem(BaseModel):
    nome: str
    status: Literal['ocupado', 'disponivel']
    localizacao: str
    tempo_atribuido: Optional[int]
    ticket_id: Optional[str]
    categoria: Optional[str]
